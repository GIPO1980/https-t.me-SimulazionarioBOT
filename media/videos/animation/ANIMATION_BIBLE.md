# ANIMATION BIBLE — SIMULazionario /video

**Versione:** 1.0
**Data:** 28 novembre 2026
**Stato:** specifica tecnica iniziale approvata per sviluppo; nessun template è da considerare animazione renderizzata o collaudata finché non esiste un file di test verificato.

## 1. Scopo

Questa Bible definisce una libreria riutilizzabile di scene animate per il comando `/video`. La scelta visiva predefinita è **personaggio inserito in una scena completa con posa e ambientazione**, non una successione di ritratti isolati su sfondo neutro.

Ogni template deve poter essere applicato a personaggi diversi senza perdere:
- identità, volto, silhouette, proporzioni, altezza relativa, capelli e abiti canonici;
- continuità dell'ambiente e degli oggetti fissi;
- chiarezza della recitazione, della battuta e del dato finanziario mostrato;
- sincronizzazione tra voce, bocca, gesti, sottotitoli, musica ed effetti.

La Bible è una specifica di produzione. Non certifica che le animazioni siano già state generate, che un provider sia collegato o che esista una pipeline automatica funzionante.

## 2. Principio visivo: scena completa

Ogni scena deve essere concepita come un'inquadratura completa e coerente:
1. **Ambiente:** location master approvata oppure proposta chiaramente marcata come tale.
2. **Personaggio:** master approvato oppure reference provvisoria esplicitamente in revisione.
3. **Posa iniziale:** postura, orientamento, posizione nello spazio e rapporto con gli oggetti.
4. **Azione:** movimento leggibile e motivato dalla battuta o dal contenuto.
5. **Composizione:** spazio per grafici, titoli, sottotitoli e dati senza coprire il personaggio.
6. **Uscita:** posa finale e transizione compatibile con la scena successiva.

Il personaggio non deve fluttuare sopra lo sfondo: prospettiva, scala, direzione della luce, ombre e contatto con pavimento/seduta/oggetti devono essere coerenti.

### 2.1 Gerarchia dei master

Ordine obbligatorio:
1. riutilizzare il master approvato del personaggio;
2. riutilizzare la location master approvata;
3. riutilizzare gli item master approvati;
4. generare soltanto le parti mancanti come proposte;
5. comporre la scena e sottoporla a verifica;
6. promuovere a master soltanto dopo approvazione esplicita.

Non modificare volto, capelli, corporatura, statura, outfit o oggetti distintivi per adattarli al template. Si adatta la regia al personaggio, non il personaggio alla regia.

## 3. Specifica tecnica comune

### 3.1 Formato di consegna

- Master di scena: preferibilmente 16:9, 1920×1080 quando la sorgente lo consente.
- Render standard: 640×360 (360p), MP4 H.264 + AAC.
- Frame rate di progetto: 25 fps; eventuali sorgenti a frame rate diverso vanno convertite in modo controllato.
- Durata di una singola clip: normalmente 3–12 secondi; scene più lunghe si dividono in inquadrature.
- Audio: voce sempre intelligibile e prioritaria; musica ed effetti non devono mascherarla.
- Testi e grafici: aggiungerli in compositing quando serve precisione; non affidare al generatore la scrittura esatta di ticker, prezzi o titoli.
- Conservare sorgenti e master senza perdita; comprimere soltanto il deliverable.

I valori sono impostazioni iniziali di progetto, non limiti assoluti. Il disclaimer integrale mantiene la durata necessaria a essere letto con chiarezza.

### 3.2 Livelli consigliati

Quando il metodo di produzione lo consente, mantenere separati:
- plate/background della location;
- personaggio (corpo, testa/volto e parti mobili quando disponibili);
- oggetti di scena;
- schermi, grafici e overlay;
- ombre/occlusioni;
- sottotitoli e titoli;
- voce, musica ed effetti.

Se si usa una scena generata come singola immagine o clip, registrarla come sorgente composita e non fingere che i livelli siano separabili.

### 3.3 Famiglie di movimento

- **Micro-movimento:** respirazione, lieve spostamento del peso, battito palpebre, piccoli movimenti di testa.
- **Recitazione:** parlare, ascoltare, guardare, reagire, indicare.
- **Azione:** entrare, sedersi, alzarsi, mostrare un oggetto, passare il testimone.
- **Camera:** inquadratura fissa, pan, tilt, push-in, pull-back, rack focus simulato solo se supportato.
- **Grafica:** entrata/uscita di ticker, grafici, livelli e didascalie; mai inventare valori.
- **Transizione:** taglio, dissolvenza, wipe coerente con il mondo steampunk o passaggio motivato dall'azione.

Lo zoom digitale o il pan su un'immagine statica possono essere usati come movimento di camera secondario, ma **non costituiscono da soli animazione del personaggio**.

## 4. Libreria dei template

Gli ID sono stabili. I template sono specifiche riutilizzabili, non file video già realizzati.

| ID | Nome | Uso | Durata indicativa |
|---|---|---|---:|
| AN-001 | Establishing + ingresso | Apertura di location e ingresso del conduttore | 4–8 s |
| AN-002 | Presenter talk | Personaggio parla in scena completa | 4–10 s |
| AN-003 | Listening / reaction | Ascolto e reazione coerente alla notizia/output | 2–5 s |
| AN-004 | Explain / point | Personaggio indica grafico o livello reale | 4–8 s |
| AN-005 | Prop interaction | Uso di giornale, utensile o oggetto di scena | 3–7 s |
| AN-006 | Handoff | Passaggio tra conduttori o rubriche | 3–6 s |
| AN-007 | Character gag | Gag specifica del personaggio, attivata solo dal trigger canonico | 2–7 s |
| AN-008 | Two-shot dialogue | Scambio tra due personaggi nella stessa location | 5–12 s |
| AN-009 | Market board insert | Inserto grafico leggibile con personaggio in scena o voice-over | 3–8 s |
| AN-010 | Closing | Chiusura, reazione finale e uscita | 3–7 s |

## 5. Specifiche dei template

### AN-001 — Establishing + ingresso
- **Inquadratura:** campo largo della location; personaggio entra da una direzione coerente con la geometria del set.
- **Pose:** posa neutra iniziale, passo/entrata, arresto, orientamento verso camera o interlocutore.
- **Movimento:** ingresso breve e leggibile; evitare teleport o cambi improvvisi di scala.
- **Camera:** campo largo, eventuale piccolo push-in solo dopo l'arresto.
- **Audio:** ambiente leggero, effetto di ingresso se motivato; dialogo inizia dopo che il personaggio è leggibile.
- **Uscita:** raccordo su AN-002 o AN-005.

### AN-002 — Presenter talk
- **Inquadratura:** piano medio o americano; mantenere visibili mani e gesto principale quando servono.
- **Pose:** postura stabile, sguardo verso camera o interlocutore; gesti brevi sincronizzati con le parole chiave.
- **Movimento:** micro-movimenti continui, gestualità controllata, bocca sincronizzata al parlato quando il sistema lo permette.
- **Audio:** usare il profilo vocale approvato; pause e accenti recitativi derivano dal copione.
- **Vincolo:** non inventare una voce sintetica approvata se il profilo è ancora DA DEFINIRE.
- **Uscita:** taglio su reazione, grafico o personaggio successivo.

### AN-003 — Listening / reaction
- **Inquadratura:** piano medio o primo piano contestualizzato; conservare riferimenti della location.
- **Pose:** ascolto, sguardo laterale verso chi parla, reazione emotiva coerente.
- **Movimento:** occhi/testa e variazione espressione; il gesto deve avere inizio, picco e rilascio.
- **Audio:** lasciare spazio alla battuta precedente; eventuale reazione vocale soltanto se approvata e giustificata.
- **Vincolo:** non usare reazioni allarmate o celebrative senza un trigger reale nel contenuto.

### AN-004 — Explain / point
- **Inquadratura:** personaggio in una parte del frame e grafico leggibile nell'altra; evitare sovrapposizioni.
- **Pose:** mano/sguardo rivolti al livello indicato.
- **Movimento:** gesto parte prima della spiegazione del livello, resta stabile durante la frase e si rilassa alla fine.
- **Grafica:** ticker, prezzo, timeframe e livello devono provenire dall'output sorgente; mostrare unità e timestamp quando necessari.
- **Vincolo:** nessun numero, breakout o segnale può essere inventato o dedotto dal solo aspetto della scena.

### AN-005 — Prop interaction
- **Inquadratura:** piano medio o dettaglio contestualizzato, con oggetto riconoscibile.
- **Pose:** presa, consultazione/uso, reazione e riposizionamento dell'oggetto.
- **Movimento:** contatto mano-oggetto credibile; l'oggetto non cambia forma, testo o colore durante l'azione.
- **Oggetti:** usare ID/versione da Item Bible; quotidiani e loghi vanno composti in post-produzione se la grafia non è affidabile.
- **Esempi:** GIPO con LeSòle24ore; IVO con PorcLeMonde; Fernan con MdF; Colombo con impermeabile, salopette e cacciaviti.

### AN-006 — Handoff
- **Inquadratura:** due-shot o campo medio che permetta uscita/entrata leggibili.
- **Pose:** conduttore uscente conclude e cede lo spazio; entrante prende posizione.
- **Movimento:** sguardo o gesto di passaggio, breve pausa, cambio fuoco o taglio.
- **Audio:** la battuta del primo termina prima dell'attacco del secondo; evitare sovrapposizione di voci.
- **Vincolo editoriale:** rispettare i passaggi Elena→Colombo dopo 10:50 EU e 15:30 USA; le soglie non sono orari di chiusura.

### AN-007 — Character gag
- **Inquadratura:** scena completa, con spazio per la gag e per la reazione.
- **Pose:** preparazione, gesto/trasformazione, payoff, pausa di reazione.
- **Movimento:** timing comico controllato; non sacrificare leggibilità del personaggio o del testo.
- **Trigger:** applicare esclusivamente le gag canoniche quando i dati o la situazione narrativa le giustificano.
- **Vincolo:** la gag non modifica prezzi, segnali, giudizi tecnici o fatti di mercato.

### AN-008 — Two-shot dialogue
- **Inquadratura:** due personaggi nello stesso ambiente, proporzioni e altezze relative rispettate.
- **Pose:** ascolto alternato, turni di parola, sguardi reciproci.
- **Movimento:** un solo parlante principale alla volta; l'altro reagisce senza rubare la scena.
- **Audio:** turni separati e intelligibili; niente sovrapposizioni involontarie.
- **Vincolo:** non cambiare altezza relativa o tratti canonici per pareggiare la composizione.

### AN-009 — Market board insert
- **Inquadratura:** grafico o tabellone leggibile; se il personaggio è presente, resta in scena come guida e non copre i dati.
- **Pose:** indicazione, osservazione o commento fuori campo.
- **Movimento:** animare solo dati realmente disponibili e timestampati; aggiornamenti grafici sincronizzati con la narrazione.
- **Audio:** breve spiegazione e pausa per la lettura.
- **Vincolo:** conservare PNG/output sorgente e riferimento nel manifest.

### AN-010 — Closing
- **Inquadratura:** piano medio o campo largo con personaggio e ambiente riconoscibili.
- **Pose:** conclusione, sguardo camera, gesto finale e rilascio.
- **Movimento:** breve pausa dopo l'ultima battuta; dissolvenza o uscita.
- **Audio:** chiusura musicale breve; non coprire la frase conclusiva.
- **Vincolo:** non presentare una sessione come conclusa prima della chiusura del relativo mercato.

## 6. Regole di recitazione e sincronizzazione

- Preparare prima il testo definitivo; segmentare in battute e frasi.
- Associare a ogni battuta speaker, inizio/fine, intenzione, pausa e gesto.
- La bocca si anima soltanto durante la voce del personaggio; in ascolto resta in posa neutra o con micro-espressioni.
- Se il lip-sync automatico non è disponibile o non è affidabile, usare inquadrature/pose che non mostrino primi piani prolungati della bocca e non dichiarare sincronizzazione labiale perfetta.
- Sottotitoli fedeli al parlato, con timing verificato.
- Effetti e musica si abbassano durante il parlato.
- Non clonare voci di persone reali senza consenso esplicito e specifico; i riferimenti di recitazione restano descrittivi e non imitativi.

## 7. Adattamento ai sette personaggi

Le specifiche individuali prevalgono su ogni preset generico.

- **GIPO:** gestualità da inventore steampunk; gag su Stellantis solo con forte rialzo verificato e battute canoniche esatte.
- **DONROPLI IVO:** trasformazione tipografica DONROPLI→ILPORNODIVO come gag distinta; recitazione allusiva non esplicita; profilo vocale originale approvato, non imitativo.
- **ELENA ARUTTOB:** bionda, accento brianzolo; postura da analista e gesti informativi; usa AN-004 per /news e /contesto nella fase iniziale.
- **FERNAN DALIO:** calvo sopra, capelli soltanto ai lati, corporatura robusta con pancia ma non obeso; stature uguale a Elena ed ErMao; reazioni e tormentoni secondo trigger canonici.
- **ERMAO VONTRY:** fisico atletico, capelli neri, infradito e costume slip; accento portoghese marcato ma comprensibile; postura energica e autorevole.
- **GEORGE COLOMBO:** volto/silhouette invariati; impermeabile beige e varianti outfit secondo comando; gesti da investigatore e meccanico.
- **STEFAN INHO:** barba corta, capelli brizzolati, il più basso del cast; volto, corporatura e outfit ancora da definire; non inventare elementi mancanti.

## 8. Manifest obbligatorio per ogni scena

Ogni scena deve registrare almeno:
- `episode_id`, `scene_id`, `template_id`, `template_version`;
- personaggi e relativi ID/versioni master;
- location ID/versione e item ID/versioni;
- stato degli asset (proposta, generato-da-verificare, in revisione, approvato-master);
- comando, mercato/sessione, ticker e timestamp per ogni dato di mercato mostrato;
- sorgente dell'output/PNG;
- battute, speaker, profilo vocale e file audio;
- durata, frame rate, risoluzione e transizioni;
- file render, esito QA e approvazione.

Una scena non può passare a stato APPROVATA se manca la tracciabilità delle fonti di mercato o se un asset provvisorio viene presentato come master.

## 9. Stati di produzione

- **SPECIFICATO:** regole e storyboard descritti.
- **PROPOSTA:** prompt o idea visiva non ancora generata.
- **GENERATO — DA VERIFICARE:** immagine/clip prodotta ma non controllata.
- **IN REVISIONE:** difetti o incongruenze da correggere.
- **APPROVATO — MASTER:** asset approvato e riutilizzabile.
- **TESTATO:** template eseguito con sorgenti note e controlli QA superati.
- **ARCHIVIATO:** versione superata conservata per tracciabilità.

SPECIFICATO non significa GENERATO; GENERATO non significa APPROVATO; APPROVATO non significa TESTATO.

## 10. QA tecnico e visivo

Controllare per ogni template:
1. identità e proporzioni del personaggio;
2. continuità di location, oggetti, prospettiva, luce e ombre;
3. posa iniziale/finale e movimento senza salti o deformazioni;
4. mani, volto, bocca e oggetti privi di artefatti evidenti;
5. leggibilità a 360p su schermo Android;
6. sincronizzazione voce, bocca, sottotitoli e gesti;
7. livelli e prezzi corrispondenti alle sorgenti;
8. assenza di testo casuale o loghi deformati;
9. audio intelligibile e mix equilibrato;
10. durata, frame rate, codec, dimensione e riproduzione effettiva.

## 11. Roadmap di implementazione

1. Creare un prototipo AN-002 (presenter talk) con una scena completa, una location e un personaggio.
2. Validare continuità del personaggio, movimento, audio e leggibilità a 360p.
3. Creare AN-003 e AN-004 riusando la stessa scena/asset.
4. Implementare AN-001 e AN-006 per ingressi e passaggi.
5. Aggiungere AN-005 e AN-007 per gli oggetti e le gag specifiche.
6. Completare AN-008, AN-009 e AN-010.
7. Solo dopo i test, automatizzare manifest, composizione e rendering.

La prima prova tecnica deve essere breve, ripetibile e basata su asset esplicitamente marcati come provvisori se i master non sono ancora disponibili. Non bloccare la progettazione dei template aspettando tutti e sette i personaggi, ma non promuovere il prototipo a master canonico prima dell'approvazione.

## 12. Struttura archivio

```text
media/videos/animation/
├── ANIMATION_BIBLE.md
├── templates/
│   ├── README.md
│   └── SCENE_TEMPLATE.md
├── tests/
│   └── README.md
└── renders/
    └── README.md
```

I template descrittivi sono versionati in GitHub. I render pesanti e le sorgenti multimediali vanno archiviati secondo dimensione, disponibilità e politica di conservazione; non inserire automaticamente file video voluminosi nel repository.



## 13. Rig facciale condiviso e adattamenti individuali — 28 novembre 2026

### Componenti comuni riutilizzabili
La libreria deve prevedere un rig facciale modulare condiviso, riutilizzabile tra i personaggi e calibrato sulle proporzioni di ciascun volto. Il nucleo comune comprende:
- bocca e forme fonetiche per il lip-sync;
- apertura/chiusura delle palpebre e ammiccamento;
- direzione dello sguardo e movimenti degli occhi;
- sopracciglia ed espressioni di base, ove compatibili con il design individuale;
- controlli di intensità, ampiezza e velocità per evitare movimenti identici e meccanici tra personaggi.

La condivisione riguarda il sistema di controlli e le animazioni di base, non la geometria finale: ogni rig deve essere adattato al modello/volto individuale, alle proporzioni, alla silhouette e allo stile del personaggio.

### Correzioni individuali obbligatorie
- **ELENA ARUTTOB:** rossetto rosa chiaramente riconoscibile e ciglia femminili. I controlli comuni di occhi e bocca devono rispettare rossetto, contorno labbra e forma delle ciglia senza deformarli durante parlato, ammiccamento o espressioni.
- **STEFAN INHO:** barba corta e baffi perimetrali, entrambi brizzolati. Barba e baffi devono essere integrati nel rig come elementi solidali al volto, mantenendo continuità attorno a guance, mandibola e bocca durante il lip-sync. Non cancellarli, fonderli con le labbra o farli tremolare tra i fotogrammi.

### QA facciale
Verificare parlato, silenzio, ammiccamento, sguardo laterale, sorriso e sorpresa. Controllare in particolare che il lip-sync non attraversi baffi/barba di Stefan e che rossetto/ciglia di Elena restino stabili e leggibili anche a 360p. Il rig comune è una specifica da implementare: non dichiararlo disponibile o testato prima di un prototipo renderizzato e verificato.
