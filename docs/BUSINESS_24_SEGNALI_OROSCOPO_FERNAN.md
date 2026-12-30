# BUSINESS — Specifica ufficiale dei 24 segnali e dell'oroscopo tecnico di Fernan Dalio

**Repository:** GIPO1980/https-t.me-SimulazionarioBOT  
**Branch:** BUSINESS  
**Data di fissaggio:** 30 dicembre 2026  
**Stato:** requisiti e criteri approvati; integrazione nel generatore PDF locale ancora da collaudare.

## 1. Scopo

I 24 segnali tecnici costituiscono il quadro di evidenze per valutare il titolo e selezionare, quando le evidenze lo consentono, una delle 12 configurazioni zodiacali di Fernan Dalio. Non sono 24 voti indipendenti e non vanno sommati meccanicamente.

L'analisi deve privilegiare le informazioni più recenti, distinguere condizioni confermate da condizioni in attesa, evitare il doppio conteggio di segnali correlati e usare i volumi come conferma della qualità del movimento, non come voto direzionale autonomo.

## 2. Elenco canonico dei 24 segnali

### A. Prezzo e struttura recente
1. Ultima quotazione
2. Variazione recente
3. Massimi recenti
4. Minimi recenti

### B. Medie mobili
5. EMA 3/7
6. EMA 20
7. EMA 50
8. EMA 200
9. Distanza prezzo-EMA
10. Pendenza EMA

### C. Momentum
11. MACD
12. Istogramma MACD
13. RSI
14. Divergenza RSI

### D. Volumi
15. Volume recente
16. Volume relativo
17. OBV
18. VWAP

### E. Livelli e configurazioni
19. Supporti
20. Resistenze
21. Trend line
22. Gap
23. Opening Range

### F. Volatilità
24. ATR e volatilità

L'ordine sopra è quello canonico. ATR e volatilità occupano il punto 24 e chiudono l'elenco.

## 3. Ponderazione temporale

Per ogni evidenza associata a una candela M15 chiusa, il peso temporale decade del 4% per ogni intervallo M15 chiuso trascorso rispetto alla candela più recente:

`peso(n) = 0,96^n`

dove `n` è il numero di intervalli M15 chiusi trascorsi. Il peso è espresso come frazione del peso massimo:

| Intervalli M15 trascorsi | Peso |
|---:|---:|
| 0 | 100,00% |
| 1 | 96,00% |
| 2 | 92,16% |
| 5 | 81,54% |
| 10 | 66,48% |
| 20 | 44,21% |

Usare barre M15 chiuse; non attribuire a una barra ancora aperta la stessa affidabilità di una chiusura confermata. Il decadimento temporale non sostituisce la valutazione della qualità e dell'indipendenza dell'evidenza.

## 4. Regole di interpretazione obbligatorie

- **Recenza:** dare priorità alla quotazione recente, alla struttura dei massimi/minimi e al quadro EMA aggiornato.
- **Conferma volumetrica:** volumi, volume relativo, OBV e VWAP aiutano a valutare partecipazione e qualità del movimento; non costituiscono da soli una direzione bullish o bearish.
- **Correlazione:** non contare più volte la stessa informazione. Esempio: EMA 3/7, distanza prezzo-EMA e pendenza EMA possono descrivere aspetti correlati della stessa struttura.
- **Stato del segnale:** classificare ogni evidenza come confermata, in formazione/in attesa, neutrale oppure invalidata, indicando la base osservabile.
- **Prezzo e chiusure:** distinguere contatto intrabar, superamento momentaneo e chiusura M15 effettiva oltre il livello.
- **Livelli:** un semplice avvicinamento non rende un supporto o una resistenza confermati.
- **ATR:** misura l'ampiezza/volatilità; non assegna da solo una direzione.
- **Evidenze insufficienti o conflittuali:** non forzare l'assegnazione di un segno zodiacale. Dichiarare che la classificazione non è determinabile con sufficiente evidenza.
- **Nessuna soglia arbitraria:** non introdurre percentuali di consenso, soglie di punteggio o pesi direzionali non approvati. Eventuali soglie future richiedono definizione e collaudo separati.

## 5. Le 12 configurazioni zodiacali

| N. | Segno | Configurazione tecnica |
|---:|---|---|
| 1 | Ariete | Rottura rialzista confermata |
| 2 | Toro | Rottura ribassista confermata |
| 3 | Gemelli | Ritracciamento rialzista |
| 4 | Cancro | Ritracciamento ribassista |
| 5 | Leone | Inversione rialzista |
| 6 | Vergine | Inversione ribassista |
| 7 | Bilancia | Accelerazione del trend |
| 8 | Scorpione | Esaurimento del trend |
| 9 | Sagittario | Compressione in preparazione di una rottura |
| 10 | Capricorno | Falsa rottura |
| 11 | Acquario | Consolidamento laterale |
| 12 | Pesci | Divergenza prezzo-indicatori |

Una condizione «in attesa» non equivale automaticamente a consolidamento laterale (Acquario). Un breakout non confermato resta un setup in attesa e non va trasformato in una rottura confermata.

## 6. Collegamento alle 12 pose originali

Il numero della posa è inverso rispetto al numero della configurazione:

`numero_posa = 13 - numero_configurazione`

Quindi: configurazione 1 → posa 12; 2 → 11; 3 → 10; …; 12 → 1.

Usare esclusivamente le 12 pose originali di Fernan Dalio già presenti nel progetto. Non sostituirle con un'immagine master generica o con pose ricreate.

## 7. Vincoli per il PDF BUSINESS

- Conservare integralmente le 15 pagine originali, senza alterarne testi, grafici, calcoli o impaginazione.
- Aggiungere in coda due pagine indipendenti:
  1. pagina introduttiva dell'oroscopo con scenografia, disclaimer e tabella delle 12 configurazioni;
  2. pagina conclusiva con posa originale selezionata, segno/configurazione, motivazione tecnica fondata sulle evidenze effettive e battuta ironica di Fernan.
- La selezione del segno deve derivare dalla valutazione dei 24 segnali sul titolo effettivamente analizzato; non da ricerca di parole nel testo e non da una regola automatica «in attesa = Acquario».
- Se le evidenze non bastano, la pagina finale deve dichiarare che il segno non è determinabile; non inventare una classificazione.
- Generare prima un PDF di prova separato da 17 pagine. Non sovrascrivere l'originale.
- Verificare numero di pagine, integrità delle prime 15, presenza delle due pagine aggiunte, posa selezionata e leggibilità prima di considerare conclusa l'integrazione.

## 8. Stato di implementazione

Questa specifica fissa i requisiti e i criteri di BUSINESS. Non certifica che la ponderazione sia già implementata nel codice, né che le due pagine siano già state integrate nel generatore PDF. Il lavoro locale deve essere eseguito sui sorgenti effettivi, con backup, SHA-256, compilazione/test e PDF di prova verificato.

**Divieto di regressione:** non avviare renderer/video, bot, webhook, deploy o autodeploy come parte di questa attività.

## 9. Impaginazione dinamica e collaudo /cerca

Il numero complessivo di pagine del PDF BUSINESS non è fisso. Le 15 pagine tecniche originali devono restare inalterate; le sezioni FERNAN si aggiungono in coda e possono occupare una o più pagine ciascuna in funzione di testo, tabelle, immagini e spazio residuo. Il layout deve usare flusso e interruzioni pagina controllate, mai coordinate fisse che possano tagliare contenuti.

La prova conclusiva deve essere eseguita tramite `/cerca` su più simboli:
- caso con configurazione tecnica sufficientemente supportata;
- caso con evidenze conflittuali o insufficienti;
- caso con contenuti narrativi lunghi che provochino paginazione aggiuntiva.

Per ogni prova verificare numero pagine effettivo, apertura PDF, prime 15 pagine preservate, sezioni FERNAN complete, asset posa originale, leggibilità, coerenza ticker/timeframe e assenza di nuove acquisizioni RDX. Non dichiarare concluso il collaudo sulla sola base della compilazione dei moduli.
