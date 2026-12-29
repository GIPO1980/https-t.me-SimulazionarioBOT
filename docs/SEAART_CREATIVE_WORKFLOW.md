# SeaArt AI — workflow creativo SIMULazionario

## Accesso diretto
- Generatore SeaArt configurato dall'utente: https://www.seaart.ai/create/image?id=d4kssode878c7387fae0&model_ver_no=ef24b47a8d618127c9342fd0635aedb9
- Pagina generale di creazione: https://www.seaart.ai/create/image
- Prezzi e quote ufficiali: https://www.seaart.ai/mall

Il link diretto conserva il modello/pagina scelti dall'utente. Aprirlo con il browser, autenticarsi nel proprio account e verificare modello, costo e saldo prima di generare.

## Regole di utilizzo
1. Preferire modelli e impostazioni disponibili nel piano gratuito. Non attivare acquisti, abbonamenti o prove a pagamento.
2. Il saldo gratuito e il costo per immagine possono cambiare in base al modello, alla risoluzione e alle opzioni. La pagina prezzi SeaArt consultata indica per gli account gratuiti 130 Stamina al giorno e circa 21 immagini con un modello di riferimento; non è una promessa di 20 immagini per ogni modello. Verificare sempre il costo mostrato nell'account prima di ogni batch.
3. La generazione in batch di 5 o più immagini può essere una funzione riservata ai piani SVIP. Per il piano gratuito generare una singola immagine per volta, salvo diversa disponibilità effettiva dell'account.
4. Non condividere password, cookie, token o dati di accesso nel repository, nei prompt o nelle conversazioni.
5. Il collegamento a SeaArt è una destinazione web manuale: questo documento non dichiara né implementa un'integrazione API o un collegamento automatico all'account.
6. Registrare modello, data, prompt, negative prompt, impostazioni principali, costo/Stamina mostrato e fonte/licenza del modello quando disponibili.
7. Conservare ogni risultato come nuova variante. Non sovrascrivere mai i master o gli originali canonici.
8. Prima di animare un personaggio, approvare la sua immagine statica e verificare la coerenza con il motore condiviso Sync.

## Procedura pratica da Android
1. Aprire il [generatore SeaArt](https://www.seaart.ai/create/image?id=d4kssode878c7387fae0&model_ver_no=ef24b47a8d618127c9342fd0635aedb9).
2. Selezionare una modalità/modello gratuito e controllare il costo indicato.
3. Copiare il prompt del personaggio dalla relativa scheda in `assets/characters/<PERSONAGGIO>/`.
4. Generare una variante alla volta; esaminare anatomia, silhouette, abiti, volto e dettagli vincolanti.
5. Scaricare il risultato e conservarlo senza modifiche come prima uscita del motore.
6. Archiviare il file e i metadati in una nuova cartella/versione, mantenendo intatto l'originale.
7. Confrontare le varianti e sottoporre la migliore ad approvazione prima di qualsiasi animazione.

## Struttura di archiviazione consigliata
```
assets/characters/FERNAN_DALIO/
  rayDalio.jpeg                         # originale canonico, non sovrascrivere
  SEAART_PROMPT.md                      # prompt e vincoli del personaggio
  variants/
    seaart/
      YYYY-MM-DD/
        fernan_dalio_v001.png
        fernan_dalio_v001.metadata.md
```

Per ogni immagine registrare almeno:
- nome file e versione;
- data di generazione;
- servizio e URL del modello;
- prompt e negative prompt integrali;
- risoluzione, aspect ratio, seed e impostazioni se disponibili;
- costo visualizzato e saldo Stamina prima/dopo;
- eventuali LoRA/modelli aggiuntivi e relativi trigger;
- fonte/licenza/condizioni d'uso del modello;
- stato: bozza, candidata, approvata o scartata.

## Controllo qualità
- Il prompt deve essere specifico e contenere anche i vincoli negativi.
- Non dichiarare una variante approvata prima del controllo visivo.
- Non sostituire una caratteristica canonica con un dettaglio casuale generato.
- Se il risultato viola un vincolo, correggere il prompt e generare una nuova versione, senza ritoccare o cancellare la precedente.
- Le immagini generate sono materiale di lavoro fino all'approvazione dell'utente.

## Fonti e limiti verificati
- SeaArt Create: https://www.seaart.ai/create/image — interfaccia con text-to-image, image-to-image, character reference, style reference e ControlNet.
- SeaArt pricing: https://www.seaart.ai/mall — indica 130 Stamina giornaliere per utenti free e un consumo variabile; la stima di circa 21 immagini dipende dal modello/costo di riferimento.
- La creazione privata, la modalità qualità e i batch multipli risultano indicati come privilegi SVIP nelle pagine ufficiali consultate.
- Data di verifica delle informazioni: 30 novembre 2026. Quote, modelli e condizioni possono cambiare: prevale sempre quanto mostrato nell'account al momento dell'uso.
