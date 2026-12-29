# Varianti immagini personaggi — SIMULazionario

## Generazione
Da Colab, eseguire:

```python
!pip -q install pillow requests
!git clone https://github.com/GIPO1980/simulazionario-bot.git
%cd simulazionario-bot
!python tools/build_character_variants.py
```

Lo script scarica le sette immagini master approvate e crea, in `variants/NOME_PERSONAGGIO/`:
- una copia di sicurezza del master;
- `ZOOM_OUT_085` (inquadratura più larga, stesso canvas);
- `ZOOM_IN_115` (primo zoom);
- `ZOOM_IN_130` (zoom più stretto).

I master originali non vengono mai modificati. Lo zoom-out mantiene le dimensioni del fotogramma usando una versione sfocata della stessa immagine come riempimento, senza introdurre un nuovo sfondo. Le varianti zoom-in sono ritagli centrali ridimensionati.

## Colori degli abiti
La colorazione degli abiti va eseguita solo dopo aver creato maschere precise delle aree tessili (escludendo pelle, capelli, mani, giornali, accessori e sfondo). Non viene applicata una tinta globale automatica: rischierebbe di alterare volto e identità. Salvare ogni variante cromatica come file separato, mai sopra il master.

## Controllo
Verificare per ogni output: stessa risoluzione/canvas, volto e tratti canonici intatti, sfondo coerente, nessuna deformazione. Queste varianti simulano zoom statici; per un movimento fluido nel video interpolare la scala tra i fotogrammi mantenendo fissa la posizione della camera.
