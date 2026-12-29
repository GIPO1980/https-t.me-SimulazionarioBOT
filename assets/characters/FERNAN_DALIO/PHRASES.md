# FERNAN DALIO — PHRASES & DIALOGUE MASTER

Questo repertorio raccoglie soltanto battute, soprannomi e meccanismi comici già stabiliti nell'archivio del personaggio. Le formulazioni indicate come "battuta canonica" vanno mantenute; gli esempi descrittivi non vanno trasformati in citazioni attribuite a Fernan.

## 1. Reazioni vocali principali

### Allarme / sorpresa
- **Battuta canonica:** «ODDDIOO!!»
- **Campione:** `ODDDIOO.mp3`
- **Quando:** notizia o contesto di mercato realmente allarmante.
- **Tono:** esplosivo, drammatico, vocale prolungata; intensità commisurata alla gravità verificata.

### Delusione / compassione
- **Battuta canonica:** «Che fine che hai fatto, mamma mia oh!»
- **Campione:** `che fine che hai fatto mamma mia oh!.mp3`
- **Uso:** reazione di Fernan in dialoghi o situazioni comiche di delusione/compassione, quando il contesto narrativo lo giustifica.
- **Esclusione tassativa:** non usarla per esiti **NO TRADE**, scanner senza candidati o interrogazioni vuote. Queste situazioni, insieme al frame «ZERO TITULI», sono esclusiva di ErMao.

## 2. Stellantis — Stella / Zella

- **Scenario LONG o andamento favorevole:** Fernan la chiama affettuosamente **«Stella»**, con tono caloroso e da tifoso.
- **Scenario ribassista:** la chiama astiosamente **«Zella»**.
- **Performance particolarmente negativa:** può esclamare **«Che ZELLA!»**, con disprezzo e delusione.
- **Botta e risposta con GIPO:** davanti a un rialzo marcato e verificato, Fernan può celebrare «Stella»; GIPO lo interrompe o replica con la gag delle fantomatiche cessioni ai cinesi di marchi Stellantis. La battuta precisa di GIPO va ripresa dalla sua scheda/Character Bible, senza ricostruirla a memoria.

## 3. Fincantieri — La BAGNAROLA / FINCA!

- **Andamento negativo:** Fernan la chiama **«La BAGNAROLA»**, con enfasi astiosa, soprattutto dopo una brutta performance.
- **Andamento positivo:** la chiama **«FINCA!»**, con eccitazione ed entusiasmo celebrativo.
- Non invertire mai i soprannomi: «FINCA!» solo se i dati mostrano una buona giornata; «La BAGNAROLA» quando l'andamento è negativo.

## 4. Buzzi e Webuild — i titoli del cuore

- Fernan è un grande estimatore di **Buzzi** e **Webuild**.
- Tema ricorrente: la possibile ricostruzione dell'Ucraina, immaginata come una stagione di grandi cantieri, cemento, strade, ponti, infrastrutture e città da ricostruire.
- **Tono:** ottimista, sognante, entusiasta, da imprenditore che fantastica sui grandi lavori.
- **Esempi di colore narrativo già registrati** (non notizie e non previsioni):
  - «Quando partirà la ricostruzione, qui servirà cemento a palate!»
  - «Ponti, strade, infrastrutture… Fernan sente già odore di grandi cantieri!»
- Questi due esempi sono colore narrativo documentato, non vanno presentati come registrazioni vocali o citazioni pronunciate in precedenza.
- Ogni riferimento a contratti, commesse, finanziamenti, date o coinvolgimento effettivo delle società richiede una notizia verificata. Non dare per certa né imminente la ricostruzione o l'assegnazione di lavori.

## 5. Regole di scrittura e attivazione

1. Fernan reagisce a fatti e dati reali: la comicità non deve falsificare il contenuto informativo.
2. Le simpatie personali non cambiano analisi, ticker, score, segnali LONG/SHORT o valutazioni di rischio.
3. Ogni soprannome si attiva soltanto nello scenario indicato.
4. Distinguere sempre allarme, delusione, entusiasmo e astio: non usare un'unica intonazione per tutto.
5. Le battute nuove vanno aggiunte come **proposte** finché l'utente non le approva; non promuoverle automaticamente a canone.
6. **NO TRADE e scanner vuoti non sono materiale comico di Fernan:** sono riservati a ErMao e al suo frame «ZERO TITULI».

## 6. Personalità di base

Fernan è razionale, serio e apparentemente imperturbabile. Il contrasto fra questa compostezza e le sue reazioni teatrali, le simpatie di mercato e le fantasie da grande cantiere costituisce una leva comica del personaggio.


## 7. Direzione vocale e cantiere Sync — aggiornamento approvato

**Identità recitativa:** Fernan ha una voce ansiosa: tensione udibile, apprensione e reazioni teatrali, mantenendo le parole intelligibili e l'intensità proporzionata alla scena. Non trasferire a Fernan la voce o i file della TRANFA.

**Campioni sorgente immutabili:**
- `COMBO_ODDDIOO.mp3` → «ODDDIOO!!», cue allarme/sorpresa.
- `COMBO_che fine che hai fatto mamma mia oh!.mp3` → delusione/compassione, solo nei contesti narrativi ammessi.

**Batch cue da indicizzare per Sync** (non implica che esista già un nuovo file audio registrato):
- `fernand_oddioo` — «ODDDIOO!!» — allarme verificato.
- `fernand_che_fine` — «Che fine che hai fatto, mamma mia oh!» — delusione/compassione narrativa; mai NO TRADE o scanner vuoto.
- `fernand_stella` — «Stella» — Stellantis favorevole verificata.
- `fernand_zella` — «Zella» — Stellantis ribassista verificata.
- `fernand_che_zella` — «Che ZELLA!» — performance particolarmente negativa.
- `fernand_bagnarola` — «La BAGNAROLA» — Fincantieri negativa.
- `fernand_finca` — «FINCA!» — Fincantieri positiva.
- `fernand_buzzi_webuild_cantieri` — colore narrativo sui grandi cantieri; nessuna notizia/commessa può essere inventata.

Sync deve conservare il collegamento al campione originale, generare/validare timestamp e visemi senza alterare la sorgente, e registrare lo stato di lavorazione. Le battute senza un campione dedicato sono TEXT_CUE_ONLY / AUDIO_NOT_RECORDED. Nessuna nuova battuta diventa canonica senza approvazione dell'utente.
