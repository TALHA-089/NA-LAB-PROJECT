"""Project paths, resolved from this file so the app works from any working directory.

The PIS_RESULTS_DIR and PIS_REPORT_DIR environment variables override the results and
report folders. They exist so the UI tests can simulate missing files; normal use never
needs them.
"""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"


def results_dir() -> Path:
    return Path(os.environ.get("PIS_RESULTS_DIR", ROOT / "results"))


def figures_dir() -> Path:
    return results_dir() / "figures"


def report_dir() -> Path:
    return Path(os.environ.get("PIS_REPORT_DIR", ROOT / "report"))
