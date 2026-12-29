# Standard condiviso per grafici PNG e descrizioni operative

Versione: 1.1 — 1 dicembre 2026

Questa cartella contiene le regole di riferimento per TUTTI gli scanner che producono grafici o schede visuali. Il documento è un contratto di output: ogni modifica ai renderer e ai comandi Telegram deve rispettarlo.

## Precedenza delle specifiche

1. Le istruzioni esplicite dell'utente più recenti prevalgono su quelle precedenti.
2. Una richiesta più recente modifica solo gli aspetti che nomina; gli altri requisiti concordati restano validi.
3. Le preferenze dell'utente prevalgono su proposte o implementazioni precedenti dell'assistente.
4. Se un dato manca, è stale o non verificabile, indicare chiaramente n/d o dato non aggiornato: mai inventare valori, livelli o conferme.
5. Le specifiche grafiche e operative qui raccolte vanno consultate prima di ogni modifica futura: non chiedere nuovamente all'utente requisiti già documentati. Aggiornare questo contratto quando l'utente concorda nuovi criteri.

## Regole grafiche comuni — obbligatorie

- **Una scheda/grafico per ogni singolo ticker.** Non fondere strumenti diversi nello stesso PNG. Se uno scanner trova 5 titoli, inviare 5 immagini distinte, ognuna accompagnata dalla propria descrizione operativa.
- **Logo ufficiale**: usare il file `assets/SIMULazionario_logo.svg`; collocarlo in alto a sinistra, nella fascia esterna del grafico. Non ridisegnare, deformare, ritagliare o aggiungere numeri/simboli al logo. Se manca o non è leggibile, il controllo deve fallire in modo esplicito: niente PNG anonimi.
- **Header universale a due poli**: logo in alto a sinistra; legenda compatta in alto a destra, sulla stessa fascia e con ingombro visivo comparabile al logo. La legenda riporta le linee/livelli effettivamente disegnati e i rispettivi valori. Ticker/titolo sotto la fascia logo-legenda; area dati separata e più in basso. Usare `chart_branding.add_project_logo` e `chart_branding.add_project_legend` in tutti i renderer; il dashboard TOP usa la stessa posizione per la legenda personalizzata.
- **Sfondo bianco** e linee/candele con contrasto elevato. Preferire griglia discreta, bordi sottili e colori consistenti; niente sfondi scuri per le schede standard.
- Candele OHLC complete: corpo, stoppini superiori e inferiori sempre visibili. Gli spike (massimi/minimi estremi) non vanno tagliati né nascosti da annotazioni.
- **Area della distanza dalla trendline**: nei grafici che mostrano prezzo corrente e trendline/livello di rottura, evidenziare con una fascia trasparente l'intero intervallo verticale tra prezzo e trendline, in modo analogo all'area GAP di `/gap`. La fascia deve essere nominata in legenda e non deve coprire candele, stoppini, volumi, livelli o logo. Vale per LONG e SHORT; se prezzo e trendline coincidono, non disegnare una fascia di altezza zero.
- **Un solo valore numerico nelle proiezioni a più date**: la traiettoria può mostrare tutti i punti e le date, ma il prezzo/target numerico deve comparire una sola volta, associato esclusivamente all'ultima data/barra prevista. Vietati valori numerici ripetuti sulle date intermedie o duplicati nella legenda. La legenda identifica la traiettoria senza ripetere il target; il valore terminale resta leggibile vicino al punto finale.
- Legenda chiara con nome del livello e relativo valore numerico; prezzi a 3 decimali quando applicabile. Evitare sovrapposizioni fra logo, legenda, prezzi, candele, indicatori e descrizione.
- Il grafico deve privilegiare il movimento e i livelli di prezzo. **Niente barra orizzontale decorativa in alto. Niente numeri/etichette temporali fitte o illeggibili sull'asse X**: quando il tempo non è indispensabile, omettere le etichette X. Se serve, usare pochi riferimenti leggibili.
- Il pannello descrittivo deve stare sotto al grafico, nella stessa immagine quando leggibilità e spazio lo consentono; il testo deve rimanere leggibile su telefono Android. Non comprimere il grafico per far entrare un testo lungo: sintetizzare i punti operativi e riportare i dettagli estesi nella didascalia Telegram.
- Ogni PNG Telegram deve avere una didascalia con ticker, direzione/tipo di evidenza, prezzo e sintesi operativa. La didascalia integra la scheda, non la sostituisce.
- Non ripetere inutilmente lo stesso valore o la stessa previsione; evitare riempitivi e promesse.
- **Report generali**: non inviare righe per strumenti senza setup e senza entry/invalidazione/target verificabili; tranche senza candidati producono solo il progressivo di scansione, non un report vuoto o un NO TRADE ripetuto. Un comando esplicito su singolo ticker (`/analisi TICKER`) conserva invece l'analisi dettagliata, anche quando la conclusione è NO TRADE.
- **Stile asciutto e operativo**: eliminare disclaimer generici e commenti superflui, inclusi richiami ripetitivi al fatto che uno scenario è una stima o che non esistono certezze. Non aggiungere avvertenze legali o formule difensive non richieste.
- Riportare solo informazioni utili alla decisione: evidenze, livelli, conferme, condizioni di attivazione/invalidazione e qualità effettiva dei dati. Segnalare in modo breve e concreto soltanto problemi reali, come feed non aggiornato, timeframe assente o dato non disponibile. La trasparenza sui dati non deve trasformarsi in disclaimer.

## Prezzo finale del trend e report basati su evidenze — requisito trasversale (27 novembre 2026)

### Prezzo finale/obiettivo del trend nei grafici
- Quando un grafico rappresenta un trend, una proiezione, una traiettoria temporale o uno scenario di prezzo, deve mostrare in modo immediatamente leggibile il **prezzo finale/obiettivo del percorso**. Non basta disegnare una linea proiettata senza quantificarne il punto di arrivo.
- Il punto finale deve avere un'unica etichetta numerica sul grafico; per proiezioni per giorno/seduta, associare la data più estrema al prezzo atteso. Il target non va duplicato nella legenda né sulle date intermedie: la legenda identifica soltanto la traiettoria. Tutti i prezzi, compresi target, Fibonacci, supporti, resistenze e livelli proiettati, sono espressi con tre decimali quando applicabile.
- Se esistono target principale ed esteso, mostrarli separatamente, con prezzo e condizioni di raggiungimento. Non confondere prezzo obiettivo, prezzo corrente e massimo/minimo già osservato.
- Distinguere graficamente e testualmente dati storici osservati da traiettoria futura ipotetica. La proiezione deve indicare timeframe/orizzonte e metodo o evidenze che la sostengono; non deve essere presentata come quotazione acquisita.
- Il prezzo finale va omesso soltanto quando il grafico non rappresenta una proiezione/obiettivo o quando non è calcolabile in modo supportato. In tal caso indicare brevemente "target n/d" e la ragione concreta, senza inventare un valore.
- La legenda deve associare a ogni linea significativa colore/stile e nome del livello. Per una traiettoria a più date non ripetere in legenda il valore numerico del target: l'unico valore del percorso compare presso il punto/data terminale e deve restare leggibile anche su schermo Android, senza essere coperto da logo, candele o altri elementi.

### Standard dei report: fatti, numeri e conferme
- Priorità assoluta a **dati osservati e verificabili**, livelli numerici e segnali di conferma. Eliminare disclaimer generici, avvertenze difensive, formule ripetitive e descrizioni vaghe o ovvie che non aggiungono informazione decisionale.
- Ogni affermazione operativa deve essere ancorata, quando applicabile, a prezzo/livello, variazione percentuale, timeframe, chiusura, volume relativo, timestamp e fonte. Separare chiaramente: fatto confermato, condizione in formazione e scenario condizionale.
- Mettere in evidenza le conferme effettivamente rilevate: chiusure oltre/sotto il livello, volumi, trend e allineamento multi-timeframe, benchmark/correlazioni pertinenti e convergenza di evidenze indipendenti. Non trasformare una semplice vicinanza o un indicatore isolato in conferma.
- Struttura operativa preferita: prezzo attuale; evento/livello osservato; direzione e stato; trigger/ingresso; invalidazione/stop; target principale ed eventuale esteso; rapporto rischio/rendimento e orizzonte/ETA quando calcolabili; conferme presenti; conflitti o conferme mancanti.
- Descrivere il significato degli indicatori soltanto quando cambia la lettura operativa, traducendolo in soglie, prezzi, distanze o variazioni percentuali comprensibili. Evitare elenchi di indicatori senza interpretazione e spiegazioni generiche.
- Se una conferma manca o i dati sono insufficienti/stale, dichiararlo in una riga concreta specificando quale dato/timeframe manca e quale conclusione non può quindi essere promossa. Non riempire il report con disclaimer.
- Non inventare prezzi, target, probabilità, timestamp, conferme o dati. Se un valore non è calcolabile con evidenza sufficiente, riportare "n/d" con motivazione sintetica. Un punteggio di evidenza non va chiamato probabilità di successo se non deriva da una validazione statistica.
- La concisione non deve eliminare le informazioni necessarie: mantenere i dati e i livelli che permettono di verificare il segnale, togliendo ripetizioni, commenti ornamentali e testo promozionale.

### Test di accettazione
- Test PNG per trend e proiezioni: target finale numerico visibile sul punto di arrivo e in legenda; data/giorno associati ai prezzi nelle proiezioni temporali; target principale/esteso distinti; formattazione a tre decimali.
- Test che distinguano prezzi osservati da prezzi proiettati e impediscano che una proiezione venga salvata o mostrata come quotazione reale.
- Test dei report: ogni segnale promosso contiene evidenze, livelli e conferme verificabili; dati mancanti/stale sono dichiarati sinteticamente; nessun disclaimer generico o frase riempitiva nei template.
- Test negativi: target non calcolabile -> n/d motivato, mai valore inventato; conferma assente -> stato non confermato, mai promozione automatica.
- Verifica end-to-end su ogni comando che produce grafici o report e su /TOP, senza dichiarare pronto il rilascio sulla sola base della modifica documentale.

## Descrizione operativa: contratto comune

Ogni titolo deve essere accompagnato da una descrizione in italiano, concreta e comprensibile, con:

1. **Identità e contesto**: ticker, mercato/sessione, timeframe guida, timestamp del dato e fonte.
2. **Evidenza osservata**: cosa è successo realmente sul prezzo; distinguere fatto confermato, condizione in formazione e ipotesi.
3. **Livelli**: prezzo corrente; livello osservato/violato; estremo dello spike o massimo/minimo rilevante; livello di recupero/chiusura; supporto/resistenza o invalidazione pertinenti.
4. **Conferme**: chiusura candela, volume relativo, trend e timeframe concordi; dichiarare esplicitamente ciò che manca.
5. **Piano condizionale**: cosa confermerebbe il seguito, cosa invaliderebbe lo scenario e quale livello monitorare. Entry/stop/target/RR/ETA solo se calcolabili e supportati dai dati.
6. **Qualità del dato**: feed, timestamp, ritardo/staleness, timeframe assenti e limiti del campione.

La descrizione deve spiegare in parole semplici cosa osservare e quale condizione monitorare dopo. Evitare disclaimer generici, formule come “si tratta di una stima”, “non ci sono certezze” e avvertenze ripetitive: non aggiungono informazione operativa. Distinguere comunque i fatti confermati dalle condizioni in formazione e non attribuire probabilità statistiche non calcolate.

## Campi specifici per scanner

### /gap
- Gap UP/DOWN o pre-market potenziale (mai chiamare confermato un pre-market).
- Percentuale gap, apertura gap, chiusura precedente/livello di riempimento, area gap.
- Prezzo corrente e timestamp/fonte.
- Percentuale colmata, percentuale residua e distanza numerica dal livello di riempimento.
- Direzione del movimento recente e se sta effettivamente convergendo verso il riempimento.
- Stato: nuovo, in avvicinamento, quasi completato, pre-market indicativo.
- Candele con spike visibili, area gap evidenziata e linee distinte per apertura, prezzo e livello di chiusura completa.
- Un PNG separato per ciascun ticker; descrizione operativa sotto il grafico e nella didascalia.

### /fake
- Mostrare soltanto episodi confermati: rottura intrabar del livello e chiusura della candela di nuovo dentro il range.
- Per ciascun episodio annotare chiaramente livello violato, massimo/minimo estremo dello spike e prezzo di rientro/chiusura.
- Se lo stesso ticker ha due episodi, mostrare entrambi nello stesso grafico dedicato a quel ticker, distinguendoli con marcatori e legenda; mai unire ticker differenti.
- Specificare timeframe (5m), orario, volume relativo e implicazione operativa per gli altri scanner. Non contare casi ancora in formazione come confermati.

### /candles
- Selezionare solo pattern promossi dai controlli multi-timeframe e dalle conferme disponibili.
- Evidenziare la figura sul grafico, con candele e stoppini leggibili, prezzo attuale, livello di attivazione/entry, invalidazione/stop e obiettivo.
- Descrivere pattern e significato, timeframe guida, conferme di trend e volume, target, stop, R/R e condizioni di attivazione.
- Punteggi di evidenza non sono probabilità statistiche di successo.

### /TOP e altri scanner
- Ogni ticker deve avere la propria descrizione operativa, non una spiegazione generica comune alla lista.
- Riportare la provenienza dell'evidenza (quale scanner/timeframe), direzione, prezzo, livelli condizionali, conferme, conflitti e invalidazione.
- Se l'output usa una tavola composita già prevista da una specifica utente (ad esempio il riepilogo multi-pannello TOP), ogni pannello deve comunque identificare un solo ticker e avere la relativa descrizione individuale associata nel messaggio Telegram. Non alterare una specifica compositiva già concordata senza richiesta esplicita.

## Test di accettazione prima di dichiarare pronto

- Nessun PNG anonimo: logo ufficiale presente in alto a sinistra e non sovrapposto.
- Nessun grafico multi-ticker per i comandi che richiedono schede individuali.
- Per ogni ticker inviato esiste una descrizione operativa corrispondente.
- Candele e spike visibili; livelli numerici leggibili; sfondo bianco.
- Etichette temporali non affollate; niente barra superiore decorativa.
- Prezzi, timestamp, fonte e stato di conferma coerenti con i dati realmente ricevuti.
- Test automatici su generazione immagine, numero di immagini inviate, logo mancante, descrizione presente e casi con feed incompleto.
- Non dichiarare test verdi o ZIP definitivo finché la pipeline non termina con esito positivo.

## Database storico e raccolta dati — regole permanenti

Queste regole valgono per tutti gli scanner, per il collector e per ogni futura modifica allo schema o alle fonti.

### Integrità dello storico
- **Lo storico delle osservazioni è inviolabile e append-only**: una rilevazione già acquisita non si modifica, non si cancella e non si riscrive retroattivamente. Correzioni o nuove informazioni diventano nuove registrazioni collegate alla precedente, mai sostituzioni silenziose.
- Ogni osservazione conserva strumento/ISIN, fonte, prezzo grezzo, valuta, timestamp dichiarato dal provider (`price_timestamp`), timestamp effettivo di acquisizione (`collected_at`), eventuale timestamp di aggiornamento del feed e stato/qualità del dato.
- Deduplicare le rilevazioni identiche senza perdere tracciabilità; non registrare un prezzo invariato come nuova quotazione più recente. Conservare separatamente il momento di acquisizione e quello cui il prezzo si riferisce.
- Il catalogo/master strumenti è distinto dallo storico: il master mantiene l'ultima quotazione valida per consultazione rapida, ma non sostituisce le righe storiche. Mappare ISIN, nome, mercato, valuta, URL/pagina BNP e simboli Yahoo Finance/Stooq.
- Lo storico dei prezzi osservati resta separato dall'archivio dei segnali e dei loro esiti retrospettivi. Le traiettorie ipotetiche non devono mai essere confuse con prezzi realmente osservati.
### Raccolta BNP e frequenza- Interrogare BNP Paribas Tempo Reale **ogni 5–6 minuti** durante le finestre in cui il servizio/mercato è operativo, con monitoraggio continuo del collector e recupero dei cicli saltati appena possibile.
- La raccolta deve coprire l'intero universo censito: azioni, indici, materie prime e nuovi strumenti. Per BNP usare prioritariamente ISIN e navigazione della pagina Tempo Reale; aggiornare la mappatura quando compaiono nuovi strumenti.
- Registrare ogni dato BNP con il suo timestamp effettivo. Un ciclo di polling non rende automaticamente fresco il prezzo: se BNP ripropone una quotazione vecchia, conservarne la data reale e non attribuirgli l'orario del polling.
- Il collector deve essere resiliente: un simbolo o una pagina non disponibile non deve bloccare la scansione degli altri strumenti. Marcare il singolo strumento come incompleto/non disponibile e proseguire.

### Freschezza e confronto tra fonti
- **Valutare sempre la freschezza effettiva del dato**, non soltanto l'ora in cui è stato scaricato. Confrontare `price_timestamp` e `collected_at` di BNP, Yahoo Finance e Stooq, allineando quando possibile strumento, mercato, valuta e intervallo temporale.
- BNP va considerata una fonte potenzialmente più tempestiva per le quotazioni in tempo reale; la sua freschezza va però verificata sul timestamp del dato. Non assumere un vantaggio fisso (ad esempio 15 minuti) senza riscontro puntuale.
- Quando BNP fornisce un dato più recente di Yahoo o Stooq, gli scanner devono privilegiare il dato BNP per la lettura corrente, mantenendo le altre fonti per confronto e verifica. Se Yahoo/Stooq sono più aggiornati, o BNP è fermo/obsoleto, registrare il confronto e usare la fonte effettivamente più fresca secondo le regole dello scanner.
- Yahoo Finance resta utile per lo storico ampio e per i timeframe lunghi. Stooq è un fallback, soprattutto per dati giornalieri; un dato EOD non deve mai essere presentato come intraday.
- Nessun prezzo simulato, interpolato o inventato. Se il simbolo non è coperto o la fonte è stale, marcare la mancanza e non fabbricare un segnale.

### Arricchimento del database e IPO
- Il database deve diventare progressivamente più ricco: aggiungere strumenti, ISIN, mapping delle fonti, osservazioni, metadati di mercato e contesto verificabile senza alterare lo storico esistente.
- **Prevedere anche le future IPO**: censire emittente e identificativi non appena disponibili, registrare data di quotazione/inizio negoziazione e mercato, e attivare il monitoraggio quando esistono identificativi e quotazioni ufficiali. Non creare prezzi o serie storiche precedenti alla quotazione.
- Conservare il regime di mercato associato ai segnali (rialzista, ribassista, laterale, alta volatilità, bassa volatilità) come metadato del contesto, senza riscrivere il passato.

### Uso da parte degli scanner
- Tutti gli scanner devono consultare la stessa base condivisa di osservazioni, con dati grezzi, provenienza e freschezza. Non creare archivi incoerenti e isolati per singolo comando.
- La selezione dei timeframe e della fonte deve tener conto della freschezza reale. Per segnali intraday, un dato EOD o un feed non aggiornato non può essere usato come se fosse corrente.
- La profondità storica Yahoo e le nuove osservazioni BNP devono integrarsi senza confondere campioni storici, snapshot iniziali e rilevazioni live.
- I dati accumulati devono affinare le analisi: confronti tra timeframe, volumi, volatilità, pattern, livelli, divergenze tra fonti e verifica successiva degli esiti. Gli esiti retrospettivi vanno conservati nell'archivio dedicato, distinto dallo storico prezzi.

### Verifiche obbligatorie
- Testare append-only: una nuova acquisizione non deve modificare righe storiche precedenti.
- Testare deduplicazione e conservazione separata di timestamp provider/acquisizione.
- Testare il polling BNP con intervallo configurato 5–6 minuti e gestione dei cicli falliti.
- Testare confronto freschezza BNP/Yahoo/Stooq e impedire che EOD venga etichettato intraday.
- Testare che un ticker/ISIN non disponibile non interrompa gli altri strumenti.
- Testare inserimento di un nuovo strumento/IPO senza fabbricare dati antecedenti alla quotazione.
- Ogni scanner deve leggere il database condiviso e rispettare fonte, timestamp e qualità delle osservazioni.

## File correlati

- `GRAPH_DESCRIPTION_CONTRACT.md`: campi minimi e struttura uniforme delle descrizioni.
- `../assets/SIMULazionario_logo.svg`: logo ufficiale da utilizzare.


## /candles — nomenclatura, priorità e spiegazione visiva (27 novembre 2026)

### Gerarchia di selezione
/candles privilegia i pattern giapponesi di prezzo, non le figure geometriche classiche.
Ordine: (1) pattern multi-candela con inversione/continuazione leggibile e conferme;
(2) pattern a due candele; (3) pattern a una candela nel corretto contesto;
(4) figure classiche (doppi massimi/minimi, testa e spalle) soltanto come contesto
secondario, mai come criterio che soppianta un pattern candlestick forte.

### Dizionario minimo obbligatorio
- Una candela: Doji (incluse Dragonfly, Gravestone e Long-legged), Spinning Top,
  Marubozu, Hammer, Hanging Man, Inverted Hammer, Shooting Star.
- Due candele: Bullish/Bearish Engulfing, Harami e Harami Cross, Piercing Line,
  Dark Cloud Cover, Tweezer Top/Bottom.
- Tre candele: Morning Star / Morning Doji Star, Evening Star / Evening Doji Star,
  Three White Soldiers, Three Black Crows.
- Continuazione: Rising Three Methods e Falling Three Methods (cinque candele);
  eventuali gap/window e Tasuki solo quando il mercato e il timeframe rendono
  il gap effettivamente osservabile.
Per ogni figura documentare: anatomia OHLC, contesto necessario, psicologia
compratori/venditori, direzione attesa, trigger, invalidazione e limiti.

### Interpretazione e ranking
- La stessa geometria cambia significato con il trend precedente: Hammer dopo
  discesa; Hanging Man dopo salita. Shooting Star dopo salita; Inverted Hammer
  dopo discesa.
- Doji e Spinning Top sono indecisione, non segnali LONG/SHORT autonomi.
- Non confondere pattern di inversione con pattern di continuazione.
- Pattern prioritari sono classificati con nomenclatura standard e punteggio
  di priorità relativo; il punteggio di evidenza resta distinto e non è una
  probabilità statistica di successo.
- Conferme: candela completata, chiusura oltre il livello di attivazione,
  volume relativo, supporto/resistenza, trend e allineamento multi-timeframe.
  Un pattern non confermato è mostrato come osservazione, non come ingresso.
- Il report deve spiegare in italiano semplice la storia della candela:
  chi ha spinto il prezzo, chi ha respinto il movimento e quale chiusura
  confermerebbe il controllo.

### PNG specifico /candles
- Logo ufficiale in alto a sinistra, senza sovrapposizioni al ticker.
- Sfondo bianco; candele verdi/rosse ad alto contrasto; stoppini completi.
- Evidenziare le candele che formano il pattern con alone/contorno e annotazione
  grafica del nome; mostrare il livello di attivazione e invalidazione, obiettivo
  e prezzo corrente con valori a tre decimali.
- Titolo con ticker, direzione, nome pattern e timeframe guida.
- Nessuna barra decorativa superiore; asse X senza numeri temporali affollati.
- La spiegazione breve deve essere leggibile da smartphone e integrata nella
  didascalia Telegram. Il grafico non deve privilegiare doppi massimi/minimi o
  testa e spalle rispetto alla figura candlestick individuata.

### Requisiti di verifica
- Test sintetici per ogni famiglia 1/2/3/5 candele e per i casi di contesto opposto.
- Test che Doji/Spinning Top non diventino segnali direzionali autonomi.
- Test che una candela ancora aperta non venga classificata.
- Test PNG: sfondo bianco, logo presente in alto a sinistra, livelli e testo leggibili.
- Test di ranking: priorità candlestick prima delle figure classiche.
- Il comando /candles NVDA va verificato end-to-end con feed aggiornato e PNG reale.


## Aggiornamenti operativi coordinati — /trend e /news (27 novembre 2026)

### /trend — tre stati distinti
- **ROTTURE CONFERMATE**: attraversamento della trendline e chiusura di barra completata; mostrare livello preciso, prezzo, distanza %, timestamp/età, volumi, 1m/5m/15m/1h/Daily e benchmark.
- **IN FORMAZIONE — NON CONFERMATO**: test/pressione sulla linea senza chiusura valida oltre il livello. Sezione autonoma, con distanza, prezzo soglia, pressione e conferme mancanti; non sommare ai confermati.
- **PRE-ROTTURA**: soltanto vicinanza reale più pressione misurabile, distinta dai test già in corso.
Ordine fisso: confermate, formazione, pre-rottura. Evidenziare le rotture ultime 48 ore. Dichiarare le categorie vuote; non inventare timeframe o prezzi mancanti.

### /news — calendario prima delle notizie
- Prima sezione: calendario eventi/corporate action (dividendi, aumenti di capitale, raggruppamenti/frazionamenti, buyback, fusioni/OPA, risultati, guidance, assemblee).
- Ogni evento: data/ora, stato, condizioni/importi/rapporti/scadenze disponibili, fonte ufficiale e giudizio motivato: 🔴 NEGATIVO, 🟡 POSITIVO, ⚪ VALUTABILE. Il giudizio è sull'impatto potenziale sul titolo, non sulla categoria dell'evento.
- Seconda sezione: altre notizie delle ultime 48 ore, con abstract breve in italiano e interpretazione dell'impatto.
- Se la fonte è straniera, traduzione verificata rispetto all'originale, soprattutto numeri, date, valute, percentuali e negazioni. Separare fatti, dichiarazioni e indiscrezioni.
- Privilegiare emittente/Investor Relations, comunicati regolamentati, Borsa/Euronext e autorità competenti. Non dichiarare assenza eventi se la ricerca non è stata esaustiva.
- Ordine Telegram: calendario eventi, news 48h, sintesi della prossima data critica.


## Specifiche specialistiche — /candles, /clouds, /bands (27 novembre 2026)

### /candles — gerarchia timeframe obbligatoria
La ricerca dei pattern procede dall'alto verso il basso, senza invertire l'ordine:
1. Weekly (1W): regime, trend dominante e livelli strutturali.
2. Daily (1D): contesto operativo, swing e supporti/resistenze.
3. 4H: struttura intermedia e formazione del pattern.
4. 1H: verifica della coerenza e della qualità della figura.
5. 15m: timeframe minimo ammesso, per trigger e conferma finale.

**Non utilizzare 5m o 1m per cercare, classificare o confermare i pattern di /candles.**
Un pattern individuato su 15m va interpretato alla luce dei timeframe superiori; un pattern di timeframe alto non deve essere scartato solo perché il 15m è rumoroso, ma il 15m può segnalare che il trigger non è ancora attivo. Se i timeframe sono in conflitto, esplicitare il conflitto e non promuovere un ingresso. Le candele devono essere chiuse. L'output indica timeframe d'origine, timeframe di contesto e timeframe di conferma (mai inferiore a 15m).

### /clouds — Ichimoku Kinko Hyo
Motore specialistico autonomo basato sull'intero sistema Ichimoku, non sulla sola nuvola:
- Tenkan-sen: (massimo più alto + minimo più basso) / 2 sugli ultimi 9 periodi.
- Kijun-sen: stessa mediana su 26 periodi.
- Senkou Span A: media Tenkan/Kijun, proiettata 26 periodi avanti.
- Senkou Span B: mediana massimo/minimo su 52 periodi, proiettata 26 periodi avanti.
- Chikou Span: chiusura corrente proiettata 26 periodi indietro.
- Dichiarare parametri effettivamente usati; non confondere la posizione corrente del prezzo con la Kumo proiettata nel futuro.

Valutazione obbligatoria:
- Prezzo sopra, sotto o dentro Kumo; spessore della nuvola, direzione e twist (incrocio Span A/B).
- Tenkan rispetto a Kijun: incrocio rialzista/ribassista, posizione rispetto alla Kumo e qualità del segnale.- Chikou: libera o ostacolata da prezzo/candele e Kumo storiche.
- Supporti/resistenze dinamici dati da Kijun e dai due Span; livelli numerici e distanza assoluta e percentuale dal prezzo.- RSI, MACD, trendline e volumi come conferme secondarie: non devono sostituire né falsare la lettura Ichimoku.
- Analisi multi-timeframe coerente; distinguere trend, equilibrio, compressione e possibile inversione. Nessun target arbitrario derivato dalla sola distanza Tenkan-Kijun.
- Scenario sintetico e operativo: cosa può accadere, livelli che confermano, livelli che smentiscono, prossima condizione da attendere. Dettaglio della posizione nella Kumo su riga separata.
- Non trasformare automaticamente un incrocio Tenkan/Kijun o un Kumo twist in un segnale: servono contesto, chiusure, conferme e livelli.

PNG Ichimoku obbligatorio:
- Sfondo bianco; Tenkan rosso, Kijun blu, Senkou Span A verde, Senkou Span B arancione.
- Kumo con riempimento leggero ma chiaramente distinguibile per polarità; candele OHLC leggibili e non coperte.
- Prezzo corrente, livelli Ichimoku e distanze numeriche; legenda con nome e valore.
- Logo ufficiale alto a sinistra; nessuna decorazione superiore o asse X affollato.
- Didascalia Telegram breve, in italiano, con scenario e livelli di conferma/invalidazione.

### /bands — Bollinger Bands + Keltner Channels
Motore specialistico autonomo che combina volatilità relativa e compressione/espansione:
- Bollinger Bands: media mobile semplice e deviazione standard; default dichiarato 20 periodi e 2 deviazioni standard.
- Keltner Channels: linea centrale EMA e bande basate su ATR; default operativo dichiarato EMA 20 e ATR 10 con moltiplicatore 2. Parametri configurabili, ma formula e parametri effettivi sempre esposti.
- Larghezza Bollinger assoluta e percentuale (Bandwidth), posizione del prezzo rispetto a banda superiore/centrale/inferiore e variazione della larghezza.
- Squeeze: Bollinger interamente contenute nel Keltner; indicare inizio/durata e rilascio solo su barre chiuse. Non chiamare squeeze una semplice contrazione visiva.
- Espansione: aumento misurabile della larghezza e dell'ATR; distinguere espansione iniziale da volatilità già estesa.
- Direzione: lo squeeze anticipa una possibile espansione, non ne determina il verso. La direzione LONG/SHORT richiede rottura/chiusura, struttura del prezzo, volumi e conferme multi-timeframe. Se manca, classificare come squeeze neutrale/in attesa.
- Segnalare falsi breakout e rientri, posizione relativa del prezzo, distanza percentuale dalle bande e livelli che confermano/invalidano lo scenario.
- Non interpretare automaticamente il contatto con la banda superiore come ipercomprato o quello con la banda inferiore come ipervenduto: in trend forti il prezzo può camminare lungo la banda.
- Report sintetico: regime di volatilità, stato (compressione/squeeze/rilascio/espansione), direzione solo se confermata, trigger, invalidazione e prossima condizione da osservare.

PNG Bands obbligatorio:
- Sfondo bianco, logo alto a sinistra, candele leggibili.
- Bollinger e Keltner con colori/linee chiaramente diversi e legenda esplicita; non riempire il grafico con tinte opache.
- Evidenziare il tratto di squeeze e l'eventuale candela di rilascio; mostrare banda superiore/inferiore, linea centrale, prezzo e larghezza %.
- Nessun segnale direzionale dedotto dal solo squeeze; annotare sul grafico trigger e invalidazione solo quando calcolabili.

### Architettura comune dei motori specialistici
- /candles, /clouds e /bands sono motori autonomi, ciascuno con proprie regole, calcoli, test e report; non sono tre etichette applicate allo stesso indicatore generico.
- Tutti leggono la base OHLCV condivisa, con fonte, timestamp, freschezza e qualità del dato; non duplicano raccolta o storico. Lo storico prezzi resta append-only e separato dagli esiti retrospettivi.
- Ogni motore produce evidenza strutturata (strumento, direzione o neutralità, timeframe, trigger, invalidazione, livelli, conferme, qualità dati, timestamp e provenienza), senza attribuire voti indipendenti duplicati allo stesso fenomeno.
- /TOP resta il selettore centrale multi-strategia: Trend è filtro principale; Candles opera come scanner mirato; Clouds e Bands contribuiscono come verifiche specialistiche. Una convergenza Clouds+Bands conta come conferma congiunta, non come due voti autonomi. Eccezione: evidenza autorevole e convergente sullo stesso ticker/direzione, con timeframe concordi, dati freschi, livelli e invalidazione espliciti e R/R almeno 1,5, può essere promossa come conferma forte.
- La selezione dei candidati precede l'approfondimento grafico: analizzare in profondità e produrre PNG completi per i finalisti, evitando calcoli e richieste dati duplicate.
- Ogni comando specialistico deve essere collaudato separatamente (casi positivi, negativi, neutri, conflitti multi-timeframe, dati mancanti/stale e correttezza PNG) e poi integrato e testato in /TOP. Non dichiarare pronto un comando per la sola presenza del nome o del grafico.

### Test di accettazione aggiuntivi
- /candles: verificare esplicitamente la sequenza 1W → 1D → 4H → 1H → 15m e bloccare l'uso di 5m/1m.
- /clouds: testare calcolo e spostamento dei cinque elementi Ichimoku, prezzo sopra/sotto/dentro Kumo, Tenkan/Kijun, Chikou ostacolata/libera, twist, distanze e PNG con palette prescritta.
- /bands: testare formule e parametri dichiarati, squeeze vero/falso, rilascio rialzista/ribassista/neutrale, espansione, trend che cammina sulle bande e PNG con entrambe le famiglie di bande.
- /TOP: testare che Clouds+Bands non vengano contati come due voti indipendenti e che le conferme siano riferite allo stesso ticker, direzione e contesto temporale.


## Archivio posizioni nette corte — CONSOB e Stati Uniti (27 novembre 2026)

Questa sezione è parte del contratto dati condiviso. Le posizioni nette corte (PNC) non sono quotazioni e non vanno inserite nello storico prezzi BNP: devono avere un archivio dedicato, collegato agli strumenti tramite ISIN e identificativi dell'emittente.

### Italia — registro ufficiale CONSOB

- **Fonte primaria:** [CONSOB — Posizioni nette corte](https://www.consob.it/web/area-pubblica/pnc). La pagina è il punto di ingresso ufficiale: il collector deve individuare il file Excel pubblicato/aggiornato nella pagina e scaricare il documento effettivamente disponibile in quel momento. Non codificare un URL diretto al file Excel come permanente: nome e URL del documento possono cambiare. Conservare URL della pagina, URL effettivo del file scaricato, nome originale e hash SHA-256.
- **Frequenza obbligatoria:** controllo quotidiano alle **07:00 Europe/Rome** (rispettando CET/CEST). Il controllo deve verificare se è disponibile una nuova pubblicazione; non creare una falsa nuova rilevazione se il file non è cambiato. È ammesso un trigger manuale amministrativo per recupero o verifica.
- Validare HTTP/download, formato Excel, leggibilità dei fogli, intestazioni attese, data di riferimento/pubblicazione e numero di righe. Se il file è illeggibile, incompleto o non coerente, registrare il fallimento e mantenere intatti i dati precedenti; non interpretare il fallimento come assenza di PNC.
- Conservare ogni Excel originale come snapshot datato e immutabile, con hash, timestamp di acquisizione, data di riferimento del registro, URL e versione del parser. Non sovrascrivere il file del giorno precedente.
- Normalizzare e associare le posizioni usando prioritariamente **ISIN**, poi emittente e ticker come riferimenti secondari. Conservare ogni detentore/posizione separatamente; calcolare aggregati per emittente solo come vista derivata, mantenendo sempre accessibili i record individuali, le percentuali, le date e i soggetti.
- Confrontare ogni snapshot con il precedente e appendere eventi di audit: nuova posizione, aumento, riduzione, posizione non più pubblicata/uscita dal registro, record modificato e dato non abbinato. La scomparsa dal file non va cancellata: registrarla come evento di non-rilevazione alla data dello snapshot, senza presumere la causa se non dichiarata.
- **Dato assente ≠ zero.** Distinguere nessuna posizione pubblicata, posizione sotto soglia di disclosure, ISIN non abbinato, file non aggiornato, errore di acquisizione e dato non disponibile. Le PNC pubbliche non rappresentano necessariamente tutto lo short del mercato.
- Il mirror pubblico QuiVad attualmente usato dal modulo `consob_short_positions.py` è soltanto una fonte secondaria/fallback per consultazione e confronto. Non sostituisce l'Excel CONSOB originale e non può essere etichettato come acquisizione diretta CONSOB. Se le due fonti divergono, mostrare la divergenza e mantenere la fonte e il timestamp di ciascuna.

### Stati Uniti — FINRA Consolidated Short Interest

- **Fonte primaria:** [FINRA — Equity Short Interest](https://www.finra.org/finra-data/browse-catalog/equity-short-interest). Usare il dataset ufficiale Consolidated Short Interest e i relativi dati di settlement/publication date; scaricare o interrogare il dato secondo il calendario di pubblicazione FINRA e conservare la data di settlement, la data di pubblicazione, il timestamp di acquisizione, il simbolo/strumento e i campi originali.
- Non presentare il dato come real-time: lo short interest FINRA è una rilevazione periodica riferita a una specifica settlement date e pubblicata successivamente. Il motore deve verificare e rispettare il calendario ufficiale, senza inventare una frequenza intraday.
- **Non confondere Consolidated Short Interest con Daily Short Sale Volume.** Il primo misura le posizioni short aperte riportate alle date di settlement; il secondo misura il volume di vendite short eseguite nel giorno e non rappresenta lo stock di posizioni ancora aperte. Se viene usato anche lo short volume, conservarlo in una serie distinta e nominarlo esplicitamente.
- Associare i record USA a ticker, mercato e, ove disponibile, identificativo stabile; conservare settlement date, publication date, quantità, unità e fonte. Non sommare short interest e short volume e non confrontare direttamente metriche con definizioni o date diverse.
- In caso di dato non pubblicato, simbolo non abbinato o feed indisponibile, restituire n/d con motivazione; mai trasformarlo in zero.

### Archivio, confronti e utilizzo negli scanner

- Mantenere un archivio PNC/short-interest dedicato (SQLite per interrogazioni e viste operative, più snapshot grezzi immutabili dei file sorgente e registro append-only degli eventi). Il database non deve essere confuso con lo storico prezzi, con l'archivio BNP o con il registro dei segnali.
- Per ogni record conservare almeno: mercato/giurisdizione, fonte e URL, file/API/dataset, ISIN/ticker/emittente, detentore ove pubblicato, quantità e percentuale, unità, settlement/reference date, publication date, acquired_at, hash del file, parser/schema version, stato di validazione e qualità.
- Le modifiche sono append-only. Correzioni, cancellazioni pubblicate o rettifiche diventano nuovi eventi collegati ai record precedenti; non riscrivere il passato.
- Gli scanner possono usare le PNC come contesto per pressione short e rischio di ricoperture/squeeze, non come segnale direzionale autonomo. Mostrare valore aggregato e dettaglio per detentore quando disponibile, data di riferimento, età del dato e fonte. Non dedurre uno squeeze imminente dal solo livello percentuale.
- CONSOB e FINRA restano serie distinte: definizioni, soglie, copertura e calendari non sono automaticamente omogenei. Non confrontare percentuali o quantità senza esplicitare la diversa metodologia.

### Test di accettazione obbligatori

- Download e parsing dell'Excel CONSOB ufficiale, con test su fogli/intestazioni, date, ISIN, percentuali e righe vuote o malformate.
- Riconoscimento di nuovo file tramite hash; nessuna duplicazione dello stesso snapshot; conservazione immutabile dei file precedenti.
- Diff tra snapshot con casi di nuova posizione, aumento, riduzione e posizione non più pubblicata.
- Pianificazione 07:00 Europe/Rome verificata sia in CET sia in CEST; errore di download/parse segnalato e recuperabile manualmente.
- FINRA: corretta distinzione tra settlement date e publication date, acquisizione secondo calendario ufficiale e separazione testata dal Daily Short Sale Volume.
- Test ISIN-first, ticker ambiguo, dato assente/non aggiornato, fonte secondaria e divergenza tra fonti.
- Nessun valore mancante deve essere convertito in zero; nessuna acquisizione deve modificare retroattivamente snapshot o record precedenti.


## Architettura modulare: base dati comune, processi autonomi e orchestrazione /TOP (priorità architetturale)

### Principio fondamentale

Il progetto deve combinare **una base dati condivisa** con **processi e scanner modulari, autonomi e isolati**. La condivisione dei dati serve a evitare raccolte, download, parsing e calcoli ripetuti; non deve trasformare tutti gli scanner in un unico blocco di codice interdipendente.

### Livello dati comune

- Mantenere un livello condiviso per strumenti e identificativi (ISIN prioritario), anagrafiche, mapping ticker/fonti, prezzi OHLCV, osservazioni BNP, storico multi-fonte, volumi, corporate action, PNC/short interest, calendario e metadati di qualità/freschezza.
- Ogni processo deve leggere i dati comuni attraverso interfacce/repository documentati e riutilizzare cache e risultati validi già acquisiti. Non deve avviare una seconda raccolta dello stesso dato soltanto perché appartiene a un altro scanner.
- La base comune conserva dati grezzi, provenienza, timestamp provider/acquisizione, qualità e versioni. Le regole append-only e di separazione degli archivi restano vincolanti: prezzi, PNC, news/eventi, segnali e retrospettivi mantengono domini e archivi distinti anche quando sono consultabili tramite un livello dati comune.
- Il livello condiviso non deve imporre a uno scanner una particolare strategia tecnica: fornisce dati e servizi comuni, non decide il segnale.

### Autonomia dei processi

- Ogni comando, scanner o processo deve avere un proprio modulo/spazio chiaramente delimitato, con responsabilità, configurazione, dipendenze, test, logging, versione e ciclo di rilascio identificabili.
- Ogni scanner deve poter essere sviluppato, corretto, testato, attivato, disattivato o sostituito senza dover riscrivere gli altri scanner e senza interrompere la raccolta comune.
- Evitare file monolitici e dipendenze circolari. Un processo non deve importare funzioni interne e instabili di un altro scanner: deve comunicare attraverso interfacce pubbliche e contratti dati versionati.
- Un guasto, un timeout o una modifica di uno scanner non deve bloccare gli altri processi né il collector comune. Applicare isolamento degli errori, timeout, retry controllati e stato esplicito di indisponibilità.
- Condividere componenti trasversali solo quando sono realmente generici (accesso dati, normalizzazione, calendario, indicatori comuni, rendering standard, logging); mantenere nei moduli specialistici le regole proprie di /trend, /candles, /clouds, /bands, /gap, /fake, /news e degli altri scanner.
- Le configurazioni specifiche di ciascun motore devono essere separate e versionate; modificare soglie o logiche di uno scanner non deve alterare implicitamente gli altri.

### Contratti di uscita e integrazione

Ogni scanner espone un risultato strutturato, stabile e documentato, contenente almeno:
- scanner e versione;
- ticker/ISIN e mercato;
- direzione o stato neutrale;
- timeframe e timestamp dei dati;
- fonte, qualità e freschezza;
- evidenze e condizioni di conferma;
- trigger, invalidazione e livelli, quando calcolabili;
- score e componenti dello score, senza confonderli con probabilità statistiche;
- motivi di esclusione, conflitti e dati mancanti.

Le interfacce devono essere versionate. Una modifica incompatibile al formato di uscita richiede una nuova versione del contratto e un adattatore o una migrazione esplicita; non deve rompere silenziosamente i consumatori.

### /TOP — orchestratore adattivo, non scanner monolitico

- **/TOP deve essere progettato come orchestratore/selettore centrale** che consulta i risultati dei motori autonomi attraverso i rispettivi contratti, non come un secondo motore che duplica le loro analisi.
- Deve adeguarsi all'evoluzione dei singoli scanner: registrare quali moduli sono disponibili e le loro versioni, leggere i campi dichiarati nei contratti e gestire moduli aggiunti, aggiornati, temporaneamente indisponibili o disattivati.
- La mancanza di un modulo non deve far fallire l'intero /TOP: il report deve indicare quali scanner hanno contribuito e quali non erano disponibili, senza simulare voti o conferme.
- Applicare deduplicazione dei candidati sullo stesso strumento/direzione/timeframe, mantenendo però la provenienza di ogni evidenza. Evidenze multiple sullo stesso fenomeno non vanno contate come voti indipendenti se derivano dagli stessi dati o dalla stessa condizione tecnica.
- /TOP seleziona e approfondisce un campione contenuto di candidati; non deve interrogare nuovamente tutte le fonti per ogni scanner né rigenerare analisi già disponibili e ancora valide.
- Il ranking deve essere ricalcolato quando cambiano i contratti o le versioni degli scanner, mantenendo registrata la versione dell'orchestratore, i moduli effettivamente consultati, i risultati ricevuti, i pesi applicati e le ragioni di selezione/esclusione.
- La compatibilità con i moduli precedenti deve essere gestita da adapter espliciti e testati; vietato presumere che tutti gli scanner restituiscano sempre gli stessi campi.

### Test di accettazione architetturali

- Verificare che due o più scanner leggano la stessa osservazione comune senza duplicare download o righe di storico.
- Verificare che ogni scanner possa essere testato ed eseguito isolatamente con dati di fixture e che un suo errore non blocchi gli altri.
- Verificare versionamento dei contratti, campi mancanti, campi aggiuntivi, moduli non disponibili e adapter di compatibilità.
- Verificare che /TOP continui a funzionare quando uno scanner è assente, aggiornato o disattivato, indicando correttamente la copertura.
- Verificare deduplicazione, provenienza delle evidenze, dipendenze statistiche tra conferme e assenza di doppio conteggio.
- Verificare che /TOP riutilizzi risultati e dati comuni ancora validi e non ripeta acquisizioni o calcoli costosi senza necessità.
- Ogni nuova funzione/scanner deve essere accompagnata dal proprio spazio modulare, test indipendenti e contratto di uscita prima di essere integrata in /TOP.


## /contesto — scenario macroeconomico, rischio di contagio settoriale e integrazione con /news e /analisi (27 novembre 2026)

### Responsabilità del comando
- `/contesto` è il motore dedicato alla lettura dello scenario economico, finanziario e geopolitico generale. Non è un semplice aggregatore di titoli e non sostituisce l'analisi tecnica dei prezzi.
- Deve individuare gli eventi macro e geopolitici rilevanti, descriverne il meccanismo di trasmissione e stimare quali mercati, settori e strumenti possono essere favoriti o penalizzati.
- Aree di osservazione: energia e petrolio/gas; materie prime industriali e agricole; metalli preziosi; inflazione e tassi; banche, credito, debito e spread; valute; commercio internazionale e catene di fornitura; trasporti; industria e manifattura; tecnologia; politica fiscale e monetaria; conflitti, sanzioni e rischi geopolitici; ciclo economico e liquidità.
- Il report deve separare sempre: fatto/notizia verificata, dichiarazione ufficiale, indiscrezione non confermata, interpretazione del motore e possibile impatto. Non trasformare una correlazione o un'ipotesi in un fatto.

### Fonti Telegram e fonti di verifica
Fonti Telegram indicate dall'utente:
- Scenari Economici: https://t.me/economiciscenari
- Reuters: https://t.me/reuters0bot
- **ISPI — Istituto per gli Studi di Politica Internazionale**: sito ufficiale https://www.ispionline.it ; canale Telegram https://t.me/ispionline . Fonte di analisi e discussione su politica internazionale, crisi globali e dinamiche geopolitiche.

Regole di acquisizione:
- Verificare prima che ogni canale/gruppo sia effettivamente accessibile e che il metodo di acquisizione sia autorizzato e tecnicamente supportato. Non presumere che un bot possa leggere messaggi di un gruppo privato o contenuti non esposti pubblicamente.
- Conservare il collegamento al post originale, il canale, l'autore quando disponibile, timestamp di pubblicazione e acquisizione, lingua, testo originale e stato di verifica. Se un contenuto non è accessibile, segnalarlo come non acquisito; non ricostruirlo da titoli o anteprime incomplete.
- Usare Reuters, fonti istituzionali, banche centrali, governi, organismi internazionali, emittenti e fonti primarie per verificare gli eventi rilevanti. La fonte Telegram è un canale di scoperta/distribuzione e non rende automaticamente verificato il contenuto.
- Deduplicare le stesse notizie riprese da più canali, mantenendo tutti i riferimenti e distinguendo la fonte originaria dalle ripubblicazioni.
- Tradurre in italiano i contenuti stranieri conservando il testo originale o un riferimento verificabile; la traduzione non deve alterare cifre, date, condizioni o grado di certezza.

### Rischio di contagio e matrice delle esposizioni
- Per ogni evento rilevante descrivere la catena causale: evento iniziale → variabile economica/finanziaria interessata → settore/mercato esposto → possibile effetto su ricavi, costi, margini, domanda, finanziamento o valutazioni → strumenti potenzialmente coinvolti.
- Esempi di relazioni da verificare, non da applicare come regole automatiche:
  - Petrolio e gas: produttori e servizi energetici, raffinazione, utilities, trasporto, compagnie aeree, chimica e industrie energivore; distinguere produttori, consumatori e imprese con coperture/contratti.
  - Materie prime industriali: metalli, minerali, legname e input produttivi possono incidere su industria, costruzioni, automotive, impiantistica e beni strumentali; valutare se l'impresa è produttrice, utilizzatrice o trasformatrice.
  - Gas/elettricità: possibili effetti su utilities, acciaio, vetro, ceramica, carta, chimica e altri consumatori energivori, tenendo conto di contratti e regolazione.
  - Tassi, rendimenti e spread: banche, assicurazioni, immobiliari, utilities indebitate e società growth possono reagire in modo diverso in base a duration, struttura del debito e margini.
  - Valute, dazi e interruzioni logistiche: esportatori/importatori, trasporti, semiconduttori, automotive e catene globali di fornitura possono avere effetti asimmetrici.
- Non attribuire automaticamente un impatto positivo o negativo a un intero settore. Valutare esposizione netta, potere di trasferire i costi, coperture, geografia, mix di ricavi, scorte, contratti, leva finanziaria e sensibilità specifica dell'emittente quando i dati sono disponibili.
- Classificare il rischio di contagio per settore e, se sostenuto dai dati, per singolo emittente: direzione (positivo/negativo/misto/neutrale), intensità, orizzonte (immediato/breve/medio termine), canale di trasmissione, condizioni che rafforzano o attenuano l'effetto e livello di evidenza. Se non è possibile quantificare, usare una classe qualitativa motivata e non inventare percentuali.
- Separare shock iniziale, effetti di primo livello e propagazione indiretta. Indicare se il contagio è già osservabile nei prezzi/volumi oppure è soltanto un rischio prospettico.

### Database condiviso con /news
- `/contesto` e `/news` devono alimentare e consultare un registro comune di notizie, eventi e contesto, separato dallo storico prezzi BNP/OHLCV e separato dall'archivio dei segnali e dei retrospettivi.
- Il registro deve essere condiviso tramite interfacce documentate da `/news`, `/contesto`, `/analisi`, `/TOP` e dagli scanner pertinenti: una notizia verificata non deve essere riacquisita e reinterpretata in modo incoerente da ogni comando.
- Campi minimi: identificativo evento; categoria e sottocategoria; titolo; testo originale e sintesi italiana; fonte primaria e fonti secondarie; URL del documento/post originale; timestamp pubblicazione, evento e acquisizione; lingua; emittenti/ISIN/ticker/mercati associati; settori e materie prime coinvolti; variabili macro collegate; stato di verifica; fatto/dichiarazione/indiscrezione/interpretazione; impatto atteso e direzione; intensità e orizzonte; catena causale; livello di confidenza/evidenza; condizioni di conferma/invalidazione; versione del parser e dell'analisi.
- Conservare snapshot e aggiornamenti in modalità append-only: rettifiche, smentite, nuovi dettagli e cambi di valutazione diventano nuovi eventi/versioni collegati, senza cancellare la storia precedente. Mantenere visibile lo stato più recente come vista derivata.
- Il calendario societario e i catalyst specifici di emittente restano responsabilità primaria di `/news`; il contesto macro/geopolitico e la propagazione settoriale sono responsabilità primaria di `/contesto`. Entrambi condividono il registro e possono arricchire reciprocamente la lettura, senza sovrapporre le responsabilità.
- Un evento non verificato può essere conservato come segnalazione/indiscrezione con etichetta esplicita, ma non può essere promosso a fatto né usato come conferma certa. Una notizia scaduta o superata deve mantenere la sua storia e risultare non più corrente nella vista operativa.

### Propagazione delle evidenze verso /analisi, scanner e /TOP
- Le evidenze macro, settoriali, geopolitiche e societarie verificate devono essere disponibili direttamente a `/analisi` come livello di contesto fondamentale, oltre che agli scanner e a `/TOP`. Non limitarne il consumo al solo ranking degli scanner.
- `/analisi` deve integrare il contesto con la lettura tecnica: per ciascun titolo pertinente mostrare gli eventi/catalyst rilevanti, esposizione settoriale, direzione/intensità/orizzonte dell'impatto, catena causale, data e fonte, stato di verifica e possibili conferme o divergenze osservate sul prezzo/volume.
- Il contesto può rafforzare, indebolire o rendere più prudente uno scenario tecnico; non può inventare un ingresso, un target o una rottura di prezzo e non sostituisce chiusure, volumi, trend e livelli tecnici.
- Le conferme di mercato devono essere condivise attraverso un contratto dati comune: conferme tecniche, di volume, benchmark, settore, materia prima, tassi/spread, news/catalyst e contesto macro devono essere distinguibili per origine, timestamp, strumento, timeframe e indipendenza. `/analisi` deve poterle consumare direttamente e riportare soltanto quelle effettivamente pertinenti e verificate.
- Evitare il doppio conteggio: la stessa notizia ripubblicata da più canali o la stessa relazione macro espressa da più scanner non costituisce automaticamente più conferme indipendenti. Conservare provenienza e dipendenze tra evidenze.
- Se il contesto fondamentale contraddice il segnale tecnico, mostrare il conflitto e spiegare quale elemento prevale o perché lo scenario resta condizionale/NO TRADE. Se non esistono dati sufficienti sull'esposizione del titolo, dichiarare l'associazione come non verificata e non attribuirgli un impatto certo.
- `/TOP` può usare il contesto come filtro e fattore di ranking, mantenendolo distinto dai voti tecnici; `/LONG`, `/SHORT`, `/trend`, `/gap`, `/candles`, `/clouds` e `/bands` possono consultare le evidenze pertinenti senza duplicare il database o trasformare una notizia in segnale tecnico autonomo.

### Struttura minima del report /contesto
1. Scenario generale e regime osservato: crescita/ciclo, inflazione, tassi/liquidità, rischio geopolitico e volatilità, con data e fonti.
2. Eventi nuovi o in evoluzione, ordinati per rilevanza e freschezza.
3. Catene di contagio per materia prima/variabile e settori esposti.
4. Settori/emittenti potenzialmente favoriti, penalizzati o con impatto misto, con motivazione ed esposizione.
5. Rischi già visibili nei prezzi/volumi e rischi ancora soltanto prospettici.
6. Conferme, divergenze, condizioni di invalidazione e fonti mancanti.
7. Sintesi operativa destinata a `/analisi` e `/TOP`, con identificativi degli eventi consultabili nel registro condiviso.

### Test di accettazione obbligatori
- Verificare accesso reale a ciascun canale Telegram configurato; canale non accessibile = stato esplicito, non contenuto inventato.
- Verificare link al post originale, timestamp, deduplicazione multi-canale, traduzione italiana e conservazione del testo originale.
- Testare classificazione separata di fatti, dichiarazioni, indiscrezioni e interpretazioni; un evento non verificato non deve diventare conferma.
- Testare catene di contagio con casi positivi, negativi, misti e neutri (es. petrolio/energia/trasporti; metalli/industria; tassi/banche e società indebitate), impedendo generalizzazioni automatiche.
- Testare aggiornamenti, rettifiche, smentite, scadenza e versionamento append-only del registro condiviso con `/news`.
- Verificare che `/news` e `/contesto` condividano lo stesso evento senza duplicare record o perdere la provenienza delle fonti.
- Test end-to-end: un evento verificato e pertinente deve essere reperibile da `/analisi` e influenzarne il contesto motivazionale senza sostituire le conferme tecniche; eventi non pertinenti o non verificati non devono alterare il giudizio.
- Verificare che `/TOP` e gli scanner possano consultare le evidenze senza doppio conteggio e che un guasto al collector Telegram non blocchi il database prezzi o gli altri scanner.



## Registro informativo condiviso, RSS, lettura dei mercati e memoria per regressioni (27 novembre 2026)

### Un'unica base informativa, archivi logicamente separati
- Il registro notizie/contesto deve diventare una base informativa persistente, interrogabile e versionata, non una cache volatile del comando che ha raccolto il contenuto.
- Deve acquisire, nei limiti di accessibilità e licenza: feed RSS/Atom, fonti giornalistiche e agenzie, comunicati degli emittenti, calendari societari, banche centrali e istituzioni, canali Telegram pubblici configurati, dati/letture dei mercati e benchmark.
- Conservare separatamente il contenuto originale, la sintesi/traduzione italiana, i dati di mercato osservati e le interpretazioni generate. Non confondere mai una notizia con una quotazione o un'opinione del motore con un fatto.
- Struttura logica minima:
  1. `news_events`: notizie, comunicati, eventi societari, macro e geopolitici;
  2. `rss_items`: feed, item originali, GUID/URL, ETag/Last-Modified quando disponibili, timestamp e stato di acquisizione;
  3. `market_context_observations`: letture osservate di indici, futures, valute, tassi, spread, volatilità, materie prime, settori e breadth, con fonte, valore, unità e timestamp;
  4. `event_market_links`: collegamenti espliciti tra evento e reazione osservata del mercato, con finestra temporale e metodo;
  5. `event_instrument_exposures`: relazioni motivate tra evento, settore, emittente, ISIN/ticker e canale economico;
  6. `research_abstracts`: abstract italiani versionati, giudizi, rischi/benefici, orizzonte e fonti;
  7. `regression_datasets` e `regression_runs`: campioni point-in-time, feature, target, intervallo, versione codice/modello, metriche e risultati.
- Queste tabelle/archivi sono una specifica logica: l'implementazione può usare un database relazionale e storage documentale, ma deve garantire identificativi stabili, indici per timestamp/ISIN/ticker/fonte/categoria, query efficienti e backup.
- Il registro è condiviso da `/news`, `/contesto`, `/analisi`, `/TOP` e da tutti gli scanner pertinenti. Ogni scanner deve poter leggere le stesse evidenze tramite interfaccia/contratto versionato senza possederne copie divergenti.
- Separare l'archivio informativo dagli OHLCV/BNP e dagli archivi di segnali/retrospettivi, mantenendo collegamenti tramite ID evento, ISIN, ticker, mercato e timestamp. Nessun aggiornamento informativo deve modificare lo storico prezzi.
- Tutte le acquisizioni e le valutazioni sono append-only: correzioni, revisioni, smentite, traduzioni migliorate e nuove interpretazioni creano versioni collegate; non cancellare o riscrivere il dato originario.
- Per ogni record distinguere almeno timestamp della fonte/pubblicazione, timestamp dell'evento se noto, timestamp di acquisizione, timestamp della valutazione e intervallo di validità. Memorizzare URL originale, fonte, lingua, hash/contenuto originale quando consentito, stato HTTP/acquisizione, parser e versione.
- I feed RSS/Atom devono essere configurabili per fonte, frequenza, categoria e priorità; gestire GUID, URL canonici, redirect, duplicati, aggiornamenti, ETag/Last-Modified, errori e retry. Non dichiarare un feed attivo finché un test reale non ne prova acquisizione e persistenza.
- La lettura dei mercati deve essere una serie storica point-in-time: snapshot di benchmark, settori, futures, commodities, valute, tassi, spread, volatilità, volumi e breadth, con unità e fonte esplicite. Distinguere prezzi real-time, delayed, settlement e dati periodici; non allineare come simultanei timestamp differenti.
- Le regressioni devono usare solo informazioni disponibili alla data/ora della previsione (point-in-time), prevenire look-ahead bias e survivorship bias, conservare universo e mapping storici, separare training/validation/test nel tempo e registrare missing data, costi, slippage e corporate action quando pertinenti.
- Le regressioni non devono riscrivere né correggere retroattivamente osservazioni originali: producono dataset derivati, risultati e metriche versionati in archivi separati. Un cambiamento di modello o feature genera una nuova run riproducibile.

## Produzione storytelling video — pipeline rapida caricaturale (27 novembre 2026)

## Protocollo standard INTRO-VIDEO-DISCLAIMER (27 novembre 2026)

### Uso e durata
- Salvare il protocollo con identificativo stabile **INTRO-VIDEO-DISCLAIMER** e riutilizzarlo come apertura di routine per i video SIMULazionario, salvo diversa richiesta editoriale.
- La sequenza può coprire i primi **5–10 secondi**: logo SIMULazionario con dissolvenza elegante e breve disclaimer introduttivo.
- Il logo deve usare l'asset ufficiale, senza deformazioni o reinterpretazioni. Sfondo e trattamento coerenti con il video; preferire una composizione pulita, steampunk/caricaturale ma leggibile.
- Il disclaimer deve essere breve, ad alto contrasto, leggibile anche su smartphone e mostrato abbastanza a lungo; evitare testo minuto, blocchi legali o frasi ridondanti.
- Sequenza indicativa: logo in ingresso con fade-in -> permanenza leggibile del marchio e del disclaimer -> fade-out/transizione diretta alla prima scena narrativa. Non usare l'intro per sostituire contenuto narrativo.
- Audio facoltativo e minimale: breve accento sonoro o tema identificativo, senza coprire la lettura. Se il video è senza audio, la sequenza deve funzionare ugualmente.
- L'intro è un modulo riutilizzabile: archiviarne master, versione, durata, disclaimer approvato e parametri di dissolvenza. I video futuri devono richiamare il protocollo, non ricrearlo arbitrariamente ogni volta.

### Controlli di accettazione
- Testare logo corretto, dissolvenza visibile, testo disclaimer leggibile, durata compresa tra 5 e 10 secondi e transizione pulita alla scena successiva.
- Verificare che il disclaimer non occupi una parte sproporzionata del video e non sia duplicato nei sottotitoli.
- Salvare l'anteprima del modulo intro come asset separato; nessuna pubblicazione senza approvazione dell'utente.


## Riferimento Steampunk per INTRO-VIDEO-DISCLAIMER (27 novembre 2026)

- La locandina Steampunk già approvata dall'utente è un riferimento visivo utile e prioritario per la base dell'intro/disclaimer di /video. Riutilizzarla come asset di riferimento, preservandone l'identità e senza sostituirla con una grafica generica.
- La sequenza standard denominata `INTRO-VIDEO-DISCLAIMER` integra: logo SIMULazionario in dissolvenza, locandina Steampunk, disclaimer testuale leggibile e disclaimer pronunciato integralmente dalla voce narrante. L'intro deve coprire i primi 5–10 secondi, secondo il ritmo e la leggibilità, senza comprimere o omettere le clausole richieste.
- Direzione vocale: italiana, autorevole, profonda, composta, con dizione chiara, ritmo controllato e pause che rendano il disclaimer comprensibile anche su smartphone. Riferimento estetico: autorevolezza da narratore cinematografico; non clonare né imitare esattamente la voce identificabile di un attore/personaggio pubblico (incluso Gassmann). Usare una voce sintetica autorizzata con caratteristiche generali simili, oppure una voce registrata con consenso.
- Testo e audio devono essere sincronizzati e coerenti. I sottotitoli restano sempre leggibili e il video deve essere comprensibile anche senza audio. La musica/effetti, se presenti, restano sotto la voce e non coprono il disclaimer.
- Test di accettazione: asset Steampunk presente; logo corretto; dissolvenza fluida; testo completo e leggibile; pronuncia e intelligibilità verificate su Android; durata intro 5–10 secondi senza tagliare il contenuto; audio e sottotitoli allineati; nessuna affermazione di consulenza o promessa di rendimento.


## Disclaimer master definitivo per INTRO-VIDEO-DISCLAIMER (27 novembre 2026)

### Testo standard ricorrente
> **SIMULazionario offre contenuti informativi, non consulenza finanziaria. I mercati comportano rischi: verifica le fonti e valuta autonomamente ogni decisione.**

- Usare questo testo come versione master del disclaimer breve, in italiano, sia a schermo sia nella voce narrante. Non parafrasarlo automaticamente nei video: eventuali modifiche richiedono una nuova versione del protocollo.
- Il testo è dimensionato per l'intro breve: logo in dissolvenza, comparsa leggibile del disclaimer e transizione, con durata obiettivo 5–10 secondi. Se la dizione naturale richiede più tempo, non accelerare la voce né rendere il testo illeggibile: estendere la durata e mantenere il disclaimer completo.
- Direzione audio: voce italiana autorevole, calda e cinematografica, non imitazione/clonazione di una persona identificabile; musica molto discreta o assente sotto la voce.
- Riferimento visual: cornice finanziaria Steampunk in ottone fornita dall'utente il 27 novembre 2026. La grafica generata per l'anteprima usa questa direzione visiva; il logo ufficiale va sovrapposto in fase di compositing usando `assets/SIMULazionario_logo.svg`, senza sostituirlo con una ricostruzione generata.
- La card/anteprima statica non equivale al master video animato: il renderer dovrà realizzare fade-in/fade-out del logo, permanenza del testo, voce e sottotitoli sincronizzati.

### Accettazione della versione
- Testo identico a quello master, nessuna omissione o errore di trascrizione.
- Logo ufficiale corretto e dissolvenza effettiva; cornice Steampunk coerente con il riferimento utente.
- Testo leggibile su Android, sottotitoli sincronizzati e voce intelligibile senza fretta artificiale.
- Master separato, versionato e riutilizzato da ogni video; niente pubblicazione automatica dell'anteprima senza autorizzazione.


## Intro ricorrente dei futuri video — crawl Steampunk lento e audio sincronizzato (27 novembre 2026)

Questa sezione definisce la premessa audiovisiva standard da inserire all'inizio di tutti i futuri video SIMULazionario. È un modulo ricorrente, non una singola clip occasionale.

### Specifica definitiva del montaggio
- Scorrimento del disclaimer **molto lento**, leggibile anche su smartphone.
- Voce italiana grave, calda e solenne, con pause naturali — ispirata al tono teatrale classico, senza imitare esattamente Gassman o altre persone identificabili.
- Audio e testo sincronizzati; breve permanenza finale sulla frase conclusiva per consentirne la lettura.
- Logo SIMULazionario in dissolvenza, cornice Steampunk concordata invariata.
- Esportazione MP4 molto compressa: H.264, 720p, bitrate contenuto e audio AAC, ottimizzata per l'uso come intro ricorrente e la distribuzione su Telegram/social.
- La GIF approvata dall'utente può essere usata come sorgente visiva per l'animazione: rallentare il crawl senza cambiare identità grafica, e sincronizzare la durata con la narrazione audio. Non sostituire la cornice con un layout diverso.

### Regole di produzione e verifica
- Il disclaimer deve restare integralmente leggibile e udibile; non accelerare artificialmente la voce per rientrare in una durata arbitraria.
- Mantenere il logo ufficiale come asset originale, compositato in post-produzione; non affidarsi a loghi ricreati dal generatore.
- Verificare sincronizzazione voce/testo, leggibilità su Android, dissolvenza del logo, permanenza della frase finale, qualità audio e dimensione/compatibilità del file MP4.
- Salvare il master intro versionato e richiamarlo automaticamente nella pipeline editoriale di ogni video futuro, salvo diversa scelta esplicita dell'utente.
- La specifica documentale non certifica che il video sia già renderizzato, testato o integrato nel codice: questi stati devono essere confermati separatamente da un artefatto e da test reali.


## Asset strategico: cornice finanziaria Steampunk in ottone

- L'immagine originale fornita dall'utente il 27 novembre 2026 è un asset di brand strategico, da conservare senza alterazioni e non trattare come una semplice immagine temporanea o storyboard.
- Nome canonico: `Cornice finanziaria Steampunk in ottone.png`.
- Copia archivistica salvata nella Library ChatGPT: `/SIMULazionario/Brand assets/Cornice finanziaria Steampunk in ottone.png`.
- Destinazione canonica prevista nel repository, accanto agli asset del logo: `assets/brand/steampunk_financial_frame.png`. Il file sorgente va aggiunto come binario originale in un commit asset dedicato; non sostituirlo con una ricostruzione generata, una variante, una GIF o una composizione con testo.
- Usarla come cornice visual standard per disclaimer e premessa dei video; l'ampia area centrale chiara è riservata a testo/crawl. Conservare sempre il file originale come master e creare eventuali derivati in cartella separata.
- Stato: archivio Library confermato; destinazione repository documentata. Il binario nel repository deve essere verificato separatamente, senza dichiararlo presente finché non compare nel tree Git.


## /video — pipeline automatizzabile Android-first e strumenti gratuiti (27 novembre 2026)

### Obiettivo e vincoli di produzione
La produzione degli episodi caricaturali SIMULazionario deve poter essere gestita interamente da smartphone Android, con passaggi brevi, ripetibili e utilizzabili con interfaccia touch. La pipeline privilegia strumenti web/app gratuiti, senza abbonamenti obbligatori e senza watermark invasivi. Nessun servizio esterno è considerato gratuito, senza watermark o disponibile in modo permanente finché la singola funzione non è stata verificata al momento dell'uso: quote, crediti, limiti geografici, login, licenze e condizioni dei piani gratuiti possono cambiare.

Il flusso è modulare: ogni fase produce un file riutilizzabile e passa alla successiva solo dopo un controllo. Evitare di legare l'intera produzione a un singolo provider o a una funzione AI che potrebbe diventare a pagamento. Se un servizio esaurisce la quota gratuita o non funziona da Android, passare al fallback previsto senza perdere script, audio, immagini o progetto di montaggio.

### Pipeline standard in cinque fasi

#### 1. Dialoghi e copione
- Strumenti candidati: ChatGPT o Gemini nelle versioni/app/web gratuite disponibili.
- Generare dialoghi brevi, in italiano, strutturati come battute singole e botta-e-risposta, con indicazione esplicita di personaggio, tono, pausa, emozione e scena.
- Separare le battute in unità audio indipendenti: facilita sincronizzazione labiale, cambi di inquadratura e sostituzione di una singola battuta senza rigenerare l'intero episodio.
- Conservare sempre copione master, versione, durata stimata, personaggi, ordine delle battute e associazione battuta/clip. Ridurre dialoghi e narratore all'essenziale; la comicità deve essere sostenuta soprattutto da espressioni, gesti, ritmo e reazioni visive.
- Prima della produzione, controllare coerenza con lo storytelling approvato, nomi canonici dei personaggi e fatti finanziari citati. Nessun dato, evento o catalizzatore di mercato inventato.

#### 2. Voce sintetica e file audio
- Strumenti candidati: ElevenLabs via browser mobile e TTSMP3.com per brevi battute di fallback.
- ElevenLabs è una possibilità da provare nel piano gratuito disponibile al momento; il numero di caratteri/crediti indicato da questa proposta non è un requisito garantito e va verificato sul sito prima di pianificare una produzione.
- Generare un file audio per ciascuna battuta, con voce/personaggio coerente, pronuncia italiana, ritmo naturale e pause sufficienti. Nominare i file in modo ordinato (es. `sc01_gipo_001.mp3`).
- Verificare ascolto, pronuncia di nomi e ticker, volume, clipping e corrispondenza con il copione. Conservare testo originale e audio esportato.
- Usare esclusivamente voci e diritti consentiti dal servizio; non clonare o imitare esattamente persone identificabili. Per INTRO-VIDEO-DISCLAIMER resta valida la voce autorevole italiana già specificata, non imitativa.

#### 3. Creazione delle caricature e reference
- Strumenti candidati: Microsoft Copilot / Bing Image Creator o altri generatori con quota gratuita effettivamente disponibile.
- Prompt base suggerito: «Caricatura comica in stile cartoon 3D di [personaggio], espressione buffa, sfondo a tinta unita isolato, vista frontale».
- Generare immagini pulite e coerenti: un personaggio per immagine, volto ben visibile, mani/arti leggibili quando servono, sfondo semplice, inquadratura adatta all'animazione.
- Lo sfondo uniforme è preferito quando serve ritagliare il personaggio; per le scene complete si possono generare ambienti coerenti con la bibbia visiva steampunk.
- Le immagini approvate diventano reference canoniche versionate in `media/videos/characters/`; non sovrascrivere una reference approvata con una variante non verificata. Distinguere bozzetti, prove e asset approvati.
- Il logo ufficiale e la cornice finanziaria Steampunk sono asset originali strategici: non farli rigenerare dall'AI, non deformarli e compositarli come file originali in post-produzione.

#### 4. Animazione del volto e sincronizzazione labiale
- Strumenti candidati: SadTalker tramite Hugging Face Spaces o servizi analoghi open-source accessibili dal browser Android; in alternativa, funzione «Foto parlante»/animazione fotografica di CapCut, se disponibile gratuitamente nell'app e nella regione dell'utente.
- Procedura: caricare l'immagine approvata del personaggio, associare il file audio della singola battuta e generare la clip parlata. Verificare movimento di occhi, testa e labbra, stabilità del volto, assenza di deformazioni e sincronizzazione con l'audio.
- Hugging Face Spaces possono essere temporaneamente inattivi, avere code, limiti hardware o richiedere riavvii: non considerarli un servizio garantito. Preferire uno Space attivo e verificato; in caso di indisponibilità usare un altro modello/Space o il fallback editoriale.
- CapCut «Foto parlante» e le funzioni AI possono variare per versione, account, paese e piano: prima di inserirle nel flusso standard verificare che esportino senza pagamento e senza watermark indesiderato.
- Ogni battuta deve produrre una clip autonoma identificata; conservare audio sorgente, immagine sorgente, impostazioni essenziali e clip renderizzata.

#### 5. Montaggio, cambi di inquadratura ed esportazione
- Strumenti candidati: CapCut o VN Video Editor su Android. Verificare a ogni rilascio le condizioni gratuite, il watermark e le limitazioni di esportazione. La rimozione del logo finale è ammessa solo quando l'app la consente legittimamente con una semplice eliminazione della clip finale; non aggirare watermark o restrizioni del servizio.
- Importare le clip delle battute e montarle nell'ordine dello storyboard. Tagliare (Split) in corrispondenza delle battute e delle reazioni.
- Alternare intenzionalmente inquadrature: primo piano stretto ottenuto con pinch-to-zoom, campo medio e inquadratura originale. Usare lo zoom per enfatizzare una reazione o una punchline, non in modo casuale; evitare tagli che deformino o taglino volto, logo o elementi narrativi.
- Curare ritmo, continuità, sottotitoli brevi e leggibili, livelli audio, transizioni semplici e sincronizzazione. Musica ed effetti devono essere originali, autorizzati o con licenza compatibile; restano discreti sotto i dialoghi.
- Esportazione di riferimento: MP4 H.264, 720p, bitrate contenuto e audio AAC, ottimizzata per Android, Telegram e social. La qualità finale va verificata sul dispositivo, non dedotta dalle sole impostazioni.

### Shortcut per mini-clip
Animate Anything o strumenti web analoghi basati su AI possono essere provati come scorciatoia per generare mini-clip direttamente da immagini del rullino Android. Sono opzioni sperimentali: quote giornaliere, disponibilità, watermark, privacy dei caricamenti e condizioni d'uso devono essere verificati prima di considerarli parte della pipeline. Lo shortcut non sostituisce copione, reference canoniche, controllo della sincronizzazione, montaggio e approvazione.

### Organizzazione dei file e automatismi
- Copione e storyboard: `media/videos/storytelling/<episodio>/`.
- Reference approvate dei personaggi: `media/videos/characters/reference/` (o struttura canonica equivalente già presente).
- Asset temporanei e clip intermedie: cartella di lavorazione dell'episodio, separata dai master approvati.
- Deliverable finali, copertine, sottotitoli, script, fonti e manifest: `media/videos/episodes/<episodio>/`.
- Per ogni scena mantenere un manifest con: ID scena, personaggio, testo battuta, file audio, immagine/reference, clip animata, inquadratura, durata, stato e note di verifica.
- Automatizzare prima le operazioni deterministiche e ripetitive (nomenclatura, associazione battute/audio/immagini, ordinamento clip, sottotitoli, compositing logo/cornice, export e controlli file). Le generazioni AI restano passaggi supervisionati perché possono produrre errori visivi o di pronuncia.
- Non cancellare reference, sorgenti o master approvati per liberare spazio senza autorizzazione esplicita. Le prove scartate possono essere archiviate separatamente e non devono essere confuse con asset canonici.

### Controlli di accettazione per ogni episodio
1. Tutti i dialoghi sono in italiano, brevi, assegnati al personaggio corretto e approvati.
2. Ogni battuta ha il proprio audio verificato e la clip corrispondente; sincronizzazione labiale e continuità visiva sono controllate.
3. I personaggi rispettano le reference canoniche; logo e cornice strategica sono gli asset originali, non ricostruzioni AI.
4. Montaggio con cambi d'inquadratura intenzionali, ritmo agile, sottotitoli leggibili su Android e audio intelligibile.
5. Intro standard `INTRO-VIDEO-DISCLAIMER` presente e conforme al relativo protocollo; non sostituirla con uno shortcut.
6. Nessun watermark invasivo, paywall inatteso o asset con diritti/licenza non verificati; se il vincolo non è rispettato, il deliverable non supera il controllo.
7. MP4 riprodotto e controllato su Android; verificati durata, risoluzione, audio, dimensione e integrità del file.
8. Salvati manifest e sorgenti necessari alla riproducibilità. L'anteprima viene sottoposta all'utente; nessuna pubblicazione automatica senza approvazione.

### Stato e prudenza sui servizi esterni
Questa pipeline è una specifica operativa e una lista di strumenti candidati, non una certificazione che ogni piano gratuito, funzione, quota o assenza di watermark sia tuttora disponibile. Prima di ogni episodio verificare sul servizio effettivo: accesso da Android, quota residua, esportazione, watermark, privacy dei file caricati e diritti d'uso. Registrare nel manifest il servizio usato, data della verifica e limitazioni riscontrate. Non attivare abbonamenti o acquisti; se una funzione richiede pagamento, usare il fallback gratuito o sospendere quel singolo passaggio.
