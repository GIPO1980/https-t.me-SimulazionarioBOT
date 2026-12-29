# SIMULazionario — standard operativo per storyboard, animazione e montaggio

**Stato:** regola comune obbligatoria per tutti i personaggi e tutti i template evolutivi.

## Regola 1 — Un template evolutivo deve avere prove visive

Un file Markdown che descrive un movimento NON è, da solo, un template evolutivo completo. Ogni movimento deve avere una sequenza di immagini di riferimento salvate nel repository, ordinate e chiaramente nominate.

Per ogni movimento, archiviare almeno:
1. 01_start — posa iniziale / identità neutra.
2. 02_build — prima trasformazione o accumulo della reazione.
3. 03_peak — evento principale / massima intensità.
4. 04_release — posa finale / assestamento.

Aggiungere tutti i passaggi intermedi necessari quando la continuità lo richiede. Le immagini devono mostrare l'evoluzione prevista, non essere semplici copie della stessa posa. Conservare sempre il master originale intatto e indicare quale asset è la sola fonte identitaria autorizzata. Non creare immagini concorrenti del personaggio che possano diventare accidentalmente nuovi master.

Percorso standard:
assets/animation/storyboards/<PERSONAGGIO>/<MOVIMENTO>/

Convenzione nomi:
01_start.png, 02_build.png, 03_peak.png, 04_release.png, più eventuali frame numerati intermedi.

## Regola 2 — Preferire il montaggio deterministico gratuito quando basta

Prima di affidare tutto a un generatore video AI, valutare una pipeline locale o Colab gratuita:
- Python + Pillow per compositing, livelli, maschere, trasformazioni, sudore, occhi, bocca, capelli, sprite e storyboard.
- OpenCV quando servono tracking, interpolazione, trasformazioni o elaborazioni frame-by-frame.
- FFmpeg per montaggio, frame rate, sincronizzazione audio, codifica e verifica dei formati.
- ImageIO / imageio-ffmpeg come supporto Python per esportazione, se utile.
- Google Colab gratuito come ambiente di esecuzione quando il dispositivo locale non è adatto; GPU solo se effettivamente assegnata, senza presumere disponibilità.

Usare AI generativa solo per i passaggi in cui aggiunge valore. Per personaggi già approvati, preservare volto e proporzioni con compositing controllato, evitando morphing che alteri l'identità.

## Regola 3 — Audio sincronizzato sul fotogramma-evento

Quando un movimento contiene un evento sincronizzato (rottura, impatto, gesto, parola), definire nel template il frame-evento e allineare l'audio originale a quel frame tramite FFmpeg. Non sostituire la voce canonica con una sintesi, salvo richiesta esplicita. Registrare offset, durata e codec nel manifest del render.

## Regola 4 — Output e verifica

Quando richiesto dal template:
- GIF e MP4 devono avere identiche dimensioni.
- MP4 H.264 + AAC, risoluzione concordata (per FERNAN COMBO_ODDIO: 360p).
- Conservare sorgenti, storyboard, progetto/script di montaggio, audio originale e output.
- Verificare con test automatici: file presenti, dimensioni coerenti, codec, frame rate, durata e sincronizzazione dell'evento.
- Eseguire anche un controllo visivo umano su identità, continuità, leggibilità delle fasi e timing.

## Regola 5 — Stati espliciti, nessuna falsa approvazione

Ogni movimento distingue chiaramente:
- SPECIFICA: descrizione scritta presente.
- STORYBOARD: immagini evolutive presenti e controllate.
- MONTAGGIO: GIF/MP4 esportati.
- VERIFICATO: test tecnici e controllo visivo superati.
- APPROVATO: master definitivo autorizzato.

Non dichiarare un template completo, un render eseguito o un test superato senza prova verificabile. Un test automatico verde non sostituisce il controllo visivo.

## Applicazione immediata — FERNAN DALIO / COMBO_ODDIO

La scheda movements/FERNAN_COMBO_ODDIO.md resta la specifica master. Al momento della registrazione di questa regola, le immagini storyboard evolutive di COMBO_ODDIO non risultano ancora archiviate: non considerare il movimento completo. Creare le quattro tavole/fasi richieste usando esclusivamente assets/characters/FERNAN_DALIO/rayDalio.jpeg come master identitario e mantenere il vocale originale assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3.

La prima implementazione del montaggio deve preferire Python/Pillow (e OpenCV se utile) + FFmpeg, così da ottenere il controllo dei quattro swing e l'attacco audio esattamente sul frame della rottura senza dipendere da una GPU AI.


## Convenzione audio COMBO_
Ogni audio destinato a una gag, reazione o sequenza animata deve avere il prefisso `COMBO_` nel nome del file, mantenendo invariati i byte originali. I riferimenti nei template, nei manifest e nelle schede vocali devono puntare al nuovo percorso. Esempio: `ODDDIOO.mp3` diventa `COMBO_ODDDIOO.mp3`. Non rinominare in modo distruttivo e non alterare l'audio originale. Gli asset di riferimento non ancora destinati a una combo devono essere chiaramente marcati come reference.


## Renderer condiviso già predisposto

Lo script `assets/animation/tools/build_combo.py` riceve una sequenza `frame_00001.png`, `frame_00002.png`, ... prodotta con Pillow/OpenCV, ritarda l'audio originale in base al frame-evento e genera:
- `<COMBO>.mp4` con video H.264 e audio AAC;
- `<COMBO>.gif` con le stesse dimensioni del MP4;
- `manifest.json` con frame count, fps, frame-evento, offset audio e codec.

Esempio:
```bash
python assets/animation/tools/build_combo.py \
  --frames assets/animation/storyboards/FERNAN_DALIO/COMBO_ODDIO/frames \
  --audio assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3 \
  --output assets/animation/renders/FERNAN_DALIO/COMBO_ODDIO \
  --name COMBO_ODDIO --event-frame 18 --fps 24 --height 360
```

Test:
```bash
python -m unittest tests.test_combo_builder tests.test_animation_evolution_contract -v
```

## Regola aggiuntiva — prima il labiale, poi la camera

Applicare [ZOOM_AND_LIPSYNC_STANDARD.md](ZOOM_AND_LIPSYNC_STANDARD.md): generare e verificare la traccia labiale in primo piano statico; soltanto dopo applicare uno dei sei profili IN/OUT del motore [camera.py](camera.py). In questo modo le stesse cue temporali sono riutilizzate per tutte le inquadrature e non si ricalcola il sync a ogni zoom.

## Precedenza e instradamento dei flussi

La scelta tra ritratto parlante, sequenza fotografica, video guida e image-to-video è regolata da [ANIMATION_ENGINE_HIERARCHY.md](ANIMATION_ENGINE_HIERARCHY.md), che prevale sulle indicazioni generiche di questo workflow. La regola “preferire il montaggio deterministico” si applica soprattutto alle sequenze/storyboard che devono essere rispettati esattamente; **non** significa che si debbano costruire frame manuali per un semplice ritratto parlante. Per una sola immagine + audio si usa il percorso audio-driven single-image, senza richiedere 20 frame. Per sequenze numerate si mantiene invece il renderer deterministico.
