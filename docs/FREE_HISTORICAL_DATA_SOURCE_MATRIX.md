# Matrice fonti gratuite — storico e timeframe

**Data verifica:** 30 novembre 2026
**Ambito:** ricerca tecnica per il catalogo SIMULazionario, con priorità ai 63 sottostanti PREMIUM.
**Principio:** sono accettabili dati gratuiti anche ritardati di ore o giorni per ricostruire lo storico; il ritardo deve essere dichiarato. Gratuità tecnica non equivale automaticamente a licenza d'uso per un servizio distribuito.

## 1. Risultato della ricognizione

| Fonte | Dati / timeframe documentati | Limiti e costo | Decisione SIMULazionario |
|---|---|---|---|
| Yahoo Finance tramite yfinance | 1m, 2m, 5m, 15m, 30m, 60m/1h; daily, weekly e superiori | Intraday limitato: documentazione yfinance indica finestra massima 60 giorni; 1h arriva a circa 730 giorni secondo le API/implementazioni consultate. Il collector attuale chiede solo 5 giorni a 5m. | Fonte gratuita già presente, utilizzabile come candidato tecnico; fare backfill a finestre compatibili, registrare limiti e natura non ufficiale. Non chiamare 1m/5m storico pluriennale. |
| Stooq | Storico daily; esistono download storici e accesso automatizzato con chiave secondo il codice già presente nel progetto | Il collector attuale usa solo fallback 1d per materie prime. Accesso automatizzato e diritti per uso in un bot distribuito non sono ancora qualificati. | Candidato per backfill daily dopo test endpoint, simbolo per simbolo e verifica dei termini. Nessuna abilitazione generalizzata prima del gate. |
| Alpha Vantage | Daily, weekly e monthly; intraday 1m/5m/15m/30m/60m disponibile nell'API | Il supporto ufficiale dichiara 25 richieste/giorno gratuite; l'endpoint intraday storico è indicato come premium. | Non usare come fonte intraday gratuita. Valutabile solo per piccoli controlli daily/weekly e nel rispetto dei limiti. |
| EODHD | Documenta 1m USA dal 2004, 5m/1h dal 2020 e 5m/1h su altri mercati dal 2020; dati intraday ritardati e finalizzati circa 2–3 ore dopo la chiusura | La documentazione tecnica descrive il dataset, ma la disponibilità intraday nel piano gratuito non è confermata; la ricognizione dei piani gratuiti indica che intraday non è incluso. | Non classificare come gratuito. Escludere dalla raccolta automatica finché il piano effettivamente disponibile non dimostra accesso gratuito. |
| Dati pubblici di borsa / siti web | Possibili serie EOD, comunicati e documenti ufficiali | Formati, frequenza, accesso automatizzato e diritti variano per mercato e sito. | Preferire per verifiche puntuali e documentazione; non fare scraping indiscriminato né presumere che una pagina pubblica autorizzi un feed. |

## 2. Timeframe: come costruirli senza inventare dati

| Timeframe richiesto | Fonte ammessa | Regola |
|---|---|---|
| 1m | Solo barre 1m native | Nessuna ricostruzione da 5m. La disponibilità gratuita è corta e va misurata per ticker. |
| 5m | Barre 5m native; in alternativa aggregazione da 1m completo | Conservare la provenienza e la base. |
| 15m | Barre native o 3 barre 5m complete | Se manca una componente, non creare la barra. |
| 1h | Barre native o 12 barre 5m complete / 4 barre 15m complete | Sessioni, fuso orario e orari di mercato corretti. |
| 4h | Barre native o 4 barre 1h complete | Non attraversare chiusure, pause o sessioni senza una regola di calendario esplicita. |
| Daily | Barre daily native; in alternativa aggregazione da intraday completo per la sessione | Distinguere close ufficiale, close del provider e barra aggregata. |
| Weekly | Barre weekly native o aggregazione da daily | Settimana di mercato, festività e sessione finale correttamente trattate. |

Le barre derivate non costituiscono una nuova osservazione indipendente. Il registro deve riportare `native` oppure `aggregated_from:<timeframe>`.

## 3. Piano operativo gratuito

1. **Backfill daily/weekly:** valutare Yahoo e Stooq per ciascun ticker del catalogo, salvando solo dati validi, con intervallo di date realmente restituito e provider esplicito.
2. **Backfill 1h:** interrogare Yahoo in finestre non superiori al limite documentato, per tutti i ticker che restituiscono OHLCV coerenti.
3. **Intraday 5m/15m:** recuperare la massima finestra gratuita realmente disponibile; per Yahoo non oltre la finestra consentita dall'API. Il collector deve poi proseguire con acquisizioni incrementali.
4. **1m:** trattare come copertura breve e separata; nessun requisito di profondità pluriennale se le fonti gratuite non la forniscono.
5. **4h:** derivare soltanto da quattro barre 1h complete e coerenti con il calendario del mercato.
6. **Gap repair:** tentare il recupero solo da una fonte che abbia realmente il periodo mancante; registrare il cambio di provider. Non unire fonti come se fossero una serie omogenea.
7. **Priorità:** prima i 63 sottostanti PREMIUM; poi il resto del catalogo, senza rimuovere o cambiare il perimetro PREMIUM.

## 4. Gate prima dell'attivazione

Per ogni provider e mercato verificare:
- accesso gratuito effettivo senza prova temporanea o piano premium;
- termini che consentano raccolta automatizzata, conservazione e uso previsto dal bot;
- ticker mapping e copertura del singolo strumento;
- timeframe, profondità storica e ritardo realmente restituiti;
- rate limit e comportamento in caso di blocco;
- split, dividendi, cambi ticker e corporate actions;
- test OHLCV, timestamp, timezone, sessioni, duplicati e gap.

Se una condizione non è dimostrata, il provider rimane `CANDIDATE_NOT_ENABLED`. Non inserire token o credenziali nel repository; usare GitHub Actions Secrets.

## 5. Riferimenti consultati

- yfinance PriceHistory: https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html
- yfinance history implementation: https://github.com/ranaroussi/yfinance/blob/main/yfinance/scrapers/history.py
- Alpha Vantage support: https://www.alphavantage.co/support/
- Alpha Vantage API documentation: https://www.alphavantage.co/documentation/
- EODHD intraday API: https://eodhd.com/financial-apis/intraday-historical-data-api

I limiti e i piani possono cambiare. La matrice è una fotografia tecnica datata, non una garanzia contrattuale del provider.
