# SIMULazionario — produzione video riutilizzabile

Questa cartella raccoglie gli strumenti comuni che rendono ripetibile la produzione, indipendentemente dal provider AI usato per generare le clip.

## Flusso

1. **Preflight:** verifica repository, notebook, adapter e master dei sette personaggi.
2. **Recupero:** aggiorna il clone GitHub e riusa cache persistenti su Google Drive.
3. **Rendering:** genera soltanto gli shot mancanti; ogni fase registra stato e output nel manifest.
4. **Voce:** associa un file audio autorizzato al personaggio e alla battuta; nessun file vuoto o voce segnaposto viene considerato completato.
5. **Montaggio:** mux audio/video e concatena le scene con FFmpeg.
6. **Quality gate:** verifica container, presenza tracce, durata, dimensioni e checksum; controllo visivo e ascolto restano necessari.
7. **Consegna:** esporta MP4 finale, manifest e log in Drive.

## Ripresa dopo disconnessione

ProductionManifest salva atomicamente production_manifest.json. Una fase è riutilizzabile solo se il manifest la marca complete e gli output richiesti esistono ancora. Se un file è scomparso, la fase torna da eseguire.

Esempio Colab:

    from assets.production.pipeline import ProductionManifest, preflight
    report = preflight(REPO, require_gpu=False)
    print(report)  # preflight non impone una GPU; Colab rileva l'acceleratore separatamente
    manifest = ProductionManifest(OUT_DIR / "production_manifest.json")
    if not manifest.is_complete("render_gipo", [OUT_DIR / "gipo.mp4"]):
        manifest.set_stage("render_gipo", "running")
        # Eseguire qui l'adapter di rendering già presente nel notebook.
        manifest.set_stage("render_gipo", "complete", [OUT_DIR / "gipo.mp4"])

## Audio

mux_audio_video() inserisce una traccia audio reale in un MP4 già renderizzato. Richiede FFmpeg nel runtime. Il modulo non sintetizza voci e non clona campioni: la generazione delle sette voci richiede un provider TTS autorizzato e successiva approvazione d'ascolto. I campioni OPUS già presenti restano riferimenti da verificare, non voci definitive approvate.

Non salvare chiavi API, token Google o registrazioni private nel repository pubblico. Conservare audio privato su Drive con accesso ristretto e committare in GitHub soltanto manifest non sensibili e checksum.

## Connessione automatica: limiti reali

Il notebook riusa il mount Drive già autorizzato e ne verifica l'accesso; se la sessione è nuova o il consenso è scaduto, richiama la normale autorizzazione OAuth di Colab. Non può ottenere il consenso al posto dell'utente né creare una sessione GPU in background. Il notebook rileva qualsiasi GPU NVIDIA disponibile senza fissare il modello T4; senza GPU esegue soltanto le fasi CPU-safe e salta il rendering AI, senza scaricare i modelli pesanti. Google controlla disponibilità e durata delle risorse.

## API

- preflight(repo_dir, require_gpu=False)
- ProductionManifest(path).is_complete(stage, required_outputs=())
- ProductionManifest(path).set_stage(name, status, outputs=(), detail="")
- mux_audio_video(video, audio, output)
- build_asset_manifest(paths, base_dir)
- sha256_file(path)
