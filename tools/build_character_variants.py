#!/usr/bin/env python3
"""Build non-destructive camera-zoom variants from approved local character references.

Uses files from the checked-out commit (not mutable raw/main URLs), verifies each
master exists, and writes derivatives only under tools/variants. Originals are
never edited.
"""
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parent
BUILD_VERSION = "canonical-tranfy-master-pinned-v3"
OUT = ROOT / "variants"
MASTERS = {
    "DONROPLI_IVO": "assets/characters/DONROPLI_IVO/IMG_20261128_055355.jpg",
    "ELENA_ARUTTOB": "assets/characters/ELENA_ARUTTOB/elena.jpeg",
    "ERMAO_VONTRY": "assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg",
    "GEORGE_COLOMBO": "assets/characters/GEORGE_COLOMBO/colomboG.jpeg",
    "GIPO": "assets/characters/GIPO/Gipo (steam).jpeg",
    "STEFAN_INHO": "assets/characters/STEFAN_INHO/inho.jpeg",
}
REMOTE_MASTERS = {
    "LA_TRANFA_DI_SPADE": "https://raw.githubusercontent.com/GIPO1980/TranfyLAPdance/b7b51038fc734487dd7dbda378110fc3c256f3ab/TRANFY.jpg",
}
PENDING_REFERENCES = {
    "FERNAN_DALIO": {
        "path": "assets/characters/FERNAN_DALIO/rayDalio.jpeg",
        "reason": "provisional reference with hair on crown; approved first-layout master not archived",
    },
}
ZOOMS = (("ZOOM_OUT_085", 0.85), ("ZOOM_IN_115", 1.15), ("ZOOM_IN_130", 1.30))


def render_zoom(src, factor):
    w, h = src.size
    if factor > 1:
        nw, nh = round(w / factor), round(h / factor)
        left, top = (w - nw) // 2, (h - nh) // 2
        return src.crop((left, top, left + nw, top + nh)).resize((w, h), Image.Resampling.LANCZOS)
    bg = src.resize((w, h), Image.Resampling.LANCZOS).filter(
        ImageFilter.GaussianBlur(max(8, round(min(w, h) * 0.025)))
    )
    nw, nh = round(w * factor), round(h * factor)
    fg = src.resize((nw, nh), Image.Resampling.LANCZOS)
    bg.paste(fg, ((w - nw) // 2, (h - nh) // 2))
    return bg


def build_variants():
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, relative_path in MASTERS.items():
        master_path = REPO_ROOT / relative_path
        if not master_path.is_file():
            raise FileNotFoundError(f"Canonical master missing for {name}: {relative_path}")
        with Image.open(master_path) as source:
            master = source.convert("RGB")
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        ext = master_path.suffix.lower().lstrip(".")
        master.save(folder / f"{name}_MASTER_COPY.{ext}", quality=95)
        for label, factor in ZOOMS:
            render_zoom(master, factor).save(folder / f"{name}_{label}.{ext}", quality=94)
        total += 1 + len(ZOOMS)
        print(f"OK {name}: master copy + {len(ZOOMS)} zoom variants ({master.width}x{master.height})")
    for name, source_url in REMOTE_MASTERS.items():
        with urlopen(source_url, timeout=30) as response:
            payload = response.read()
        with Image.open(BytesIO(payload)) as source:
            master = source.convert("RGB")
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        master.save(folder / f"{name}_MASTER_COPY.jpg", quality=95)
        for label, factor in ZOOMS:
            render_zoom(master, factor).save(folder / f"{name}_{label}.jpg", quality=94)
        total += 1 + len(ZOOMS)
        print(f"OK {name}: pinned external canonical master + {len(ZOOMS)} zoom variants ({master.width}x{master.height})")
    for name, pending in PENDING_REFERENCES.items():
        print(f"SKIP {name}: {pending['reason']} ({pending['path']})")
    print(f"Completed: {len(MASTERS) + len(REMOTE_MASTERS)} canonical-reference characters, {total} non-destructive variants; {len(PENDING_REFERENCES)} visual master pending")
    return total


def main():
    build_variants()


if __name__ == "__main__":
    main()
