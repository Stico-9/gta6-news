# GTA 6 News

Sito che raccoglie in automatico le notizie su GTA 6 da diversi siti di videogiochi, le aggiorna circa ogni ora e le conserva in un archivio consultabile.

**Sito:** https://stico-9.github.io/gta6-news/

> Progetto non ufficiale, non affiliato a Rockstar Games o Take-Two Interactive.

## Cosa offre

- Le ultime notizie con immagine di anteprima, titolo, fonte e data ("Oggi", "Ieri" o la data)
- Il segnale **Nuova** sulle notizie arrivate dopo la tua ultima visita, con il conteggio in cima e un pulsante per vedere solo quelle
- La **stessa notizia data da più siti** compare una volta sola, con scritto "anche su …" le altre fonti
- Un **feed RSS** (`feed.xml`) con le ultime notizie, per chi usa un lettore di notizie
- Un'etichetta automatica **GUIDA** per guide e soluzioni; le notizie non hanno etichetta
- Un **archivio** delle notizie più vecchie, raggruppate per mese e, dentro ogni mese, per giorno
- **Ricerca e filtri** per fonte, etichetta e argomento
- Una **scheda rapida** accanto alla notizia principale, con il poster del gioco e i dati ufficiali (uscita, piattaforme, versione PC)
- Pulsanti per **condividere** il sito su WhatsApp, Telegram, X e Facebook, copiare il link o usare la condivisione del telefono
- Anteprima con immagine (`social.jpg`) quando il link viene condiviso su WhatsApp, Telegram e social
- Fonti italiane e internazionali, con i titoli inglesi tradotti automaticamente in italiano
- Un'icona disegnata apposta (il "6" rosa con la scritta NEWS, come nel logo del sito) nella scheda del browser; il sito si può aggiungere alla schermata Home del telefono e si apre come un'app
- Grafica scura in stile portale di notizie, con il tramonto di GTA 6 come accento e uno sfondo leggero con città e palme; adatta anche al telefono

## Come funziona

1. `genera_sito.py` legge i feed RSS delle fonti e tiene solo le notizie che parlano di GTA 6.
2. Le notizie raccolte vengono aggiunte a `notizie.json`, che fa da archivio e cresce nel tempo.
3. Lo script crea la pagina `index.html` e il feed `feed.xml`.
4. **GitHub Actions** (`.github/workflows/aggiorna.yml`) prova ad avviare lo script ogni mezz'ora; in pratica GitHub lo avvia in media ogni 70 minuti (gli avvii programmati non hanno orari garantiti). Per questo il sito promette "circa ogni ora" e segna l'orario come in ritardo solo dopo 3 ore.
5. La stessa automazione salva nella repo solo `notizie.json` e pubblica il sito su **GitHub Pages**. `index.html` e `feed.xml` non finiscono nella cronologia: si rigenerano ogni volta, così la repo non si appesantisce. L'automazione parte anche dopo ogni modifica pubblicata su `main`.

Sulla pagina compaiono solo le notizie che nel titolo nominano GTA, Grand Theft Auto, Rockstar, Vice City o Leonida, e mai le promozioni (#AD, "Amazon:", offerte, sconti): le altre restano salvate in `notizie.json` ma non si mostrano. Il nome della fonte viene dall'indirizzo dell'articolo, così ogni testata compare con un nome solo. Le ultime notizie sono in ordine d'arrivo sul sito, così quelle nuove stanno sempre tutte in cima. Nessuna fonte domina: al massimo 2 delle 5 notizie in apertura e un quarto delle ultime vengono dalla stessa testata; le notizie in più passano all'archivio. Se un feed pubblica un articolo in ritardo, l'orario mostrato è quello d'arrivo sul sito e passando sopra l'orario si vedono entrambi.

Ogni notizia viene registrata una sola volta, riconoscendola dal link. Se più fonti danno la stessa notizia (arrivata entro 2 giorni, con titoli che hanno in comune almeno 3 parole importanti e più della metà delle parole), sulla pagina compare solo quella della prima fonte, con "anche su Multiplayer.it" o "anche su 3 fonti" (l'elenco completo passando il mouse). Le altre restano salvate in `notizie.json`; la ricerca trova anche i loro titoli e il filtro per fonte mostra la notizia anche per le fonti unite. Il confronto può sbagliare: la soglia è `SOGLIA_DOPPIA` in `genera_sito.py`. Ad ogni giro lo script stampa un riepilogo che mostra quali fonti hanno risposto e quante notizie su GTA 6 hanno fornito.

## Fonti

**Italiane:** Multiplayer.it, Everyeye.it, IGN Italia, SpazioGames

**Internazionali:** IGN, Eurogamer, GameSpot, VGC, PC Gamer, Kotaku, Polygon, Rock Paper Shotgun, GamesIndustry.biz, Insider Gaming, Game Informer

Ogni notizia rimanda all'articolo originale: titoli, testi e immagini appartengono ai rispettivi siti. Le anteprime sono collegate dalla fonte, non copiate.

Se un sito cambia o blocca il suo feed, compare come "NON RISPONDE" nel riepilogo di GitHub Actions e viene semplicemente saltato.

## Etichette

Ogni notizia ha una sola etichetta, **assegnata in automatico** dalle parole del titolo. Può sbagliare e non è una verifica dell'affidabilità: conviene sempre leggere l'articolo originale.

| Etichetta | Quando compare |
|---|---|
| *(nessuna)* | Tutti gli articoli di notizie: senza etichetta vuol dire notizia |
| **GUIDA** | Il titolo parla di guide, soluzioni di missioni, trucchi o consigli: le stesse parole dell'argomento "Guide" qui sotto (arancione) |

La spiegazione è sempre visibile nella legenda in fondo alla pagina. Nel codice e nei filtri le due etichette hanno i valori `notizia` e `guida` (attributo `data-etichetta`).

## Ricerca e filtri

La ricerca è nella barra in alto; sotto il titolo "Ultime notizie" ci sono tre menu (sul telefono dietro il pulsante **Filtri**): **fonte**, **etichetta** (Notizia o Guida) e **argomento**. Nella barra in alto le scorciatoie **Guide** e **Versione PC** (e **GTA Online**, quando ci sono almeno 5 notizie su quell'argomento; lo stesso vale per Versione PC) impostano il filtro con un clic. I filtri si possono combinare e agiscono anche sull'archivio, che si apre da solo sui mesi con risultati. Mentre un filtro è attivo, le notizie recenti diventano un unico elenco di righe uguali e la scheda rapida si nasconde. Il logo **GTA 6 News** e il link **Ultime** nella barra in alto tolgono ricerca e filtri e riportano in cima alla pagina. La scorciatoia attiva è sottolineata in rosa, i menu con un valore scelto hanno il bordo rosa, e sul telefono il pulsante Filtri dice quale filtro è attivo. Se nessuna notizia corrisponde, un messaggio spiega perché e il pulsante **Mostra tutte le notizie** azzera tutto. L'orario dell'ultimo aggiornamento è relativo ("12 min fa", "ieri alle 13:22") e diventa arancio se l'aggiornamento automatico è in ritardo di oltre 2 ore. La ricerca ignora maiuscole e accenti; il tasto **/** porta subito nella casella di ricerca. Ricerca e filtri finiscono nell'indirizzo della pagina (per esempio `?etichetta=guida&fonte=IGN`): la vista filtrata si può salvare nei preferiti o condividere, e il tasto Indietro del browser annulla l'ultimo filtro. La "i" accanto a "Ultime notizie" apre una finestra con la spiegazione delle etichette. Chi usa la tastiera trova come primo elemento il link "Vai alle notizie".

Gli **argomenti** sono assegnati in automatico dalle parole del titolo e possono sbagliare. "Guide" decide l'etichetta GUIDA, quindi non compare anche nel menu degli argomenti:

| Argomento | Parole che lo attivano (esempi) |
|---|---|
| Aggiornamenti e bug | patch, update, aggiornamento, hotfix, bug, glitch |
| GTA Online | "GTA Online", multiplayer |
| Versione PC | pc, steam, windows |
| Guide | guida, walkthrough, tips, come sbloccare |
| Vendite e Take-Two | sales, vendite, copie, Take-Two, earnings |

## Notizie nuove dall'ultima visita

Il browser di ogni visitatore ricorda quando è passato l'ultima volta (nella memoria del browser, `localStorage`: niente registrazione, niente dati inviati). Alla visita successiva le notizie arrivate nel frattempo mostrano un pallino rosa con la scritta **Nuova**, e accanto ai filtri compare il pulsante "N nuove dalla tua ultima visita" che mostra solo quelle.

- Dopo l'ultima notizia nuova compare la riga **"Da qui le hai già viste"** con l'ora dell'ultima visita, così si capisce subito dove ci si era fermati. Il pulsante **Segna tutte come viste** toglie il segnale quando vuoi.
- Le visite a meno di 2 ore l'una dall'altra contano come una sola, così il segnale non sparisce ricaricando la pagina o dopo una breve pausa.
- Alla prima visita in assoluto non compare niente.
- "Arrivata" vuol dire comparsa sul sito: lo script salva in `notizie.json` il momento in cui trova ogni notizia (campo `aggiunta`), così conta anche una notizia pubblicata prima della visita ma raccolta dopo.

## Scheda rapida

Il riquadro accanto alla notizia principale (in cima alla pagina sul telefono, ridotto a una riga) legge il file `stato.json`, che va **aggiornato a mano** quando cambia qualcosa di ufficiale (per esempio se viene annunciata la versione PC). Ogni riga è una voce con etichetta e valore:

```json
{
  "titolo": "Scheda rapida",
  "ultimo_controllo": "2026-12-03",
  "voci": [
    {"etichetta": "Stato", "valore": "Uscito il 19 novembre 2026"},
    {"etichetta": "Versione PC", "valore": "Non annunciata"}
  ],
  "fonte": {"nome": "Rockstar Games", "url": "https://www.rockstargames.com/VI"}
}
```

Si può aggiungere o togliere qualsiasi voce. Sotto i dati la scheda mostra solo la fonte con il link. La data di `ultimo_controllo` non compare sul sito, ma va aggiornata ogni volta che si ricontrollano i dati: se ha più di 30 giorni, accanto alla fonte compare "Dati da ricontrollare". Se il file non esiste, la scheda non compare.

Sopra i dati c'è il **poster** del gioco (l'unica grafica ufficiale ammessa sul sito, senza loghi di piattaforma): basta mettere un'immagine chiamata `poster.jpg` nella cartella principale del sito (quadrata; nella scheda è mostrata in un riquadro quadrato con la scritta "Sito non ufficiale") e farne il commit. Se il file manca, al suo posto compare una sfumatura al tramonto.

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

Su Windows, se `python` non viene riconosciuto, usare `py` al posto di `python`. Lo script crea `index.html`, `feed.xml` e `notizie.json` nella cartella corrente: aprire `index.html` nel browser per vedere il risultato. `index.html` e `feed.xml` sono esclusi da git (`.gitignore`).

## Struttura della repo

```
.github/workflows/aggiorna.yml   automazione: aggiorna l'archivio e pubblica il sito
.gitignore                       esclude i file generati (index.html, feed.xml)
genera_sito.py                   raccolta, archivio, etichette, traduzione, pagina
index.html, feed.xml             pagina e feed RSS generati (non nella repo, solo sul sito)
notizie.json                     archivio delle notizie (generato)
stato.json                       dati della scheda rapida (da aggiornare a mano)
social.jpg                       immagine mostrata quando si condivide il link
poster.jpg                       poster della scheda rapida (facoltativo, da aggiungere a mano)
font/                            caratteri Barlow ospitati sul sito (licenza SIL OFL in font/OFL.txt)
favicon.ico, icona-192.png,      icona del sito (scheda del browser, schermata Home)
icona-512.png, apple-touch-icon.png
site.webmanifest                 nome, colori e icone per aggiungere il sito alla schermata Home
PRODUCT.md, DESIGN.md            descrizione del sito e dello stile grafico
```

## Aggiungere una fonte

In `genera_sito.py`, aggiungere l'indirizzo del feed RSS alla lista `FEED` (di solito si trova cliccando "RSS" in fondo al sito) e, se si vuole un nome pulito, anche al dizionario `NOMI`.

## Note

- `index.html`, `feed.xml` e `notizie.json` vengono riscritti ad ogni aggiornamento: eventuali modifiche manuali vanno perse. `stato.json`, `social.jpg`, `poster.jpg`, la cartella `font/` e i file dell'icona no. I caratteri sono sul sito, quindi aprendo la pagina non parte nessuna richiesta a Google.
- Se cambia l'indirizzo del sito, aggiornare `SITO_URL` in `genera_sito.py`, altrimenti l'anteprima dei link condivisi non trova l'immagine e i pulsanti di condivisione mandano al vecchio indirizzo.
- Se si sostituisce `social.jpg`, aumentare il numero dopo `social.jpg?v=` nello script: WhatsApp e gli altri social tengono in memoria la vecchia anteprima e così la ricaricano.
- Gli aggiornamenti pianificati di GitHub arrivano spesso in ritardo: in media uno ogni 70 minuti invece che ogni 30.
- Ogni tanto GitHub non trova subito il pacchetto del sito appena caricato e la pubblicazione fallisce. L'automazione aspetta un minuto e riprova una volta; se fallisce anche il secondo tentativo, il giro risulta in errore nella scheda Actions e il sito resta alla versione precedente fino al giro dopo. L'archivio `notizie.json` viene salvato comunque, perché il salvataggio avviene prima della pubblicazione.
- **Impostazione necessaria su GitHub:** in **Settings → Pages → Build and deployment → Source** deve essere scelto **GitHub Actions** (non "Deploy from a branch"), perché il sito viene pubblicato dall'automazione.
