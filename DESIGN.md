---
name: GTA 6 News
description: Portale di notizie gaming scuro, standard di categoria, con il tramonto di GTA 6 come unico accento.
colors:
  fondo-grafite: "#0e0f13"
  superficie: "#1a1c23"
  superficie-2: "#1f222a"
  linea: "#2a2e38"
  testo: "#f4f2ee"
  testo-2: "#a3a7b6"
  rosa-tramonto: "#ff4f86"
  rosa-chiaro: "#ffd1df"
  arancio: "#ff9a55"
  prugna: "#5a1745"
  cremisi: "#c23f5e"
  inchiostro-su-rosa: "#14060c"
  ufficiale: "#1a7a4f"
  confermato: "#2f6fb5"
  rumor: "#e09a2f"
  inchiostro-su-rumor: "#1a1005"
  bordo-notizia: "#464a58"
typography:
  display:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif"
    fontSize: "clamp(1.6rem, 2.6vw, 2.35rem)"
    fontWeight: 800
    lineHeight: 1.12
    letterSpacing: "-0.01em"
  headline:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 800
    lineHeight: 1.2
    letterSpacing: "-0.005em"
  title:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "19px"
    fontWeight: 700
    lineHeight: 1.28
  title-sm:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 700
    lineHeight: 1.28
  body:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.45
  meta:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.45
  label:
    fontFamily: "Barlow Condensed, Barlow, sans-serif"
    fontSize: "12px"
    fontWeight: 700
    lineHeight: 1.2
    letterSpacing: "0.08em"
  logo:
    fontFamily: "Barlow, system-ui, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    letterSpacing: "0.06em"
rounded:
  chip: "4px"
  control: "8px"
  media: "10px"
  panel: "12px"
spacing:
  chip-gap: "6px"
  sm: "14px"
  gutter: "24px"
  md: "28px"
  lg: "32px"
  section: "56px"
components:
  label-nuovo:
    backgroundColor: "{colors.rosa-tramonto}"
    textColor: "{colors.inchiostro-su-rosa}"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "3px 7px 2px"
  label-ufficiale:
    backgroundColor: "{colors.ufficiale}"
    textColor: "#ffffff"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "3px 7px 2px"
  label-confermato:
    backgroundColor: "{colors.confermato}"
    textColor: "#ffffff"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "3px 7px 2px"
  label-rumor:
    backgroundColor: "{colors.rumor}"
    textColor: "{colors.inchiostro-su-rumor}"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "3px 7px 2px"
  label-notizia:
    textColor: "#b9bccb"
    typography: "{typography.label}"
    rounded: "{rounded.chip}"
    padding: "3px 7px 2px"
  input-ricerca:
    backgroundColor: "{colors.superficie-2}"
    textColor: "{colors.testo}"
    rounded: "{rounded.control}"
    padding: "9px 12px 9px 38px"
  input-ricerca-focus:
    backgroundColor: "{colors.superficie}"
  filtro-select:
    backgroundColor: "{colors.superficie-2}"
    textColor: "{colors.testo}"
    rounded: "{rounded.control}"
    padding: "9px 34px 9px 12px"
  bottone-azzera:
    backgroundColor: "{colors.superficie-2}"
    textColor: "{colors.rosa-tramonto}"
    rounded: "{rounded.control}"
    padding: "9px 12px"
  card-notizia:
    textColor: "{colors.testo}"
    typography: "{typography.title}"
    rounded: "{rounded.media}"
  apertura:
    textColor: "{colors.testo}"
    typography: "{typography.display}"
    rounded: "{rounded.panel}"
    padding: "32px"
  scheda-rapida:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.testo}"
    rounded: "{rounded.panel}"
    padding: "18px 24px"
  legenda:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.testo}"
    rounded: "{rounded.panel}"
    padding: "24px"
---

# Design System: GTA 6 News

## Overview

**Creative North Star: "La redazione al tramonto"**

Un portale di notizie gaming costruito secondo lo standard di categoria (il riferimento di qualità è IGN): fondo grafite quasi nero, foto delle fonti grandi e non ritoccate, gerarchia netta tra notizia di apertura, quattro laterali e griglia. Il calore arriva da una sola fonte, il tramonto di GTA 6, ridotto a una famiglia ristretta di toni (rosa, arancio, prugna, cremisi) che compare dove serve a orientare: la novità, il link attivo, la riga sotto la barra fissa, i marcatori di sezione, la scheda rapida, il segnaposto quando manca la foto.

La densità è quella di una home di testata: molte notizie visibili, ritmo regolare, nessuna decorazione che non porti informazione. Le foto delle fonti fanno il lavoro visivo; l'interfaccia resta in secondo piano, scura e calma, e si accende solo per dire "questo è nuovo" o "qui puoi cliccare". Il sito è dichiaratamente non ufficiale: nessun logo, carattere o grafica Rockstar, il tramonto è un'evocazione cromatica, non un materiale del gioco.

**Key Characteristics:**
- Fondo grafite e superfici a strati tonali, nessuna ombra.
- Un solo accento caldo (rosa tramonto) con l'arancio come secondo tono.
- Foto delle fonti a tutta cornice; sfumatura tramonto come segnaposto.
- Barlow in tutta la pagina, Barlow Condensed solo per le etichette.
- Etichette di stato con colori semantici fissi, legenda sempre presente.

## Colors

Grafite neutra fredda per la struttura, un tramonto caldo per l'accento, quattro colori semantici riservati alle etichette.

### Primary
- **Rosa Tramonto** (#ff4f86): l'accento. Etichetta NUOVO piena, cifra "6" del logo, sottolineatura dei link di navigazione al passaggio, sottolineatura del titolo d'apertura al passaggio, bordo del campo di ricerca a fuoco, anello di focus, selezione del testo, cursore, testo del bottone "azzera filtri".
- **Rosa Chiaro** (#ffd1df): il colore del titolo al passaggio del mouse su schede, laterali, righe d'archivio e mesi. È lo stato hover dei titoli, non un secondo accento.

### Secondary
- **Arancio Tramonto** (#ff9a55): secondo tono, mai da solo come accento principale. Chiude le sfumature, colora il bagliore e il bordo della scheda rapida e i link nella sua nota.

### Tertiary
- **Prugna** (#5a1745) e **Cremisi** (#c23f5e): toni intermedi del tramonto, usati solo dentro le sfumature (riga sotto la barra, velatura della scheda rapida, segnaposto).

### Semantic (solo etichette)
- **Verde Ufficiale** (#1a7a4f), **Blu Confermato** (#2f6fb5), **Ambra Rumor** (#e09a2f): fondo pieno delle etichette UFFICIALE, CONFERMATO, RUMOR. L'ambra porta inchiostro scuro (#1a1005), verde e blu testo bianco.
- **Bordo Notizia** (#464a58): contorno interno dell'etichetta neutra NOTIZIA, che non ha fondo.

### Neutral
- **Fondo Grafite** (#0e0f13): fondo pagina, colore del tema del browser, base della barra traslucida.
- **Superficie** (#1a1c23): pannelli (scheda rapida, legenda), riga d'archivio al passaggio, campo di ricerca a fuoco.
- **Superficie 2** (#1f222a): campi e controlli a riposo; anche il divisore tra le righe dell'archivio.
- **Linea** (#2a2e38): bordi di controlli e pannelli, divisori tra laterali, mesi d'archivio, piè di pagina.
- **Testo** (#f4f2ee): bianco caldo per titoli e testo principale.
- **Testo 2** (#a3a7b6): metadati, didascalie, conteggi, icone.

### Named Rules
**The One Sunset Rule.** Il calore viene solo dal tramonto. Rosa e arancio sono gli unici toni caldi dell'interfaccia; ogni sfumatura percorre prugna, cremisi, rosa, arancio in quest'ordine, dal freddo al caldo.

**The Semantic Lock Rule.** Verde, blu e ambra appartengono alle etichette UFFICIALE, CONFERMATO e RUMOR e a nient'altro. Non diventano colori di bottoni, link o decorazioni.

**The Sunset Placeholder Rule.** Ogni contenitore di foto ha la sfumatura tramonto (160deg, #1a0c30, #5a1745, #c23f5e, #ff9a55) come fondo: quando la foto della fonte manca, la scheda resta piena e calda invece di mostrare un vuoto.

## Typography

**Display Font:** Barlow (con system-ui, Segoe UI, Roboto, Arial)
**Body Font:** Barlow
**Label Font:** Barlow Condensed (solo etichette di stato)

**Character:** Una grottesca robusta e leggermente squadrata, letta bene in grassetto pesante sui titoli e neutra nel corpo; la versione condensata stringe le etichette in chip compatti.

### Hierarchy
- **Display** (800, clamp(1.6rem, 2.6vw, 2.35rem), 1.12, -0.01em): solo il titolo della notizia d'apertura, al massimo 26ch, bilanciato.
- **Headline** (800, 26px): titoli di sezione con marcatore; 20px nella scheda rapida e nella legenda.
- **Title** (700, 19px, 1.28): titoli delle schede in griglia; 17px nei laterali e nelle schede compatte su mobile; 19px anche per i mesi d'archivio.
- **Body** (400, 16px, 1.45): testo corrente; le righe d'archivio usano 500 a 16px.
- **Meta** (400, 14px; 13px nei laterali): fonte (600, colore testo), data, conteggi. Le date d'archivio usano cifre tabellari.
- **Label** (Barlow Condensed 700, 12px, 0.08em, maiuscolo): etichette NUOVO, UFFICIALE, CONFERMATO, RUMOR, NOTIZIA.
- **Logo** (800, 22px, 0.06em, maiuscolo): "GTA 6 News" con il 6 in rosa tramonto; 19px su mobile, 16px nel piè di pagina.

### Named Rules
**The Condensed Is For Labels Rule.** Barlow Condensed compare solo nelle etichette di stato. Titoli, navigazione e metadati restano in Barlow normale.

## Layout

Contenitore centrato largo 1240px (con 20px di margine per lato; 14px sotto i 600px). La barra in alto è fissa (64px, 58px su mobile) con logo, navigazione, ricerca spinta a destra e ora di aggiornamento.

Sotto la barra, l'apertura occupa una griglia 2fr / 1fr con 24px di spazio: la notizia principale con foto a tutta cornice (altezza minima 460px) e la colonna di quattro laterali con miniature 128px in rapporto 16:10, separati da linee. Segue la scheda rapida (28px sopra), poi le sezioni distanziate di 56px (44px su mobile). La griglia delle notizie è a tre colonne (32px verticale, 24px orizzontale), due sotto i 1080px, una sotto i 600px; da mobile, dalla quarta scheda in poi le notizie diventano righe compatte con miniatura 104px. L'archivio è una lista di mesi apribili con righe data / titolo / meta.

Punti di rottura: 1080px (sparisce la navigazione, l'ora passa accanto al titolo di sezione, griglia a due), 860px (apertura e scheda rapida in colonna), 600px (layout mobile).

## Elevation & Depth

Il sistema è piatto: nessuna ombra portata. La profondità viene da strati tonali (fondo grafite, superficie, superficie 2), da bordi sottili in colore linea e dalla barra fissa traslucida (fondo grafite al 92% con sfocatura 10px e saturazione 140%). Sulla foto d'apertura una velatura scura dal basso (da trasparente al 35% fino a nero al 94%) rende leggibile il titolo. L'unica "ombra" è un contorno interno di 1px usato come bordo dell'etichetta NOTIZIA.

### Named Rules
**The Flat Newsroom Rule.** Niente ombre portate. Si separa con il tono della superficie e con una linea da 1px, mai sollevando.

**The Sunset Rule Line.** La barra fissa poggia su una riga di 3px a sfumatura orizzontale (prugna, cremisi, rosa, arancio). È la firma della pagina e compare una volta sola.

## Shapes

Angoli moderatamente arrotondati, crescenti con la dimensione: 4px per le etichette, 8px per campi, controlli e miniature, 10px per le foto in griglia, 12px per la notizia d'apertura e i pannelli. I marcatori di sezione sono quadrati di 12px con angoli a 3px e sfumatura rosa-arancio a 135 gradi. L'unico cerchio è il pulsante informazioni (22px) accanto al titolo delle ultime notizie. Le foto sono sempre ritagliate a riempire (object-fit: cover) in rapporti fissi 16:9 (griglia) e 16:10 (miniature).

## Components

### Etichette di stato (chip)
Compatte, condensate, maiuscole: dicono a colpo d'occhio cosa è nuovo e quanto è affidabile.
- **Forma:** angoli a 4px, padding 3px 7px 2px, gruppi con 6px di spazio.
- **NUOVO:** fondo rosa tramonto pieno, inchiostro quasi nero; pubblicata nelle ultime 24 ore.
- **UFFICIALE / CONFERMATO / RUMOR:** fondo semantico pieno (verde, blu, ambra); cursore "aiuto" con spiegazione al passaggio.
- **NOTIZIA:** senza fondo, contorno interno 1px #464a58, testo #b9bccb. Sopra la foto d'apertura diventa fondo grafite al 72% con contorno bianco al 28%.
- **Legenda:** ogni etichetta è spiegata nella legenda finale, che dichiara che l'assegnazione è automatica e può sbagliare.

### Bottoni e controlli
- **Filtri (select):** fondo superficie 2, bordo linea, angoli 8px, freccia SVG in testo 2; bordo #444958 al passaggio.
- **Azzera filtri:** stessa forma, testo rosa tramonto; compare solo con un filtro attivo.
- **Focus:** anello rosa tramonto 2px, distanza 3px, su ogni elemento interattivo.

### Cards / Containers
- **Scheda notizia:** nessun fondo né bordo; foto 16:9 con angoli a 10px, poi etichette, titolo (Title) e meta. Al passaggio la foto si ingrandisce del 4% (0.5s, cubic-bezier(.2,.8,.2,1)) e il titolo diventa rosa chiaro.
- **Notizia d'apertura:** foto a tutta cornice, angoli 12px, velatura scura dal basso, testo in basso con padding 32px (20px su mobile). Al passaggio il titolo prende una sottolineatura rosa di 2px.
- **Laterale:** miniatura 128px a sinistra, titolo 17px, divisore linea tra le voci.
- **Pannelli (legenda):** superficie, bordo linea, angoli 12px, padding 24px.

### Inputs / Fields
- **Ricerca:** fondo superficie 2, bordo linea, angoli 8px, icona lente SVG a sinistra; segnaposto #8f93a3.
- **Focus:** bordo rosa tramonto e fondo che scende a superficie, senza anello aggiuntivo.

### Navigation
- **Barra:** fissa, traslucida, con la riga tramonto sotto. Link a 600 15px in testo 2; al passaggio testo pieno e sottolineatura rosa di 2px. Sotto i 1080px la navigazione sparisce e restano logo e ricerca.

### Scheda rapida (componente firma)
La striscia con lo stato del gioco sotto l'apertura. Fondo superficie velato da una sfumatura prugna-cremisi a 100 gradi e da un bagliore arancio radiale nell'angolo in basso a destra; bordo arancio al 28%, angoli 12px, padding 18px 24px. Titolo 20px 800 a sinistra, coppie voce/valore (13px testo 2 sopra, 16px 700 sotto) a destra, nota con link arancio in fondo.

### Titolo di sezione con marcatore
Headline 26px 800 preceduto da un quadrato di 12px a sfumatura rosa-arancio. Segna l'inizio di ogni blocco (ultime notizie, archivio, legenda).

### Riga d'archivio
Griglia data (56px, cifre tabellari) / titolo / meta, divisori 1px, al passaggio fondo superficie e titolo rosa chiaro. I mesi sono elementi apribili con icona più/meno SVG.

## Do's and Don'ts

### Do:
- **Do** usare il rosa tramonto (#ff4f86) solo per novità, stati attivi e focus; l'arancio (#ff9a55) come secondo tono.
- **Do** costruire ogni sfumatura con i toni del tramonto in ordine prugna, cremisi, rosa, arancio.
- **Do** dare a ogni contenitore di foto la sfumatura tramonto come fondo di riserva.
- **Do** separare le superfici con il tono (#0e0f13, #1a1c23, #1f222a) e linee da 1px (#2a2e38).
- **Do** usare Barlow Condensed 700 maiuscolo solo per le etichette di stato, sempre accompagnate dalla legenda.
- **Do** mostrare le foto delle fonti a tutta cornice, ritagliate in 16:9 o 16:10, senza filtri.
- **Do** dichiarare sempre che il sito non è ufficiale.

### Don't:
- **Don't** introdurre altri colori caldi o un secondo accento fuori dalla famiglia del tramonto.
- **Don't** usare verde, blu o ambra delle etichette fuori dalle etichette.
- **Don't** aggiungere ombre portate: il sistema è piatto.
- **Don't** usare loghi, caratteri o grafiche ufficiali Rockstar o Take-Two.
- **Don't** ripetere la riga tramonto di 3px oltre la barra in alto.
