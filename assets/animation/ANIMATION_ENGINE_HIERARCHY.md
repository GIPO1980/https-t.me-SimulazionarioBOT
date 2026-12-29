# SIMULazionario — gerarchia canonica del motore di animazione

**Documento di riferimento unico per scegliere il flusso.** In caso di istruzioni generiche o descrizioni discordanti nei singoli workflow, prevalgono le regole di questo documento. Le specifiche tecniche dei singoli provider restano valide per i dettagli di implementazione, ma non possono cambiare la gerarchia.

## 1. Principio architetturale

**Sync è il motore centrale di orchestrazione; non è un provider di generazione.** Gestisce profilo del personaggio, master autorizzato, audio, timeline comune, cue, occhi, bocca, espressioni, gesti, camera, compositing, manifest e controlli. I provider sono moduli intercambiabili scelti in base al tipo di risultato richiesto.

Non esistono pipeline indipendenti per ogni personaggio: esiste un solo motore e ogni personaggio fornisce il proprio profilo estetico, master, calibrazioni e voce canonica.

## 2. Gerarchia decisionale: prima il risultato richiesto

La scelta si fa per **tipo di input e risultato**, non con una classifica universale di modelli.

| Priorità di instradamento | Input e obiettivo | Flusso canonico | Cosa non fare |
|---|---|---|---|
| A — Ritratto parlante rapido | **Una sola immagine master + audio originale**; serve un personaggio che parli | Provider audio-driven single-image. Primo candidato gratuito/open-source da provare: **SadTalker**; valutare altri provider compatibili solo dopo test reale. | Non chiedere 20 frame. Non promettere occhi/testa animati o sync perfetto prima del render e QA. |
| B — Sequenza fotografica fedele | 4, circa 20 o più immagini già definite, da rispettare in ordine | Storyboard canonico + renderer deterministico `build_combo.py` (Pillow/OpenCV + FFmpeg), audio agganciato al frame-evento. | Non sostituire la sequenza con un generatore che reinterpreta o riordina le immagini. |
| C — Movimento da video guida | Immagine sorgente + **video guida** per trasferire posa/espressione/movimento | **LivePortrait** come provider di motion transfer. | Non presentarlo come soluzione audio-only: il video guida è un input distinto dall'audio. |
| D — Movimento generativo da immagine | Immagine + prompt per movimento/scena, senza requisito di lip-sync fonetico | **LTX/Colab** o compositing controllato, in base a hardware e controllo richiesto. | Non dichiarare sincronizzazione labiale solo perché il video contiene movimento della bocca. |
| E — Ritratto parlante con budget autorizzato | Una immagine + audio; provider premium accettato | **Hedra Character-3**, solo dopo stima live e autorizzazione esplicita al costo. | Mai inviare job a pagamento automaticamente; mai confondere crediti Studio con wallet API. |

### Precisazioni sui candidati

- **SadTalker:** candidato diretto per il caso una foto + audio → talking head. È il primo test da tentare per il percorso rapido gratuito/open-source, ma l'esecuzione reale dipende da ambiente, GPU, demo e disponibilità. Una demo ospitata può avere code, limiti, login o watermark: verificare, non presumere.
- **MuseTalk:** candidato da valutare per lip-sync su sequenze video/frame già animate o preparate. Non viene assunto come sostituto automatico di SadTalker nel caso strettamente una singola immagine → testa parlante completa, finché non supera una prova equivalente.
- **Hedra Character-3:** provider opzionale a pagamento. L'adapter è presente, ma la presenza del codice non equivale a una generazione autenticata o riuscita.
- **LivePortrait:** trasferisce movimento da un video guida; non è il percorso audio-only.
- **LTX/Colab:** generazione di movimento da immagine, non certificazione automatica del parlato.
- **Adobe Express:** strumento complementare/manuale, non provider centrale né API automatizzabile già integrata.
- **Wav2Lip:** non abilitare nel flusso di produzione finché licenza e condizioni d'uso per il contesto previsto non sono state chiarite.

## 3. Regole di precedenza e conflitti

Applicare questo ordine, senza eccezioni implicite:

1. **Identità e asset canonici:** il master approvato del personaggio e la voce originale prevalgono su ogni output generativo. Mai sovrascriverli.
2. **Specificità del risultato:** una singola foto parlante segue A; una sequenza numerata da rispettare segue B; un video guida segue C. Non mescolare i flussi solo perché un provider supporta più input.
3. **Sync centrale:** ogni flusso passa dal contratto comune di profilo, timeline, audio, camera, manifest e quality gate.
4. **Costo e licenza:** prima provider gratuito/open-source realmente utilizzabile; provider a pagamento solo con stima e consenso esplicito; licenza non chiara significa provider non approvato.
5. **Verifica:** nessun output è considerato riuscito solo perché il job termina o il test software è verde.
6. **Camera e montaggio:** il labiale va controllato prima su primo piano statico; zoom, transizioni e montaggio si applicano dopo il controllo del sync.
7. **Export:** MP4 finale SIMULazionario a 640×360, H.264/AAC (360p). Conservare separatamente output nativo/intermedi quando utili per audit.

## 4. Regole universali per una foto esistente

Quando è sufficiente far parlare un personaggio:
- recuperare dal repository la **foto master approvata** e l'audio già archiviato; non chiedere un nuovo upload se gli asset esistono;
- usare una sola immagine iniziale e il file audio originale;
- non richiedere 20 fotogrammi come prerequisito;
- creare copie di lavoro, senza modificare il master né i byte dell'audio;
- lasciare che il provider generi solo i movimenti che dichiara di supportare;
- verificare bocca, occhi, testa, identità, durata, audio e deriva A/V;
- conservare log, parametri, versione modello, licenza/condizioni e hash degli input/output.

La frase “bocca, occhi e testa in perfetta sincronia” è un obiettivo qualitativo, non una garanzia tecnica. La clip è dichiarabile verificata solo dopo ispezione reale.

## 5. Sequenze e template evolutivi

Le sequenze già stabilite restano canoniche e non vengono rimpiazzate dal percorso a immagine singola:
- **Fernan COMBO_ODDIOO:** storyboard evolutivo a 4 fasi/frame chiave, con il frame-evento della rottura e i quattro swing specificati; montaggio deterministico e audio originale.
- **Fernan “CHE FINE CHE HAI FATTO MAMMA MIA OH”:** sequenza più ampia (circa 20 frame) distinta dalla prima combo; non riutilizzare automaticamente le pose di ODDIOO.
- Le altre combo mantengono le rispettive specifiche e non ricevono parole, gesti o audio attribuiti per supposizione.

Il percorso A non cancella né sostituisce storyboard e sequenze richiesti. È una scorciatoia per il solo caso “ritratto parlante”.

## 6. Standard tecnico e protezione degli asset

- Output finale: MP4 640×360, H.264 video + AAC audio.
- Audio: usare il master originale `COMBO_*`; nessuna sostituzione o sintesi automatica.
- Immagini: originali immutabili; tutte le modifiche su working copies e varianti versionate.
- Rendering locale/Colab: preferire strumenti gratuiti e open-source; non presumere GPU disponibile.
- Cache e manifest: associare render a hash di immagine, audio, modello/provider e parametri, così da evitare rigenerazioni inutili.
- Non archiviare un risultato come master canonico finché non è approvato.

## 7. Stati ufficiali: significato non intercambiabile

| Stato | Significato |
|---|---|
| SPECIFICATO | Regola o movimento descritto. |
| ASSET_READY | Immagine master e audio sorgente verificati e disponibili. |
| PROVIDER_READY | Adapter/configurazione disponibili; non prova che il provider sia stato eseguito. |
| GENERATED | File generato e recuperato. |
| TECH_VERIFIED | Codec, dimensioni, durata, audio, frame count e integrità controllati. |
| SYNC_VERIFIED | Lip-sync/timing e deriva A/V controllati su clip reale. |
| VISUAL_REVIEWED | Identità, bocca, occhi, testa, continuità e artefatti esaminati visivamente. |
| APPROVED | Revisione umana finale superata; output autorizzato come variante/master di produzione. |

Un test unitario verde dimostra soltanto il comportamento del codice coperto dal test. Non dimostra che un provider remoto abbia generato un video, né che il lip-sync sia corretto. Non saltare stati e non usare “verificato” come sinonimo di “implementato”.

## 8. Stato noto del progetto al momento della stesura

- Sync centrale, timeline multi-traccia, motore bocca preliminare, bridge Rhubarb/OpenFaceFX, camera parametrica e renderer deterministico sono presenti nel repository; il loro stato di implementazione non equivale a una clip parlata approvata.
- L'adapter Hedra v3 è presente e testabile offline; non risulta una generazione Hedra reale autenticata.
- Il percorso SadTalker è stabilito come primo candidato da provare per il ritratto parlante, ma non risulta ancora una clip ErMao generata e verificata.
- LivePortrait resta il test separato con video guida.
- Nessun MP4 di personaggio deve essere segnato GENERATED/TECH_VERIFIED/SYNC_VERIFIED/APPROVED senza il relativo file e i controlli previsti.

## 9. Mappatura narrativa canonica — BLOCCO INVIOLABILE

Questa mappatura è stata stabilita direttamente dall'utente ed è **immutabile**. Nessun assistente, agente, manutentore, processo automatico o documento secondario può modificarla, reinterpretarla, “correggerla”, dedurre un'alternativa o allinearla a una memoria più recente senza una nuova approvazione esplicita dell'utente. In caso di conflitto, questa regola approvata dall'utente prevale su ogni altra nota, cronologia, memoria o documento.

- GIPO → FTSE MIB
- ErMao Vontry → FTSE Italia Mid Cap
- **IVO → S&P 500** (ID: `INDEX_SP500`)
- **Fernan Dalio → Dow Jones** (ID: `INDEX_DOW_JONES`)
- Stefan Inho → Nasdaq Composite
- Elena Aruttob → DAX 40
- George Colombo → EURO STOXX 50
- La Tranfa di Spade → trasversale, senza indice dedicato

**Blocco di modifica:** le assegnazioni sopra riportate sono definitive. Ogni loro variazione richiede una frase di approvazione esplicita dell'utente riferita alla mappatura. Una richiesta generica di consolidamento, pulizia, aggiornamento o correzione del repository non autorizza a modificarle.

Queste associazioni sono metadati narrativi e non modificano dati finanziari o segnali.
---
**Regola finale:** un solo Sync, più provider specializzati; un solo master identitario per personaggio; scelta del flusso in base all'input; nessuna generazione dichiarata riuscita senza file e verifica.
