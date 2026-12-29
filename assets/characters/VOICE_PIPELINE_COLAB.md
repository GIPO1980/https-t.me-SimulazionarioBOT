# Laboratorio Colab per le voci originali

Notebook: [SIMULazionario_sviluppo_voci_originali.ipynb](../notebooks/SIMULazionario_sviluppo_voci_originali.ipynb)

Apri direttamente in Colab: https://colab.research.google.com/github/GIPO1980/simulazionario-bot/blob/main/notebooks/SIMULazionario_sviluppo_voci_originali.ipynb

## Personaggi iniziali
- **Elena Aruttob** — riferimento esterno già registrato in `VOICE.md`; italiano con inflessione brianzola naturale, chiarezza e autorevolezza.
- **ErMao Vontry** — riferimento esterno già registrato in `VOICE.md`; italiano con accento portoghese marcato ma comprensibile, presenza carismatica e assertiva.

## Cosa fa
1. Prova a recuperare le caption testuali pubblicamente disponibili dai due link.
2. Permette di caricare in sessione Colab file audio che l'utente è autorizzato a utilizzare.
3. Calcola misure tecniche descrittive dei file audio; non pretende di dedurne identità, accento o personalità.
4. Estrae frasi candidate dalle caption, da correggere manualmente.
5. Esporta profili vocali in bozza e un archivio ZIP locale.

## Limiti deliberati
- Non scarica le tracce audio dai video.
- Non crea cloni vocali né imita voci riconoscibili di persone reali.
- Non genera audio TTS: la scelta e l'integrazione di un provider avverranno dopo la validazione dei profili.
- Non carica registrazioni o risultati automaticamente su GitHub.
- Le caption potrebbero non essere disponibili o corrette.

## Avvio
Aprire il notebook in Colab, eseguire le celle dall'alto verso il basso e, se si dispone di una registrazione autorizzata, caricarla nella cella dedicata. L'esecuzione effettiva in Colab deve essere fatta nella sessione dell'utente: la connessione GitHub consente di archiviare il notebook ma non dà accesso al browser/sessione Colab già aperta.
