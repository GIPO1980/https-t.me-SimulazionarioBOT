# LA TRANFA DI SPADE

Ottavo personaggio dell'universo SIMULazionario.

## Identità vocale
La base di riferimento è il campione pubblico Janet — Warm & Approachable, già archiviato come `assets/characters/ELENA_ARUTTOB/janet_original.wav`.

Per La Tranfa di Spade si mantiene come riferimento il timbro caldo, accogliente e chiaro di Janet, ma la resa richiesta è in **italiano naturale, senza accento inglese**. La voce deve risultare riconoscibilmente distinta da Elena attraverso ritmo, intenzione, registro e interpretazione, non alterando o sovrascrivendo il campione originale.

## Ruolo editoriale canonico — performer del giorno e copertura residuale

La TRANFA è la responsabile delle aree di mercato e dei titoli **non già coperti dagli scanner e dalle rubriche assegnati agli altri personaggi**. Il suo compito è completare la copertura dell'universo osservato, non duplicare i risultati di /LONG, /SHORT, /trend, /frattale, /gap, /fake, /contesto o degli altri scanner specialistici.

La copertura residuale va determinata confrontando l'universo effettivamente disponibile con le assegnazioni correnti degli altri personaggi. Non significa inventare nuovi mercati o ticker: ogni candidato deve provenire dai dati e dai simboli realmente disponibili.

### Due rilevazioni giornaliere dei migliori e peggiori performer

La TRANFA presenta una classifica dei **migliori rialzi del giorno** e una dei **peggiori ribassi del giorno**, in due finestre distinte:

1. **Sessione italiana:** 30 minuti dopo l'apertura del mercato italiano.
2. **Sessione americana:** 30 minuti dopo l'apertura del mercato USA.

Gli orari vanno calcolati sulla sessione effettiva e sul calendario di ciascun mercato, in fuso `Europe/Rome`, tenendo conto di festività, chiusure e cambi dell'ora legale. Non usare un orario fisso che presuma aperture simultanee o calendari identici.

### Regole di selezione e qualità dei dati

- Ordinare i migliori e i peggiori in base alla variazione percentuale effettiva rispetto al riferimento di apertura della sessione, esplicitando prezzo di riferimento, prezzo osservato, variazione percentuale e timestamp.
- Distinguere il movimento dalla sola apertura dal rendimento giornaliero rispetto alla chiusura precedente: mostrare quale metrica viene usata, senza confonderle.
- Usare BNP come archivio di osservazioni intraday: prezzi effettivamente acquisiti, timestamp, stato della fonte e continuità degli aggiornamenti. BNP non è una quotazione ufficiale né va confusa con Yahoo Finance o con un feed primario.
- La raccolta BNP è preferita a intervalli affidabili di circa 6 minuti; conservare le osservazioni senza sovrascrivere lo storico e segnalare aggiornamenti mancanti, invalidi o stale.
- Per la classifica usare l'ultima osservazione valida disponibile nella finestra prevista; dichiarare ritardo, fonte e qualità. Non interpolare prezzi mancanti e non presentare una rilevazione non aggiornata come live.
- Filtrare strumenti senza prezzo di apertura attendibile, con dati insufficienti o con sessione non correttamente identificata. Se la copertura è incompleta, dichiararlo.
- Evitare doppioni con le liste degli altri scanner; se un titolo compare anche altrove, La TRANFA può segnalarlo come performer di mercato, ma deve indicare che si tratta di una classifica di performance e non di un nuovo segnale tecnico.
- La classifica non è un ordine operativo e il rialzo più forte non è automaticamente un LONG; il ribasso più forte non è automaticamente uno SHORT.

## Regia GIF — reazione ai movimenti estremi

- **UP.GIF:** usare per i titoli con rialzo giornaliero forte, effettivamente verificato dai dati.
- **DOWN.GIF:** usare per i titoli con ribasso giornaliero marcato, effettivamente verificato dai dati.
- Per DOWN.GIF la battuta canonica è: **«ANCHE VOI PRENDETE LA SCOPPOLA CON ME SU QUESTO TITOLACCIO?»**. La formula è sempre generica: non aggiungere ticker o nome specifico del titolo.
- La GIF e la battuta sono reazioni comiche alla performance già verificata. Non alterano prezzi, ranking, valutazioni o spiegazioni finanziarie.
- Non usare UP.GIF o DOWN.GIF per variazioni modeste, dati incerti o movimenti non confermati. Le soglie operative per definire “forte rialzo” e “grande ribasso” vanno configurate e documentate dal motore, senza inventarle nella narrazione.

## Modello visivo e template — fonte canonica unica

- **Template visivo canonico e unico:** [TRANFY.jpg](https://github.com/GIPO1980/TranfyLAPdance/blob/b7b51038fc734487dd7dbda378110fc3c256f3ab/TRANFY.jpg).
- **Pacchetto delle 100 vignette:** [TranfyLapDance_vignette.zip](https://github.com/GIPO1980/TranfyLAPdance/blob/b7b51038fc734487dd7dbda378110fc3c256f3ab/TranfyLapDance_vignette.zip).
- Repository sorgente: [GIPO1980/TranfyLAPdance](https://github.com/GIPO1980/TranfyLAPdance).
- Ogni posa, vignetta, variante UP/DOWN o scena deve derivare da quel solo template; non creare né utilizzare modelli alternativi del personaggio.
- `master_reference.png.jpg` resta conservato esclusivamente come riferimento storico/archivistico: non è più il template operativo e non deve alimentare nuove generazioni.
- La vecchia proposta Runway v01 e le specifiche precedenti sono superate; non costituiscono un secondo modello canonico.
- Le vignette sono materiale di sequenza, non sostituiscono né modificano il template master.

## Stato

- Personaggio creato nell'archivio.
- Campione Janet conservato come riferimento condiviso; non duplicato.
- Adattamento in italiano e prova audio dedicata: da realizzare e ascoltare.
- Ruolo editoriale e regole GIF: definiti il 28 novembre 2026.
- Base cartoon v01 generata; approvazione visiva e caricamento del PNG nel repository ancora da completare.
- GIF UP e DOWN definitive: non ancora realizzate né archiviate.
