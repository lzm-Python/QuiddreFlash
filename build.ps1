# Build Quiddre Flash into a single-file exe.
# Run from the repository root:  pwwsh -File build.ps1 -> see below

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

python -m pip install --disable-pip-version-check -q -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "dependency install failed" }

python tools\make_assets.py
if ($LASTEXITCODE -ne 0) { throw "icon asset restore failed" }

python -m PyInstaller --noconfirm --clean "QuiddreFlash.spec"
if ($LASTEXITCODE -ne 0) { throw "build failed" }

$exe = Join-Path $RepoRoot "dist\QuiddreFlash.exe"
Write-Output ("Built: {0} ({1:N1} MB)" -f $exe, ((Get-Item $exe).Length / 1MB))
