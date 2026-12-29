# Materie Prime PREMIUM — policy dati e autorizzazione raccolta

**Stato: BLOCCATO — raccolta prezzi disabilitata fino a verifica documentale KID → sottostante → future.**
**Ultimo riesame fonti:** 2026-11-29
**Ambito:** certificati FinecoBank PREMIUM su Natural Gas, Gold, Crude Oil e Silver.

## 1. Regola inderogabile

Non acquisire, memorizzare, elaborare o mostrare come prezzo operativo PREMIUM alcuna quotazione finché il collegamento del singolo certificato al contratto/indice sottostante non è stato verificato documentalmente.

La corrispondenza del nome commerciale non è una prova. I codici future indicati sotto sono candidati di ricerca, non mapping approvati.

Se un controllo manca, fallisce o è ambiguo:
- stato dello strumento = `BLOCKED`;
- raccolta prezzi = disabilitata;
- prezzo = `n/d`, mai zero, mai stimato e mai sostituito con un altro sottostante;
- il report spiega quale documento o controllo manca.

Il blocco vale anche per fallback, cache, job schedulati, scanner, grafici, report, backfill e importazioni manuali.

## 2. Universo da verificare

| Prodotto | Future candidato (NON APPROVATO) | Mercato |
|---|---|---|
| Natural Gas | Henry Hub Natural Gas `NG` | NYMEX/CME |
| Gold | Gold `GC` | COMEX/CME |
| Crude Oil | WTI Light Sweet Crude Oil `CL` | NYMEX/CME |
| Silver | Silver `SI` | COMEX/CME |

Un KID può riferirsi a un indice, a un future specifico, a un indice proprietario o a una strategia di rolling. Non dedurre il future direttamente dal nome del prodotto.

## 3. Evidenze obbligatorie per ogni certificato

Prima dell'approvazione archiviare e controllare:
1. ISIN, emittente, denominazione e mercato di negoziazione del certificato.
2. KID ufficiale vigente e data/versione.
3. Condizioni definitive/prospetto applicabile.
4. Denominazione legale e identificativo esatto del sottostante.
5. Se il sottostante è un indice: metodologia, provider, formula, currency, fixing e regole di roll.
6. Se il sottostante è un future: exchange, root symbol, contratto/scadenza o regola di selezione, valuta, unità, moltiplicatore e calendario.
7. Regole di rettifica, leva, reset giornaliero e orari di valorizzazione rilevanti per il certificato.
8. Fonte di mercato scelta, timestamp, ritardo, condizioni di accesso e diritti d'uso.
9. Evidenza verificabile, URL ufficiale, data di consultazione e revisore.

Il mapping viene approvato per singolo ISIN, non per categoria generica.

## 4. Registro fonti gratuite — ruoli e limiti

### A. CME Group — riferimento ufficiale per identificazione e consultazione
- Usare la documentazione di prodotto e le specifiche contrattuali per identificare mercato, simboli, scadenze, unità e calendario.
- Le delayed quotes pubbliche sono ritardate almeno 10 minuti.
- La pagina CME avverte che i dati del sito sono solo di riferimento e non devono essere usati per validare o integrare il feed real-time CME MDP.
- Non trattare la pagina web come API gratuita o come autorizzazione a estrarre, redistribuire, creare feed sintetici o derivati.
- Prima di qualsiasi uso automatico/quantitativo o visualizzazione a terzi, verificare licenza e diritti applicabili. In assenza di autorizzazione: solo consultazione manuale consentita dai termini.

Riferimenti:
- https://www.cmegroup.com/market-data/browse-data/delayed-quotes.html
- https://www.cmegroup.com/trading/about-quotes.html
- https://www.cmegroup.com/market-data/files/information-license-agreement-june-2026.pdf

### B. EIA Open Data — fonte primaria gratuita per fondamentali energia
- API ufficiale gratuita con registrazione e rispetto dei termini EIA.
- Utilizzabile per serie ufficiali di prezzi spot/futures energia, scorte, produzione e contesto petrolio/gas, secondo frequenza e disponibilità della singola serie.
- Non sostituisce un feed intraday continuo del contratto future né certifica da sola il mapping KID.
- Conservare serie ID, unità, frequenza, data di pubblicazione e timestamp.

Riferimento: https://www.eia.gov/opendata/

### C. Alpha Vantage — fonte complementare, non futures universali
- La documentazione offre serie Natural Gas Henry Hub spot con frequenze daily/weekly/monthly, derivate da EIA/FRED; non sono quotazioni del future NYMEX NG.
- La disponibilità gratuita è soggetta ai limiti del piano e ai termini correnti; verificare i limiti prima di pianificare polling.
- Non usare il dato spot come sostituto del future.

Riferimenti:
- https://www.alphavantage.co/documentation/
- https://www.alphavantage.co/support/

### D. Stooq — candidato da qualificare, non approvato
- Valutare solo dopo test documentati di copertura, simboli, continuità, timestamp, unità, qualità dello storico, limiti di richiesta e termini d'uso.
- Nessun ticker o endpoint si considera valido per default.
- Fino al completamento della qualifica non può alimentare dati PREMIUM operativi.

Riferimento: https://stooq.com/

### E. Yahoo Finance / yfinance — solo confronto esplorativo
- Fonte non ufficiale, best-effort e soggetta a limitazioni, cambiamenti e condizioni d'uso.
- Non è fonte primaria né garanzia di continuità, accuratezza o licenza per redistribuzione.
- Nessun fallback silenzioso verso Yahoo/yfinance per superare un blocco PREMIUM.

## 5. Priorità operativa delle fonti

1. KID, condizioni definitive e documentazione ufficiale: verità sul sottostante del certificato.
2. Specifiche exchange/contratto: verità su simbolo, scadenza, unità e calendario.
3. Provider di mercato con diritti d'uso verificati: eventuale prezzo operativo.
4. EIA: verifica/contesto ufficiale energia e fondamentali, non feed intraday universale.
5. Alpha Vantage: confronto spot/storico dove la serie è adatta.
6. Stooq: solo dopo qualifica tecnica e legale.
7. Yahoo/yfinance: diagnostica esplorativa, mai sostituto automatico.

Non confrontare direttamente spot, future, indice e certificato come se fossero lo stesso prezzo. Registrare sempre tipo di strumento e unità.

## 6. Gate di attivazione per ISIN

La raccolta può essere attivata solo se TUTTI i controlli seguenti sono veri:
- [ ] KID ufficiale acquisito e versione verificata.
- [ ] Condizioni definitive/prospetto coerenti.
- [ ] Sottostante identificato senza ambiguità.
- [ ] Mapping indice → future verificato, se applicabile.
- [ ] Contratto/scadenza e regola di roll definiti.
- [ ] Valuta, unità, moltiplicatore, calendario e timestamp definiti.
- [ ] Fonte dati qualificata tecnicamente.
- [ ] Termini/licenza compatibili con acquisizione, elaborazione, conservazione e visualizzazione previste.
- [ ] Test di qualità e confronto completati.
- [ ] Approvazione registrata per lo specifico ISIN.

Qualunque casella non verificata mantiene lo stato BLOCKED.

## 7. Contratto dati minimo

Ogni osservazione, quando autorizzata, deve includere:
- `isin`, `instrument_name`, `underlying_name`, `underlying_type`;
- `exchange`, `contract_symbol`, `contract_month`, `roll_rule`;
- `price_type` (spot/future/index/certificate), `price`, `currency`, `unit`;
- `source`, `source_series_id`, `observed_at`, `published_at`, `timezone`;
- `delay_minutes`, `quality_status`, `mapping_version`, `evidence_reference`.

Storico append-only: non sovrascrivere osservazioni originali. Correzioni e rollover producono nuove registrazioni con provenienza.

## 8. Divieti di sicurezza

- Vietato attivare raccolta o job PREMIUM finché il gate non è superato.
- Vietato usare prezzi di un altro asset come fallback.
- Vietato inventare, interpolare o convertire un prezzo mancante in un dato osservato.
- Vietato chiamare spot un future o viceversa.
- Vietato assumere che una pagina pubblica gratuita autorizzi scraping, uso automatico o redistribuzione.
- Vietato usare dati CME in un feed sintetico o prodotto derivato senza licenza specifica.
- Vietato dichiarare un test superato se non è stato realmente eseguito.

## 9. Stato iniziale deliberato

Al 2026-11-29, in assenza dei KID e delle condizioni definitive specifiche degli ISIN PREMIUM nel repository:
- Natural Gas: BLOCKED — KID/mapping da verificare.
- Gold: BLOCKED — KID/mapping da verificare.
- Crude Oil: BLOCKED — KID/mapping da verificare.
- Silver: BLOCKED — KID/mapping da verificare.

Questa policy documenta la regola e le fonti candidate. Non attiva un provider e non autorizza raccolta prezzi.
