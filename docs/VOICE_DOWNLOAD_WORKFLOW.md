# SIMULazionario — Procedura riutilizzabile per scaricare e provare voci

Questa è la procedura standard per preparare prove vocali dei personaggi in Google Colab, anche da Android. Ogni personaggio e ogni variante devono restare separati.

## Parametri operativi standard

- Ambiente: Google Colab; GPU T4 solo se il modello di generazione la richiede. Piper è CPU-friendly e non richiede GPU.
- Directory: `/content/SIMULAZIONARIO_AUDIO/<PERSONAGGIO>/`.
- Download: scaricare solo file mancanti o di dimensione non valida; usare file temporanei `.part`, timeout, retry e rinomina solo a download completo.
- Installazione: non reinstallare PyTorch o pacchetti già presenti; installare il solo pacchetto mancante.
- Output: WAV separato e versionato; mai sovrascrivere originali o varianti precedenti.
- Verifiche minime: esistenza, dimensione, WAV leggibile, durata, sample rate, canali, subtype e riproduzione integrale.
- Ascolto/approvazione: lo stato resta `NOT_APPROVED` fino all'ascolto e all'approvazione esplicita dell'autore.
- Archivio: conservare modello, configurazione, testo esatto, parametri, output e nota di esito.

## Prova corrente TRANFA — Paola/Piper

- Personaggio: LA TRANFA DI SPADE.
- Testo esatto: «ANCHE VOI PRENDETE LA SCOPPOLA CON ME SU QUESTO TITOLACCIO?»
- Modello di riferimento: `it_IT-paola-medium` dal repository `rhasspy/piper-voices`.
- Sample rate dichiarato dal modello: 22.050 Hz.
- File modello: `it_IT-paola-medium.onnx` (circa 63,2 MB) e relativo `.onnx.json`.
- Uso: soltanto campione per valutare la voce di riferimento; non è ancora la voce finale TRANFA e non autorizza clonazione di Janet.
- Nome output prova: `TRANFA_DOWN_PAOLA_REFERENCE_V01.wav`.
- Stato: `PENDING_USER_LISTENING — NOT_APPROVED`.

## Regole per gli altri personaggi

1. Prima di generare, recuperare dal rispettivo file `VOICE.md` la battuta esatta e la direzione vocale del personaggio.
2. Non riutilizzare automaticamente il testo della TRANFA per altri personaggi.
3. Scegliere una voce/modello adatto alla lingua e al genere vocale richiesto; non dedurre la resa reale dal nome del modello.
4. Fare prima un breve campione con la battuta reale del personaggio, così l'autore valuta timbro, genere percepito, accento e interpretazione sul testo effettivo.
5. Se il campione non è approvato, conservarlo come prova rifiutata e creare una nuova versione, senza sovrascrivere.
6. Solo dopo l'approvazione del campione passare a eventuali pipeline di generazione più complesse o al condizionamento vocale consentito dalle specifiche del personaggio.

## Codice Colab — prova TRANFA Paola

Il codice operativo aggiornato è fornito nella conversazione associata a questa specifica. La voce Paola è una candidata da ascoltare, non una garanzia di resa femminile: decide l'ascolto dell'autore.
