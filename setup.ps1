# Explicit invocation installs dependencies and Chromium. Does not run the scraper.
[CmdletBinding()]
param([string]$Python = 'python', [switch]$Notebook)
$ErrorActionPreference = 'Stop'
$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
        & $Python -m venv (Join-Path $PSScriptRoot '.venv')
        if ($LASTEXITCODE -ne 0) { throw 'Virtual environment creation failed.' }
    }
    $requirements = if ($Notebook) { 'requirements-notebook.txt' } else { 'requirements.txt' }
    & $venvPython -m pip install -r $requirements
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
    & $venvPython -m playwright install chromium
    if ($LASTEXITCODE -ne 0) { throw 'Chromium installation failed.' }
    Write-Host 'Environment prepared. Review docs/RECREATE.md before a live run.'
}
finally { Pop-Location }
