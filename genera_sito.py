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
      padding: 56px 20px 36px;
    }
    header h1 {
      margin: 0 0 8px;
      font-size: clamp(2rem, 7vw, 3.4rem);
      font-weight: 900;
      letter-spacing: 1px;
      background: linear-gradient(90deg, #ffd45e, var(--arancio), var(--rosa));
      -webkit-background-clip: text;
      background-clip: text;
      color: transparent;
      filter: drop-shadow(0 2px 14px rgba(255, 79, 154, 0.45));
    }
    header p { margin: 0; color: #e6dcff; }
    .stato {
      display: inline-block;
      margin-top: 18px;
      padding: 6px 16px;
      border-radius: 999px;
      background: rgba(13, 10, 26, 0.6);
      border: 1px solid rgba(255, 255, 255, 0.15);
      font-size: 14px;
      color: #d9d2f2;
    }
    .stato strong { color: var(--testo); }
    main {
      width: min(820px, calc(100% - 24px));
      margin: 0 auto 40px;
      padding: 8px 18px 28px;
      background: rgba(13, 10, 26, 0.78);
      -webkit-backdrop-filter: blur(6px);
      backdrop-filter: blur(6px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 20px;
    }
    .sezione {
      margin: 32px 0 14px;
      font-size: 1.1rem;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: var(--testo-soft);
    }

    /* Sfondo in stile Vice City */
    .sfondo {
      position: fixed;
      inset: 0;
      z-index: -1;
      overflow: hidden;
      background: linear-gradient(180deg, #12062e 0%, #3b0f6b 34%, #a3217c 62%, #ff5c7a 82%, #ff9a3c 100%);
    }
    .stelle {
      position: absolute;
      inset: 0 0 45% 0;
      background:
        radial-gradient(1.5px 1.5px at 8% 12%, #fff, transparent),
        radial-gradient(1px 1px at 17% 30%, #fff, transparent),
        radial-gradient(1.5px 1.5px at 27% 8%, #fff, transparent),
        radial-gradient(1px 1px at 38% 22%, #fff, transparent),
        radial-gradient(1.5px 1.5px at 49% 6%, #fff, transparent),
        radial-gradient(1px 1px at 58% 27%, #fff, transparent),
        radial-gradient(1.5px 1.5px at 69% 14%, #fff, transparent),
        radial-gradient(1px 1px at 78% 33%, #fff, transparent),
        radial-gradient(1.5px 1.5px at 88% 9%, #fff, transparent),
        radial-gradient(1px 1px at 95% 24%, #fff, transparent),
        radial-gradient(1px 1px at 12% 40%, #fff, transparent),
        radial-gradient(1px 1px at 63% 4%, #fff, transparent);
      opacity: 0.8;
    }
    .sole {
      position: absolute;
      left: 50%;
      bottom: 9vh;
      width: min(52vw, 460px);
      aspect-ratio: 1;
      transform: translateX(-50%);
      border-radius: 50%;
      background: linear-gradient(180deg, #ffe27a 0%, #ff9a3c 45%, #ff4f9a 100%);
      box-shadow: 0 0 90px 20px rgba(255, 79, 154, 0.45);
      -webkit-mask:
        linear-gradient(#000, #000) top / 100% 50% no-repeat,
        repeating-linear-gradient(to bottom, #000 0 14px, transparent 14px 24px) bottom / 100% 50% no-repeat;
      mask:
        linear-gradient(#000, #000) top / 100% 50% no-repeat,
        repeating-linear-gradient(to bottom, #000 0 14px, transparent 14px 24px) bottom / 100% 50% no-repeat;
    }
    .orizzonte {
      position: absolute;
      left: 0;
      right: 0;
      bottom: 0;
      height: 15vh;
      background: linear-gradient(180deg, rgba(8, 4, 15, 0) 0%, #08040f 70%);
    }
    .palma {
      position: absolute;
      bottom: -10px;
      height: min(62vh, 560px);
      aspect-ratio: 260 / 400;
    }
    .palma.sx { left: -3vw; }
    .palma.dx { right: -5vw; height: min(48vh, 440px); transform: scaleX(-1); }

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
      color: #d9d2f2;
      font-size: 13px;
    }
    footer span {
      display: inline-block;
      padding: 8px 16px;
      border-radius: 12px;
      background: rgba(13, 10, 26, 0.7);
    }

    @media (min-width: 900px) {
      .sole {
        left: auto;
        right: 6vw;
        top: 56px;
        bottom: auto;
        width: min(17vw, 230px);
        transform: none;
      }
    }
    @media (max-width: 600px) {
      .sole { width: 72vw; bottom: 12vh; }
      .palma { opacity: 0.7; }
      .card { flex-direction: column; }
      .thumb { width: 100%; height: 190px; }
      .data { margin-left: 0; width: 100%; }
    }
  </style>
</head>
<body>
  <div class="sfondo" aria-hidden="true">
    <div class="stelle"></div>
    <div class="sole"></div>
    <div class="orizzonte"></div>
    <svg class="palma sx" viewBox="0 0 260 400">
      <defs>
        <g id="palma" fill="#08040f">
          <path d="M100 400 C104 300 118 220 130 150" fill="none" stroke="#08040f" stroke-width="9"/>
          <path d="M130 150 C105 105 60 100 17 135 C60 125 100 130 130 150Z"/>
          <path d="M130 150 C110 120 85 80 50 62 C80 90 105 115 130 150Z"/>
          <path d="M130 150 C135 110 145 75 165 48 C155 85 145 115 130 150Z"/>
          <path d="M130 150 C155 110 200 100 243 130 C200 125 160 132 130 150Z"/>
          <path d="M130 150 C150 125 190 95 222 85 C195 110 160 130 130 150Z"/>
          <path d="M130 150 C95 150 50 170 25 215 C60 180 95 165 130 150Z"/>
          <path d="M130 150 C165 150 210 170 235 215 C200 180 165 165 130 150Z"/>
        </g>
      </defs>
      <use href="#palma"/>
    </svg>
    <svg class="palma dx" viewBox="0 0 260 400"><use href="#palma"/></svg>
  </div>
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
    <span>Ogni notizia rimanda all'articolo originale. Sito non ufficiale, non affiliato a Rockstar Games.</span>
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
