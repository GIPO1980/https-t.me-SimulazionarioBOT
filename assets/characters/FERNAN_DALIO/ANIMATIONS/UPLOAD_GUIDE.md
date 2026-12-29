# Caricare immagini e video da Android

1. Aprire la cartella [ANIMATIONS](./README.md) nel repository GitHub.
2. Entrare nella sequenza corretta: `01_ODDDIOO` oppure `02_CHE_FINE_CHE_HAI_FATTO_MAMMA_MIA_OH`.
3. Caricare le immagini originali in `frames/originals` conservando i nomi e i numeri esattamente come ricevuti. Non rinominare gli originali.
4. Per il montaggio, creare copie di lavoro in `frames/working` convertite in PNG e denominate `frame_00001.png`, `frame_00002.png` e così via, seguendo l'ordine originale. Il renderer COMBO legge questo formato a cinque cifre. Registrare nel manifest la corrispondenza tra nome originale e nome di lavoro.
5. Caricare video ricevuti in `video/source`; non metterli in `video/exports`.
6. Le prove vanno in `working`; solo i video approvati vanno in `exports`.
7. Non cancellare o sostituire gli originali per correggere un'immagine: caricare una nuova variante con versione.

## Nota pratica sui limiti

GitHub via browser mobile è comodo per immagini leggere e piccoli file. Il caricamento web può avere limiti di dimensione e i video grandi non sono adatti al normale Git. Per video oltre circa 25 MB, fermarsi prima dell'upload e scegliere una soluzione di archiviazione adeguata (Git LFS o storage esterno); non comprimere né convertire l'originale senza consenso.

## Dati da annotare dopo l'importazione

- nome file originale e numero del frame;
- sequenza di appartenenza;
- dimensioni e formato;
- eventuale origine/modello/licenza;
- eventuale versione derivata;
- audio associato e timing, se verificati;
- stato: originale, working, generato, approvato o scartato.
