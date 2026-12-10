@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Project environment missing. Read docs\RECREATE.md.
    exit /b 1
)
".venv\Scripts\python.exe" -m jupyterlab AdvanceAutoPartsScraper.ipynb
