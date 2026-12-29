# SIMULazionario — routine creativa notturna 2026-12-16

## Esito sintetico

Audit aggiornato su `main`. È stata corretta una falsa conclusione delle routine precedenti: **`ERMAO_ZERO_TITULI_V03_CUT.wav` e la relativa NOTE esistono nella root del repository**, non in `assets/characters/ERMAO_VONTRY/`. I byte del WAV sono stati letti dalla GitHub Contents API in memoria e il contenuto RIFF/WAVE è stato analizzato; il file non è stato materializzato nel runtime locale e `ffprobe` non è stato eseguito.

Nessun master, originale o variante approvata è stato modificato. Nessun servizio o credito a pagamento utilizzato.

## Baseline consultata

Branch: `main`
HEAD all'inizio della run: `91691696b7d43c59341c30ff30da7f692404e1a8`

Consultati:
- `assets/animation/sync_engine.py`
- `assets/animation/engine.py`
- `assets/animation/mouth_engine.py`
- `assets/animation/providers/lipsync_bridge.py`
- `tests/test_animation_lipsync_bridge.py`
- `tests/test_animation_sync_engine.py`
- `tests/test_animation_mouth_engine.py`
- `assets/animation/SYNC_ENGINE_STATUS.md`
- `assets/animation/COMBO_PRODUCTION_BOARD.md`
- `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`
- `assets/animation/CHARACTER_STYLE_HARMONIZATION.md`
- `assets/animation/ANIMATION_TIMING_STANDARD.md`
- `assets/animation/ANIMATION_ENGINE_HIERARCHY.md`
- `media/videos/characters/CHARACTER_BIBLE.md`
- `assets/characters/ERMAO_VONTRY/README.md`
- `assets/characters/ERMAO_VONTRY/VOICE.md`
- `assets/characters/FERNAN_DALIO/README.md`
- manifest e report della run 2026-12-15.

## Recupero ErMao — risultato nuovo e verificabile

Percorsi reali in `main`:
- Audio: `ERMAO_ZERO_TITULI_V03_CUT.wav` (root).
- NOTE: `ERMAO_ZERO_TITULI_V03_CUT_NOTE.txt` (root).
- Originale citato dalla NOTE: `ERMAO_V01_LONGCAT_ZERO TITULI serio.wav` (root; presenza confermata dalla directory GitHub, 253.996 byte, Git blob SHA `9a774d20e4d315dc204d36e59dd6789cb79386ca`; la NOTE dichiara che resta preservato. I byte dell'originale non sono stati analizzati in questa run).
- Reference immagine presente nella cartella personaggio: `assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg`.

Contenuto NOTE verificato:
- estratto da 2,88 s a 4,55 s della sorgente;
- conserva la seconda pronuncia;
- candidato non ancora approvato come voce definitiva;
- WAV PCM mono 24 kHz, 16-bit.

Analisi diretta dei byte WAV ottenuti dalla GitHub API:
- dimensione: 80.204 byte;
- header: RIFF/WAVE;
- formato PCM integer (format tag 1);
- mono, 24.000 Hz, 16 bit;
- 40.080 campioni, 80.160 byte nel chunk dati;
- durata calcolata dai campioni: **1,670 s**;
- SHA-256: `14ab1eaf784fb16c2fdde9dfcea7224db61be6bd72e7ddd0b8676ef2f8b447bb`;
- Git blob SHA: `c39d4b4cc237548644b5f18d2fa094f2bf2ac084`.

La durata di 1,670 s coincide con l'intervallo dichiarato nella NOTE (4,55 − 2,88 s). Questa è una verifica binaria/header e aritmetica, **non** una verifica ffprobe e **non** sostituisce ascolto, conteggio effettivo delle pronunce o approvazione vocale. Un'analisi d'inviluppo ha mostrato tre gruppi di energia separati, ma non è una misura affidabile del numero di pronunce: il conteggio resta non verificato.

### Template ErMao e archivio CAST

La cartella canonica `assets/characters/ERMAO_VONTRY/` contiene README, PHRASES, VOICE e la screenshot JPG; il README dice di non dichiarare l'immagine come master finché non sia stata approvata. Non è quindi autorizzato un render basato soltanto su quella screenshot.

È stata inoltre ispezionata in memoria la directory centrale ZIP di `CASTsteamPunk_INTEGRATO.zip` (root, 8.224.511 byte; Git blob SHA `c9cb169cadde0c0a5a260026020bda04bcc1926c`). L'archivio contiene 25 voci, tra cui:
- `Ermao_Vontry/template.png` (741.585 byte);
- `Ermao_Vontry/VOCE.WAV` (539.862 byte);
- `Fernan_Dalio/template.png` (738.102 byte);
- `Fernan_Dalio/VOCE.WAV` (569.498 byte);
- `matrice_inquadrature_e_bocca.csv`.

Questi sono **candidati presenti nell'archivio**, non master approvati: i PNG non sono stati estratti/ispezionati visivamente in questa run, non è stata verificata la loro corrispondenza al costume azzurro di ErMao o al design canonico di Fernan e non è stata verificata l'approvazione umana. Non sono stati importati o copiati.

## Fernan Dalio — BOZZA e blocco corretto

La Character Bible e il README confermano:
- cranio centrale e superiore completamente calvo;
- capelli abbondanti, spettinati e appuntiti soltanto ai lati;
- corpo robusto/normale con pancia pronunciata, non eccessivamente obeso;
- altezza coerente con Elena ed ErMao.

`rayDalio.jpeg` resta `PROVISIONAL_NOT_APPROVED_MASTER` e mostra capelli sulla sommità: non utilizzabile come master. L'eventuale `Fernan_Dalio/template.png` dentro CAST resta candidato da estrarre e confrontare, non approvato. È stata preparata una scheda BOZZA con layer plan e sequenza, senza inventare coordinate di ancoraggio: pivot, maschere e ancoraggi richiedono il master corretto.

## Audit tecnico del motore condiviso

- `sync_engine.py`: timebase deterministica, tracce indipendenti e conflitti per canale; accetta soltanto gli stati draft/timed pending, non consente auto-promozione a `SYNC_VERIFIED`.
- `engine.py`: blocca correttamente Fernan quando il master approvato manca.
- `mouth_engine.py`: grapheme→viseme italiano proporzionale; è una bozza, non un forced aligner.
- `lipsync_bridge.py`: Rhubarb → OpenFaceFX → timeline mouth frames; produce JSON intermedi, non PNG o video e non certifica il sync.
- **Rilievo da correggere in una successiva patch testata:** `load_rhubarb_cues()` verifica l'ordine degli start, ma non rifiuta esplicitamente intervalli sovrapposti con start ordinati. Il test chiamato `test_rejects_overlapping_out_of_order_starts` verifica soltanto start fuori ordine; non copre il caso di sovrapposizione con start monotoni. Non è stata applicata una patch senza possibilità di eseguire i test.

## Ricerca risorse open-source — nessuna importazione

| Risorsa | Versione verificata | Licenza verificata | Percorso/manifesto | Compatibilità |
|---|---|---|---|---|
| Rhubarb Lip Sync | v1.14.0, release 2025-04-03 | MIT, `LICENSE.md` | `DanielSWolf/rhubarb-lip-sync` | Cue labiali timestampati; testare accuratezza italiana; non importato |
| OpenFaceFX | v0.24.0, release 2026-07-30 | MIT, `LICENSE` | `OpenFaceFX/OpenFaceFX` | Curve viseme/coarticolazione offline; compatibile concettualmente con bridge; non importato |
| Pencil2D | v0.7.2, release 2026-03-13 | GPL-2.0, `LICENSE.TXT` | `pencil2d/pencil` | Animazione 2D frame-by-frame e timeline; candidato per sequence review; non importato |
| Synfig | v1.5.5, release 2026-03-16 | GPL-3.0, `LICENSE` | `synfig/synfig` | Interpolazione vettoriale/keyframe; candidato per motion layer; non importato |
| OpenToonz | release corrente non selezionata | GitHub API: `NOASSERTION` | `opentoonz/opentoonz` | Escluso fino a verifica completa della licenza applicabile |

Nessun nuovo sprite/template esterno è stato importato: non è emerso un pacchetto con provenienza, licenza e compatibilità sufficientemente verificabili e coerenti con l'identità dei personaggi. L'archivio CAST è un asset già presente nel repository e resta in sola lettura.

## Stato produzione

- WAV: byte letti e header analizzato; **ffprobe non eseguito**.
- Conteggio pronunce/ascolto: non verificato.
- Template ErMao approvato: non confermato; candidati nell'archivio non ancora ispezionati.
- Master Fernan approvato: assente.
- Sequence sheet ErMao: BOZZA, nessun cue labiale temporizzato.
- Character sheet Fernan: BOZZA_SPEC_ONLY.
- Frame PNG numerati: non generati.
- Contact sheet visivo: non generato.
- MP4 640×360 H.264/AAC: non generato.
- GIF: non generata.
- Test automatici: sorgenti dei test consultate, ma non eseguiti; il workflow `animation-tests.yml` è solo `workflow_dispatch` e il connettore disponibile non espone dispatch.
- QA visiva/audio: non eseguita.
- `SYNC_VERIFIED`: non assegnato. Stato mantenuto `TIMECODED_PENDING_VISUAL_AUDIO_QA`.

## Tempi e risorse

- Tempo wall-clock preciso della run: non misurato dal runtime.
- CPU/GPU: non misurati.
- RAM massima: non misurata.
- Dimensione sorgenti verificate: WAV 80.204 byte; ZIP CAST 8.224.511 byte.
- Dimensioni output render: non applicabili, nessun render prodotto.
- Nessun credito o servizio a pagamento utilizzato.

## Prossime attività

1. Estrarre in ambiente isolato i due template candidati dall'archivio CAST e ispezionarli visivamente, senza copiarli sopra gli originali.
2. Verificare che il template ErMao corrisponda al fisico muscoloso e costume azzurro e ottenere/registrare approvazione prima del render.
3. Eseguire `ffprobe` sul WAV reale, ascoltare il file e contare le pronunce; confrontare il risultato con la NOTE.
4. Correggere il controllo di sovrapposizione Rhubarb con test dedicato e testare localmente.
5. Generare pose chiave e in-between, PNG numerati e contact sheet; soltanto dopo assemblare MP4 e verificare con ffprobe e QA audio/video.
6. Per Fernan, confrontare `Fernan_Dalio/template.png` con il design canonico; mantenere BOZZA finché non sia approvato il master calvo ai lati.
