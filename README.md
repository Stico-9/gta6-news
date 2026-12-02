# GTA 6 News

Sito che raccoglie automaticamente le notizie su GTA 6 da diversi siti di videogiochi e le aggiorna ogni ora.

**Sito:** https://stico-9.github.io/gta6-news/

## Come funziona
- `genera_sito.py` legge i feed RSS, tiene solo le notizie su GTA 6 e crea `index.html`.
- GitHub Actions esegue lo script ogni ora e salva la pagina aggiornata.
- GitHub Pages pubblica il sito.

## Fonti
Multiplayer.it, Everyeye.it, IGN, Eurogamer, GameSpot. Ogni notizia rimanda all'articolo originale.
