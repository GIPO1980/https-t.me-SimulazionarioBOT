# Standard comune per i modelli di movimento — SIMULazionario

## Obiettivo
Costruire una libreria di movimenti riutilizzabili per animare tutti i personaggi approvati in video, mantenendo identità, proporzioni, abiti e stile grafico costanti da un fotogramma all'altro. Non basta generare una sequenza di immagini: ogni movimento deve avere una descrizione ripetibile, un punto di partenza, una progressione e una posa finale.

## Principio fondamentale: personaggio separato dal movimento
- Il **modello del personaggio** stabilisce chi è: volto, capelli, corporatura, altezza, abiti, accessori e voce.
- Il **modello di movimento** stabilisce che cosa fa: gesto, direzione, ritmo, intensità, durata e posa finale.
- Il **modello di scena** stabilisce dove lo fa: ambiente, oggetti, camera, luce e interazioni.
- La generazione combina i tre livelli senza riscrivere o reinterpretare l'identità del personaggio.

Un movimento approvato deve poter essere applicato a personaggi diversi, adattando ampiezza e postura alla loro corporatura, senza trasferire caratteristiche fisiche o facciali.

## Sistema facciale modulare e condiviso

Gli elementi facciali ricorrenti devono essere progettati come componenti riutilizzabili, così da ridurre le generazioni ridondanti e rendere sostenibile la produzione di video lunghi.

- Creare una libreria comune di componenti per **occhi, sopracciglia, bocche, forme di espressione e fonemi**.
- Gli stessi componenti di base possono essere riutilizzati su più personaggi, con adattamenti di scala, posizione, forma e colore per rispettare il volto master di ciascuno.
- La condivisione dei componenti non autorizza a uniformare i volti: ogni personaggio deve restare immediatamente riconoscibile.
- Le bocche devono poter essere sincronizzate con il parlato; durante un dialogo si anima soltanto la bocca del personaggio che sta parlando.
- Le varianti estetiche individuali sono obbligatorie quando previste dalla scheda personaggio.

### Varianti femminili già concordate
- **ELENA ARUTTOB:** occhi con ciglia femminili e rossetto rosa.
- **LA TRANFA DI SPADE:** occhi con ciglia femminili e rossetto rosa.
- Le due varianti condividono la regola estetica, ma non devono rendere uguali i rispettivi volti o le rispettive identità.

### Vincolo facciale specifico — STEFAN INHO

- La barba di STEFAN INHO deve **circondare sempre tutta la bocca**: non deve interrompersi, sparire sul mento o lasciare scoperta una parte del contorno della bocca.
- Il colore standard della barba è **grigio**.
- **Unica eccezione approvata: barba completamente bianca** quando la performance media degli indici appartenenti al campione BNP è pari o inferiore a **−0,9%** e la condizione è verificata sulla **maggioranza degli indici del campione**.
- La condizione va verificata sui dati del campione BNP effettivamente raccolti: almeno la maggioranza degli indici deve registrare una performance pari o inferiore a −0,9%. Non basta il ribasso di un singolo indice, di un singolo titolo o di una minoranza degli indici.
- Se i dati BNP sono incompleti, non aggiornati o non consentono di verificare la maggioranza, mantenere la barba grigia: non dedurre né inventare l'attivazione della scena.
- La barba bianca è un segnale visivo eccezionale e condizionato al dato aggregato BNP; non va applicata per scelta estetica né resa permanente.
- Quando la condizione non è più soddisfatta, tornare alla barba grigia standard.

### Archivio dei componenti facciali
- `assets/animation/facial-components/eyes/` — occhi e varianti.
- `assets/animation/facial-components/eyebrows/` — sopracciglia.
- `assets/animation/facial-components/mouths/` — bocche e fonemi.
- `assets/animation/facial-components/expressions/` — espressioni riutilizzabili.
- `assets/animation/facial-components/character-overrides/` — adattamenti individuali approvati.
- Ogni componente deve avere versione, anteprima, compatibilità, istruzioni d'uso e personaggi sui quali è stato verificato.

## Gag collettiva BEAR — reazione al crollo dei mercati

Questa sequenza è una gag corale coordinata: le reazioni dei personaggi si attivano nello stesso contesto di forte ribasso del campione di mercato BNP. Non sono gag casuali né segnali operativi.

### Condizione comune di attivazione
- Usare il campione di **7 indici/mercati** raccolto da BNP.
- La sequenza catastrofica si attiva soltanto quando il ribasso è diffuso e la performance media del campione raggiunge **−0,9% o peggio**, con conferma sulla maggioranza degli indici campionati.
- Un calo medio di **−0,3% non attiva** la sequenza catastrofica.
- Prima dell'attivazione verificare i dati BNP aggiornati e la copertura della maggioranza del campione. Se i dati sono incompleti o non verificabili, non attivare la gag.
- Le reazioni sono simultanee o montate come un'unica sequenza corale, mantenendo la caratterizzazione individuale di ciascun personaggio.

### Reazioni canoniche già definite
| Personaggio | Reazione nella gag BEAR |
|---|---|
| **GIPO** | Si mangia nervosamente le unghie. |
| **FERNAN DALIO** | Perde l'ultimo capello rimasto eretto. La trasformazione è limitata a quel capello e non modifica il suo modello master. |
| **DONROPLI IVO** | La patta dei pantaloni si sgonfia, come gag visiva surreale e non realistica. |
| **ERMAO VONTRY** | Perde massa muscolare in modo comico e temporaneo; non alterare il suo modello master fuori dalla gag. |
| **STEFAN INHO** | La barba, normalmente grigia e sempre completa intorno alla bocca, diventa completamente bianca. Si applica la stessa condizione BNP descritta nel vincolo facciale di Stefan. |

### Personaggi senza reazione ancora specificata
- **ELENA ARUTTOB** e **GEORGE COLOMBO** fanno parte del cast, ma la loro gag specifica in questa sequenza non è ancora documentata.
- Non inventare né assegnare loro un'azione sostitutiva: lasciare la reazione non definita fino a una decisione esplicita.
- Le reazioni già definite non autorizzano a modificare permanentemente volto, corporatura, abiti o identità dei personaggi.

## Libreria comune dei movimenti
Ogni clip deve essere progettata come modulo indipendente e riutilizzabile. Prima serie:

| Codice | Movimento | Azione |
|---|---|---|
| MOV_IDLE | Attesa naturale | Respirazione leggera, piccoli movimenti di testa e occhi |
| MOV_TALK | Parlare | Bocca sincronizzata, cenni del capo, gesti contenuti |
| MOV_EXPLAIN | Spiegare | Una mano indica un grafico o un dato |
| MOV_POINT | Indicare | Braccio e dito si muovono verso un punto preciso |
| MOV_WALK_IN | Entrare | Il personaggio entra nell'inquadratura e si ferma |
| MOV_TURN | Girarsi | Rotazione controllata del busto e della testa |
| MOV_REACT | Reagire | Sorpresa, dubbio o preoccupazione con gesto leggibile |
| MOV_LAUGH | Ridere | Espressione e movimento del busto naturali |
| MOV_ANGER | Arrabbiarsi | Gesto deciso, postura tesa, senza deformare il volto |
| MOV_SIT | Sedersi | Passaggio fluido dalla posizione eretta alla seduta |
| MOV_STAND | Alzarsi | Passaggio fluido dalla seduta alla posizione eretta |
| MOV_HANDOFF | Passare la parola | Sguardo e gesto rivolti al personaggio successivo |

La libreria può essere ampliata con movimenti specifici per le gag e le rubriche, ma i moduli comuni restano disponibili a tutti.

## Scheda tecnica obbligatoria di ogni movimento
Ogni movimento va descritto e archiviato con:
1. Codice e nome univoci.
2. Personaggio/i compatibili.
3. Posa iniziale e posa finale.
4. Sequenza delle azioni intermedie, in ordine temporale.
5. Durata indicativa e velocità del gesto.
6. Direzione dello sguardo e traiettoria di mani, braccia, testa e busto.
7. Movimento della camera: fermo per default; movimento solo se richiesto.
8. Oggetti coinvolti e punti di contatto.
9. Eventuale battuta e sincronizzazione labiale.
10. Vincoli di continuità e difetti da evitare.

## Regole di animazione e continuità
- Conservare lo stesso volto, acconciatura, corporatura, altezza relativa, abiti e accessori per tutta la clip.
- Non cambiare identità tra fotogrammi; niente morphing del volto o trasformazioni involontarie.
- Evitare mani con dita extra, arti duplicati, oggetti che si fondono con le mani e variazioni casuali degli abiti.
- I movimenti devono avere accelerazione e arresto naturali, senza scatti, tremolii o oscillazioni casuali.
- Non muovere parti del corpo che non partecipano all'azione, salvo i micro-movimenti naturali.
- Se parlano due personaggi, muovere la bocca soltanto a chi ha la battuta; l'altro ascolta e reagisce.
- Per dialoghi e gesti complessi, suddividere l'azione in clip brevi concatenabili, con posa di raccordo coerente.
- Il primo e l'ultimo fotogramma devono essere utilizzabili come punti di raccordo con la scena precedente o successiva.
- Non generare musica o imitazioni di brani esistenti: l'audio musicale, quando previsto, deve essere originale o utilizzabile legittimamente.

## Procedura di produzione
1. Selezionare l'immagine master approvata del personaggio.
2. Selezionare il modulo di movimento dalla libreria.
3. Definire scena, inquadratura, durata e battuta.
4. Generare prima una prova breve del movimento.
5. Controllare identità, anatomia, fluidità, sincronizzazione e continuità.
6. Correggere il prompt o la clip senza alterare il master.
7. Approvare e archiviare il movimento riutilizzabile, con prompt e parametri effettivamente usati.
8. Montare le clip approvate con dialoghi, effetti sonori e colonna originale.

## Organizzazione degli asset
Cartella comune:
- `assets/animation/movements/` — schede e prompt dei movimenti comuni.
- `assets/animation/tests/` — prove non approvate.
- `assets/animation/approved/` — clip e moduli approvati.

Cartella di ciascun personaggio:
- `assets/characters/NOME_PERSONAGGIO/motion/` — adattamenti individuali, pose di raccordo e note.

Nomenclatura consigliata:
- `MOV_TALK_v01.md` — specifica del movimento.
- `MOV_TALK_<personaggio>_test01.mp4` — prova.
- `MOV_TALK_<personaggio>_approved.mp4` — versione approvata.
- `MOV_TALK_<personaggio>_start.png` e `..._end.png` — pose di raccordo.

Non sovrascrivere le versioni approvate: creare nuove versioni numerate e annotare le differenze.

## Controllo qualità
Una clip è approvabile solo se:
- il personaggio è immediatamente riconoscibile e rispetta il suo master;
- il movimento è leggibile, fluido e coerente con l'azione;
- non ci sono deformazioni o cambi casuali tra i fotogrammi;
- mani, oggetti e punti di contatto sono credibili;
- sguardo, labiale e battuta sono coerenti;
- inizio e fine consentono un montaggio pulito.

## Strategia tecnica
Lo standard è indipendente dal singolo servizio di generazione: può essere applicato a strumenti image-to-video, character animation o animazione basata su pose. Per movimenti semplici si può usare image-to-video con immagine master e istruzioni temporali; per dialoghi ricorrenti e gesti precisi è preferibile una soluzione che consenta maggiore controllo su volto, posa e sincronizzazione. La scelta dello strumento va fatta in base a qualità, accessibilità da Android, costi e possibilità di riutilizzare i risultati.

## Stato
Questo documento definisce l'architettura e la prima libreria di movimenti da realizzare. I moduli elencati sono specifiche progettuali, non clip già generate o approvate.


## Standard integrato di animazione corporea, oculare e ciglia

Il rig condiviso non si limita alla bocca: ogni personaggio deve poter essere animato attraverso canali coordinati e separabili:
- **Corpo:** busto, spalle, braccia, avambracci, mani, bacino, gambe e postura; micro-movimenti respiratori e trasferimenti di peso quando coerenti con la posa.
- **Testa e collo:** inclinazione, rotazione, cenni, arretramento e piccoli assestamenti, sempre raccordati al busto.
- **Occhi:** direzione e traiettoria dello sguardo, fissazione del bersaglio, saccadi brevi, convergenza e cambi di attenzione.
- **Palpebre e ciglia:** chiusura/apertura, ammiccamenti singoli o doppi, strizzate, battito accelerato in caso di panico e micro-contrazioni. Le ciglia femminili di ELENA ARUTTOB e LA TRANFA DI SPADE restano visibili e coerenti con il rispettivo master.
- **Volto e bocca:** sopracciglia, guance, mascella, forme espressive e fonemi sincronizzati con la voce.

### Coordinamento dei canali
1. Ogni azione deve indicare quali canali si muovono e quali restano fermi.
2. Lo sguardo anticipa o accompagna il gesto quando serve: prima si guarda il punto, poi la mano lo indica; in ascolto gli occhi seguono chi parla.
3. Le emozioni coinvolgono più canali in modo coerente: sorpresa (occhi aperti, sopracciglia sollevate, lieve arretramento), dubbio (sguardo laterale, testa inclinata), paura (sguardo instabile, palpebre tese, spalle contratte).
4. Il personaggio che ascolta non resta congelato: usa reazioni mute minime e pertinenti, senza muovere la bocca come se parlasse.
5. Evitare movimenti casuali, tic ripetitivi, ammiccamenti eccessivi e sguardi senza bersaglio.
6. Le caratteristiche del personaggio prevalgono sempre sul rig comune: proporzioni, forma degli occhi, ciglia, barba, capelli e silhouette non cambiano tra i fotogrammi.

### Regole di durata — riduzione obbligatoria
La durata si misura rispetto alla versione/tempo di riferimento del medesimo movimento:
- **Clip con dialoghi:** durata massima pari al **50%** del riferimento (riduzione del 50%).
- **Clip mute:** durata massima pari a **2/3** del riferimento (riduzione di almeno 1/3).
- Se il movimento richiede più tempo per essere comprensibile, suddividere in clip brevi concatenabili oppure eliminare tempi morti; non tagliare sillabe, fonemi essenziali, reazioni narrative o pose necessarie.
- Per dialoghi, mantenere il sincronismo audio-labiale: non accelerare artificialmente la voce. Ridurre pause, attese e movimenti accessori; se la battuta non entra, abbreviare la battuta o usare più clip.
- Per animazioni mute, mantenere tempo sufficiente a leggere gesto, direzione dello sguardo e posa finale.
- Ogni scheda deve riportare durata di riferimento, nuova durata, riduzione percentuale, presenza/assenza di dialogo e verifica di leggibilità.

### Campi aggiuntivi obbligatori nella scheda movimento
- Canali attivi: corpo, testa/collo, occhi, palpebre/ciglia, sopracciglia, bocca.
- Bersaglio dello sguardo e momento in cui cambia.
- Sequenza dei micro-movimenti e relativo ordine.
- Durata di riferimento, durata ridotta e calcolo della riduzione.
- Per clip parlate: battuta, durata audio non alterata, sincronizzazione labiale e pause eliminate.
- Per clip mute: gesto leggibile, reazione oculare e posa conclusiva.
- Controllo di continuità tra volto, occhi/ciglia, mani, corpo e oggetti.

### Gate di approvazione
Una clip non è approvata se il corpo è fluido ma occhi/ciglia sono statici o incoerenti, se lo sguardo non segue l'azione, se il personaggio ascoltatore muove il labiale, oppure se la riduzione temporale compromette la comprensione. Verificare sempre una prova parlata e una muta per ogni nuovo modulo riutilizzabile.
