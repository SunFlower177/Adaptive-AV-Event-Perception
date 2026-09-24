$ErrorActionPreference = 'Stop'
$av2aRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $av2aRoot
$env:UV_CACHE_DIR = Join-Path $av2aRoot '.cache/uv'
$av2aDenoDir = Join-Path $av2aRoot '.tools/deno'
[System.IO.Directory]::CreateDirectory($av2aDenoDir) | Out-Null
$av2aArchive = Join-Path $av2aDenoDir 'deno-x86_64-pc-windows-msvc.zip'
$av2aUrl = 'https://github.com/denoland/deno/releases/download/v2.9.7/deno-x86_64-pc-windows-msvc.zip'
$av2aExpected = 'a0c3101b4158d1dfb7d6a78a7bf0f3de80c96bb423c152beec8beb22786f2238'
if (-not (Test-Path -LiteralPath $av2aArchive)) {
    Invoke-WebRequest -Uri $av2aUrl -OutFile $av2aArchive -UseBasicParsing
}
$av2aActual = (Get-FileHash -LiteralPath $av2aArchive -Algorithm SHA256).Hash.ToLowerInvariant()
if ($av2aActual -ne $av2aExpected) { throw 'Deno publisher checksum mismatch' }
Add-Type -AssemblyName System.IO.Compression.FileSystem
$av2aZip = [System.IO.Compression.ZipFile]::OpenRead($av2aArchive)
try {
    $av2aEntry = $av2aZip.GetEntry('deno.exe')
    if ($null -eq $av2aEntry) { throw 'Runtime archive has no deno.exe' }
    [System.IO.Compression.ZipFileExtensions]::ExtractToFile($av2aEntry, (Join-Path $av2aDenoDir 'deno.exe'), $true)
} finally { $av2aZip.Dispose() }
& '.bootstrap/Scripts/uv.exe' pip install --python '.bootstrap/Scripts/python.exe' -r 'configs/environment-media.lock.txt'
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& '.tools/deno/deno.exe' --version
& '.bootstrap/Scripts/python.exe' -m yt_dlp --version
