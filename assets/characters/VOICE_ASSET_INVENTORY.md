# Inventario audio COMBO — SIMULazionario

**Verifica:** 28 novembre 2026
**Repository:** GIPO1980/simulazionario-bot
**Regola:** tutti gli audio destinati a gag o sequenze animate usano il prefisso `COMBO_`. I file sono stati rinominati a livello Git senza modificare i contenuti binari.

## File audio effettivamente presenti

| Personaggio / riferimento | File | Impiego noto | Stato |
|---|---|---|---|
| FERNAN DALIO | `assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3` | Allarme/sorpresa «ODDDIOO!!» | Audio originale presente; combo definita; montaggio da realizzare |
| FERNAN DALIO | `assets/characters/FERNAN_DALIO/COMBO_che fine che hai fatto mamma mia oh!.mp3` | Delusione/compassione comica | Audio originale presente; combo da progettare |
| ELENA ARUTTOB / riferimento condiviso con LA TRANFA | `assets/characters/ELENA_ARUTTOB/COMBO_janet_original.wav` | Riferimento Janet; non è una voce finale approvata | Reference presente; associazione/uso da rispettare |
| GEORGE COLOMBO | `assets/characters/GEORGE_COLOMBO/COMBO_commenda.opus` | Campione vocale | Presente; ascolto e combo da definire |
| GIPO | `assets/characters/GIPO/COMBO_jolly.opus` | Campione vocale | Presente; ascolto e combo da definire |
| STEFAN INHO | `assets/characters/STEFAN_INHO/COMBO_voce Stefan Inho.opus` | Campione vocale | Presente; ascolto e combo da definire |

## Audio non presenti nel repository verificato
- ERMAO VONTRY — nessun file audio originale nella cartella del personaggio.
- DONROPLI IVO — nessun file audio originale nella cartella del personaggio.
- LA TRANFA DI SPADE — usa il riferimento condiviso Janet per la direzione vocale; non risulta un audio combo dedicato.

## Regole di attribuzione
La presenza di un file non prova che sia stato ascoltato, attribuito definitivamente, approvato o autorizzato per clonazione/sintesi. Non inventare contenuti dei campioni OPUS/WAV/MP3 senza ascolto effettivo. Non pubblicare ulteriori registrazioni private senza autorizzazione.

## Produzione
La matrice di priorità e avanzamento è in [COMBO_PRODUCTION_BOARD.md](../animation/COMBO_PRODUCTION_BOARD.md). La pipeline standard è Python/Pillow, OpenCV quando utile, FFmpeg per montaggio e mux audio/video; Colab gratuito è un ambiente facoltativo e la GPU non è garantita.
