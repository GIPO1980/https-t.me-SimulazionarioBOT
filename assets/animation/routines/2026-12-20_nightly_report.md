# Routine creativa notturna — 2026-12-20

## Audit iniziale su main
Branch verificato: `main`. Consultati in questa sessione:
- `assets/animation/sync_engine.py` — blob `a8c955cdd6e2d7e70551228366aaf75a4b37dea2`
- `assets/animation/engine.py` — blob `1909b47ea1059583ff0e3a2b98c182475bae37ed`
- `assets/animation/mouth_engine.py` — blob `482592ac4a17a064ebc52b075bc7829291d0d5f6`
- `assets/animation/providers/lipsync_bridge.py` — blob `efcb3e399b5b3cd4c6def1f4f5b11d754ac2b04b`
- `tests/test_animation_lipsync_bridge.py` — blob `8daf7001ff0d7733d861d6b93697179f8430c410`
- Character Bible e schede ErMao/Fernan, più manifest/report 2026-12-19.

## Correzione bridge: stato verificato
La correzione descritta nel manifest 2026-12-19 è effettivamente presente nel codice attuale:
- rifiuta intervalli non finiti, negativi o con `end <= start`;
- rifiuta cue sovrapposti anche con inizi monotoni;
- conserva il controllo dell'ordine iniziale con tolleranza 1e-6.
I test presenti includono sovrapposizione monotona e cue di durata zero. **La suite non è stata eseguita in questa sessione**: la lettura del sorgente e dei test non equivale a un risultato di test.

## Scoperta tecnica sull'archivio
`CASTsteamPunk_INTEGRATO.zip` è stato recuperato da GitHub con risposta Base64 (non più soltanto inventariato):
- percorso: root del repository;
- blob Git: `c9cb169cadde0c0a5a260026020bda04bcc1926c`;
- contenuto Base64 restituito: 11.148.783 caratteri.
Il runtime di questa sessione non ha un percorso di trasferimento binario locale pronto per decodifica/estrazione e controllo CRC dei membri. Pertanto **nessun membro è dichiarato estratto o ispezionato**. La precedente lista dei candidati template rimane da verificare sui byte estratti.

## Gate canonici
- ErMao: la scheda richiede fisico atletico, infradito e costume slip; il reference visivo deve essere fornito o approvato. Il WAV `ERMAO_ZERO_TITULI_V03_CUT.wav` e la NOTE restano da sottoporre ad ascolto e ffprobe in un runtime locale; il conteggio pronunce non è certificato.
- Fernan: il profilo in `engine.py` è correttamente fail-closed (`master_approved=False`). `rayDalio.jpeg` è provvisorio e non va usato come master; serve il primo layout canonico con sommità calva, capelli solo laterali e pancia pronunciata.
- Sync: il compositor crea una timeline deterministica ma non esegue allineamento forzato né QA visiva/audio. Nessun `SYNC_VERIFIED`.

## Ricerca GitHub / strumenti gratuiti
Candidati documentati, non importati:
- Pencil2D — repository `pencil2d/pencil`, release indicata dal progetto 0.7.2 (26 marzo 2026), GPL-2.0; animazione raster/vettoriale frame-by-frame. Fonte: https://github.com/pencil2d/pencil
- Synfig — `synfig/synfig`, GPL-3.0-or-later; tween vettoriale, rig cut-out e deformazione bitmap. Fonte: https://github.com/synfig/synfig
- ChitChat — `chrisnurse/chitchat-animation`, MIT secondo il README indicizzato; esempio di sprite-sheet visemi e calibrazione. Da verificare sul repository e commit prima di riuso. Fonte: https://github.com/chrisnurse/chitchat-animation
- Tiddybub/2d-assets — raccolta dichiarata CC0, con SOURCE per pacchetto; non importare senza verificare il SOURCE del singolo pack e i file originali. Fonte: https://github.com/Tiddybub/2d-assets

Nessun asset esterno importato; nessuna licenza incerta accettata. Compatibilità: Pencil2D adatto a pose/in-between manuali; Synfig adatto a interpolazione cut-out; ChitChat utile come riferimento tecnico per visemi, non come artwork dei personaggi SIMULazionario.

## Produzione e metriche
- PNG numerati: 0
- contact sheet: 0
- MP4/GIF: 0
- ffprobe e QA audiovisiva: non eseguiti
- test automatici: non eseguiti
- CPU/GPU, RAM massima, tempi render/assemblaggio: non misurati
- nessun master, audio originale o asset approvato sovrascritto.

## Prossime attività indipendenti
1. Ottenere il blob ZIP in un ambiente con trasferimento binario, estrarre in staging e verificare CRC32 + SHA-256 per ogni membro.
2. Ascoltare e misurare il WAV ErMao; verificare numero di pronunce e NOTE prima di qualunque montaggio.
3. Eseguire i test del bridge in ambiente Python compatibile.
4. Ispezionare e confrontare il candidato template ErMao con la scheda canonica; non promuoverlo automaticamente.
5. Mantenere Fernan bloccato finché non è disponibile il master approvato.
6. Solo dopo i gate, produrre key pose, in-between, PNG, contact sheet e MP4 640x360; registrare ffprobe e metriche effettive.
