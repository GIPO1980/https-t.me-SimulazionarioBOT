# Starter pack — movimenti basici sui personaggi caricati

Questo pacchetto collega i primi movimenti alle immagini di riferimento già presenti nel repository. Le immagini originali sono sorgenti master: non vanno ritoccate né sovrascritte.

## Riferimenti visivi verificati nel repository

| Personaggio | Immagine sorgente |
|---|---|
| GIPO | `assets/characters/GIPO/Gipo (steam).jpeg` |
| ErMao Vontry | `assets/characters/ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg` |
| Donropli IVO | `assets/characters/DONROPLI_IVO/IMG_20261128_055355.jpg` |
| Fernan DALIO | `assets/characters/FERNAN_DALIO/F.Dalio.jpeg` |
| Elena Aruttob | `assets/characters/ELENA_ARUTTOB/elena.jpeg` |
| Stefan Inho | `assets/characters/STEFAN_INHO/inho.jpeg` |
| George Colombo | `assets/characters/GEORGE_COLOMBO/colomboG.jpeg` |

I file sopra sono stati individuati nelle rispettive cartelle. Non si presume che siano già ritagli PNG trasparenti o tavole di animazione: prima della generazione vanno verificati in base alla loro composizione.

## Tre movimenti iniziali

### 1. MOV_IDLE — micro-movimento naturale (4–5 secondi)
**Uso:** attesa in studio, ascolto, pausa tra due battute.

**Prompt base image-to-video**
> Usa l'immagine fornita come riferimento vincolante per il personaggio. Mantieni identici volto, età apparente, capelli, corporatura, abiti, accessori e stile. Il personaggio resta nella stessa posizione e nello stesso ambiente. Anima soltanto una respirazione molto leggera, un piccolo movimento naturale delle spalle, due battiti di palpebre non simultanei e un lieve spostamento dello sguardo. Camera fissa, inquadratura stabile, movimento lento e realistico, nessuna trasformazione del volto o del corpo, nessun cambio di abiti o sfondo. Termina tornando a una posa neutra compatibile con il fotogramma iniziale.

**Adattamento per tutti e sette:** non aggiungere caratteristiche non presenti nell'immagine sorgente. Per Fernan mantenere la calvizie centrale/superiore e i capelli soltanto ai lati; Elena resta bionda; George conserva impermeabile beige e distintivo se visibili nella reference; ErMao conserva i suoi tratti approvati.

### 2. MOV_TALK — parlare e gesticolare (5–6 secondi)
**Uso:** battuta in camera o intervento in redazione.

**Prompt base image-to-video**
> Anima il personaggio della reference mentre pronuncia una breve battuta. Conserva rigorosamente la sua identità e il design originale. La bocca compie movimenti piccoli e sincronizzabili con il parlato; la testa fa uno o due cenni naturali; una mano compie un gesto esplicativo contenuto vicino al busto, senza coprire il volto. Il busto resta stabile. Camera fissa, gesto fluido con accelerazione e arresto morbidi. Non inventare dita, non duplicare arti, non cambiare vestiti, volto o proporzioni. Chiudi con bocca rilassata e posa neutra.

**Audio:** usare il campione vocale del personaggio solo se presente e verificato nella sua cartella. Non assegnare la voce di un altro personaggio. La sincronizzazione labiale va eseguita sul file audio effettivo, non su una voce inventata.

### 3. MOV_POINT — indicare un grafico (4–5 secondi)
**Uso:** commento su un dato, titolo o andamento di mercato.

**Prompt base image-to-video**
> Mantieni il personaggio esattamente uguale all'immagine di riferimento. Il personaggio sposta lentamente lo sguardo verso un grafico posto fuori campo alla sua destra, solleva un braccio in modo naturale e indica un punto preciso con l'indice. Mantiene la posizione per un breve istante, poi abbassa il braccio e torna a guardare la camera. Il gesto deve essere anatomicamente corretto, con una sola mano e cinque dita naturali. Camera fissa, nessun movimento del fondale, nessuna modifica al volto o all'abbigliamento. Inizio e fine in posa neutra.

## Schede di adattamento per personaggio

Le tre azioni sopra sono comuni. Applicare questi vincoli quando si seleziona la reference:

- **GIPO:** usare la foto nella cartella GIPO; mantenere l'aspetto e l'abbigliamento effettivamente visibili, senza aggiungere elementi non documentati.
- **ErMao Vontry:** usare lo screenshot caricato come riferimento visivo; voce italiana con accento portoghese riconoscibile quando si applica MOV_TALK.
- **Donropli IVO:** usare la foto caricata; mantenere i tratti del soggetto e il tono satirico stabilito nella sua scheda, senza alterarne l'identità.
- **Fernan DALIO:** cranio centrale e superiore completamente calvo; capelli abbondanti soltanto ai lati, spettinati e appuntiti; corporatura normale/robusta con pancia pronunciata, non eccessivamente obesa; stessa altezza di Elena ed ErMao.
- **Elena Aruttob:** mantenere i capelli biondi e tutti i tratti della reference approvata.
- **Stefan Inho:** usare la foto caricata senza reinterpretare il volto; campione vocale dedicato presente nella cartella.
- **George Colombo:** mantenere impermeabile beige e distintivo quando presenti nella reference; campione vocale dedicato presente nella cartella.

## Stato dei campioni vocali trovati
Sono presenti questi file audio nelle cartelle personaggio:
- GIPO: `jolly.opus`
- Stefan Inho: `voce Stefan Inho.opus`
- George Colombo: `commenda.opus`

Per ErMao ed Elena sono presenti schede con riferimenti vocali, ma non risulta qui verificato un file audio campione nella rispettiva cartella. Non associare automaticamente questi file a personaggi diversi.

## Come trasformare i prompt in clip
1. Caricare l'immagine sorgente del personaggio in uno strumento image-to-video.
2. Incollare uno dei prompt MOV_IDLE, MOV_TALK o MOV_POINT.
3. Impostare 4–6 secondi, camera fissa e intensità del movimento bassa.
4. Generare una prima prova senza audio; verificare che il volto resti stabile.
5. Per MOV_TALK, usare il campione audio del personaggio e generare/sincronizzare il labiale in un passaggio separato, se lo strumento lo richiede.
6. Esportare in MP4 e conservare la prova separata dalla versione approvata.

## Limite operativo di questa consegna
Questo starter pack contiene prompt pronti e collegati ai file sorgente verificati. Non contiene ancora MP4/GIF animati: la connessione GitHub consente di elencare i file del repository ma non di passare direttamente i byte delle immagini a un motore image-to-video o di caricare un video binario generato. Non dichiarare quindi i movimenti come già renderizzati.
