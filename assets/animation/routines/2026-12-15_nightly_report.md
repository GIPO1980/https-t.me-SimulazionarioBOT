# SIMULazionario — routine creativa notturna 2026-12-15

## Esito
Audit e preparazione indipendente completati sul branch `main`, con soli flussi gratuiti. Nessun asset con licenza incerta importato; nessun originale o master sovrascritto.

## Consultazioni obbligatorie
- `assets/animation/sync_engine.py`: timebase deterministica, conflitti per canale, stati ammessi solo `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`; nessuna auto-promozione a `SYNC_VERIFIED`.
- `assets/animation/engine.py`: Fernan resta fail-closed perché `rayDalio.jpeg` è `PROVISIONAL_NOT_APPROVED_MASTER`.
- `assets/animation/mouth_engine.py`: piano grapheme→viseme deterministico, non forced aligner audio.
- `assets/animation/providers/lipsync_bridge.py`: richiede cue esterni Rhubarb/OpenFaceFX e campiona a FPS fissi; non certifica il sync da solo.
- Test, manifest, Character Bible, `SYNC_ENGINE_STATUS.md`, `COMBO_PRODUCTION_BOARD.md` e `EVOLUTION_TEMPLATE_WORKFLOW.md` riletti.

## Lavoro indipendente completato
1. Ricerca ripetuta del WAV ErMao `ERMAO_ZERO_TITULI_V03_CUT.wav` e della NOTE: il repository conserva riferimenti documentali; i byte del WAV non sono disponibili come contenuto leggibile in questa run.
2. Verificata la nota storica già registrata: estratto candidato 2,88–4,55 s, WAV PCM mono 24 kHz, 16-bit, seconda pronuncia; non sostituisce la verifica reale con `ffprobe`.
3. Verificata la presenza documentale di `assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3` e della specifica combo; il master visivo approvato bald-crown non è archiviato.
4. Confermato che `rayDalio.jpeg` non può essere usato come master definitivo.
5. Registrate come candidati non importati le toolchain gratuite Rhubarb Lip Sync, OpenFaceFX, FFmpeg/ffprobe, Pillow e OpenCV; nessuna licenza incerta adottata.

## Stato pipeline
- Sequence sheet / specifiche testuali: disponibili nelle run precedenti; non promosse a master.
- Frame PNG numerati: NON GENERATI in questa run.
- Contact sheet: NON GENERATO.
- MP4 640×360 H.264/AAC: NON GENERATO.
- GIF: NON GENERATA.
- `ffprobe` su audio/video reali: NON ESEGUITO.
- QA visiva/audio: NON ESEGUITA.
- `SYNC_VERIFIED`: NON ASSEGNATO; stato mantenuto `TIMECODED_PENDING_VISUAL_AUDIO_QA`.

## Blocchi precisi
1. Byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibili.
2. Master Fernan approvato con cranio superiore completamente calvo e capelli solo laterali non archiviato.
3. Il connettore GitHub consente audit e scrittura testuale, ma non il render locale con FFmpeg/Rhubarb/OpenFaceFX né la revisione visiva/audio effettiva.

## Prossima attività
Recuperare il WAV ErMao e la NOTE, eseguire SHA-256 e `ffprobe`, poi generare cue audio-driven, frame numerati, contact sheet, MP4 e QA solo dopo la disponibilità dei prerequisiti reali.
