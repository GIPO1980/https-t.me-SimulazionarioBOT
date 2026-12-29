"""Google Colab LTX image-to-video adapter for SIMULazionario.

Uses the official 2B distilled 0.9.6 single-file checkpoint rather than
snapshotting the entire multi-model Lightricks repository. Rendering runs
in Colab, not on Render.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

DEFAULT_MODEL_ID = "Lightricks/LTX-Video"
DEFAULT_TEXT_ENCODER_ID = "Lightricks/LTX-Video"
DEFAULT_CHECKPOINT_FILENAME = "ltxv-2b-0.9.6-distilled-04-25.safetensors"
DEFAULT_NEGATIVE_PROMPT = (
    "identity change, face morphing, different hairstyle, different clothes, "
    "extra fingers, fused fingers, duplicated limbs, distorted hands, "
    "flicker, jitter, camera cuts, text, subtitles, watermark, blurry"
)


def provider_prompt(engine_prompt: str) -> str:
    """Remove local file metadata; keep scene, action and identity constraints."""
    kept = []
    for line in engine_prompt.splitlines():
        if line.startswith(("CHARACTER:", "REFERENCE IMAGE:")):
            continue
        if line.startswith("CHARACTER VOICE REFERENCE FILE:"):
            continue
        kept.append(line)
    return (
        "Animate the supplied reference image. Keep the pictured character "
        "recognizably the same throughout the clip. Use subtle facial and "
        "body movement; do not redesign the face, clothing, or background.\n"
        + "\n".join(kept)
    )


def validate_video(path: str | Path) -> Path:
    """Check that an MP4 exists and has an ISO-BMFF ftyp signature."""
    result = Path(path)
    if not result.is_file() or result.stat().st_size < 1024:
        raise RuntimeError(f"Video output is missing or too small: {result}")
    with result.open("rb") as stream:
        header = stream.read(16)
    if len(header) < 8 or header[4:8] != b"ftyp":
        raise RuntimeError(f"Output is not a valid MP4/ISO-BMFF file: {result}")
    return result


def render_with_pipeline(
    *, pipeline: Any, image: Any, prompt: str, output_path: str | Path,
    num_frames: int = 49, height: int = 512, width: int = 768,
    steps: int = 8, seed: int = 42, fps: int = 24,
    negative_prompt: str = DEFAULT_NEGATIVE_PROMPT,
) -> Path:
    """Run an injected Diffusers-compatible LTX pipeline and save an MP4."""
    if num_frames < 9 or (num_frames - 1) % 8:
        raise ValueError("num_frames must be 8*n + 1 and at least 9")
    if height % 32 or width % 32:
        raise ValueError("height and width must be multiples of 32")
    if steps < 1 or fps < 1:
        raise ValueError("steps and fps must be positive")

    import gc
    import torch
    from diffusers.utils import export_to_video

    generator = torch.Generator(device="cpu").manual_seed(seed)
    if hasattr(torch, "cuda") and torch.cuda.is_available():
        torch.cuda.empty_cache()
    with torch.inference_mode():
        result = pipeline(
            image=image, prompt=prompt, negative_prompt=negative_prompt,
            height=height, width=width, num_frames=num_frames,
            num_inference_steps=steps, guidance_scale=1.0,
            decode_timestep=0.05, image_cond_noise_scale=0.025,
            generator=generator,
        )
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    frames = result.frames[0]
    export_to_video(frames, str(target), fps=fps)
    del frames, result
    gc.collect()
    if hasattr(torch, "cuda") and torch.cuda.is_available():
        torch.cuda.empty_cache()
    return validate_video(target)


def download_ltx_checkpoint(cache_dir: str | Path):
    """Download only the LTX checkpoint to persistent Drive storage."""
    import time
    from huggingface_hub import hf_hub_download

    root = Path(cache_dir)
    root.mkdir(parents=True, exist_ok=True)
    checkpoint_dir = root / "ltx_checkpoint"
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    print("[LTX DOWNLOAD] checkpoint: verifica cache/download (riprende se interrotto)", flush=True)
    downloaded = hf_hub_download(
        repo_id=DEFAULT_MODEL_ID,
        filename=DEFAULT_CHECKPOINT_FILENAME,
        repo_type="model",
        local_dir=str(checkpoint_dir),
    )
    checkpoint_path = Path(downloaded)
    if not checkpoint_path.is_file() or checkpoint_path.stat().st_size <= 1024**3:
        raise RuntimeError("Checkpoint LTX incompleto: file assente o dimensione inferiore a 1 GiB.")
    print(f"[LTX DOWNLOAD] checkpoint verificato: {checkpoint_path.stat().st_size / 1024**3:.2f} GiB", flush=True)
    return str(checkpoint_path)


def download_ltx_text_encoder(cache_dir: str | Path = "/content/simulazionario_hf_cache"):
    """Download the official LTX T5 encoder and SentencePiece tokenizer to Colab disk.

    The text encoder is large; keep it on ephemeral Colab storage, not Drive.
    """
    from huggingface_hub import snapshot_download

    root = Path(cache_dir)
    root.mkdir(parents=True, exist_ok=True)
    # Keep the existing cache directory name so a completed 5B download is reused.
    text_encoder_dir = root / "pixart_text_encoder"
    print("[LTX DOWNLOAD] encoder T5 e tokenizer SentencePiece ufficiali LTX: download separato", flush=True)
    snapshot_download(
        repo_id=DEFAULT_TEXT_ENCODER_ID,
        allow_patterns=[
            "text_encoder/*.json",
            "text_encoder/*.safetensors",
            "text_encoder/*.bin",
            "tokenizer/*",
        ],
        local_dir=str(text_encoder_dir),
    )
    marker = text_encoder_dir / "text_encoder" / "config.json"
    weights = sorted((text_encoder_dir / "text_encoder").glob("model-*.safetensors"))
    tokenizer_dir = text_encoder_dir / "tokenizer"
    tokenizer_marker = tokenizer_dir / "tokenizer_config.json"
    sentencepiece_model = tokenizer_dir / "spiece.model"
    if not marker.is_file() or len(weights) < 2:
        raise RuntimeError("Download T5 incompleto: config o shard safetensors mancanti.")
    if not tokenizer_marker.is_file() or not sentencepiece_model.is_file():
        raise RuntimeError("Tokenizer LTX incompleto: tokenizer_config.json o spiece.model mancanti.")
    if sentencepiece_model.stat().st_size < 500_000:
        raise RuntimeError(
            f"spiece.model sembra incompleto/corrotto ({sentencepiece_model.stat().st_size} byte). "
            "Eliminare solo la cache temporanea del tokenizer e riscaricare la cella 5B."
        )
    print(
        f"[LTX DOWNLOAD] text encoder verificato: {len(weights)} shard; "
        f"SentencePiece {sentencepiece_model.stat().st_size / 1024:.0f} KiB",
        flush=True,
    )
    return str(text_encoder_dir)


def load_ltx_pipeline(
    model_id: str = DEFAULT_MODEL_ID,
    checkpoint_path: str | Path | None = None,
    text_encoder_path: str | Path | None = None,
):
    """Load already-downloaded assets in a separate stage, with RAM diagnostics.

    If paths are omitted, use the standard Hugging Face cache as before.
    """
    import gc
    import time
    import torch
    from huggingface_hub import hf_hub_download
    from diffusers import LTXImageToVideoPipeline
    from transformers import T5EncoderModel, T5Tokenizer

    def _stage(message: str) -> None:
        print(f"[LTX LOAD {time.strftime('%H:%M:%S')}] {message}", flush=True)

    def _memory_snapshot() -> str:
        try:
            import psutil
            vm = psutil.virtual_memory()
            ram = f"RAM {vm.used / 1024**3:.1f}/{vm.total / 1024**3:.1f} GiB"
        except Exception:
            ram = "RAM non disponibile"
        if hasattr(torch, "cuda") and torch.cuda.is_available():
            try:
                gpu = torch.cuda.get_device_name(0)
                used = torch.cuda.memory_allocated(0) / 1024**3
                reserved = torch.cuda.memory_reserved(0) / 1024**3
                return f"{ram}; GPU {gpu}; allocata {used:.2f} GiB; riservata {reserved:.2f} GiB"
            except Exception:
                pass
        return ram

    _stage("inizializzazione loader")
    if not torch.cuda.is_available():
        raise RuntimeError("GPU CUDA non disponibile. In Colab: Runtime > Change runtime type > GPU.")
    _stage(f"GPU rilevata; {_memory_snapshot()}")

    if checkpoint_path is None:
        _stage("checkpoint non specificato: uso cache Hugging Face")
        checkpoint_path = hf_hub_download(
            repo_id=model_id,
            filename=DEFAULT_CHECKPOINT_FILENAME,
            repo_type="model",
        )
    checkpoint_path = str(checkpoint_path)
    if not Path(checkpoint_path).is_file():
        raise FileNotFoundError(f"Checkpoint LTX non trovato: {checkpoint_path}")
    _stage(f"checkpoint locale pronto; {_memory_snapshot()}")

    if text_encoder_path is None:
        text_encoder_source = DEFAULT_TEXT_ENCODER_ID
        text_encoder_kwargs = {"subfolder": "text_encoder"}
        tokenizer_source = DEFAULT_TEXT_ENCODER_ID
        tokenizer_kwargs = {"subfolder": "tokenizer"}
    else:
        # Passa le directory dei componenti direttamente: alcune versioni di
        # Transformers ignorano subfolder per i tokenizer e possono tentare
        # di interpretare la directory radice come un file tiktoken.
        root = Path(text_encoder_path)
        text_encoder_source = str(root / "text_encoder")
        text_encoder_kwargs = {"local_files_only": True}
        tokenizer_source = str(root / "tokenizer")
        tokenizer_kwargs = {"local_files_only": True, "legacy": True}
        spiece = Path(tokenizer_source) / "spiece.model"
        if not spiece.is_file() or spiece.stat().st_size < 500_000:
            raise RuntimeError(
                f"SentencePiece non valido o mancante: {spiece}. "
                "Eseguire nuovamente la cella 5B."
            )

    dtype = torch.float16
    _stage("caricamento text encoder T5: inizio")
    text_encoder = T5EncoderModel.from_pretrained(
        text_encoder_source,
        **text_encoder_kwargs,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
        use_safetensors=True,
        offload_state_dict=True,
    )
    _stage(f"text encoder T5 caricato; {_memory_snapshot()}")
    _stage("caricamento tokenizer: inizio")
    tokenizer = T5Tokenizer.from_pretrained(tokenizer_source, **tokenizer_kwargs)
    _stage("tokenizer caricato; garbage collection")
    gc.collect()
    _stage(f"costruzione pipeline LTX da checkpoint locale: inizio; {_memory_snapshot()}")
    pipe = LTXImageToVideoPipeline.from_single_file(
        checkpoint_path,
        text_encoder=text_encoder,
        tokenizer=tokenizer,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
    )
    _stage(f"pipeline LTX costruita; {_memory_snapshot()}")
    del text_encoder, tokenizer
    gc.collect()
    _stage("attivazione offload sequenziale CPU/GPU")
    pipe.enable_sequential_cpu_offload()
    if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_tiling"):
        pipe.vae.enable_tiling()
    if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_slicing"):
        pipe.vae.enable_slicing()
    if hasattr(pipe, "enable_attention_slicing"):
        pipe.enable_attention_slicing("max")
    if hasattr(torch, "cuda") and torch.cuda.is_available():
        torch.cuda.empty_cache()
    _stage("pipeline pronta")
    return pipe
