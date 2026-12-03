"""Run all analysis notebooks in order from the project root (Restart Kernel -> Run All equivalent).

Usage (from project root):  python src/run_notebooks.py
Requires: jupyter (nbconvert). Executes in place so outputs are saved inside the notebooks.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDER = [
    "01_ingest_profile.ipynb",
    "02_clean.ipynb",
    "03_transform_eda.ipynb",
    "04_inference_tests.ipynb",
    "05_models.ipynb",
]


def main() -> None:
    for name in ORDER:
        nb = ROOT / "notebooks" / name
        if not nb.exists():
            print("skip (not created yet):", name)
            continue
        print("running", name)
        subprocess.run(
            [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook",
             "--execute", "--inplace", str(nb)],
            check=True, cwd=ROOT / "notebooks",
        )
    print("done")


if __name__ == "__main__":
    main()
