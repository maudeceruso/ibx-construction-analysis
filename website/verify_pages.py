"""
Check that every code block on the website's pages is identical (code and saved
outputs) to a cell in the project notebooks.

Usage (from the website folder):  python verify_pages.py
"""
import json
from pathlib import Path

import nbformat

site = Path(__file__).resolve().parent
project = site.parent

source_notebooks = [
    "download_dob_approved_permits.ipynb",
    "download_dob_bis_permits.ipynb",
    "download_dob_ecb_violations.ipynb",
    "merge_dob_datasets.ipynb",
    "analysis_ibx.ipynb",
]

originals = {}
for name in source_notebooks:
    for cell in nbformat.read(project / name, as_version=4).cells:
        if cell.cell_type == "code":
            originals.setdefault(cell.source, []).append(json.dumps(cell.outputs, sort_keys=True))

pages = sorted(site.glob("methods/*.ipynb")) + sorted(site.glob("analysis/*.ipynb"))
for page in pages:
    code = [c for c in nbformat.read(page, as_version=4).cells if c.cell_type == "code"]
    ok = 0
    for cell in code:
        if json.dumps(cell.outputs, sort_keys=True) in originals.get(cell.source, []):
            ok += 1
        else:
            print("  DIFFERENT:", cell.source.splitlines()[0][:80])
    print(f"{page.relative_to(site)}: {ok}/{len(code)} code blocks identical to the notebooks")
