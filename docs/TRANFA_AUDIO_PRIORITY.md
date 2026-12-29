# TRANFA — Priorità e piano di produzione audio

**Data:** 28 novembre 2026
**Priorità:** 1 — prima voce da produrre nel progetto SIMULazionario
**Stato:** AUDIO_PENDING — NOT_APPROVED

## Perché viene prima

La TRANFA possiede già una battuta breve, standardizzata e invariabile, riutilizzabile in tutti i casi di ribasso rilevante e verificato. È quindi il primo asset vocale da completare: una singola registrazione approvata potrà essere riutilizzata ogni volta che si attiva DOWN.GIF.

## Testo canonico

«ANCHE VOI PRENDETE LA SCOPPOLA CON ME SU QUESTO TITOLACCIO?»

Non aggiungere ticker, nome del titolo o altre parole. Il testo deve rimanere identico in ogni utilizzo.

## Specifica della voce

- Italiano naturale, pulito e facilmente comprensibile.
- Timbro caldo, morbido e accogliente.
- Nessuna inflessione inglese; nessuna inflessione brianzola imposta.
- Identità vocale autonoma, distinta da Elena.
- Interpretazione ironica e complice, con energia controllata.
- Nessun voice cloning del campione Janet: il file originale è soltanto un riferimento timbrico e deve rimanere intatto.

## Piano tecnico aggiornato

La prima prova sarà eseguita in locale su Google Colab con GPU T4, con un modello open-source e senza fornire alcun audio di riferimento.

1. **Prima prova: Chatterbox Multilingual V3.** Il model card dichiara 23 lingue, incluso l'italiano, e un modello da 500M parametri. La generazione standard può essere eseguita senza audio prompt; per TRANFA è obbligatorio usare questa modalità, così da non clonare né imitare il campione Janet. Il progetto dichiara licenza MIT. I file generati incorporano un watermark audio impercettibile: annotarlo nell'archivio e non tentare di rimuoverlo.
2. **Kokoro-82M: riserva, non prima scelta.** Pur elencando voci italiane, è presente una segnalazione aperta di un difetto che tronca l'audio italiano a 0,3 secondi. Non usarlo finché il difetto non risulta risolto e verificato.
3. **F5-TTS italiano: non selezionato per la prima prova.** Il checkpoint italiano comunitario elenca una licenza CC BY-NC 4.0 per il modello/dati: non adottarlo per un progetto pubblico o potenzialmente commerciale senza una verifica dei diritti e delle condizioni d'uso.

La selezione definitiva non si basa sul nome del modello: decide l'ascolto della frase completa, verificando pronuncia italiana, naturalezza, timbro, ritmo, intelligibilità e artefatti. Non assumere che il supporto dichiarato per l'italiano garantisca una resa adeguata.

## Regole di esclusione e conservazione

- Non interrogare né utilizzare i servizi esclusi dall'autore.
- Non attivare prove a pagamento, abbonamenti o upgrade.
- Non clonare la voce di riferimento.
- Non sovrascrivere campioni originali o varianti precedenti.
- Ogni generazione deve avere nome e versione propri.
- Conservare WAV, parametri, versione del modello e rapporto di verifica.

## Verifica obbligatoria prima della consegna

Per ogni variante controllare:
- file presente e leggibile;
- formato WAV PCM;
- frequenza di campionamento e numero di canali registrati;
- durata e assenza di silenzi anomali o clipping;
- corrispondenza esatta della frase;
- ascolto integrale per pronuncia, naturalezza e artefatti.

L'audio rimane NOT_APPROVED fino all'ascolto e all'approvazione dell'autore.

## Ordine di lavoro

1. Completare l'audio standard della TRANFA.
2. Far ascoltare e approvare la variante scelta.
3. Archiviare il master approvato e una copia di distribuzione senza alterare il master.
4. Solo dopo passare alle voci degli altri personaggi.


## Variante generata e archiviata — V01

- **File:** `assets/characters/LA_TRANFA_DI_SPADE/audio/TRANFA_DOWN_V01_CHATTERBOX_V3.wav`
- **Modello:** Chatterbox Multilingual V3, generazione standard senza audio di riferimento.
- **Testo richiesto:** «ANCHE VOI PRENDETE LA SCOPPOLA CON ME SU QUESTO TITOLACCIO?»
- **Dimensione registrata:** 147.884 byte.
- **Blob SHA Git:** `d56647deaccaaa242663c1bc6ba7821c9dff4d0f`
- **Commit di archiviazione:** `d56647deaccaaa242663c1bc6ba7821c9dff4d0f`
- **Stato:** ARCHIVED — NOT_APPROVED.
- **Verifica repository:** file recuperato nuovamente da GitHub; SHA del blob coincidente con quello restituito al caricamento.

Questa è una variante candidata archiviata, non ancora un master approvato. L'ascolto e l'approvazione dell'autore restano obbligatori. Non sovrascrivere questo file: eventuali correzioni devono essere salvate come nuove versioni.


## Esito ascolto autore — V01 rifiutata

- **Esito:** REJECTED — voce percepita come maschile.
- **Motivo dichiarato dall'autore:** «la voce sembra maschile».
- **Conseguenza:** V01 resta conservata come prova storica, ma non è approvata, non è il master e non deve essere usata nel prodotto.
- **Correzione obbligatoria per le prossime prove:** ottenere una voce chiaramente femminile all'ascolto, non semplicemente morbida o accogliente. La femminilità del timbro deve essere evidente anche senza conoscere il personaggio. Mantenere italiano naturale, caldo, morbido, intelligibile e interpretazione ironica/complice.
- **Regola di collaudo:** scartare qualsiasi variante che all'ascolto sembri maschile o ambigua; non promuoverla sulla base dei soli parametri tecnici. Salvare ogni nuova prova con un nome/versione distinto, senza sovrascrivere V01.

**Stato della V01: ARCHIVED — REJECTED (MASCULINE-SOUNDING).**
**Stato della voce TRANFA: NOT_APPROVED — nuova prova femminile necessaria.**
