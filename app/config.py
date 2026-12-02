"""Centralized configuration and path resolution for DurgCourtManager.

Supports both:
- Frozen desktop mode (PyInstaller): data dirs (`Database/`, `Reports/`) live next to the executable.
- Dev / Server mode: data dirs live under `<project_root>/DurgCourtManager/` (or `DURG_COURT_DATA_DIR` if set).
"""

from __future__ import annotations

import os
import sys
from pathlib import Path


def is_frozen() -> bool:
    """Return True when running inside a PyInstaller bundle."""
    return bool(getattr(sys, "frozen", False))


def get_bundle_dir() -> Path:
    """Return the directory containing bundled read-only assets (templates, static)."""
    if is_frozen() and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "app"
    return Path(__file__).resolve().parent


def get_data_root() -> Path:
    """Return the root directory where `Database/` and `Reports/` are stored."""
    env_dir = os.getenv("DURG_COURT_DATA_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()

    if is_frozen():
        # In frozen mode, store Database/ and Reports/ next to the executable.
        # On macOS .app bundles, sys.executable is inside *.app/Contents/MacOS/,
        # so if we're inside Contents/MacOS, step up to the folder containing the .app.
        exe_dir = Path(sys.executable).resolve().parent
        if exe_dir.name == "MacOS" and exe_dir.parent.name == "Contents":
            return exe_dir.parent.parent.parent
        return exe_dir

    # In dev/server mode, use <project_root>/DurgCourtManager
    project_root = Path(__file__).resolve().parent.parent
    return project_root / "DurgCourtManager"


DATA_ROOT: Path = get_data_root()
DATABASE_DIR: Path = DATA_ROOT / "Database"
REPORTS_DIR: Path = DATA_ROOT / "Reports"
TEMPLATES_DIR: Path = get_bundle_dir() / "templates"


def ensure_directories() -> None:
    """Ensure Database/ and Reports/ directories exist."""
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def get_database_url() -> str:
    """Return SQLAlchemy database URL.

    Uses `DATABASE_URL` env var if provided (e.g. mysql+pymysql://...),
    otherwise defaults to local SQLite at `DurgCourtManager/Database/durg_court.db`.
    """
    env_url = os.getenv("DATABASE_URL")
    if env_url:
        return env_url
    ensure_directories()
    db_path = DATABASE_DIR / "durg_court.db"
    return f"sqlite:///{db_path}"
