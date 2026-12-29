# Routine creativa notturna — 2026-12-05

## Ambito
Audit operativo sul branch `main` e avanzamento indipendente della pipeline video gratuita. Nessun servizio a pagamento, credito o upgrade usato.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/movements/FERNAN_COMBO_ODDIO.md`
- `assets/characters/VOICE_ASSET_INVENTORY.md`

## Risultati
- Confermato che `sync_engine.py` gestisce un clock comune e conflitti per traccia, ma non certifica il lip-sync.
- Confermato che `mouth_engine.py` produce cue grafemici di anteprima e non sostituisce un aligner audio.
- Confermato che `lipsync_bridge.py` richiede cue Rhubarb e curve OpenFaceFX, mantenendo lo stato in attesa di QA visivo/audio.
- ErMao: il repository conserva NOTE e riferimenti, ma il file binario `ERMAO_ZERO_TITULI_V03_CUT.wav` non è disponibile come contenuto leggibile in questa run; nessun `ffprobe`, nessun montaggio e nessuna durata forzata.
- Fernan: `COMBO_ODDDIOO.mp3` è documentato e il movimento è specificato; il master visivo approvato bald-crown non è archiviato. `rayDalio.jpeg` resta `PROVISIONAL_NOT_APPROVED_MASTER` e non è stato usato come master.
- Nessun frame PNG, contact sheet o MP4 è stato dichiarato completato senza byte sorgente, render e verifica reale.
- `SYNC_VERIFIED` non assegnato; stato mantenuto `TIMECODED_PENDING_VISUAL_AUDIO_QA`.

## Ricerca strumenti gratuiti
- Rhubarb Lip Sync: repository pubblico, release v1.14.0, licenza MIT.
- OpenFaceFX: repository pubblico, licenza MIT, pipeline deterministica audio/testo -> curve viseme; compatibile concettualmente con il bridge del progetto.
- Nessun asset grafico o binario importato da fonte con licenza incerta.

## Prossime attività indipendenti
1. Verificare disponibilità effettiva dei byte di `ERMAO_ZERO_TITULI_V03_CUT.wav` e della relativa NOTE.
2. Eseguire `ffprobe` e SHA-256 prima di ogni montaggio.
3. Per Fernan, recuperare/archiviare il layout approvato bald-crown senza sovrascrivere `rayDalio.jpeg`.
4. Solo dopo i gate sopra: generare storyboard 01_start/02_build/03_peak/04_release, frame numerati, contact sheet, MP4 640x360 e QA tecnico/visivo.
