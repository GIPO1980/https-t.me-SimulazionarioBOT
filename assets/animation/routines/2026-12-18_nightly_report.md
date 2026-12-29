# Routine creativa notturna — 2026-12-18

## Ambito e sicurezza
Audit eseguito sul branch `main`, senza servizi/crediti a pagamento, senza modifiche ai motori, senza importare asset esterni e senza sovrascrivere originali. HEAD osservato prima dell'audit: `a37028c8541571757632907f4fa96832e29de7e3`.

## Sorgenti canoniche consultate
- `assets/animation/sync_engine.py` — blob `a8c955cdd6e2d7e70551228366aaf75a4b37dea2`.
- `assets/animation/engine.py` — blob `1909b47ea1059583ff0e3a2b98c182475bae37ed`.
- `assets/animation/mouth_engine.py` — blob `482592ac4a17a064ebc52b075bc7829291d0d5f6`.
- `assets/animation/providers/lipsync_bridge.py` — blob `5003a22a43c6f8ce7b603446f9d028c659c323be`.
- `tests/test_animation_lipsync_bridge.py`, `tests/test_animation_sync_engine.py`, `tests/test_animation_mouth_engine.py`.
- `assets/animation/RHUBARB_OPENFACEFX_INTEGRATION.md`, `assets/animation/CHARACTER_STYLE_HARMONIZATION.md`, `assets/animation/COMBO_PRODUCTION_BOARD.md`, `media/videos/characters/CHARACTER_BIBLE.md`.
- `ERMAO_ZERO_TITULI_V03_CUT_NOTE.txt`.

## WAV ErMao — verifica binaria ripetibile
File: root `ERMAO_ZERO_TITULI_V03_CUT.wav`; dimensione 80.204 byte; Git blob SHA `c39d4b4cc237548644b5f18d2fa094f2bf2ac084`.
Header RIFF/WAVE e chunk fmt/data letti direttamente dai byte base64 restituiti da GitHub:
- AudioFormat 1 (PCM integer)
- 1 canale, 24.000 Hz, 16 bit
- byte rate 48.000, block align 2
- data chunk 80.160 byte
- durata calcolata dataBytes / byteRate = **1,670000 secondi**.
La NOTE indica estratto 2,88–4,55 s dalla sorgente, seconda pronuncia mantenuta, PCM mono 24 kHz/16 bit. La durata del file coincide con l'intervallo dichiarato (1,67 s).
Non eseguiti ffprobe, ascolto umano, conteggio effettivo delle pronunce o verifica acustica. Non si dichiara approvata la voce definitiva.

## Archivio ZIP — inventario central directory
`CASTsteamPunk_INTEGRATO.zip`: 8.224.511 byte, Git blob SHA `c9cb169cadde0c0a5a260026020bda04bcc1926c`. La central directory ZIP è stata letta: 25 entry (8 directory e 17 file), tutti i file elencati con metodo DEFLATE. Nomi e dimensioni non compressi:
- `Ermao_Vontry/template.png` — 741.585 byte, CRC32 central directory `33cabd64`.
- `Ermao_Vontry/VOCE.WAV` — 539.862 byte, CRC32 `22b80a47`.
- `Fernan_Dalio/template.png` — 738.102 byte, CRC32 `8109eba5`.
- `Fernan_Dalio/VOCE.WAV` — 569.498 byte, CRC32 `1b8bae69`.
- template PNG e VOCE.WAV anche per Dante Minsky, Elena Arrutob, George Colombo, Gipo Tranfy, Ivo Donropli e Stefan Inho.
- `matrice_inquadrature_e_bocca.csv` — 817 byte, CRC32 `021d958a`.

Limite importante: l'estrazione DEFLATE e l'ispezione pixel/audio dei membri ZIP non sono state completate in questo runtime. I nomi e le dimensioni sono inventario, non prova di approvazione, identità visiva, integrità CRC o compatibilità. I due template restano CANDIDATE_NOT_VISUALLY_INSPECTED. Il template Fernan non supera il gate del master: il motore e la Bible confermano che `rayDalio.jpeg` è provvisorio e che serve il primo layout approvato con cranio superiore calvo. Non è stato renderizzato.

## Difetto confermato nel parser Rhubarb
In `load_rhubarb_cues`:
- `previous` memorizza solo l'inizio precedente, quindi intervalli con inizi monotoni ma sovrapposti sono accettati.
- la condizione `end < start` ammette durata zero.
I test esistenti verificano inizi fuori ordine, non sovrapposizione con inizi monotoni né durata zero. La correzione è definita ma NON applicata; i test NON sono stati eseguiti.
Nota di precisione: `sync_engine.py` ha già un controllo di sovrapposizione per eventi sullo stesso canale, dopo quantizzazione a frame. Il difetto qui riguarda specificamente il parser Rhubarb, non il compositor condiviso.

## Motori e gate
- `sync_engine.py`: timebase deterministica, intervalli half-open, conflitti stesso canale, stati consentiti solo DRAFT/TIMECODED; non esegue forced alignment né render.
- `engine.py`: Fernan è fail-closed con `master_approved=False`; ErMao usa il riferimento individuale nel profilo, da confrontare con il candidato ZIP prima dell'uso.
- `mouth_engine.py`: grapheme→viseme di bozza, non allineatore audio.
- `lipsync_bridge.py`: Rhubarb → OpenFaceFX → mouth_frames; dipendenze esterne non verificate localmente in questa run.

## Ricerca risorse gratuite
- Rhubarb Lip Sync 1.14.0, MIT, repository https://github.com/DanielSWolf/rhubarb-lip-sync; compatibile con cue 2D timestampati; non importato.
- OpenFaceFX 0.24.0, MIT, https://github.com/OpenFaceFX/OpenFaceFX; Python, NumPy come dipendenza runtime dichiarata, pipeline viseme/curve; release pubblicata 30 luglio 2026 secondo pagina Releases consultata; non importato.
Fonti: https://github.com/DanielSWolf/rhubarb-lip-sync/releases ; https://github.com/DanielSWolf/rhubarb-lip-sync/blob/master/LICENSE.md ; https://github.com/OpenFaceFX/OpenFaceFX/releases ; https://github.com/OpenFaceFX/OpenFaceFX/blob/main/LICENSE .
Licenze MIT confermate nelle fonti. Versioni e compatibilità vanno comunque provate nell'ambiente locale prima dell'adozione.

## Output e verifiche
- PNG numerati: 0.
- Contact sheet: 0.
- MP4/GIF: 0.
- ffprobe su media: non eseguito.
- test unitari/CI: non eseguiti.
- QA visiva/audio: non eseguita.
- CPU/GPU, RAM massima, tempi render/assemblaggio: non misurati.
- `SYNC_VERIFIED`: false.
- stato: `TIMECODED_PENDING_VISUAL_AUDIO_QA`.

## Prossime attività
1. Ottenere un ambiente locale gratuito per estrarre lo ZIP; verificare CRC e ispezionare i due template, confrontando ErMao con la sua reference individuale e Fernan con il design bald-crown.
2. Ascoltare WAV ErMao e NOTE, contare le pronunce, eseguire ffprobe e SHA-256 sul file estratto localmente.
3. Correggere il parser Rhubarb con controllo end precedente e intervalli strettamente positivi; aggiungere test per overlap monotono, zero-duration, boundary adiacente e cue consecutivi validi; eseguire test.
4. Solo dopo l'ispezione del master ErMao: key poses, in-betweens, PNG numerati, contact sheet, render 640x360 e QA ffprobe/audio/video.
5. Fernan resta bloccato fino a recupero/approvazione del master corretto.
