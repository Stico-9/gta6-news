# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Fan italiani di GTA 6 che passano sul sito ogni giorno, anche più volte, per vedere se è uscito qualcosa di nuovo. Il loro compito: capire in pochi secondi quali notizie sono nuove dall'ultima visita e aprire quelle che interessano.

## Product Purpose

GTA 6 News raccoglie in automatico le notizie su GTA 6 e le mostra in un'unica pagina aggiornata circa ogni ora, con un archivio consultabile per mese e per giorno. Funziona se un fan può smettere di girare tra i vari siti di videogiochi e controllare solo questo.

## Positioning

Tutto in un posto: 15 fonti italiane e internazionali (Multiplayer.it, Everyeye.it, IGN Italia, SpazioGames, IGN, Eurogamer, GameSpot, VGC, PC Gamer, Kotaku, Polygon, Rock Paper Shotgun, GamesIndustry.biz, Insider Gaming, Game Informer) in una sola pagina, aggiornata circa ogni ora.

## Operating Context

- Lingua del sito: italiano.
- Visite brevi e ripetute: il visitatore scorre le ultime notizie, guarda la data ("Oggi", "Ieri") e apre l'articolo sul sito della fonte.
- Il link viene condiviso su WhatsApp, Telegram e social (anteprima con `social.jpg`, disegnata nello stile del sito senza grafica ufficiale); in fondo alla pagina c'è un riquadro "Condividi GTA 6 News" con i pulsanti.

## Capabilities and Constraints

- Generato da `genera_sito.py` (Python + feedparser) come pagina statica `index.html` più un feed RSS `feed.xml`; GitHub Actions lo rigenera circa ogni ora (l'avvio è programmato ogni mezz'ora, ma GitHub ritarda) e lo pubblica direttamente su GitHub Pages (https://stico-9.github.io/gta6-news/). Nella repo si salva solo l'archivio `notizie.json`.
- La stessa notizia data da più fonti compare una volta sola, con "anche su …" le altre fonti.
- Le notizie si accumulano in `notizie.json` (massimo 2000); `index.html` e `notizie.json` vengono riscritti a ogni giro, quindi ogni modifica di pagina va fatta nello script.
- Le notizie più recenti formano un'unica sezione "Ultime notizie" con i filtri in cima: una d'apertura in grande, quattro a lato e una griglia (multiplo di 6); le altre finiscono nell'archivio raggruppato per mese.
- Una sola etichetta visibile, GUIDA, assegnata in automatico dal titolo; le notizie non hanno etichetta (scelta dell'utente, dicembre 2026: NOTIZIA era su quasi tutte le voci). Spiegazione nella legenda in fondo e nella finestra della "i". Non sono una verifica dell'affidabilità. Le vecchie etichette NUOVO, UFFICIALE, CONFERMATO e RUMOR non si mostrano più.
- Segnale "Nuova" sulle notizie arrivate dopo l'ultima visita (memoria del browser, nessun dato inviato), con il conteggio accanto ai filtri e un pulsante per vedere solo quelle.
- Sulla pagina vanno solo le notizie che nominano GTA o Rockstar nel titolo, senza promozioni (#AD, "Amazon:", offerte); le altre restano in `notizie.json`. Il nome della fonte si ricava dall'indirizzo dell'articolo, così ogni testata ha un nome solo. Le ultime sono in ordine d'arrivo, così le nuove stanno tutte in cima; nessuna fonte domina (al massimo 2 delle 5 in apertura e un quarto delle ultime, il resto va in archivio).
- Ricerca e filtri per fonte, etichetta e argomento (Aggiornamenti e bug, GTA Online, Versione PC, Guide, Vendite e Take-Two).
- I titoli delle fonti inglesi vengono tradotti in automatico (DeepL o MyMemory); il titolo originale resta visibile passando il mouse sopra.
- La scheda rapida sta accanto alla notizia d'apertura (in cima su telefono) e legge `stato.json`, aggiornato a mano; sopra i dati mostra `poster.jpg` se presente nella cartella del sito.
- Ogni notizia rimanda all'articolo originale; le immagini di anteprima sono collegate dalla fonte, non copiate.

## Brand Commitments

- Nome: GTA 6 News.
- Sito non ufficiale, non affiliato a Rockstar Games o Take-Two Interactive: va sempre dichiarato.
- Niente loghi Rockstar o Take-Two e niente imitazione dell'identità grafica ufficiale (marchi, caratteri, impaginazione del sito Rockstar). Unica eccezione, decisa dall'utente (dicembre 2026): il poster di GTA 6 nella scheda rapida (`poster.jpg`, senza loghi di piattaforma), aggiunto a mano dall'utente. Anche questa immagine non deve mai far sembrare il sito ufficiale. L'icona del sito è disegnata da noi (un "6" rosa con la scritta NEWS sul fondo scuro del sito) e non usa grafica ufficiale.

## Evidence on Hand

- Archivio reale delle notizie in `notizie.json`.
- Immagine di condivisione `social.jpg`.
- Nessun dato di traffico, testimonianza o numero di visitatori: non vanno inventati.

## Product Principles

1. Il nuovo prima di tutto: chi torna ogni giorno deve capire subito cosa è cambiato dall'ultima visita.
2. Una pagina sola che basta: il valore sta nell'aver raccolto tutto in un posto, quindi niente che costringa a girare altrove per capire una notizia.
3. Onestà sulle fonti: ogni notizia porta all'articolo originale, e le etichette automatiche dichiarano di poter sbagliare.
4. Mai spacciarsi per ufficiale.
