# FERNAN DALIO — COMBO_ODDIO
## Master di movimento e sincronizzazione

**Data:** 2026-11-28
**Personaggio:** FERNAN DALIO
**Tipo:** gag facciale cartoon, animazione modulare
**Stato:** specifica master archiviata; storyboard e rendering GIF/MP4 da completare e verificare.

### Asset e vincoli
- Vocale originale: `assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3`.
- Seconda battuta originale: `assets/characters/FERNAN_DALIO/COMBO_che fine che hai fatto mamma mia oh!.mp3` (combo distinta, non usare in questa scena).
- Riferimento immagine presente: `assets/characters/FERNAN_DALIO/rayDalio.jpeg`.
- **Attenzione identità:** il file `rayDalio.jpeg` attualmente presente mostra capelli anche sulla parte superiore del cranio e quindi non rispetta la caratterizzazione canonica. Non usarlo come master definitivo per storyboard/render. Prima recuperare o ricreare con approvazione il primo layout corretto: cranio centrale e superiore completamente calvo, capelli abbondanti soltanto ai lati, spettinati e appuntiti. Non sovrascrivere il file esistente.
- Conservare volto e proporzioni del primo layout approvato. Non inventare un volto alternativo.

### Sequenza narrativa — quattro fasi e quattro swing
| Fase | Azione visiva | Timing / raccordo |
|---|---|---|
| 1 — PRESSIONE | Cranio calvo; primo bagliore di sudore; compare una singola goccia. Un solo capello residuo è visibile. | Avvio trattenuto, volto stabile. |
| 2 — PANICO | Le gocce aumentano; occhi più dilatati, arrossati e venati; la bocca inizia ad aprirsi. | Tensione progressiva, senza deformare il volto. |
| 3 — ROTTURA | L'unico capello residuo si spezza; occhi lacrimanti; sudore in movimento. | **L'audio originale COMBO_ODDDIOO.mp3 parte esattamente sul fotogramma della rottura.** |
| 4 — ESPLOSIONE | Il capello spezzato oscilla per quattro swing completi, come una foglia al vento. Bocca e occhi al massimo della disperazione. | Capello brillante quando è fuori dal piano anteriore del viso; più scuro quando passa davanti al corpo. |

### Regia e continuità
- Conservare identità, volto, cranio, proporzioni e stile cartoon approvati.
- La trasformazione riguarda soltanto capello, sudore, occhi e bocca.
- Usare varianti statiche coerenti; evitare morphing del volto e variazioni casuali.
- La rottura è l'evento sincronizzato con l'attacco audio, non anticipato né ritardato.
- I quattro swing devono essere distinguibili e avere traiettoria continua; non sostituirli con vibrazioni casuali.
- La luminosità del capello dipende dalla posizione davanti/dietro il corpo.

### Storyboard obbligatorio — NON ANCORA ARCHIVIATO
Percorso previsto: `assets/animation/storyboards/FERNAN_DALIO/COMBO_ODDIO/`
- `01_start.png` — pressione.
- `02_build.png` — panico.
- `03_peak.png` — rottura sul frame audio.
- `04_release.png` — esplosione e posa finale.
Aggiungere frame intermedi per rendere leggibili i quattro swing. Non creare storyboard definitivi finché il master visivo corretto non è disponibile e verificato.

### Pipeline di montaggio
Applicare lo standard `assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md`: Python/Pillow per compositing e frame generation, OpenCV se utile, FFmpeg per sincronizzazione e codifica. Colab gratuito è un ambiente facoltativo; la GPU non è garantita.

### Output master richiesti
- GIF animata e MP4 con identiche dimensioni.
- Risoluzione: 360p.
- MP4: H.264 video + AAC audio.
- Audio originale `COMBO_ODDDIOO.mp3`, senza sostituirlo con una voce sintetica.
- Conservare sorgenti, varianti, script, manifest, audio e output insieme alla scheda.

### Quality gate
1. Volto immediatamente riconoscibile e coerente col primo layout approvato.
2. Cranio centrale/superiore completamente calvo; capelli soltanto ai lati, salvo il singolo capello residuo della gag.
3. Quattro fasi leggibili.
4. Il capello si spezza una sola volta e l'audio parte esattamente sul frame della rottura.
5. Quattro swing completi, distinti e continui.
6. GIF e MP4 con identiche dimensioni; MP4 verificato H.264/AAC a 360p.
7. Controllo visivo umano superato prima di dichiarare APPROVATO.

**Stato:** SPECIFICA presente. STORYBOARD, MONTAGGIO, VERIFICA e APPROVAZIONE ancora da completare.
