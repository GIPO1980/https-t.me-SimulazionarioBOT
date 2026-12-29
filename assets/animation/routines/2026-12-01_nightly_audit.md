# Routine creativa notturna — audit 2026-12-01

## Stato
Run di audit/preflight completata sul branch `main` alla base `eaabf84212d43ee788059216ccea09a9e416ea38`.

## Consultati
- `assets/animation/sync_engine.py`: timebase deterministica, conflitti tra canali, stati DRAFT/TIMECODED; nessuna auto-certificazione visuale.
- `assets/animation/engine.py`: registro personaggi e blocco fail-closed di Fernan.
- `assets/animation/mouth_engine.py`: piano italiano grapheme→viseme, esplicitamente non forced-aligner.
- `assets/animation/providers/lipsync_bridge.py`: Rhubarb/OpenFaceFX→frame timeline; stato ancora pending QA.
- `assets/animation/SYNC_ENGINE_STATUS.md`, `CHARACTER_STYLE_HARMONIZATION.md`, `RHUBARB_OPENFACEFX_INTEGRATION.md`, `COMBO_PRODUCTION_BOARD.md`, `EVOLUTION_TEMPLATE_WORKFLOW.md`.
- `media/videos/characters/CHARACTER_BIBLE.md`, `assets/characters/VOICE_BIBLE.md`, schede Fernan e test animation.

## Risultati operativi
- La pipeline obbligatoria è confermata: frame numerati → contact sheet → MP4 640x360 → ffprobe → QA visivo/audio → manifest.
- Il renderer locale è predisposto ma il repository documenta che il render reale e il forced alignment end-to-end non sono ancora stati completati.
- ErMao: il file `ERMAO_ZERO_TITULI_V03_CUT.wav` e la NOTE restano prerequisiti; in questa run non è stata eseguita una verifica ffprobe, quindi nessun montaggio e nessuna durata forzata.
- Fernan: `rayDalio.jpeg` resta `PROVISIONAL_NOT_APPROVED_MASTER`; il render visuale è mantenuto fail-closed. Il design canonico richiesto è cranio superiore calvo, capelli solo laterali, corpo robusto con pancia pronunciata.
- Sync: nessun `SYNC_VERIFIED`; eventuale timeline può essere solo `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` o `TIMECODED_PENDING_VISUAL_AUDIO_QA`.
- Open-source: Rhubarb Lip Sync e OpenFaceFX sono registrati come candidati gratuiti MIT secondo la documentazione del progetto; non sono stati importati binari o asset con licenza incerta.

## Blocco tecnico preciso
Il runtime della routine non dispone di un checkout locale montabile né di binari audio/immagini/FFmpeg/Rhubarb/OpenFaceFX eseguibili. Le API GitHub disponibili consentono lettura/scrittura di testo, non il render locale dei file binari. Di conseguenza non sono stati generati PNG, contact sheet o MP4 e non è stata eseguita una revisione visiva/audio effettiva.

## Prossimo passaggio indipendente
1. Eseguire audit SHA-256 e `ffprobe` su ErMao appena il runtime espone gli asset binari.
2. Generare storyboard BOZZA e sequence sheet per Fernan senza promuoverli a master.
3. Eseguire test pertinenti: `test_animation_sync_engine.py`, `test_animation_lipsync_bridge.py`, audit asset personaggi.
4. Generare frame numerati e contact sheet prima del mux H.264/AAC.
5. Registrare tempi, RAM, CPU/GPU, dimensioni sorgenti/output e risultati QA nel manifest.

## Dichiarazioni escluse
- Nessun `SYNC_VERIFIED`.
- Nessun template Fernan dichiarato master.
- Nessun video dichiarato completato o verificato.
