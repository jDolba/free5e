"""Free5e localization tooling (local scaffold, stdlib only).

Commands are exposed through ``python3 -m free5e_l10n`` (see ``cli.py``) and the
repository ``Makefile``. Nothing in this package translates text; it inventories,
validates and builds what is in the repository.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

__version__ = "0.1.0"


def repo_root() -> Path:
    """Return the repository root (directory containing ``.git``)."""
    env = os.environ.get("FREE5E_REPO_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / ".git").exists() and (parent / "TRANSLATION_GUIDE.md").exists():
            return parent
    out = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True
    )
    return Path(out.stdout.strip())
