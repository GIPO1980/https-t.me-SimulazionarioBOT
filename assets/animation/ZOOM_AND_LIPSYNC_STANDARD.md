# Standard universale di camera e zoom — SIMULazionario

**Stato:** specifica implementata nel modulo deterministico `assets/animation/camera.py`; non equivale a sei clip già renderizzate.

## Regola di priorità

1. Bloccare il master visivo del personaggio.
2. Preparare l'audio originale e la traccia labiale (visemi/timing).
3. Verificare il labiale in un primo piano statico, senza zoom.
4. Solo dopo il superamento del sync, applicare il movimento camera.
5. Esportare e verificare audio, video, crop, identità e continuità.

Il primo piano del volto è quindi il test più utile per il sync, ma durante il test resta fermo: introdurre lo zoom prima di validare la bocca rende più difficile diagnosticare gli errori. Una volta validato il labiale, il primo piano può diventare una delle inquadrature riutilizzabili.

## Sei categorie standard, ognuna con IN e OUT

| Profilo | Uso | Zoom IN | Zoom OUT |
|---|---|---:|---|
| `face_close` | Parlato e sincronizzazione labiale | 1.45x | 1.45x → 1.00x |
| `extreme_face` | Reazione intensa / punchline | 1.85x | 1.85x → 1.00x |
| `bust_emphasis` | Spiegazione, gesto e mani | 1.20x | 1.20x → 1.00x |
| `reaction_punch` | Sorpresa, urlo, gag | 1.60x | 1.60x → 1.00x |
| `reveal_pullback` | Rivelazione del personaggio o oggetto | 1.38x | 1.38x → 1.00x |
| `context_focus` | Inquadratura ampia con richiamo leggero | 1.12x | 1.12x → 1.00x |

I valori sono fattori di scala, non percentuali. Ogni profilo usa un punto focale normalizzato; il punto focale va tarato una sola volta sul master di ciascun personaggio, poi riutilizzato. IN e OUT usano la stessa curva al contrario e terminano esattamente sullo stesso framing sorgente.

## Regole per ridurre i processi

- Non creare dodici video separati per ogni personaggio: conservare sei profili parametrizzati e generare l'IN/OUT solo quando richiesto dal montaggio.
- Non duplicare il personaggio o rigenerare il volto per simulare uno zoom: usare crop/scale sul master o sul frame già animato.
- Calcolare il labiale una sola volta per file audio e riutilizzare la traccia temporale in tutte le inquadrature.
- Comporre movimenti, zoom e gag in un'unica timeline; un solo render finale per combinazione scena/audio.
- Riutilizzare componenti comuni di bocca/visemi, con calibrazione individuale per il volto.
- Cache per hash di audio, master, profilo e parametri: se nulla cambia, non ricalcolare.
- Il sync deve essere misurato prima del render finale: non basta che la bocca si muova mentre c'è audio.

## Contratto di sincronizzazione labiale universale

Ogni clip parlata deve avere:
- audio originale `COMBO_*` (mai sostituito automaticamente);
- `mouth_cues.json` con intervalli temporali e visema;
- fps, offset audio, sample rate e durata;
- mappa visema → sprite/maschera bocca del personaggio;
- report di verifica con errore temporale massimo e copertura dei cue.

Formato minimo di un cue:
```json
{"start": 0.12, "end": 0.24, "viseme": "A"}
```

La pipeline deve usare un allineatore fonetico/visemico locale e gratuito quando disponibile. Se manca un allineatore compatibile con la lingua, non dichiarare il labiale accurato: generare una traccia provvisoria solo per test e segnalarla come tale. L'ampiezza audio può guidare aperture/chiusure generiche, ma non sostituisce la sincronizzazione dei fonemi. Le pause devono chiudere o rilassare la bocca.

## Stati obbligatori

- `AUDIO_READY`: audio originale verificato.
- `CUES_READY`: cue labiali generati e validati.
- `LIPSYNC_CHECKED`: primo piano statico controllato.
- `CAMERA_READY`: profili IN/OUT applicati.
- `RENDER_VERIFIED`: codec, durata, dimensioni, audio e continuità controllati.
- `APPROVED`: approvazione visiva finale.

## Test

```bash
python -m unittest tests.test_animation_camera -v
```

## Motore bocca condiviso

La sorgente dei cue è ora formalizzata in [MOUTH_ENGINE_MULTILINGUAL_STANDARD.md](MOUTH_ENGINE_MULTILINGUAL_STANDARD.md) e implementata come base in [mouth_engine.py](mouth_engine.py). Per la verifica audio reale usare fonemi con timestamp; i cue grafemici proporzionali sono esclusivamente preview.
