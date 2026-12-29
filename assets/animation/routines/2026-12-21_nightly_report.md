# Routine creativa — 2026-12-21

## Audit iniziale
Repository: `GIPO1980/simulazionario-bot`, branch `main`.
HEAD letto prima delle operazioni: `61a290518cf069f96fde6933357bb803b8354dad` (2026-12-20T21:28:17Z).

Blob verificati:
- `assets/animation/sync_engine.py`: `a8c955cdd6e2d7e70551228366aaf75a4b37dea2`
- `assets/animation/engine.py`: `1909b47ea1059583ff0e3a2b98c182475bae37ed`
- `assets/animation/mouth_engine.py`: `482592ac4a17a064ebc52b075bc7829291d0d5f6`
- `assets/animation/providers/lipsync_bridge.py`: `efcb3e399b5b3cd4c6def1f4f5b11d754ac2b04b`
- `tests/test_animation_sync_engine.py`: `c6d5a2c137e50df27c921f8d1ff408755fb70787`
- `tests/test_animation_mouth_engine.py`: `d10add3a8e48b0e576b914ab42bb2244a83216c6`
- `tests/test_animation_lipsync_bridge.py`: `8daf7001ff0d7733d861d6b93697179f8430c410`
- Character Bible: `media/videos/characters/CHARACTER_BIBLE.md`, blob `8fbde8905dab896551b6ae6f2079c252aac77169`
- ErMao README: `assets/characters/ERMAO_VONTRY/README.md`, blob `5b3d75aa94d2cb9afc8b6e03cc79ec9bd1d8771e`
- Fernan README: `assets/characters/FERNAN_DALIO/README.md`, blob `89758870dd2307e371d251e681ddd9ae5c26001a`
- Sync status: `assets/animation/SYNC_ENGINE_STATUS.md`, blob `7afdd3680c6223453197a98167aa373984611782`
- Previous manifest: `assets/animation/routines/2026-12-20_nightly_manifest.json`, blob `6e8e01354d1e8ed5dd8dc2ae09be39bfd19210be`

## Rilievi critici
1. Il bridge Rhubarb corrente rifiuta già intervalli non finiti, durata non positiva, cue fuori ordine e sovrapposizioni. Non è stata apportata una seconda modifica.
2. ErMao README dice esplicitamente che la reference master non va dichiarata archiviata finché il file non è inserito e approvato. Il profilo `engine.py` punta invece a `assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg` e non imposta `master_approved: false`. Poiché il motore usa il default true, esiste una discrepanza di gate: il prompt builder potrebbe consentire un render senza che il README attesti un master approvato. **Non renderizzare ErMao finché la discrepanza non è risolta e la reference non è verificata/approvata.**
3. Il template ErMao menzionato nell'archivio `CASTsteamPunk_INTEGRATO.zip` è un candidato da estrarre e ispezionare, non automaticamente un master approvato.
4. Fernan resta correttamente bloccato: `rayDalio.jpeg` è provvisorio e non rispetta la calvizie superiore canonica. Il motore imposta `master_approved: false`.
5. Sync è un clock multi-traccia e compositore; mouth_engine è una bozza grafemica, non forced alignment. Il bridge produce curve temporizzate, ma non certifica QA audiovisiva.
6. Il repository dichiara che LTX-Video/Colab dipendono da disponibilità GPU e termini del modello. Non è stata invocata alcuna generazione cloud, Runway, credito o upgrade.

## Archivio e audio
- ZIP `CASTsteamPunk_INTEGRATO.zip`: 8.224.511 byte, Git blob `c9cb169cadde0c0a5a260026020bda04bcc1926c`. Il contenuto binario non è stato materializzato in un filesystem in questa sessione; nessuna estrazione/CRC/pixel review dichiarata.
- WAV `ERMAO_ZERO_TITULI_V03_CUT.wav`: 80.204 byte, Git blob `c39d4b4cc237548644b5f18d2fa094f2bf2ac084`.
- NOTE `ERMAO_ZERO_TITULI_V03_CUT_NOTE.txt`: 383 byte, Git blob `4c6db2dcd2592a1d7b34a84ce0a66532b1d9b960`.
- I valori PCM mono 24 kHz/16 bit e 1,67 s derivano dall'audit/manifest precedente; in questa sessione non sono stati ricalcolati con ffprobe e non è stato ascoltato l'audio. Pronunce non contate.

## Ricerca GitHub
Eseguite tre ricerche repository per software 2D/sprite animation e lip-sync open source. Il connettore non ha restituito risultati utili. Nessun asset importato. I candidati Pencil2D, Synfig, ChitChat e 2D Assets restano quelli del registro 2026-12-20: versioni/licenze da pin e verificare sul commit prima di adozione.

## Output e verifiche
- PNG frame: 0
- Contact sheet: 0
- MP4/GIF: 0
- ffprobe: non eseguito
- Test automatici: non eseguiti (sorgenti consultati; il connettore GitHub non fornisce un runner locale e non è stato avviato un workflow).
- Revisione visiva/audio: non eseguita
- `SYNC_VERIFIED`: NO
- CPU/GPU, RAM, render/assembly time: non misurati
- Servizi/crediti a pagamento: nessuno usato

## Prossime attività indipendenti
1. Materializzare lo ZIP in un ambiente filesystem gratuito, estrarre in staging non distruttivo, verificare CRC32 e SHA-256 per ogni membro e ispezionare i template.
2. Risolvere il gate ErMao tra README e `engine.py`; non cambiare stato di approvazione senza evidenza.
3. Eseguire i tre test pertinenti con unittest/pytest in ambiente locale.
4. Analizzare WAV con ffprobe e ascolto, confrontare NOTE e contare le pronunce; poi Rhubarb + OpenFaceFX.
5. Solo dopo master approvato: key poses, in-betweens, PNG numerati, contact sheet, MP4 640x360 e QA audiovisiva.
6. Fernan: preparare soltanto BOZZA e scheda dopo aver recuperato il primo layout canonico; mai usare rayDalio.jpeg come master.

Nessun originale, master o asset approvato è stato modificato.
