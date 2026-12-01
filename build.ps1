
$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$PluginName = "com.gpt.streamdock.monitor.sdPlugin"
$PluginPath = Join-Path $PSScriptRoot $PluginName
$Python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    throw "Python virtual environment not found"
}

Write-Host "[1/4] Running tests..." -ForegroundColor Cyan

& $Python -m pytest -q

if ($LASTEXITCODE -ne 0) {
    throw "Tests failed"
}

Write-Host "[2/4] Generating assets..." -ForegroundColor Cyan

& $Python generate_assets.py

if ($LASTEXITCODE -ne 0) {
    throw "Asset generation failed"
}

Write-Host "[3/4] Building executable..." -ForegroundColor Cyan

& $Python -m PyInstaller `
    --noconfirm `
    --clean `
    --onefile `
    --noconsole `
    --name GPTMonitor `
    --hidden-import src.actions.gpt_monitor `
    run_plugin.py

if ($LASTEXITCODE -ne 0) {
    throw "Build failed"
}

Write-Host "[4/4] Preparing plugin..." -ForegroundColor Cyan

Copy-Item `
    ".\dist\GPTMonitor.exe" `
    $PluginPath `
    -Force

Write-Host ""
Write-Host "Build completed successfully!" -ForegroundColor Green
Write-Host "Plugin: $PluginPath"
