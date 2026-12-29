# Regola canonica — ciclo di vita delle quattro materie prime

## Identità stabili

Le quattro identità permanenti del catalogo sono:

- `natural_gas` — Natural Gas
- `gold` — Gold
- `crude_oil` — Crude Oil
- `silver` — Silver

Queste chiavi identificano la materia prima, non un certificato, un ISIN o un contratto future.

## Identificativi versionati

ISIN, KID, final terms, sottostante documentale, indice/benchmark, future, mese del contratto e regola di rollover appartengono alla **versione del prodotto**. Possono cambiare alla scadenza, alla sostituzione del certificato o in seguito a una modifica dei documenti.

È vietato assumere che:
- il prossimo prodotto mantenga l'ISIN precedente;
- il nuovo ISIN mantenga lo stesso sottostante;
- il nuovo prodotto utilizzi lo stesso future o lo stesso mese contrattuale;
- un ticker future (per esempio NG, GC, CL o SI) identifichi da solo il contratto effettivo;
- la vecchia mappatura possa essere copiata automaticamente sulla nuova versione.

## Procedura obbligatoria per ogni nuova versione

1. Rilevare la sostituzione o la variazione documentale.
2. Acquisire il KID ufficiale aggiornato per il nuovo ISIN e conservarne URL, data di verifica e SHA-256.
3. Acquisire final terms/prospetto e fonte ufficiale del mercato di negoziazione.
4. Ricostruire da zero la catena: materia prima → ISIN → sottostante effettivo → indice/benchmark → future esatto → mercato/contratto → rollover.
5. Registrare valuta, unità, moltiplicatore e date di validità.
6. Confrontare KID, final terms e fonte del mercato; ogni divergenza blocca la versione.
7. Conservare la versione precedente come storica, chiudendone la validità senza cancellarla o sovrascriverla.
8. Attivare la nuova versione soltanto dopo approvazione esplicita di tutti i controlli documentali e dei diritti d'uso dei dati.

Una nuova versione parte sempre da `PENDING_VERIFICATION`. Nessun cambio di ISIN, sottostante, future o rollover viene adottato automaticamente.

## Stati

- `DA_VERIFICARE` / `PENDING_VERIFICATION`: nuova versione non ancora verificata.
- `VERIFICATO/ATTIVO`: catena documentale e diritti d'uso approvati.
- `IN_SCADENZA`: richiede revisione prima della fine della validità.
- `SOSTITUITO`: versione storica chiusa, sostituita da una nuova versione verificata.
- `SCADUTO`: data di validità o ultima negoziazione superata.
- `SOSPESO` / `BLOCKED`: divergenza, documento mancante, fonte non disponibile o diritti d'uso non approvati.

## Separazione dei prezzi

Il prezzo del certificato, il prezzo del future e il prezzo spot sono serie differenti. Devono avere identificativi, fonte, valuta, unità, timestamp e orizzonte propri. Nessuna serie può essere usata come sostituto silenzioso di un'altra.

## Regola fail-closed

La presenza della materia prima nel catalogo non autorizza la raccolta. Se il KID corrente, l'ISIN, il sottostante o il contratto non sono verificati, la raccolta per quella versione resta bloccata. Non si inventano prezzi, ticker, ISIN, date o rollover.

## Stato dell'implementazione

La policy versionata è registrata in `config/commodities_premium.yaml`. L'audit KID esistente resta solo probatorio e mantiene `collection_enabled: false`; questa modifica non abilita la raccolta e non promuove i future candidati ad associazioni approvate. L'integrazione di uno storico versioni operativo e la relativa migrazione restano attività successive, da sottoporre a test prima di qualsiasi attivazione.
