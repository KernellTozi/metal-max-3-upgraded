"""Baixa o melonDS oficial e monta uma cópia portátil, já configurada. O mesmo do instalador da tradução PT-BR."""
from base64 import b64encode
from hashlib import sha256
from http.client import HTTPException
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener
from zipfile import BadZipFile, ZipFile

from .patch import BLOCK, noop
from .textos import Problem

TAG = '1.1'
URL = f'https://github.com/melonDS-emu/melonDS/releases/download/{TAG}/melonDS-{TAG}-windows-x86_64.zip'
SIZE = 19_484_283
SHA256 = '9f3f8a244103be20b5b657af5b0ed1b2a66bb20a7181476a6d294c9a53d4f8c8'
EXE = 'melonDS.exe'
EXE_SIZE = 43_520_000
EXE_SHA256 = '04738277ba1d7ea0b7408608755d746193a68a9bfa628e2759140a9f2d5ab109'
HOSTS = {'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'}


def window_geometry(left, top, width, height):
    """Posição da janela no formato do Qt (saveGeometry, versão 3). O Qt a ajusta se não couber na tela."""
    client = (left, top, left + width - 1, top + height - 1)
    frame = (left - 8, top - 31, left + width + 7, top + height + 7)
    return b64encode(pack('>IHH8iiBBi4i', 0x1D9D0CB, 3, 0, *frame, *client, 0, 0, 0, 0, *client)).decode()


# Duas telas lado a lado em 2x, mais a barra de menus.
GEOMETRY = window_geometry(120, 120, 1024, 384 + 22)
# Só o que difere do padrão do emulador, que vem sem nenhuma tecla definida. A BIOS livre dele já é o padrão.
# [Instance0] precisa estar declarado: sem ele o melonDS 1.1 fecha ao regravar a configuração.
CONFIG = f"""[Emu]
DirectBoot = true
ExternalBIOSEnable = false

[Instance0]

[Instance0.Window0]
Enabled = true
ScreenLayout = 2
Geometry = "{GEOMETRY}"

[Instance0.Keyboard]
A = 90
B = 88
X = 83
Y = 65
L = 68
R = 67
Start = 16777220
Select = 16777219
Up = 16777235
Down = 16777237
Left = 16777234
Right = 16777236
"""


def official(url):
    parts = urlsplit(url)
    return parts.scheme == 'https' and parts.netloc.lower() in HOSTS


class OfficialRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not official(newurl):
            raise Problem('net_redirect')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request():
    return build_opener(OfficialRedirect()).open(URL, timeout=25)


def copy_checked(source, output, size, expected, check, progress=noop):
    digest, done = sha256(), 0
    for block in iter(lambda: source.read(BLOCK), b''):
        check()
        done += len(block)
        if done > size:
            break
        output.write(block)
        digest.update(block)
        progress(done, size)
    if done != size or digest.hexdigest() != expected:
        raise Problem('net_different')


def fetch_portable(destination, check=noop, progress=noop, emit=noop):
    """Cria destination com o emulador e um perfil só dele. Não toca em nenhum melonDS que a pessoa já tenha."""
    try:
        with TemporaryDirectory(dir=destination.parent, prefix='.mm3-melonds-') as scratch:
            package, stage = Path(scratch) / 'pacote.zip', Path(scratch) / 'melonDS'
            emit('step_download')
            with request() as response, package.open('xb') as output:
                copy_checked(response, output, SIZE, SHA256, check, progress)
            emit('step_setup')
            (stage / 'portable').mkdir(parents=True)          # a pasta "portable" é o modo portátil do próprio melonDS
            with ZipFile(package) as archive, archive.open(EXE) as source, (stage / EXE).open('xb') as output:
                copy_checked(source, output, EXE_SIZE, EXE_SHA256, check)
            (stage / 'portable/melonDS.toml').write_text(CONFIG, encoding='ascii', newline='\n')
            check()
            stage.rename(destination)
    except (URLError, HTTPException, TimeoutError, ConnectionError) as exc:
        raise Problem('net_offline') from exc
    except (BadZipFile, KeyError) as exc:
        raise Problem('net_different') from exc
    return destination / EXE
