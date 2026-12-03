# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Fan italiani di GTA 6 che passano sul sito ogni giorno, anche più volte, per vedere se è uscito qualcosa di nuovo. Il loro compito: capire in pochi secondi quali notizie sono nuove dall'ultima visita e aprire quelle che interessano.

## Product Purpose

GTA 6 News raccoglie in automatico le notizie su GTA 6 e le mostra in un'unica pagina aggiornata ogni ora, con un archivio consultabile per mese. Funziona se un fan può smettere di girare tra i vari siti di videogiochi e controllare solo questo.

## Positioning

Tutto in un posto: 15 fonti italiane e internazionali (Multiplayer.it, Everyeye.it, IGN Italia, SpazioGames, IGN, Eurogamer, GameSpot, VGC, PC Gamer, Kotaku, Polygon, Rock Paper Shotgun, GamesIndustry.biz, Insider Gaming, Game Informer) in una sola pagina, aggiornata ogni ora.

## Operating Context

- Lingua del sito: italiano.
- Visite brevi e ripetute: il visitatore scorre le ultime notizie, cerca le etichette NUOVO e apre l'articolo sul sito della fonte.
- Il link viene condiviso su WhatsApp, Telegram e social (anteprima con `social.jpg`).

## Capabilities and Constraints

- Generato da `genera_sito.py` (Python + feedparser) come pagina statica `index.html`; GitHub Actions lo rigenera ogni ora e GitHub Pages lo pubblica su https://stico-9.github.io/gta6-news/.
- Le notizie si accumulano in `notizie.json` (massimo 2000); `index.html` e `notizie.json` vengono riscritti a ogni giro, quindi ogni modifica di pagina va fatta nello script.
- Le 30 notizie più recenti vanno in alto in schede con immagine; le altre finiscono nell'archivio raggruppato per mese.
- Etichette automatiche dal titolo: NUOVO (ultime 24 ore), UFFICIALE, CONFERMATO, RUMOR e la neutra NOTIZIA. Non sono una verifica giornalistica; nel dubbio vince RUMOR.
- Ricerca e filtri per fonte, etichetta e argomento (Aggiornamenti e bug, GTA Online, Versione PC, Guide, Vendite e Take-Two).
- I titoli delle fonti inglesi vengono tradotti in automatico (DeepL o MyMemory); il titolo originale resta visibile passando il mouse sopra.
- La scheda rapida legge `stato.json`, aggiornato a mano.
- Ogni notizia rimanda all'articolo originale; le immagini di anteprima sono collegate dalla fonte, non copiate.

## Brand Commitments

- Nome: GTA 6 News.
- Sito non ufficiale, non affiliato a Rockstar Games o Take-Two Interactive: va sempre dichiarato, e non si usano loghi, grafiche o materiali ufficiali Rockstar.

## Evidence on Hand

- Archivio reale delle notizie in `notizie.json`.
- Immagine di condivisione `social.jpg`.
- Nessun dato di traffico, testimonianza o numero di visitatori: non vanno inventati.

## Product Principles

1. Il nuovo prima di tutto: chi torna ogni giorno deve capire subito cosa è cambiato dall'ultima visita.
2. Una pagina sola che basta: il valore sta nell'aver raccolto tutto in un posto, quindi niente che costringa a girare altrove per capire una notizia.
3. Onestà sulle fonti: rumor e conferme restano distinguibili, e le etichette automatiche dichiarano di poter sbagliare.
4. Mai spacciarsi per ufficiale.
