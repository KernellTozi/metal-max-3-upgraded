param(
    [string]$Python = (Join-Path $PSScriptRoot '.venv/Scripts/python.exe'),
    [string]$Pacote = (Join-Path $PSScriptRoot 'pacote'),
    [string]$Saida = (Join-Path $PSScriptRoot 'dist'),
    [string]$Trabalho = (Join-Path $PSScriptRoot 'build')
)
$ErrorActionPreference = 'Stop'
$Pacote = (Resolve-Path -LiteralPath $Pacote).Path
Push-Location -LiteralPath $PSScriptRoot
try {
    & $Python -c "import sys, pathlib; from upgraded_installer.core import read_package; read_package(pathlib.Path(sys.argv[1]))" $Pacote
    if ($LASTEXITCODE -ne 0) { throw 'O pacote do mod não é o que este instalador aceita.' }
    $assets = Join-Path $PSScriptRoot 'upgraded_installer/assets'
    & $Python -m PyInstaller --noconfirm --clean --onefile --windowed --noupx --log-level WARN `
      --name 'METAL_MAX_3_UPGRADED_Installer' --distpath $Saida --workpath $Trabalho --specpath $Trabalho `
      --icon (Join-Path $assets 'cora.ico') --add-data "$assets;upgraded_installer/assets" --add-data "$Pacote;mod" main.py
    if ($LASTEXITCODE -ne 0) { throw "PyInstaller terminou com código $LASTEXITCODE" }
} finally {
    Pop-Location
}
