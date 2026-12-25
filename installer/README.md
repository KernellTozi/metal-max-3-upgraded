# Metal Max 3 Upgraded — installer

Source code of the installer for 64-bit Windows. Kernell Tozi, 2026. GPL-3.0-only (`LICENSE`); other licenses in `licencas/`. Comments in the code are in Portuguese.

- `main.py`: entry point and diagnostics. `upgraded_installer/gui.py`: window and flags. `textos.py`: every text, in English, Japanese and Portuguese.
- `core.py`: recognizes the ROM by size and SHA-256, applies its patch and checks the result. `patch.py`: BPS reader.
- `melonds.py`: downloads the official melonDS with fixed version, size and SHA-256. `windows.py`: shortcut.
- `pacote.py`: SHA-256 of the only mod package this installer accepts. `gerar_bandeiras.py`: draws the flags.

The result is read back and checked before it appears in the destination folder.

## Building

You need 64-bit Windows and Python 3.13 with Tcl/Tk. The `pacote/` folder here lacks only the three `.bps` files: download them from the [release](https://github.com/KernellTozi/metal-max-3-upgraded/releases/tag/v1.0.0) and put them in it.

```powershell
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --require-hashes --only-binary :all: -r requirements-build.txt
& .\.venv\Scripts\python.exe -m unittest discover -s tests
.\compilar.ps1
```

To open it without building: `python main.py`. The executable goes to `dist/`. To check it without opening the window:

```powershell
.\dist\METAL_MAX_3_UPGRADED_Installer.exe --diagnostico instalar --modo rom --rom ROM.nds --saida NEW_FOLDER --relatorio report.json
```
