#!/usr/bin/env python3
"""Bootstrap the local M15 metadata database and verify the configured MEGA root.

This script is deliberately non-destructive. It creates the local SQLite
schema and, if the configured parent exists, creates only the exact approved
archive root when missing. It does not acquire market data or upload files.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = (
    Path.home()
    / "storage/shared/Documents/SIMULazionario/ARCHIVIO STORICO"
    / "market_fabric/market_fabric.sqlite3"
)
DEFAULT_MEGA_ROOT = "mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE"


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, text=True, capture_output=True, check=False)


def verify_mega_root(remote_root: str) -> dict[str, object]:
    if not shutil.which("rclone"):
        raise RuntimeError("rclone_not_installed")
    remotes = _run(["rclone", "listremotes"])
    if remotes.returncode != 0:
        raise RuntimeError("rclone_listremotes_failed")
    remote_names = {line.strip() for line in remotes.stdout.splitlines() if line.strip()}
    if "mega:" not in remote_names:
        raise RuntimeError("mega_remote_not_configured")

    if ":" not in remote_root:
        raise RuntimeError("invalid_remote_path")
    remote_name, remote_path = remote_root.split(":", 1)
    if remote_name + ":" != "mega:" or remote_path.strip("/") != "DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE":
        raise RuntimeError("remote_path_outside_approved_root")

    parent = "mega:DATA"
    listing = _run(["rclone", "lsf", "--dirs-only", parent])
    if listing.returncode != 0:
        raise RuntimeError("mega_parent_unavailable_or_unreadable")

    expected_dir = "SIMULAZIONARIO_EVIDENZE_CERTIFICATE/"
    created = False
    if expected_dir not in {line.strip() for line in listing.stdout.splitlines()}:
        mkdir = _run(["rclone", "mkdir", remote_root])
        if mkdir.returncode != 0:
            raise RuntimeError("mega_root_creation_failed")
        created = True

    verify = _run(["rclone", "lsf", "--dirs-only", remote_root])
    if verify.returncode != 0:
        raise RuntimeError("mega_root_readback_failed")
    return {
        "remote_root": remote_root,
        "parent_readable": True,
        "root_created": created,
        "root_readable": True,
        "remote_objects_listed": len([x for x in verify.stdout.splitlines() if x.strip()]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default=str(DEFAULT_DB))
    parser.add_argument("--mega-root", default=DEFAULT_MEGA_ROOT)
    parser.add_argument("--skip-mega-check", action="store_true")
    args = parser.parse_args()

    sys.path.insert(0, str(REPO_ROOT))
    from market_fabric_v2.storage_schema import initialize_database, verify_database

    database = Path(args.database).expanduser().resolve()
    now = datetime.now(timezone.utc).isoformat()
    created = initialize_database(database, installed_at=now)
    verified = verify_database(database)
    if not verified["valid"]:
        raise RuntimeError(f"local_schema_verification_failed:{verified}")

    result: dict[str, object] = {
        "status": "LOCAL_SCHEMA_READY",
        "database": str(database),
        "database_bytes": database.stat().st_size,
        "schema": created,
        "verification": verified,
        "market_data_acquired": False,
        "mega_upload_performed": False,
    }
    if not args.skip_mega_check:
        result["mega"] = verify_mega_root(args.mega_root)
    else:
        result["mega"] = {"status": "SKIPPED"}

    print(json.dumps(result, ensure_ascii=False, indent=2, default=list))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
