"""Testes com arquivos pequenos inventados: python -m unittest discover -s tests (dentro da pasta do instalador)."""
import ctypes
from hashlib import sha256
from io import BytesIO
import json
from os import environ
from pathlib import Path
from random import Random
import re
from shutil import copyfile
from string import Formatter
from stat import S_IREAD, S_IWRITE
from subprocess import DEVNULL, Popen, run
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import sys
import unittest
from unittest import mock as mock_module
from unittest.mock import patch as mock
from urllib.error import URLError
from zipfile import ZipFile
from zlib import crc32

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from upgraded_installer import core, gui, melonds  # noqa: E402
from upgraded_installer.patch import apply  # noqa: E402
from upgraded_installer.textos import LANGUAGES, NEWS, TEXTS, Problem, say  # noqa: E402


def number(value):
    out = bytearray()
    while value >= 128:
        out.append(value & 127)
        value = (value >> 7) - 1
    return bytes(out) + bytes([value | 128])


def bps(source, target, operations):
    """operations: ('igual', n) | ('novo', bytes) | ('origem', salto, n) | ('destino', salto, n)"""
    out = b'BPS1' + number(len(source)) + number(len(target)) + number(4) + b'meta'
    for kind, *args in operations:
        code = ('igual', 'novo', 'origem', 'destino').index(kind)
        length = len(args[0]) if code == 1 else args[-1]
        out += number((length - 1) << 2 | code)
        if code == 1:
            out += args[0]
        elif code > 1:
            out += number(abs(args[0]) << 1 | (args[0] < 0))
    out += crc32(source).to_bytes(4, 'little') + crc32(target).to_bytes(4, 'little')
    return out + crc32(out).to_bytes(4, 'little')


HEADER = b'METALMAX3\0\0\0BM9J'
SOURCE = HEADER + Random(3).randbytes(5000)
TARGET = SOURCE[:300] + b'PT-BR' + SOURCE[4000:4500] + SOURCE[1000:1200] + b'ab' * 50 + b'a'
DELTA = bps(SOURCE, TARGET, [('igual', 300), ('novo', b'PT-BR'), ('origem', 4000, 500), ('origem', -3500, 200),
                             ('novo', b'ab'), ('destino', 1005, 99)])
# Três versões: a inglesa tem o mesmo tamanho da japonesa, como as ROMs de verdade.
ROMS = {'JP': SOURCE, 'ENG': HEADER + Random(4).randbytes(5000), 'BR': HEADER + Random(5).randbytes(4900)}
MODS = {'JP': TARGET, 'ENG': ROMS['ENG'] + b'mod en', 'BR': ROMS['BR'] + b'mod br'}
DELTAS = {'JP': DELTA, **{v: bps(ROMS[v], MODS[v], [('igual', len(ROMS[v])), ('novo', MODS[v][-6:])]) for v in ('ENG', 'BR')}}


CreateFile = ctypes.windll.kernel32.CreateFileW
CreateFile.restype = ctypes.c_void_p
ctypes.windll.kernel32.CloseHandle.argtypes = [ctypes.c_void_p]


class PatchTests(unittest.TestCase):
    def run_patch(self, delta, source=SOURCE):
        out = BytesIO()
        return apply(delta, BytesIO(source), out), out.getvalue()

    def test_all_operations(self):
        self.assertEqual(self.run_patch(DELTA), (sha256(TARGET).hexdigest(), TARGET))

    def test_every_damaged_byte_is_refused(self):
        for i in range(len(DELTA)):
            bad = DELTA[:i] + bytes([DELTA[i] ^ 1]) + DELTA[i + 1:]
            with self.assertRaises(ValueError):
                self.run_patch(bad)

    def test_truncated_and_out_of_range(self):
        for cut in range(len(DELTA)):
            with self.assertRaises(ValueError):
                self.run_patch(DELTA[:cut])
        for operations in ([('origem', 5010, 50)], [('origem', -1, 5)], [('destino', 0, 5)], [('igual', 9999)], [('igual', 5)]):
            with self.assertRaises(ValueError):
                self.run_patch(bps(SOURCE, TARGET, operations))

    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            self.run_patch(DELTA, SOURCE[:-1])
        with self.assertRaises(ValueError):
            self.run_patch(DELTA, b'X' + SOURCE[1:])


def write_package(folder):
    def card(data):
        return {'bytes': len(data), 'sha256': sha256(data).hexdigest(), 'crc32': f'{crc32(data):08X}'}
    (folder / 'licencas').mkdir(parents=True)
    (folder / 'licencas/x.txt').write_bytes(b'x')
    for version, delta in DELTAS.items():
        (folder / f'{version}.bps').write_bytes(delta)
    for language in LANGUAGES:
        (folder / f'README.{language}.txt').write_bytes(language.encode())
    raw = json.dumps({'versoes': {v: {'original': card(ROMS[v]), 'resultado': card(MODS[v]), 'patch': {
        'nome': f'{v}.bps', 'sha256': sha256(DELTAS[v]).hexdigest()}} for v in ROMS}}).encode()
    (folder / 'manifesto.json').write_bytes(raw)
    return sha256(raw).hexdigest()


class TextTests(unittest.TestCase):
    def test_every_text_has_the_three_languages(self):
        for key, texts in TEXTS.items():
            with self.subTest(key):
                self.assertEqual(len(texts), len(LANGUAGES))
                self.assertTrue(all(t.strip() for t in texts))
                fields = [sorted(name for _, name, _, _ in Formatter().parse(t) if name is not None) for t in texts]
                self.assertTrue(fields[0] == fields[1] == fields[2], fields)

    def test_no_language_leaks_into_another(self):
        japanese = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
        for key, (en, ja, pt) in TEXTS.items():
            with self.subTest(key):
                self.assertIsNone(japanese.search(en + pt))
                self.assertTrue(japanese.search(ja))
                self.assertIsNone(re.search('[ãõçáéíóúâêôà]', en, re.I))
                self.assertNotEqual(en, pt)

    def test_code_and_texts_use_the_same_keys(self):
        code = ''.join(p.read_text(encoding='utf-8') for p in (ROOT / 'upgraded_installer').glob('*.py') if p.name != 'textos.py')
        composed = {f'{a}_{b}' for a in ('found', 'badge') for b in core.LABELS} | {'full_help', 'only_help'} | {
            f'{t}_{part}' for t in ('mod', 'roms', 'melonds') for part in ('title', 'text')}
        for key in TEXTS:
            self.assertTrue(key in composed or f"'{key}'" in code, key)
        used = re.findall(r"(?:Problem|emit|self\.say|set_status)\('(\w+)'", code)
        self.assertGreater(len(used), 25)
        for key in used:
            self.assertIn(key, TEXTS)


class InstallTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package, self.out = self.root / 'pacote', self.root / 'Saída com acento'
        self.key = write_package(self.package)
        self.rom = self.root / 'Metal Max 3 (Japão).NDS'
        self.rom.write_bytes(SOURCE)

    def install(self, **options):
        return core.install(self.package, self.rom, self.out, expected=self.key, **options)

    def fails(self, key, action, *args, **options):
        with self.assertRaises(Problem) as caught:
            action(*args, **options)
        self.assertEqual(caught.exception.key, key)

    def refuses(self, key, **options):
        before = self.rom.read_bytes() if self.rom.is_file() else None
        self.fails(key, self.install, **options)
        self.clean(before)

    def clean(self, before):
        self.assertFalse(self.out.exists())
        self.assertEqual(list(self.root.glob('.mm3-*')), [])
        self.assertEqual(self.rom.read_bytes() if self.rom.is_file() else None, before)

    def test_each_rom_gets_its_own_mod(self):
        for version, language in zip(ROMS, LANGUAGES):
            self.rom.write_bytes(ROMS[version])
            self.out = self.root / version
            progress = []
            game, *extras = self.install(language=language, progress=lambda *a: progress.append(a))
            self.assertEqual(extras, [None, None])
            self.assertEqual(game, self.out / core.game_name(version))
            self.assertEqual(game.read_bytes(), MODS[version])
            self.assertEqual(sorted(p.name for p in self.out.iterdir()), [game.name, 'README.txt', 'licenses'])
            self.assertEqual((self.out / 'README.txt').read_text(), language)
            self.assertEqual(self.rom.read_bytes(), ROMS[version])
            self.assertTrue(progress and all(0 < n <= t for n, t in progress))

    def test_wrong_roms(self):
        for data, key in ((MODS['JP'], 'bad_modded'), (MODS['ENG'], 'bad_modded'), (MODS['BR'], 'bad_modded'), (SOURCE[:-1], 'bad_version'),
                          (SOURCE[:-1] + b'\0', 'bad_version'), (SOURCE + b'\0', 'bad_version'), (b'', 'bad_game'), (b'\0' * len(SOURCE), 'bad_game')):
            self.rom.write_bytes(data)
            self.refuses(key)

    def test_older_versions_are_recognized(self):
        old = HEADER + b'antiga' * 40                        # tamanho diferente de todas as versões atuais
        self.rom.write_bytes(old)
        digest = sha256(old).hexdigest()
        self.refuses('bad_version')
        with mock.dict(core.RELEASES, {digest: ('0.9.0', 'JP')}):
            self.refuses('bad_modded')
        with mock.object(core, 'OLD_BR', {digest}):
            self.refuses('bad_old_br')

    def test_wrong_kind_and_missing(self):
        self.rom = self.rom.rename(self.root / 'rom.zip')
        self.refuses('bad_kind')
        self.rom = self.root / 'sumiu.nds'
        self.refuses('bad_read')

    def test_damaged_package(self):
        for name in ('JP.bps', 'ENG.bps', 'BR.bps', 'manifesto.json'):
            path = self.package / name
            good = path.read_bytes()
            path.write_bytes(good + b' ')
            self.refuses('damaged')
            path.unlink()
            self.refuses('missing')
            path.write_bytes(good)

    def test_existing_folder_is_preserved(self):
        self.out.mkdir()
        (self.out / 'meu.sav').write_bytes(b'save')
        self.fails('folder_exists', self.install)
        self.assertEqual((self.out / 'meu.sav').read_bytes(), b'save')

    def test_no_space(self):
        with mock.object(core, 'disk_usage') as usage:
            usage.return_value.free = 1
            self.refuses('no_space')

    def test_cancel_at_any_moment(self):
        calls = 0

        def count():
            nonlocal calls
            calls += 1
            return False
        self.install(cancelled=count)
        self.out = self.root / 'outra'
        for stop in range(1, calls + 1):
            left = stop

            def cancelled():
                nonlocal left
                left -= 1
                return left <= 0
            with self.assertRaises(core.Cancelled):
                self.install(cancelled=cancelled)
            self.clean(SOURCE)

    def test_rom_changed_after_check(self):
        real = core.detect

        def swap(path, *args):
            found = real(path, *args)
            path.write_bytes(SOURCE + b'!')
            return found
        with mock.object(core, 'detect', swap):
            self.fails('bad_moved', self.install)
        self.assertFalse(self.out.exists())


class UpdateTests(unittest.TestCase):
    """Uma instalação 0.9.0 inventada, com save, emulador e configuração, atualizada para a versão do pacote."""
    fails = InstallTests.fails
    SAVE = b'progresso' * 900

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.package, self.out = self.root / 'pacote', self.root / 'Pasta que a pessoa renomeou'
        self.key = write_package(self.package)
        self.manifest = json.loads((self.package / 'manifesto.json').read_bytes())
        self.rom = self.root / 'rom.nds'
        self.known = {}
        patcher = mock.dict(core.RELEASES, self.known)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.version('JP')

    def version(self, version):
        """Refaz a pasta com o jogo antigo da versão."""
        self.game = self.out / core.game_name(version)
        old = HEADER + b'antigo ' + version.encode()
        core.RELEASES[sha256(old).hexdigest()] = ('0.9.0', version)
        for name, data in ((self.game.name, old), (self.game.with_suffix('.sav').name, self.SAVE), ('README.txt', b'velho'), ('minhas notas.txt', b'n'),
                           ('licenses/x.txt', b'velha'), ('melonDS/melonDS.exe', b'exe'), ('melonDS/portable/melonDS.toml', b'teclas dele')):
            (self.out / name).parent.mkdir(parents=True, exist_ok=True)
            (self.out / name).write_bytes(data)
        self.rom.write_bytes(ROMS[version])

    def files(self):
        return {str(p.relative_to(self.out)): p.read_bytes() for p in self.out.rglob('*') if p.is_file()}

    def update(self, **options):
        return core.update(self.package, self.rom, self.out, expected=self.key, **options)

    def unchanged(self, key, **options):
        before = self.files()
        self.fails(key, self.update, **options)
        self.assertEqual(self.files(), before)

    def test_replaces_only_the_game_and_keeps_the_save(self):
        for version in ROMS:
            with self.subTest(version):
                self.version(version)
                before = self.files()
                self.assertEqual(core.inspect(self.out, self.manifest), '0.9.0')
                game, exe, backup = self.update(language='pt')
                self.assertEqual((game, exe), (self.game, self.out / 'melonDS/melonDS.exe'))
                after = self.files()
                self.assertEqual(after.pop(backup.name), self.SAVE)
                changed = {game.name: MODS[version], 'README.txt': b'pt', 'licenses\\x.txt': b'x'}
                self.assertEqual(after, before | changed)
                self.assertEqual(self.rom.read_bytes(), ROMS[version])
                self.assertEqual(core.inspect(self.out, self.manifest), core.CURRENT)
                for path in self.out.glob('*.*'):            # só uma versão por pasta
                    path.unlink()

    def test_without_save_or_emulator(self):
        self.game.with_suffix('.sav').unlink()
        (self.out / 'melonDS/melonDS.exe').unlink()
        self.assertEqual(self.update()[1:], (None, None))

    def test_backup_never_replaces_another_file(self):
        with mock.object(core, 'strftime', lambda _: 'agora'):
            other = self.out / f'{self.game.stem} (backup agora).sav'
            other.write_bytes(b'outra')
            before = self.files()
            with self.assertRaises(FileExistsError):
                self.update()
            self.assertEqual(self.files(), before)

    def test_unknown_current_and_missing_games_are_not_touched(self):
        self.rom.write_bytes(ROMS['ENG'])
        self.unchanged('update_other')
        self.rom.write_bytes(self.game.read_bytes())
        self.unchanged('bad_modded')
        self.rom.write_bytes(SOURCE)
        for data, found in ((MODS['JP'], core.CURRENT), (b'outro jogo', core.UNKNOWN)):
            self.game.write_bytes(data)
            self.assertEqual(core.inspect(self.out, self.manifest), found)
            self.unchanged('other_game')
        self.game.unlink()
        self.assertIsNone(core.inspect(self.out, self.manifest))
        self.unchanged('other_game')

    def test_a_game_with_the_name_of_another_version_is_unknown(self):
        self.game.rename(self.out / core.game_name('BR'))
        self.assertEqual(core.inspect(self.out, self.manifest), core.UNKNOWN)

    def test_damaged_package_and_no_space(self):
        with mock.object(core, 'disk_usage') as usage:
            usage.return_value.free = 1
            self.unchanged('no_space')
        (self.package / 'JP.bps').write_bytes(b'x')
        self.unchanged('damaged')

    def test_cancel_at_any_moment(self):
        calls = 0

        def count():
            nonlocal calls
            calls += 1
            return False
        before = self.files()
        self.update(cancelled=count)
        self.assertGreater(calls, 5)
        for path in self.out.glob('*backup*'):
            path.unlink()
        self.version('JP')
        self.assertEqual(self.files(), before)
        for stop in range(1, calls + 1):
            left = stop

            def cancelled():
                nonlocal left
                left -= 1
                return left <= 0
            with self.assertRaises(core.Cancelled):
                self.update(cancelled=cancelled)
            self.assertEqual(self.files(), before)

    def test_failure_in_any_exchange_keeps_the_old_game_and_the_save(self):
        old = self.game.read_bytes()
        for turn in range(3):
            left, real = turn, core.replace

            def broken(source, target):
                nonlocal left
                if not left:
                    raise PermissionError('em uso')
                left -= 1
                real(source, target)
            with mock.object(core, 'replace', broken), self.assertRaises(PermissionError):
                self.update()
            self.assertEqual((self.game.read_bytes(), self.game.with_suffix('.sav').read_bytes()), (old, self.SAVE))
            self.assertEqual(list(self.out.glob('.mm3-*')), [])
            self.assertEqual(core.inspect(self.out, self.manifest), '0.9.0')
            for path in self.out.glob('*backup*'):           # cada tentativa guarda a sua cópia, com a hora no nome
                self.assertEqual(path.read_bytes(), self.SAVE)
                path.unlink()
        self.update()
        self.assertEqual(self.game.read_bytes(), TARGET)

    def test_read_only_files_do_not_stop_the_update(self):
        for path in (self.game, self.game.with_suffix('.sav'), self.out / 'README.txt', self.out / 'melonDS/melonDS.exe'):
            path.chmod(S_IREAD)
            self.addCleanup(lambda path=path: path.chmod(S_IREAD | S_IWRITE))
        backup = self.update()[2]
        backup.chmod(S_IREAD | S_IWRITE)
        self.assertEqual((self.game.read_bytes(), backup.read_bytes()), (TARGET, self.SAVE))

    def test_new_files_keep_the_permissions_of_the_folder(self):
        run(['icacls', self.out, '/grant', '*S-1-5-32-545:(OI)(CI)M'], check=True, stdout=DEVNULL)      # grupo Usuários
        backup = self.update()[2]
        for path in (self.game, backup, self.out / 'README.txt'):
            listed = run(['icacls', path, '/findsid', '*S-1-5-32-545'], check=True, capture_output=True).stdout
            self.assertIn(path.name.encode('ascii'), listed)

    def test_cleaning_problem_is_not_an_update_failure(self):
        real = core.replace

        def hold(source, target):                            # um antivírus abre o rascunho logo antes do fim
            real(source, target)
            if target == self.game.resolve():
                held = (source.parent / 'preso').open('xb')
                self.addCleanup(held.close)
        with mock.object(core, 'replace', hold):
            self.update()
        self.assertEqual((self.game.read_bytes(), self.game.with_suffix('.sav').read_bytes()), (TARGET, self.SAVE))

    def test_locked_game_is_not_called_unknown(self):
        handle = CreateFile(str(self.game), 0x80000000, 0, None, 3, 0, None)     # leitura, sem compartilhar com ninguém
        try:
            self.assertEqual(core.inspect(self.out, self.manifest), core.UNREADABLE)
            self.fails('busy_game', self.update)
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
        self.update()

    def test_open_emulator_is_noticed_before_and_during(self):
        program = self.out / 'melonDS/melonDS.exe'
        copyfile(Path(environ['SystemRoot']) / 'System32/PING.EXE', program)
        before = self.files()
        with Popen([program, '-n', '60', '127.0.0.1'], stdout=DEVNULL) as process:
            try:
                self.fails('emulator_open', self.update)
                self.assertEqual({k: v for k, v in self.files().items()}, before)
            finally:
                process.kill()
        calls = iter((None, Problem('emulator_open')))
        with mock.object(core, 'check_closed', mock_module.Mock(side_effect=calls)):
            self.unchanged('emulator_open')
        self.update()


class PublishedTests(unittest.TestCase):
    """O pacote de verdade, quando ele está na pasta: a versão publicada precisa estar na lista, para a próxima saber atualizá-la."""

    def test_package_version_is_known_and_has_news(self):
        self.assertEqual(next(iter(NEWS)), gui.VERSION)
        path = ROOT / 'pacote/manifesto.json'
        if not path.is_file():
            self.skipTest('sem pacote')
        manifest = json.loads(path.read_bytes())
        self.assertEqual(manifest['versao'], gui.VERSION)
        for version, card in manifest['versoes'].items():
            self.assertEqual(core.RELEASES[card['resultado']['sha256']], (gui.VERSION, version))
        self.assertEqual({release for release, _ in core.RELEASES.values()}, set(NEWS))
        self.assertEqual(len(core.RELEASES), 3 * len(NEWS))

    def test_news_have_the_three_languages(self):
        japanese = re.compile('[\u3040-\u30ff\u4e00-\u9fff]')
        for items in NEWS.values():
            for en, ja, pt in items:
                self.assertIsNone(japanese.search(en + pt))
                self.assertTrue(japanese.search(ja))
                self.assertIsNone(re.search('[ãõçáéíóúâêôà]', en, re.I))
                self.assertNotEqual(en, pt)


class FullTests(InstallTests):
    """Instalação completa com um "emulador" inventado, sem internet. Repete também todos os testes do modo simples."""
    EXE = b'emulador' * 500                                  # sem cara de programa: o Windows lê o arquivo ao criar o atalho

    def setUp(self):
        super().setUp()
        pack = BytesIO()
        with ZipFile(pack, 'w') as archive:
            archive.writestr(melonds.EXE, self.EXE)
        self.zip = pack.getvalue()
        self.desktop = self.root / 'mesa'
        self.desktop.mkdir()
        for name, value in (('SIZE', len(self.zip)), ('SHA256', sha256(self.zip).hexdigest()), ('EXE_SIZE', len(self.EXE)),
                            ('EXE_SHA256', sha256(self.EXE).hexdigest()), ('request', lambda: BytesIO(self.zip))):
            patcher = mock.object(melonds, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def full(self, **options):
        return self.install(full=True, desktop=self.desktop, **options)

    def left(self):
        return sorted(p.name for p in self.out.iterdir())

    def test_game_argument_has_no_folder_names(self):
        folder = self.root / 'João'
        self.assertEqual(core.windows.game_argument(folder / 'melonDS/melonDS.exe', folder / core.game_name('BR')), '..\\' + core.game_name('BR'))
        self.assertTrue(all(core.game_name(v).isascii() for v in ROMS))

    def test_config_declares_every_parent_group(self):
        groups = [line[1:-1] for line in melonds.CONFIG.splitlines() if line.startswith('[')]
        for i, group in enumerate(groups):
            if '.' in group:
                self.assertIn(group.rpartition('.')[0], groups[:i])

    def test_everything_in_one_folder(self):
        game, exe, link = self.full()
        self.assertEqual(exe.read_bytes(), self.EXE)
        self.assertIn('ExternalBIOSEnable = false', (exe.parent / 'portable/melonDS.toml').read_text())
        self.assertEqual([p.name for p in self.desktop.iterdir()], [link.name])
        self.assertEqual(self.left(), [core.game_name('JP'), core.ICON, 'README.txt', 'licenses', 'melonDS'])
        self.assertEqual(self.full(resume=True)[2], link)     # repetir não estraga nada

    def test_failed_download_keeps_the_game_and_resumes(self):
        def offline():
            raise URLError('sem rede')
        for request, key in ((offline, 'net_offline'), (lambda: BytesIO(self.zip[:-1]), 'net_different'),
                                 (lambda: BytesIO(self.zip[:-1] + b'!'), 'net_different'), (lambda: BytesIO(self.zip + b'!'), 'net_different')):
            with mock.object(melonds, 'request', request):
                self.fails(key, self.full, resume=self.out.exists())
            self.assertEqual(self.left(), [core.game_name('JP'), 'README.txt', 'licenses'])
        save = self.out / 'Metal Max 3 Upgraded (JP).sav'
        save.write_bytes(b'save')
        self.assertTrue(self.full(resume=True)[1].is_file())
        self.assertEqual(save.read_bytes(), b'save')

    def test_resume_refuses_another_game(self):
        self.install()
        (self.out / core.game_name('JP')).write_bytes(SOURCE)
        self.fails('other_game', self.full, resume=True)

    def test_shortcut_of_another_install_is_preserved(self):
        self.full()
        link = next(self.desktop.iterdir())
        before = link.read_bytes()
        self.out = self.root / 'outra'
        self.fails('shortcut_exists', self.full)
        self.assertEqual(link.read_bytes(), before)


    def test_three_versions_side_by_side(self):
        for version in ROMS:
            self.rom.write_bytes(ROMS[version])
            self.out = self.root / core.folder_name(version)
            self.full()
        self.assertEqual(sorted(p.name for p in self.desktop.iterdir()), sorted(core.folder_name(v) + '.lnk' for v in ROMS))


class WindowTests(unittest.TestCase):
    """A janela de verdade, escondida, com ROMs inventadas."""

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.package = self.dir / 'pacote'
        key = write_package(self.package)
        self.root = gui.new_root()
        self.root.deiconify = lambda: None
        self.addCleanup(self.finish)
        read, install, update = core.read_package, core.install, core.update
        for name, value in (('read_package', lambda folder: read(folder, key)), ('install', lambda *a, **k: install(*a, expected=key, **k)),
                            ('update', lambda *a, **k: update(*a, expected=key, **k))):
            patcher = mock.object(gui, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for target, name, value in ((core.melonds, 'request', mock_module.Mock(side_effect=AssertionError('teste foi à rede'))),
                                    (core.windows, 'desktop_path', mock_module.Mock(side_effect=AssertionError('teste foi à área de trabalho')))):
            patcher = mock.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.app = gui.Window(self.root, self.package)
        self.app.select_folder(self.dir)

    def finish(self):
        for task in self.root.tk.splitlist(self.root.tk.call('after', 'info')):
            self.root.after_cancel(task)
        self.root.destroy()

    def wait(self, done):
        end = monotonic() + 20
        while not done():
            self.assertLess(monotonic(), end)
            self.root.update()
            sleep(0.01)

    def settle(self):
        self.wait(lambda: gui.CHECKING not in (self.app.validation, self.app.found))

    def give(self, data, name='x.nds'):
        path = self.dir / name
        path.write_bytes(data)
        self.app.select_rom(path)
        self.settle()

    def texts(self):
        """Todo texto visível da janela, com o título."""
        found, queue = [self.root.title()], [self.root]
        while queue:
            widget = queue.pop()
            queue += widget.winfo_children()
            if 'text' in (widget.keys() if hasattr(widget, 'keys') else ()):
                found.append(str(widget.cget('text')))
        return [t for t in found if t]

    def check_language(self, language):
        """Cada texto da janela é exatamente um texto do idioma escolhido, a não ser nomes próprios."""
        allowed = {say(language, key, version=gui.VERSION) if '{version}' in TEXTS[key][0] else say(language, key) for key in TEXTS}
        allowed |= {LANGUAGES[language], 'Kernell Tozi — 2026'}
        self.assertEqual([t for t in self.texts() if t not in allowed], [])

    def test_starts_in_english_and_every_text_follows_the_flag(self):
        self.assertEqual(self.app.language.get(), 'en')
        self.check_language('en')
        for data in (None, *ROMS.values(), MODS['JP'], SOURCE[:-1], b'zero'):
            if data is not None:
                self.give(data)
            for language in ('ja', 'pt', 'en'):
                self.app.flags[language][0].invoke()
                self.root.update()
                self.check_language(language)

    def test_detects_by_content_and_names_the_folder(self):
        for version, data in ROMS.items():
            self.give(data, 'nome qualquer.nds')
            self.assertEqual((self.app.validation, self.app.version), ('valid', version))
            self.assertEqual(self.app.destination.get(), str(self.dir / core.folder_name(version)))
            self.assertTrue(self.app.go.instate(['!disabled']))
        self.give(MODS['BR'])
        self.assertEqual(self.app.note.cget('text'), say('en', 'bad_modded'))
        self.assertTrue(self.app.go.instate(['disabled']))
        self.assertEqual(self.app.destination.get(), str(self.dir / core.folder_name()))

    def test_creates_the_game_and_finishes_in_the_chosen_language(self):
        self.app.mode.set('rom')
        self.app.language.set('ja')
        self.give(ROMS['ENG'])
        self.app.start()
        self.wait(lambda: not self.app.running)
        self.assertEqual(self.app.result[0].read_bytes(), MODS['ENG'])
        self.assertEqual((self.app.result[0].parent / 'README.txt').read_text(), 'ja')
        self.assertEqual(self.app.status.cget('text'), say('ja', 'done_rom'))
        self.app.language.set('pt')
        self.assertEqual((self.app.status.cget('text'), self.app.go.cget('text')), (say('pt', 'done_rom'), say('pt', 'go_done')))

    def test_error_stays_and_changes_language_then_clears(self):
        self.app.mode.set('rom')
        self.give(SOURCE)
        (self.package / 'JP.bps').write_bytes(b'x')
        self.app.start()
        self.wait(lambda: not self.app.running)
        for language in LANGUAGES:
            self.app.language.set(language)
            self.assertEqual(self.app.status.cget('text'), say(language, 'damaged'))
        self.app.mode.set('full')
        self.assertEqual(self.app.status.cget('text'), say('pt', 'ready'))

    def test_offline_keeps_the_game_and_offers_resume(self):
        def offline():
            raise URLError('sem rede')
        self.give(ROMS['BR'])
        with mock.object(melonds, 'request', offline):
            self.app.start()
            self.wait(lambda: not self.app.running)
        self.app.language.set('pt')
        self.assertEqual(self.app.status.cget('text'), say('pt', 'net_offline') + ' ' + say('pt', 'resume_hint'))
        self.assertEqual(self.app.go.cget('text'), say('pt', 'go_resume'))
        self.assertTrue(self.app.go.instate(['!disabled']))

    def old_install(self, folder, version='JP', data=b'antigo'):
        folder.mkdir()
        (folder / core.game_name(version)).write_bytes(data)
        (folder / core.game_name(version)).with_suffix('.sav').write_bytes(b'save')
        patcher = mock.dict(core.RELEASES, {sha256(b'antigo').hexdigest(): ('0.9.0', version)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def state(self):
        self.root.update()
        return self.app.status.cget('text'), self.app.go.cget('text'), self.app.go.instate(['!disabled'])

    def test_updates_the_chosen_folder(self):
        folder = self.dir / 'Meu jogo'
        self.old_install(folder)
        self.app.language.set('pt')
        self.app.select_folder(folder)
        self.settle()
        self.assertEqual(self.state(), (say('pt', 'update_rom', old='0.9.0', new=gui.VERSION), 'Atualizar', False))
        self.assertTrue(all(w.instate(['disabled']) for w in self.app.modes))
        self.give(ROMS['BR'])                                # a pasta escolhida fica; quem precisa mudar é a ROM
        self.assertEqual(self.state(), (say('pt', 'update_other', label='JP'), 'Atualizar', False))
        self.give(SOURCE)
        self.assertEqual(self.app.destination.get(), str(folder))
        self.assertEqual(self.state(), (say('pt', 'update_ready', old='0.9.0', new=gui.VERSION), 'Atualizar', True))
        self.app.start()
        self.wait(lambda: not self.app.running)
        self.assertEqual(self.state(), (say('pt', 'done_update') + ' ' + say('pt', 'done_backup'), say('pt', 'go_done'), True))
        self.assertEqual((folder / core.game_name('JP')).read_bytes(), TARGET)
        self.assertEqual([p.read_bytes() for p in folder.glob('*.sav')], [b'save'] * 2)

    def test_the_usual_folder_is_recognized_after_the_rom(self):
        self.old_install(self.dir / core.folder_name('BR'), 'BR')
        self.give(ROMS['BR'])
        self.assertEqual(self.state(), (say('en', 'update_ready', old='0.9.0', new=gui.VERSION), 'Update', True))
        self.give(SOURCE)                                    # outra versão: outra pasta, instalação nova
        self.assertEqual((self.app.destination.get(), self.app.task.get()), (str(self.dir / core.folder_name('JP')), 'install'))
        self.assertEqual(self.state(), (say('en', 'ready'), 'Install', True))
        self.assertTrue(all(w.instate(['!disabled']) for w in self.app.modes))

    def test_failed_update_says_what_is_left(self):
        folder = self.dir / 'Meu jogo'
        self.old_install(folder)
        self.app.select_folder(folder)
        self.give(SOURCE)
        with mock.object(core, 'check_closed', mock_module.Mock(side_effect=Problem('emulator_open'))):
            self.app.start()
            self.wait(lambda: not self.app.running)
        self.assertEqual(self.state(), (say('en', 'emulator_open') + ' ' + say('en', 'update_kept'), 'Update', True))
        self.app.start()                                     # fechou o emulador e tentou de novo
        self.wait(lambda: not self.app.running)
        self.assertTrue(self.app.result)

    def test_folder_that_vanishes_does_not_freeze_the_window(self):
        folder = self.dir / 'Meu jogo'
        self.old_install(folder)
        self.app.select_folder(folder)
        self.settle()
        folder.rename(self.dir / 'outro lugar')
        self.give(SOURCE)
        self.assertEqual(self.state()[1:], ('Install', True))
        self.app.mode.set('rom')
        self.app.start()
        self.wait(lambda: not self.app.running)
        self.assertTrue(self.app.result)

    def test_error_in_an_event_does_not_stop_the_window(self):
        with mock.object(self.app, 'update_validation', mock_module.Mock(side_effect=KeyError)), mock.object(
                self.root, 'report_callback_exception', lambda *a: None):
            self.app.events.put(('validation', (self.app.token, 'valid', 'JP')))
            self.wait(self.app.events.empty)
        self.give(SOURCE)
        self.assertEqual(self.app.validation, 'valid')

    def pick(self, task):
        self.app.tasks[task].invoke()
        self.settle()

    def test_the_two_choices_dress_the_window(self):
        app = self.app
        self.assertEqual((app.task.get(), [c.winfo_manager() for c in app.cards.values()]), ('install', ['pack', '']))
        self.pick('update')
        self.assertEqual([c.winfo_manager() for c in app.cards.values()], ['', 'pack'])
        for language in LANGUAGES:
            app.language.set(language)
            self.assertEqual(self.state(), (say(language, 'update_pick'), say(language, 'go_update'), False))
            self.assertIn(say(language, 'update_folder'), self.texts())
            self.assertNotIn(say(language, 'folder_help'), self.texts())
        self.give(SOURCE)                                    # sem jogo instalado, a ROM não inventa uma pasta
        self.assertEqual((app.destination.get(), self.state()[2]), ('', False))
        app.select_folder(self.dir)
        self.assertEqual(self.state(), (say('pt', 'update_empty'), 'Atualizar', False))
        self.pick('install')
        self.assertEqual(app.destination.get(), str(self.dir / core.folder_name('JP')))
        self.assertEqual(self.state(), (say('pt', 'ready'), 'Instalar', True))

    def test_update_choice_finds_the_game(self):
        folder = self.dir / core.folder_name('BR')
        self.old_install(folder, 'BR')
        self.pick('update')                                  # na pasta de costume, sozinho
        self.assertEqual(self.app.destination.get(), str(folder))
        self.assertEqual(self.state(), (say('en', 'update_rom', old='0.9.0', new=gui.VERSION), 'Update', False))
        self.app.select_folder(self.dir)                     # e escolhendo a pasta de fora
        self.settle()
        self.assertEqual(self.app.destination.get(), str(folder))
        self.give(SOURCE)                                    # a escolha da pessoa não volta sozinha para instalar
        self.assertEqual(self.state(), (say('en', 'update_other', label='PT-BR'), 'Update', False))
        self.give(ROMS['BR'])
        self.assertEqual(self.state()[1:], ('Update', True))
        self.pick('install')
        self.assertEqual(self.state(), (say('en', 'install_old', old='0.9.0'), 'Install', False))
        self.pick('update')
        self.app.start()
        self.assertTrue(all(b.cget('state') == 'disabled' for b in self.app.tasks.values()))
        self.wait(lambda: not self.app.running)
        self.assertEqual((folder / core.game_name('BR')).read_bytes(), MODS['BR'])

    def test_update_choice_with_a_current_or_unknown_game(self):
        folder = self.dir / 'Meu jogo'
        self.old_install(folder, data=TARGET)
        self.pick('update')
        self.app.select_folder(folder)
        self.give(SOURCE)
        self.assertEqual(self.state(), (say('en', 'update_current', new=gui.VERSION), 'Update', False))
        (folder / core.game_name('JP')).write_bytes(b'modificado')
        self.app.select_folder(folder)
        self.settle()
        self.assertEqual(self.state(), (say('en', 'update_unknown'), 'Update', False))

    def test_unknown_game_is_refused(self):
        folder = self.dir / 'Meu jogo'
        self.old_install(folder, data=b'modificado')
        self.app.select_folder(folder)
        self.settle()
        self.assertEqual(self.state(), (say('en', 'other_game'), 'Install', False))

    def test_news_window_lists_every_version_in_the_language(self):
        for i, language in enumerate(LANGUAGES):
            self.app.language.set(language)
            popup = self.app.show_news()
            text = next(w for frame in popup.winfo_children() for w in frame.winfo_children() if isinstance(w, gui.tk.Text))
            expected = [line for version, items in NEWS.items() for line in
                        (say(language, 'news_version', version=version), *(f'•  {item[i]}' for item in items))]
            self.assertEqual(text.get('1.0', 'end').strip().split('\n'), expected)
            self.assertEqual(popup.title(), say(language, 'news_title'))
            popup.destroy()


if __name__ == '__main__':
    unittest.main()
