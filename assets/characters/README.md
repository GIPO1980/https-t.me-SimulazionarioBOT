# Personaggi MASTER – SIMULazionario

Archivio degli **8 personaggi canonici** per il comando `/video`. Tutti appartengono allo **stesso universo cartoon caricaturale, comico, colorato ed espressivo**: niente fotorealismo. Le identità approvate non vanno ridisegnate arbitrariamente.

Ogni sottocartella contiene la scheda di produzione del personaggio. Le immagini master/reference vanno aggiunte solo quando sono effettivamente disponibili e approvate; le schede testuali non implicano che le immagini siano già archiviate.

## Mappatura canonica dei 7 personaggi-indice (29 novembre 2026)

| Personaggio | Indice di riferimento |
|---|---|
| **GIPO** | FTSE MIB |
| **ErMao Vontry** | FTSE Italia Mid Cap |
| **IVO** | S&P 500 — «SONO IO QUELLO COL MERCATO PIÙ GROSSO!» |
| **FERNAN DALIO** | Dow Jones |
| **STEFAN INHO** | Nasdaq Composite |
| **ELENA ARUTTOB** | DAX 40 |
| **GEORGE COLOMBO** | EURO STOXX 50 |

Questa mappatura riguarda i **sette personaggi che presentano un indice** e sostituisce ogni associazione precedente. Per IVO la frase «SONO IO QUELLO COL MERCATO PIÙ GROSSO!» resta abbinata all'S&P 500. Fernan Dalio è assegnato definitivamente al Dow Jones. **LA TRANFA DI SPADE è l'ottavo personaggio canonico**: è una figura trasversale alle classifiche di rialzi/ribassi e alle reazioni UP/DOWN, non un'ottava presentatrice di indice.

## Personaggi canonici: 8

Le immagini qui sotto sono i file reference/master presenti nel repository; aprirli per vedere l'originale. Non sono sostituiti da immagini illustrative o generate per il riepilogo.

| Personaggio | Indice / funzione | Immagine master nel repository |
|---|---|---|
| **GIPO** | FTSE MIB | [Gipo (steam).jpeg](GIPO/Gipo%20(steam).jpeg) |
| **DONROPLI IVO** | S&P 500 | [IMG_20261128_055355.jpg](DONROPLI_IVO/IMG_20261128_055355.jpg) |
| **ELENA ARUTTOB** | DAX 40 | [elena.jpeg](ELENA_ARUTTOB/elena.jpeg) |
| **FERNAN DALIO** | Dow Jones | [rayDalio.jpeg](FERNAN_DALIO/rayDalio.jpeg) — reference provvisoria, NON master approvato |
| **ERMAO VONTRY** | FTSE Italia Mid Cap | [Screenshot reference](ERMAO_VONTRY/Screenshot_2026-11-28-05-53-09-79_40deb401b9ffe8e1df2f1cc5ba480b12.jpg) |
| **GEORGE COLOMBO** | EURO STOXX 50 | [colomboG.jpeg](GEORGE_COLOMBO/colomboG.jpeg) |
| **STEFAN INHO** | Nasdaq Composite | [inho.jpeg](STEFAN_INHO/inho.jpeg) |
| **LA TRANFA DI SPADE** | Personaggio trasversale: classifiche rialzi/ribassi e reazioni UP/DOWN | [Template canonico TRANFY.jpg](https://github.com/GIPO1980/TranfyLAPdance/blob/b7b51038fc734487dd7dbda378110fc3c256f3ab/TRANFY.jpg) |

## Personaggi
- [FERNAN DALIO](FERNAN_DALIO/README.md)
- [ELENA ARUTTOB](ELENA_ARUTTOB/README.md)
- [GEORGE COLOMBO](GEORGE_COLOMBO/README.md)
- [GiPo](GIPO/README.md)
- [DONROPLI IVO](DONROPLI_IVO/README.md)
- [ErMao Vontry](ERMAO_VONTRY/README.md)
- [STEFAN INHO](STEFAN_INHO/README.md)
- [LA TRANFA DI SPADE](LA_TRANFA_DI_SPADE/README.md)

## Regola comune Sync — bocca e lip-sync per tutti gli 8 personaggi

Implementazione e primo test pilota: [stato Sync](../animation/SYNC_ENGINE_STATUS.md). Regole di armonizzazione cartoon e protezione dei master: [style contract](../animation/CHARACTER_STYLE_HARMONIZATION.md).

Implementazione e primo test pilota: [stato Sync](../animation/SYNC_ENGINE_STATUS.md). Regole di armonizzazione cartoon e protezione dei master: [style contract](../animation/CHARACTER_STYLE_HARMONIZATION.md).

Tutti gli otto personaggi, inclusa **LA TRANFA DI SPADE**, devono poter utilizzare lo stesso sistema condiviso di movimentazione della bocca e sincronizzazione labiale quando sarà implementato.

- Un solo motore/runtime e un atlante comune di visemi/forme fonetiche riutilizzabili; niente motori separati per personaggio.
- Le forme e le animazioni comuni si adattano a ciascun volto tramite profili individuali (ancoraggi, scala, posizione, pivot, maschere e varianti), senza rendere i personaggi intercambiabili.
- La sincronizzazione deve seguire audio e cue fonetici/sillabici temporizzati, non soltanto il volume.
- Bocca, occhi, pupille, palpebre/ciglia, espressioni e gag devono poter agire su tracce indipendenti e simultanee.
- I master originali restano intatti: ogni adattamento è una nuova versione.
- **Stato reale aggiornato:** motore condiviso di prompt, preview visemi, bridge Rhubarb/OpenFaceFX e compositore di timeline multi-traccia sono presenti. Tutti gli otto profili hanno ruoli canonici e asset di riferimento; Fernan è l'unico con immagine provvisoria e senza master visivo approvato. Il primo test vector manuale di timeline/audio è Fernan Dalio, mentre il render è bloccato fino al recupero del primo layout. Resta da integrare forced alignment, renderer e audio mux e da superare la QA visiva/audio su Fernan e poi sugli altri personaggi. Non dichiarare ancora il Sync end-to-end verificato.

## Ruoli editoriali — sintesi
- **DONROPLI IVO:** «QUELLO COL MERCATO PIÙ GROSSO»; gag autocelebrativa a doppio senso e sponsor dell'S&P 500.
- **LA TRANFA DI SPADE:** copertura residuale delle aree non assegnate agli altri scanner; classifiche dei migliori rialzi e peggiori ribassi, 30 minuti dopo l'apertura italiana e USA, con reazioni UP.GIF/DOWN.GIF.
- **STEFAN INHO:** /trend e /LONG.
- **ErMao Vontry:** /frattale e /SHORT; esclusiva delle reazioni “ZERO TITULI” per interrogazioni scanner vuote e NO TRADE.
- **ELENA ARUTTOB:** /gap→/news e /fake→/contesto nella fase iniziale della negoziazione.
- **GEORGE COLOMBO:** ricerca investigativa dei pattern e delle medie mobili dopo le soglie orarie europee/USA definite nella sua scheda.

## Bibbie di produzione
- [Character Bible — identità visiva](../../media/videos/characters/CHARACTER_BIBLE.md)
- [Voice Bible — identità sonora e riferimenti audio](VOICE_BIBLE.md)
- [HeyGen Voice Registry — ID, stato e test delle sette voci](HEYGEN_VOICE_REGISTRY.md)
- [Registro JSON HeyGen](heygen_voice_registry.json)
- [Location Bible — ambienti e sfondi ricorrenti](../../media/videos/locations/LOCATION_BIBLE.md)
- [Item Bible — oggetti di scena e accessori ricorrenti](../../media/videos/items/ITEM_BIBLE.md)

La Voice Bible registra i profili vocali canonici, i campioni approvati e le regole di consenso/archiviazione. Le registrazioni originali non vanno caricate nel repository pubblico senza autorizzazione esplicita di chi vi è riconoscibile e scelta consapevole dell'utente.


**Regola specifica TRANFA:** il solo template visivo operativo è `TRANFY.jpg` nel repository [TranfyLapDance](https://github.com/GIPO1980/TranfyLAPdance). Il vecchio `master_reference.png.jpg` è mantenuto solo come archivio storico; le 100 vignette sono una sequenza e non template alternativi.
