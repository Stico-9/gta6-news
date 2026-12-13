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
  grigio-chiaro: "#d3d5de"
  rosa-tramonto: "#ff4f86"
  rosa-chiaro: "#ffd1df"
  arancio: "#ff9a55"
  prugna: "#5a1745"
  prugna-bagliore: "#7a1d52"
  cremisi: "#c23f5e"
  viola-notte: "#1a0c30"
  lilla-scheda: "#c9bfd0"
  sagoma-citta: "#160f20"
  sagoma-palma: "#170f21"
  inchiostro-su-rosa: "#14060c"
  inchiostro-su-arancio: "#1d0e04"
typography:
  display:
    fontFamily: "Barlow, system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif"
    fontSize: "clamp(1.6rem, 2.3vw, 2.25rem)"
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
  colonne: "36px"
  section: "56px"
components:
  label-guida:
    backgroundColor: "{colors.arancio}"
    textColor: "{colors.inchiostro-su-arancio}"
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
    padding: "30px"
    height: "440px"
  scheda-rapida:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.testo}"
    rounded: "{rounded.panel}"
    padding: "18px 20px 20px"
    width: "280px"
    height: "558px"
  legenda:
    backgroundColor: "{colors.superficie}"
    textColor: "{colors.testo}"
    rounded: "{rounded.panel}"
    padding: "24px"
---

# Design System: GTA 6 News

## Overview

**Creative North Star: "La redazione al tramonto"**

Un portale di notizie gaming costruito secondo lo standard di categoria (il riferimento di qualità è IGN): fondo grafite quasi nero, foto delle fonti grandi e non ritoccate, gerarchia netta tra notizia di apertura, quattro laterali e griglia, con la scheda rapida del gioco accanto alla notizia d'apertura. Il calore arriva da una sola fonte, il tramonto di GTA 6, ridotto a una famiglia ristretta di toni (viola notte, prugna, cremisi, rosa, arancio) che compare dove serve a orientare: il link attivo, la riga sotto la barra fissa, i marcatori di sezione, la scheda rapida, l'etichetta GUIDA, il segnaposto quando manca la foto, e un bagliore lieve sullo sfondo della pagina.

La densità è quella di una home di testata: molte notizie visibili, ritmo regolare, nessuna decorazione che non porti informazione. Le foto delle fonti fanno il lavoro visivo; l'interfaccia resta in secondo piano, scura e calma, e si accende solo per dire "qui puoi cliccare". L'unica atmosfera è lo sfondo fisso appena accennato (bagliori del tramonto, profilo della città e due palme in sagoma scura), che resta sotto i contenuti senza competere con le foto. Il sito è dichiaratamente non ufficiale: nessun logo né carattere Rockstar, e il tramonto è un'evocazione cromatica, non un materiale del gioco. L'unica immagine ufficiale ammessa è il poster di GTA 6 nella scheda rapida (`poster.jpg`, senza loghi di piattaforma), scelto e aggiunto dal proprietario del sito.

**Key Characteristics:**
- Fondo grafite e superfici a strati tonali, nessuna ombra.
- Un solo accento caldo (rosa tramonto) con l'arancio come secondo tono.
- Foto delle fonti a tutta cornice; sfumatura tramonto come segnaposto.
- Barlow in tutta la pagina, Barlow Condensed solo per le etichette.
- Una sola etichetta visibile, GUIDA piena arancio; le notizie non hanno etichetta. Legenda sempre presente.
- Scheda rapida con poster fissa a sinistra, alta esattamente quanto testa e apertura.

## Colors

Grafite neutra fredda per la struttura, un tramonto caldo per l'accento e per l'atmosfera di fondo, sagome quasi nere per lo sfondo fisso.

### Primary
- **Rosa Tramonto** (#ff4f86): l'accento. Cifra "6" del logo, sottolineatura dei link di navigazione al passaggio, sottolineatura del titolo d'apertura al passaggio, bordo del campo di ricerca a fuoco, anello di focus, selezione del testo (con inchiostro #14060c), cursore, testo del bottone "azzera filtri", bagliore lieve in alto a destra dello sfondo.
- **Rosa Chiaro** (#ffd1df): il colore del titolo al passaggio del mouse su schede, laterali, righe d'archivio e mesi. È lo stato hover dei titoli, non un secondo accento.

### Secondary
- **Arancio Tramonto** (#ff9a55): secondo tono, mai accento principale dell'interfaccia. Fondo pieno dell'etichetta GUIDA (con inchiostro #1d0e04), chiusura delle sfumature, bagliore e bordo della scheda rapida, link nella sua nota, bagliore lieve in alto a sinistra dello sfondo.

### Tertiary
- **Viola Notte** (#1a0c30), **Prugna** (#5a1745) e **Cremisi** (#c23f5e): toni del tramonto usati solo dentro le sfumature (segnaposto foto, riga sotto la barra, velatura della scheda rapida). Il viola notte è anche la base della velatura in fondo al poster.
- **Prugna Bagliore** (#7a1d52): il bagliore ampio in fondo allo sfondo della pagina, al 34% che sfuma in prugna al 12%.

### Atmosfera (solo sfondo fisso)
- **Sagoma Città** (#160f20): profilo dei grattacieli in fondo alla pagina, all'85% di opacità.
- **Sagoma Palma** (#170f21): le due palme ai lati in basso.

### Etichette

### Neutral
- **Fondo Grafite** (#0e0f13): fondo pagina, colore del tema del browser, base della barra traslucida (90%) e del piè di pagina (85%).
- **Superficie** (#1a1c23): base della scheda rapida, pannello della legenda (al 92%), riga d'archivio al passaggio (all'80%), campo di ricerca a fuoco.
- **Superficie 2** (#1f222a): campi e controlli a riposo; anche il divisore tra le righe dell'archivio.
- **Linea** (#2a2e38): bordi di controlli e pannelli, divisori tra laterali, mesi d'archivio, piè di pagina.
- **Testo** (#f4f2ee): bianco caldo per titoli e testo principale.
- **Testo 2** (#a3a7b6): metadati, didascalie, conteggi, icone.
- **Grigio Chiaro** (#d3d5de): metadati sopra la foto d'apertura e testo delle voci di legenda.
- **Lilla Scheda** (#c9bfd0): testo secondario dentro la scheda rapida (voci e nota), intonato alla velatura prugna al posto del testo 2.

### Named Rules
**The One Sunset Rule.** Il calore viene solo dal tramonto. Rosa e arancio sono gli unici toni caldi dell'interfaccia; ogni sfumatura lineare percorre viola notte, prugna, cremisi, rosa, arancio in quest'ordine, dal freddo al caldo.

**The Sunset Placeholder Rule.** Ogni contenitore di foto, poster compreso, ha la sfumatura tramonto (160deg, #1a0c30, #5a1745, #c23f5e, #ff9a55) come fondo: quando la foto manca, il riquadro resta pieno e caldo invece di mostrare un vuoto.

**The Quiet Backdrop Rule.** Lo sfondo fisso resta sotto la soglia dell'attenzione: bagliori tra l'8% e il 34% di opacità, sagome quasi nere a un passo dal fondo grafite. Non porta mai informazione e non compete con le foto.

## Typography

**Display Font:** Barlow (con system-ui, Segoe UI, Roboto, Arial)
**Body Font:** Barlow
**Label Font:** Barlow Condensed (solo etichette)
**Caricamento:** file woff2 ospitati nel sito (`font/`, solo sottoinsieme latino, pesi 400–800 e Condensed 600–700, licenza SIL OFL), con `font-display: swap`; nessuna richiesta a Google.

**Character:** Una grottesca robusta e leggermente squadrata, letta bene in grassetto pesante sui titoli e neutra nel corpo; la versione condensata stringe le etichette in chip compatti.

### Hierarchy
- **Display** (800, clamp(1.6rem, 2.3vw, 2.25rem), 1.12, -0.01em): solo il titolo della notizia d'apertura, al massimo 26ch, bilanciato.
- **Headline** (800, 26px): titoli di sezione con marcatore; 24px su mobile; 20px nella scheda rapida (17px nella versione compatta) e nella legenda.
- **Title** (700, 19px, 1.28): titoli delle schede in griglia e dei mesi d'archivio.
- **Title piccolo** (700, 17px, 1.28): titoli dei laterali e delle schede compatte su mobile.
- **Body** (400, 16px, 1.45): testo corrente; le righe d'archivio usano 500 a 16px; i valori della scheda rapida 700 a 16px.
- **Meta** (400, 14px; 13px nei laterali, nella scheda rapida e nell'ora di aggiornamento): fonte (600, colore testo), "anche su …" per le notizie unite da più fonti (500, colore della meta), data, conteggi. Le date d'archivio usano cifre tabellari.
- **Label** (Barlow Condensed 700, 12px, 0.08em, maiuscolo): l'etichetta GUIDA.
- **Logo** (800, 22px, 0.06em, maiuscolo): "GTA 6 News" con il 6 in rosa tramonto; 19px su mobile, 16px nel piè di pagina.

### Named Rules
**The Condensed Is For Labels Rule.** Barlow Condensed compare solo nelle etichette. Titoli, navigazione e metadati restano in Barlow normale.

## Layout

Contenitore centrato largo 1360px (con 20px di margine per lato; 14px sotto i 600px). La barra in alto è fissa (64px, 58px su mobile) con logo, navigazione, ricerca spinta a destra e ora di aggiornamento.

La sezione "Ultime notizie" è una griglia a due colonne con 36px di spazio (28px sotto i 1280px): a sinistra la scheda rapida (280px, 250px sotto i 1280px), a destra titolo, filtri e apertura. La scheda copre esattamente quelle tre righe, quindi finisce dove finisce l'apertura, e non resta fissa durante lo scorrimento; il poster è quadrato in cima e lo spazio che resta va ai dati, con la nota in fondo. Da lì in giù griglia, archivio, legenda e riquadro di condivisione usano tutta la larghezza.

Dopo la sezione vengono archivio e legenda, distanziati di 56px (44px su mobile); la griglia parte 40px sotto l'apertura. L'apertura è una griglia 2fr / 1fr con 24px di spazio: la notizia principale alta almeno 440px (380px sotto i 900px; 340px sotto i 600px) e la colonna di quattro laterali con miniature 108px (104px su mobile) in rapporto 16:10, separati da linee, titoli al massimo su 3 righe così la colonna non supera la principale; sotto i 1280px la principale va a tutta larghezza e i laterali si dispongono su due colonne. La griglia delle notizie è a tre colonne (32px verticale, 24px orizzontale), due sotto i 1080px, una sotto i 600px; da mobile, dalla quarta scheda in poi le notizie diventano righe compatte con miniatura 104px. L'archivio è una lista di mesi apribili con righe data / titolo / meta.

Punti di rottura: 1280px (colonna laterale a 250px, apertura in colonna con laterali su due colonne), 1080px (la navigazione diventa una fila di scorciatoie che scorre sotto la barra, l'ora passa accanto al titolo di sezione, griglia a due), 900px (una colonna: la scheda rapida diventa una scheda orizzontale compatta in cima, poster 132px a sinistra e dati a destra), 600px (layout mobile: la scheda rapida è una striscia con poster 64px e i dati su una riga continua "Stato: … · Piattaforme: …", senza titolo né nota; i menu dei filtri stanno dietro un pulsante "Filtri" che mostra quanti sono attivi; palme dello sfondo nascoste). Così al telefono il primo titolo è visibile senza scorrere.

## Elevation & Depth

Il sistema è piatto: nessuna ombra portata. La profondità viene da strati tonali (fondo grafite, superficie, superficie 2), da bordi sottili in colore linea e da materiali traslucidi sopra lo sfondo fisso: la barra (fondo grafite al 90% con sfocatura 10px e saturazione 140%), la legenda (superficie al 92%) e il piè di pagina (fondo grafite all'85%). Dietro tutto c'è lo sfondo fisso: due bagliori radiali in alto (rosa al 13% a destra, arancio all'8% a sinistra), un bagliore prugna in basso, il profilo della città alto 24vh e due palme in sagoma ai lati (quella di destra specchiata e più bassa). Sulla foto d'apertura una velatura scura dal basso (da trasparente al 35% fino a nero al 94%) rende leggibile il titolo; il poster ha una velatura viola notte al 55% sul 30% inferiore. Nessun elemento si solleva al passaggio del mouse.

### Named Rules
**The Flat Newsroom Rule.** Niente ombre portate. Si separa con il tono della superficie e con una linea da 1px, mai sollevando.

**The Sunset Rule Line.** La barra fissa poggia su una riga di 3px a sfumatura orizzontale (prugna, cremisi, rosa, arancio). È la firma della pagina e compare una volta sola.

## Shapes

Angoli moderatamente arrotondati, crescenti con la dimensione: 4px per le etichette, 8px per campi, controlli e miniature, 10px per le foto in griglia (e per la notizia d'apertura su mobile), 12px per la notizia d'apertura, la scheda rapida e la legenda. I marcatori di sezione sono quadrati di 12px con angoli a 3px e sfumatura rosa-arancio a 135 gradi. L'unico cerchio è il pulsante informazioni (22px, area di tocco 44px) accanto al titolo delle ultime notizie. Le foto sono sempre ritagliate a riempire (object-fit: cover) in rapporti fissi 16:9 (griglia) e 16:10 (miniature); la principale riempie un riquadro ad altezza data, il poster è quadrato.

## Components

### Etichette (chip)
Compatte, condensate, maiuscole: dicono a colpo d'occhio che tipo di contenuto è, non quanto è affidabile.
- **Forma:** angoli a 4px, padding 3px 7px 2px, cursore "aiuto" con spiegazione al passaggio.
- **Nessuna etichetta per le notizie:** NOTIZIA non si mostra più (scelta dell'utente, dicembre 2026: era su quasi tutte le voci). Nella legenda e nella finestra d'aiuto la riga corrispondente dice "Senza etichetta" in 13px 600 testo 2.
- **GUIDA:** fondo arancio pieno, inchiostro quasi nero; guide, soluzioni, trucchi e consigli.
- **Legenda:** GUIDA e "Senza etichetta" sono spiegate nella legenda finale e nella finestra d'aiuto della "i" (chip larghi almeno 76px e centrati), che dichiara che l'assegnazione è automatica, può sbagliare e non è una verifica dell'affidabilità.

### Bottoni e controlli
- **Filtri (select):** fondo superficie 2, bordo linea, angoli 8px, freccia SVG in testo 2; bordo #444958 al passaggio. Fonte, etichetta e argomento.
- **Azzera tutto:** stessa forma, testo rosa tramonto; compare solo con ricerca o filtri attivi e toglie entrambi.
- **Finestra d'aiuto:** la "i" (22px, area di tocco 44px) apre una finestra centrata (popover nativo) larga al massimo 440px: superficie, bordo linea, angoli 12px, padding 22px 24px, sfondo dietro scurito al 60%; titolo 20px 800, le due righe della legenda, una nota 14px testo 2 e il pulsante a pillola "Ho capito".
- **Vai alle notizie:** primo elemento della pagina, nascosto finché non riceve il fuoco da tastiera; allora compare in alto a sinistra, pieno rosa con inchiostro su rosa, angoli 8px.
- **Archivio per giorno:** dentro ogni mese le righe sono raggruppate per giorno sotto un sottotitolo "Domenica 6 dicembre" (13px 700, spaziatura 0.06em, maiuscolo, testo 2); la colonna a sinistra mostra l'ora. Con un filtro attivo i giorni senza risultati si nascondono.
- **Focus:** anello rosa tramonto 2px, distanza 3px, su ogni elemento interattivo.

### Cards / Containers
- **Scheda notizia:** nessun fondo né bordo; foto 16:9 con angoli a 10px, poi titolo (Title) e meta con etichetta. Al passaggio la foto si ingrandisce del 4% (0.5s, cubic-bezier(.2,.8,.2,1)) e il titolo diventa rosa chiaro.
- **Notizia d'apertura:** foto a tutta cornice ad altezza fissa, angoli 12px, velatura scura dal basso, testo in basso con padding 30px (20px su mobile). Al passaggio il titolo prende una sottolineatura rosa di 2px.
- **Laterale:** miniatura 108px a sinistra, titolo 17px, meta 13px, divisore linea tra le voci.
- **Legenda:** superficie al 92%, bordo linea, angoli 12px, padding 24px.
- **Icona del sito:** disegnata da noi, non ufficiale. Un "6" in Barlow 800 con sfumatura rosa (#ff6a98 → #ff4f86 → #ff7a6a) e sotto "NEWS" in Barlow 800 testo chiaro spaziato, su fondo grafite che scende al prugna, con bagliore arancio in basso e la riga tramonto sul bordo inferiore: lo stesso abbinamento del logo GTA 6 News. Angoli al 20% per favicon e icone dell'app; quadrata per iOS, che arrotonda da sé.
- **Segnale Nuova:** pallino rosa di 8px con alone rosa al 25% e la parola "Nuova" in rosa 700 (rosa chiaro sopra la foto d'apertura), prima della data nella meta, anche nelle notizie a lato. Non è un'etichetta: le etichette restano NOTIZIA e GUIDA. Il pulsante "N nuove dalla tua ultima visita" apre la fila dei filtri, alto 42px come i menu: fondo rosa al 14%, bordo rosa al 55%, stesso pallino; premuto diventa pieno rosa con inchiostro su rosa (#14060c). Prima della prima notizia già vista tra le recenti compare la riga "Da qui le hai già viste · ultima visita oggi alle 06:22" (14px 600 testo 2, "Da qui le hai già viste" in testo pieno, poi una linea di 1px che arriva al bordo) e in fondo, dopo la linea, il piccolo pulsante a pillola "Segna tutte come viste" (34px, superficie 2, bordo linea). È sempre un divisore sottile: nella griglia occupa tutta la riga.
- **Elenco filtrato:** con ricerca o filtri attivi la scheda rapida si nasconde e apertura, laterali e griglia diventano un unico elenco di righe uguali: miniatura 180px in 16:10 con angoli 8px (104px su telefono), titolo 19px 700 (17px su telefono), meta sotto, divisore linea tra le righe. Le notizie più vecchie restano nell'archivio, che si apre sui mesi con risultati.
- **Pulsante Filtri (telefono):** sotto i 600px i tre menu stanno dietro un pulsante "Filtri" con icona a tre linee, alto 42px; mostra il filtro attivo se è uno solo ("Filtri · Guida") o quanti sono ("Filtri · 2"). Ovunque, un menu con un valore scelto ha bordo rosa e fondo rosa all'8%.
- **Stato vuoto:** testo 2 centrato che spiega il motivo ("Nessuna notizia contiene “…” tra le N salvate sul sito") e un pulsante a pillola "Mostra tutte le notizie" (42px, superficie 2, bordo linea) che azzera ricerca e filtri.
- **Feed RSS:** sotto il testo del riquadro Condividi, una riga 14px testo 2 con il link "feed RSS" arancio sottolineato.
- **Condividi:** dopo la legenda, una velatura prugna-cremisi leggera a 110 gradi (prugna al 42%, cremisi al 14%) su superficie, senza bagliore, bordo linea, angoli 12px: non deve essere il blocco più acceso della pagina. Testo a sinistra e pulsanti a pillola a destra (42px, fondo grafite al 78%, icona SVG 20px: WhatsApp verde, Telegram azzurro, le altre in testo); "Copia link" ha solo il contorno arancio al 70% e l'icona arancio, con fondo arancio al 12% al passaggio. Sotto i 600px i pulsanti vanno su due colonne. Il pulsante "Altro…" compare solo dove il telefono offre la condivisione di sistema.

### Inputs / Fields
- **Ricerca:** fondo superficie 2, bordo linea, angoli 8px, icona lente SVG a sinistra; segnaposto #8f93a3.
- **Focus:** bordo rosa tramonto e fondo che scende a superficie, senza anello aggiuntivo.

### Navigation
- **Barra:** fissa, traslucida, con la riga tramonto sotto. Il logo e il link Ultime riportano alla home: azzerano ricerca e filtri e tornano in cima. Link a 600 15px in testo 2, in questo ordine: Ultime, le scorciatoie per argomento (Guide imposta il filtro etichetta; GTA Online e Versione PC il filtro argomento; mostrate solo con almeno 5 notizie corrispondenti) e per ultimo Archivio. Al passaggio, e sul link attivo (Ultime senza filtri, oppure la scorciatoia del filtro scelto, con aria-current), testo pieno e sottolineatura rosa di 2px. L'orario dell'aggiornamento è relativo e diventa arancio dopo 3 ore senza aggiornamenti. I salti alle sezioni lasciano sopra lo spazio dell'altezza vera della barra. Sotto i 1080px gli stessi link passano in una fila orizzontale che scorre sotto logo e ricerca.

### Scheda rapida (componente firma)
Il riquadro con lo stato del gioco, accanto a titolo, filtri e apertura. Fondo superficie velato da una sfumatura prugna-cremisi a 170 gradi e da un bagliore arancio radiale nell'angolo in basso a destra; bordo arancio al 28%, angoli 12px. In alto il poster quadrato (`poster.jpg` se presente, altrimenti la sfumatura tramonto) con la scritta "Sito non ufficiale" 12px 600 nell'angolo in basso a sinistra; sotto, titolo 20px 800, coppie voce/valore impilate (13px lilla scheda sopra, 16px 700 sotto) e una nota 13px separata da una linea bianca al 12% con solo "Fonte:" e il link arancio (più "Dati da ricontrollare" se il controllo ha più di 30 giorni; la data non si mostra). Sotto i 900px diventa una scheda orizzontale compatta: poster a sinistra, dati a destra; sotto i 600px una striscia con i dati su una riga.

### Titolo di sezione con marcatore
Headline 26px 800 preceduto da un quadrato di 12px a sfumatura rosa-arancio. Segna l'inizio di ogni blocco (ultime notizie, archivio, legenda).

### Riga d'archivio
Griglia data (56px, cifre tabellari) / titolo / meta con etichetta, divisori 1px, al passaggio fondo superficie e titolo rosa chiaro. I mesi sono elementi apribili con icona più/meno SVG.

## Do's and Don'ts

### Do:
- **Do** usare il rosa tramonto (#ff4f86) solo per stati attivi, focus e la cifra del logo; l'arancio (#ff9a55) come secondo tono e come fondo dell'etichetta GUIDA.
- **Do** costruire ogni sfumatura lineare con i toni del tramonto in ordine viola notte, prugna, cremisi, rosa, arancio.
- **Do** dare a ogni contenitore di foto, poster compreso, la sfumatura tramonto come fondo di riserva.
- **Do** separare le superfici con il tono (#0e0f13, #1a1c23, #1f222a) e linee da 1px (#2a2e38).
- **Do** usare Barlow Condensed 700 maiuscolo solo per le etichette, sempre accompagnate dalla legenda.
- **Do** tenere la scheda rapida alta quanto testa della sezione più apertura, così le due colonne finiscono alla stessa altezza.
- **Do** mostrare le foto delle fonti a tutta cornice, ritagliate in 16:9 o 16:10, senza filtri.
- **Do** dichiarare sempre che il sito non è ufficiale.

### Don't:
- **Don't** introdurre altri colori caldi o un secondo accento fuori dalla famiglia del tramonto.
- **Don't** usare le etichette per dichiarare affidabilità o verifica: dicono solo il tipo di contenuto.
- **Don't** aggiungere ombre portate: il sistema è piatto.
- **Don't** alzare lo sfondo fisso oltre la soglia dell'attenzione né metterci informazioni.
- **Don't** usare loghi o caratteri ufficiali Rockstar o Take-Two, né altre grafiche ufficiali oltre al poster della scheda rapida.
- **Don't** ripetere la riga tramonto di 3px oltre la barra in alto.
