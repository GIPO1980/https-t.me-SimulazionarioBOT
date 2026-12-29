# VOICE BIBLE — SIMULazionario

**Versione:** 1.0
**Data:** 28 novembre 2026
**Stato:** struttura e regole canoniche iniziali; riferimenti audio originali dei personaggi ancora da ricevere e validare.

Questa bibbia è la fonte ufficiale per progettare, generare, dirigere e controllare le voci del comando `/video`. È parallela alla Character Bible: la Character Bible governa l'identità visiva; questa Voice Bible governa l'identità sonora.

## 1. Regole generali
- Ogni personaggio deve avere un'identità vocale stabile e riconoscibile tra episodi, scene e strumenti di generazione.
- Registrare separatamente: lingua, accento, timbro, altezza percepita, ritmo, cadenza, intonazione, articolazione, pause, risate, intercalari e comportamento emotivo.
- Non inventare caratteristiche vocali non ancora concordate: marcarle come **DA DEFINIRE**.
- Le battute devono restare comprensibili; la caratterizzazione non deve diventare una caricatura offensiva di nazionalità, accento o condizione personale.
- Una voce sintetica va sempre ascoltata e validata nel contesto del montaggio. Il solo completamento della generazione non è un controllo qualità.
- Mantenere un registro delle versioni dei profili vocali e dei test di ascolto.
- La musica e gli effetti non devono coprire i dialoghi.

## 2. Riferimenti audio e consenso
L'utente potrà fornire registrazioni originali come riferimento. Per ogni file:
1. Identificare il personaggio a cui è destinato e il ruolo del campione (voce, pronuncia, ritmo, risata, ecc.).
2. Confermare che chi parla abbia fornito il consenso esplicito all'uso previsto, soprattutto se si intende creare una replica/voice clone.
3. Distinguere l'uso come semplice riferimento descrittivo dall'uso per addestramento, clonazione o sintesi che imita la voce.
4. Registrare provenienza, autorizzazione, ambito d'uso e limiti concordati in un manifest; non pubblicare registrazioni private nel repository pubblico senza autorizzazione specifica.
5. Se non è autorizzata la replica, usare il campione soltanto per ricavare indicazioni generali e creare una voce originale non identificativa, se consentito.
6. Non caricare mai file audio in GitHub finché l'utente non ne abbia scelto la destinazione e confermato che la condivisione nel repository è appropriata. Per materiale sensibile o privato, preferire archivio privato e conservare in GitHub soltanto metadati non sensibili.

## 3. Schede vocali canoniche

### ERMAO VONTRY
- **Lingua:** italiano.
- **Accento:** portoghese, marcato e riconoscibile; obbligatorio.
- **Comprensibilità:** le battute devono restare chiare e naturali.
- **Continuità:** mantenere accento, cadenza e pronuncia coerenti in tutti gli episodi.
- **Direzione recitativa:** definita nella sezione 15: presenza carismatica e assertiva, frasi incisive, pause strategiche, ironia asciutta e provocazione giocosa; riferimento generale alle interviste di José Mourinho senza imitarne la voce individuale.
- **Timbro sintetico definitivo, velocità fine, risata e intercalari:** da selezionare e calibrare durante il test d'ascolto; non sono ancora approvati.
- **Nota:** evitare stereotipi offensivi. Nessun voice clone o imitazione della voce di una persona reale.

### FERNAN DALIO
- **Lingua e accento:** DA DEFINIRE.
- **Timbro, altezza, ritmo, intonazione, risata e intercalari:** DA DEFINIRE.
- **Riferimento audio:** in attesa di campione originale o indicazioni approvate.

### ELENA ARUTTOB
- **Lingua e accento:** DA DEFINIRE.
- **Timbro, altezza, ritmo, intonazione, risata e intercalari:** DA DEFINIRE.
- **Riferimento audio:** in attesa di campione originale o indicazioni approvate.

### GEORGE COLOMBO
- **Lingua e accento:** DA DEFINIRE.
- **Timbro, altezza, ritmo, intonazione, risata e intercalari:** DA DEFINIRE.
- **Riferimento audio:** in attesa di campione originale o indicazioni approvate.

### GiPo (chiamato GIPO nei dialoghi)
- **Lingua e accento:** DA DEFINIRE.
- **Timbro, altezza, ritmo, intonazione, risata e intercalari:** DA DEFINIRE.
- **Riferimento audio:** in attesa di campione originale o indicazioni approvate.

### DONROPLI IVO (chiamato IVO nei dialoghi)
- **Lingua e accento:** DA DEFINIRE.
- **Timbro, altezza, ritmo, intonazione, risata e intercalari:** DA DEFINIRE.
- **Riferimento audio:** in attesa di campione originale o indicazioni approvate.

## 4. Scheda tecnica per ogni campione
Per ogni riferimento ricevuto, documentare:
- Nome file e formato.
- Personaggio associato.
- Durata e qualità tecnica.
- Contenuto (parlato libero, frase di prova, risata, ecc.).
- Caratteristiche vocali osservate, senza inferenze sull'identità oltre quanto dichiarato.
- Consenso e ambito autorizzato.
- Utilizzo consentito: analisi descrittiva / riferimento per voce originale / replica sintetica autorizzata.
- Stato: ricevuto / analizzato / approvato / da sostituire.

## 5. Test di qualità vocale
Prima di approvare una voce:
- Ascoltare frasi brevi e lunghe.
- Verificare intelligibilità in italiano.
- Confrontare cadenza e caratteristiche con il profilo approvato.
- Verificare coerenza tra più scene e sessioni.
- Ascoltare il mix con musica ed effetti.
- Controllare che non vi siano artefatti, pronunce errate o cambi improvvisi di timbro.
- Ottenere approvazione dell'utente sul risultato.

## 6. Archivio e privacy
Struttura prevista per ciascun personaggio:
`assets/characters/<PERSONAGGIO>/VOICE.md` — profilo sintetico e vincoli canonici.
`assets/characters/<PERSONAGGIO>/audio_reference/` — cartella opzionale per campioni che l'utente abbia esplicitamente autorizzato a conservare in quel repository.

Non inserire audio privati o identificativi nel repository pubblico. Il fatto che l'utente autorizzi la creazione di questa Voice Bible non costituisce consenso automatico alla pubblicazione o alla clonazione di registrazioni di terzi.

## 7. Stato verificato dell'archivio — 28 novembre 2026
- Tre campioni OPUS sono effettivamente archiviati nel repository: GIPO, George Colombo e Stefan Inho.
- Quattro campioni risultano mancanti nell'archivio verificato: Fernan Dalio, Elena Aruttob, ErMao Vontry e Donropli Ivo.
- La presenza di un file non significa che sia stato ascoltato, attribuito definitivamente, approvato o autorizzato per il voice cloning.
- Nessuna voce sintetica è stata approvata.
- HeyGen è collegato, ma il workspace non contiene voci private; il tentativo di progettare una voce personalizzata ha restituito `plan_upgrade_required`: voice design e voice cloning non sono disponibili sul piano Free. Non ripetere automaticamente la richiesta.



## 8. Aggiornamento direzione vocale — George Colombo ed Elena Aruttob (28 novembre 2026)

### GEORGE COLOMBO
- **Funzione narrativa:** investigatore dei pattern, specialista e appassionato delle medie mobili.
- **Conduzione:** dopo le **10:50** per la sessione europea e dopo le **15:30** per la sessione USA (Europe/Rome), Colombo conduce la rubrica di ricerca dei pattern.
- **Direzione recitativa:** tono da detective metodico e ostinato; sottolinea gli indizi, formula brevi osservazioni investigative e torna sulle medie mobili. Non trasformare il personaggio in un esperto onnisciente: se manca una conferma deve dirlo.
- **Stati emotivi legati ai comandi:** /Cloud investigativo e concentrato; /bands affaticato, sudato e un po' esasperato dal lavoro in officina; /candele allegro e soddisfatto. Per /kumo e la ricerca pattern usare il registro investigativo neutro.
- **Timbro, altezza, accento, velocità e intercalari specifici:** restano DA DEFINIRE fino a campione/approvazione; questa direzione non autorizza imitazioni vocali di persone reali.

### ELENA ARUTTOB
- **Funzione narrativa:** approfondimento informativo soltanto nella prima fase di negoziazione, collegato ai ticker di /gap e /fake.
- **Fascia:** fino al passaggio a Colombo, alle **10:50** nella sessione europea e alle **15:30** nella sessione USA (Europe/Rome).
- **Direzione recitativa:** chiara, sintetica e autorevole; riassume in italiano le informazioni pertinenti e separa fatti, interpretazioni e incertezze. Non prosegue come voce news generalista dopo il passaggio.
- **Timbro, altezza, accento, velocità e intercalari specifici:** restano DA DEFINIRE fino a campione/approvazione.

Le soglie temporali sono soglie di cambio rubrica e non definiscono l'orario finale dell'intera produzione. Questa sezione prevale su eventuali descrizioni precedenti che assegnino a Elena un ruolo informativo continuativo o non specifichino il passaggio a Colombo.

## 9. Aggiornamento profili vocali e assegnazioni narrative — 28 novembre 2026

### ERMAO VONTRY — /frattale e /SHORT
ErMao conduce i segmenti dedicati a `/frattale` (analisi frattale) e `/SHORT` (opportunità ribassiste). Recitazione energica, carismatica e assertiva, ma chiara: frasi incisive, pause strategiche, ironia asciutta e provocazione giocosa. È obbligatorio mantenere l'italiano con accento portoghese marcato ma comprensibile. La direzione creativa è definita nella sezione 15; timbro sintetico concreto, velocità fine, risata e intercalari restano da selezionare e validare all'ascolto.

### STEFAN INHO — /trend e /LONG
Stefan conduce i segmenti dedicati a `/trend` (rotture delle trendline) e `/LONG` (opportunità rialziste). Direzione recitativa, timbro, altezza, accento, ritmo e intercalari restano DA DEFINIRE: non inventarli prima di una decisione/approvazione. La voce deve comunicare precisione e chiarezza, soprattutto nel distinguere una rottura confermata da una configurazione ancora in formazione.

L'assegnazione dei comandi definisce la funzione narrativa, non autorizza voice cloning né sostituisce i test di ascolto e l'approvazione vocale. Il campione `assets/characters/STEFAN_INHO/voce Stefan Inho.opus` è presente nel repository; ascolto e analisi sono ancora da completare.

## 10. Raccolta campioni vocali e profili da completare — 28 novembre 2026

Questa sezione registra l'inventario verificato dei campioni audio originali. I file possono essere aggiunti anche tutti insieme, purché ogni registrazione sia chiaramente associata al personaggio. La ricezione o la presenza di un file non equivale automaticamente ad approvazione della voce finale, né autorizza clonazione o ulteriore pubblicazione.

### Profili e campioni attesi

| Personaggio | Indicazione già concordata | Campione |
|---|---|---|
| **STEFAN INHO** | Campione presente: `STEFAN_INHO/voce Stefan Inho.opus`; definire timbro, ritmo, intonazione e direzione recitativa dopo l'ascolto | ARCHIVIATO — DA ASCOLTARE |
| **FERNAN DALIO** | Profilo da ricavare dal campione annunciato dall'utente | MANCANTE |
| **ELENA ARUTTOB** | Italiano con **accento brianzolo**; campione necessario per definire timbro, ritmo e intensità dell'inflessione | MANCANTE — riferimento video esterno |
| **ERMAO VONTRY** | Italiano con accento portoghese marcato e comprensibile; campione utile per calibrare timbro e cadenza | MANCANTE — riferimento video esterno |
| **GEORGE COLOMBO** | Campione presente: `GEORGE_COLOMBO/commenda.opus`; direzione recitativa da detective metodico | ARCHIVIATO — DA ASCOLTARE |
| **GiPo / GIPO** | Campione presente: `GIPO/jolly.opus`; parametri vocali da definire dopo ascolto | ARCHIVIATO — DA ASCOLTARE |
| **DONROPLI IVO / IVO** | Direzione creativa approvata; nessun campione audio locale | MANCANTE |

### Scheda di analisi per ogni voce
Compilare dopo l'ascolto, senza anticipare caratteristiche non supportate dal campione:
- **Personaggio e file di riferimento:**
- **Lingua e varietà regionale:**
- **Timbro e risonanza:**
- **Altezza percepita e registro:**
- **Ritmo, velocità e pause:**
- **Cadenza e intonazione:**
- **Articolazione e intelligibilità:**
- **Accento/inflessione da preservare:**
- **Espressività e gamma emotiva:**
- **Tratti da accentuare in modo caricaturale ma rispettoso:**
- **Tratti da non alterare:**
- **Direzione per la voce sintetica originale:**
- **Esito ascolto e approvazione:**

### Protocollo di lavorazione
1. Associare ogni registrazione al personaggio corretto prima di analizzarla.
2. Ascoltare e descrivere le caratteristiche udibili; non dedurre identità, provenienza o altri dati personali non dichiarati.
3. Proporre una direzione vocale originale coerente con il personaggio e sottoporla all'utente.
4. Distinguere sempre la modulazione di una voce sintetica originale dalla replica della voce reale del campione.
5. Non creare cloni vocali di persone reali né caricare/pubblicare campioni privati senza autorizzazione esplicita e ambito d'uso concordato.
6. Registrare qui il profilo approvato e la versione della voce; mantenere i file audio originali fuori dal repository pubblico salvo autorizzazione specifica.

### Aggiornamento Elena Aruttob
L'accento **brianzolo** è un tratto richiesto dall'utente e va mantenuto riconoscibile ma naturale e comprensibile. Il campione servirà a definire la specifica inflessione, la cadenza e l'intensità; non inventare sottovarianti locali o pronunce precise prima dell'ascolto.

## 11. Direzione vocale approvata — GEORGE COLOMBO (28 novembre 2026)

L'utente indica come riferimento creativo il tenente Colombo nella versione italiana. Il riferimento storico del doppiaggio italiano include Giampiero Albertini nelle prime stagioni e Antonio Guidi nelle stagioni successive; non assumere che esista una sola voce italiana di riferimento. I riferimenti video servono a comprendere il tipo di recitazione e il ritmo investigativo, non a riprodurre fedelmente la voce identificabile di un doppiatore o attore.

**Obiettivo:** una voce originale da detective televisivo classico, con atmosfera familiare al pubblico di Colombo, senza imitazione vocale puntuale.

- **Lingua:** italiano.
- **Timbro:** maschile maturo, caldo, leggermente ruvido e conversazionale.
- **Registro:** medio tendente al medio-basso, non impostato da annunciatore.
- **Ritmo:** pacato e ragionato; alterna frasi lente a brevi accelerazioni quando collega un indizio.
- **Cadenza:** colloquiale, con pause pensate e piccole esitazioni recitative.
- **Intonazione:** curiosa e cortese; sale leggermente quando formula una domanda o introduce un dettaglio che sembra secondario ma è importante.
- **Recitazione:** finta modestia, pazienza, curiosità insistente e ironia sottile. Deve sembrare che stia ragionando ad alta voce, non declamando un copione.
- **Segno verbale:** domande di follow-up e osservazioni apparentemente marginali; evitare di copiare tormentoni, frasi celebri o cadenze esatte del personaggio originale.
- **Intelligibilità:** alta; ticker, prezzi, percentuali e timeframe vanno scanditi con chiarezza.
- **Da evitare:** voce caricaturale o macchiettistica, raucedine eccessiva, balbuzie artificiale, imitazione identica di Peter Falk, Giampiero Albertini o Antonio Guidi.
- **Stato:** DIREZIONE CREATIVA IMPOSTATA; timbro sintetico concreto da selezionare e ascoltare prima dell'approvazione finale.

**Prova di recitazione originale:**
«Mi perdoni… c'è un piccolo particolare che vorrei ricontrollare. La media a cinquanta periodi sembra confermare il movimento, ma il volume… ecco, il volume non ha ancora detto la stessa cosa. Possiamo dare un'altra occhiata?»

La frase è un testo di prova originale, non una citazione della serie.

## 12. Direzione vocale — DONROPLI IVO (28 novembre 2026)

L'utente ha approvato una direzione vocale originale per IVO, ispirata in termini generali all'energia comunicativa e alla presenza scenica pubblica di Rocco Siffredi. Il riferimento è soltanto creativo: non riprodurre né clonare la voce riconoscibile della persona reale, non copiarne cadenza, inflessioni individuali o frasi caratteristiche.

- **Lingua:** italiano.
- **Timbro:** maschile adulto, profondo, caldo e leggermente graffiato.
- **Registro:** medio-basso, pieno e presente, senza impostazione da annunciatore.
- **Conduzione:** sicura, disinvolta, teatrale e provocatoria con misura.
- **Ritmo:** cadenza controllata; pause intenzionali e sottolineature ironiche.
- **Espressività:** carisma, autoironia e malizia giocosa; evitare aggressività o volgarità gratuita.
- **Intelligibilità:** alta; nomi, ticker, prezzi e informazioni finanziarie devono restare chiarissimi.
- **Da evitare:** imitazione diretta della voce di Rocco Siffredi, caricatura esplicita, tormentoni o frasi attribuibili alla persona reale.
- **Stato:** DIREZIONE CREATIVA APPROVATA DALL'UTENTE; voce sintetica originale concreta da selezionare, ascoltare e approvare prima dell'uso in produzione.

Questa approvazione riguarda il profilo creativo descritto, non autorizza voice cloning né pubblicazione di registrazioni di terzi.

**Battuta originale di prova:**
«Signori, calma… qui non serve fare gli eroi. Prima guardiamo i numeri, poi decidiamo chi ha davvero il coraggio di entrare sul mercato.»

La battuta è originale e non riprende citazioni o tormentoni della persona reale.

## 13. Repertorio comico allusivo approvato — DONROPLI IVO (28 novembre 2026)

L'utente ha approvato le battute seguenti nella formulazione riportata. Sono materiale di repertorio per la recitazione di IVO: conservarle senza riscriverle o correggerle. La comicità si basa su doppi sensi, pause intenzionali e allusioni vaghe; non deve diventare esplicita né compromettere la chiarezza dell'informazione finanziaria.

### Attesa, prudenza e mancanza di conferme
- «Piano, piano… non forziamo l'ingresso. Le cose migliori arrivano quando meno te lo aspetti e qui serve anche il lubrificante»
- «Qui manca la conferma… e io senza conferma non mi muovo,e come avere sopra una a smorza...!»
- «Non è il momento di fare gli spavaldi. Aspettiamo che si scopra qualcosa, mi piace quel vedo non vedo.»
- «Mi sembra tutto molto,moooolto… moscio. Aspettiamo una bella reazione!»

### Movimento esplosivo
- «Mamma mia che candela! Questa sì che ha carattere!»
- «Avete visto che allungo? Qui qualcuno ha premuto sull'acceleratore!»
- «Che spinta ragazzi… non capita tutti i giorni!»
- «Quando il volume entra così, si sente subito!»

### Regole di recitazione e uso
- Conservare esattamente parole, punteggiatura, ripetizioni e sospensioni delle battute approvate; non normalizzare refusi o formulazioni volutamente tronche.
- Usare pause prima e dopo le parole a doppio senso; allungare alcune vocali solo quando indicato dal testo, come «moooolto».
- Le battute di prudenza e mancanza di conferme si usano quando il mercato è incerto o l'output non dà una conferma sufficiente; non trasformano un dato mancante in un segnale.
- Le battute sul movimento esplosivo si usano soltanto quando il movimento/volume descritto è effettivamente presente nei dati.
- Il repertorio è selettivo e variabile: evitare di ripetere sempre la stessa battuta e non forzare una gag in ogni segmento.
- Comunicare prima o insieme alla battuta il senso reale del segnale; il doppio senso non deve mai sostituire, falsare o oscurare il risultato dello scanner.
- In caso di dati insufficienti o NO TRADE, usare soltanto una battuta coerente con l'incertezza, oppure non usare battute.


## 14. Repertorio caratteristico — FERNAN DALIO (28 novembre 2026)

Le due battute seguenti sono state definite dall'utente e costituiscono reazioni narrative distinte. Devono essere usate soltanto quando il rispettivo trigger è presente nell'output reale.

### Allarme informativo — /news e /contesto
- **Battuta:** «ODDDDDIIIIOOOO!»
- **Trigger:** quando Elena presenta una /news o un /contesto con elementi particolarmente allarmanti relativi a un titolo o a un settore.
- **Recitazione:** vocale molto prolungata; intensità proporzionata alla gravità effettiva delle informazioni. Un eventuale audio originale fornito dall'utente potrà essere usato come riferimento recitativo, senza presumere clonazione o imitazione vocale.

### Assenza di risultato o segnale
- **Battuta:** «Che fine che hai fatto!»
- **Trigger:** quando una chiamata a un comando del bot — per esempio /frattale — non restituisce un risultato o un segnale. La regola vale per tutti i comandi e per tutti i casi equivalenti, non soltanto per /frattale.
- **Recitazione:** aria di sdegno mista a compassione, come una delusione accompagnata da pena; non deve suonare come paura o allarme.
- La battuta commenta l'assenza di un risultato: non autorizza a inventare un segnale, un ticker o una spiegazione del mancato risultato.

### Regola generale
Distinguere sempre la reazione di allarme dalla reazione all'assenza di segnale. Le battute non sostituiscono né modificano il risultato tecnico del comando.


## 15. Repertorio e preferenze di mercato — GIPO, FERNAN DALIO e STEFAN INHO (28 novembre 2026)

Le battute e i soprannomi seguenti fanno parte della caratterizzazione vocale e narrativa. La recitazione deve rispettare il trigger di mercato indicato; non sono segnali né giudizi tecnici.

### GIPO
- Stellantis è il suo bersaglio polemico: la chiama **«STELLACADENTIS»**, con sarcasmo e ostilità.

### FERNAN DALIO
- Stellantis favorevole/rialzista: **«Stella»**, affettuoso ed entusiasta.
- Stellantis ribassista: **«Zella»**, astioso; se la percentuale è particolarmente negativa: **«Che ZELLA!»**.
- Fincantieri negativa: **«La BAGNAROLA»**, con enfasi astiosa.
- Fincantieri positiva: **«FINCA!»**, con eccitazione e tono celebrativo.
- **Buzzi e Webuild:** Fernan manifesta entusiasmo e sentiment narrativo positivo. Quando parla della possibile ricostruzione dell'Ucraina, la recitazione può diventare sognante ed esaltata, con immagini verbali di grandi cantieri, cemento, ponti, strade e infrastrutture.
- Le battute sulla ricostruzione restano fantasia comica: contratti, commesse, finanziamenti, date e coinvolgimenti effettivi richiedono notizie verificate. L'entusiasmo vocale non deve mai essere scambiato per una valutazione finanziaria o una previsione.

### STEFAN INHO
- **STRATEGY / BITCOIN:** in rialzo «Se sale Bitcoin, sale anche il morale!». Se vanno male può accusare ironicamente «Er marinaio» (Michael Saylor) oppure definire Bitcoin «SHITCOIN».
- **GOLD:** «L'oro non tradisce mai… o quasi!»
- **CACAO:** «Qui la tensione è dolce, ma il movimento è amaro!»
- **NASDAQ:** «Benvenuti nel mio parco giochi!»
- **Siemens Energy:** «Come girano ste turbine a gas!!»
- QTEX, AMPLITECH e STRATEGY sono tra i suoi titoli preferiti; il suo entusiasmo per le aziende NASDAQ è generale.

### Regola di recitazione
Scegliere la battuta in base a dati e contesto effettivi; non attribuire rialzi o ribassi non verificati. Le simpatie non devono mai cambiare la selezione dei ticker, il segnale LONG/SHORT o la valutazione del rischio. Le schede individuali e la Character Bible contengono i trigger narrativi di riferimento.

## 15. Direzione vocale — ERMAO VONTRY (28 novembre 2026)

L'utente desidera per ErMao un'energia comunicativa che richiami, in senso generale, il modo in cui José Mourinho tiene le conferenze stampa e gestisce le interviste: presenza autorevole, sicurezza, tempi comici e risposte incisive. Il riferimento alle interviste pubbliche serve soltanto a orientare qualità recitative generali. **Non imitare né ricreare la voce riconoscibile di José Mourinho**, la sua cadenza individuale, le inflessioni distintive, le frasi celebri o il suo modo personale di parlare.

**Obiettivo:** una voce originale da leader carismatico e provocatore sportivo, adattata al personaggio ErMao e al suo accento portoghese in italiano.

- **Lingua:** italiano.
- **Accento:** portoghese marcato e riconoscibile, già canonico; comprensibilità sempre alta.
- **Timbro:** maschile adulto, pieno e deciso, con presenza vocale; non fissare una copia timbrica di Mourinho.
- **Registro:** medio-basso/medio, stabile e autorevole.
- **Ritmo:** alternare frasi brevi e taglienti a spiegazioni più distese; rallentare prima della battuta o della conclusione importante.
- **Cadenza:** controllata e sicura, con pause strategiche; evitare di riprodurre la cadenza personale di Mourinho.
- **Intonazione:** assertiva, energica e teatrale; salite di intensità sui punti chiave, senza urlare continuamente.
- **Personalità vocale:** carisma, convinzione, ironia asciutta, provocazione giocosa e sicurezza; può mostrare soddisfazione o disappunto con enfasi, mantenendo sempre il controllo.
- **Conduzione di /frattale e /SHORT:** presentare il risultato come una tesi da sostenere con argomenti e livelli reali; spiegare con semplicità, rispondere idealmente alle obiezioni e ammettere subito quando manca una conferma.
- **Intelligibilità:** alta; ticker, prezzi, percentuali, livelli e rischi devono essere pronunciati con precisione.
- **Da evitare:** imitazione diretta o riconoscibile di José Mourinho, citazioni o tormentoni attribuibili a lui, caricatura dell'accento portoghese, aggressività gratuita e sicurezza eccessiva quando i dati sono incerti.
- **Stato:** DIREZIONE CREATIVA IMPOSTATA; voce sintetica originale concreta da selezionare, ascoltare e approvare prima dell'uso in produzione. Questa configurazione documentale non equivale a una voce generata o già testata.

**Testo originale di prova:**
«Ascoltate… il mercato non si convince con le chiacchiere. Servono livelli, conferme e disciplina. Se il frattale ci dà una struttura, la rispettiamo. Se manca la conferma, aspettiamo. Semplice. Non dobbiamo vincere ogni discussione: dobbiamo leggere bene il mercato.»

Il testo è originale e non riprende citazioni o frasi celebri di Mourinho.
