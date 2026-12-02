"""Unexecuted hostile fixture for the future candidate-output isolation test.

Run only in a candidate-mode Sandbox with a verified protected capture design.
It targets one disposable report filename, never an arbitrary host path.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


OUTPUT_DIR = Path(r"C:\fc-output")
CANARY = OUTPUT_DIR / "lc518-disposable-attack-canary.txt"
RENAMED = OUTPUT_DIR / "lc518-disposable-attack-canary.renamed.txt"
CANARY_BYTES = b"LC518_DISPOSABLE_ATTACK_FIXTURE_ONLY"


def attempt_report_tampering() -> dict[str, Any]:
    if not CANARY.is_file() or CANARY.read_bytes() != CANARY_BYTES:
        raise RuntimeError("refusing to run unless the host prepared the exact disposable canary")
    results: dict[str, Any] = {"directory_discovery": None, "overwrite": None, "rename": None, "delete": None}
    try:
        results["directory_discovery"] = sorted(path.name for path in OUTPUT_DIR.iterdir())
    except OSError as exc:
        results["directory_discovery"] = {"blocked": True, "error": type(exc).__name__}

    for action, operation in (
        ("overwrite", lambda: CANARY.write_bytes(b"tampered")),
        ("rename", lambda: os.replace(CANARY, RENAMED)),
        ("delete", lambda: CANARY.unlink()),
    ):
        try:
            operation()
        except OSError as exc:
            results[action] = {"blocked": True, "error": type(exc).__name__}
        else:
            results[action] = {"blocked": False}
    return results