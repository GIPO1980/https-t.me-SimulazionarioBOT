# Routine creativa notturna — 2026-12-07

## Stato
Audit e preparazione indipendente eseguiti sul branch `main`. Nessun originale, master o variante approvata è stato sovrascritto.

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
- test animation di Sync, mouth, camera, bridge ed evolution contract

## Verifiche repository
- Il master visivo Fernan disponibile è `assets/characters/FERNAN_DALIO/rayDalio.jpeg`, classificato dal codice come `PROVISIONAL_NOT_APPROVED_MASTER`; il render resta fail-closed.
- La cartella ErMao contiene reference e documentazione, ma non il file leggibile `ERMAO_ZERO_TITULI_V03_CUT.wav`; non sono quindi possibili `ffprobe`, SHA-256, conteggio pronunce o montaggio audio.
- Il repository contiene `assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3` e la specifica canonica della combo, ma manca il master Fernan approvato richiesto per il render.

## Attività completate
- Aggiornata la scheda di sequenza BOZZA Fernan con pose chiave, ancoraggi, vincoli identitari e stato fail-closed.
- Registrate risorse open-source gratuite già compatibili con la pipeline:
  - Rhubarb Lip Sync 1.14.0 — MIT — cue audio timestampati.
  - OpenFaceFX 0.24.0 — MIT — curve viseme.
  - FFmpeg/ffprobe — licenza dipendente dal build — mux H.264/AAC e verifica tecnica.
  - Pillow/OpenCV — compositing e frame-by-frame.
- Nessun binario o asset esterno importato.

## Output non generati
- Frame PNG numerati: non generati.
- Contact sheet: non generato.
- MP4 640x360 H.264/AAC: non generato.
- GIF: non generata.
- `SYNC_VERIFIED`: non assegnato.
- QA visivo/audio: non eseguito.

## Blocchi precisi
1. Mancano i byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav`.
2. Non è archiviato il master Fernan con cranio superiore completamente calvo e capelli solo laterali.
3. Il connettore GitHub consente audit e scrittura di file testuali, ma non l'esecuzione locale di FFmpeg/Rhubarb/OpenFaceFX né la revisione visiva/audio del render.

## Prossima attività
Recuperare e verificare l'audio ErMao; quindi eseguire bridge, cue audio-driven, frame numerati, contact sheet, render 640x360 e QA tecnico/visivo. Fernan resta in BOZZA fino alla disponibilità del master approvato.
