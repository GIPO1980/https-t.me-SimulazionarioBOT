# Validazioni multi-timeframe — nota storica superata

La precedente architettura basata su eventi M15 con H1/H4/Daily/Weekly come soli timeframe di validazione non è più il flusso operativo corrente.

Il contratto MSCYF usa direttamente:
- Daily e 1H canonici da DEF1d per trend e contesto;
- M1 canonico da M1WEEK per analisi intraday e decisioni scanner;
- timeframe aggregati soltanto quando richiesti da uno specifico scanner.

Non creare nuovi snapshot M15 paralleli. Per le regole correnti consultare [ARCHITETTURA.TXT](../ARCHITETTURA.TXT).
