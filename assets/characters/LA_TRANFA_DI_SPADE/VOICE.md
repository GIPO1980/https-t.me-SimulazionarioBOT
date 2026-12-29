# LA TRANFA DI SPADE — Direzione vocale

## Priorità di produzione

**PRIORITÀ AUDIO N. 1 DEL PROGETTO SIMULazionario.**

La TRANFA precede gli altri personaggi nella produzione audio perché dispone già di una battuta breve, standardizzata, invariabile e destinata a ricorrere in tutti i casi di ribasso rilevante e verificato.

La prima consegna richiesta è un WAV reale, ascoltabile e verificato, pronto per il riutilizzo. Non considerare completato il lavoro sulla base di una specifica, di un notebook preparato o di una generazione soltanto tentata.

## Battuta standard associata a DOWN.GIF

«ANCHE VOI PRENDETE LA SCOPPOLA CON ME SU QUESTO TITOLACCIO?»

La frase è fissa e generica. Non inserire né pronunciare ticker, nome del titolo o varianti improvvisate.

## Riferimento timbrico

- Campione: `../ELENA_ARUTTOB/janet_original.wav`
- Nome del riferimento: Janet — Warm & Approachable.
- Il campione originale resta intatto e appartiene all'archivio di Elena.
- È un riferimento timbrico e interpretativo soltanto: non è autorizzato alcun voice cloning.

## Resa desiderata

- Lingua: italiano.
- Accento: italiano naturale e pulito; nessuna inflessione inglese e nessuna inflessione brianzola imposta.
- Timbro: caldo, morbido, accogliente e ben intelligibile.
- Identità: autonoma e distinguibile da Elena attraverso ritmo, intenzione, registro e interpretazione.
- Dizione: vocali e consonanti italiane nitide.
- Interpretazione della battuta: ironica, complice e teatrale quanto basta; comprensibile al primo ascolto, senza urlare né impastare le parole.

## Prima tecnologia da provare

La prima prova tecnica è **Chatterbox Multilingual V3**, usando esclusivamente la generazione standard con voce predefinita del modello: nessun file audio di riferimento e nessun voice cloning. Il modello dichiara supporto per l'italiano e genera senza prompt vocale. L'output include un watermark audio impercettibile. La qualità effettiva della voce italiana deve comunque essere valutata ascoltando il WAV prodotto.

## Regole tecniche e di tutela

1. Non clonare la voce del campione di riferimento.
2. Non modificare, sovrascrivere o sostituire `janet_original.wav`.
3. Usare soltanto strumenti e modelli alternativi esplicitamente ammessi dall'autore; i servizi esclusi dall'autore non devono essere interrogati né utilizzati.
4. Preferire una pipeline riproducibile e gratuita, eseguibile localmente o in Colab con GPU T4.
5. Conservare ogni prova come variante separata; non sovrascrivere un audio precedente.
6. Verificare esistenza, formato, durata, frequenza di campionamento e ascoltabilità del WAV prima di dichiararlo pronto.
7. L'approvazione finale della voce spetta all'autore dopo l'ascolto.

## Procedura di consegna

- Generare prima la frase standard DOWN, senza ticker.
- Produrre una o più varianti con nomi versionati.
- Controllare che il testo pronunciato corrisponda esattamente alla battuta canonica.
- Verificare qualità, intelligibilità, pronuncia italiana e assenza di artefatti evidenti.
- Archiviare WAV originale generato, parametri, modello/versione, istruzioni di riproduzione e nota di verifica.
- Mantenere lo stato NOT_APPROVED finché l'autore non ascolta e approva.

**Stato: PRIORITY_1 — AUDIO_PENDING — NOT_APPROVED.**


## Esito della prima prova V01

La variante `TRANFA_DOWN_V01_CHATTERBOX_V3.wav` è stata ascoltata dall'autore e **rifiutata perché la voce sembra maschile**. Il file va conservato esclusivamente come prova storica: non è un master approvato e non deve essere utilizzato.

### Requisito aggiuntivo vincolante per le prossime prove

La voce deve risultare **chiaramente femminile all'ascolto**, non soltanto calda, morbida o accogliente. Se il risultato sembra maschile o ambiguo, la variante va scartata. Ogni nuova generazione deve essere una versione separata; V01 non va sovrascritta.

**Stato: PRIORITY_1 — VOICE_NOT_APPROVED — V01_REJECTED_MASCULINE_SOUNDING.**


## Procedura riutilizzabile per prove vocali

La procedura comune di download, verifica, versionamento e approvazione delle voci è documentata in `docs/VOICE_DOWNLOAD_WORKFLOW.md`. Per la prova Paola/Piper usare esclusivamente la battuta DOWN della scoppola; il WAV di riferimento resta un campione da ascoltare, non una voce approvata.
