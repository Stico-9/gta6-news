# genera_sito.py
# 1) Legge i feed RSS e tiene le notizie su GTA 6 (con immagine di anteprima)
# 2) Le aggiunge all'archivio notizie.json, che cresce nel tempo
# 3) Crea la pagina index.html con le ultime notizie e l'archivio per mese

import calendar
import html
import json
import os
import re
import time
from datetime import datetime

import feedparser

# Fuso orario italiano. Se non è disponibile, si usa quello del computer.
try:
    from zoneinfo import ZoneInfo
    FUSO = ZoneInfo("Europe/Rome")
except Exception:
    FUSO = None

FEED = [
    "https://multiplayer.it/feed/rss/news/",
    "https://www.everyeye.it/feed/feed_news_rss.asp",
    "https://feeds.feedburner.com/ign/all",
    "https://www.eurogamer.net/feed",
    "https://www.gamespot.com/feeds/news/",
]

PAROLE_CHIAVE = ["gta 6", "gta vi", "gta6", "grand theft auto vi", "grand theft auto 6"]

FILE_ARCHIVIO = "notizie.json"   # qui si accumulano tutte le notizie
MAX_ARCHIVIO = 2000              # numero massimo di notizie conservate
ULTIME = 30                      # quante notizie mostrare "in grande" in alto

MESI = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio",
        "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]


def data_da_timestamp(ts):
    return datetime.fromtimestamp(ts, FUSO)


def parla_di_gta6(testo):
    testo = testo.lower()
    for parola in PAROLE_CHIAVE:
        if parola in testo:
            return True
    return False


def trova_immagine(articolo):
    """Cerca un'immagine di anteprima nell'articolo. Restituisce l'indirizzo o ''."""
    candidati = []

    for m in articolo.get("media_thumbnail", []) or []:
        candidati.append(m.get("url"))

    for m in articolo.get("media_content", []) or []:
        url = m.get("url") or ""
        tipo = (m.get("type") or "") + (m.get("medium") or "")
        if "image" in tipo or re.search(r"\.(jpe?g|png|webp|gif)(\?|$)", url, re.I):
            candidati.append(url)

    for e in articolo.get("enclosures", []) or []:
        if "image" in (e.get("type") or ""):
            candidati.append(e.get("href"))

    # Come ultima possibilità, la prima <img> dentro il testo dell'articolo
    testi = [articolo.get("summary", "")]
    for c in articolo.get("content", []) or []:
        testi.append(c.get("value", ""))
    for t in testi:
        trovata = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', t)
        if trovata:
            candidati.append(trovata.group(1))

    for url in candidati:
        if url and url.startswith(("http://", "https://")):
            # Il sito è https: le immagini http verrebbero bloccate dal browser
            return url.replace("http://", "https://", 1)
    return ""


def carica_archivio():
    if os.path.exists(FILE_ARCHIVIO):
        try:
            with open(FILE_ARCHIVIO, encoding="utf-8") as f:
                dati = json.load(f)
            if isinstance(dati, list):
                return dati
        except Exception as errore:
            print("Non riesco a leggere l'archivio:", errore)
    return []


# --- 1) Raccolta dai feed ---
trovate = []

for indirizzo in FEED:
    print("Controllo:", indirizzo)
    try:
        feed = feedparser.parse(indirizzo, agent="Mozilla/5.0")
        print("  Articoli letti:", len(feed.entries))
        if feed.bozo:
            print("  Avviso feed:", feed.get("bozo_exception"))

        fonte = feed.feed.get("title", indirizzo)

        for articolo in feed.entries:
            titolo = articolo.get("title", "")
            riassunto = articolo.get("summary", "")
            link = articolo.get("link", "")

            if link and parla_di_gta6(titolo + " " + riassunto):
                data = articolo.get("published_parsed") or articolo.get("updated_parsed")
                timestamp = calendar.timegm(data) if data else 0

                trovate.append({
                    "titolo": titolo,
                    "link": link,
                    "fonte": fonte,
                    "timestamp": timestamp,
                    "immagine": trova_immagine(articolo),
                })
    except Exception as errore:
        print("  Problema con questo feed:", errore)

# --- 2) Unione con l'archivio ---
ora = time.time()
archivio = carica_archivio()
per_link = {n["link"]: n for n in archivio if n.get("link")}

nuove = 0
for n in trovate:
    vecchia = per_link.get(n["link"])
    if vecchia is None:
        if not n["timestamp"]:
            n["timestamp"] = ora  # senza data: usiamo il momento in cui l'abbiamo trovata
        per_link[n["link"]] = n
        nuove += 1
    elif not vecchia.get("immagine") and n.get("immagine"):
        vecchia["immagine"] = n["immagine"]

tutte = sorted(per_link.values(), key=lambda n: n.get("timestamp", 0), reverse=True)
tutte = tutte[:MAX_ARCHIVIO]

with open(FILE_ARCHIVIO, "w", encoding="utf-8") as f:
    json.dump(tutte, f, ensure_ascii=False, indent=1)

print()
print("Notizie nuove aggiunte:", nuove, "| Totale in archivio:", len(tutte))

# --- 3) Costruzione della pagina ---
recenti = tutte[:ULTIME]
vecchie = tutte[ULTIME:]

schede = ""
for n in recenti:
    data_testo = data_da_timestamp(n["timestamp"]).strftime("%d/%m/%Y %H:%M")

    nuovo = ""
    if ora - n["timestamp"] < 86400:
        nuovo = '<span class="nuovo">NUOVO</span>'

    immagine = ""
    if n.get("immagine"):
        # onerror: se l'immagine non si carica, la togliamo senza lasciare buchi
        immagine = (
            f'<img class="thumb" src="{html.escape(n["immagine"])}" alt="" '
            f'loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
        )

    schede += f"""
    <a class="card" href="{html.escape(n['link'])}" target="_blank" rel="noopener">
      {immagine}
      <div class="corpo">
        <div class="meta">
          <span class="fonte">{html.escape(n['fonte'])}</span>
          {nuovo}
          <span class="data">{data_testo}</span>
        </div>
        <h3>{html.escape(n['titolo'])}</h3>
        <span class="leggi">Leggi l'articolo &rarr;</span>
      </div>
    </a>"""

if not schede:
    schede = '<p class="vuoto">Nessuna notizia trovata al momento. Riprova tra poco.</p>'

# Archivio: le notizie più vecchie, raggruppate per mese
archivio_html = ""
if vecchie:
    gruppi = {}
    for n in vecchie:
        d = data_da_timestamp(n["timestamp"])
        gruppi.setdefault((d.year, d.month), []).append(n)

    archivio_html = '<h2 class="sezione">Archivio</h2>'
    for (anno, mese) in sorted(gruppi.keys(), reverse=True):
        voci = ""
        for n in gruppi[(anno, mese)]:
            d = data_da_timestamp(n["timestamp"]).strftime("%d/%m/%Y")
            voci += f"""
        <a class="riga" href="{html.escape(n['link'])}" target="_blank" rel="noopener">
          <span class="rt">{html.escape(n['titolo'])}</span>
          <span class="rm">{html.escape(n['fonte'])} &middot; {d}</span>
        </a>"""
        archivio_html += f"""
    <details>
      <summary>{MESI[mese - 1]} {anno} <span class="conta">{len(gruppi[(anno, mese)])} notizie</span></summary>
      {voci}
    </details>"""

aggiornato = datetime.now(FUSO).strftime("%d/%m/%Y alle %H:%M")

MODELLO = """<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notizie su GTA 6</title>
  <style>
    :root {
      --sfondo: #0d0a1a;
      --scheda: #1a1530;
      --scheda-hover: #231c42;
      --testo: #f4f1ff;
      --testo-soft: #a49fc0;
      --rosa: #ff4f9a;
      --viola: #7b2ff7;
      --arancio: #ff9a3c;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif;
      background: var(--sfondo);
      color: var(--testo);
      line-height: 1.45;
    }
    header {
      text-align: center;
      padding: 56px 20px 40px;
      background:
        radial-gradient(ellipse at 50% 0%, rgba(255, 79, 154, 0.35), transparent 65%),
        linear-gradient(180deg, #2a0f4a 0%, var(--sfondo) 100%);
    }
    header h1 {
      margin: 0 0 8px;
      font-size: clamp(2rem, 7vw, 3.4rem);
      font-weight: 900;
      letter-spacing: 1px;
      background: linear-gradient(90deg, var(--arancio), var(--rosa), var(--viola));
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
    }
    header p { margin: 0; color: var(--testo-soft); }
    .stato {
      display: inline-block;
      margin-top: 18px;
      padding: 6px 16px;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.07);
      border: 1px solid rgba(255, 255, 255, 0.12);
      font-size: 14px;
      color: var(--testo-soft);
    }
    .stato strong { color: var(--testo); }
    main { max-width: 820px; margin: 0 auto; padding: 8px 16px 48px; }
    .sezione {
      margin: 32px 0 14px;
      font-size: 1.1rem;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: var(--testo-soft);
    }

    /* Schede con immagine */
    .card {
      display: flex;
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-left: 4px solid var(--rosa);
      border-radius: 14px;
      margin-bottom: 14px;
      overflow: hidden;
      text-decoration: none;
      color: inherit;
      transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease;
    }
    .card:hover {
      transform: translateY(-3px);
      background: var(--scheda-hover);
      border-left-color: var(--arancio);
    }
    .thumb {
      width: 220px;
      flex-shrink: 0;
      object-fit: cover;
      background: #120d24;
    }
    .corpo { padding: 18px 20px; display: flex; flex-direction: column; min-width: 0; }
    .meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      font-size: 13px;
      margin-bottom: 8px;
    }
    .fonte {
      padding: 2px 10px;
      border-radius: 999px;
      background: rgba(123, 47, 247, 0.25);
      color: #cdb6ff;
      font-weight: 600;
    }
    .nuovo {
      padding: 2px 8px;
      border-radius: 6px;
      background: linear-gradient(90deg, var(--rosa), var(--arancio));
      color: #1a0b1f;
      font-weight: 800;
      font-size: 11px;
      letter-spacing: 0.5px;
    }
    .data { color: var(--testo-soft); margin-left: auto; }
    .card h3 { margin: 0 0 10px; font-size: 1.15rem; line-height: 1.35; }
    .leggi { font-size: 14px; color: var(--rosa); font-weight: 600; margin-top: auto; }
    .vuoto { text-align: center; color: var(--testo-soft); padding: 40px 0; }

    /* Archivio */
    details {
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-radius: 12px;
      margin-bottom: 10px;
      overflow: hidden;
    }
    summary {
      cursor: pointer;
      padding: 14px 18px;
      font-weight: 700;
      list-style: none;
    }
    summary::-webkit-details-marker { display: none; }
    summary::before { content: "\\25B8  "; color: var(--rosa); }
    details[open] summary::before { content: "\\25BE  "; }
    .conta { color: var(--testo-soft); font-weight: 400; font-size: 13px; margin-left: 8px; }
    .riga {
      display: block;
      padding: 10px 18px;
      border-top: 1px solid rgba(255, 255, 255, 0.06);
      text-decoration: none;
      color: inherit;
    }
    .riga:hover { background: var(--scheda-hover); }
    .rt { display: block; font-size: 15px; }
    .rm { display: block; font-size: 12px; color: var(--testo-soft); margin-top: 2px; }

    footer {
      text-align: center;
      padding: 0 20px 40px;
      color: var(--testo-soft);
      font-size: 13px;
    }

    @media (max-width: 600px) {
      .card { flex-direction: column; }
      .thumb { width: 100%; height: 190px; }
      .data { margin-left: 0; width: 100%; }
    }
  </style>
</head>
<body>
  <header>
    <h1>GTA 6 NEWS</h1>
    <p>Tutte le ultime notizie, raccolte in automatico</p>
    <div class="stato"><strong>{{NUMERO}}</strong> notizie raccolte &middot; aggiornato il {{AGGIORNATO}}</div>
  </header>
  <main>
    <h2 class="sezione">Ultime notizie</h2>
    {{SCHEDE}}
    {{ARCHIVIO}}
  </main>
  <footer>
    Ogni notizia rimanda all'articolo originale. Sito non ufficiale, non affiliato a Rockstar Games.
  </footer>
</body>
</html>
"""

pagina = (
    MODELLO.replace("{{NUMERO}}", str(len(tutte)))
    .replace("{{AGGIORNATO}}", aggiornato)
    .replace("{{SCHEDE}}", schede)
    .replace("{{ARCHIVIO}}", archivio_html)
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(pagina)

print("Fatto! Apri index.html nel browser.")
