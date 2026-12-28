"""Instalador do mod Metal Max 3 Upgraded."""

from argparse import ArgumentParser
import json
from pathlib import Path
import sys
from time import monotonic, sleep

from upgraded_installer.core import Cancelled, detect, install, read_package, update
from upgraded_installer.textos import LANGUAGES


def diagnose_interface(package, args):
    from upgraded_installer.gui import Window, new_root

    root = new_root()
    try:
        app = Window(root, package)
        if args.modo:
            app.mode.set(args.modo)
        if args.saida:
            app.select_folder(args.saida)
        if args.rom:
            app.select_rom(args.rom)
        deadline = monotonic() + 60
        while 'checking' in (app.validation, app.found) and monotonic() < deadline:
            root.update()
            sleep(0.04)
        report = {'fontes': app.families, 'validacao': app.validation, 'versao': app.version, 'pasta': app.found, 'idiomas': {}}
        for language in LANGUAGES:
            app.language.set(language)
            root.update()
            report['idiomas'][language] = {
                'titulo': root.title(), 'tamanho': [root.winfo_width(), root.winfo_height()], 'rolagem': bool(app.scroll.winfo_ismapped()),
                'botao': app.go.cget('text'), 'botao_visivel': bool(app.go.winfo_viewable()), 'botao_habilitado': not app.go.instate(['disabled']),
                'selo': app.badge.cget('text'), 'aviso': app.note.cget('text'), 'situacao': app.status.cget('text')}
        return report
    finally:
        root.destroy()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--diagnostico', choices=('interface', 'detectar', 'instalar', 'retomar', 'atualizar'))
    parser.add_argument('--modo', choices=('rom', 'full'))
    parser.add_argument('--idioma', choices=tuple(LANGUAGES), default='en')
    for name in ('rom', 'saida', 'relatorio', 'desktop', 'pacotes'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args()
    frozen = getattr(sys, 'frozen', False)
    package = args.pacotes or (Path(sys._MEIPASS) / 'mod' if frozen else Path(__file__).resolve().parent / 'pacote')
    if args.diagnostico:
        if args.relatorio is None:
            parser.error('Informe --relatorio para o diagnóstico.')
        report = {'empacotado': frozen}
        try:
            if args.diagnostico == 'interface':
                report.update(diagnose_interface(package, args))
            elif args.diagnostico == 'detectar':
                report['versao'] = detect(args.rom, read_package(package)[0])[0]
            else:
                resume = args.diagnostico == 'retomar'
                if not args.saida or not (resume or args.rom):
                    raise ValueError('Informe o destino e, para uma nova instalação, a ROM.')
                steps = report['etapas'] = []
                if args.diagnostico == 'atualizar':
                    result = update(package, args.rom, args.saida, language=args.idioma, emit=steps.append)
                else:
                    result = install(package, args.rom, args.saida, full=args.modo == 'full', resume=resume, desktop=args.desktop,
                                     language=args.idioma, emit=steps.append)
                last = 'copia_do_save' if args.diagnostico == 'atualizar' else 'atalho'
                report['jogo'], report['melonds'], report[last] = (str(p) if p else None for p in result)
        except (ValueError, OSError, Cancelled) as exc:
            report.update(ok=False, erro=str(exc), chave=getattr(exc, 'key', type(exc).__name__))
        else:
            report['ok'] = True
        args.relatorio.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        return 0 if report['ok'] else 1
    from upgraded_installer.gui import Window, new_root

    root = new_root()
    Window(root, package)
    root.mainloop()
    return 0


if __name__ == '__main__':
    sys.exit(main())
