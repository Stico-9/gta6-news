# GTA 6 News

Sito che raccoglie in automatico le notizie su GTA 6 da diversi siti di videogiochi, le aggiorna ogni ora e le conserva in un archivio consultabile.

**Sito:** https://stico-9.github.io/gta6-news/

> Progetto non ufficiale, non affiliato a Rockstar Games o Take-Two Interactive.

## Cosa offre

- Le ultime notizie con immagine di anteprima, titolo, fonte e data
- Etichetta **NUOVO** per le notizie delle ultime 24 ore
- Etichette di verifica automatiche: **RUMOR**, **CONFERMATO**, **UFFICIALE**
- Un **archivio** delle notizie più vecchie, raggruppate per mese
- Fonti italiane e internazionali, con i titoli inglesi tradotti automaticamente in italiano
- Grafica scura in stile GTA 6, adatta anche al telefono

## Come funziona

1. `genera_sito.py` legge i feed RSS delle fonti e tiene solo le notizie che parlano di GTA 6.
2. Le notizie raccolte vengono aggiunte a `notizie.json`, che fa da archivio e cresce nel tempo.
3. Lo script crea la pagina `index.html`.
4. **GitHub Actions** (`.github/workflows/aggiorna.yml`) esegue lo script ogni ora e salva i file aggiornati.
5. **GitHub Pages** pubblica il sito.

Ogni notizia viene registrata una sola volta, riconoscendola dal link. Ad ogni giro lo script stampa un riepilogo che mostra quali fonti hanno risposto e quante notizie su GTA 6 hanno fornito.

## Fonti

**Italiane:** Multiplayer.it, Everyeye.it, IGN Italia, SpazioGames

**Internazionali:** IGN, Eurogamer, GameSpot, VGC, PC Gamer, Kotaku, Polygon, Rock Paper Shotgun, GamesIndustry.biz, Insider Gaming, Game Informer

Ogni notizia rimanda all'articolo originale: titoli, testi e immagini appartengono ai rispettivi siti. Le anteprime sono collegate dalla fonte, non copiate.

Se un sito cambia o blocca il suo feed, compare come "NON RISPONDE" nel riepilogo di GitHub Actions e viene semplicemente saltato.

## Etichette di verifica

Le etichette sono **assegnate in automatico** guardando la fonte e le parole del titolo. Non sono una verifica giornalistica e possono sbagliare.

| Etichetta | Quando compare |
|---|---|
| **UFFICIALE** | Il link porta a rockstargames.com o take2games.com |
| **CONFERMATO** | Il titolo cita Rockstar o Take-Two insieme a parole come "conferma", "annuncia", "ufficiale" |
| **RUMOR** | Il titolo parla di indiscrezioni, leak, voci o notizie non confermate |

Nel dubbio vince "rumor": un titolo ambiguo non viene mai presentato come una conferma. La legenda completa è in fondo alla pagina.

## Traduzione dei titoli

I titoli delle fonti inglesi vengono tradotti in italiano con **MyMemory**, un servizio gratuito. Ogni titolo si traduce una sola volta e il risultato resta salvato nell'archivio. Il titolo originale si vede passando il mouse sul titolo.

- La traduzione è automatica e può contenere errori, soprattutto con nomi propri e modi di dire.
- MyMemory ha un limite giornaliero di caratteri. Per averne di più si può salvare un'email nel secret `MYMEMORY_EMAIL` (**Settings → Secrets and variables → Actions**).
- Se il servizio non risponde o il limite è finito, i titoli restano in inglese e il sito continua a funzionare: la traduzione riprende al giro successivo.
- Per spegnerla basta impostare `TRADUZIONE_ATTIVA = False` in `genera_sito.py`.

## Eseguirlo sul proprio computer

Servono Python e la libreria `feedparser`:

```
pip install feedparser
python genera_sito.py
```

Su Windows, se `python` non viene riconosciuto, usare `py` al posto di `python`. Lo script crea `index.html` e `notizie.json` nella cartella corrente: aprire `index.html` nel browser per vedere il risultato.

## Struttura della repo

```
.github/workflows/aggiorna.yml   automazione oraria
genera_sito.py                   raccolta, archivio, etichette, traduzione, pagina
index.html                       pagina generata (non modificare a mano)
notizie.json                     archivio delle notizie (generato)
```

## Aggiungere una fonte

In `genera_sito.py`, aggiungere l'indirizzo del feed RSS alla lista `FEED` (di solito si trova cliccando "RSS" in fondo al sito) e, se si vuole un nome pulito, anche al dizionario `NOMI`.

## Note

- `index.html` e `notizie.json` vengono riscritti ad ogni aggiornamento: eventuali modifiche manuali vanno perse.
- Gli aggiornamenti pianificati di GitHub possono arrivare con qualche minuto di ritardo.
