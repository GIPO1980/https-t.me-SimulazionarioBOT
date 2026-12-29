# SIMULazionario — Stato delle basi vocali

**Verifica archivio:** 28 novembre 2026 (controllo ricorsivo del tree `main` e di snapshot storici selezionati)
**Repository:** GIPO1980/simulazionario-bot

## Criterio di completamento
Un personaggio ha una **base vocale archiviata** quando esiste un file audio di riferimento effettivamente conservato nell'archivio approvato e associato senza ambiguità al personaggio. Una scheda descrittiva, una battuta scritta o un link a un video esterno non contano come campione audio.

Questo stato non equivale ad analisi completata, voce sintetica pronta o autorizzazione al voice cloning.

## Stato verificato

| Personaggio | Campione audio nel repository | Stato |
|---|---|---|
| GIPO | `assets/characters/GIPO/jolly.opus` | **ARCHIVIATO** — ascolto e profilo acustico da completare |
| GEORGE COLOMBO | `assets/characters/GEORGE_COLOMBO/commenda.opus` | **ARCHIVIATO** — ascolto e profilo acustico da completare |
| STEFAN INHO | `assets/characters/STEFAN_INHO/voce Stefan Inho.opus` | **ARCHIVIATO** — ascolto e profilo acustico da completare |
| ERMAO VONTRY | Nessun file audio trovato nella cartella | **MANCANTE** — direzione creativa e accento portoghese documentati |
| ELENA ARUTTOB | `assets/characters/ELENA_ARUTTOB/COMBO_janet_original.wav` | **ARCHIVIATO** — riferimento Janet caricato; resa brianzola e approvazione audio da completare |
| DONROPLI IVO | Nessun file audio trovato nella cartella | **MANCANTE** — direzione creativa e repertorio documentati |
| FERNAN DALIO | Nessun file audio trovato nella cartella | **MANCANTE** — repertorio documentato; campione annunciato ma non presente nell'archivio verificato |

## Avanzamento
**4 file/campioni di riferimento archiviati per 8 personaggi:** i tre campioni originali precedenti più Janet, condiviso come riferimento timbrico da Elena Aruttob e La Tranfa di Spade. ErMao, Ivo e Fernan non hanno ancora un WAV locale nella rispettiva cartella.

## Recupero dei campioni mancanti
È stato aggiunto il notebook Colab [SIMULazionario_recupero_7_campioni_vocali.ipynb](../../notebooks/SIMULazionario_recupero_7_campioni_vocali.ipynb). Cerca file audio/video già presenti in `/content` e in Google Drive montato, produce un inventario con percorso, dimensione e hash SHA-256 e **non modifica né carica** alcun file.

La verifica ricorsiva dell'albero `main` e di snapshot storici selezionati non ha individuato altri campioni audio oltre ai tre già elencati. I quattro originali mancanti non possono essere ricostruiti da schede vocali, battute scritte o descrizioni: vanno recuperati da registrazioni originali già esistenti e attribuiti con certezza.

## Passaggio successivo
Quando i campioni autorizzati saranno disponibili, associarli al personaggio corretto, conservarli in una destinazione appropriata (non pubblicare registrazioni private nel repository pubblico senza consenso esplicito), quindi usare Colab per:
1. verificare formato, durata, frequenza di campionamento e qualità;
2. convertire copie di lavoro in WAV senza alterare gli originali;
3. trascrivere le frasi e catalogare le espressioni caratteristiche;
4. misurare ritmo, pause e caratteristiche acustiche descrittive;
5. aggiornare la scheda individuale con osservazioni realmente ascoltate e stato di approvazione.

**Nota:** la presenza del file non prova che sia già stato ascoltato, attribuito correttamente, approvato o autorizzato per sintesi/replica vocale. Non dichiarare completato nessun profilo acustico prima del controllo d'ascolto.


## Laboratorio Colab per Elena ed ErMao — 28 novembre 2026

È stato aggiunto il notebook [SIMULazionario_sviluppo_voci_originali.ipynb](../../notebooks/SIMULazionario_sviluppo_voci_originali.ipynb), con [istruzioni operative](VOICE_PIPELINE_COLAB.md). Il laboratorio prova a recuperare le caption testuali accessibili dai due riferimenti già registrati nelle rispettive schede, consente il caricamento manuale di file audio autorizzati nella sessione Colab, calcola misure tecniche descrittive e prepara frasi candidate e profili in bozza.

Il notebook **non scarica le tracce audio dai video, non clona voci, non genera audio TTS e non pubblica file**. Caption e frasi estratte sono da verificare manualmente. Le caratteristiche acustiche restano non approvate fino all'ascolto e alla validazione. L'esecuzione effettiva in Colab non è stata ancora eseguita da questa integrazione GitHub.

**Stato invariato:** 3 campioni audio archiviati su 7; nessuna voce sintetica approvata.


## Aggiornamento HeyGen Free — 28 novembre 2026

Il registro [HEYGEN_VOICE_REGISTRY.md](HEYGEN_VOICE_REGISTRY.md) e il file strutturato [heygen_voice_registry.json](heygen_voice_registry.json) collegano le tre basi audio già presenti alle quattro voci pubbliche candidate per i personaggi mancanti. Non vengono creati cloni né voci custom.

- ErMao: test TTS italiano riuscito con Murilo (voce pubblica portoghese), 8,07 secondi; ascolto da approvare.
- Fernan, Elena e Donropli Ivo: voci pubbliche candidate assegnate, ma le prove sono state fermate quando HeyGen ha segnalato quota mensile Free insufficiente.
- Nessun upgrade, pagamento o ulteriore tentativo è autorizzato o previsto.

**Stato:** 3 campioni originali archiviati + 4 assegnazioni pubbliche candidate; una prova TTS riuscita; tre test sospesi per quota gratuita.


## Regola d'uso narrativa di ErMao — 28 novembre 2026

ErMao è un personaggio vocale ricorrente e **non deve essere confinato al frame «Zero tituli!»**. La catchphrase è soltanto una battuta distintiva. La voce può intervenire in modo contestuale nello scanner Frattali (introduzione e commento ai risultati), negli esiti NO TRADE (spiegando perché mancano conferme e perché è meglio attendere) e in altre scene coerenti con il personaggio. Preparare un repertorio di battute riutilizzabili e trigger contestuali; non ripetere automaticamente la catchphrase in ogni scena.

Questa regola definisce il comportamento editoriale previsto, non certifica che i trigger siano già collegati nel codice del bot o nel motore video.


## Ottavo personaggio — La Tranfa di Spade

La cartella `assets/characters/LA_TRANFA_DI_SPADE/` contiene README, VOICE.md e PHRASES.md. Il campione Janet originale è conservato una sola volta nella cartella di Elena e viene referenziato, non duplicato, anche per La Tranfa. Direzione: italiano naturale senza accento inglese; Elena conserva la propria inflessione brianzola. La prova italiana dedicata non è stata ancora generata né ascoltata: stato **REFERENCE_ARCHIVED — ITALIAN_ADAPTATION_PENDING — NOT_APPROVED**.


## Correzione inventario audio e prefisso COMBO_ — 28 novembre 2026

La precedente sezione che indicava tre campioni presenti e l'assenza di audio di Fernan era incompleta. Il controllo ricorsivo aggiornato del repository individua **sei file audio**: due per Fernan e uno ciascuno per Elena (reference Janet condivisa anche con La Tranfa), George Colombo, GIPO e Stefan Inho. I sei file sono stati rinominati con prefisso `COMBO_` senza alterarne i contenuti. ErMao e Donropli IVO restano senza audio originale nella rispettiva cartella. La presenza dei campioni non equivale a profili ascoltati/approvati né a voci sintetiche pronte.

Vedere [VOICE_ASSET_INVENTORY.md](VOICE_ASSET_INVENTORY.md) e [COMBO_PRODUCTION_BOARD.md](../animation/COMBO_PRODUCTION_BOARD.md) per l'elenco aggiornato.


---

## CORREZIONE PRIORITARIA — motori vocali (28 novembre 2026)

Questa sezione prevale su ogni riferimento operativo a HeyGen presente nelle note storiche precedenti.

- Gerarchia globale obbligatoria per **tutti** i personaggi: **LongCat prima scelta → Google Colab soltanto come ripiego estremo → HeyGen vietato**.
- HeyGen è ritirato da ogni workflow: nessuna API, TTS, prova, fallback, rigenerazione o variante. I vecchi registri HeyGen sono soltanto storico non operativo.
- La vecchia voce Murilo resta un riferimento artistico per ErMao, non un'autorizzazione a usare HeyGen né a clonare una persona reale.
- Il tentativo specifico della combo «ZERO TITULI!» non ha prodotto un file audio utilizzabile; non dichiararlo completato.
- LongCatS è indicato ufficialmente per speech understanding/generation, ma endpoint TTS pubblico, quota gratuita, supporto italiano e resa dell'inflessione portoghese devono ancora essere verificati. LongCat-AudioDiT ha codice e pesi pubblici, ma il repository ufficiale documenta esempi in cinese e benchmark cinese/inglese: l'italiano richiede test reale.
- Nessun asset audio viene dichiarato pronto senza file effettivo e ascolto verificato.

Fonte operativa: [docs/VOICE_ENGINE_POLICY.md](../../docs/VOICE_ENGINE_POLICY.md).
