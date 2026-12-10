"""Validate source and 37 pricing scenarios without importing or running the scraper."""
import ast
import hashlib
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from dom_helpers import constants
from pricing_cases import build_cases

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def dump(path, value):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def main():
    source = read("aap_scraper.py")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        for path in sorted(ROOT.rglob("*.py")):
            if ".venv" not in path.parts:
                compile(path.read_text(encoding="utf-8"), path.relative_to(ROOT).as_posix(), "exec")
    const = constants(source)
    cases = build_cases(read)
    payload = {
        "startUrl": "https://example.invalid/search?page=3",
        "selectors": const["SELECTORS"],
        "grid": const["GRID_JS"],
        "javascript": [{"name": k, "code": v} for k, v in const.items() if k.endswith("_JS") and isinstance(v, str)],
        "cases": cases,
    }
    node = shutil.which("node")
    if not node:
        raise SystemExit("Node.js is required for the offline JavaScript harness; no package was installed.")
    dump("validation/offline-input.json", payload)
    proc = subprocess.run(
        [node, str(ROOT / "tools/pricing_dom_check.js"), str(ROOT / "validation/offline-input.json")],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    results = json.loads(proc.stdout)
    notebook = json.loads(read("AdvanceAutoPartsScraper.ipynb"))
    cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    notebook_check = {
        "exactCode": len(cells) == 1 and "".join(cells[0]["source"]) == source,
        "unexecuted": all(c.get("execution_count") is None and c.get("outputs") == [] for c in cells),
    }
    passed = all(x["status"] == "passed" for x in results["javascriptSyntax"] + results["cases"]) and all(notebook_check.values())
    report = {
        "scope": "Offline source compilation and extracted JavaScript scenarios; no scraper import, browser, network or dependency installation.",
        "pythonVersion": platform.python_version(),
        "nodeVersion": subprocess.check_output([node, "--version"], text=True).strip(),
        "sourceSha256": hashlib.sha256((ROOT / "aap_scraper.py").read_bytes()).hexdigest(),
        "pythonSyntax": {"passed": True, "warnings": sorted(set(str(w.message) for w in caught))},
        "notebook": notebook_check,
        **results,
        "limitations": [
            "Synthetic fixtures and limited DOM/CSS support; geometry is simulated.",
            "No browser integration, current-site navigation, CSV writes or storage-state integration are exercised.",
            "No measured business results or live price offers are represented.",
        ],
        "summary": {
            "status": "passed" if passed else "failed",
            "casesPassed": sum(x["status"] == "passed" for x in results["cases"]),
            "casesTotal": len(cases),
            "javascriptSyntaxPassed": sum(x["status"] == "passed" for x in results["javascriptSyntax"]),
        },
    }
    dump("validation/offline-results.json", report)
    print(json.dumps(report["summary"]))
    if not passed:
        for case in results["cases"]:
            if case["status"] != "passed":
                print(json.dumps(case))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
