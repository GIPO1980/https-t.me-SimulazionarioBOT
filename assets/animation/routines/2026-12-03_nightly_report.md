# Routine creativa notturna — report 2026-12-03

## Stato
Audit e preparazione indipendente eseguiti sul branch `main`. Nessun asset originale, master approvato o variante canonica è stato sovrascritto.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`: timebase comune, conflitti tra tracce, stati ammessi `DRAFT_MANUAL_CUES_NOT_AUDIO_ALIGNED` e `TIMECODED_PENDING_VISUAL_AUDIO_QA`; non consente auto-promozione a `SYNC_VERIFIED`.
- `assets/animation/engine.py`: registry personaggi, identità e ruoli di mercato.
- `assets/animation/mouth_engine.py`: visemi italiani deterministici, non forced aligner.
- `assets/animation/providers/lipsync_bridge.py`: bridge Rhubarb/OpenFaceFX, richiede binari/runtime esterni.
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`: storyboard minimo 01_start/02_build/03_peak/04_release, preferenza per Pillow/OpenCV/FFmpeg.
- `assets/animation/COMBO_PRODUCTION_BOARD.md`: priorità Fernan COMBO_ODDIOO, ma render bloccato senza master approvato.
- `assets/animation/SYNC_ENGINE_STATUS.md` e `CHARACTER_STYLE_HARMONIZATION.md`: Fernan fail-closed; `rayDalio.jpeg` è reference provvisoria.
- `media/videos/characters/CHARACTER_BIBLE.md`: vincoli canonici di identità e design.

## Verifiche e blocchi
- **ErMao**: il file richiesto `ERMAO_ZERO_TITULI_V03_CUT.wav` non è stato reperito come file leggibile tramite l'accesso GitHub disponibile in questa run; quindi non sono stati eseguiti ffprobe, controllo sample rate/codec/durata o montaggio audio.
- **Fernan**: il master approvato con cranio superiore completamente calvo e capelli solo ai lati non risulta archiviato. `rayDalio.jpeg` non è stato usato per render.
- **Frame PNG, contact sheet, MP4**: non dichiarati e non generati senza prerequisiti binari/asset verificabili.
- **SYNC_VERIFIED**: non assegnato; stato mantenuto `TIMECODED_PENDING_VISUAL_AUDIO_QA`/fail-closed.

## Ricerca open-source gratuita
- Rhubarb Lip Sync — repository pubblico, CLI per mouth animation da registrazioni vocali; da usare solo dopo verifica della release/licenza nel checkout locale.
- OpenFaceFX — repository pubblico, MIT, pipeline deterministica audio+testo → curve viseme; compatibile concettualmente con il bridge esistente.
- La ricerca non ha importato binari o asset esterni nel repository e non ha registrato materiale con licenza incerta.

## Prossima attività indipendente
1. Recuperare/verificare l'audio ErMao e la NOTE.
2. Eseguire SHA-256 + ffprobe.
3. Preparare storyboard versionato e contact sheet prima del render.
4. Solo dopo prerequisiti: frame numerati, compositing Sync, MP4 640x360 H.264/AAC e QA visivo/audio.

## Nota tecnica
Il repository documenta correttamente una pipeline deterministica gratuita, ma la generazione effettiva dei frame e la verifica ffprobe richiedono un checkout/runtime locale con asset binari disponibili.
