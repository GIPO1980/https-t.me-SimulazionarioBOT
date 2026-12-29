# Architettura dati corrente — migrazione MSCYF

**Documento operativo sostitutivo** delle precedenti specifiche Olistica basate sul catalogo 214 e sulla pipeline M15. Per lo stato effettivo e la roadmap prevale [ARCHITETTURA.TXT](../ARCHITETTURA.TXT).

## 1. Fonte persistente

- Daily e 1H: `mega:MSC/MSCYF/RELEASES/DEF1d/DEF1d.sqlite`.
- M1: `mega:MSC/MSCYF/INTRADAY/M1WEEK/M1WEEK.sqlite`.
- M1WEEK è l'unico archivio operativo M1 ricorrente; non creare archivi paralleli.
- DEF1d e M1WEEK mantengono listing distinti. Non fondere ADR, venue o quotazioni diverse.
- La base canonica M1 è `M1WEEK_BARS_V2`; lo staging `NOT_CERTIFIED` resta escluso dagli scanner.

## 2. Componenti disponibili

- `mscyf_scanner_data.py`: adapter read-only per Daily, M1 canonico e staging.
- `mscyf_scanner_bridge.py`: bridge read-only per bundle e disponibilità per listing.
- I due moduli sono stati verificati in Termux ma non sono ancora integrati nel repository PR #79 o nel runtime Render.
- `online_symbol_interrogator.py` e `/online` sono presenti nel branch PR #79 come interrogazione esplicita temporanea. Non costituiscono ancora fallback automatico.
- Il runtime Render noto serve `main`; l'accesso read-only a MEGA non è ancora operativo/verificato.

## 3. Regole di risoluzione e provenienza

La risoluzione deve essere ticker → listing_id, non ticker → società. In presenza di più listing candidati, il sistema deve restituire ambiguità e chiedere/ottenere una chiave ulteriore; non deve scegliere arbitrariamente. Stato identità, disponibilità provider e disponibilità storica sono dimensioni separate. `approved=0` non deve diventare un filtro automatico che elimina dati storici.

Stati di provenienza da mantenere distinti: `CANONICAL`, `ONLINE_VALIDATED`, `DERIVED_VALIDATED`, `INCOMPLETE`, `NOT_CERTIFIED`. Dati online temporanei non vengono persistiti automaticamente e non sostituiscono le serie MEGA.

## 4. Contratto temporale

- Daily e 1H: trend e contesto storico.
- M1: lettura intraday e granularità decisionale degli scanner.
- 5m/15m: derivazioni da M1 soltanto quando richieste dalla logica dello scanner.
- 60m/4h: derivazioni da dati orari quando necessarie.
- Weekly: derivazione da Daily quando necessaria.

Usare barre chiuse, calendari e sessioni reali, timestamp UTC, OHLCV finiti/coerenti, deduplicazione per listing_id + timestamp e controlli di freschezza. Non sintetizzare barre attraverso pause o chiusure. Un intervallo senza barre non equivale automaticamente a inattività.

## 5. Scanner, MRC e grafici

Gli scanner restano motori specialistici indipendenti. La migrazione aggiorna le sorgenti dati e, dopo audit e test, le finestre/soglie/regole decisionali per usare M1 direttamente. MRC Olistica resta SHADOW-only e non altera gli output.

Ogni grafico deve usare la stessa serie/DataFrame e lo stesso timeframe dello scanner che lo genera. L'impaginazione approvata è congelata: non modificare canvas, dimensioni, proporzioni, logo, legenda, colori, font, aree di plot o disposizione. Solo dati e valori rappresentati possono cambiare.

## 6. Roadmap di accettazione

1. Collegamento read-only Render → MEGA.
2. Resolver MSCYF e fallback online automatico per ticker assenti, con ambiguità esplicita.
3. Scanner collegati a Daily/1H e M1 canonici; M1 effettivamente decisionale.
4. Grafici allineati alle serie scanner, con layout invariato.
5. Workflow e test riproducibili superati.
6. Consolidamento PR #79 su `main`, senza deploy LIVE implicito.

Le specifiche M15/214 precedenti non descrivono più il flusso operativo corrente e non devono essere usate per implementazioni nuove.
