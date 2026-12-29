"""Free, offline bridge: Rhubarb cues -> OpenFaceFX curves -> SIMULazionario frame timeline.

Requires the external Rhubarb executable and the openfacefx Python package.
No paid API, model download, or network access is needed at render time.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

# OpenFaceFX's Rhubarb retarget preset uses the same canonical cue labels.
CHANNEL_TO_SPRITE = {
    "sil": "REST", "PP": "CLOSED", "FF": "TEETH_LIP", "TH": "TONGUE_FORWARD",
    "DD": "TONGUE", "kk": "BACK_TONGUE", "CH": "ROUND_CH",
    "SS": "SIBILANT", "nn": "TONGUE", "RR": "TONGUE",
    "aa": "OPEN_A", "E": "OPEN_E", "I": "NARROW_I",
    "O": "ROUND_O", "U": "ROUND_U",
}


def load_rhubarb_cues(path: str | Path) -> list[dict[str, Any]]:
    """Read Rhubarb JSON cue intervals and validate their time contract."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cues = data.get("mouthCues")
    if not isinstance(cues, list):
        raise ValueError("Rhubarb JSON must contain a mouthCues list")
    result = []
    previous_start = -math.inf
    previous_end = 0.0
    for cue in cues:
        start, end = float(cue["start"]), float(cue["end"])
        shape = str(cue["value"]).upper()
        if (not math.isfinite(start) or not math.isfinite(end)
                or start < 0 or end <= start):
            raise ValueError(f"Invalid Rhubarb cue interval: {cue!r}")
        if start + 1e-6 < previous_start:
            raise ValueError("Rhubarb cues are not ordered by start time")
        if start + 1e-6 < previous_end:
            raise ValueError("Rhubarb cue intervals overlap")
        if not shape or len(shape) != 1:
            raise ValueError(f"Unsupported Rhubarb mouth cue: {shape!r}")
        result.append({"start": start, "end": end, "rhubarb_shape": shape})
        previous_start = start
        previous_end = end
    return result


def _sample(keys: list[list[float]], time_s: float) -> float:
    if not keys:
        return 0.0
    if time_s <= float(keys[0][0]):
        return float(keys[0][1])
    for left, right in zip(keys, keys[1:]):
        t0, v0 = float(left[0]), float(left[1])
        t1, v1 = float(right[0]), float(right[1])
        if t0 <= time_s <= t1:
            if t1 <= t0:
                return v1
            alpha = (time_s - t0) / (t1 - t0)
            return v0 + (v1 - v0) * alpha
    return float(keys[-1][1])


def load_openfacefx_channels(path: str | Path) -> tuple[float, dict[str, list[list[float]]]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format") != "openfacefx.track" or data.get("version") != 1:
        raise ValueError("Unexpected OpenFaceFX track format/version")
    duration = float(data.get("duration", 0))
    channels = {
        str(channel["name"]): channel.get("keys", [])
        for channel in data.get("channels", [])
    }
    if duration <= 0:
        raise ValueError("OpenFaceFX track duration must be positive")
    return duration, channels


def build_frame_timeline(
    cues: list[dict[str, Any]],
    duration: float,
    channels: dict[str, list[list[float]]],
    fps: int = 24,
) -> dict[str, Any]:
    """Sample the smoothed curve on an exact frame clock; frames never drift."""
    if fps < 1 or fps > 120:
        raise ValueError("fps must be between 1 and 120")
    frame_count = max(1, math.ceil(duration * fps))
    frames = []
    viseme_names = [name for name in CHANNEL_TO_SPRITE if name in channels]
    for index in range(frame_count):
        timestamp = min(index / fps, duration)
        weights = {
            name: round(max(0.0, min(1.0, _sample(channels[name], timestamp))), 4)
            for name in viseme_names
        }
        active = max(weights, key=weights.get) if weights else "sil"
        # Rhubarb cue remains attached as an audit/debug layer, not a second solver.
        cue = next((c for c in cues if c["start"] <= timestamp < c["end"]), None)
        frames.append({
            "frame": index,
            "time_seconds": round(timestamp, 6),
            "viseme": active,
            "sprite": CHANNEL_TO_SPRITE.get(active, "REST"),
            "weights": weights,
            "rhubarb_shape": cue["rhubarb_shape"] if cue else "X",
        })
    return {
        "format": "simulazionario.mouth_frames",
        "version": 1,
        "fps": fps,
        "duration_seconds": round(duration, 6),
        "frame_count": frame_count,
        "timeline_source": "Rhubarb timestamp cues -> OpenFaceFX coarticulated curves",
        "sync_status": "TIMECODED_ENGINE_OUTPUT_NOT_VISUALLY_APPROVED",
        "frames": frames,
    }


def run_pipeline(
    audio: Path,
    output_dir: Path,
    rhubarb: str = "rhubarb",
    python_executable: str = sys.executable,
    recognizer: str = "phonetic",
    transcript: Path | None = None,
    fps: int = 24,
) -> dict[str, Path]:
    """Run both free engines and create auditable intermediate + frame files."""
    if not audio.is_file():
        raise FileNotFoundError(audio)
    rhubarb_bin = shutil.which(rhubarb) if not Path(rhubarb).is_file() else str(Path(rhubarb))
    if not rhubarb_bin:
        raise FileNotFoundError("Rhubarb executable not found; install it or pass --rhubarb")
    output_dir.mkdir(parents=True, exist_ok=True)
    cue_file = output_dir / "rhubarb_cues.json"
    track_file = output_dir / "openfacefx_track.json"
    frame_file = output_dir / "mouth_frames.json"
    prepared_audio = audio
    if audio.suffix.lower() not in {".wav", ".ogg"}:
        ffmpeg_bin = shutil.which("ffmpeg")
        if not ffmpeg_bin:
            raise FileNotFoundError(
                "Rhubarb accepts WAV/OGG here; install free FFmpeg to convert MP3/OPUS automatically"
            )
        prepared_audio = output_dir / "audio_for_rhubarb.wav"
        subprocess.run(
            [ffmpeg_bin, "-y", "-i", str(audio), "-vn", "-ac", "1",
             "-ar", "16000", "-c:a", "pcm_s16le", str(prepared_audio)],
            check=True, capture_output=True, text=True,
        )

    cmd = [rhubarb_bin, "--recognizer", recognizer, "--exportFormat", "json",
           "--output", str(cue_file)]
    if transcript is not None:
        if not transcript.is_file():
            raise FileNotFoundError(transcript)
        cmd.extend(["--dialogFile", str(transcript)])
    cmd.append(str(prepared_audio))
    subprocess.run(cmd, check=True, capture_output=True, text=True)

    # Rhubarb cue JSON is imported by OpenFaceFX; its coarticulation pass creates
    # smooth shared viseme curves. The audio recognizer is not run a second time.
    subprocess.run(
        [python_executable, "-m", "openfacefx", "from-cues", str(cue_file),
         "--coarticulate", "-o", str(track_file)],
        check=True, capture_output=True, text=True,
    )
    cues = load_rhubarb_cues(cue_file)
    duration, channels = load_openfacefx_channels(track_file)
    timeline = build_frame_timeline(cues, duration, channels, fps)
    frame_file.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    outputs = {"rhubarb": cue_file, "openfacefx": track_file, "frames": frame_file}
    if prepared_audio != audio:
        outputs["converted_audio"] = prepared_audio
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Rhubarb + OpenFaceFX offline lip-sync bridge")
    parser.add_argument("--audio", required=True, type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--rhubarb", default="rhubarb")
    parser.add_argument("--python", default=sys.executable, help="Python that has openfacefx installed")
    parser.add_argument("--recognizer", choices=("phonetic", "pocketSphinx"), default="phonetic")
    parser.add_argument("--transcript", type=Path, help="UTF-8 script; useful with English PocketSphinx")
    parser.add_argument("--fps", type=int, default=24)
    args = parser.parse_args()
    outputs = run_pipeline(args.audio, args.outdir, args.rhubarb, args.python,
                           args.recognizer, args.transcript, args.fps)
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
