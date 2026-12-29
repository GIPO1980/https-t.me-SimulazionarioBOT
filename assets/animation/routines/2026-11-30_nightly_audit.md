# Routine creativa notturna — audit e preflight
## Data
2026-11-30

## Esito sintetico
- **Pipeline video MP4 360p:** BLOCCATA in questa esecuzione: il runtime non ha accesso al checkout locale né ai file binari del repository, quindi non è stato possibile generare frame PNG, contact sheet, MP4 o eseguire ffprobe/render QA.
- **Sync engine:** implementazione esaminata; il codice distingue correttamente tra timeline manuale/timecoded e stato verificato. Non è stato assegnato `SYNC_VERIFIED`.
- **ErMao:** asset audio e NOTE presenti nel repository; il file NOTE richiede WAV PCM mono 24 kHz 16-bit e segnala che il cut è ancora candidato, non definitivo. La verifica byte-level/durata reale non è stata eseguita per assenza del binario nel runtime.
- **Fernan Dalio:** render correttamente fail-closed. `rayDalio.jpeg` è marcato come reference provvisoria e non approved master; nessun render è stato tentato.
- **Ricerca open-source:** Rhubarb Lip Sync (MIT) è compatibile con il bridge esistente; OpenFaceFX è stato trattato come sperimentale/da verificare separatamente. Nessun asset con licenza incerta è stato importato.

## File canonici consultati
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/CHARACTER_STYLE_HARMONIZATION.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`
- `assets/production/pipeline.py`
- `ERMAO_ZERO_TITULI_V03_CUT_NOTE.txt`
- test animation presenti in `tests/`

## Decisioni tecniche mantenute
1. Preferire pipeline locale deterministica con Pillow/OpenCV + FFmpeg.
2. Generare prima storyboard/frame numerati e contact sheet.
3. Applicare labiale prima della camera.
4. Conservare originali e master; usare sempre derivati versionati.
5. Fermare il gate visuale quando manca un master approvato o non è possibile ascoltare/ispezionare l'output.

## Risorse open-source candidate
| Risorsa | Licenza dichiarata | Uso previsto | Stato |
|---|---|---|---|
| Rhubarb Lip Sync | MIT | cue audio → mouth shapes A–H/X | compatibile con bridge; nessuna importazione |
| OpenFaceFX | MIT indicata nei riferimenti GitHub | curve/codec sperimentali | da isolare e verificare prima di uso produttivo |
| FFmpeg | LGPL/GPL a seconda della build | assemblaggio, mux, ffprobe | già previsto dal workflow |
| Pillow/OpenCV | licenze permissive | compositing, trasformazioni, frame generation | già previsti dal workflow |

## Blocchi precisi
- Nessun checkout locale raggiungibile da questo runtime; `git clone` non ha risolto `github.com`.
- I connettori GitHub hanno restituito il testo dei file, ma non hanno reso disponibili i binari audio/immagini per una verifica effettiva.
- Senza master grafico approvato ErMao e senza accesso binario al WAV non è possibile dichiarare render o sync verificati.

## Prossima attività autonoma prevista
Quando il runtime disporrà dei binari del repository:
1. audit SHA-256 e dimensioni dei master;
2. `ffprobe` su `ERMAO_ZERO_TITULI_V03_CUT.wav`;
3. storyboard 01_start/02_build/03_peak/04_release;
4. frame numerati + contact sheet;
5. cues Rhubarb/OpenFaceFX e timeline Sync;
6. MP4 H.264/AAC 640x360;
7. ffprobe + revisione visiva/audio + manifest versionato.
