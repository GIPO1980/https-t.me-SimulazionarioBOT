#!/usr/bin/env python3
"""Build a COMBO MP4 (H.264/AAC) and matching GIF from numbered PNG frames.

Frame creation/compositing is intentionally separate: use Pillow or OpenCV to
write frame_00001.png, frame_00002.png, ... into the input directory. The
original COMBO audio is delayed so it begins exactly on event_frame.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image


def frame_files(folder: Path) -> list[Path]:
    return sorted(folder.glob("frame_*.png"))


def probe_frames(frames: list[Path]) -> tuple[int, int]:
    if len(frames) < 2:
        raise ValueError("At least two frame_*.png files are required")
    with Image.open(frames[0]) as first:
        size = first.size
    for frame in frames[1:]:
        with Image.open(frame) as image:
            if image.size != size:
                raise ValueError(f"Inconsistent frame dimensions: {frame} is {image.size}, expected {size}")
    return size


def run(command: list[str]) -> None:
    subprocess.run(command, check=True)


def build_combo(
    frames_dir: Path,
    audio: Path,
    output_dir: Path,
    combo_name: str,
    event_frame: int,
    fps: int = 24,
    height: int = 360,
    ffmpeg: str = "ffmpeg",
) -> dict:
    executable = shutil.which(ffmpeg)
    if executable is None:
        raise RuntimeError(f"FFmpeg executable not found: {ffmpeg}")
    frames = frame_files(frames_dir)
    width, source_height = probe_frames(frames)
    if not audio.is_file():
        raise FileNotFoundError(audio)
    if not 0 <= event_frame < len(frames):
        raise ValueError("event_frame must be a zero-based frame index inside the sequence")
    if fps <= 0 or height <= 0:
        raise ValueError("fps and output height must be positive")

    output_dir.mkdir(parents=True, exist_ok=True)
    mp4 = output_dir / f"{combo_name}.mp4"
    gif = output_dir / f"{combo_name}.gif"
    manifest = output_dir / "manifest.json"
    duration = len(frames) / fps
    delay_ms = round(event_frame * 1000 / fps)
    pattern = frames_dir / "frame_%05d.png"

    run([
        executable, "-y", "-framerate", str(fps), "-i", str(pattern),
        "-i", str(audio),
        "-filter_complex", f"[1:a]adelay=delays={delay_ms}:all=1[a]",
        "-map", "0:v:0", "-map", "[a]",
        "-vf", f"scale=-2:{height}:flags=lanczos",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-t", f"{duration:.6f}", str(mp4),
    ])
    run([
        executable, "-y", "-i", str(mp4),
        "-vf", f"fps={fps},split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
        "-loop", "0", str(gif),
    ])

    data = {
        "combo": combo_name,
        "frame_count": len(frames),
        "fps": fps,
        "event_frame_zero_based": event_frame,
        "audio_delay_ms": delay_ms,
        "source_dimensions": [width, source_height],
        "output_height": height,
        "mp4": mp4.name,
        "gif": gif.name,
        "mp4_video_codec": "h264",
        "mp4_audio_codec": "aac",
        "audio_source": str(audio),
        "status": "RENDERED_PENDING_TECHNICAL_AND_VISUAL_QA",
    }
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames", type=Path, required=True, help="Folder with frame_00001.png, frame_00002.png, ...")
    parser.add_argument("--audio", type=Path, required=True, help="Original COMBO audio file")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--name", required=True, help="Output combo name, e.g. COMBO_ODDIOO")
    parser.add_argument("--event-frame", type=int, required=True, help="Zero-based frame where audio must start")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--height", type=int, default=360)
    args = parser.parse_args()
    result = build_combo(args.frames, args.audio, args.output, args.name, args.event_frame, args.fps, args.height)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
