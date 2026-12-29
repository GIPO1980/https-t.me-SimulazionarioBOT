# Baseline grafica scanner — impaginazione congelata

Questo documento conserva esclusivamente i vincoli grafici concordati. Il piano di ricostruzione scanner basato su M15 è superato dalla migrazione MSCYF e non costituisce più una specifica operativa.

## Regola inderogabile

La migrazione dei dati non autorizza modifiche alla presentazione. Per ciascun comando/grafico devono restare invariati canvas, dimensioni, proporzioni, layout, aree di plot, logo, legenda, colori, font, assi, gerarchia visiva e disposizione. Non uniformare grafici diversi. Modificare soltanto la sorgente dati e i valori rappresentati.

## Geometrie di riferimento da preservare

- `chart_branding.py`: viewport logo ancorata a sinistra con larghezza 0.39; intestazione centrale da x=0.46; legenda comune ancorata a (0.585, 0.79, 0.40, 0.17).
- `tests/test_chart_branding_raster.py`: test raster reale del logo completo, inclusi wordmark e marchio, con vincoli sulla legenda e sulla posizione dell'area grafica.
- `candlestick_scanner.py`: canvas 11.5 × 7.0; area prezzo [0.09, 0.19, 0.84, 0.578]; intestazione, legenda, note e livelli ATTIVAZIONE/INVALIDAZIONE/OBIETTIVO/PREZZO.
- `trend_chart.py`: canvas 13.2 × 8.0; area prezzo [0.075, 0.285, 0.87, 0.455]; volume [0.075, 0.135, 0.87, 0.105]; trendline, prezzo, distanza e nota.

Questi valori sono riferimenti da preservare, non inviti a ridisegnare. Ogni modifica ai grafici deve superare test di regressione raster contro la baseline approvata. In caso di differenza non autorizzata, la patch è da considerare regressiva.
