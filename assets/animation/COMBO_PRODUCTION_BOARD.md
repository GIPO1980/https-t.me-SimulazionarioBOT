# SIMULazionario — COMBO production board

**Priorità operativa:** 28–29 novembre 2026
**Obiettivo:** sviluppare storyboard evolutivi e montaggi per i personaggi, associando i vocali originali già predisposti. Nessuna attività va dichiarata completata senza file visivi e render verificabili.

## Convenzione audio
Tutti gli audio destinati a gag, reazioni e sequenze animate iniziano con `COMBO_`. La rinomina non modifica i byte del file. I file originali restano conservati come asset canonici con il nuovo nome.

## Pipeline standard per TUTTI i montaggi
1. Preparare storyboard e varianti dei fotogrammi con Python/Pillow.
2. Usare OpenCV quando servono tracking, interpolazione o compositing frame-by-frame.
3. Sincronizzare il file audio `COMBO_*` sul frame-evento e produrre GIF + MP4 con FFmpeg.
4. MP4 H.264 + AAC, 360p; GIF e MP4 con identiche dimensioni.
5. Conservare master, storyboard, script, manifest, audio e output.
6. Verificare tecnicamente e con controllo visivo. Colab gratuito è opzionale; GPU non garantita. Il renderer comune è `assets/animation/tools/build_combo.py`.

## Matrice personaggi / combo

| Personaggio | Audio disponibili | Primo sviluppo evolutivo | Stato effettivo |
|---|---|---|---|
| FERNAN DALIO | `COMBO_ODDDIOO.mp3`; `COMBO_che fine che hai fatto mamma mia oh!.mp3` | COMBO_ODDIOO: pressione → panico → rottura capello sul frame audio → quattro swing. Seconda combo: delusione/compassione, storyboard da definire. | Specifica ODDIOO archiviata; storyboard e render da produrre. |
| GIPO | `COMBO_jolly.opus` | Reazione/entrata di GIPO da associare al contenuto effettivo dopo ascolto. | Audio presente; combo e storyboard da definire. |
| GEORGE COLOMBO | `COMBO_commenda.opus` | Reazione investigativa / scoperta, da associare dopo ascolto. | Audio presente; combo e storyboard da definire. |
| STEFAN INHO | `COMBO_voce Stefan Inho.opus` | Reazione / trend e LONG, da associare dopo ascolto. | Audio presente; combo e storyboard da definire. |
| ELENA ARUTTOB | `COMBO_janet_original.wav` (reference condivisa con La Tranfa) | Reazione informativa / passaggio news, solo dopo conferma del contenuto e della destinazione. | Reference presente; non considerarla voce finale approvata. |
| LA TRANFA DI SPADE | Reference Janet condivisa; nessun audio combo dedicato verificato | UP/DOWN: animazioni visive canoniche; audio dedicato solo se presente e attribuito. | Master/linee visive da rispettare; asset animati finali da produrre/verificare. |
| ERMAO VONTRY | Nessun file audio originale presente | Preparare storyboard visivo per movimenti non dipendenti dal parlato; associare audio solo dopo recupero autorizzato. | Audio mancante; non inventare né clonare. |
| DONROPLI IVO | Nessun file audio originale presente | Preparare storyboard visivo per gesti/pose; associare audio solo dopo recupero autorizzato. | Audio mancante; non inventare né clonare. |

## Regole di produzione e priorità

### Priorità 1 — FERNAN COMBO_ODDIOO
È il primo master evolutivo da completare perché ha una battuta originale chiaramente associata e una sequenza già specificata. Il frame della rottura del capello coincide esattamente con l'attacco di `COMBO_ODDDIOO.mp3`; il capello esegue quattro swing completi. Il `rayDalio.jpeg` attuale mostra capelli sulla sommità e non può essere trattato come master definitivo: recuperare/approvare il primo layout con cranio superiore completamente calvo prima di creare le tavole definitive.

### Priorità 2 — FERNAN COMBO_CHE_FINE
Costruire una seconda combo distinta, senza riutilizzare la sequenza ODDIOO: delusione/compassione comica. Definire espressioni, gesti e timing soltanto dopo aver ascoltato l'audio originale.

### Priorità 3 — audio campione GIPO, GEORGE e STEFAN
Preparare storyboard visivi e schede combo, ma non attribuire parole o azioni specifiche ai file OPUS finché non vengono ascoltati.

### Priorità 4 — ELENA / TRANFA
Trattare Janet come reference condivisa, non come prova di voce finale già approvata. Distinguere le identità: Elena conserva l'inflessione brianzola; La Tranfa usa italiano naturale senza accento inglese.

### Priorità 5 — ERMAO e DONROPLI IVO
Sviluppare i movimenti visivi basici con i rispettivi master già archiviati; non creare audio sintetici né assegnare voci di altri personaggi.

## Struttura standard dei file
- Storyboard: `assets/animation/storyboards/<PERSONAGGIO>/<COMBO>/`
- Frame: `01_start.png`, `02_build.png`, `03_peak.png`, `04_release.png` + intermedi numerati.
- Script: `assets/animation/renders/<PERSONAGGIO>/<COMBO>/`
- Output: `<COMBO>.gif`, `<COMBO>.mp4`, `manifest.json`.

## Stato del board
Questo documento è un piano operativo e una matrice di asset. Non dichiara storyboard, GIF o MP4 come già creati. Aggiornare lo stato solo dopo aver verificato i file effettivi nel repository.


## Renderer condiviso predisposto
Il renderer `assets/animation/tools/build_combo.py` automatizza il mux audio sincronizzato sul frame-evento e l'esportazione MP4 H.264/AAC + GIF. I fotogrammi evolutivi devono prima essere prodotti con Pillow/OpenCV. Test aggiunti in `tests/test_combo_builder.py`; non dichiarare i test verdi finché non vengono eseguiti in un ambiente con Pillow e FFmpeg.


## Verifica renderer — 28 novembre 2026
È stato eseguito un test isolato del flusso Pillow + FFmpeg con 48 frame sintetici a 24 fps e audio di prova:
- MP4 generato: H.264 + AAC, 640×360.
- GIF generata: 640×360, stesse dimensioni del MP4.
- Frame-evento: 12 (zero-based); ritardo audio verificato: 500 ms.
- Tre test unitari del renderer superati nell'ambiente isolato.

**Limite della verifica:** è un test tecnico della pipeline con materiale sintetico, non un'animazione di personaggio. Non certifica ancora i file del repository eseguiti direttamente, né la qualità visiva, né una combo definitiva.


## Nuovo pilastro comune — labiale e camera

- [Standard zoom + lip-sync](ZOOM_AND_LIPSYNC_STANDARD.md): regola unica per tutti i personaggi presenti e futuri.
- [Motore zoom](camera.py): sei profili parametrici, ciascuno reversibile IN/OUT.
- [Test automatici zoom](../../tests/test_animation_camera.py): coprono profili, estremi IN/OUT e input non validi.

**Ordine obbligatorio:** master identitario → audio originale → cue labiali → controllo in primo piano statico → zoom IN/OUT → compositing → render e verifica.

**Stato:** motore zoom e test aggiunti al repository; il test locale del codice appena aggiunto deve ancora essere eseguito. Nessun lip-sync fonemico reale o video di personaggio viene dichiarato completato.

## Verifica zoom — 28 novembre 2026

Il modulo `camera.py` e i relativi quattro test sono stati recuperati dal repository e provati in un ambiente Python isolato: **4 test superati**. La verifica copre sei profili, estremi di zoom IN/OUT e rifiuto degli input non validi.

**Limite:** test del motore parametrico, non render di sei zoom su ciascun personaggio. Il codice è presente nel repository; il controllo visivo su volti reali resta da eseguire.

## Pilastro aggiunto — motore bocca trasferibile

- [Modulo mouth_engine.py](mouth_engine.py)
- [Standard e database multilingua](MOUTH_ENGINE_MULTILINGUAL_STANDARD.md)
- [Test](../../tests/test_animation_mouth_engine.py)

Il motore dispone di visemi condivisi, regole italiane preliminari e un'interfaccia che accetta fonemi già allineati. Stati corretti: **base software aggiunta; test da eseguire nel repository; artwork bocca e forced alignment audio non ancora completati**.

## Integrazione motori esterni — 28 novembre 2026

**Decisione produttiva:** riusare i due progetti MIT invece di ricostruire da zero il lip-sync:
- Rhubarb produce cue bocca timestampati dall'audio (recognizer `phonetic` per l'italiano; precisione da verificare sui nomi e sulle sigle).
- OpenFaceFX importa i cue Rhubarb, applica coarticolazione e genera curve viseme.
- Il bridge SIMULazionario campiona le curve a FPS fissi e crea il manifesto `mouth_frames.json` collegabile ai frame/sprite dei personaggi.

File: [bridge operativo](providers/lipsync_bridge.py), [standard e istruzioni](RHUBARB_OPENFACEFX_INTEGRATION.md), [test](../../tests/test_animation_lipsync_bridge.py).

**Stato verificato:** bridge, parser, timeline frame e test sono stati aggiunti al repository; GitHub Actions è stata aggiornata per eseguire anche i test camera/mouth/bridge. Il run CI risultante è ancora da verificare. Nessuna clip personaggio con sync labiale visivamente approvato viene dichiarata finché non si installano i due motori, si processa una voce COMBO reale e si controlla il render.

**Criterio di completamento del pilastro software:** output Rhubarb originale + curve OpenFaceFX + frame timeline deterministica; la produzione degli asset bocca e la prova visiva su Fernan/Elena restano il successivo gate artistico.
