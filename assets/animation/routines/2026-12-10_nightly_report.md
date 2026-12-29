# Routine creativa notturna — 2026-12-10

## Stato
Audit autonomo eseguito sul branch `main` usando esclusivamente risorse gratuite. Nessun abbonamento, credito a pagamento o upgrade utilizzato. Nessun originale o master sovrascritto.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`
- `assets/animation/movements/FERNAN_COMBO_ODDIO.md`
- manifest e report delle routine precedenti

## Verifiche tecniche
- `sync_engine.py`: timebase deterministica, conflitti tra canali, stati ammessi soltanto `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`.
- `engine.py`: Fernan resta fail-closed perché `rayDalio.jpeg` è `PROVISIONAL_NOT_APPROVED_MASTER`.
- `mouth_engine.py`: grapheme→viseme italiano deterministico, non forced aligner.
- `lipsync_bridge.py`: richiede Rhubarb/OpenFaceFX esterni e non certifica da solo il sync.
- Pipeline obbligatoria confermata: frame numerati → contact sheet → MP4 640×360 → ffprobe → QA visivo/audio → manifest.

## Ricerca risorse gratuite/open-source
- OpenFaceFX — MIT — candidato per cue/curve viseme, non importato.
- Rhubarb Lip Sync — MIT — candidato per cue audio-driven, non importato.
- Pillow/OpenCV/FFmpeg — strumenti locali/open-source previsti dalla specifica, non eseguiti tramite il connettore GitHub.
- Nessun asset grafico, sprite o reference con licenza incerta importato.

## ErMao
- Ricerca ripetuta di `ERMAO_ZERO_TITULI_V03_CUT.wav`: il repository conserva riferimenti/NOTE, ma il file binario non è disponibile come contenuto leggibile in questa run.
- Non eseguiti SHA-256, `ffprobe`, controllo codec/sample rate/durata, conteggio delle pronunce o montaggio audio.
- Nessuna durata forzata e nessun audio sostitutivo generato.

## Fernan
- `rayDalio.jpeg` non promosso a master.
- Master approvato con cranio superiore completamente calvo e capelli solo laterali non archiviato.
- Preparata soltanto una sequence sheet tecnica BOZZA; nessuna immagine storyboard definitiva e nessun template visivo definitivo generato.

## Output
- frame PNG: non generati
- contact sheet: non generato
- MP4 640×360 H.264/AAC: non generato
- GIF: non generata
- ffprobe: non eseguito
- QA visivo/audio: non eseguito
- `SYNC_VERIFIED`: non assegnato; stato mantenuto `TIMECODED_PENDING_VISUAL_AUDIO_QA`

## Blocchi precisi
1. Byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibili.
2. Master Fernan approvato non archiviato.
3. Il connettore GitHub consente audit e scrittura testuale, ma non il render locale con FFmpeg/Rhubarb/OpenFaceFX né la revisione frame-by-frame.

## Prossima attività
1. Rieseguire la ricerca binaria e la verifica della NOTE ErMao.
2. Se disponibile, eseguire SHA-256 + `ffprobe` senza modificare l'originale.
3. Generare cue audio-driven e timeline Sync.
4. Esportare frame numerati e contact sheet.
5. Assemblare MP4/GIF e verificare codec, durata, FPS, tracce, drift e dimensione.
