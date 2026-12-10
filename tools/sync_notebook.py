"""Copy the canonical script into the notebook, clearing execution state; no scraper run."""
import json
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[1]
    target = root / "AdvanceAutoPartsScraper.ipynb"
    notebook = json.loads(target.read_text(encoding="utf-8"))
    cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    if len(cells) != 1:
        raise SystemExit("Expected exactly one complete scraper cell; inspect the notebook before synchronizing.")
    cells[0].update(source=(root / "aap_scraper.py").read_text(encoding="utf-8").splitlines(keepends=True), outputs=[], execution_count=None)
    target.write_text(json.dumps(notebook, indent=2) + "\n", encoding="utf-8")
    print("Notebook synchronized; no code executed.")


if __name__ == "__main__":
    main()
