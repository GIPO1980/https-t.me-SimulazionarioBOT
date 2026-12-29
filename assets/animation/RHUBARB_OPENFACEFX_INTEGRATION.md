# Bridge operativo Rhubarb Lip Sync + OpenFaceFX

## Decisione per SIMULazionario

Non riscriviamo due motori già maturi. Li accoppiamo con un adattatore piccolo e testabile:

1. **Rhubarb** legge il file audio e produce cue con timestamp. Per italiano e altre lingue non inglesi, il preset iniziale è `phonetic`; per dialogo inglese si può usare PocketSphinx con transcript.
2. **OpenFaceFX** importa il JSON Rhubarb con `from-cues` e `--coarticulate`, trasformando le forme a gradino in curve temporali raccordate.
3. Il bridge campiona le curve sul clock FPS (24 predefiniti) e scrive `mouth_frames.json`, con indice frame, tempo, visema dominante, sprite SIMULazionario, pesi e cue Rhubarb di controllo.
4. Questi frame vengono poi collegati al renderer del personaggio; la calibrazione del volto e gli asset bocca restano specifici per master.

## Esecuzione locale gratuita

Prerequisiti:
- Rhubarb Lip Sync scaricato dalla pagina ufficiale Releases e disponibile nel PATH.
- Python con OpenFaceFX installato: `python -m pip install openfacefx`.
- Audio originale COMBO WAV/OGG/MP3/OPUS. Il bridge converte automaticamente MP3/OPUS e gli altri formati supportati da FFmpeg in WAV mono 16 kHz, senza sovrascrivere l'originale.

Esempio (audio italiano):
```bash
python -m pip install openfacefx
python -m assets.animation.providers.lipsync_bridge \
  --audio assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3 \
  --outdir build/lipsync/fernand \
  --recognizer phonetic --fps 24
```

Per dialogo inglese con copione:
```bash
python -m assets.animation.providers.lipsync_bridge \
  --audio dialogue.wav --transcript dialogue.txt \
  --recognizer pocketSphinx --outdir build/lipsync/dialogue
```

Se il file sorgente è MP3/OPUS, `audio_for_rhubarb.wav` viene creato nell'output di lavoro; l'originale non viene modificato. Gli output intermedi restano disponibili per audit:
- `rhubarb_cues.json`: output originale del primo motore.
- `openfacefx_track.json`: curve OpenFaceFX importate e coarticolate.
- `mouth_frames.json`: timeline discreta destinata ai frame/render.

## Ruolo della libreria sillabica

Il bridge non crea un'immagine nuova per ogni parola. Ogni frame punta a un visema canonico, poi al disegno/asset del personaggio. Le sillabe e i cluster (PRE, TRA, STR…) saranno segmenti riutilizzabili costruiti sopra questa timeline: la durata reale viene dai timestamp audio, mentre la sillabazione testuale fornisce raggruppamento e cache, non sostituisce l'allineamento.

## Accuratezza e limiti dichiarati

- Rhubarb `phonetic` è language-independent ma può essere meno preciso del riconoscitore inglese. È un primo pass automatico, non una certificazione del sync.
- OpenFaceFX non riconosce di nuovo il parlato in questa pipeline: importa le cue Rhubarb e aggiunge coarticolazione. Questo evita due analisi concorrenti e conserva la traccia di provenienza.
- `TIMECODED_ENGINE_OUTPUT_NOT_VISUALLY_APPROVED` significa che la timeline è stata calcolata; non significa che l'animazione sia già renderizzata o approvata.
- Per una produzione precisa, controllare manualmente i nomi propri, i ticker, le sigle e le battute COMBO; salvare le correzioni come cue editabili, non alterare il file audio originale.

## Licenze

Rhubarb Lip Sync e OpenFaceFX sono pubblicati con licenza MIT nei rispettivi repository. Se si redistribuiscono copie o parti dei software, conservare le notice/copyright richieste e verificare le licenze delle dipendenze e delle versioni effettivamente adottate. I file cue e le timeline generate restano asset di produzione del progetto; mantenere una nota di provenienza nel manifest.

## Test

```bash
python -m unittest tests.test_animation_lipsync_bridge -v
```

I test validano parsing, ordinamento dei timestamp, campionamento e clock dei frame senza installare i motori esterni né scaricare modelli.
