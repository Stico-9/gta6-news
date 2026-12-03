---
version: 1
slug: "genera-sito-py"
primary_target: "genera_sito.py"
related_targets: []
---

# Surface: home page di GTA 6 News (index.html generato da genera_sito.py)

Mode: read. Visitatore: fan italiani che tornano ogni giorno per vedere cosa c'è di nuovo. Compito: individuare in pochi secondi le notizie nuove e aprire l'articolo sulla fonte. Vincoli: tutte le funzioni attuali restano (ultime 30 notizie, archivio per mese, ricerca e filtri per fonte/etichetta/argomento, etichette NOTIZIA e GUIDA con legenda (scelta dell'utente, dicembre 2026), scheda rapida da stato.json con poster, titoli tradotti con originale al passaggio del mouse, anteprima social). Sito dichiaratamente non ufficiale. Da evitare: freddo e generico. Scelta dell'utente: lo standard di categoria (canon), riferimento di qualità IGN.

## Direction contract

THESIS: Il portale di notizie gaming fatto come lo fa IGN, con il calore del tramonto di GTA 6 come unico accento; rifiuta l'impaginazione a colonna unica di schede tutte uguali su sfondo decorativo.

OWN-WORLD: fondo grafite #0e0f13, superfici #1a1c23, testo bianco caldo, un accento rosa tramonto per NUOVO e link attivi, arancio solo come secondo tono; foto delle fonti grandi e non ritoccate; segnaposto con sfumatura tramonto quando manca la foto; Barlow per tutto.

STORY: chi arriva vede subito la notizia più recente in grande, le quattro successive a lato e poi la griglia, tutte sotto un'unica sezione "Ultime notizie"; capisce dalla data cosa è recente e dall'etichetta se è una notizia o una guida; filtra o cerca; apre l'articolo sulla fonte.

FIRST VIEWPORT: barra in alto fissa con logo (torna alla home e azzera i filtri) e ricerca; colonna sinistra con la scheda rapida (poster sopra, dati sotto) che finisce dove finisce la notizia d'apertura; a destra titolo "Ultime notizie" e filtri, poi notizia di apertura con foto su due terzi e quattro notizie con miniature nel terzo destro; sfondo leggero con bagliore del tramonto, città e palme appena accennate.

FORM: canon (standard di categoria scelto dall'utente), seed:1fc785b3f302be9d.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
