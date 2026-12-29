# Hedra v3 — provider audio-driven per SIMULazionario

## Scopo e distinzione fondamentale

Il provider Hedra è un adattatore opzionale del motore comune, non sostituisce Sync, LTX/Colab o il renderer deterministico COMBO.

- **Hedra Character 3** genera una performance parlata partendo da **una singola immagine iniziale + un file audio + prompt**. È indicato per volto, bocca, micro-espressioni e parlato sincronizzato.
- **Non è un importatore di storyboard multi-frame**: non passare la sequenza numerata di 4 o circa 20 immagini aspettandosi che il modello rispetti ogni frame nell'ordine indicato.
- **Sequenza fotografica esatta**: usare `assets/animation/tools/build_combo.py` (Python/Pillow + FFmpeg) per montare tutti i frame nell'ordine originale con l'audio originale. Questo renderer esiste già nel repository e non consuma crediti AI.
- **Pipeline ibrida**: quando utile, generare con Hedra una clip parlata da un singolo ritratto master, quindi montarla con le altre immagini/clip tramite FFmpeg. Il montaggio finale deve rispettare la storyboard e la specifica 360p.

## Integrazione Python

Adapter: [hedra_v3.py](./hedra_v3.py)

API ufficiale v3:
- Base URL: `https://api.hedra.com/v3`
- Credenziale server-side: variabile d'ambiente `HEDRA_API_KEY` nel formato `key_id:secret`.
- Header API: `Authorization: Key ...`.
- Upload: `POST /v3/files`; il file handle restituito scade dopo circa un'ora. Caricare e inviare il job subito dopo.
- Stima: `POST /v3/models/{model}/estimate`; non crea un job.
- Invio: `POST /v3/models/{model}`; restituisce un `job_id`.
- Stato: `GET /v3/jobs/{job_id}/status`; risultato: `GET /v3/jobs/{job_id}`.
- Output: scaricare il file dall'URL firmato e conservarlo localmente; non usare l'URL firmato come archivio permanente.

Modello configurato: `hedra-character-3`. Input previsti: `prompt`, `start_image`, `audio`, `resolution`, `aspect_ratio`. La forma esatta va verificata contro lo schema live `GET /v3/models/hedra-character-3/openapi.json` prima di ogni aggiornamento SDK/modello.

## Protezioni costi e segreti

- L'API v3 usa un wallet prepagato in USD, separato dai crediti Studio.
- **Nessun job a pagamento deve essere inviato automaticamente.** L'adapter richiede un flag esplicito `--confirm-paid`; prima dell'uso mostrare e verificare la stima live.
- Non fissare tariffe statiche: cambiano per modello, risoluzione e durata. Chiamare sempre l'endpoint `/estimate`.
- Non inserire mai `HEDRA_API_KEY` in GitHub, log, prompt o notebook. Configurarla solo come secret environment variable in un runtime autorizzato.
- Nessun collegamento a Hedra è stato autenticato o eseguito da questo commit; l'adapter è codice predisposto e testato in modalità offline.

## Standard SIMULazionario

Hedra Character 3 espone risoluzioni a partire da 540p, mentre il progetto richiede MP4 finali a **640×360 (360p)**. Il provider scarica il risultato intermedio e lo converte con FFmpeg a 640×360 H.264/AAC; il master finale va verificato prima dell'archiviazione. L'originale provider resta un intermedio di lavoro, non un export ufficiale.

## Esempio

Stima e verifica schema prima di autorizzare la spesa:

```bash
export HEDRA_API_KEY="key_id:secret"
python -m assets.animation.providers.hedra_v3 \
  --image path/to/portrait.png --audio path/to/voice.mp3 \
  --output output/fernand_hedra.mp4 \
  --prompt "Fernan speaks with restrained anxious expression; preserve face identity." \
  --estimate-only
```

Il comando restituisce la stima live e non crea un job. Solo dopo averla controllata, ripetere il comando aggiungendo `--confirm-paid`: il provider ricarica gli input (gli upload handle scadono) e invia il job a pagamento. Non eseguire il flag senza autorizzazione esplicita dell'utente.

## Riferimenti ufficiali

- [Hedra v3 model jobs / Python quickstart](https://www.hedra.com/docs/pages/developer/v3/model-jobs)
- [Generate a video](https://www.hedra.com/docs/pages/developer/v3/generate-video)
- [Upload files and reuse outputs](https://www.hedra.com/docs/pages/developer/v3/files)
- [Chain generations](https://www.hedra.com/docs/pages/developer/v3/chain-generations)
- [Model catalog and live schemas](https://www.hedra.com/docs/pages/developer/v3/model-catalog)
- [Pricing and API billing](https://www.hedra.com/docs/pages/developer/v3/billing)
