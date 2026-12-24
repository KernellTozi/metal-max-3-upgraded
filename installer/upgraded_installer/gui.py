"""Janela do instalador. Todo texto passa por say(), com a chave guardada: trocar de bandeira refaz a janela inteira na hora."""

import ctypes
import os
from pathlib import Path
from queue import Empty, Queue
from threading import Event, Thread
import tkinter as tk
from tkinter import filedialog, font, ttk
import webbrowser

from . import VERSION
from .appearance import BG, BLUE, BORDER, ERROR, MUTED, NAVY, OK, TEAL, WHITE, work_area
from .core import ASSETS, EXTENSIONS, LABELS, Cancelled, detect, folder_name, install, installed, read_package
from .textos import LANGUAGES, Problem, say
from .windows import launch

MELONDS_SITE = 'https://melonds.kuribo64.net/'
FAMILIES = {'ja': ('Yu Gothic UI', 'Meiryo UI', 'MS UI Gothic', 'Segoe UI')}    # a Cabin não tem letras japonesas; estas são do Windows
LATIN = 'Cabin', 'Segoe UI'


def new_root():
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('KernellTozi.MM3Upgraded.Installer')
    register = ctypes.windll.gdi32.AddFontResourceExW
    register.argtypes = [ctypes.c_wchar_p, ctypes.c_uint, ctypes.c_void_p]
    for name in ('Cabin-Medium.ttf', 'Cabin-Bold.ttf'):
        register(str(ASSETS / name), 0x10, None)
    return tk.Tk()


def problem(exc):
    """(chave, valores) do erro, para a janela."""
    if isinstance(exc, Problem):
        return exc.key, exc.values
    return ('cancelled', {}) if isinstance(exc, Cancelled) else ('system', {'detail': exc})


class Window:
    desktop = None                                            # os testes trocam, para não criar atalho na área de trabalho

    def __init__(self, root, package_dir):
        root.withdraw()
        self.root, self.package_dir = root, package_dir
        self.events, self.cancel, self.token = Queue(), Event(), Event()
        self.running = self.closing = self.resume = self.fitted = False
        self.result = self.validation = self.version = self.manifest = None
        self.base = Path.home()
        self.language = tk.StringVar(value='en')
        self.rom = tk.StringVar()
        self.destination = tk.StringVar(value=str(self.base / folder_name()))
        self.mode = tk.StringVar(value='full')
        self.controls, self.labels, self.wraps, self.fonts = [], [], [], {}
        self.status_text, self.note_text, self.percent = ('start', {}), None, None
        installed_fonts = set(font.families(root))
        self.families = {language: next(f for f in (*FAMILIES.get(language, LATIN), 'TkDefaultFont')
                                        if f in installed_fonts or f == 'TkDefaultFont') for language in LANGUAGES}
        try:
            self.manifest, _ = read_package(package_dir)
        except (ValueError, OSError) as exc:
            self.status_text = problem(exc)

        root.configure(bg=BG)
        root.iconbitmap(default=str(ASSETS / 'cora.ico'))
        root.protocol('WM_DELETE_WINDOW', self.close)
        self.styles()
        page = tk.Frame(root, bg=BG, padx=20, pady=14)
        page.pack(fill='both', expand=True)
        header = self.header(page)
        footer = self.footer(page)
        content = self.content(page)
        self.language.trace_add('write', lambda *_: self.translate())
        self.mode.trace_add('write', lambda *_: self.changed())
        self.fit(header, footer, content)
        self.translate()
        root.after(50, self.poll)
        root.deiconify()

    # ---- montagem

    def font(self, size=10, bold=False):
        if (size, bold) not in self.fonts:
            self.fonts[size, bold] = font.Font(self.root, family=self.families['en'], size=size, weight='bold' if bold else 'normal')
        return self.fonts[size, bold]

    def styles(self):
        style = ttk.Style(self.root)
        style.theme_use('clam')
        style.configure('.', font=self.font(), foreground=NAVY, background=WHITE)
        style.configure('TButton', padding=(12, 6), bordercolor=BORDER, lightcolor=WHITE, darkcolor=WHITE)
        style.map('TButton', background=[('active', WHITE), ('pressed', WHITE)], bordercolor=[('focus', BLUE), ('active', BLUE)])
        style.configure('Primary.TButton', background=BLUE, foreground=WHITE, padding=(17, 8), font=self.font(11, True),
                        lightcolor=BLUE, darkcolor=BLUE)
        style.map('Primary.TButton', background=[('disabled', '#DFE9F2'), ('active', BLUE), ('pressed', BLUE)],
                  foreground=[('disabled', MUTED)], bordercolor=[('focus', TEAL)])
        style.configure('Info.TButton', padding=(11, 6), font=self.font(10, True), foreground=BLUE)
        style.configure('Horizontal.TProgressbar', background=TEAL, troughcolor='#DFE9F2')
        style.configure('TEntry', fieldbackground=WHITE)
        style.map('TEntry', fieldbackground=[('readonly', WHITE)])

    def header(self, page):
        header = tk.Frame(page, bg=BG)
        header.pack(fill='x', pady=(0, 10))
        scale = self.root.winfo_fpixels('1i') / 96
        width = 36 if scale < 1.4 else 54 if scale < 1.9 else 72
        flags = tk.Frame(header, bg=BG)
        flags.pack(side='right', anchor='n')
        self.flags = {}
        for language in LANGUAGES:
            image = tk.PhotoImage(master=self.root, file=ASSETS / f'flag_{language}_{width}.png')
            button = tk.Radiobutton(flags, image=image, value=language, variable=self.language, indicatoron=False, bd=0, padx=3, pady=3,
                                    relief='flat', offrelief='flat', overrelief='flat', bg=BG, activebackground=BORDER, selectcolor=BLUE,
                                    highlightthickness=1, highlightbackground=BG, highlightcolor=TEAL, cursor='hand2')
            button.pack(side='left', padx=(5, 0))
            self.flags[language] = button, image
        self.language_name = self.label(flags, None, 10, True, bg=BG)
        self.language_name.pack(side='left', padx=(0, 5), before=self.flags['en'][0])

        shape = (ASSETS / 'mascote.txt').read_text(encoding='utf-8').splitlines()
        mascot = tk.PhotoImage(master=self.root, width=len(shape[0]), height=len(shape))
        for row, line in enumerate(shape):
            for col, cell in enumerate(line):
                if cell == '#':
                    mascot.put(TEAL, (col, row))
        self.mascot = mascot.zoom(2 if scale < 1.4 else 3 if scale < 1.9 else 4)
        self.mark = tk.PhotoImage(master=self.root, file=ASSETS / 'marca.png').zoom(1 if scale < 1.4 else 2)
        tk.Label(header, image=self.mascot, bg=BG).pack(side='left', padx=(0, 12))
        title = tk.Frame(header, bg=BG)
        title.pack(side='left')
        tk.Label(title, image=self.mark, bg=BG, bd=0).pack(anchor='w')
        self.label(title, 'subtitle', 10, bg=BG, values={'version': VERSION}).pack(anchor='w', pady=(4, 0))
        return header

    def footer(self, page):
        footer = tk.Frame(page, bg=BG)
        footer.pack(fill='x', side='bottom', pady=(8, 0))
        self.status = self.wrap(self.label(footer, None, bg=BG))
        self.status.pack(fill='x')
        self.progress = ttk.Progressbar(footer, maximum=100, mode='determinate')
        self.progress.pack(fill='x', pady=(4, 7))
        row = tk.Frame(footer, bg=BG)
        row.pack(fill='x')
        self.label(row, None, 9, bg=BG, text='Kernell Tozi — 2026').pack(side='left')
        self.go = ttk.Button(row, style='Primary.TButton', command=self.start)
        self.go.pack(side='right')
        self.stop = self.button(row, 'cancel', self.cancel_build)
        self.open_output = self.button(row, 'open_folder', self.show_output)
        self.open_output.pack(side='right', padx=(0, 7))
        self.open_output.state(['disabled'])
        self.open_emulator = self.button(row, 'open_game', self.start_emulator)
        return footer

    def content(self, page):
        # O rodapé fica fixo; o meio rola se a tela for pequena ou a escala do Windows for grande.
        body = tk.Frame(page, bg=BG)
        body.pack(fill='both', expand=True)
        self.canvas = tk.Canvas(body, bd=0, highlightthickness=0, bg=BG)
        self.scroll = ttk.Scrollbar(body, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scroll.set)
        self.canvas.pack(side='left', fill='both', expand=True)
        content = tk.Frame(self.canvas, bg=BG)
        inside = self.canvas.create_window(0, 0, window=content, anchor='nw')
        self.canvas.bind('<Configure>', lambda event: (self.canvas.itemconfigure(inside, width=event.width), self.sync_scroll(content)))
        content.bind('<Configure>', lambda _: self.sync_scroll(content))
        self.canvas.bind_all('<MouseWheel>', lambda e: self.scroll.winfo_ismapped() and self.canvas.yview_scroll(-int(e.delta / 120), 'units'))

        info = tk.Frame(content, bg=BG)
        info.pack(fill='x', pady=(0, 8))
        for topic in ('mod', 'roms', 'melonds'):
            self.button(info, topic + '_title', lambda topic=topic: self.show_topic(topic), 'Info.TButton').pack(side='left', padx=(0, 7))

        fields = tk.Frame(content, bg=WHITE, padx=12, pady=7, highlightbackground=BORDER, highlightthickness=1)
        fields.pack(fill='x')
        head, section = self.field(fields, 'rom', 'rom_help', self.rom, self.choose_rom)
        self.badge = self.label(head, 'badge_empty', 10, True, fg=MUTED)
        self.badge.pack(side='right')
        self.message = tk.Frame(section, bg=WHITE)
        self.more = self.button(self.message, 'more', lambda: self.show_topic('roms'))
        self.note = self.wrap(self.label(self.message, None, 9))
        self.note.pack(side='left', fill='x', expand=True, pady=(3, 0))
        self.field(fields, 'folder', 'folder_help', self.destination, self.choose_folder)

        modes = tk.Frame(content, bg=WHITE, padx=12, pady=6, highlightbackground=BORDER, highlightthickness=1)
        modes.pack(fill='x', pady=(7, 0))
        for value, key in (('full', 'full'), ('rom', 'only')):
            widget = ttk.Radiobutton(modes, value=value, variable=self.mode)
            self.labels.append((widget, key, {}))
            widget.pack(anchor='w')
            self.controls.append(widget)
            self.wrap(self.label(modes, key + '_help', 9, fg=MUTED)).pack(fill='x', padx=(21, 0), pady=(0, 4))
        return content

    def fit(self, header, footer, content):
        """Tamanho único, que serve aos três idiomas e ao aviso mais longo: a janela não muda ao trocar de bandeira."""
        left, top, right, bottom = work_area(self.root)
        limit = right - left - 18
        width = height = 0
        for language in LANGUAGES:
            self.language.set(language)
            self.root.update_idletasks()
            width = max(width, min(limit, max(775, header.winfo_reqwidth() + 48, content.winfo_reqwidth() + 48)))
        for widget in self.wraps:                              # largura de texto de quando a janela abrir, com folga
            widget.configure(wraplength=width - 90)
        for language in LANGUAGES:
            self.language.set(language)
            for version in LABELS:
                self.show_note('found_' + version, NAVY)
                self.root.update_idletasks()
                height = max(height, header.winfo_reqheight() + footer.winfo_reqheight() + content.winfo_reqheight() + 28 + 10 + 8 + 6)
        self.show_note(None)
        self.language.set('en')
        self.fitted = True
        height = min(bottom - top - 42, height)
        self.root.minsize(min(width, 650), min(height, 400))
        self.root.geometry(f'{width}x{height}+{left + (right - left - width) // 2}+{top + (bottom - top - 31 - height) // 2}')

    def sync_scroll(self, content):
        self.canvas.configure(scrollregion=self.canvas.bbox('all'))
        if content.winfo_reqheight() > self.canvas.winfo_height():
            self.scroll.pack(side='right', fill='y')
        else:
            self.scroll.pack_forget()
            self.canvas.yview_moveto(0)

    def label(self, parent, key, size=10, bold=False, *, bg=WHITE, fg=NAVY, values=None, **options):
        widget = tk.Label(parent, bg=bg, fg=fg, font=self.font(size, bold), anchor='w', justify='left', **options)
        if key:
            self.labels.append((widget, key, values or {}))
        return widget

    def button(self, parent, key, command, style='TButton'):
        widget = ttk.Button(parent, command=command, style=style)
        self.labels.append((widget, key, {}))
        return widget

    def wrap(self, widget):
        self.wraps.append(widget)
        widget.bind('<Configure>', lambda event: self.fitted and widget.configure(wraplength=max(event.width - 3, 60)))
        return widget

    def field(self, parent, title, description, value, choose):
        section = tk.Frame(parent, bg=WHITE)
        section.pack(fill='x', pady=2)
        head = tk.Frame(section, bg=WHITE)
        head.pack(fill='x')
        self.label(head, title, 11, True).pack(side='left')
        self.wrap(self.label(section, description, 9, fg=MUTED)).pack(fill='x')
        row = tk.Frame(section, bg=WHITE)
        row.pack(fill='x', pady=(2, 0))
        button = self.button(row, 'choose', choose)
        button.pack(side='right', padx=(7, 0))
        ttk.Entry(row, textvariable=value, state='readonly', font=self.font()).pack(side='left', fill='x', expand=True)
        self.controls.append(button)
        return head, section

    # ---- idioma

    def say(self, key, **values):
        return say(self.language.get(), key, **values)

    def translate(self):
        language = self.language.get()
        for item in self.fonts.values():
            item.configure(family=self.families[language])
        self.root.title(self.say('window'))
        self.language_name.configure(text=LANGUAGES[language])
        for widget, key, values in self.labels:
            widget.configure(text=self.say(key, **values))
        self.show_badge()
        self.show_note(*self.note_text or (None,))
        self.show_status()
        self.refresh()

    def show_status(self):
        key, values = self.status_text
        text = self.say(key, **values)
        if key != 'resume_hint' and values.get('hint'):
            text += ' ' + self.say('resume_hint')
        self.status.configure(text=text if self.percent is None else f'{text} {self.percent}%')

    def set_status(self, key, percent=None, **values):
        self.status_text, self.percent = (key, values), percent
        self.show_status()

    def show_note(self, key, color=ERROR, values=None):
        self.note_text = (key, color, values) if key else None
        if key:
            self.note.configure(text=self.say(key, **values or {}), fg=color)
            self.message.pack(fill='x')
        else:
            self.note.configure(text='')
            self.message.pack_forget()

    def show_badge(self):
        key, color = {None: ('badge_empty', MUTED), 'checking': ('badge_checking', MUTED), 'invalid': ('badge_invalid', ERROR)}.get(
            self.validation, (f'badge_{self.version}', OK))
        self.badge.configure(text=self.say(key), fg=color)

    # ---- janelas de informação

    def show_topic(self, topic):
        values = {v: card['original']['crc32'] for v, card in self.manifest['versoes'].items()} if topic == 'roms' and self.manifest else {}
        if topic == 'roms' and not values:
            return None
        return self.show_info(self.say(topic + '_title'), self.say(topic + '_text', **values), MELONDS_SITE if topic == 'melonds' else None)

    def show_info(self, title, text, site=None):
        popup = tk.Toplevel(self.root)
        popup.withdraw()
        popup.title(title)
        popup.transient(self.root)
        popup.configure(bg=WHITE, padx=18, pady=13)
        popup.resizable(False, False)
        wrap = round(self.root.winfo_fpixels('1i') * 5.6)
        self.label(popup, None, 14, True, text=title).pack(fill='x', pady=(0, 8))
        self.label(popup, None, text=text, wraplength=wrap).pack(fill='both', expand=True)
        if site:
            ttk.Button(popup, text=site, command=lambda: webbrowser.open(site)).pack(anchor='w', pady=7)
        close = ttk.Button(popup, text=self.say('close'), command=popup.destroy)
        close.pack(anchor='e', pady=(8, 0))
        popup.bind('<Escape>', lambda _: popup.destroy())
        popup.update_idletasks()
        left, top, right, bottom = work_area(self.root)
        w, h = popup.winfo_reqwidth(), popup.winfo_reqheight()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - w) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - h) // 2
        popup.geometry(f'+{max(left, min(x, right - w))}+{max(top, min(y, bottom - h - 40))}')
        popup.deiconify()
        popup.grab_set()
        close.focus_set()
        return popup

    # ---- escolhas

    def choose_folder(self):
        path = filedialog.askdirectory(parent=self.root, mustexist=True, title=self.say('folder'))
        if path:
            self.select_folder(Path(path))

    def select_folder(self, folder):
        if installed(folder):
            self.base = folder.parent
            self.destination.set(str(folder))
        else:
            self.base = folder
            self.destination.set(str(folder / folder_name(self.version)))
        self.changed()

    def choose_rom(self):
        path = filedialog.askopenfilename(parent=self.root, title=self.say('rom'), filetypes=[
            (self.say('rom_files'), ' '.join('*' + suffix for suffix in EXTENSIONS)), (self.say('all_files'), '*')])
        if path:
            self.select_rom(Path(path))

    def select_rom(self, path):
        self.token.set()
        token = self.token = Event()
        self.rom.set(str(path))
        self.update_validation('checking')
        Thread(target=self.check_rom, args=(path, token), daemon=True).start()

    def check_rom(self, path, token):
        def check():
            if token.is_set():
                raise Cancelled
        try:
            if self.manifest is None:
                raise Problem('damaged')
            state, detail = 'valid', detect(path, self.manifest, check)[0]
        except Cancelled:
            return
        except (ValueError, OSError) as exc:
            state, detail = 'invalid', problem(exc)
        self.events.put(('validation', (token, state, detail)))

    def update_validation(self, state, detail=None):
        if state != 'valid' and self.destination.get() == str(self.base / folder_name(self.version)):
            self.destination.set(str(self.base / folder_name()))
        self.validation, self.version = state, detail if state == 'valid' else None
        self.more.pack_forget()
        if state == 'valid':
            self.show_note('found_' + self.version, NAVY)
            self.destination.set(str(self.base / folder_name(self.version)))
        elif state == 'invalid':
            self.show_note(detail[0], ERROR, detail[1])
            if detail[0] in ('bad_version', 'bad_game', 'bad_modded'):
                self.more.pack(side='right', padx=(8, 0), before=self.note)
        else:
            self.show_note(None)
        self.show_badge()
        self.refresh()

    def changed(self):
        if not self.running and not self.result and self.manifest:
            self.status_text = 'start', {}
        self.refresh()

    def refresh(self):
        target, full = Path(self.destination.get()), self.mode.get() == 'full'
        self.resume = not self.result and installed(target) is not None
        ready = bool(self.manifest and self.validation not in ('checking', 'invalid') and
                     (full if self.resume else target.parent.is_dir() and not target.exists() and self.validation == 'valid'))
        self.go.configure(text=self.say('go_done' if self.result else 'go_resume' if self.resume and full else 'go_full' if full else 'go_rom'))
        self.go.state(['!disabled'] if not self.running and (ready or self.result) else ['disabled'])
        if not self.running and not self.result and self.manifest and not self.status_text[1].get('kept'):
            self.set_status(('resume_full' if full else 'resume_rom') if self.resume else 'folder_exists' if target.exists() else
                            'ready' if ready else 'start')

    # ---- instalação

    def start(self):
        if self.result:
            self.close()
            return
        if self.running or self.go.instate(['disabled']):
            return
        self.running = True
        self.cancel.clear()
        for widget in self.controls:
            widget.state(['disabled'])
        self.open_output.state(['disabled'])
        self.stop.pack(side='right', padx=(0, 7))
        self.stop.state(['!disabled'])
        self.refresh()
        Thread(target=self.worker, args=(Path(self.rom.get()), Path(self.destination.get()), self.mode.get() == 'full', self.resume,
                                         self.language.get()), daemon=True).start()

    def worker(self, rom, target, full, resume, language):
        previous = -1

        def emit(key):
            nonlocal previous
            previous = -1
            self.events.put(('stage', key))

        def progress(done, total):
            nonlocal previous
            percent = min(100, 100 * done // total)
            if percent != previous:
                self.events.put(('progress', percent))
                previous = percent

        try:
            result = install(self.package_dir, rom, target, full=full, resume=resume, desktop=self.desktop, language=language,
                             emit=emit, progress=progress, cancelled=self.cancel.is_set)
        except (ValueError, OSError, Cancelled) as exc:
            self.events.put(('finished', (None, problem(exc))))
        else:
            self.events.put(('finished', (result, None)))

    def poll(self):
        try:
            while True:
                event, value = self.events.get_nowait()
                if event == 'validation':
                    token, state, detail = value
                    if token is self.token:
                        self.status_text = 'start', {}
                        self.update_validation(state, detail)
                elif event == 'stage' and not self.cancel.is_set():
                    self.progress.stop()
                    self.progress.configure(mode='indeterminate')
                    self.progress.start(14)
                    self.set_status(value)
                elif event == 'progress' and not self.cancel.is_set():
                    self.progress.stop()
                    self.progress.configure(mode='determinate', value=value)
                    self.set_status(self.status_text[0], value)
                elif event == 'finished' and self.finish(*value):
                    return
        except Empty:
            pass
        self.root.after(50, self.poll)

    def finish(self, result, error):
        self.running = False
        self.progress.stop()
        self.progress.configure(mode='determinate', value=100 if result else 0)
        self.stop.pack_forget()
        if self.closing:
            self.root.destroy()
            return True
        self.result = result
        if result:
            self.refresh()
            self.open_output.state(['!disabled'])
            if result[1]:
                self.open_emulator.pack(side='right', padx=(0, 7))
            self.set_status('done_full' if result[1] else 'done_rom')
            return False
        for widget in self.controls:
            widget.state(['!disabled'])
        saved = installed(Path(self.destination.get())) is not None
        if saved:
            self.open_output.state(['!disabled'])
        key, values = error
        self.set_status(key, **values, kept=True, hint=saved)  # kept: o motivo fica na tela até a pessoa mudar alguma escolha
        self.refresh()
        return False

    def cancel_build(self):
        self.cancel.set()
        self.stop.state(['disabled'])
        self.set_status('step_cancel')

    def show_output(self):
        os.startfile(self.result[0].parent if self.result else self.destination.get())

    def start_emulator(self):
        try:
            launch(self.result[1], self.result[0])
        except OSError as exc:
            self.show_info('melonDS', self.say('emulator_start') + f'\n{exc}')

    def close(self):
        if self.running:
            self.closing = True
            self.cancel_build()
        else:
            self.token.set()
            self.root.destroy()
