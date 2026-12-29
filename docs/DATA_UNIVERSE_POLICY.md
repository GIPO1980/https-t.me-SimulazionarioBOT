# Direttiva permanente — universo dati SIMULazionario

**Decorrenza:** 30 novembre 2026
**Priorità:** normativa di progetto per le successive modifiche al catalogo e al motore dati.

## 1. Universo di analisi

1. **PREMIUM è il primo universo storico.** Mantenere tutti i sottostanti PREMIUM già censiti, senza riduzioni arbitrarie. Recuperare tutte le evoluzioni storiche realmente disponibili e continuare la raccolta per ogni strumento.
2. **Estensione Italia completa.** Aggiungere tutti gli strumenti negoziati in Italia rinvenibili nel catalogo ufficiale Borsa Italiana, non soltanto FTSE MIB e FTSE Italia Mid Cap. Verificare identità, stato dello strumento, ISIN, ticker e mercato/MIC.
3. **Deduplicazione per identità.** Usare ISIN come chiave primaria; in assenza, identificativo ufficiale, MIC e ticker canonico. Un sottostante già presente in PREMIUM e nel catalogo italiano è una sola entità e una sola serie storica, con più etichette di appartenenza.
4. Conservare gli altri universi già necessari ai bot, agli scanner e ai sottostanti PREMIUM. Questa direttiva non autorizza a rimuovere funzionalità esistenti.

## 2. Storico e qualità

- Timeframe obiettivo: 1m, 5m, 15m, 1h, 4h, Daily e Weekly, dove realmente disponibili.
- Importare la profondità storica effettivamente recuperabile; registrare prima data disponibile, copertura e lacune per singolo strumento/timeframe.
- Conservare OHLCV, timestamp della barra, timestamp di acquisizione, timezone, provider effettivo, mercato, intervallo nativo/derivato e qualità.
- Archivi append-only: non sovrascrivere, troncare, inventare, interpolare o cancellare osservazioni storiche.
- Non dichiarare una copertura senza un controllo per singolo ticker e timeframe.

## 3. Provider

- Per strumenti negoziati in Italia, Borsa Italiana/Euronext è la fonte primaria di riferimento.
- Distinguere sempre sede di negoziazione e provenienza effettiva del prezzo. Un dato Yahoo/Stooq non può essere etichettato come dato Borsa.
- Un solo provider primario per ciascuna serie mercato/timeframe. Un secondo provider è ammesso solo per un gap o caso limite documentato, come fallback esplicito o controllo indipendente; non deve generare una seconda serie duplicata.
- Attivare feed ufficiali e redistribuzione solo dopo verifica di accesso, copertura, licenza, conservazione e diritti d'uso Telegram.
- Mantenere i ledger storici esistenti finché una riconciliazione riga-per-riga non prova che ogni osservazione è già conservata altrove.

## 4. Componenti da preservare

Restano invariati bot Telegram, comandi, scanner, logiche operative, motore di analisi, personaggi, animazioni, asset e impostazione grafica corrente. Le modifiche al motore dati non devono introdurre regressioni su tali componenti.

## 5. Sospensione e pulizia

- Sospendere workflow sperimentali o acquisizioni accessorie ridondanti che non alimentano direttamente il patrimonio PREMIUM/Italia.
- Conservare scanner e collector necessari alla continuità del servizio.
- Eliminare copie temporanee, artifact di CI e cache obsolete prima di considerare eliminabile qualsiasi dato di mercato.
- Non caricare come artifact copie di archivi già versionati nel repository. ZIP, workbook e contact sheet temporanei devono avere retention minima compatibile con la revisione.
- Nessuna pulizia può cancellare dati PREMIUM, YEAR_ZERO o altre osservazioni uniche.

## 6. Stato operativo

Al momento dell'introduzione della direttiva il collector intraday esistente usa Yahoo Finance anche per ticker italiani `.MI`; l'integrazione di un feed azionario intraday ufficiale Borsa Italiana per l'intero listino non è ancora implementata. La priorità Borsa è quindi un requisito architetturale da completare, non una dichiarazione di copertura già raggiunta.
