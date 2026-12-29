# Routine creativa notturna — 2026-12-11

## Audit eseguito
Branch consultato: `main`.

Percorsi riletti:
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `tests/test_combo_builder.py`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`

## Lavoro indipendente completato
- Confermato il gate fail-closed del renderer Fernan: `rayDalio.jpeg` è `PROVISIONAL_NOT_APPROVED_MASTER`; il master approvato con cranio superiore completamente calvo non è archiviato.
- Confermato che `mouth_engine.py` produce cue grapheme→viseme di bozza e non sostituisce un forced aligner audio.
- Confermato che `sync_engine.py` accetta solo gli stati `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`; nessuna promozione automatica a `SYNC_VERIFIED`.
- Verificato che la suite del bridge controlla cue Rhubarb, conflitti, campionamento a FPS fissi e FPS non validi.
- Verificato che `build_combo.py` è predisposto per PNG numerati → MP4 H.264/AAC + GIF + manifest, ma richiede un ambiente esecutivo con Pillow/FFmpeg.
- Preparata una scheda di sequenza BOZZA per ErMao indipendente dall'audio, senza generare immagini concorrenti al master.

## ErMao
Il repository conserva il riferimento al file `assets/characters/ERMAO_VONTRY/ERMAO_ZERO_TITULI_V03_CUT.wav`, ma i byte dell'audio non sono leggibili tramite l'accesso GitHub disponibile in questa run. Pertanto non sono stati eseguiti:
- `ffprobe`;
- SHA-256;
- verifica durata, codec, sample rate e numero di pronunce;
- montaggio o sincronizzazione audio.

## Fernan
La specifica e gli audio `COMBO_ODDDIOO.mp3` risultano documentati/presenti, ma il master visivo approvato non è archiviato. Nessun render è stato eseguito e `rayDalio.jpeg` non è stato promosso.

## Risorse open-source valutate
- Checkmate Studios / Checkmate — MIT; utile come editor 2D/X-sheet, ma non ancora compatibile con il nostro bridge audio e privo di audio/camera export maturi secondo il README.
- OpenShot — GPL-3.0; utile come editor/compositore locale, ma non importato nel repository.
- Omni Lip Sync — escluso: richiede licenza proprietaria/activation server.
- OpenFaceFX e Rhubarb restano i candidati già registrati nel progetto.

## Output
Non generati in questa run:
- frame PNG;
- contact sheet;
- MP4 640×360;
- GIF;
- `ffprobe`;
- QA visivo/audio;
- `SYNC_VERIFIED`.

## Blocchi
1. Audio ErMao non leggibile come byte.
2. Master Fernan approvato non archiviato.
3. Nessun runtime locale con Pillow/FFmpeg/Rhubarb/OpenFaceFX disponibile via connettore.

## Prossima attività
1. Recuperare/verificare l'audio ErMao con SHA-256 e `ffprobe`.
2. Eseguire i test del bridge e del renderer in ambiente locale.
3. Generare frame numerati e contact sheet.
4. Assemblare MP4/GIF e verificare codec, durata, FPS, tracce, drift e dimensione.
5. Solo dopo QA visiva/audio, aggiornare lo stato Sync.
