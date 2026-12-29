"""Non-destructive audit of canonical character master references.

Local masters are fingerprinted without modification. Pinned external masters are
reported as references only; this audit deliberately does not download them.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
from pathlib import Path
import sys
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from assets.animation.engine import CHARACTERS
STYLE_CONTRACT = ROOT / "assets/animation/CHARACTER_STYLE_HARMONIZATION.md"


def image_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data.startswith(b"\xff\xd8"):
        i = 2
        sof = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}
        while i < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                break
            marker = data[i]
            i += 1
            if marker in {0xD8, 0xD9, 0x01, *range(0xD0, 0xD8)}:
                continue
            if i + 2 > len(data):
                break
            length = int.from_bytes(data[i:i + 2], "big")
            if length < 2 or i + length > len(data):
                break
            if marker in sof and length >= 7:
                height, width = struct.unpack(">HH", data[i + 3:i + 7])
                return width, height
            i += length
    raise ValueError(f"Unsupported or malformed master image: {path}")


def _is_pinned_external_image(reference: str) -> bool:
    parsed = urlparse(reference)
    parts = parsed.path.strip("/").split("/")
    return (
        parsed.scheme == "https"
        and parsed.netloc == "raw.githubusercontent.com"
        and len(parts) >= 4
        and bool(re.fullmatch(r"[0-9a-f]{40}", parts[2]))
    )


def audit_character_assets() -> dict:
    if not STYLE_CONTRACT.is_file():
        raise FileNotFoundError(STYLE_CONTRACT)
    items = []
    for name, profile in CHARACTERS.items():
        reference = str(profile["reference"])
        common = {
            "character": name,
            "market_index": profile.get("index"),
            "reference_status": profile.get("reference_status", "APPROVED_MASTER"),
            "master_approved": profile.get("master_approved", True),
            "master_reference": reference,
            "master_policy": "READ_ONLY_NO_STYLIZATION",
        }
        if reference.startswith(("https://", "http://")):
            if profile.get("reference_status") != "CANONICAL_EXTERNAL_MASTER" or not _is_pinned_external_image(reference):
                raise ValueError(f"{name}: external master must be a pinned raw.githubusercontent.com URL")
            items.append({
                **common,
                "reference_kind": "PINNED_EXTERNAL_URL",
                "verification": "URL_PINNED_NOT_FETCHED",
                "sha256": None,
                "bytes": None,
                "width": None,
                "height": None,
            })
            continue

        path = ROOT / reference
        if not path.is_file():
            raise FileNotFoundError(f"{name}: canonical master missing: {reference}")
        raw = path.read_bytes()
        width, height = image_dimensions(path)
        items.append({
            **common,
            "reference_kind": "LOCAL_FILE",
            "verification": "LOCAL_FILE_HASHED",
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
            "width": width,
            "height": height,
        })
    return {
        "schema": "simulazionario.character_master_audit",
        "version": 1,
        "style_contract": str(STYLE_CONTRACT.relative_to(ROOT)),
        "characters_count": len(items),
        "status": "ASSET_REFERENCE_AUDIT_ONLY_NOT_ARTISTIC_STYLE_APPROVAL",
        "assets": items,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    report = audit_character_assets()
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + chr(10)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
