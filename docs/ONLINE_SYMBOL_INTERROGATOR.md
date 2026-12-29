# Interrogatore online per strumenti fuori catalogo MSCYF

`online_symbol_interrogator.py` espone `interrogate_online(symbol, intervals)`. Il comando Telegram `/online TICKER [1d,1h,1m]` rende disponibile questa interrogazione su richiesta per i ticker che l'operatore ha già verificato come assenti dal catalogo MSCYF/MEGA.
Usa esclusivamente `market_data_hub.history`, quindi il provider già presente
nel progetto (Yahoo Finance tramite yfinance), senza introdurre dipendenze o
provider aggiuntivi.

Contratto:
- il chiamante deve aver prima verificato che il listing non sia disponibile
  nelle tabelle canoniche MSCYF;
- ticker/provider symbol non equivale a identità verificata: ISIN, MIC, mercato,
  valuta e strumento restano NOT_VERIFIED;
- M1 è limitato a 7 giorni secondo il limite del provider già configurato;
- 5m/15m a 60 giorni; 1h a 2 anni; Daily a 2 anni; Weekly a 5 anni;
- sono restituite solo barre chiuse, con timestamp UTC, OHLCV validato e
  deduplicazione esplicita dei timestamp;
- nessuna barra viene sintetizzata attraverso pause o chiusure di mercato;
- risultati e cache sono esclusivamente in memoria; nessuna scrittura su MEGA,
  SQLite o archivi permanenti;
- assenza di dati, errore provider e simbolo non risolto restano stati distinti.

Questo modulo è il componente di interrogazione online, non sostituisce ancora
il resolver ticker/listing MSCYF né il collegamento runtime read-only a MEGA.


## Limite d'integrazione runtime

Il comando `/online` è un'interrogazione esplicita, non un fallback automatico del resolver MSCYF: il runtime Render deve prima poter leggere DEF1d/M1WEEK e il bridge deve poter risolvere in modo non ambiguo ticker → listing_id. Finché questo accesso read-only non è configurato e verificato, il bot non può dichiarare automaticamente che un ticker sia fuori dalle tabelle MEGA. Non viene quindi simulata una verifica di assenza.
