# MRC Olistica — stato e confini d'integrazione

**Modalità:** SHADOW-only.
**Sede di sviluppo:** PR #79, branch `feature/mrc-shadow-scanner-outcomes-20261212`.
**Architettura dati:** MSCYF → MATH8 → Tensor Engine → WAE → MRC Core.

## Stato

MRC Olistica è un livello evolutivo separato dagli scanner specialistici. Non deve interrogare autonomamente provider, modificare segnali, formule, filtri, ranking o report, né diventare un requisito bloccante per le risposte Telegram.

L'integrazione completa con le serie MSCYF non è ancora operativa: il collegamento Render → MEGA, il resolver e l'allineamento degli scanner ai dati canonici sono gate precedenti.

## Contratto dati

MRC può consumare soltanto dati con identità listing, timeframe, timestamp, provenienza e qualità espliciti. Le barre canoniche e quelle online/derivate devono restare distinguibili. Staging NOT_CERTIFIED, dati incompleti, ambigui o non verificati non possono essere trattati come osservazioni certificate.

Ogni elaborazione deve essere point-in-time e riproducibile; nessuna feature futura può contaminare la conoscibilità originaria. Gli outcome devono essere maturi e associati a policy/versioni congelate.

## Relazione con gli altri livelli

1. MEGA conserva lo storico persistente.
2. MSCYF fornisce identità, serie Daily/1H e M1 canoniche.
3. MATH8 applica trasformazioni e apprendimento matematico separato dai dati grezzi.
4. Tensor Engine organizza serie/feature e maschere di validità.
5. WAE descrive e valuta le evidenze.
6. MRC Core correla e apprende in modalità SHADOW.

Le serie OHLCV originali non vengono modificate. M1 OHLCV non viene interpretato come tick o order flow.

## Roadmap

1. Rendere operativo l'accesso read-only Render → MEGA.
2. Integrare il resolver MSCYF e il fallback online automatico per ticker fuori catalogo.
3. Collegare gli scanner a Daily/1H e M1 canonici, con M1 effettivamente decisionale.
4. Allineare i grafici alle stesse serie degli scanner, senza cambiare l'impaginazione concordata.
5. Risolvere workflow e test.
6. Consolidare PR #79 su main dopo verifiche positive.

MRC resta SHADOW durante e dopo questi passaggi, finché una validazione separata non autorizzi una diversa modalità. Nessun deploy LIVE è implicito.
