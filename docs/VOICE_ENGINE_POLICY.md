# Politica ufficiale dei motori vocali — SIMULazionario

**Decorrenza:** 28 novembre 2026
**Ambito:** tutti i personaggi, dialoghi, battute, voice-over, TTS, registrazioni e varianti audio/video.

## Gerarchia obbligatoria

1. **LongCat — prima scelta.** Preferire la soluzione realmente gratuita e verificare prima la disponibilità concreta del modello, della lingua italiana e della modalità richiesta.
2. **Google Colab — ripiego estremo.** Si usa soltanto se LongCat non consente concretamente di completare il lavoro. Prima di passare a Colab, annotare il blocco tecnico di LongCat e scegliere un notebook/modello utilizzabile senza costi.
3. **HeyGen — VIETATO.** Non invocare API, TTS, voice design, cloning, prove, fallback, rigenerazioni o varianti. Non proporlo come alternativa e non inserirlo in nuovi workflow eseguibili.

Nessun acquisto, ricarica, upgrade, credito a pagamento o servizio a pagamento è autorizzato. Non cambiare motore autonomamente e non saltare la gerarchia.

## Stato tecnico LongCat: cosa è verificato e cosa no

- La documentazione API pubblica consultata descrive gli endpoint Chat Completions/Responses/Messages e la lista modelli; **non documenta un endpoint pubblico TTS/audio generation**. Quindi non improvvisare URL o richieste API LongCatS e non inviare richieste di prova che potrebbero consumare quota.

- La documentazione ufficiale di LongCat elenca **LongCatS** fra i modelli impiegati per speech understanding e speech generation. Questo conferma l'esistenza della famiglia speech, ma non basta a dimostrare un endpoint TTS pubblico utilizzabile dal progetto, disponibilità gratuita, supporto italiano o controllo dell'accento.
- Il repository ufficiale [meituan-longcat/LongCat-AudioDiT](https://github.com/meituan-longcat/LongCat-AudioDiT) pubblica codice e pesi per TTS e documenta inferenza CLI/Python. Gli esempi ufficiali di testo sono in cinese; la tabella di benchmark documenta cinese e inglese. **Non presumere che l'italiano sia supportato o di qualità**: serve un test reale d'ascolto.
- LongCat API può prevedere crediti o servizi di prova, ma i termini ufficiali dicono che l'eventuale gratuità dipende da crediti/voucher concessi a discrezione della piattaforma. Non dichiarare l'API gratuita senza aver verificato il saldo e le condizioni dell'account.
- LongCat-AudioDiT locale richiede un ambiente Python e risorse di calcolo adeguate; il telefono Android/Termux non va considerato automaticamente adatto all'inferenza. Prima scelta LongCat resta valida, ma se l'inferenza locale non è praticabile si documenta il limite e si valuta Colab come ripiego estremo gratuito.

Riferimenti ufficiali:
- [LongCat — dichiarazione modelli e scenari](https://longcat.ai/privacy/en/algorithm/)
- [LongCat API — termini e crediti gratuiti](https://longcat.ai/platform/private/)
- [LongCat-AudioDiT — repository ufficiale e istruzioni TTS](https://github.com/meituan-longcat/LongCat-AudioDiT)

## Procedura obbligatoria per ogni voce

1. Consultare prima la scheda del personaggio e preservare le decisioni creative già approvate.
2. Verificare che il percorso LongCat scelto sia disponibile senza costi e che supporti davvero l'italiano.
3. Se la lingua italiana non è documentata, eseguire al massimo un test breve e non sensibile solo quando il percorso è gratuito e concretamente disponibile; ascoltare il file.
4. Se LongCat non è concretamente utilizzabile, registrare errore/limite, data e verifica; soltanto allora passare a Colab gratuito.
5. Non usare campioni vocali di terzi per clonazione senza autorizzazione esplicita. I riferimenti artistici descrivono tratti generali, non autorizzano la replica biometrica della voce.
6. Conservare ogni versione con ID, modello, parametri, testo, file, durata e controllo d'ascolto. Non sovrascrivere versioni precedenti.
7. Dichiarare un asset pronto soltanto se il file esiste, è riproducibile e il suo ascolto è stato effettivamente controllato.

## Decisioni artistiche da preservare

- **ErMao Vontry:** riferimento artistico Murillo già scelto; italiano con inflessione portoghese riconoscibile, carismatico, provocatorio, asciutto e sicuro. «ZERO TITULI!» è una combo/catchphrase, non l'unico intervento del personaggio. Non tentare di clonare o replicare biometricamente una persona reale.
- **Tutti gli altri personaggi:** mantenere le rispettive schede e i campioni originali già approvati. Il cambio di motore non autorizza cambi di casting o riscritture delle identità vocali.

## Test tecnico V01 predisposto

È stato aggiunto il notebook [SIMULazionario_LongCat_AudioDiT_V01.ipynb](../notebooks/SIMULazionario_LongCat_AudioDiT_V01.ipynb), apribile in [Google Colab](https://colab.research.google.com/github/GIPO1980/simulazionario-bot/blob/main/notebooks/SIMULazionario_LongCat_AudioDiT_V01.ipynb). Esegue un solo test italiano «ZERO TITULI!» con il checkpoint ufficiale 1B, senza campioni di terzi, API key o servizi a pagamento. Il notebook non è stato eseguito nella sessione Colab dell'utente: nessun WAV è ancora stato creato o approvato. È un test di fattibilità, non una garanzia di accento portoghese/Murillo.

## Stato iniziale

- Nessuna nuova generazione LongCat è dichiarata completata da questa modifica documentale.
- Il test esatto della combo ErMao «ZERO TITULI!» resta da produrre e ascoltare con la gerarchia sopra indicata.
- I registri HeyGen esistenti sono mantenuti soltanto come **storico non operativo**; non costituiscono autorizzazione a chiamare il servizio.
