# Recreate the project on another computer

This file contains the setup material intentionally kept out of the portfolio README. Clone or copy the entire repository; no private archive, original chat or local absolute path is required.

## Environment

The source uses Python 3 syntax, Playwright's asynchronous API and Chromium. The original runtime versions were not captured. Python 3.12 is a conservative environment choice for a future install, not a tested claim for this package. Offline source/test validation was performed with Python 3.14.5 and Node.js 24.22.3. No Playwright environment was installed or exercised during preparation.

`requirements.txt` declares the runtime packages without invented historical pins. `requirements-notebook.txt` adds JupyterLab and ipykernel. A future successful setup should record `python --version`, `python -m pip freeze`, and `python -m playwright --version` in a dated local environment record. No dependency lock or installed browser bundle is present.

## Windows PowerShell

From the repository root with Python on PATH:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m playwright install chromium
```

Alternatively, `./setup.ps1 -Notebook` performs those operations; omit `-Notebook` for script-only use. The script does not start a scrape. PowerShell script execution must be permitted by the user's existing machine policy; the direct Python commands work without changing that policy.

For the notebook interface:

```powershell
.\.venv\Scripts\python.exe -m jupyterlab AdvanceAutoPartsScraper.ipynb
```

`open-jupyter.cmd` performs that launch from the repository root. Select the environment's Python kernel. The notebook code cell contains the full scraper and starts a live run only when explicitly executed.

For an explicitly requested live script run:

```powershell
.\.venv\Scripts\python.exe run.py
```

`./run.ps1` selects the same environment and working directory. This invokes the complete scraper, including the historical 500-page cap; it is not an offline preview or bounded smoke test.

## macOS or Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-notebook.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m jupyterlab AdvanceAutoPartsScraper.ipynb
```

On Linux, Playwright may require additional system browser libraries. Follow Playwright's installation diagnostics; system package installation needs separate authorization. This repository has not been end-to-end tested on another operating system. Use `.venv/bin/python run.py` only for an explicitly intended live run.

## Configuration and input

There is **no parts-input CSV**. `START_URL` in `aap_scraper.py` is the input. It starts on the original filtered lift-support listing at `page=3`. Adjust it only when the requested collection scope changes. `config.example.py` documents settings but is not automatically loaded. The source remains self-contained and has no hidden environment-variable configuration.

Important settings include `HEADLESS`, `MAX_PAGES`, wait/delay constants, `HISTORY_CSV`, `RUN_CSV`, `STORAGE_STATE_PATH` and `ENABLE_DIAGNOSTICS`. Update the canonical script and run `python tools/sync_notebook.py` to keep the notebook identical. This synchronization performs no scraping or dependency installation.

Chromium is visible by default. After initial navigation the code waits 30 seconds for cookie/ZIP/store interaction and then saves browser state. A fixed timeout is not a prompt that waits indefinitely; use that time deliberately. No login credentials are bundled or required by the configured source.

## Outputs and safe continuation

The launcher puts runtime files in the repository root:

| File | Behavior |
| --- | --- |
| `aap_parts_history.csv` | Appended per extracted record across runs. |
| `aap_parts_run.csv` | Replaced with the accumulated current run once per page and after cleanup. |
| `aap_state.json` | Cookies/local storage loaded at startup and saved after the initial pause. |
| `diag_cards.html` | Up to five card elements, overwritten on each page when diagnostics are enabled. |

These files are Git-ignored. Browser state is sensitive runtime material. The code never checks existing CSV headers or resumes a previous output position. Do not append to an older/different history schema; choose a new output filename or retain an explicit backup before a new schema run. Repeated runs can append duplicate observations.

`examples/output-schema.csv` contains only the actual header; `examples/synthetic-output.csv` contains clearly fictional rows for documentation. Neither is collected retailer data.

## Offline validation

With Python and Node.js on PATH:

```sh
python tools/validate_offline.py
```

The command reads the canonical source with AST, checks notebook/code identity, parses the embedded JavaScript, and runs 37 synthetic extraction cases without importing the scraper. Runtime Python packages and Chromium are not needed for these checks. Reports are written under `validation/`. The minimal DOM model does not validate Playwright integration, real browser layout, live selectors, navigation or CSV/session integration.

PowerShell launchers can additionally be parsed without invocation; the preparation report records that check. A successful offline result does not establish that the current retailer site remains compatible.
