# Standard comune per i modelli immagine — SIMULazionario

## Obiettivo
Creare una libreria riutilizzabile di modelli visivi per i sette personaggi, così che immagini, pose, scene e fotogrammi dei video mantengano identità e stile coerenti. Il modello comune definisce la struttura; ogni personaggio mantiene una propria scheda canonica e le proprie immagini master.

## Personaggi e assegnazioni
| Personaggio | Mercato |
|---|---|
| GIPO | FTSE MIB — Italia |
| ErMao Vontry | FTSE Italia Mid Cap — Italia |
| Donropli IVO | Dow Jones — Stati Uniti |
| Fernan DALIO | S&P 500 — Stati Uniti |
| Stefan Inho | Nasdaq Composite — Stati Uniti |
| Elena Aruttob | DAX 40 — Germania |
| George Colombo | EURO STOXX 50 — Eurozona |

## Architettura a livelli
1. **Modello comune (master):** stile grafico, proporzioni, qualità, illuminazione, palette, regole di inquadratura e coerenza tra immagini.
2. **Scheda personaggio:** volto, corporatura, capelli, abbigliamento, accessori, espressioni tipiche e tratti non modificabili.
3. **Modello di scena:** ambientazione, ruolo narrativo, props, interazioni e contesto editoriale/finanziario.
4. **Varianti di produzione:** posa, espressione, angolo camera, formato e ritaglio. Le varianti non devono alterare l'identità del personaggio.

## Regole di coerenza
- Usare le immagini master approvate come riferimenti prioritari per il rispettivo personaggio.
- Non fondere i tratti di personaggi diversi e non sostituire un personaggio con un generico sosia.
- Mantenere costanti volto, età apparente, corporatura, acconciatura, abbigliamento distintivo e proporzioni tra una scena e l'altra.
- Le modifiche di scena possono cambiare posa, gesto, espressione, inquadratura e sfondo; non possono cambiare i tratti canonici.
- Elena Aruttob deve restare bionda.
- Fernan DALIO deve mantenere la parte superiore e centrale del cranio completamente calva, con capelli abbondanti soltanto ai lati, spettinati e appuntiti; corporatura normale/robusta con pancia pronunciata, senza obesità caricaturale eccessiva. È basso, alla stessa altezza di Elena ed ErMao.
- ErMao Vontry deve conservare i tratti approvati nella sua scheda master.
- Ogni correzione dichiarata definitiva dall'utente prevale sulle versioni precedenti.

## Modelli riutilizzabili da produrre
- **Character Master:** ritratto frontale e tre-quarti, figura intera, espressioni neutra/sorriso/irritato/sorpreso.
- **Expression Sheet:** griglia coerente di espressioni, senza variazioni del volto.
- **Pose Sheet:** pose ricorrenti (in piedi, seduto, indicare un grafico, discutere, reagire).
- **Scene Template:** personaggio inserito in studio/desk finanziario, redazione satirica, conferenza e confronto tra personaggi.
- **Video Frame Template:** composizione 16:9, area sicura per sottotitoli, continuità di luce e posizione, spazio per logo SIMULazionario.
- **Thumbnail Template:** volto leggibile, gerarchia visiva semplice, titolo breve e marchio coerente.

## Convenzioni di archivio
Cartella personaggio: `assets/characters/NOME_PERSONAGGIO/`.
Nomi consigliati:
- `MASTER_FRONT.png`, `MASTER_3Q.png`, `MASTER_FULL.png`
- `EXPRESSIONS.png`, `POSES.png`
- `SCENE_<nome-scena>.png`
- `VIDEO_FRAME_<sequenza>_<numero>.png`

Le immagini approvate vanno conservate come master immutabili. Le nuove versioni vanno salvate come varianti, senza sovrascrivere i riferimenti approvati. Conservare, quando disponibile, prompt, data, versione del modello e note sulle modifiche.

## Controllo qualità prima dell'approvazione
1. Identità riconoscibile rispetto all'immagine master.
2. Tratti canonici rispettati.
3. Nessuna fusione accidentale con altri personaggi.
4. Mani, volto, occhi, abiti e oggetti senza deformazioni evidenti.
5. Coerenza di stile, luce, proporzioni e scala nella scena.
6. Formato corretto per la destinazione (16:9 video, verticale/social, quadrato avatar).
7. Logo e testi corretti, senza lettering inventato quando è richiesto il logo ufficiale.

## Stato
Questo documento definisce lo standard condiviso e il piano dei modelli riutilizzabili. Non dichiara già create le tavole immagine mancanti: i master e le schede dei singoli personaggi vanno verificati e completati progressivamente usando gli asset effettivamente presenti nel repository.
