param([switch]$CoreOnly)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
$env:PIP_CACHE_DIR = Join-Path $projectRoot '.cache/pip'
$env:UV_CACHE_DIR = Join-Path $projectRoot '.cache/uv'
$env:UV_PYTHON_INSTALL_DIR = Join-Path $projectRoot '.tools/python'
$env:UV_PYTHON_BIN_DIR = Join-Path $projectRoot '.tools/bin'
$env:UV_NO_MODIFY_PATH = '1'
$env:PYTHONUTF8 = '1'
function Assert-Exit { if ($LASTEXITCODE -ne 0) { throw "Command failed: $LASTEXITCODE" } }
if (!(Test-Path '.bootstrap/Scripts/uv.exe')) {
    python -m venv .bootstrap
    Assert-Exit
    & .bootstrap/Scripts/python.exe -m pip install --disable-pip-version-check uv==0.8.22
    Assert-Exit
}
if (!(Test-Path '.venv/Scripts/python.exe')) {
    & .bootstrap/Scripts/uv.exe venv --python 3.10.18 .venv
    Assert-Exit
}
& .bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe -r configs/requirements-core.txt
Assert-Exit
if (!$CoreOnly) {
    & .bootstrap/Scripts/uv.exe pip install --python .venv/Scripts/python.exe torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 --index-url https://download.pytorch.org/whl/cu128
    Assert-Exit
}
& .venv/Scripts/python.exe --version
Assert-Exit
