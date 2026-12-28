"""Atalho nativo do Windows. Adaptado do instalador de Metal Max 4."""

import ctypes as ct
from contextlib import contextmanager
from ctypes import wintypes as wt
from pathlib import Path
from secrets import token_hex
from shutil import rmtree
from subprocess import Popen, list2cmdline
import sys
from uuid import UUID

from .textos import Problem


@contextmanager
def scratch_folder(parent, prefix):
    """Pasta de rascunho que herda as permissões de onde está, e os arquivos movidos dela também. A do tempfile só abre para quem a criou.
    Se o Windows não deixar apagar algum resto (antivírus), a operação já feita continua valendo."""
    path = Path(parent) / (prefix + token_hex(4))
    path.mkdir()
    try:
        yield path
    finally:
        rmtree(path, ignore_errors=True)


def game_argument(executable, rom):
    """Caminho a partir da pasta do emulador. O melonDS 1.1 não abre pela linha de comando um caminho completo com acentos."""
    return str(rom.relative_to(executable.parent, walk_up=True))


def desktop_path():
    buffer = ct.create_unicode_buffer(260)
    result = ct.windll.shell32.SHGetFolderPathW(None, 0x10, None, 0, buffer)
    if result != 0:
        raise Problem('desktop')
    return Path(buffer.value)


def guid(value):
    return (ct.c_char * 16).from_buffer_copy(UUID(value).bytes_le)


def method(pointer, index, result, *types):
    table = ct.cast(pointer, ct.POINTER(ct.POINTER(ct.c_void_p))).contents
    return ct.WINFUNCTYPE(result, ct.c_void_p, *types)(table[index])


def write_shortcut(desktop, executable, rom, icon, name, description):
    if not desktop.is_dir():
        raise Problem('desktop')
    link_name = name + '.lnk'
    target, arguments = desktop / link_name, list2cmdline([game_argument(executable, rom)])
    ole = ct.OleDLL('ole32')
    ole.CoInitializeEx(None, 2)
    link, persist = ct.c_void_p(), ct.c_void_p()
    try:
        clsid = guid('00021401-0000-0000-C000-000000000046')
        shell_link = guid('000214F9-0000-0000-C000-000000000046')
        persist_file = guid('0000010B-0000-0000-C000-000000000046')
        ole.CoCreateInstance(ct.byref(clsid), None, 1, ct.byref(shell_link), ct.byref(link))
        method(link, 0, ct.HRESULT, ct.c_void_p, ct.c_void_p)(
            link, ct.byref(persist_file), ct.byref(persist))
        if target.exists():
            method(persist, 5, ct.HRESULT, wt.LPCWSTR, wt.DWORD)(persist, str(target), 0)
            current = ct.create_unicode_buffer(32768)
            method(link, 3, ct.HRESULT, wt.LPWSTR, ct.c_int, ct.c_void_p, wt.DWORD)(
                link, current, len(current), None, 4)
            args = ct.create_unicode_buffer(32768)
            method(link, 10, ct.HRESULT, wt.LPWSTR, ct.c_int)(link, args, len(args))
            if Path(current.value) == executable and args.value == arguments:
                return target
            raise Problem('shortcut_exists')
        for slot, value in ((20, str(executable)), (9, str(executable.parent)),
                            (11, arguments), (7, description)):
            method(link, slot, ct.HRESULT, wt.LPCWSTR)(link, value)
        method(link, 17, ct.HRESULT, wt.LPCWSTR, ct.c_int)(link, str(icon), 0)
        with scratch_folder(desktop, '.mm3-atalho-') as temp:
            stage = Path(temp) / link_name
            method(persist, 6, ct.HRESULT, wt.LPCWSTR, wt.BOOL)(persist, str(stage), False)
            stage.rename(target)
        return target
    finally:
        for pointer in (persist, link):
            if pointer:
                method(pointer, 2, wt.ULONG)(pointer)
        ole.CoUninitialize()


def launch(executable, rom):
    dll_search = ct.windll.kernel32.SetDllDirectoryW
    dll_search.argtypes = [wt.LPCWSTR]
    dll_search(None)
    try:
        return Popen([str(executable), game_argument(executable, rom)], cwd=executable.parent)
    finally:
        if getattr(sys, 'frozen', False):
            dll_search(sys._MEIPASS)
