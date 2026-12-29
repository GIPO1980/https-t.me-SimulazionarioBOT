# Fernan Dalio — prompt principale SeaArt

Personaggio originale e distintivo di SIMULazionario, associato al Dow Jones. È un uomo adulto maturo che unisce due identità: commentatore finanziario e tabaccaio. Il suo aspetto deve essere immediatamente riconoscibile e adatto a diventare un modello grafico stabile per le future animazioni Sync.

## Istruzione prioritaria per SeaArt — BLOCCO DEL VOLTO ORIGINALE

**Usare `rayDalio.jpeg` come immagine di riferimento obbligatoria per il volto. Il volto NON deve essere modificato, ridisegnato o reinterpretato.** L'obiettivo è mantenere il volto di `rayDalio.jpeg` riconoscibile e invariato, non creare un nuovo viso ispirato all'originale.

Preservare fedelmente:
- identità e riconoscibilità del volto originale;
- forma del cranio e del viso, fronte, mascella e mento;
- occhi, sopracciglia, naso, bocca, orecchie e loro proporzioni e distanze;
- età apparente, lineamenti, dettagli caratteristici ed espressione originale;
- proporzioni e disposizione di tutti i tratti del viso.

**Intervenire soltanto sugli elementi richiesti del personaggio al di fuori del volto**: corporatura e pancia, capelli laterali radi/calvizie superiore, abiti, cravatta, posa, inquadratura e resa 3D. Non applicare al volto restyling, abbellimento, ringiovanimento, invecchiamento, cambio di espressione, cambio di stile che ne alteri i lineamenti o correzioni automatiche. Non sostituire il volto con quello di un'altra persona o con un volto generato.

Testo breve da mettere all'inizio del prompt SeaArt:
`STRICT FACE PRESERVATION: Use rayDalio.jpeg as the exact face identity reference. Do not modify, redesign, reinterpret, beautify or regenerate the face. Keep the original facial identity, geometry, proportions, features and expression unchanged. Change only the body, hair arrangement, clothing, tie, pose and framing as specified. The face must remain faithful to the reference image.`

**Impostazione pratica:** caricare/selezionare `rayDalio.jpeg` come reference image / character reference (non come semplice ispirazione). Se SeaArt mostra controlli di reference strength o character consistency, dare priorità massima alla fedeltà del volto e verificare l'anteprima prima di spendere Stamina. Se il modello non riesce a preservare il volto, non approvare il risultato: usare un flusso di compositing/maschera che protegga il volto originale.

## Prompt principale (versione inglese per SeaArt)

An original and distinctive fictional adult male character who is both a financial market commentator and a tobacconist/shopkeeper. Mature man, slender but not skinny, with a clearly visible, exaggeratedly rounded caricature belly. Confident, self-assured and slightly eccentric investor personality, with the grounded, approachable character of a traditional neighborhood tobacconist. Completely bald on the entire upper head and crown: the top of the scalp must be smooth and entirely hairless. Only a sparse, thin amount of hair on the sides of the head, growing along the side areas from the temples down toward the earlobes; absolutely no hair on top. No glasses. Wearing a sober, dark professional work jacket, a light shirt and a tie that visibly curves outward over the round belly, following its shape rather than hanging straight down. High-quality, polished 3D animated character design, expressive face, realistic anatomy with a gently caricatured body silhouette, clean and readable shapes, warm studio lighting, simple neutral uncluttered background. Centered waist-up three-quarter portrait, with the rounded belly and curved tie clearly visible. Design a consistent reusable character model suitable for future facial expressions, mouth shapes, phoneme animation and synchronized Sync animation. Distinctive stable face and silhouette, single character only.

## Prompt principale (versione italiana di riferimento)

Un personaggio maschile originale e distintivo, commentatore finanziario e tabaccaio, adulto maturo, corporatura esile ma non magra, con un ventre ben visibile e caricaturalmente arrotondato. Personalità da investitore sicura di sé e leggermente eccentrica, unita all'aria concreta e familiare di un tabaccaio tradizionale. Completamente calvo sulla parte superiore e sulla sommità del capo, con una rada chioma di capelli soltanto sui lati, che crescono dalle tempie fino ai lobi delle orecchie. L'intera parte superiore del cuoio capelluto deve essere liscia e completamente priva di capelli. Niente occhiali. Indossa una giacca da lavoro scura, professionale e sobria, una camicia chiara e una cravatta che si incurva visibilmente sopra la pancia, seguendone il profilo anziché cadere diritta. Design del personaggio animato in 3D di alta qualità e rifinito, viso espressivo, anatomia realistica con silhouette del corpo leggermente caricaturale, forme pulite e leggibili, illuminazione calda da studio, sfondo neutro e ordinato. Ritratto a tre quarti, centrato, dalla vita in su, con pancia arrotondata e cravatta curva chiaramente visibili. Progettato come modello di personaggio riutilizzabile per espressioni facciali, forme della bocca, animazione dei fonemi e future animazioni sincronizzate con Sync. Volto e silhouette stabili e chiaramente distinguibili. Un solo personaggio.

## Negative prompt

face alteration, changed face, redesigned face, different identity, different facial features, altered facial geometry, changed eyes, changed nose, changed mouth, changed jaw, beautified face, younger face, older face, changed expression, face replacement, hair on top, hair on crown, hair on scalp, full head of hair, thick side hair, long hair, completely shaved sides, bald with hair tufts on top, glasses, eyeglasses, sunglasses, skinny belly, flat stomach, athletic six-pack, extremely obese body, bulky muscular body, straight hanging tie, tie hidden behind belly, formal luxury suit, hat, cigarette in mouth, smoking, cigar, pipe, extra people, multiple characters, distorted anatomy, deformed face, asymmetrical eyes, extra fingers, duplicate limbs, cropped head, cropped belly, text, letters, logo, watermark, cluttered background, photorealistic likeness of a real person.

## Vincoli non negoziabili

- Uomo adulto maturo; personaggio originale, non imitazione fedele di una persona reale.
- Doppia identità narrativa: commentatore finanziario e tabaccaio.
- Corporatura esile ma non magra.
- Ventre ben visibile, rotondo e volutamente caricaturale.
- Calvizie totale sulla parte superiore e sulla sommità: nessun capello sopra.
- Capelli radi e poco folti esclusivamente sui lati, dalle tempie fino ai lobi.
- Nessun occhiale.
- Giacca da lavoro scura e sobria, camicia chiara.
- Cravatta chiaramente incurvata sopra la pancia e adattata al suo profilo.
- Inquadratura a tre quarti, centrata, dalla vita in su; pancia e cravatta devono restare visibili.
- Sfondo neutro, illuminazione calda, anatomia leggibile.
- Un solo personaggio nell'immagine.
- Conservare volto, proporzioni e silhouette tra le varianti approvate per Sync.

## Impostazioni consigliate

- Aspect ratio 1:1 per la scheda personaggio.
- Preferire un modello 3D character / 2.5D realistico disponibile gratuitamente nell'account SeaArt.
- Generare una variante alla volta se il batch comporta costi.
- Non fissare seed o sampler se il modello selezionato non li espone.
- Controllare Stamina e costo prima di generare.
- Se la pancia o la cravatta non sono ben visibili, correggere inquadratura e prompt prima di approvare.

## Criteri di selezione

Scartare ogni immagine con capelli sulla sommità, capelli laterali troppo folti, occhiali, ventre assente/piatto, corporatura eccessivamente magra o obesa, cravatta diritta o nascosta, giacca non coerente, anatomia deformata o silhouette poco leggibile. Non animare prima dell'approvazione esplicita della versione statica.

## Riferimenti del progetto

- Personaggio: Fernan Dalio.
- Indice associato: Dow Jones.
- Identità narrativa: commentatore finanziario e tabaccaio.
- Motore animazione: Sync condiviso, con adattatori estetici specifici del personaggio.
- Originale canonico esistente: `rayDalio.jpeg` — conservarlo senza sovrascrittura. Questo prompt definisce una nuova creazione e non una modifica dell'originale.
- Workflow SeaArt: [docs/SEAART_CREATIVE_WORKFLOW.md](../../../docs/SEAART_CREATIVE_WORKFLOW.md).
