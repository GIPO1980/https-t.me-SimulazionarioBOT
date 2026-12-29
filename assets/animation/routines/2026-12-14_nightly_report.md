# Routine creativa notturna — 2026-12-14

## Perimetro consultato
Audit eseguito sul branch `main` prima di ogni scrittura. Consultati:
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`

## Esito audit
- Sync condiviso: timebase deterministica, conflitti per canale, stati ammessi solo `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`. Nessuna auto-promozione a `SYNC_VERIFIED`.
- Engine: ErMao ha reference canonica archiviata; Fernan resta fail-closed perché `rayDalio.jpeg` è `PROVISIONAL_NOT_APPROVED_MASTER`.
- Mouth engine: piano grapheme→viseme deterministico, non forced alignment.
- Bridge: richiede cue esterni audio-driven e QA visiva/audio effettiva.
- Board: pipeline obbligatoria frame → contact sheet → MP4/GIF → ffprobe → QA → manifest.

## Attività indipendente completata
1. Verificata nuovamente la presenza del riferimento ErMao e la non disponibilità dei byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav` tramite accesso repository.
2. Preparata una sequence sheet testuale BOZZA per ErMao, senza generare immagini concorrenti al master.
3. Verificata la regola di protezione dei master e del design Fernan.
4. Registrate risorse open-source gratuite già compatibili come candidati non importati:
   - Rhubarb Lip Sync — MIT — cue labiali timestampati.
   - OpenFaceFX — MIT — curve viseme/coarticolazione.
   - FFmpeg/ffprobe — pipeline mux/verifica.
   - Pillow/OpenCV — compositing e frame export.
5. Ricerca GitHub supplementare eseguita; nessun nuovo repository è stato importato perché i risultati accessibili non hanno fornito metadati di licenza sufficienti per una registrazione affidabile.

## Stato pipeline
- Frame PNG numerati: non generati.
- Contact sheet: non generato.
- MP4 640×360 H.264/AAC: non generato.
- ffprobe su audio/video reali: non eseguito.
- QA visiva/audio: non eseguita.
- Sync: `TIMECODED_PENDING_VISUAL_AUDIO_QA`; `SYNC_VERIFIED` non assegnato.

## Blocchi precisi
1. `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibile come byte leggibili; impossibili durata reale, codec, sample rate e conteggio pronunce.
2. Master Fernan approvato con cranio superiore completamente calvo non archiviato.
3. Il connettore GitHub consente audit/scrittura testuale ma non render locale con FFmpeg/Rhubarb/OpenFaceFX né revisione visiva/audio.

## Prossimo passaggio
Recuperare e verificare l'audio ErMao con SHA-256 e ffprobe; quindi cue audio-driven, frame numerati, contact sheet, render e QA reale.
