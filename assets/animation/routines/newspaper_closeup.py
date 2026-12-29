"""Render crisp, standalone newspaper close-up clips from the canonical SVG covers.

This deliberately keeps mastheads and headlines out of the generative video model:
the SVG artwork is rasterized directly and animated with a restrained camera move.
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable


def closeup_settings(duration_seconds: float = 1.6, fps: int = 24) -> dict:
    """Return validated, deterministic close-up render settings."""
    if duration_seconds <= 0:
        raise ValueError("duration_seconds must be positive")
    if fps < 1:
        raise ValueError("fps must be at least 1")
    return {"duration_seconds": float(duration_seconds), "fps": int(fps),
            "frame_count": max(1, round(duration_seconds * fps)),
            "width": 768, "height": 512}


def render_newspaper_closeup(
    svg_path: str | Path,
    output_path: str | Path,
    duration_seconds: float = 1.6,
    fps: int = 24,
) -> Path:
    """Create an MP4 close-up with readable original SVG artwork.

    Requires cairosvg, Pillow, imageio and imageio-ffmpeg (installed by Colab).
    The top of the newspaper is featured: exact masthead, main headline and
    chart remain crisp because no diffusion model redraws the lettering.
    """
    settings = closeup_settings(duration_seconds, fps)
    svg_path, output_path = Path(svg_path), Path(output_path)
    if not svg_path.is_file():
        raise FileNotFoundError(svg_path)

    import io
    import cairosvg
    import imageio.v2 as imageio
    from PIL import Image, ImageDraw, ImageFilter

    png = cairosvg.svg2png(url=str(svg_path), output_width=1080)
    paper = Image.open(io.BytesIO(png)).convert("RGB")
    # Focus on masthead and front-page headline; lower fine print is not needed.
    paper = paper.crop((0, 0, paper.width, int(paper.height * 0.76)))
    width, height = settings["width"], settings["height"]
    paper.thumbnail((650, 450), Image.Resampling.LANCZOS)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio.get_writer(
        str(output_path), fps=fps, codec="libx264",
        pixelformat="yuv420p", macro_block_size=1,
        ffmpeg_log_level="error",
    )
    try:
        for index in range(settings["frame_count"]):
            progress = index / max(1, settings["frame_count"] - 1)
            zoom = 1.0 + 0.055 * progress
            frame = Image.new("RGB", (width, height), "#17232d")
            draw = ImageDraw.Draw(frame)
            # Quiet studio surface with a subtle vignette-like central panel.
            draw.rounded_rectangle((24, 20, width - 24, height - 20),
                                   radius=18, fill="#243441")
            scaled = paper.resize(
                (max(1, int(paper.width * zoom)),
                 max(1, int(paper.height * zoom))),
                Image.Resampling.LANCZOS,
            )
            rotated = scaled.rotate(-1.0 + progress * 2.0,
                                    resample=Image.Resampling.BICUBIC,
                                    expand=True, fillcolor="#f2eee4")
            x = (width - rotated.width) // 2
            y = (height - rotated.height) // 2 + 5
            shadow = Image.new("RGBA", (rotated.width + 28, rotated.height + 28),
                               (0, 0, 0, 0))
            shadow_draw = ImageDraw.Draw(shadow)
            shadow_draw.rounded_rectangle(
                (12, 12, rotated.width + 16, rotated.height + 16),
                radius=5, fill=(0, 0, 0, 125),
            )
            shadow = shadow.filter(ImageFilter.GaussianBlur(9))
            frame_rgba = frame.convert("RGBA")
            frame_rgba.alpha_composite(shadow, (x - 14, y - 10))
            frame_rgba.paste(rotated, (x, y))
            writer.append_data(__import__("numpy").asarray(frame_rgba.convert("RGB")))
    finally:
        writer.close()

    if not output_path.is_file() or output_path.stat().st_size < 1024:
        raise RuntimeError(f"Close-up MP4 was not created correctly: {output_path}")
    with output_path.open("rb") as stream:
        if stream.read(8)[4:8] != b"ftyp":
            raise RuntimeError(f"Invalid MP4 container: {output_path}")
    return output_path
