# GTA 6 News

Sito che raccoglie automaticamente le notizie su GTA 6 da diversi siti di videogiochi, le aggiorna ogni ora e le conserva in un archivio consultabile.

**Sito:** https://IL-TUO-NOME-UTENTE.github.io/gta6-news/

## Cosa offre
- Le ultime notizie con immagine di anteprima, titolo, fonte e data
- Un'etichetta "NUOVO" per le notizie delle ultime 24 ore
- Ogni notizia riceve un'etichetta automatica (Rumor, Confermato, Ufficiale) basata su fonte e titolo; non è una verifica giornalistica
- Un archivio delle notizie più vecchie, raggruppate per mese

## Come funziona
- `genera_sito.py` legge i feed RSS, tiene solo le notizie su GTA 6 e crea la pagina `index.html`.
- Le notizie raccolte si accumulano in `notizie.json`, che fa da archivio.
- GitHub Actions (`.github/workflows/aggiorna.yml`) esegue lo script ogni ora e salva i file aggiornati.
- GitHub Pages pubblica il sito.

## Fonti
Multiplayer.it, Everyeye.it, IGN, Eurogamer, GameSpot. Ogni notizia rimanda all'articolo originale: titolo, anteprima e link appartengono ai rispettivi siti.

## Note
Progetto non ufficiale, non affiliato a Rockstar Games.
