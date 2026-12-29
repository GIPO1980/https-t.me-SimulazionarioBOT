# Standard — lip-sync automatico da una sola immagine

## Regola prioritaria

Quando l'obiettivo è far parlare un personaggio già esistente, il motore deve provare per primo il percorso **una sola immagine master + file audio originale**. Non richiedere né costruire una sequenza di 20 fotogrammi se il risultato desiderato è una clip parlata generata automaticamente.

Il provider audio-driven può sintetizzare i movimenti di bocca e, secondo il modello, occhi, testa ed espressioni a partire dalla singola immagine. La qualità e le parti del volto effettivamente animate dipendono dal provider: non promettere sincronizzazione perfetta o movimenti specifici prima del controllo del render.

## Flusso obbligatorio

1. Recuperare dal repository l'immagine master approvata del personaggio e il file audio originale già archiviato. Non chiedere un nuovo upload se gli asset sono già disponibili.
2. Verificare che l'immagine sia un ritratto adatto, nitido e con volto visibile; conservare intatto il master.
3. Passare al provider una copia di lavoro dell'immagine e l'audio originale. Non tagliare, normalizzare, tradurre o sostituire l'audio senza una richiesta esplicita.
4. Preferire prima un provider gratuito/open-source utilizzabile senza costi di generazione, ad esempio SadTalker se ambiente e requisiti hardware lo consentono. Le demo ospitate possono avere code, limiti, login o disponibilità variabile: verificare le condizioni effettive prima dell'uso.
5. Hedra Character-3 resta un provider opzionale: eseguire prima la stima e avviare un job a pagamento soltanto con autorizzazione esplicita e flag di conferma. Non confondere i crediti gratuiti di un prodotto con il wallet API.
6. LivePortrait non è un sostituto diretto del percorso foto+audio: normalmente usa un video guida per trasferire il movimento. Se manca un video guida, non presentarlo come lip-sync audio-only.
7. Convertire il risultato approvato nello standard SIMULazionario MP4 640×360, H.264/AAC, mantenendo il master provider e gli intermedi in cartelle di lavoro/varianti separate; non sovrascrivere gli originali.
8. Eseguire il quality gate: audio presente e integro, durata coerente, sincronizzazione labiale nei passaggi iniziali/intermedi/finali, occhi e testa naturali, identità del personaggio preservata, assenza di deformazioni evidenti e verifica della deriva audio/video.
9. Registrare provider, versione/modello, data, licenza/condizioni d'uso, parametri, asset sorgente, hash e risultato del controllo. Distinguere sempre PROVATO, VERIFICATO e APPROVATO.

## Fallback

Se il provider non è disponibile o fallisce il quality gate, non inventare un MP4 riuscito e non dichiarare il lip-sync verificato. Passare al percorso Sync locale (cue labiali temporizzati e compositing controllato) oppure al workflow a fotogrammi già esistente, solo quando serve davvero un movimento specifico o una sequenza narrativa.

## Limite di identità

Un modello generativo può cambiare dettagli del volto, abiti o inquadratura anche partendo da una sola foto. Il blocco identità e il controllo umano restano obbligatori. La singola immagine riduce il lavoro preparatorio, ma non elimina la verifica visiva.
