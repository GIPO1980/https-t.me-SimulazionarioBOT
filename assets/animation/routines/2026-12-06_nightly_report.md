# Routine creativa notturna — 2026-12-06

## Stato
Audit e preparazione indipendente eseguiti sul branch `main`. Nessun asset originale, master o variante approvata è stato sovrascritto.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/CHARACTER_STYLE_HARMONIZATION.md`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `tests/test_animation_lipsync_bridge.py`

## Lavoro eseguito
1. Verificata la regola fail-closed di Fernan: `rayDalio.jpeg` è ancora `PROVISIONAL_NOT_APPROVED_MASTER`; il prompt engine impedisce il render senza master approvato bald-crown.
2. Verificata la distinzione tra:
   - `mouth_engine.py`: cue grafemici di bozza;
   - `lipsync_bridge.py`: cue Rhubarb + curve OpenFaceFX + campionamento a FPS fissi;
   - `sync_engine.py`: timeline condivisa e rifiuto dei conflitti;
   - workflow: frame numerati → contact sheet → MP4 → ffprobe → QA visivo/audio.
3. Rieseguita la ricerca del file `ERMAO_ZERO_TITULI_V03_CUT.wav`: non risulta disponibile come contenuto binario leggibile tramite l’accesso GitHub utilizzato in questa run; la NOTE resta solo documentale.
4. Verificata la presenza documentale di `COMBO_ODDDIOO.mp3` e la specifica della sequenza Fernan; il repository segnala ancora immagini insufficienti per una sequenza completa e render verificato.
5. Ricercate risorse open-source gratuite:
   - Rhubarb Lip Sync v1.14.0 — MIT, release GitHub del 3 aprile 2026.
   - OpenFaceFX v0.24.0 — MIT, aggiornato il 5 settembre 2026; runtime numpy-only, installabile da PyPI o sorgente.
   - FFmpeg/Pillow/OpenCV — flusso locale previsto dal repository; nessun import di binari o asset esterni effettuato.

## Output prodotti in questa run
- Questo report.
- Manifest versionato associato.

## Output non prodotti
- Frame PNG: non generati.
- Contact sheet: non generato.
- MP4 640x360 H.264/AAC: non generato.
- GIF: non generata.
- Cue audio-driven ErMao: non generati.
- `ffprobe`: non eseguito.
- `SYNC_VERIFIED`: non assegnato.

## Blocchi precisi
1. Byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibili in questa run; non è possibile verificare durata reale, codec, sample rate e numero di pronunce.
2. Master approvato Fernan con cranio superiore completamente calvo non archiviato; `rayDalio.jpeg` non può essere promosso a master.
3. Nessun ambiente locale/repository montabile con FFmpeg/Rhubarb/OpenFaceFX è stato disponibile per un render end-to-end verificabile.

## Prossima attività autonoma
- Recuperare e verificare il WAV ErMao con SHA-256 + ffprobe.
- Eseguire i test del bridge e del renderer in un ambiente con dipendenze disponibili.
- Generare storyboard/frame numerati e contact sheet solo dopo il gate audio/master.
- Eseguire render, controllo visivo/audio e solo allora valutare `SYNC_VERIFIED`.
