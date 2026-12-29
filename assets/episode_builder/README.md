# SIMULazionario — libreria di scene riciclabili

## Obiettivo
Separare la produzione in quattro livelli indipendenti:
1. **Piastre visive mute** dei sette personaggi (pose, gesti, ascolto, spiegazione, reazione e passaggio di parola).
2. **Template grafici degli scanner** alimentati dai report strutturati, non da testo inventato.
3. **Copione audio derivato dal report**, prodotto soltanto dopo la validazione dei dati.
4. **Montaggio finale** che alterna personaggi, grafici, giornali e transizioni.

I master dei volti non vengono rigenerati per cambiare abiti o battute. Le nuove clip AI sono riservate ai movimenti che non esistono ancora; le piastre approvate vengono riutilizzate.

## Catalogo
`scene_catalog.json` contiene le scene riutilizzabili e i relativi comportamenti. Ogni personaggio può essere associato a una scena senza duplicare il template. Le grafiche LONG, SHORT, TREND, VOLUMI, RANKING e NO TRADE sono overlay renderizzati da dati.

## Regola editoriale: prima le conferme, poi la voce
`report_adapter.py` trasforma un report scanner strutturato in un testo italiano prudente. Non crea prezzi, target, percentuali, probabilità o conferme. Distingue:
- **CONFERMATO:** status esplicitamente confermato, direzione LONG/SHORT e almeno una conferma elencata;
- **NON_CONFERMATO:** ogni altro caso, inclusi dati incompleti, segnali in sviluppo o timeframe discordanti.

Il copione menziona soltanto livelli presenti nel report. Se mancano conferme, lo dice chiaramente e non trasforma l'ipotesi in un consiglio operativo. La voce viene generata o registrata dopo questa fase; il video master resta muto e riutilizzabile.

## Contratto dati consigliato
```python
report = {
    "ticker": "ENI.MI",
    "status": "CONFIRMED",  # oppure DEVELOPING / INSUFFICIENT / CONFLICTING
    "direction": "LONG",    # LONG / SHORT / NO_TRADE / NEUTRAL
    "as_of": "2026-11-28 09:30 Europe/Rome",
    "confirmations": ["rottura chiusura sopra resistenza", "volume relativo > 1.5x"],
    "missing_confirmations": [],
    "levels": {
        "entry": 16.250, "invalidation": 15.980,
        "stop": 15.900, "target_1": 16.700, "target_2": 17.100
    },
    "evidence": {"volume": "1,6x la media", "timeframes": "Daily e 1H concordi"},
    "risk_note": "RSI in area di ipercomprato"
}
```
Il codice non assume che questo esempio descriva il mercato reale: è solo un esempio di schema.

## Uso
```python
from assets.episode_builder import build_scanner_voiceover
script = build_scanner_voiceover(report, character="GIPO")
print(script["certainty"], script["text"])
```

## Regole di montaggio
- Alternare una scena personaggio a una o più grafiche scanner; evitare lunghi monologhi senza supporto visivo.
- Le scene personaggio sono mute nella libreria master; voice-over e sincronizzazione labiale si aggiungono nella fase episodio.
- La grafica mostra ticker, timeframe e timestamp del report.
- Un segnale in sviluppo non usa la grafica o il linguaggio di un breakout confermato.
- Un NO TRADE è un risultato editoriale valido: mostra cosa manca, non riempire il vuoto con un pronostico.
- Conservare sempre il report JSON sorgente insieme a copione, audio e video finale per tracciabilità.

## Stato
Catalogo e primo adattatore di copione sono implementati come base software. Non significa che siano già state renderizzate o approvate 7×N piastre video: quelle vanno create, controllate e archiviate in una fase successiva.
