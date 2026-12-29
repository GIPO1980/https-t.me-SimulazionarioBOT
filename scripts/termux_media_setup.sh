#!/data/data/com.termux/files/usr/bin/bash
# Setup idempotente per rendering MP4 dei quotidiani in Termux.
# Eseguire dalla root di simulazionario-bot.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$ROOT"

if [ -d .git ]; then
  echo "[1/5] Aggiorno il repository (fast-forward soltanto)..."
  git pull --ff-only
else
  echo "ERRORE: eseguire questo script dentro la cartella Git simulazionario-bot." >&2
  exit 2
fi

echo "[2/5] Installo FFmpeg e Python di Termux..."
pkg update -y
pkg install python ffmpeg -y

echo "[3/5] Installo le dipendenze Python per i quotidiani..."
python -m pip install "numpy>=1.24" "Pillow>=10.0" "cairosvg>=2.7" "imageio>=2.34" "imageio-ffmpeg>=0.5"

FFMPEG_BIN="$(command -v ffmpeg)"
export IMAGEIO_FFMPEG_EXE="$FFMPEG_BIN"
PROFILE="$HOME/.bashrc"
if ! grep -q '^export IMAGEIO_FFMPEG_EXE=' "$PROFILE" 2>/dev/null; then
  printf '\n# SIMULazionario: percorso FFmpeg per ImageIO\nexport IMAGEIO_FFMPEG_EXE="%s"\n' "$FFMPEG_BIN" >> "$PROFILE"
fi

echo "[4/5] Verifico FFmpeg e ImageIO..."
ffmpeg -version | head -n 1
python - <<'PY'
import os
import imageio
import imageio_ffmpeg
print("imageio:", imageio.__version__)
print("imageio-ffmpeg:", imageio_ffmpeg.__version__)
print("IMAGEIO_FFMPEG_EXE:", os.environ.get("IMAGEIO_FFMPEG_EXE"))
print("FFmpeg rilevato da imageio:", imageio_ffmpeg.get_ffmpeg_exe())
PY

echo "[5/5] Eseguo i test MP4 dei quotidiani..."
python -m unittest discover -s tests -p 'test_newspaper_closeup.py' -v

echo
echo "Setup completato. IMAGEIO_FFMPEG_EXE è salvata in ~/.bashrc."
echo "Per applicarla subito alla shell corrente: source ~/.bashrc"
