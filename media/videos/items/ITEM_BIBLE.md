# Item Bible — Oggetti di scena SIMULazionario

**Versione:** 1.1
**Data:** 28 novembre 2026
**Stato:** specifica canonica iniziale; gli oggetti descritti come PROPOSTA non sono ancora immagini master generate o approvate.

## 1. Scopo e regole
Questa Bible definisce oggetti di scena, accessori, veicoli e dettagli di costume ricorrenti. Ogni elemento ha un ID stabile e un'associazione narrativa.
- Mantenere forma, colori, proporzioni, scritte e dettagli distintivi uguali tra episodi.
- Le testate parodistiche devono essere chiaramente leggibili come invenzioni comiche SIMULazionario, non come pubblicazioni autentiche.
- Marchi reali richiesti come elemento narrativo (es. BMW) vanno rappresentati senza deformazioni o varianti inventate, quando autorizzato e appropriato.
- Per quotidiani ispirati a testate esistenti, conservare il riferimento satirico e il genere editoriale, ma creare lettering, logo e impaginazione originali: non ricalcare o riprodurre integralmente il marchio o il template protetto della pubblicazione di riferimento.
- Evitare testo casuale generato: testate, titoli, grafici e scritte vanno composti in post-produzione se necessario.
- Non aggiungere o togliere elementi canonici senza registrare la modifica.
- Una descrizione non equivale a un asset grafico creato. Nessun elemento diventa MASTER senza verifica e approvazione dell'utente.

## 2. Stati
- **PROPOSTA:** definizione testuale, da visualizzare/generare.
- **GENERATO — DA VERIFICARE:** prodotto ma non controllato.
- **IN REVISIONE:** necessita correzioni.
- **APPROVATO — MASTER:** riferimento canonico riutilizzabile.
- **ARCHIVIATO:** versione superata conservata per tracciabilità.

Non sovrascrivere un master approvato: creare una nuova versione. Conservare, quando possibile, sia il master pulito dell'oggetto sia le immagini contestuali.

## 3. Scheda standard
Per ogni nuovo oggetto registrare: ID e nome; stato; personaggio associato; funzione narrativa; aspetto/materiali/palette; scritte/loghi/dettagli obbligatori; uso in scena; continuità; varianti consentite/vietate; inquadrature; prompt master; file reference/master, versione e approvazione; note QA.

## 4. Registro iniziale

### ITEM-001 — LeSòle24ore
- **Stato:** PROPOSTA
- **Associato a:** GIPO
- **Tipo:** quotidiano economico-finanziario parodistico.
- **Riferimento:** analogia visiva e nominale molto evidente al quotidiano italiano *Il Sole 24 Ore*.
- **Aspetto obbligatorio:** testata esatta “LeSòle24ore”, ben leggibile; impaginazione da quotidiano economico italiano, colonne, articoli e richiami a mercati e imprese.
- **Tono:** satira finanziaria e giochi di parole; deve risultare una parodia, non una copia editoriale autentica.
- **Uso:** GIPO lo consulta, lo sventola o lo usa come elemento comico durante commenti economici.
- **Continuità:** grafia della testata, gerarchia tipografica e impostazione generale invariabili.
- **Produzione:** applicare la scritta esatta in compositing se il generatore non garantisce testo leggibile.

### ITEM-002 — PorcLeMonde
- **Stato:** PROPOSTA
- **Associato a:** IVO (Donropli Ivo)
- **Tipo:** quotidiano parodistico.
- **Riferimento:** ispirazione riconoscibile al quotidiano francese *Le Monde*, reinterpretata in chiave satirica.
- **Aspetto obbligatorio:** testata esatta “PorcLeMonde”; immediatamente sotto il nome devono comparire **grafici finanziari chiaramente visibili** (linee, candele o andamenti di mercato), integrati nell'impaginazione.
- **Tono:** satira finanziaria e umorismo irriverente; non riprodurre articoli autentici.
- **Uso:** IVO lo legge o lo mostra in camera; testata e fascia dei grafici devono restare visibili e non coperte.
- **Continuità:** grafia della testata e grafici sotto il masthead sono elementi fissi.
- **Produzione:** comporre testata e grafici in post-produzione per garantire leggibilità.

### ITEM-003 — Berlina BMW di Elena
- **Stato:** PROPOSTA
- **Associata a:** ELENA ARUTTOB
- **Tipo:** veicolo ricorrente / entrata in scena.
- **Aspetto obbligatorio:** berlina BMW elegante, riconoscibile; logo BMW visibile in una breve inquadratura dedicata, senza deformazioni.
- **Entrata canonica:** l'auto arriva e si ferma; inquadratura sul logo BMW; Elena apre la portiera e scende. I suoi capelli biondi sono mossi dal vento mentre esce.
- **Regia:** dettaglio logo, apertura portiera, poi inquadratura medio-larga dell'uscita; movimento e continuità spaziale sempre chiari.
- **Continuità:** stessa auto, colore, linea/modello e dettagli esterni in ogni ricorrenza. Colore e modello esatto restano **DA DEFINIRE** finché non approvati.
- **Vincoli:** non cambiare arbitrariamente berlina tra episodi; non rendere il logo illeggibile o deformato.

### ITEM-004 — Salopette e cacciaviti di George Colombo
- **Stato:** PROPOSTA
- **Associato a:** GEORGE COLOMBO
- **Tipo:** costume da trasformazione / accessori ricorrenti.
- **Aspetto obbligatorio:** sotto l'impermeabile beige stile tenente Colombo, George indossa una salopette da meccanico; cacciaviti ben visibili, inseriti nelle tasche o nei passanti.
- **Entrata canonica:** Colombo si toglie l'impermeabile e rivela salopette e cacciaviti a vista. La rivelazione deve essere leggibile e diventare una gag ricorrente.
- **Continuità:** impermeabile beige riconoscibile prima della rivelazione; salopette e disposizione dei cacciaviti coerenti dopo averlo tolto.
- **Vincoli:** i cacciaviti restano utensili da meccanico, non sostituirli con armi o oggetti non concordati.

### ITEM-005 — MdF
- **Stato:** PROPOSTA
- **Associato a:** FERNAN DALIO
- **Tipo:** quotidiano economico-finanziario satirico ricorrente.
- **Riferimento:** ispirato a *Milano Finanza*; deve richiamare immediatamente il mondo della stampa finanziaria italiana e il suo taglio editoriale.
- **Testata obbligatoria:** “MdF”, esattamente con questa grafia e ben leggibile.
- **Identità grafica:** creare un logo originale “MdF” e un template editoriale originale, prendendo come riferimento generale il linguaggio visivo di un quotidiano finanziario (masthead autorevole, gerarchia tipografica compatta, titoli di mercato, colonne, quotazioni e grafici). Non copiare o ricalcare il logo ufficiale, il lettering distintivo o la precisa impaginazione di *Milano Finanza*; non usare scansioni o pagine autentiche come texture.
- **Contenuti di scena:** titoli e articoli fittizi di satira finanziaria SIMULazionario; eventuali numeri, ticker e grafici devono essere intenzionali e leggibili, non testo casuale.
- **Uso:** Fernan Dalio lo legge, lo consulta o lo mostra in camera durante commenti e gag sui mercati.
- **Continuità:** mantenere invariati logo “MdF”, palette, gerarchia della prima pagina e stile dei grafici tra episodi, una volta approvati.
- **Produzione:** comporre “MdF”, titoli e grafici in post-produzione per garantire precisione e leggibilità.
- **Vincoli:** non attribuire a *Milano Finanza* notizie o dichiarazioni inventate; la parodia deve essere chiaramente identificabile come contenuto fittizio SIMULazionario.

## 5. Organizzazione file
- `media/videos/items/ITEM_BIBLE.md` — registro canonico.
- `media/videos/items/<ITEM_ID>_<slug>/references/` — bozze e reference.
- `media/videos/items/<ITEM_ID>_<slug>/master/` — soltanto asset approvati.
- Nei manifest degli episodi indicare ID e versioni degli oggetti utilizzati.

## 6. QA obbligatorio
Prima di promuovere un oggetto a master verificare: corrispondenza alla descrizione e al personaggio; leggibilità di testate, scritte, grafici e loghi; coerenza tra viste e scene; interazione credibile; assenza di dettagli casuali; identificazione, versione e approvazione del file master.

## 7. Regola per /video
Prima di creare storyboard o generare una scena, `/video` deve consultare Item Bible e verificare se gli oggetti richiesti esistono già come master approvati. Se esistono, riutilizzarli senza ridisegnarli; se mancano, generare una proposta coerente e sottoporla a verifica. Registrare nel manifest gli ID e le versioni degli oggetti effettivamente usati.



## Aggiornamento canonico — ITEM-004 / outfit variabili di George Colombo (28 novembre 2026)

L'ITEM-004 non va interpretato come un unico costume immutabile in tutte le scene: è un sistema di varianti controllate associate al comando e alla situazione narrativa.

- **Variante /Cloud:** impermeabile beige iconico ben visibile; Colombo appare nel suo assetto classico da investigatore.
- **Variante /bands:** Colombo è in assetto da meccanico, visibilmente sporco di grasso e sudato. La salopette e i cacciaviti possono essere messi in primo piano; la scena deve comunicare il lavoro fisico in officina. L'impermeabile può essere tolto per rendere leggibile la variante, ma volto e silhouette restano invariati.
- **Variante /candele:** Colombo appare felice, soddisfatto e vivace per la lettura delle candele. La richiesta definisce soprattutto l'espressione e l'atteggiamento; non introdurre un costume nuovo non concordato.
- **Variante /kumo e ricerca pattern:** look investigativo standard con impermeabile beige, salvo futura approvazione di un diverso outfit.

Le varianti si applicano quando il comando corrispondente viene effettivamente presentato, indipendentemente dalla fascia oraria. La rubrica pattern di Colombo parte dopo le soglie temporali indicate nella Character Bible e nella Video Architecture. Non dichiarare una variante come asset grafico MASTER finché non è stata generata, verificata e approvata.



## Uso editoriale casuale dei quotidiani nella fase iniziale
Per la presentazione narrativa dei risultati di /gap e /fake, il personaggio viene estratto casualmente tra GIPO, IVO e FERNAN DALIO. Il quotidiano associato deve seguire il personaggio selezionato: ITEM-001 LeSòle24ore per GIPO; ITEM-002 PorcLeMonde per IVO; ITEM-005 MdF per FERNAN DALIO. Non cambiare l'associazione tra giornale e personaggio e non usare il giornale per inventare notizie: è un oggetto di scena satirico. La casualità non modifica ticker, output, mercati o dati reali.

## 16. Continuità dei personaggi nei segmenti scanner — assegnazioni aggiornate (28 novembre 2026)

- **ErMao Vontry:** `/frattale` (analisi frattale) e `/SHORT` (opportunità ribassiste). Mantenere i suoi segni visivi canonici: fisico atletico scolpito, infradito e costume slip. Non creare nuovi oggetti o costumi specifici per questi comandi senza approvazione.
- **Stefan Inho:** `/trend` (rotture delle trendline) e `/LONG` (opportunità rialziste). Segni identificativi obbligatori: capelli brizzolati, barba corta e statura più bassa di tutti gli altri personaggi. Outfit e accessori restano da definire; non inventare oggetti di scena canonici.
- Gli eventuali grafici, lavagne, puntatori o accessori mostrati durante i segmenti sono elementi di scena non canonici finché non vengono approvati e registrati come item.
- L'associazione personaggio-comando non modifica i dati e non dimostra che lo scanner sia integrato nel workflow video.
