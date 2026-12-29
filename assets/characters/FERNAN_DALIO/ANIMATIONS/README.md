# Fernan Dalio — Archivio animazioni

Archivio canonico e versionato delle sequenze animate di Fernan Dalio. È separato dai master del personaggio, dai prompt di generazione e dal motore Sync.

## Sequenze registrate

| ID | Battuta/audio | Fotogrammi attesi | Stato |
|---|---|---:|---|
| `01_ODDDIOO` | «ODDDIOO» | 4 | Ricevuti 1 JPG (`oddioomo3.jpg`) + audio MP3 nella cartella; sequenza incompleta |
| `02_CHE_FINE_CHE_HAI_FATTO_MAMMA_MIA_OH` | «Che fine che hai fatto mamma mia oh» | circa 20 | Ricevuti 1 JPG (`dalio che fine che hai fatto.jpg`) + audio MP3 nella cartella; sequenza incompleta |

I conteggi sono quelli comunicati dall'utente e saranno verificati quando verranno importate le immagini.

## Struttura di ogni sequenza

- `frames/originals/`: immagini ricevute, intatte e nell'ordine originale.
- `frames/working/`: copie di lavoro, ritagli e prove; mai sostituire gli originali.
- `audio/`: copia di lavoro o riferimento all'audio; il master canonico resta nella cartella Fernan.
- `video/source/`: video di riferimento forniti dall'utente.
- `video/working/`: prove e montaggi intermedi.
- `video/exports/`: esportazioni approvate.
- `notes/`: timing, ordine, note Sync, prompt e decisioni.

Le cartelle saranno materializzate da GitHub quando verrà aggiunto il primo file. Ogni nome file deve mantenere il numero di sequenza, ad esempio `frame_00001.png`, `frame_00002.png`.

## Regole di conservazione

1. Gli originali ricevuti non si modificano, non si rinominano senza mantenere una copia e non si sovrascrivono.
2. Ogni modifica va salvata in `working/` con suffisso versione (`_v01`, `_v02`).
3. La sequenza numerata dell'utente è la fonte dell'ordine: non riordinare per somiglianza o interpretazione.
4. Non generare fotogrammi mancanti senza marcarli chiaramente come generati.
5. Audio originali e master video approvati restano intatti. I collegamenti agli audio già presenti sono riportati nelle schede delle sequenze.
6. Nessun video è approvato solo perché esportato: serve revisione dell'utente.
7. Le animazioni finali seguono lo standard SIMULazionario: MP4 360p (640×360 landscape di riferimento) e disclaimer audiovisivo ufficiale integrale quando richiesto dallo standard video.

## Limiti GitHub

Il repository è l'indice versionato e il deposito degli asset leggeri. Per file video pesanti non usare upload ripetuti nel normale storico Git: GitHub blocca i singoli file oltre 100 MB e l'interfaccia web ha limiti di caricamento inferiori. Se un video supera circa 25 MB, valutare Git LFS o un archivio esterno controllato, senza duplicare inutilmente versioni pesanti. Non attivare servizi a pagamento senza consenso.

## Collegamenti

- [Sequenza ODDDIOO — 4 frame](./01_ODDDIOO/README.md)
- [Sequenza «Che fine…» — circa 20 frame](./02_CHE_FINE_CHE_HAI_FATTO_MAMMA_MIA_OH/README.md)
- [Guida di caricamento da Android](./UPLOAD_GUIDE.md)
- [Scheda master Fernan Dalio](../README.md)
- [Standard video SIMULazionario](../../../../VIDEO_FORMAT_STANDARD.md)
- [Catalogo Sync Fernan](../SYNC_CATALOG.md)
