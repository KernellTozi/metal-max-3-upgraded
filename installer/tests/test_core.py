"""Testes com arquivos pequenos inventados: python -m unittest discover -s tests (dentro da pasta do instalador)."""
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from random import Random
import re
from string import Formatter
from tempfile import TemporaryDirectory
from time import monotonic, sleep
import sys
import unittest
from unittest.mock import patch as mock
from urllib.error import URLError
from zipfile import ZipFile
from zlib import crc32

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from upgraded_installer import core, gui, melonds  # noqa: E402
from upgraded_installer.patch import apply  # noqa: E402
from upgraded_installer.textos import LANGUAGES, TEXTS, Problem, say  # noqa: E402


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
        for key in ('bad_old_br', 'bad_modded'):
            old = HEADER + key.encode() * 40                 # tamanho diferente de todas as versões atuais
            self.rom.write_bytes(old)
            self.refuses('bad_version')
            with mock.dict(core.OLD, {sha256(old).hexdigest(): key}):
                self.refuses(key)
        self.assertEqual({k for k in core.OLD.values()}, {'bad_old_br', 'bad_modded'})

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
        read, install = core.read_package, core.install
        for name, value in (('read_package', lambda folder: read(folder, key)), ('install', lambda *a, **k: install(*a, expected=key, **k))):
            patcher = mock.object(gui, name, value)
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

    def give(self, data, name='x.nds'):
        path = self.dir / name
        path.write_bytes(data)
        self.app.select_rom(path)
        self.wait(lambda: self.app.validation != 'checking')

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


if __name__ == '__main__':
    unittest.main()
