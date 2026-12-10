# Explicit invocation starts LIVE collection using the canonical source.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$venvPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) {
    throw 'Project environment not found. Read docs/RECREATE.md.'
}
& $venvPython (Join-Path $PSScriptRoot 'run.py')
if ($LASTEXITCODE -ne 0) { throw "Scraper exited with code $LASTEXITCODE." }
