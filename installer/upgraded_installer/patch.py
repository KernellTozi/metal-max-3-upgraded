"""Leitura de patches BPS em fluxo, com progresso e cancelamento."""
from hashlib import sha256
from zlib import crc32

BLOCK = 1 << 20


def noop(*_):
    pass


def fingerprint(stream, check=noop, progress=noop):
    """(SHA-256, CRC32) do restante do arquivo."""
    digest, crc, done = sha256(), 0, 0
    for data in iter(lambda: stream.read(BLOCK), b''):
        check()
        digest.update(data)
        crc = crc32(data, crc)
        done += len(data)
        progress(done)
    return digest.hexdigest(), crc


class Reader:
    """Lê os números e trechos do corpo do BPS sem passar do rodapé."""

    def __init__(self, data):
        if len(data) < 19 or data[:4] != b'BPS1':
            raise ValueError('Formato de patch desconhecido.')
        self.source_crc, self.target_crc, own = (int.from_bytes(data[i:i + 4], 'little')
                                                 for i in range(len(data) - 12, len(data), 4))
        if crc32(data[:-4]) != own:
            raise ValueError('O patch está incompleto ou foi modificado.')
        self.data, self.pos, self.end = data, 4, len(data) - 12
        self.source_size, self.target_size = self.number(), self.number()
        self.take(self.number())                             # metadados

    def take(self, length):
        start, self.pos = self.pos, self.pos + length
        if self.pos > self.end:
            raise ValueError('Patch truncado.')
        return self.data[start:self.pos]

    def number(self):
        value, shift = 0, 1
        for _ in range(10):
            byte = self.take(1)[0]
            value += (byte & 127) * shift
            if byte & 128:
                return value
            shift <<= 7
            value += shift
        raise ValueError('Número fora dos limites no patch.')


def apply(data, source, output, check=noop, progress=noop):
    """Aplica o BPS a um original já conferido. Grava em output (aberto em 'w+b') e devolve o SHA-256 do que gravou."""
    patch = Reader(data)
    if source.seek(0, 2) != patch.source_size:
        raise ValueError('O arquivo original tem tamanho diferente do esperado pelo patch.')
    digest, crc = sha256(), 0
    written = from_source = from_target = 0

    def emit(block):
        nonlocal written, crc
        output.write(block)
        digest.update(block)
        crc = crc32(block, crc)
        written += len(block)
        progress(written)

    def copy(stream, offset, length):
        if offset < 0 or offset + length > patch.source_size:
            raise ValueError('Cópia fora do arquivo original.')
        stream.seek(offset)
        while length:
            check()
            block = stream.read(min(length, BLOCK))
            if not block:
                raise ValueError('Arquivo original truncado.')
            emit(block)
            length -= len(block)

    while patch.pos < patch.end:
        check()
        operation = patch.number()
        kind, length = operation & 3, (operation >> 2) + 1
        if length > patch.target_size - written:
            raise ValueError('O patch passa do tamanho esperado.')
        if kind == 0:
            copy(source, written, length)
        elif kind == 1:
            emit(patch.take(length))
        else:
            move = patch.number()
            move = -(move >> 1) if move & 1 else move >> 1
            if kind == 2:
                from_source += move
                copy(source, from_source, length)
                from_source += length
            else:                                            # repete o que já foi escrito; o trecho pode se sobrepor
                from_target += move
                if not 0 <= from_target < written:
                    raise ValueError('Cópia fora do arquivo gerado.')
                period = written - from_target
                output.seek(from_target)
                seed = output.read(min(period, length))
                output.seek(0, 2)
                emit((seed * (length // len(seed) + 1))[:length])
                from_target += length
    if written != patch.target_size or crc != patch.target_crc:
        raise ValueError('O resultado diverge do esperado pelo patch.')
    return digest.hexdigest()
