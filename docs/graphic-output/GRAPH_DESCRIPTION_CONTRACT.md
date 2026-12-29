# Contratto dati della descrizione operativa per ticker

Ogni scanner deve costruire un oggetto descrittivo per ciascun titolo. I nomi possono variare nel codice, ma i contenuti devono essere disponibili sia al renderer PNG sia al messaggio Telegram e, quando pertinente, agli scanner a valle.

## Struttura logica

```yaml
symbol: "TICKER"
market: "Italia / USA / ..."
session: "REGULAR / PREMARKET / CLOSED / UNKNOWN"
evidence_type: "GAP / FAKE_MOVE / CANDLE_PATTERN / TREND_BREAK / ..."
side: "LONG / SHORT / NEUTRAL / NOT_APPLICABLE"
timeframe: "5m"
timestamp: "ISO-8601"
source: "nome feed"
data_quality:
  status: "FRESH / STALE / PARTIAL / UNAVAILABLE"
  missing_timeframes: []
  caveat: "limiti noti del dato"
observation:
  confirmed: true
  summary: "descrizione fattuale in italiano"
  level: 0.0
  extreme: 0.0
  reentry_or_close: 0.0
price:
  current: 0.0
  entry_or_activation: null
  invalidation_or_stop: null
  target: null
  support: []
  resistance: []
confirmation:
  candle_closed: true
  relative_volume: null
  trend_alignment: []
  missing_confirmations: []
operation:
  scenario: "condizione da monitorare"
  invalidation: "condizione che annulla lo scenario"
  risk_reward: null
  eta: null
  plain_language: "spiegazione semplice e concreta"
```

I campi non pertinenti allo scanner sono null o omessi: non vanno riempiti con valori inventati. Prezzi numerici visualizzati a 3 decimali, salvo strumenti per cui la precisione di mercato richieda una diversa tick size; il valore originale non va alterato per la sola formattazione.

## Estensioni per tipo

### GAP
```yaml
gap:
  direction: "UP / DOWN"
  percent: 0.0
  opening_price: 0.0
  previous_close_fill_level: 0.0
  zone_low: 0.0
  zone_high: 0.0
  filled_percent: 0.0
  remaining_percent: 0.0
  distance_to_fill: 0.0
  moving_toward_fill: false
  status: "NEW / APPROACHING / NEAR_FILL / PREMARKET_INDICATIVE"
```

### FAKE MOVE
```yaml
fake_move:
  interval: "5m"
  events:
    - level_broken: 0.0
      spike_extreme: 0.0
      reentry_close: 0.0
      timestamp: "ISO-8601"
      relative_volume: null
      confirmed: true
```

### CANDELE / PATTERN
```yaml
pattern:
  name: "nome pattern"
  meaning: "significato"
  lead_timeframe: "15m"
  entry: 0.0
  stop: 0.0
  target: 0.0
  risk_reward: 0.0
  evidence_score: 0
  evidence_label: "..."
  confirmations: []
  conflicts: []
```

## Regole di consistenza

- Il PNG e la didascalia Telegram devono derivare dallo stesso oggetto dati, per evitare numeri discordanti.
- La descrizione è specifica per ticker ed evidenza; non riutilizzare la descrizione di un altro titolo.
- Un evento confermato deve essere distinguibile da uno potenziale o in formazione.
- Le indicazioni operative sono condizionali; non trasformare livelli tecnici in promesse.
- La mancanza di un campo non è zero e non è una conferma negativa.
- Gli scanner a valle possono consumare i campi condivisi, ma devono conservare fonte, timestamp e tipo di evidenza.
