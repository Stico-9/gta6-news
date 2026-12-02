# genera_sito.py
# Legge i feed RSS, tiene le notizie su GTA 6 e crea la pagina index.html

import html
import time
from datetime import datetime

import feedparser

FEED = [
    "https://multiplayer.it/feed/rss/news/",
    "https://www.everyeye.it/feed/feed_news_rss.asp",
    "https://feeds.feedburner.com/ign/all",
    "https://www.eurogamer.net/feed",
    "https://www.gamespot.com/feeds/news/",
]

PAROLE_CHIAVE = ["gta 6", "gta vi", "gta6", "grand theft auto vi", "grand theft auto 6"]


def parla_di_gta6(testo):
    testo = testo.lower()
    for parola in PAROLE_CHIAVE:
        if parola in testo:
            return True
    return False


notizie = []

for indirizzo in FEED:
    print("Controllo:", indirizzo)
    try:
        feed = feedparser.parse(indirizzo)
        # Nome del sito (es. "IGN"); se manca usiamo l'indirizzo
        fonte = feed.feed.get("title", indirizzo)

        for articolo in feed.entries:
            titolo = articolo.get("title", "")
            riassunto = articolo.get("summary", "")
            link = articolo.get("link", "")

            if parla_di_gta6(titolo + " " + riassunto):
                # Data di pubblicazione (se il feed la fornisce)
                data = articolo.get("published_parsed") or articolo.get("updated_parsed")
                if data:
                    timestamp = time.mktime(data)
                else:
                    timestamp = 0  # senza data finisce in fondo alla lista

                notizie.append(
                    {"titolo": titolo, "link": link, "fonte": fonte, "timestamp": timestamp}
                )
    except Exception as errore:
        print("  Problema con questo feed:", errore)

# Togliamo i duplicati (stesso link)
viste = set()
uniche = []
for n in notizie:
    if n["link"] not in viste:
        viste.add(n["link"])
        uniche.append(n)

# Ordiniamo dalla più recente alla meno recente
uniche.sort(key=lambda n: n["timestamp"], reverse=True)

# Costruiamo l'HTML: una voce per ogni notizia
voci = ""
for n in uniche:
    if n["timestamp"]:
        data_testo = datetime.fromtimestamp(n["timestamp"]).strftime("%d/%m/%Y %H:%M")
    else:
        data_testo = "data non disponibile"

    # html.escape evita problemi con caratteri speciali come < > &
    voci += f"""
    <li>
      <a href="{html.escape(n['link'])}" target="_blank" rel="noopener">{html.escape(n['titolo'])}</a>
      <div class="info">{html.escape(n['fonte'])} &middot; {data_testo}</div>
    </li>"""

if not voci:
    voci = "<li>Nessuna notizia trovata al momento.</li>"

aggiornato = datetime.now().strftime("%d/%m/%Y %H:%M")

pagina = f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notizie su GTA 6</title>
  <style>
    body {{ font-family: Arial, sans-serif; max-width: 750px; margin: 40px auto; padding: 0 16px;
           background: #111; color: #eee; }}
    h1 {{ margin-bottom: 4px; }}
    .agg {{ color: #999; font-size: 14px; margin-bottom: 24px; }}
    ul {{ list-style: none; padding: 0; }}
    li {{ padding: 14px 0; border-bottom: 1px solid #333; }}
    a {{ color: #ff9ecb; font-size: 18px; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    .info {{ color: #999; font-size: 13px; margin-top: 4px; }}
  </style>
</head>
<body>
  <h1>Notizie su GTA 6</h1>
  <div class="agg">Ultimo aggiornamento: {aggiornato} &middot; {len(uniche)} notizie</div>
  <ul>{voci}
  </ul>
</body>
</html>
"""

# Scriviamo il file index.html nella stessa cartella dello script
with open("index.html", "w", encoding="utf-8") as f:
    f.write(pagina)

print()
print("Fatto! Trovate", len(uniche), "notizie. Apri index.html nel browser.")
