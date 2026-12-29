# SIMULazionario — motore comune dei personaggi

## Documento gerarchico canonico

La scelta del flusso, le priorità dei provider, la protezione degli asset e gli stati di verifica sono definiti in [ANIMATION_ENGINE_HIERARCHY.md](ANIMATION_ENGINE_HIERARCHY.md). In caso di dubbio, seguire quel documento: Sync orchestra, i provider eseguono compiti specializzati.

## Scopo
Un unico motore prepara istruzioni di animazione coerenti per tutti i personaggi. Non esistono sette motori separati: ogni richiesta seleziona un profilo-personaggio, un modulo di movimento e una scena.

## Architettura

Stato aggiornato del motore e primo test pilota: [SYNC_ENGINE_STATUS.md](SYNC_ENGINE_STATUS.md). Standard grafico condiviso e audit non distruttivo: [CHARACTER_STYLE_HARMONIZATION.md](CHARACTER_STYLE_HARMONIZATION.md).
```
Immagine master + profilo personaggio
              |
              v
       Shared Motion Engine
        /       |        \\
  MOV_IDLE   MOV_TALK   MOV_POINT
        \\       |        /
         Scene + Dialogue
              |
              v
       Colab LTX Adapter
              |
              v
          MP4 clip
```

- **Character profile:** percorso dell'immagine master, vincoli identitari, eventuale riferimento vocale.
- **Motion library:** azione, durata predefinita e istruzioni di movimento.
- **Prompt builder:** compone un prompt deterministico con identity lock, camera, anatomia e continuità.
- **Provider adapter:** `providers/colab_ltx.py` carica LTX tramite Diffusers, passa immagine e prompt, esporta e verifica MP4.
- **Colab notebook:** `notebooks/SIMULazionario_Character_Animation_Colab.ipynb` esegue il rendering con GPU temporanea Google Colab.
- **Quality gate:** controllo automatico del contenitore MP4 e successiva approvazione visiva umana.

## Rendering gratuito da Google Colab
1. Aprire il [notebook direttamente in Google Colab](https://colab.research.google.com/github/GIPO1980/simulazionario-bot/blob/main/assets/animation/notebooks/SIMULazionario_Character_Animation_Colab.ipynb).
2. Se Colab assegna un runtime CPU e vuoi generare le clip AI, seleziona **Runtime → Change runtime type → GPU**. Il notebook non impone né tenta di selezionare una T4: rileva e usa qualunque GPU NVIDIA resa disponibile da Colab.
3. Eseguire le celle in ordine. Il notebook clona/aggiorna questo repository, verifica l'immagine master e rileva l'hardware. Se trova una GPU, prepara il modello LTX; se trova soltanto CPU, non scarica checkpoint/encoder pesanti e completa solo i passaggi CPU-safe (close-up SVG e disclaimer), segnalando chiaramente che le clip AI sono saltate.
4. La clip MP4 viene salvata in Google Drive in `SIMULazionario/videos/` e resa disponibile anche come download dalla sessione.

Il modello predefinito è `Lightricks LTX-Video 0.9.6 distilled (checkpoint 2B)`, con pipeline image-to-video Diffusers. Il notebook usa un preset di prova ultra-leggero: 288×192, 17 frame e 4 step (circa 0,71 secondi per reazione), senza vincolare il runtime a una T4. La disponibilità e la VRAM della GPU restano decise da Colab e non sono garantite. Il caricamento è stato separato in tre celle: **5A** scarica il checkpoint LTX su Google Drive e lo conserva tra le sessioni; **5B** scarica il text encoder ufficiale Lightricks (circa 19 GB) sul disco temporaneo Colab, dopo aver controllato che ci siano almeno 24 GB liberi; **5C** carica la pipeline con log separati di RAM/GPU per checkpoint, T5, tokenizer e pipeline. Se Colab si disconnette, il checkpoint già completato resta su Drive; il text encoder sul disco temporaneo può invece dover essere scaricato di nuovo. La separazione rende i download riprendibili e diagnostica il punto di arresto, ma **non garantisce da sola di eliminare il picco RAM durante la costruzione della pipeline**. Sono mantenuti `low_cpu_mem_usage`, `offload_state_dict` e offload sequenziale in inferenza. La disponibilità di GPU gratuite e la memoria non sono garantite da Google.

## Connessione Google Drive e disclaimer leggero

Il notebook riutilizza il mount Drive se è ancora valido e ne verifica lettura/scrittura con un piccolo file temporaneo. Se la sessione è nuova o l'autorizzazione è scaduta, invoca il normale flusso OAuth di Colab: l'utente deve approvare la richiesta Google. Nessun notebook può aggirare il consenso Google o riattivare in background una sessione Colab terminata; dopo una disconnessione completa può essere necessario un nuovo clic di autorizzazione. Il notebook gestisce il retry del mount senza cancellare i file già salvati.

Il disclaimer originale resta intatto. La copia `disclaimer_laboratorio_definitivo_360p.mp4` è già archiviata nel repository (circa 2,9 MiB contro circa 12,7 MiB dell'originale) e viene riutilizzata direttamente; la ricodifica viene eseguita soltanto se la copia compressa manca o non è disponibile.

## Sync condiviso: stato implementato e limiti

Il modulo `sync_engine.py` unifica su un clock a FPS fissi le tracce bocca, occhi, blink, espressioni, gesti, camera e riferimento audio; rifiuta sovrapposizioni in conflitto sullo stesso canale. `mouth_engine.py` produce cue grafemici di preview, mentre `providers/lipsync_bridge.py` converte cue Rhubarb/OpenFaceFX in una timeline temporizzata.

Questi strumenti sono una base concreta e testabile, ma non equivalgono ancora a un render audio-visivo approvato. Le clip LTX restano mute finché il mux non viene collegato; la timeline di prova Fernan usa cue manuali, non un forced alignment verificato. Stato e gate: [SYNC_ENGINE_STATUS.md](SYNC_ENGINE_STATUS.md).

## Modello, licenza e limiti
LTX-Video è un modello con licenza propria: leggere e accettare i termini associati al checkpoint prima dell'uso, soprattutto per pubblicazione o uso commerciale. L'uso di Google Colab gratuito non garantisce sessioni GPU sempre disponibili, tempi fissi o generazioni illimitate. Il modello può alterare dettagli del volto e non garantisce identità perfetta: controllare ogni clip prima di considerarla definitiva.

## Test locali
Il modulo adapter carica PyTorch/Diffusers solo quando serve; i test usano una pipeline simulata e non scaricano pesi:
```bash
python -m unittest tests.test_animation_colab_ltx -v
```

## Esempio d'uso
```python
from assets.animation.engine import AnimationRequest, build_prompt
from assets.animation.providers.colab_ltx import provider_prompt

request = AnimationRequest("ELENA_ARUTTOB", "MOV_TALK")
prompt = provider_prompt(build_prompt(request))
```

## Stato
- Motore comune e prompt builder: implementati.
- Adapter LTX per Diffusers: implementato.
- Notebook Colab per generazione MP4: implementato.
- Test automatici adapter: aggiunti; non richiedono GPU o download dei pesi.
- Rilevamento hardware Colab: automatico; nessun modello GPU specifico è fissato. L'avvio della sessione e l'eventuale scelta dell'acceleratore restano controlli di Colab affidati all'utente.
- Connessione Drive: riuso automatico del mount valido e richiesta OAuth soltanto quando necessaria; il consenso Google non può essere aggirato.
- Render reale su GPU Colab: richiede una sessione GPU effettivamente assegnata da Google; non è eseguito dal commit GitHub.
- Timeline Sync multi-traccia e controllo conflitti: implementati in `sync_engine.py`; test vector pilota Fernan presente.
- Forced alignment verificato, collegamento del bridge al renderer, mux audio e QA visivo end-to-end: ancora da completare.


## Routine comune dei tre giornali
Il modulo `assets/animation/routines/newspaper.py` definisce una sola routine riutilizzabile e una scheda per ciascun personaggio:
1. **GIPO — LeSòle24ore** (ispirazione editoriale: Il Sole 24 Ore)
2. **Donropli IVO — PorcLeMonde** (ispirazione: Le Monde; grafici visibili sotto la testata)
3. **Fernan DALIO — MdF** (ispirazione: Milano Finanza)

Il preset di prova corrente produce reazioni brevi (17 frame a 24 fps, circa 0,71 secondi ciascuna); per la versione editoriale finale la durata andrà aumentata dopo aver superato il test di memoria. La sequenza descritta è: guardare la prima pagina, aprire il giornale, leggere il titolo, girare una pagina, reagire in modo specifico al personaggio, richiudere/appoggiare il giornale e guardare in camera. Le tre clip sono prodotte in ordine e salvate separatamente in Drive; possono essere montate in sequenza. La scena richiede continuità di scrivania, camera e luce.

La routine usa il movimento condiviso `MOV_READ_NEWSPAPER`. La testata esatta è specificata nel prompt, ma i modelli video possono deformare testo e loghi: per una grafica editoriale perfettamente leggibile serviranno asset grafici dei giornali sovrapposti in post-produzione. Le clip sono mute e non includono ancora lip-sync/audio.

Test routine:
```bash
python -m unittest tests.test_newspaper_routine tests.test_animation_colab_ltx -v
```


## Copertine originali dei tre giornali
Le copertine vettoriali SVG, con testate esatte e impaginazioni satiriche, sono archiviate in `assets/animation/props/newspapers/`:
- `lesole24ore.svg` — GIPO / LeSòle24ore
- `porclemonde.svg` — Donropli IVO / PorcLeMonde
- `mdf.svg` — Fernan DALIO / MdF

La routine Python associa ogni personaggio al proprio file tramite `NewspaperShot.asset`. Il notebook Colab mostra le tre copertine e le copia in `Google Drive/SIMULazionario/newspapers/` prima del rendering. Le copertine sono asset grafici autonomi: il renderer LTX continua a generare le clip dai master dei personaggi e dai prompt; non è ancora implementata una sovrapposizione prospettica animata delle copertine sui fotogrammi.


## Primo piano autonomo dei giornali e montaggio
Per evitare che il modello video deformi le testate, la routine crea ora un breve **close-up grafico direttamente dagli SVG originali** prima di ciascuna reazione del personaggio. Il modulo `routines/newspaper_closeup.py` rasterizza la copertina, inquadra testata e titolo e genera un MP4 H.264 con un leggero movimento di camera; nessuna AI ridisegna le scritte.

Il notebook Colab produce quindi, in ordine:
- close-up LeSòle24ore → reazione GIPO;
- close-up PorcLeMonde → reazione Donropli IVO;
- close-up MdF → reazione Fernan DALIO.

I sei segmenti vengono concatenati automaticamente in `SIMULazionario_newspaper_routine.mp4` nella cartella Drive `SIMULazionario/videos/`. Le clip separate restano disponibili nella stessa cartella. I close-up richiedono CairoSVG, Pillow, imageio e imageio-ffmpeg; sono inclusi nell'installazione iniziale del notebook. Il rendering AI dei personaggi richiede una GPU NVIDIA compatibile; non viene simulato su CPU. In assenza di GPU, la routine si ferma in modo controllato dopo i passaggi CPU-safe.

La copertina mostrata nel close-up è nitida e fedele all'SVG; la clip del personaggio resta una scena separata, quindi non si promette una presa fisica perfetta del giornale né un compositing prospettico sulle mani.


## Standard obbligatorio per template evolutivi e montaggio gratuito

Consultare [EVOLUTION_TEMPLATE_WORKFLOW.md](EVOLUTION_TEMPLATE_WORKFLOW.md). Un template evolutivo non è completo con la sola descrizione testuale: deve avere storyboard visivi salvati in assets/animation/storyboards/<PERSONAGGIO>/<MOVIMENTO>/, con almeno start, build, peak e release.

Quando possibile, preferire compositing controllato con Python/Pillow, OpenCV se utile e FFmpeg per montaggio, sincronizzazione audio e codifica. Colab gratuito è un ambiente di esecuzione alternativo; la GPU non è garantita. Per ogni movimento distinguere SPECIFICA, STORYBOARD, MONTAGGIO, VERIFICATO e APPROVATO.

Per FERNAN COMBO_ODDIO la specifica è archiviata, ma le immagini storyboard e i render GIF/MP4 restano da produrre. Il riferimento immagine presente è assets/characters/FERNAN_DALIO/rayDalio.jpeg, ma non rispetta la calvizie canonica e non va usato come master definitivo; il vocale originale è assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3.

Test del contratto evolutivo:
```bash
python -m unittest tests.test_animation_evolution_contract -v
```


## COMBO production board — priorità 28–29 novembre 2026

La matrice di produzione per tutti gli otto personaggi è in [COMBO_PRODUCTION_BOARD.md](COMBO_PRODUCTION_BOARD.md). Ogni audio di gag/reazione usa il prefisso `COMBO_`; inventario aggiornato: [VOICE_ASSET_INVENTORY.md](../characters/VOICE_ASSET_INVENTORY.md).

Tutti i montaggi devono preferire Python/Pillow, OpenCV quando utile e FFmpeg per sincronizzazione audio e codifica GIF + MP4 H.264/AAC a 360p. La GPU Colab non è un prerequisito. Nessuna combo è dichiarata finita senza storyboard salvato, render binario e verifica.

**Blocco identità Fernan:** il file `rayDalio.jpeg` presente nel repository mostra capelli sulla parte superiore, in contrasto con il design canonico calvo. Non usarlo come master definitivo per storyboard finché non è disponibile il primo layout corretto.


## Renderer COMBO audio/video deterministico

È stato aggiunto `tools/build_combo.py`: riceve i PNG numerati creati con Pillow/OpenCV, sincronizza il file `COMBO_*` sul frame-evento e genera GIF + MP4 H.264/AAC a 360p, oltre al manifest. Richiede Pillow (in `requirements.txt`) e FFmpeg installato nel runtime. Esempio e test sono documentati in [EVOLUTION_TEMPLATE_WORKFLOW.md](EVOLUTION_TEMPLATE_WORKFLOW.md). Il renderer è predisposto ma non è ancora stato eseguito su una combo reale.


## Zoom e sincronizzazione labiale universali

Il nuovo standard [ZOOM_AND_LIPSYNC_STANDARD.md](ZOOM_AND_LIPSYNC_STANDARD.md) stabilisce l'ordine obbligatorio: audio e cue labiali → test statico in primo piano → zoom → render. Il modulo parametrico [camera.py](camera.py) contiene sei profili riutilizzabili, ciascuno con entrata e uscita. Test: [test_animation_camera.py](../../tests/test_animation_camera.py).

## Motore bocca universale e multilingua

- [Motore bocca condiviso](mouth_engine.py): visemi riutilizzabili, frontend grafemico italiano e adattatore per fonemi temporizzati.
- [Architettura multilingua](MOUTH_ENGINE_MULTILINGUAL_STANDARD.md): inventario progressivo da forme base a digrammi, gruppi di tre e transizioni, con database separato per lingua e personaggio.
- [Test del motore bocca](../../tests/test_animation_mouth_engine.py).

La conversione grafemica produce cue di preview, non sincronizzazione fonemica verificata. Per il parlato reale serve un allineatore audio e calibrazione visiva del master.

## Motore labiale riusando due progetti collaudati

La pipeline non reinventa l'analisi audio: [Rhubarb + OpenFaceFX bridge](RHUBARB_OPENFACEFX_INTEGRATION.md) esegue Rhubarb per i cue timestampati, importa il JSON in OpenFaceFX per la coarticolazione e campiona le curve su una timeline a FPS fissi. Il modulo operativo è `providers/lipsync_bridge.py`; test deterministici in `tests/test_animation_lipsync_bridge.py`.

Installazione locale gratuita: `python -m pip install openfacefx` + eseguibile Rhubarb nel PATH. Il riconoscitore Rhubarb predefinito per italiano è `phonetic`; per l'inglese con copione si può scegliere PocketSphinx. Gli output intermedi sono conservati per correzioni e audit. Il risultato è timecoded, ma il sync visivo e gli artwork bocca devono ancora essere controllati/collegati al renderer.

CI animation include ora test di camera, frontend bocca e bridge Rhubarb/OpenFaceFX.

## Hedra v3 — provider audio-driven opzionale

È stato aggiunto l'adapter Python `providers/hedra_v3.py` per Hedra Character-3: una singola immagine iniziale + audio guidano una clip parlata con lip-sync. Specifica, API v3, limiti, stima e procedura sono in [providers/HEDRA_V3.md](providers/HEDRA_V3.md).

**Attenzione: Hedra Character-3 non sostituisce il renderer delle sequenze numerate.** Per le sequenze fotografiche dell'utente resta il renderer deterministico `tools/build_combo.py`, che monta i frame in ordine e aggiunge l'audio originale senza consumare crediti AI. Hedra è un provider aggiuntivo per animare un ritratto singolo; una pipeline ibrida può combinare clip Hedra e storyboard tramite FFmpeg.

L'API v3 usa un wallet USD prepagato separato dai crediti Studio. Il comando esegue prima una stima non fatturabile; il job a pagamento richiede il flag esplicito `--confirm-paid`. Il provider scarica il risultato, poi lo converte allo standard SIMULazionario 640×360 H.264/AAC. Non archiviare l'output provider a risoluzione superiore come master finale.

Test offline (nessuna API key, upload, credito o generazione):
```bash
python -m unittest tests.test_hedra_v3_adapter -v
```


## Percorso rapido: una sola immagine + audio

Per far parlare un personaggio già esistente, il percorso prioritario è ora **una sola immagine master + audio originale**, senza preparare 20 fotogrammi quando non servono. Il provider audio-driven genera il movimento labiale e, se supportato, occhi e testa. La clip deve comunque superare il controllo di sincronizzazione e identità prima di essere dichiarata verificata. Regole, scelta provider e fallback: [SINGLE_IMAGE_AUDIO_LIPSYNC_STANDARD.md](SINGLE_IMAGE_AUDIO_LIPSYNC_STANDARD.md).
