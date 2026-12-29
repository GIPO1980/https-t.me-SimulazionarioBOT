"""Reusable, resumable production helpers for SIMULazionario."""
from __future__ import annotations
import hashlib, json, subprocess
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

CHARACTER_IDS = ("GIPO", "ELENA_ARUTTOB", "ERMAO_VONTRY", "DONROPLI_IVO", "FERNAN_DALIO", "GEORGE_COLOMBO", "STEFAN_INHO")

@dataclass
class StageRecord:
    name: str
    status: str
    updated_at: str
    outputs: list[str] = field(default_factory=list)
    detail: str = ""

class ProductionManifest:
    """Atomic JSON checkpoint so completed work survives Colab reconnections."""
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.data = {"schema_version": 1, "project": "SIMULazionario", "stages": {}}
        if self.path.is_file():
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if loaded.get("schema_version") != 1:
                raise ValueError("Unsupported production manifest schema")
            self.data = loaded

    def is_complete(self, stage: str, required_outputs: Iterable[str | Path] = ()) -> bool:
        record = self.data["stages"].get(stage, {})
        return record.get("status") == "complete" and all(Path(p).is_file() for p in required_outputs)

    def set_stage(self, name: str, status: str, outputs=(), detail: str = "") -> None:
        if status not in {"pending", "running", "complete", "failed", "skipped"}:
            raise ValueError(f"Invalid stage status: {status}")
        self.data["stages"][name] = asdict(StageRecord(name, status, datetime.now(timezone.utc).isoformat(), [str(Path(p)) for p in outputs], detail))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(self.data, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)

def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def preflight(repo_dir: str | Path, require_gpu: bool = False) -> dict:
    root = Path(repo_dir)
    required = [root / "assets/animation/engine.py", root / "assets/animation/providers/colab_ltx.py", root / "assets/animation/notebooks/SIMULazionario_Character_Animation_Colab.ipynb"]
    missing = [str(p) for p in required if not p.is_file()]
    characters = {}
    for cid in CHARACTER_IDS:
        folder = root / "assets/characters" / cid
        images = [p.name for p in folder.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}] if folder.is_dir() else []
        characters[cid] = {"folder_exists": folder.is_dir(), "master_images": images}
    gpu = None
    if require_gpu:
        probe = subprocess.run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], capture_output=True, text=True, check=False)
        if probe.returncode or not probe.stdout.strip():
            raise RuntimeError("GPU CUDA non rilevata: selezionare una GPU in Colab e riconnettere il runtime.")
        gpu = probe.stdout.strip().splitlines()[0]
    if missing:
        raise FileNotFoundError("Asset tecnici mancanti: " + ", ".join(missing))
    return {"repo": str(root), "characters": characters, "gpu": gpu, "ready": True}

def mux_audio_video(video_path: str | Path, audio_path: str | Path, output_path: str | Path, ffmpeg: str = "ffmpeg") -> Path:
    video, audio, output = Path(video_path), Path(audio_path), Path(output_path)
    if not video.is_file() or video.stat().st_size < 1024:
        raise FileNotFoundError(f"Video non valido o assente: {video}")
    if not audio.is_file() or audio.stat().st_size < 128:
        raise FileNotFoundError(f"Audio non valido o assente: {audio}")
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.stem + ".partial" + output.suffix)
    command = [ffmpeg, "-y", "-i", str(video), "-i", str(audio), "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(temporary)]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        if not temporary.is_file() or temporary.stat().st_size < 1024:
            raise RuntimeError("FFmpeg non ha prodotto un MP4 audio/video valido.")
        with temporary.open("rb") as stream:
            if stream.read(8)[4:8] != b"ftyp":
                raise RuntimeError("Output mux non riconosciuto come MP4.")
        temporary.replace(output)
    finally:
        temporary.unlink(missing_ok=True)
    return output

def build_asset_manifest(paths: Iterable[str | Path], base_dir: str | Path) -> dict:
    base = Path(base_dir).resolve()
    entries = []
    for item in sorted((Path(p).resolve() for p in paths), key=str):
        if not item.is_file():
            raise FileNotFoundError(item)
        try:
            relative = item.relative_to(base).as_posix()
        except ValueError:
            relative = item.name
        entries.append({"path": relative, "bytes": item.stat().st_size, "sha256": sha256_file(item)})
    return {"schema_version": 1, "generated_at": datetime.now(timezone.utc).isoformat(), "files": entries}
