# BEAR MARKET PANIC — Manifest episodio

**Stato:** PREPARAZIONE ARCHIVIO — DA TESTARE
**Data:** 28 novembre 2026
**Sequenza:** sfondo BEAR → reazioni del cast → GIF finale

## Asset sorgente già presenti in `media/videos/locations/`

1. **Sfondo satirico BEAR:** [`bearSHORT.webp.jpg`](../../locations/bearSHORT.webp.jpg)
   - Ruolo: fondale della sezione satirica.
   - Va mostrato per primo, come apertura visiva del siparietto.
2. **GIF di chiusura:** [`55BDEB0F-CB5F-4624-81F8-36F789962B74.gif`](../../locations/55BDEB0F-CB5F-4624-81F8-36F789962B74.gif)
   - Ruolo: chiusura del siparietto, dopo tutte le reazioni dei personaggi.
   - Non anticiparla e non usarla come sfondo iniziale.

I due asset sono riferimenti sorgente esistenti: non rinominarli, spostarli o sovrascriverli.

## Ordine di montaggio vincolante

1. Mostrare `bearSHORT.webp.jpg` come sfondo della sezione satirica.
2. Eseguire la carrellata delle cinque reazioni, una alla volta, con stacchi rapidi e leggibili.
3. Chiudere con la GIF `55BDEB0F-CB5F-4624-81F8-36F789962B74.gif`.

## Carrellata reazioni — cinque gag canoniche per questo episodio

1. **GIPO — nervosismo:** si mangia le unghie, occhi spalancati, postura contratta; gag comica, non autolesionistica.
2. **FERNAN DALIO — disperazione composta:** l'ultimo capello superstite, eretto sulla sommità del cranio altrimenti calvo, si stacca e cade. Conservare la sua fisionomia canonica e i capelli soltanto ai lati; il singolo capello è la gag.
3. **DONROPLI IVO — sconforto:** la patta dei pantaloni si sgonfia in modo assurdo e cartoonesco, come un palloncino che perde aria. Gag non esplicita, senza nudità.
4. **ErMao Vontry — perdita di tono:** la muscolatura si sgonfia visibilmente in modo elastico/cartoon, mantenendo volto, abbigliamento e identità canonici.
5. **STEFAN INHO — shock:** la barba corta passa gradualmente dal grigio al bianco puro. Conservare statura, capelli brizzolati e fisionomia canonici; cambia il colore della barba, non l'età o il volto.

## Regia e continuità

- Tono: panico finanziario collettivo, satira esagerata, comicità visiva.
- Le cinque gag devono essere immediatamente leggibili anche senza audio.
- Non alterare arbitrariamente volti, proporzioni, outfit o tratti master dei personaggi.
- Ogni reazione deve avere il proprio asset/clip separato, così da poterla riordinare o sostituire senza rigenerare l'intera carrellata.
- La GIF finale resta l'elemento di chiusura già scelto dall'utente.
- Non aggiungere battute o voci non ancora approvate.

## Condizione di attivazione — 7 mercati assegnati

Il controllo usa un paniere fisso di **7 indici/mercati assegnati**. La valutazione deve fotografare lo stesso rilevamento temporale, non mescolare chiusure di sessioni diverse o quotazioni di orari incompatibili.

- Fonte primaria: rilievi BNP disponibili per i sette mercati.
- Fonte alternativa/fallback: quotazioni Yahoo Finance per gli stessi indici, quando il dato BNP manca o non è disponibile.
- Per ogni valore conservare fonte, timestamp della quotazione e timestamp del rilevamento. Yahoo può pubblicare dati ritardati: il dato va trattato come tale, non come real-time.
- Non sommare due fonti dello stesso indice e non contare due volte lo stesso mercato.
- Escludere dal calcolo i mercati con dato mancante, non valido o stale; indicare sempre quanti dei sette sono stati effettivamente valutati. Se il numero di mercati validi è insufficiente per una maggioranza attendibile, non attivare il siparietto e dichiarare il dato incompleto.
- Calcolare: (a) quanti mercati validi sono negativi; (b) la loro percentuale sul numero di mercati validi; (c) la media aritmetica delle variazioni percentuali dei mercati validi.
- La maggioranza è una maggioranza semplice dei mercati validi: con tutti e sette disponibili, almeno **4 su 7** devono essere negativi.
- La maggioranza in perdita, da sola, è soltanto un indicatore di ampiezza negativa: **non equivale a panico**.
- **Soglia di attivazione confermata: media aritmetica pari o inferiore a −0,90%** sul paniere dei mercati validi.
- Il Bear Market Panic si attiva quando sono vere entrambe le condizioni: (1) maggioranza dei mercati validi in perdita; (2) media del paniere **≤ −0,90%**. Con tutti e sette validi, quindi, almeno 4 devono essere negativi e la media deve raggiungere −0,90% o peggio.
- Una media di **−0,30%** non attiva il siparietto: viene classificata come debolezza contenuta/diffusa, a seconda del numero di mercati negativi.
- Se la media raggiunge −0,90% ma non c'è maggioranza negativa, mostrare il dato come movimento anomalo/concentrato, senza attivare automaticamente la carrellata collettiva.
- Per il test creativo, l'attivazione può essere simulata manualmente; non presentare una simulazione come evento di mercato reale.

## Audio della GIF conclusiva

- Sulla GIF finale inserire il vocale canonico di **FERNAN DALIO: «ODDDIOO!!»**.
- File audio già archiviato: [`ODDDIOO.mp3`](../../../characters/FERNAN_DALIO/ODDDIOO.mp3).
- Il vocale deve partire in sincronia con l'ingresso della GIF conclusiva, come ultima esplosione di allarme del siparietto.
- Usare il campione esistente, senza rigenerare o sostituire la voce. Non usare la battuta «Che fine che hai fatto, mamma mia oh!», che appartiene a un contesto narrativo diverso.

## Test di accettazione

- [ ] Lo sfondo BEAR compare per primo.
- [ ] Le cinque gag appaiono nell'ordine stabilito e con i personaggi corretti.
- [ ] I tratti master dei personaggi restano riconoscibili.
- [ ] La GIF con nome che inizia per `55` compare soltanto alla fine.
- [ ] Il montaggio non mostra transizioni mancanti, schermate vuote o asset duplicati.
- [ ] I sette mercati sono identificati senza duplicazioni.
- [ ] Fonte e timestamp sono conservati per ogni quotazione; i dati mancanti/stale non vengono inventati.
- [ ] La maggioranza negativa è distinta dal livello di gravità medio.
- [ ] Una media di −0,30% non attiva il Bear Market Panic.
- [ ] Una media ≤ −0,90% con maggioranza negativa attiva il Bear Market Panic.

**Stato test:** NON ESEGUITO. Questo manifest registra la regia e la logica di attivazione; non certifica ancora la generazione dei cinque clip né il montaggio finale.
