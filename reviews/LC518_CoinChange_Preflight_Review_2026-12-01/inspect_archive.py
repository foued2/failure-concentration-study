"""Read-only structural inspection of the pinned D64/H80 archive."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path


EXPECTED_ARCHIVE_SHA256 = "6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2"
ARCHIVE = Path(r"C:\Users\pakla\Downloads\lc518-bank-run-41591572358-1-preserved-2026-11-21.zip")
MEMBERS = (
    "bank/diagnostic_bank.json",
    "bank/diagnostic_oracle_outputs.json",
    "bank/heldout_bank.json",
    "bank/heldout_oracle_outputs.json",
)


def shape(value: object) -> object:
    if isinstance(value, dict):
        return {
            "type": "object",
            "keys": sorted(value),
            "fields": {
                str(key): shape(child)
                for key, child in value.items()
                if isinstance(child, (dict, list))
            },
        }
    if isinstance(value, list):
        result = {"type": "array", "length": len(value)}
        if value:
            first = value[0]
            result["first_item"] = (
                {"type": "object", "keys": sorted(first)}
                if isinstance(first, dict)
                else {"type": type(first).__name__}
            )
        return result
    return {"type": type(value).__name__}


def main() -> int:
    data = ARCHIVE.read_bytes()
    archive_hash = hashlib.sha256(data).hexdigest()
    if archive_hash != EXPECTED_ARCHIVE_SHA256:
        raise SystemExit(f"archive SHA-256 mismatch: {archive_hash}")

    report: dict[str, object] = {
        "archive_bytes": len(data),
        "archive_sha256": archive_hash,
        "members": {},
    }
    with zipfile.ZipFile(ARCHIVE) as archive:
        for name in MEMBERS:
            member_bytes = archive.read(name)
            value = json.loads(member_bytes)
            report["members"][name] = {
                "bytes": len(member_bytes),
                "sha256": hashlib.sha256(member_bytes).hexdigest(),
                "shape": shape(value),
            }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())