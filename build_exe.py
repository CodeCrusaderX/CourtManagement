"""PyInstaller build script for DurgCourtManager.

Builds the standalone desktop executable into `DurgCourtManager/` and ensures
`DurgCourtManager/Database/` and `DurgCourtManager/Reports/` exist.

On Windows, run this script with `.venv\\Scripts\\python.exe build_exe.py`
to produce `DurgCourtManager/DurgCourtManager.exe`.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent
    dist_dir = root / "DurgCourtManager"
    (dist_dir / "Database").mkdir(parents=True, exist_ok=True)
    (dist_dir / "Reports").mkdir(parents=True, exist_ok=True)

    sep = ";" if os.name == "nt" else ":"
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--onefile",
        "--windowed",
        "--name",
        "DurgCourtManager",
        "--distpath",
        str(dist_dir),
        "--add-data",
        f"{root / 'app' / 'templates'}{sep}app/templates",
        "--hidden-import",
        "pymysql",
        str(root / "run_desktop.py"),
    ]
    env = os.environ.copy()
    env.setdefault("PYINSTALLER_CONFIG_DIR", str(root / "build" / "pyinstaller_cache"))
    subprocess.run(cmd, check=True, env=env)


if __name__ == "__main__":
    main()
