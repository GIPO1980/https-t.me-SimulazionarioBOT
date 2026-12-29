# Motore universale della bocca — architettura fonetica e multilingua

## Principio

La bocca non deve essere animata per parola o per singolo personaggio. Si costruisce una libreria di **visemi** (forme visive), alimentata da un frontend linguistico e da una timeline audio. I personaggi condividono il motore; ciascuno possiede una calibrazione geometrica e stilistica del proprio volto.

## Pipeline modulare

1. **Testo**: script narrativo proveniente da `/news`, `/contesto`, report o battuta COMBO.
2. **Frontend linguistico**: normalizzazione e conversione testo → fonemi/gruppi grafemici. Modulo separato per ogni lingua.
3. **Allineamento audio**: quando è disponibile la voce registrata, associare fonemi e parole ai timestamp reali (forced alignment).
4. **Coarticolazione**: fondere o anticipare leggermente visemi adiacenti; evitare cambi rigidi lettera-per-lettera.
5. **Viseme renderer**: convertire il cue in sprite, maschera o rig facciale.
6. **Character calibration**: coordinate, scala, forma e colore della bocca specifici del master.
7. **Camera/render**: usare la stessa timeline per zoom, gesti, espressioni e montaggio.

## Inventario di allenamento / costruzione

Non partire da migliaia di immagini di parole. È più efficiente costruire e verificare, in ordine:

- **Livello 1 — forme base:** riposo, chiusura M/B/P, A, E, I, O, U, labiodentali F/V, lingua L/N/T/D, sibilanti S/Z, posteriori K/G.
- **Livello 2 — coppie e digrammi:** MB/MP, FV, consonante-vocale, vocale-consonante, CH/GH, CI/CE, GI/GE, GN, GLI, QU. Molte lettere condividono lo stesso visema: non duplicare artwork se la forma visiva è equivalente.
- **Livello 3 — triplette e sillabe frequenti:** PRE/PRO/TRA, STR, CHE/CHI, GHE/GHI, SCI/SCE, consonante doppia, attacchi e code sillabiche.
- **Livello 4 — transizioni:** A→M, O→F, E→S e tutte le transizioni realmente necessarie; interpolare tra forme base invece di creare un'immagine per ogni combinazione.
- **Livello 5 — dizionario fonetico:** pronunce eccezionali, nomi ticker, sigle finanziarie, acronimi e nomi propri (es. NVDA, CONSOB, RSI, MACD), con pronuncia italiana approvata.

## Database predisposto per più lingue

Separare il database in quattro tabelle/JSON versionabili:
- `languages`: locale, normalizzatore, G2P/phonemizer, regole di accento.
- `phonemes`: simbolo IPA, lingua, classe articolatoria.
- `visemes`: forma grafica comune e asset.
- `character_mouth_profiles`: personaggio, master/versione, coordinate, trasformazioni, override.

La lingua produce fonemi; i fonemi si raggruppano in visemi universali; il profilo personaggio li rende coerenti con il suo volto. Così un domani si aggiungono inglese, francese o tedesco senza rifare il motore grafico.

## Regola fondamentale per non falsare il risultato

La conversione delle lettere è soltanto una **bozza visiva**: in italiano grafemi e pronuncia non coincidono sempre (C/G, H, accenti, nomi stranieri). La durata proporzionale del testo non è sincronizzazione audio. Il labiale reale deve usare timestamp ricavati dall'audio, con controllo manuale nei punti critici. Se il forced aligner o la lingua non sono disponibili, il report deve dichiarare `PREVIEW`, mai `SYNC_VERIFIED`.

## Integrazione con COMBO e report parlati

- COMBO: l'audio originale fornisce la timeline; eventi gag e visemi si allineano a un unico clock.
- Elena /news e /contesto: il testo del report può essere segmentato in frasi e blocchi respirabili; il renderer labiale è lo stesso.
- Scanner e ticker: mantenere un dizionario di pronuncia per sigle, numeri, percentuali e simboli.
- Zoom: dopo il controllo labiale statico, applicare i sei profili camera senza rigenerare cue o bocca.

## Stato dell'implementazione

Il modulo `assets/animation/mouth_engine.py` implementa un primo inventario condiviso, un frontend grafemico italiano e cue temporali proporzionali per preview, oltre all'adattatore per fonemi già allineati. **Non è ancora un forced aligner e non produce da solo sprite facciali né sync audio verificato.** È la base modulare da estendere con un allineatore e gli asset bocca dei personaggi.


## Integrazione già predisposta con motori open source

Il primo adattatore concreto è [Rhubarb + OpenFaceFX](RHUBARB_OPENFACEFX_INTEGRATION.md). Rhubarb genera cue a timestamp; OpenFaceFX li importa e li coarticola; il bridge campiona i visemi su frame fissi. Le sillabe riutilizzabili diventano un livello cache/artwork sopra cue e timestamp, non una seconda analisi audio indipendente.
