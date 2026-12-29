"""Hedra v3 Character-3 adapter for SIMULazionario.

Paid generation is deliberately opt-in. The existing deterministic COMBO
renderer remains the correct path for a numbered storyboard sequence.
Character-3 accepts one start image plus driving audio; it does not ingest a
multi-frame storyboard as a frame-by-frame timeline.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

import requests

API_BASE = "https://api.hedra.com/v3"
DEFAULT_MODEL = "hedra-character-3"
ALLOWED_RESOLUTIONS = {"540p", "720p", "1080p"}
ALLOWED_ASPECT_RATIOS = {"1:1", "4:3", "3:4", "16:9", "9:16", "9:21", "21:9"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_AUDIO_BYTES = 100 * 1024 * 1024
MAX_AUDIO_SECONDS = 600


def _headers(api_key: str) -> dict[str, str]:
    if not api_key or ":" not in api_key:
        raise ValueError("HEDRA_API_KEY must contain the Hedra key_id:secret value")
    return {"Authorization": f"Key {api_key}"}


def validate_inputs(image: str | Path, audio: str | Path, resolution: str, aspect_ratio: str) -> tuple[Path, Path]:
    image_path, audio_path = Path(image), Path(audio)
    if not image_path.is_file() or image_path.stat().st_size == 0:
        raise FileNotFoundError(f"Start image not found or empty: {image_path}")
    if not audio_path.is_file() or audio_path.stat().st_size == 0:
        raise FileNotFoundError(f"Driving audio not found or empty: {audio_path}")
    if image_path.stat().st_size > MAX_IMAGE_BYTES:
        raise ValueError("Hedra Character-3 start image exceeds the documented 10 MiB limit")
    if audio_path.stat().st_size > MAX_AUDIO_BYTES:
        raise ValueError("Driving audio exceeds the documented 100 MiB limit")
    if resolution not in ALLOWED_RESOLUTIONS:
        raise ValueError(f"resolution must be one of {sorted(ALLOWED_RESOLUTIONS)}")
    if aspect_ratio not in ALLOWED_ASPECT_RATIOS:
        raise ValueError(f"aspect_ratio must be one of {sorted(ALLOWED_ASPECT_RATIOS)}")
    return image_path, audio_path


class HedraV3Client:
    """Small REST adapter; uses the documented v3 asynchronous job lifecycle."""

    def __init__(self, api_key: str | None = None, session: Any = requests, timeout: int = 60):
        self.api_key = api_key or os.environ.get("HEDRA_API_KEY", "")
        self.headers = _headers(self.api_key)
        self.session = session
        self.timeout = timeout

    def _json(self, response: Any) -> dict:
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            raise RuntimeError("Unexpected Hedra API response: expected JSON object")
        return data

    def upload(self, path: str | Path) -> str:
        source = Path(path)
        with source.open("rb") as stream:
            response = self.session.post(
                f"{API_BASE}/files", headers=self.headers,
                files={"file": (source.name, stream)}, timeout=self.timeout,
            )
        data = self._json(response)
        url = data.get("url")
        if not isinstance(url, str) or not url.startswith("https://"):
            raise RuntimeError("Hedra upload did not return an HTTPS file handle")
        # Hedra upload handles expire; callers must submit immediately.
        return url

    def estimate(
        self, image_url: str, audio_url: str, prompt: str,
        resolution: str = "540p", aspect_ratio: str = "16:9",
    ) -> dict:
        payload = {"input": {
            "prompt": prompt,
            "start_image": {"source": "url", "url": image_url},
            "audio": {"source": "url", "url": audio_url},
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
        }}
        response = self.session.post(
            f"{API_BASE}/models/{DEFAULT_MODEL}/estimate",
            headers={**self.headers, "Content-Type": "application/json"},
            json=payload, timeout=self.timeout,
        )
        return self._json(response)

    def submit(
        self, image_url: str, audio_url: str, prompt: str,
        resolution: str = "540p", aspect_ratio: str = "16:9",
    ) -> str:
        payload = {"input": {
            "prompt": prompt,
            "start_image": {"source": "url", "url": image_url},
            "audio": {"source": "url", "url": audio_url},
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
        }}
        response = self.session.post(
            f"{API_BASE}/models/{DEFAULT_MODEL}",
            headers={**self.headers, "Content-Type": "application/json"},
            json=payload, timeout=self.timeout,
        )
        data = self._json(response)
        job_id = data.get("job_id")
        if not isinstance(job_id, str) or not job_id.startswith("job_"):
            raise RuntimeError("Hedra did not return a valid asynchronous job_id")
        return job_id

    def wait(self, job_id: str, poll_seconds: int = 5, timeout_seconds: int = 3600) -> dict:
        deadline = time.monotonic() + timeout_seconds
        while time.monotonic() < deadline:
            response = self.session.get(
                f"{API_BASE}/jobs/{job_id}/status", headers=self.headers,
                timeout=self.timeout,
            )
            status_data = self._json(response)
            status = status_data.get("status")
            if status == "FAILED":
                raise RuntimeError(f"Hedra job failed: {status_data}")
            if status == "COMPLETED":
                result = self.session.get(
                    f"{API_BASE}/jobs/{job_id}", headers=self.headers,
                    timeout=self.timeout,
                )
                return self._json(result)
            if status not in {"IN_QUEUE", "IN_PROGRESS"}:
                raise RuntimeError(f"Unexpected Hedra job status: {status!r}")
            time.sleep(poll_seconds)
        raise TimeoutError(f"Hedra job {job_id} is still running; resume polling, do not resubmit")

    def download_output(self, result: dict, destination: str | Path) -> Path:
        outputs = result.get("outputs") or []
        output = next((item for item in outputs if item.get("status") == "COMPLETED"), None)
        if not output or not output.get("url"):
            raise RuntimeError("Hedra job has no completed downloadable output")
        target = Path(destination)
        target.parent.mkdir(parents=True, exist_ok=True)
        with self.session.get(output["url"], stream=True, timeout=self.timeout) as response:
            response.raise_for_status()
            with target.open("wb") as stream:
                for chunk in response.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        stream.write(chunk)
        if not target.is_file() or target.stat().st_size < 1024:
            raise RuntimeError("Downloaded Hedra video is missing or too small")
        return target


def transcode_to_simulazionario_360p(source: str | Path, destination: str | Path, ffmpeg: str = "ffmpeg") -> Path:
    """Downscale provider output to the mandatory 640x360 H.264/AAC MP4 standard."""
    executable = shutil.which(ffmpeg)
    if not executable:
        raise FileNotFoundError("FFmpeg is required to produce the SIMULazionario 360p master")
    src, dst = Path(source), Path(destination)
    if not src.is_file():
        raise FileNotFoundError(src)
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([
        executable, "-y", "-i", str(src), "-vf",
        "scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
        "-b:a", "128k", "-movflags", "+faststart", str(dst),
    ], check=True, capture_output=True, text=True)
    with dst.open("rb") as stream:
        if stream.read(8)[4:8] != b"ftyp":
            raise RuntimeError("Transcoded output is not a valid MP4")
    return dst


def estimate_character_video(
    image: str | Path, audio: str | Path, prompt: str,
    *, resolution: str = "540p", aspect_ratio: str = "16:9",
    client: HedraV3Client | None = None,
) -> dict:
    """Upload temporary inputs and return a non-billable live estimate only."""
    image_path, audio_path = validate_inputs(image, audio, resolution, aspect_ratio)
    api = client or HedraV3Client()
    image_url = api.upload(image_path)
    audio_url = api.upload(audio_path)
    return api.estimate(image_url, audio_url, prompt, resolution, aspect_ratio)


def generate_character_video(
    image: str | Path, audio: str | Path, output: str | Path, prompt: str,
    *, resolution: str = "540p", aspect_ratio: str = "16:9",
    confirm_paid: bool = False, client: HedraV3Client | None = None,
) -> dict:
    """Estimate, then submit only when the caller explicitly confirms payment."""
    image_path, audio_path = validate_inputs(image, audio, resolution, aspect_ratio)
    if not confirm_paid:
        raise PermissionError("Paid Hedra generation is disabled. Run --estimate-only and explicitly confirm the charge first.")
    api = client or HedraV3Client()
    image_url = api.upload(image_path)
    audio_url = api.upload(audio_path)
    estimate = api.estimate(image_url, audio_url, prompt, resolution, aspect_ratio)
    job_id = api.submit(image_url, audio_url, prompt, resolution, aspect_ratio)
    result = api.wait(job_id)
    raw_path = Path(output).with_suffix(".hedra-source.mp4")
    api.download_output(result, raw_path)
    final_path = transcode_to_simulazionario_360p(raw_path, output)
    return {"job_id": job_id, "estimate": estimate, "source_video": str(raw_path), "video_360p": str(final_path)}


def main() -> None:
    parser = argparse.ArgumentParser(description="Hedra v3 Character-3 audio-driven character video")
    parser.add_argument("--image", required=True, type=Path)
    parser.add_argument("--audio", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--resolution", choices=sorted(ALLOWED_RESOLUTIONS), default="540p")
    parser.add_argument("--aspect-ratio", choices=sorted(ALLOWED_ASPECT_RATIOS), default="16:9")
    parser.add_argument("--estimate-only", action="store_true", help="Upload inputs and request a non-billable estimate; do not generate")
    parser.add_argument("--confirm-paid", action="store_true", help="Explicitly authorize billable generation after reviewing the live estimate")
    args = parser.parse_args()
    validate_inputs(args.image, args.audio, args.resolution, args.aspect_ratio)
    if args.estimate_only or not args.confirm_paid:
        estimate = estimate_character_video(
            args.image, args.audio, args.prompt,
            resolution=args.resolution, aspect_ratio=args.aspect_ratio,
        )
        print({"estimate_only": True, "estimate": estimate})
        if not args.confirm_paid:
            print("No video job submitted. Review the live estimate, then rerun with --confirm-paid to authorize generation.")
            return
    result = generate_character_video(
        args.image, args.audio, args.output, args.prompt,
        resolution=args.resolution, aspect_ratio=args.aspect_ratio,
        confirm_paid=True,
    )
    print(result)


if __name__ == "__main__":
    main()
