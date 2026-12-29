# Routine creativa notturna — 2026-12-09

## Stato
Audit autonomo eseguito sul branch `main`. Nessun abbonamento, credito a pagamento o upgrade utilizzato. Nessun originale o master sovrascritto.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- documentazione e manifest delle routine precedenti

## Verifiche tecniche
- `sync_engine.py`: timebase deterministica, conflitti tra canali, stati ammessi `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`; nessuna auto-promozione a `SYNC_VERIFIED`.
- `engine.py`: Fernan resta fail-closed perché `rayDalio.jpeg` è `PROVISIONAL_NOT_APPROVED_MASTER`.
- `mouth_engine.py`: piano italiano grapheme→viseme deterministico, non forced aligner.
- `lipsync_bridge.py`: richiede cue Rhubarb/OpenFaceFX e runtime esterni; non certifica il sync.
- La pipeline obbligatoria resta: frame numerati → contact sheet → MP4 640×360 → ffprobe → QA visivo/audio → manifest.

## Ricerca gratuita/open-source
- OpenFaceFX: repository pubblico, MIT, pipeline deterministica audio/testo→curve viseme; compatibile come sorgente cue da adattare al bridge. Fonte: https://github.com/OpenFaceFX/OpenFaceFX
- Fanimate: app open-source di animazione 2D, licenze MIT/Apache-2.0 dichiarate nel repository; candidato per futura esplorazione locale, non importato. Fonte: https://github.com/toonittmedia/fanimate
- Omni Lip Sync: escluso dall'importazione perché richiede licenza proprietaria/attivazione; nessun asset o codice importato. Fonte: https://github.com/osamaaltaf-pk/Omni-Lip-Sync
- Nessun asset grafico o sprite importato con licenza incerta.

## ErMao
- Ricerca ripetuta di `ERMAO_ZERO_TITULI_V03_CUT.wav`: il repository conserva riferimenti/NOTE, ma il file binario non è disponibile come contenuto leggibile in questa run.
- Non eseguiti `ffprobe`, SHA-256, conteggio pronunce, controllo codec/sample rate o montaggio audio.
- Nessuna durata forzata.

## Fernan
- `rayDalio.jpeg` non promosso a master.
- Master approvato con cranio superiore completamente calvo e capelli solo laterali non archiviato.
- Nessun render, template definitivo o variante approvata generata.

## Output
- frame PNG: non generati
- contact sheet: non generato
- MP4 640×360 H.264/AAC: non generato
- ffprobe: non eseguito
- QA visivo/audio: non eseguito
- `SYNC_VERIFIED`: non assegnato; stato `TIMECODED_PENDING_VISUAL_AUDIO_QA`

## Blocchi precisi
1. Byte leggibili di `ERMAO_ZERO_TITULI_V03_CUT.wav` non disponibili.
2. Master Fernan approvato non archiviato.
3. Il connettore GitHub consente audit/scrittura testuale ma non il render locale con FFmpeg/Rhubarb/OpenFaceFX né la revisione frame-by-frame.

## Prossima attività
1. Rieseguire la ricerca binaria e la verifica della NOTE ErMao.
2. Se disponibile, eseguire SHA-256 + `ffprobe` senza modificare l'originale.
3. Generare cue audio-driven e timeline Sync.
4. Esportare frame numerati e contact sheet.
5. Assemblare MP4 e verificare codec, durata, FPS, tracce, drift e dimensione.
