# Build Quiddre Flash into a single-file exe.
# Run from the repository root:  pwsh -File build.ps1

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

python -m pip install --disable-pip-version-check -q -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "dependency install failed" }

python tools\make_assets.py
if ($LASTEXITCODE -ne 0) { throw "icon asset restore failed" }

python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --windowed `
    --name QuiddreFlash `
    --icon "assets\app.ico" `
    --add-data "assets;assets" `
    "run.py"

if ($LASTEXITCODE -ne 0) { throw "build failed" }

Write-Output "Built: $RepoRoot\dist\QuiddreFlash.exe"
