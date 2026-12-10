# AdvanceAutoPartsScraper continuation instructions

Read README.md, docs/RECREATE.md, docs/IMPLEMENTATION.md and docs/PROVENANCE.md before changing code or rebuilding the environment.

This repository is the complete public working package for the Advance Auto Parts listing scraper. Its Python baseline is the separately corrected price-association version, not the older faulty dual-price source. The private recovery archive is not needed to recreate this package.

## Recreation on another computer

- Follow docs/RECREATE.md for exact commands and environment boundaries. Use a project-local `.venv`, never copy another computer's environment.
- `aap_scraper.py` is canonical. `AdvanceAutoPartsScraper.ipynb` contains the same complete code in one unexecuted cell. Keep them synchronized after changes with `python tools/sync_notebook.py`; that command regenerates only the notebook code cell and clears outputs.
- Runtime packages are declared in requirements.txt; requirements-notebook.txt adds the notebook interface. Node.js is needed only for offline tests. Historical runtime versions were not recorded, and there is no tested runtime lockfile for this project.
- `setup.ps1` installs packages and Chromium only when deliberately invoked. `run.ps1` or `run.py` starts live scraping. `open-jupyter.cmd` opens the notebook without executing its cells.
- The repository has no credentials or company datasets. `config.example.py` is a settings reference, not a loaded configuration. Edit the corresponding constants in the canonical script and synchronize the notebook if changes are requested.
- Preserve the page-3 default and the 30-second manual pause unless current user instructions change them. The start URL's `storeId` is a public site parameter; browser-selected store state is stored separately at runtime.
- Relative output filenames are resolved against the working directory. The supplied launchers select the repository root. Never run the script merely to inspect or validate it.

## Validation and authorization

`python tools/validate_offline.py` executes only Python source parsing and the extracted JavaScript in a synthetic DOM adapter. It never imports the scraper, launches Playwright, connects to a website, or installs packages. Use it after meaningful extraction changes. Include new regression cases for newly supported layouts.

The packaged regression suite contains 37 synthetic scenarios; the report explains its limitations. Opening notebooks does not execute code. Installing dependencies, performing live website tests, publishing, or sending data requires authorization in the current task.

## Maintenance facts

The runner, settings, pagination and CSV behavior are inherited. No product deduplication, resume or schema migration exists. History appends each observation; the run snapshot is rewritten per page. Browser state is saved once after the initial manual pause. The broad RuntimeError fallback may invoke the run again, and cleanup failure can skip the final snapshot. See docs/IMPLEMENTATION.md before changing these behaviors.

Any future public adaptation must be documented. Keep the README focused on the project story; installation commands, detailed configuration and agent instructions belong in supporting documents. Do not claim measured impact or current-site reliability without evidence. Do not add private datasets, cookies, diagnostic HTML, execution outputs, personal paths or credentials to Git.
