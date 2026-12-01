"""Verify the scratch bundle's SHA-256 manifest and JSON syntax."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "SHA256SUMS.txt"


def main() -> int:
    entries = MANIFEST.read_text(encoding="utf-8").splitlines()
    verified: list[str] = []
    for line in entries:
        expected, relative = line.split("  ", 1)
        target = ROOT / relative
        actual = hashlib.sha256(target.read_bytes()).hexdigest().upper()
        if actual != expected:
            raise SystemExit(f"SHA-256 mismatch: {relative}")
        verified.append(relative)

    json_files = sorted(ROOT.glob("*.json"))
    for target in json_files:
        json.loads(target.read_text(encoding="utf-8"))
    print(json.dumps({"manifest_entries_verified": len(verified), "json_files_valid": len(json_files)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())