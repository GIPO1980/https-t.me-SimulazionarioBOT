# Routine creativa notturna — 2026-12-19

## Base consultata
- Branch: `main`
- HEAD iniziale: `7619cb5b6d7dc753bfb392437af17e21d5e82b6d`
- Consultati: `sync_engine.py`, `engine.py`, `mouth_engine.py`, `providers/lipsync_bridge.py`, test Sync/Mouth/Bridge, Character Bible, schede ErMao/Fernan, gerarchia motore, standard movimento, production board e manifest 2026-12-18.
- Il motore Sync mantiene la quantizzazione comune e rifiuta conflitti sul medesimo canale; il motore bocca resta un planner grapheme→viseme, non un forced aligner.
- Il profilo Fernan resta correttamente fail-closed: `rayDalio.jpeg` è PROVISIONAL_NOT_APPROVED_MASTER.

## Correzione software applicata
Difetti precedentemente registrati:
- RHU-OVERLAP-001: cue con inizi monotoni ma intervalli sovrapposti accettati.
- RHU-ZERO-001: intervalli a durata zero accettati.

Modifiche su main:
- `assets/animation/providers/lipsync_bridge.py`: validazione stretta `end > start`; controllo dell'inizio rispetto alla fine del cue precedente con tolleranza 1e-6; ordinamento degli inizi conservato.
- `tests/test_animation_lipsync_bridge.py`: aggiunti test per sovrapposizione monotona e durata zero.

Commit:
- Bridge: `5b4843e7b151f520a03c0d2067a2a56336949d40`
- Test: `903365e1d3460e13ffc687310f3a778ec9a964d1`

Read-back GitHub riuscito:
- Blob bridge: `efcb3e399b5b3cd4c6def1f4f5b11d754ac2b04b`
- Blob test: `8daf7001ff0d7733d861d6b93697179f8430c410`

**Test suite non eseguita**: il workflow `.github/workflows/animation-tests.yml` è attivo ma accetta solo `workflow_dispatch`; il connettore disponibile non espone l'azione di dispatch. Non dichiarare test verdi.

## Asset e blocchi
- `ERMAO_ZERO_TITULI_V03_CUT.wav` è nel root; il manifest precedente documenta header PCM mono 24 kHz/16-bit, 80.204 byte e 1,67 s. Ascolto, conteggio pronunce e ffprobe restano non eseguiti. È un cut di prova, non va confuso con un COMBO audio approvato.
- `CASTsteamPunk_INTEGRATO.zip` è nel root (8.224.511 byte). Il manifest precedente contiene solo inventario central-directory e candidati; nessuna estrazione/CRC contenuto/ispezione pixel è stata completata. Il fetch GitHub binario disponibile non decodifica ZIP come UTF-8 e non ha prodotto i byte locali.
- ErMao: la scheda canonica richiede infradito, costume slip e fisico atletico; il candidato template dello ZIP non è stato ispezionato e non è approvato.
- Fernan: master approvato calvo sulla sommità e capelli abbondanti soltanto ai lati non recuperato. Render bloccato.
- Nessun frame PNG, contact sheet, MP4 o GIF generato.
- Nessun ffprobe, ascolto o QA audiovisiva eseguito.
- SYNC_VERIFIED non assegnato; stato TIMECODED_PENDING_VISUAL_AUDIO_QA.

## Ricerca risorse
Nessun asset esterno importato. Restano candidati già censiti Rhubarb Lip Sync (MIT) e OpenFaceFX (MIT); non installati in questa sessione. Nessuna licenza incerta accettata.

## Metriche
- Render/assemblaggio: non eseguiti.
- CPU/GPU e RAM massima: non misurate.
- Dimensioni sorgenti: WAV 80.204 byte; ZIP 8.224.511 byte (valori dal manifest/inventario precedente).
- Output multimediali: zero.

## Prossime attività
1. Ottenere il blob ZIP tramite un canale binario compatibile o checkout locale autorizzato; estrarre in staging, verificare CRC e SHA-256 dei membri.
2. Ascoltare e analizzare WAV ErMao con ffprobe; contare le pronunce e confrontare la NOTE.
3. Eseguire workflow animation-tests e verificare tutti i risultati.
4. Ispezionare visivamente il template ErMao e confrontarlo con la scheda canonica; non promuovere automaticamente.
5. Recuperare il master Fernan approvato; fino ad allora mantenere il gate.
6. Solo dopo i gate: pose chiave, in-between, PNG numerati, contact sheet, MP4 640x360 e QA ffprobe/audio-visiva.

## Integrità e non distruttività
Nessun master, WAV originale o asset binario è stato sovrascritto. Le sole modifiche al codice sono la correzione del parser e i relativi test di regressione.
