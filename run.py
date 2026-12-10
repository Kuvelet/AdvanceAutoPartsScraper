"""Explicit live-scraping launcher; importing this file does not start a run."""
from pathlib import Path
import os
import runpy


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent
    os.chdir(project_root)
    runpy.run_path(str(project_root / "aap_scraper.py"), run_name="__main__")
