# FERNAN DALIO — SYNC CATALOG / CANTIERE VOCE

Versione archivio incrementale: indicizzazione canonica dei cue, non certificazione di audio/labiale già renderizzato.

## Identità e regole
- Personaggio: FERNAN DALIO; direzione recitativa approvata: **voce ansiosa**, apprensiva e tesa, intelligibile, con intensità modulata.
- I campioni originali non si modificano né si sostituiscono.
- Vietato assegnare file o identità vocali della TRANFA a Fernan.
- Nessuna battuta nuova diventa canonica senza approvazione.
- Non usare «Che fine che hai fatto…» per NO TRADE, scanner vuoti o assenza di risultati: «ZERO TITULI!» e tale gag sono esclusiva di ErMao.

## Fonti audio archiviate
| Source ID | File sorgente | Uso | Stato archivio |
|---|---|---|---|
| fernand_oddioo | COMBO_ODDDIOO.mp3 | «ODDDIOO!!» — allarme verificato | SOURCE_PRESENT; originale immutabile |
| fernand_che_fine | COMBO_che fine che hai fatto mamma mia oh!.mp3 | «Che fine che hai fatto, mamma mia oh!» — delusione/compassione narrativa | SOURCE_PRESENT; originale immutabile |

## Combo video registrata — instradamento esclusivo
- **Asset ID:** `FERNAN_DALIO_COMBO_CHE_FINE_MAMMA_MIA_V1`.
- **Manifest:** `ANIMATIONS/02_CHE_FINE_CHE_HAI_FATTO_MAMMA_MIA_OH/combo_manifest.json`.
- **Video:** `fineMammaMiaOkDalio.mp4` (attualmente nella root del repository; il manifest ne dichiara il percorso canonico).
- **Instradamento:** `SYNC_SCENE_ROUTER` → `PLAYBACK_ONLY`; nessun provider generativo e nessun motore di lip-sync esterno.
- **Esclusività:** MP4 e audio incorporato costituiscono un'unica clip. Disabilitare audio esterno, voice-over duplicato, mouth/eyes/expression/gesture/camera overlay e rigenerazione parallela.
- **Trigger:** solo delusione/compassione narrativa pertinente; mai NO TRADE, scanner vuoto, dato mancante o errore generico.
- **Verifica:** presenza GitHub confermata; codec, durata, sync A/V e riproduzione Telegram ancora da collaudare. Non equivale ad APPROVED.

## Cue da indicizzare
| Cue ID | Testo / cue | Trigger | Stato audio |
|---|---|---|---|
| fernand_oddioo | ODDDIOO!! | Notizia/contesto realmente allarmante | SOURCE_PRESENT |
| fernand_che_fine | Che fine che hai fatto, mamma mia oh! | Delusione/compassione narrativa; esclusi NO TRADE e scanner vuoti | SOURCE_PRESENT + PRE_RENDERED_MP4 (PLAYBACK_ONLY) |
| fernand_stella | Stella | Stellantis favorevole, dati confermati | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |
| fernand_zella | Zella | Stellantis ribassista, dati confermati | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |
| fernand_che_zella | Che ZELLA! | Stellantis molto negativa, dati confermati | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |
| fernand_bagnarola | La BAGNAROLA | Fincantieri negativa | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |
| fernand_finca | FINCA! | Fincantieri positiva | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |
| fernand_buzzi_webuild_cantieri | Battute narrative in PHRASES.md | Colore narrativo; mai attribuire commesse o notizie non verificate | TEXT_CUE_ONLY; AUDIO_NOT_RECORDED |

## Regola anti-conflitto per combo già renderizzate
1. Selezionare la clip tramite `asset_id` e manifest; non inviare la stessa richiesta a LTX, SadTalker, LivePortrait, MuseTalk, Hedra o altri provider.
2. La clip MP4 è l'unico proprietario di video, bocca, occhi, espressione, gesti, camera e audio per tutta la sua durata.
3. Sync orchestra soltanto selezione, posizione nella scena e tagli prima/dopo; non sovrappone tracce animate o audio esterni.
4. Le tracce del motore comune si riattivano solo dopo la fine della clip e un nuovo segmento di timeline.
5. In caso di asset o manifest mancanti/incoerenti, fallire in modo chiuso: non ripiegare automaticamente su un provider generativo.

## Procedura Sync
1. Conservare il file audio sorgente e calcolarne hash/durata quando il cantiere locale lo importa.
2. Generare cue temporizzati con il bridge Rhubarb/OpenFaceFX previsto dal repository.
3. Salvare intermedi e output (rhubarb_cues.json, openfacefx_track.json, mouth_frames.json) in area di build, mai sopra i campioni.
4. Stati: AUDIO_READY → CUES_READY → LIPSYNC_CHECKED → CAMERA_READY → RENDER_VERIFIED → APPROVED.
5. Se la frase non ha audio dedicato, non sintetizzare né segnare come pronta: lasciare TEXT_CUE_ONLY.
6. Il test statico di primo piano e la verifica visiva sono necessari prima di dichiarare sync o approvazione.

## Limite operativo
Questo file è la specifica versionata nel repository. Non attesta che la cartella Sync locale sul telefono Android sia stata aggiornata o che i cue siano stati renderizzati; la sincronizzazione sul dispositivo richiede che il workflow locale acquisisca il commit.
