# Routine creativa notturna — 2026-12-08

## Stato
Audit e preparazione indipendente eseguiti sul branch `main`. Nessun render video dichiarato come completato.

## Consultazioni effettuate
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `assets/animation/tools/build_combo.py`
- test bridge, combo builder ed evolution contract
- Character Bible, style harmonization, Sync status, production board e integrazione Rhubarb/OpenFaceFX

## Verifiche
- Il motore Sync usa una timeline deterministica a FPS fissi, rileva conflitti per canale e vieta l'auto-assegnazione di uno stato verificato.
- Il bridge richiede eseguibili esterni gratuiti (Rhubarb + OpenFaceFX + FFmpeg) e produce cue/timeline intermedie auditabili.
- Il renderer combo richiede almeno due PNG numerati coerenti, audio originale e FFmpeg; genera MP4 H.264/AAC, GIF e manifest.
- La specifica canonica mantiene Fernan in fail-closed: `rayDalio.jpeg` è reference provvisoria, non master approvato.

## Attività svolte
1. Preparata la sequence sheet BOZZA per Fernan COMBO_ODDIOO, senza promuovere alcun asset a master.
2. Registrati i gate tecnici: master Fernan approvato mancante; audio ErMao richiesto non reperito come file leggibile nell'accesso corrente.
3. Confermata la pipeline gratuita deterministica: Pillow/OpenCV -> cue Rhubarb/OpenFaceFX -> frame timeline Sync -> frame PNG -> contact sheet -> FFmpeg -> ffprobe -> revisione visiva/audio.
4. Nessun materiale di licenza incerta importato.

## Output non prodotti
- Frame PNG numerati
- Contact sheet
- MP4 640x360 H.264/AAC
- GIF
- ffprobe su asset reali
- SYNC_VERIFIED

## Prossimo gate
Recupero/verifica byte audio ErMao e master Fernan approvato; poi render reale con controllo tecnico e revisione visiva/audio.
