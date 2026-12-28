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
from .core import (ASSETS, CURRENT, EXTENSIONS, LABELS, UNKNOWN, UNREADABLE, Cancelled, detect, folder_name, inspect, install, installed, read_package,
                   update)
from .textos import LANGUAGES, NEWS, Problem, say
from .windows import launch

MELONDS_SITE = 'https://melonds.kuribo64.net/'
FAMILIES = {'ja': ('Yu Gothic UI', 'Meiryo UI', 'MS UI Gothic', 'Segoe UI')}    # a Cabin não tem letras japonesas; estas são do Windows
LATIN = 'Cabin', 'Segoe UI'
CHECKING = 'checking'                                        # a pasta ainda está sendo olhada; soma-se às respostas de inspect()


def older(found):
    """A pasta tem uma versão anterior, que dá para atualizar?"""
    return found not in (None, CHECKING, CURRENT, UNKNOWN, UNREADABLE)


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
        self.events, self.cancel, self.token, self.place = Queue(), Event(), Event(), Event()
        self.running = self.closing = self.fitted = self.picked = self.auto = False
        self.result = self.validation = self.version = self.manifest = self.found = None
        self.action = 'install'                               # ou 'resume' e 'update', conforme o que já está na pasta
        self.base = Path.home()
        self.task = tk.StringVar(value='install')             # a escolha do alto da janela: 'install' ou 'update'
        self.language = tk.StringVar(value='en')
        self.rom = tk.StringVar()
        self.destination = tk.StringVar(value=str(self.base / folder_name()))
        self.mode = tk.StringVar(value='full')
        self.controls, self.modes, self.labels, self.swaps, self.wraps, self.fonts = [], [], [], [], [], {}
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
        self.task.trace_add('write', lambda *_: self.dress())
        self.fit(header, footer, content)
        self.destination.trace_add('write', lambda *_: self.look())
        self.translate()
        self.look()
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
        style.map('TRadiobutton', background=[('disabled', WHITE)], foreground=[('disabled', BORDER)])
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
        self.button(info, 'news_title', self.show_news, 'Info.TButton').pack(side='left')

        tasks = tk.Frame(content, bg=BG)
        tasks.pack(fill='x', pady=(0, 7))
        self.tasks = {}
        for column, (value, key) in enumerate((('install', 'task_install'), ('update', 'task_update'))):
            edge = tk.Frame(tasks, bg=BORDER, padx=1, pady=1)
            button = tk.Radiobutton(edge, value=value, variable=self.task, command=self.choose_task, indicatoron=False, bd=0, pady=8,
                                    font=self.font(11, True), relief='flat', offrelief='flat', overrelief='flat', bg=WHITE, activebackground='#DFE9F2',
                                    selectcolor=BLUE, highlightthickness=1, highlightbackground=BORDER, highlightcolor=TEAL, cursor='hand2')
            tasks.columnconfigure(column, weight=1, uniform='task')
            edge.grid(row=0, column=column, sticky='ew', padx=(4 * column, 3 * (1 - column)))
            button.pack(fill='x')
            self.labels.append((button, key, {}))
            self.tasks[value] = button

        fields = tk.Frame(content, bg=WHITE, padx=12, pady=7, highlightbackground=BORDER, highlightthickness=1)
        fields.pack(fill='x')
        head, section = self.field(fields, 'rom', ('rom_help', 'update_rom_help'), self.rom, self.choose_rom)
        self.badge = self.label(head, 'badge_empty', 10, True, fg=MUTED)
        self.badge.pack(side='right')
        self.message = tk.Frame(section, bg=WHITE)
        self.more = self.button(self.message, 'more', lambda: self.show_topic('roms'))
        self.note = self.wrap(self.label(self.message, None, 9))
        self.note.pack(side='left', fill='x', expand=True, pady=(3, 0))
        self.field(fields, ('folder', 'update_folder'), ('folder_help', 'update_folder_help'), self.destination, self.choose_folder)

        modes = tk.Frame(content, bg=WHITE, padx=12, pady=6, highlightbackground=BORDER, highlightthickness=1)
        for value, key in (('full', 'full'), ('rom', 'only')):
            widget = ttk.Radiobutton(modes, value=value, variable=self.mode)
            self.labels.append((widget, key, {}))
            widget.pack(anchor='w')
            self.modes.append(widget)
            self.wrap(self.label(modes, key + '_help', 9, fg=MUTED)).pack(fill='x', padx=(21, 0), pady=(0, 4))
        about = tk.Frame(content, bg=WHITE, padx=12, pady=9, highlightbackground=BORDER, highlightthickness=1)
        self.label(about, 'update_title', 11, True).pack(fill='x')
        self.wrap(self.label(about, 'update_text', fg=MUTED)).pack(fill='x', pady=(2, 0))
        self.cards = {'install': modes, 'update': about}
        return content

    def fit(self, header, footer, content):
        """Tamanho único, que serve aos três idiomas e ao aviso mais longo: a janela não muda ao trocar de bandeira."""
        left, top, right, bottom = work_area(self.root)
        limit, status = right - left - 18, self.status_text
        width = height = 0
        for language in LANGUAGES:
            self.language.set(language)
            self.root.update_idletasks()
            width = max(width, min(limit, max(775, header.winfo_reqwidth() + 48, content.winfo_reqwidth() + 48)))
        for widget in self.wraps:                              # largura de texto de quando a janela abrir, com folga
            widget.configure(wraplength=width - 90)
        for language, task in ((language, task) for language in LANGUAGES for task in self.cards):
            self.language.set(language)
            self.task.set(task)
            self.set_status('update_ready', old=VERSION, new=VERSION)    # a situação mais longa das comuns
            for version in LABELS:
                self.show_note('found_' + version, NAVY)
                self.root.update_idletasks()
                height = max(height, header.winfo_reqheight() + footer.winfo_reqheight() + content.winfo_reqheight() + 28 + 10 + 8 + 6)
        self.show_note(None)
        self.status_text = status
        self.task.set('install')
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
        if isinstance(key, tuple):                             # (ao instalar, ao atualizar)
            self.swaps.append((widget, key))
        elif key:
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
        self.dress()
        self.show_badge()
        self.show_note(*self.note_text or (None,))
        self.show_status()
        self.refresh()

    def dress(self):
        """Veste a janela para a escolha do alto: instalar ou atualizar."""
        task = self.task.get()
        for value, button in self.tasks.items():
            color = WHITE if value == task else BLUE
            button.configure(fg=color, activeforeground=BLUE, disabledforeground=color if value == task else MUTED)
        for widget, keys in self.swaps:
            widget.configure(text=self.say(keys[task == 'update']))
        for value, card in self.cards.items():
            if value == task:
                card.pack(fill='x', pady=(7, 0))
            else:
                card.pack_forget()

    def show_status(self):
        key, values = self.status_text
        text = self.say(key, **values)
        if values.get('hint'):
            text += ' ' + self.say(values['hint'])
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

    def show_news(self):
        """O que mudou em cada versão, da mais nova para a primeira. Rola, porque a lista cresce a cada versão."""
        def fill(popup):
            frame = tk.Frame(popup, bg=WHITE)
            frame.pack(fill='both', expand=True)
            japanese = self.language.get() == 'ja'           # sem espaços entre as palavras: quebra em qualquer letra
            text = tk.Text(frame, width=104 if japanese else 78, height=24, wrap='char' if japanese else 'word', bg=WHITE, fg=NAVY, font=self.font(), bd=0, highlightthickness=0,
                           cursor='arrow', padx=2)
            scroll = ttk.Scrollbar(frame, orient='vertical', command=text.yview)

            def moved(first, last):                          # a barra só aparece quando a lista não cabe
                scroll.set(first, last)
                if text.winfo_height() > 1 and (float(first) > 0 or float(last) < 1):   # antes de a janela abrir, a medida não vale
                    scroll.pack(side='right', fill='y', before=text)
            text.configure(yscrollcommand=moved)
            text.pack(side='left', fill='both', expand=True)
            step = round(self.root.winfo_fpixels('1i') / 7)
            text.tag_configure('version', font=self.font(12, True), foreground=BLUE, spacing1=step // 2, spacing3=step // 4)
            text.tag_configure('item', lmargin2=font.Font(self.root, font=text.cget('font')).measure('•  '), spacing3=step // 5)
            for version, items in NEWS.items():
                text.insert('end', self.say('news_version', version=version) + '\n', 'version')
                for item in items:
                    text.insert('end', f'•  {item[tuple(LANGUAGES).index(self.language.get())]}\n', 'item')
            text.delete('end-2c', 'end')
            text.configure(state='disabled')
            popup.bind('<MouseWheel>', lambda e: text.yview_scroll(-int(e.delta / 40), 'units') if e.widget is not text else None)
        return self.popup(self.say('news_title'), fill)

    def show_info(self, title, text, site=None):
        def fill(popup):
            self.label(popup, None, text=text, wraplength=round(self.root.winfo_fpixels('1i') * 5.6)).pack(fill='both', expand=True)
            if site:
                ttk.Button(popup, text=site, command=lambda: webbrowser.open(site)).pack(anchor='w', pady=7)
        return self.popup(title, fill)

    def popup(self, title, fill):
        popup = tk.Toplevel(self.root)
        popup.withdraw()
        popup.title(title)
        popup.transient(self.root)
        popup.configure(bg=WHITE, padx=18, pady=13)
        popup.resizable(False, False)
        self.label(popup, None, 14, True, text=title).pack(fill='x', pady=(0, 8))
        fill(popup)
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
        path = filedialog.askdirectory(parent=self.root, mustexist=True, title=self.say('update_folder' if self.task.get() == 'update' else 'folder'))
        if path:
            self.select_folder(Path(path))

    def choose_task(self):
        """Clique numa das duas escolhas do alto."""
        self.auto = False
        here = self.target()
        if not here or not installed(here):
            self.picked = False
            if self.task.get() == 'install':
                self.destination.set(str(self.base / folder_name(self.version)))
            else:
                self.destination.set(str(self.usual(self.base) or ''))
        self.changed()

    def usual(self, base):
        """A pasta do jogo dentro de base, com o nome que o instalador dá, ou None."""
        return next((base / folder_name(v) for v in ([self.version] if self.version else LABELS) if installed(base / folder_name(v))), None)

    def target(self):
        return Path(self.destination.get()) if self.destination.get() else None

    def select_folder(self, folder):
        updating = self.task.get() == 'update'
        if updating:
            self.auto = False
            if not installed(folder):                         # escolheu a pasta de fora
                folder = self.usual(folder) or folder
        self.picked = installed(folder) is not None
        self.base = folder.parent if self.picked else folder
        self.destination.set(str(folder if self.picked or updating else folder / folder_name(self.version)))
        self.changed()

    def follow(self):
        """Se a pasta tem uma versão anterior, a janela passa sozinha para Atualizar; se ela deixa de ter, volta."""
        if older(self.found):
            if self.task.get() == 'install':
                self.auto = True
                self.task.set('update')
        elif self.auto and self.found is None:
            self.auto = False
            self.task.set('install')

    def look(self):
        """Descobre, sem travar a janela, se o jogo que está na pasta é o desta versão ou um anterior."""
        self.place.set()
        token, folder = Event(), self.target()
        self.place = token
        self.found = CHECKING if self.manifest and folder and installed(folder) else None
        if self.found:
            Thread(target=self.check_folder, args=(folder, token), daemon=True).start()
        else:
            self.follow()
        self.refresh()

    def check_folder(self, folder, token):
        def check():
            if token.is_set():
                raise Cancelled
        try:
            self.events.put(('folder', (token, inspect(folder, self.manifest, check))))
        except Cancelled:
            pass

    def arrange(self):
        """A pasta segue a versão da ROM, a não ser que a pessoa tenha escolhido uma pasta onde o jogo já está e que sirva."""
        if self.picked:
            here = installed(self.target())
            if self.version in (None, here) or self.found == CHECKING or older(self.found):
                return
            self.picked = False
        if self.task.get() == 'update' and not self.auto and not self.usual(self.base):
            return                                             # não há outra pasta com o jogo: fica a que a pessoa escolheu
        target = str(self.base / folder_name(self.version) if self.task.get() == 'install' or self.auto else self.usual(self.base))
        if target != self.destination.get():
            self.destination.set(target)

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
        self.validation, self.version = state, detail if state == 'valid' else None
        if state != 'checking':
            self.arrange()
        self.more.pack_forget()
        if state == 'valid':
            self.show_note('found_' + self.version, NAVY)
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
        target, full = self.target(), self.mode.get() == 'full'
        valid, exists, here = self.validation == 'valid', bool(target and target.exists()), installed(target) if target else None
        if not self.running and not self.result:
            if here is None and self.found not in (None, CHECKING):    # o jogo saiu da pasta depois da verificação
                self.found = None
                self.follow()
            self.action = 'update' if self.task.get() == 'update' else 'resume' if self.found == CURRENT else 'install'
        if self.action == 'update':
            ready = valid and older(self.found) and self.version == here
        elif self.action == 'resume':
            ready = full and self.validation not in ('checking', 'invalid')
        else:
            ready = valid and self.found is None and not exists and target.parent.is_dir()
        ready = bool(ready and self.manifest)
        self.go.configure(text=self.say('go_done' if self.result else 'go_update' if self.action == 'update' else
                                        'go_rom' if not full else 'go_resume' if self.action == 'resume' else 'go_full'))
        self.go.state(['!disabled'] if not self.running and (ready or self.result) else ['disabled'])
        for button in self.tasks.values():
            button.configure(state='disabled' if self.running or self.result else 'normal')
        for widget in self.modes:                              # atualizar não muda o que já está instalado
            widget.state(['disabled'] if self.running or self.result or self.action == 'update' else ['!disabled'])
        if self.running or self.result or not self.manifest or self.status_text[1].get('kept'):
            return
        if self.found == CHECKING:
            self.set_status('step_folder')
        elif self.found == UNREADABLE:
            self.set_status('busy_game')
        elif self.action == 'update':
            if older(self.found):
                if valid and not ready:
                    self.set_status('update_other', label=LABELS[here])
                else:
                    self.set_status('update_ready' if ready else 'update_rom', old=self.found, new=VERSION)
            elif self.found == CURRENT:
                self.set_status('update_current', new=VERSION)
            else:
                self.set_status('update_unknown' if self.found == UNKNOWN else 'update_empty' if target else 'update_pick')
        elif self.action == 'resume':
            self.set_status('resume_full' if full else 'resume_rom')
        elif older(self.found):
            self.set_status('install_old', old=self.found)
        else:
            self.set_status('other_game' if self.found == UNKNOWN else 'folder_exists' if exists else 'ready' if ready else 'start')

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
        self.place.set()
        self.open_output.state(['disabled'])
        self.stop.pack(side='right', padx=(0, 7))
        self.stop.state(['!disabled'])
        self.refresh()
        Thread(target=self.worker, args=(Path(self.rom.get()), Path(self.destination.get()), self.mode.get() == 'full', self.action,
                                         self.language.get()), daemon=True).start()

    def worker(self, rom, target, full, action, language):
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
            options = {'language': language, 'emit': emit, 'progress': progress, 'cancelled': self.cancel.is_set}
            if action == 'update':
                result = update(self.package_dir, rom, target, **options)
            else:
                result = install(self.package_dir, rom, target, full=full, resume=action == 'resume', desktop=self.desktop, **options)
        except (ValueError, OSError, Cancelled) as exc:
            self.events.put(('finished', (None, problem(exc), inspect(target, self.manifest))))
        else:
            self.events.put(('finished', (result, None, CURRENT)))

    def poll(self):
        closed = False
        try:
            while True:
                event, value = self.events.get_nowait()
                if event == 'validation':
                    token, state, detail = value
                    if token is self.token:
                        self.status_text = 'start', {}
                        self.update_validation(state, detail)
                elif event == 'folder':
                    token, found = value
                    if token is self.place and not self.running:
                        self.found = found
                        self.arrange()
                        self.follow()
                        self.refresh()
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
                    closed = True
                    return
        except Empty:
            pass
        finally:                                               # um erro num evento não pode deixar a janela sem resposta
            if not closed:
                self.root.after(50, self.poll)

    def finish(self, result, error, found):
        self.running, self.found = False, found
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
            if self.action == 'update':
                self.set_status('done_update', hint='done_backup' if result[2] else None)
            else:
                self.set_status('done_full' if result[1] else 'done_rom')
            return False
        for widget in self.controls:
            widget.state(['!disabled'])
        if found:
            self.open_output.state(['!disabled'])
        key, values = error
        hint = 'update_kept' if older(found) or found == UNREADABLE else 'resume_hint' if found == CURRENT and self.action != 'update' else None
        self.set_status(key, **values, kept=True, hint=hint)   # kept: o motivo fica na tela até a pessoa mudar alguma escolha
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
            self.place.set()
            self.root.destroy()
