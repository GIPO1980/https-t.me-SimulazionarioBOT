# Routine creativa notturna — 2026-12-13

## Audit eseguito
Branch consultato: `main`.

File canonici consultati:
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `media/videos/characters/CHARACTER_BIBLE.md`

## Decisioni tecniche confermate
- Il Sync Engine usa una timebase deterministica e rifiuta conflitti sullo stesso canale.
- `mouth_engine.py` produce cue grapheme→viseme di bozza e non certifica l'allineamento audio.
- `lipsync_bridge.py` richiede runtime offline gratuiti: Rhubarb + OpenFaceFX; produce cue, curve e timeline a FPS fisso.
- `SYNC_VERIFIED` non è assegnabile senza render reale e QA visiva/audio effettiva.
- Il render Fernan resta fail-closed: `rayDalio.jpeg` è classificato `PROVISIONAL_NOT_APPROVED_MASTER`.
- ErMao richiede il file binario `ERMAO_ZERO_TITULI_V03_CUT.wav`; il file non è risultato presente nell’accesso repository disponibile.

## Attività indipendenti completate
- Rieseguita la ricerca del WAV ErMao e della NOTE: nessun file binario leggibile trovato.
- Rieseguita la ricerca di tool open-source su GitHub senza importare materiale con licenza incerta.
- Confermata la pipeline obbligatoria: frame PNG numerati → contact sheet → MP4 640x360 → ffprobe → QA visiva/audio → manifest.
- Nessun originale, master o variante approvata è stato sovrascritto.

## Risorse gratuite candidate registrate
- Rhubarb Lip Sync — MIT — cue labiali timestampati; compatibilità diretta con il bridge.
- OpenFaceFX — MIT — curve viseme/coarticolazione offline; compatibilità con il formato atteso dal bridge.
- FFmpeg/ffprobe — licenza open-source — conversione e verifica container/audio/video.
- Pillow/OpenCV — licenze open-source — compositing e frame export locali.

Le risorse sono state registrate come candidate; nessun binario o asset esterno è stato importato.

## Stato output
- Frame PNG numerati: non generati.
- Contact sheet: non generato.
- MP4 640x360 H.264/AAC: non generato.
- ffprobe: non eseguito su audio/video reali.
- QA visiva/audio: non eseguita.
- Sync: `TIMECODED_PENDING_VISUAL_AUDIO_QA`.

## Blocchi precisi
1. Byte di `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibili.
2. Master Fernan approvato con cranio superiore completamente calvo non archiviato.
3. Il connettore GitHub consente audit/scrittura, ma non il render locale né la revisione audio/video effettiva.

## Prossima attività
Recuperare il WAV, eseguire SHA-256 e ffprobe, quindi lanciare il bridge Rhubarb→OpenFaceFX, esportare frame numerati/contact sheet e assemblare il video solo dopo i gate tecnici.
