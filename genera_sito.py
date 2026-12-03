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
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urlencode, urlparse

import feedparser

# Fuso orario italiano. Se non è disponibile, si usa quello del computer.
try:
    from zoneinfo import ZoneInfo
    FUSO = ZoneInfo("Europe/Rome")
except Exception:
    FUSO = None

# Fonti da controllare. Per aggiungerne una: nuova riga con l'indirizzo del feed RSS
# (di solito si trova cliccando "RSS" in fondo al sito) e, se vuoi, il nome in NOMI qui sotto.
FEED = [
    # Italiane
    "https://multiplayer.it/feed/rss/news/",
    "https://www.everyeye.it/feed/feed_news_rss.asp",
    "https://it.ign.com/feed.xml",
    "https://www.spaziogames.it/feed",
    # Internazionali
    "https://feeds.feedburner.com/ign/all",
    "https://www.eurogamer.net/feed",
    "https://www.gamespot.com/feeds/news/",
    "https://www.videogameschronicle.com/feed/",
    "https://www.pcgamer.com/feeds.xml",
    "https://kotaku.com/feed",
    "https://www.polygon.com/rss/index.xml",
    "https://www.rockpapershotgun.com/feed",
    "https://www.gamesindustry.biz/feed",
    "https://insider-gaming.com/feed",
    "https://www.gameinformer.com/rss.xml",
]

# Nomi da mostrare sul sito (se un feed non è qui, si usa il titolo dichiarato dal feed)
NOMI = {
    "https://multiplayer.it/feed/rss/news/": "Multiplayer.it",
    "https://www.everyeye.it/feed/feed_news_rss.asp": "Everyeye.it",
    "https://it.ign.com/feed.xml": "IGN Italia",
    "https://www.spaziogames.it/feed": "SpazioGames",
    "https://feeds.feedburner.com/ign/all": "IGN",
    "https://www.eurogamer.net/feed": "Eurogamer",
    "https://www.gamespot.com/feeds/news/": "GameSpot",
    "https://www.videogameschronicle.com/feed/": "VGC",
    "https://www.pcgamer.com/feeds.xml": "PC Gamer",
    "https://kotaku.com/feed": "Kotaku",
    "https://www.polygon.com/rss/index.xml": "Polygon",
    "https://www.rockpapershotgun.com/feed": "Rock Paper Shotgun",
    "https://www.gamesindustry.biz/feed": "GamesIndustry.biz",
    "https://insider-gaming.com/feed": "Insider Gaming",
    "https://www.gameinformer.com/rss.xml": "Game Informer",
}

PAROLE_CHIAVE = ["gta 6", "gta vi", "gta6", "grand theft auto vi", "grand theft auto 6"]

# Traduzione dei titoli inglesi (servizio gratuito MyMemory).
# L'email serve solo per avere più traduzioni al giorno: arriva da un "secret" di GitHub.
EMAIL_MYMEMORY = os.environ.get("MYMEMORY_EMAIL", "").strip()
# Traduzione migliore con DeepL: la chiave arriva da un "secret" di GitHub (mai scriverla nel codice!)
CHIAVE_DEEPL = os.environ.get("DEEPL_API_KEY", "").strip()
MAX_TRADUZIONI_PER_GIRO = 40     # per non consumare tutto il limite giornaliero in una volta
TRADUZIONE_ATTIVA = True         # True = traduce in italiano i titoli inglesi. False = titoli nella lingua originale

SITO_URL = "https://stico-9.github.io/gta6-news/"   # indirizzo del sito (serve per l'anteprima nei link condivisi)
FILE_STATO = "stato.json"        # scheda rapida con i dati ufficiali, da aggiornare a mano
FILE_ARCHIVIO = "notizie.json"   # qui si accumulano tutte le notizie
MAX_ARCHIVIO = 2000              # numero massimo di notizie conservate
ULTIME = 30                      # quante notizie mostrare "in grande" in alto

MESI = ["Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno", "Luglio",
        "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre"]


# --- Etichette di verifica (automatiche, basate su fonte e titolo) ---
DOMINI_UFFICIALI = ("rockstargames.com", "take2games.com")
SOGGETTI = ["rockstar", "take-two", "take two"]
RUMOR_PAROLE = [
    "leak", "rumor", "rumour", "insider", "indiscrezion", "presunt", "trapel",
    "fuga di notizie", "speculazion", "speculation", "unconfirmed", "non confermat",
    "non conferma", "not confirm", "secondo fonti", "according to sources",
    "reportedly", "vocifer", "voci di corridoio",
]
CONFERMA_PAROLE = [
    "conferma", "confirm", "annunc", "announc", "ufficial", "official",
    "comunicato", "statement", "dichiara",
]
ETICHETTE = {
    "ufficiale": ("UFFICIALE", "Pubblicato da Rockstar Games o Take-Two."),
    "confermato": ("CONFERMATO", "Il titolo riporta una conferma o un annuncio di Rockstar o Take-Two. Etichetta automatica."),
    "rumor": ("RUMOR", "Il titolo parla di indiscrezioni o fughe di notizie: non confermato. Etichetta automatica."),
    "nessuna": ("NOTIZIA", "Nessun segnale di rumor né di conferma ufficiale nel titolo: verifica sempre la fonte. Etichetta automatica."),
}


def classifica(titolo, link):
    """Restituisce 'ufficiale', 'confermato', 'rumor' oppure '' (nessuna etichetta)."""
    host = urlparse(link).netloc.lower()
    for dominio in DOMINI_UFFICIALI:
        if host == dominio or host.endswith("." + dominio):
            return "ufficiale"
    testo = titolo.lower()
    # Il rumor ha la precedenza: nel dubbio non si dichiara una conferma
    if any(parola in testo for parola in RUMOR_PAROLE):
        return "rumor"
    if any(s in testo for s in SOGGETTI) and any(parola in testo for parola in CONFERMA_PAROLE):
        return "confermato"
    return ""


def badge(verifica):
    # Le notizie senza etichetta ('' o 'nessuna') mostrano l'etichetta neutra NOTIZIA
    verifica = verifica or "nessuna"
    if verifica in ETICHETTE:
        testo, aiuto = ETICHETTE[verifica]
        return f'<span class="badge v-{verifica}" title="{html.escape(aiuto)}">{testo}</span>'
    return ""


def e_italiano(link):
    """Le fonti italiane (indirizzi che finiscono in .it) non vanno tradotte."""
    host = urlparse(link).netloc.lower()
    # Indirizzi italiani: finiscono in .it oppure iniziano con "it." (come it.ign.com)
    return host.endswith(".it") or host.startswith("it.")


def traduci_mymemory(testo):
    """Piano B: traduce con MyMemory. Se non riesce restituisce ''."""
    parametri = {"q": testo, "langpair": "en|it"}
    if EMAIL_MYMEMORY:
        parametri["de"] = EMAIL_MYMEMORY
    url = "https://api.mymemory.translated.net/get?" + urlencode(parametri)
    try:
        richiesta = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(richiesta, timeout=15) as risposta:
            dati = json.load(risposta)
        risultato = html.unescape((dati.get("responseData") or {}).get("translatedText", "")).strip()
        # Se il limite giornaliero è finito, il servizio scrive un avviso al posto della traduzione
        if str(dati.get("responseStatus")) != "200" or not risultato or "MYMEMORY WARNING" in risultato.upper():
            print("  Traduzione non disponibile:", str(dati.get("responseDetails", ""))[:100])
            return ""
        return risultato
    except Exception as errore:
        print("  Traduzione non riuscita:", errore)
        return ""


deepl_bloccato = False  # diventa True se DeepL rifiuta la chiave o il limite è finito


def traduci_deepl(testo):
    """Traduce con DeepL. Se non riesce (chiave errata, limite finito...) restituisce ''."""
    global deepl_bloccato
    # Le chiavi gratuite usano un indirizzo diverso da quelle a pagamento. Quelle che finiscono
    # con ":fx" sono gratuite; per le altre proviamo prima l'indirizzo a pagamento e poi l'altro.
    gratis, pagamento = "api-free.deepl.com", "api.deepl.com"
    indirizzi = [gratis, pagamento] if CHIAVE_DEEPL.endswith(":fx") else [pagamento, gratis]
    corpo = json.dumps({"text": [testo], "source_lang": "EN", "target_lang": "IT"}).encode("utf-8")
    spiegazioni = {403: "chiave non valida", 456: "limite raggiunto", 429: "troppe richieste"}

    for host in indirizzi:
        richiesta = urllib.request.Request(
            f"https://{host}/v2/translate",
            data=corpo,
            headers={
                "Authorization": "DeepL-Auth-Key " + CHIAVE_DEEPL,
                "Content-Type": "application/json",
                "User-Agent": "gta6-news",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(richiesta, timeout=15) as risposta:
                dati = json.load(risposta)
            return dati["translations"][0]["text"].strip()
        except urllib.error.HTTPError as errore:
            if errore.code == 403 and host != indirizzi[-1]:
                continue  # forse la chiave appartiene all'altro tipo di piano: proviamo l'altro indirizzo
            print("  DeepL non disponibile:", errore.code, spiegazioni.get(errore.code, ""))
            if errore.code in (403, 456):
                deepl_bloccato = True  # inutile riprovare per le altre notizie di questo giro
            return ""
        except Exception as errore:
            print("  DeepL non raggiungibile:", errore)
            return ""
    return ""


def traduci(testo):
    """Usa DeepL se c'è la chiave; altrimenti, o se DeepL non risponde, MyMemory."""
    if CHIAVE_DEEPL and not deepl_bloccato:
        risultato = traduci_deepl(testo)
        if risultato:
            return risultato
    return traduci_mymemory(testo)


def attributo_originale(n):
    """Se il titolo è tradotto, il mouse sopra mostra il titolo originale."""
    if n.get("tradotto") and n.get("titolo_originale"):
        return f' title="Titolo originale: {html.escape(n["titolo_originale"], quote=True)}"'
    return ""


# --- Argomenti (assegnati in automatico dalle parole del titolo) ---
ARGOMENTI = {
    "aggiornamenti": ("Aggiornamenti e bug", r"\b(patch|update|aggiornament|hotfix|bug|glitch|fix|correzion)"),
    "online": ("GTA Online", r"\b(online|multiplayer|multigiocatore)"),
    "pc": ("Versione PC", r"\b(pc|steam|windows|epic games)\b"),
    "guide": ("Guide", r"\b(guid[ae]|walkthrough|how to|tips|trucchi|tutorial|dove trovare|where to find|come (ottenere|sbloccare|trovare|completare|guadagnare))"),
    "vendite": ("Vendite e Take-Two", r"\b(sales|vendit|venduto|vendut|sold|copie|copies|record|take-two|take two|zelnick|bookings|earnings|fatturat|ricav|revenue|billion|miliard|million|milion)"),
}


def senza_accenti(testo):
    """Minuscolo e senza accenti, per confronti e ricerche."""
    scomposto = unicodedata.normalize("NFD", testo.lower())
    return "".join(c for c in scomposto if not unicodedata.combining(c))


def argomenti(titolo):
    """Elenco degli argomenti di cui parla un titolo (può essere vuoto)."""
    testo = senza_accenti(titolo)
    return [chiave for chiave, (_, regola) in ARGOMENTI.items() if re.search(regola, testo)]


def dati_notizia(n):
    """Attributi HTML usati dalla ricerca e dai filtri della pagina."""
    testo = senza_accenti(" ".join([n.get("titolo", ""), n.get("titolo_originale", ""), n.get("fonte", "")]))
    return (
        ' data-testo="' + html.escape(testo, quote=True) + '"'
        ' data-fonte="' + html.escape(n.get("fonte", ""), quote=True) + '"'
        ' data-verifica="' + (n.get("verifica") or "nessuna") + '"'
        ' data-argomenti="' + " ".join(n.get("argomenti", [])) + '"'
    )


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
riepilogo = []  # per ogni fonte: nome, articoli letti, notizie su GTA 6 trovate

for indirizzo in FEED:
    print("Controllo:", indirizzo)
    letti = -1
    prima = len(trovate)
    try:
        feed = feedparser.parse(indirizzo, agent="Mozilla/5.0")
        letti = len(feed.entries)
        print("  Articoli letti:", letti)
        if feed.bozo:
            print("  Avviso feed:", feed.get("bozo_exception"))

        fonte = NOMI.get(indirizzo) or feed.feed.get("title", indirizzo)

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
                    "verifica": classifica(titolo, link),
                    "argomenti": argomenti(titolo),
                })
    except Exception as errore:
        print("  Problema con questo feed:", errore)
    riepilogo.append((NOMI.get(indirizzo, indirizzo), letti, len(trovate) - prima))

print()
print("RIEPILOGO FONTI (articoli letti / notizie su GTA 6):")
for nome, letti, gta in riepilogo:
    stato = "NON RISPONDE" if letti <= 0 else f"{letti} letti, {gta} su GTA 6"
    print(f"  {nome:<22} {stato}")

# --- 2) Unione con l'archivio ---
ora = time.time()
archivio = carica_archivio()
for vecchia in archivio:
    if "verifica" not in vecchia:
        vecchia["verifica"] = classifica(vecchia.get("titolo", ""), vecchia.get("link", ""))
    if "argomenti" not in vecchia:
        vecchia["argomenti"] = argomenti(vecchia.get("titolo_originale") or vecchia.get("titolo", ""))

# Con la traduzione spenta, i titoli già tradotti in passato tornano all'originale
if not TRADUZIONE_ATTIVA:
    for vecchia in archivio:
        if vecchia.get("tradotto") and vecchia.get("titolo_originale"):
            vecchia["titolo"] = vecchia["titolo_originale"]
            del vecchia["tradotto"]
            del vecchia["titolo_originale"]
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

# --- Traduzione dei titoli inglesi (una sola volta per notizia, poi resta salvata) ---
tradotte = 0
for n in (tutte if TRADUZIONE_ATTIVA else []):
    if e_italiano(n["link"]) or n.get("tradotto"):
        continue
    if tradotte >= MAX_TRADUZIONI_PER_GIRO:
        break
    originale = n.get("titolo_originale") or n["titolo"]
    italiano = traduci(originale)
    if not italiano:
        break  # servizio non disponibile o limite raggiunto: si riprova al prossimo giro
    n["titolo_originale"] = originale
    n["titolo"] = italiano
    n["tradotto"] = True
    tradotte += 1
    time.sleep(0.3)
if TRADUZIONE_ATTIVA:
    print("Titoli tradotti in questo giro:", tradotte)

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
    badge_v = badge(n.get("verifica", ""))

    immagine = ""
    if n.get("immagine"):
        # onerror: se l'immagine non si carica, la togliamo senza lasciare buchi
        immagine = (
            f'<img class="thumb" src="{html.escape(n["immagine"])}" alt="" '
            f'loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
        )

    schede += f"""
    <a class="card" href="{html.escape(n['link'])}" target="_blank" rel="noopener"{dati_notizia(n)}>
      {immagine}
      <div class="corpo">
        <div class="meta">
          <span class="fonte">{html.escape(n['fonte'])}</span>
          {nuovo}
          {badge_v}
          <span class="data">{data_testo}</span>
        </div>
        <h3{attributo_originale(n)}>{html.escape(n['titolo'])}</h3>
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

    archivio_html = '<section id="archivio"><h2 class="sezione">Archivio</h2>'
    for (anno, mese) in sorted(gruppi.keys(), reverse=True):
        voci = ""
        for n in gruppi[(anno, mese)]:
            d = data_da_timestamp(n["timestamp"]).strftime("%d/%m/%Y")
            badge_v = badge(n.get("verifica", ""))
            voci += f"""
        <a class="riga" href="{html.escape(n['link'])}" target="_blank" rel="noopener"{dati_notizia(n)}>
          <span class="rt"{attributo_originale(n)}>{html.escape(n['titolo'])}</span>
          <span class="rm">{badge_v}{html.escape(n['fonte'])} &middot; {d}</span>
        </a>"""
        archivio_html += f"""
    <details>
      <summary>{MESI[mese - 1]} {anno} <span class="conta">{len(gruppi[(anno, mese)])} notizie</span></summary>
      {voci}
    </details>"""
    archivio_html += "</section>"

# Legenda delle etichette: sempre visibile in fondo alla pagina, con tutte le etichette
DESCRIZIONI = [
    ('<span class="nuovo">NUOVO</span>', "pubblicata nelle ultime 24 ore"),
    (badge("ufficiale"), "pubblicata direttamente da Rockstar Games o Take-Two"),
    (badge("confermato"), "il titolo riporta una conferma o un annuncio di Rockstar o Take-Two"),
    (badge("rumor"), "il titolo parla di indiscrezioni, leak o voci non confermate: da leggere con cautela"),
    (badge("nessuna"), "nessun segnale di rumor né di conferma ufficiale nel titolo: verifica sempre la fonte"),
]
righe = "".join(f'<div class="voce">{etichetta} <span>{testo}</span></div>' for etichetta, testo in DESCRIZIONI)
legenda = (
    '<div class="legenda" id="etichette">'
    '<div class="titolo-legenda">Come leggere le etichette</div>'
    + righe
    + '<div class="nota">Le etichette sono assegnate in automatico da fonte e parole del titolo: '
    'non sono una verifica giornalistica e possono sbagliare. Nel dubbio vince "Rumor". '
    '"Notizia" non è una garanzia di affidabilità: indica solo che il titolo non contiene '
    'segnali di rumor né di conferma ufficiale.</div></div>'
)
info = ('<a class="info" href="#etichette" title="Come funzionano le etichette" '
        'aria-label="Come funzionano le etichette">i</a>')

# --- Scheda rapida (dati inseriti a mano in stato.json) ---
scheda_rapida = ""
try:
    with open(FILE_STATO, encoding="utf-8") as f:
        stato = json.load(f)
except Exception:
    stato = None

if isinstance(stato, dict) and stato.get("voci"):
    elementi = ""
    for voce in stato["voci"]:
        elementi += (
            '<div class="vs"><span class="vs-e">' + html.escape(str(voce.get("etichetta", ""))) + "</span>"
            '<span class="vs-v">' + html.escape(str(voce.get("valore", ""))) + "</span></div>"
        )
    note = ["Dati inseriti a mano"]
    try:
        data_controllo = datetime.strptime(str(stato.get("ultimo_controllo", "")), "%Y-%m-%d").date()
        note.append("verificati il " + data_controllo.strftime("%d/%m/%Y"))
        if (datetime.now(FUSO).date() - data_controllo).days > 30:
            note.append("potrebbero non essere aggiornati")
    except ValueError:
        pass
    fonte_stato = stato.get("fonte") or {}
    url_fonte = str(fonte_stato.get("url", ""))
    if url_fonte.startswith(("http://", "https://")):
        note.append(
            'fonte: <a href="' + html.escape(url_fonte, quote=True) + '" target="_blank" rel="noopener">'
            + html.escape(str(fonte_stato.get("nome", "link"))) + "</a>"
        )
    scheda_rapida = (
        '<div class="scheda-rapida">'
        '<div class="titolo-scheda">' + html.escape(str(stato.get("titolo", "Scheda rapida"))) + "</div>"
        '<div class="voci-scheda">' + elementi + "</div>"
        '<div class="nota-scheda">' + " &middot; ".join(note) + "</div></div>"
    )

# --- Barra di ricerca e filtri ---
filtri = ""
if tutte:
    opzioni_fonti = "".join(
        f'<option value="{html.escape(x, quote=True)}">{html.escape(x)}</option>'
        for x in sorted({n["fonte"] for n in tutte}, key=str.lower)
    )
    nomi_ver = {"ufficiale": "Ufficiale", "confermato": "Confermato", "rumor": "Rumor", "nessuna": "Notizia"}
    pres_ver = {n.get("verifica") or "nessuna" for n in tutte}
    opzioni_ver = "".join(f'<option value="{k}">{v}</option>' for k, v in nomi_ver.items() if k in pres_ver)
    pres_arg = {a for n in tutte for a in n.get("argomenti", [])}
    opzioni_arg = "".join(f'<option value="{k}">{ARGOMENTI[k][0]}</option>' for k in ARGOMENTI if k in pres_arg)
    filtri = (
        '<div class="filtri">'
        '<input id="cerca" type="search" placeholder="Cerca nelle notizie..." '
        'aria-label="Cerca nelle notizie" autocomplete="off">'
        '<select id="f-fonte" aria-label="Filtra per fonte"><option value="">Tutte le fonti</option>' + opzioni_fonti + "</select>"
        '<select id="f-verifica" aria-label="Filtra per etichetta"><option value="">Tutte le etichette</option>' + opzioni_ver + "</select>"
        '<select id="f-argomento" aria-label="Filtra per argomento"><option value="">Tutti gli argomenti</option>' + opzioni_arg + "</select>"
        '<button id="azzera" type="button" hidden>Azzera</button>'
        "</div>"
        '<div id="risultati" class="risultati" aria-live="polite"></div>'
        '<p id="nessuno" class="vuoto" hidden>Nessuna notizia corrisponde ai filtri.</p>'
    )

descrizione = (
    "Tutte le ultime notizie su GTA 6, raccolte in automatico da %d fonti italiane e internazionali "
    "e aggiornate ogni ora." % len(FEED)
)

aggiornato = datetime.now(FUSO).strftime("%d/%m/%Y alle %H:%M")

MODELLO = """<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Notizie su GTA 6</title>
  <meta name="description" content="{{DESCRIZIONE}}">
  <meta name="theme-color" content="#07050d">
  <link rel="canonical" href="{{SITO_URL}}">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="it_IT">
  <meta property="og:site_name" content="GTA 6 News">
  <meta property="og:title" content="GTA 6 News: tutte le ultime notizie">
  <meta property="og:description" content="{{DESCRIZIONE}}">
  <meta property="og:url" content="{{SITO_URL}}">
  <meta property="og:image" content="{{SITO_URL}}social.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="GTA 6 News: tutte le ultime notizie">
  <meta name="twitter:description" content="{{DESCRIZIONE}}">
  <meta name="twitter:image" content="{{SITO_URL}}social.jpg">
  <style>
    :root {
      --sfondo: #07050d;
      --scheda: #141120;
      --scheda-hover: #1c1830;
      --testo: #f1eef8;
      --testo-soft: #a9a3c2;
      --rosa: #ee4a8c;
      --arancio: #f2913f;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif;
      background: var(--sfondo);
      color: var(--testo);
      line-height: 1.45;
    }

    /* Sfondo: la baia di notte, col sole che tramonta dietro i grattacieli e si specchia nel mare */
    .sfondo {
      --orizzonte: 15vh;            /* altezza del mare: i grattacieli poggiano qui */
      --sole: min(46vw, 520px);     /* diametro del sole */
      --sole-x: 66%;                /* posizione orizzontale del sole */
      position: fixed;
      inset: 0;
      z-index: -1;
      overflow: hidden;
      background: linear-gradient(180deg,
        #04030a 0%, #0a0719 24%, #1a0c30 46%, #3d1242 62%,
        #7a1d52 74%, #c23f5e 83%, #f07a55 90%, #ffb070 100%);
    }
    .stelle {
      position: absolute;
      inset: 0 0 auto 0;
      width: 100%;
      height: 55vh;
      opacity: 0.85;
      -webkit-mask-image: linear-gradient(#000 30%, transparent);
      mask-image: linear-gradient(#000 30%, transparent);
    }
    .bagliore {
      position: absolute;
      left: 0;
      right: 0;
      bottom: var(--orizzonte);
      height: 75vh;
      background:
        radial-gradient(ellipse 38% 55% at var(--sole-x) 100%, rgba(255, 196, 120, 0.55) 0%, transparent 70%),
        radial-gradient(ellipse 85% 100% at 50% 100%, rgba(255, 110, 80, 0.55) 0%, rgba(210, 50, 115, 0.3) 45%, transparent 80%);
    }
    .sole {
      position: absolute;
      left: var(--sole-x);
      bottom: calc(var(--orizzonte) - var(--sole) * 0.22);
      width: var(--sole);
      aspect-ratio: 1;
      transform: translateX(-50%);
      border-radius: 50%;
      background: linear-gradient(180deg, #fff1b0 0%, #ffc66e 30%, #ff8a55 58%, #ff4f86 82%, #e8327a 100%);
      /* fasce orizzontali nella metà bassa del sole, sempre più larghe verso l'orizzonte */
      -webkit-mask-image: linear-gradient(180deg, #000 0 50%, transparent 50% 53%, #000 53% 60%, transparent 60% 64.5%,
        #000 64.5% 70.5%, transparent 70.5% 76%, #000 76% 81%, transparent 81% 87.5%, #000 87.5%);
      mask-image: linear-gradient(180deg, #000 0 50%, transparent 50% 53%, #000 53% 60%, transparent 60% 64.5%,
        #000 64.5% 70.5%, transparent 70.5% 76%, #000 76% 81%, transparent 81% 87.5%, #000 87.5%);
    }
    .mare {
      position: absolute;
      left: 0;
      right: 0;
      bottom: 0;
      height: var(--orizzonte);
      overflow: hidden;
      background: linear-gradient(180deg, #5a1745 0%, #2a0d2e 35%, #0e0716 100%);
      border-top: 1px solid rgba(255, 190, 130, 0.55);
    }
    .riflesso {
      position: absolute;
      top: 0;
      left: var(--sole-x);
      width: calc(var(--sole) * 1.15);
      height: 100%;
      transform: translateX(-50%);
      background: repeating-linear-gradient(180deg, rgba(255, 190, 120, 0.75) 0 2px, transparent 2px 7px);
      -webkit-mask-image: radial-gradient(ellipse 50% 100% at 50% 0%, #000 25%, transparent 72%);
      mask-image: radial-gradient(ellipse 50% 100% at 50% 0%, #000 25%, transparent 72%);
      animation: luccica 5s ease-in-out infinite alternate;
    }
    .riflesso.secondo {
      width: calc(var(--sole) * 1.6);
      opacity: 0.35;
      background: repeating-linear-gradient(180deg, rgba(255, 110, 160, 0.8) 0 1px, transparent 1px 9px);
      animation-duration: 7s;
      animation-direction: alternate-reverse;
    }
    @keyframes luccica {
      from { transform: translateX(-50%) scaleX(0.92); opacity: 0.75; }
      to { transform: translateX(-50%) scaleX(1.06); opacity: 1; }
    }
    .sfondo::after {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(ellipse at 50% 35%, transparent 50%, rgba(0, 0, 0, 0.5) 100%);
    }
    .grana {
      position: absolute;
      inset: 0;
      opacity: 0.07;
      background-image: url("data:image/svg+xml,%3Csvg%20xmlns%3D%27http%3A//www.w3.org/2000/svg%27%20width%3D%27200%27%20height%3D%27200%27%3E%3Cfilter%20id%3D%27n%27%3E%3CfeTurbulence%20type%3D%27fractalNoise%27%20baseFrequency%3D%270.8%27%20numOctaves%3D%272%27%20stitchTiles%3D%27stitch%27/%3E%3C/filter%3E%3Crect%20width%3D%27100%25%27%20height%3D%27100%25%27%20filter%3D%27url%28%23n%29%27/%3E%3C/svg%3E");
    }
    .skyline {
      position: absolute;
      left: 0;
      width: 100%;
    }
    .skyline.lontano { bottom: var(--orizzonte); height: 34vh; opacity: 0.95; }
    .skyline.vicino { bottom: var(--orizzonte); height: 17vh; }
    .palma {
      position: absolute;
      bottom: -6px;
      height: min(50vh, 460px);
      aspect-ratio: 260 / 400;
      transform-origin: 38% 100%;
      animation: ondeggia 9s ease-in-out infinite alternate;
    }
    .palma.sx { left: -3vw; }
    .palma.sx2 { left: 8vw; height: min(38vh, 350px); animation-duration: 11s; animation-delay: -4s; }
    .palma.dx { right: -4vw; height: min(40vh, 370px); transform: scaleX(-1); animation-duration: 10s; animation-delay: -2s; }
    @keyframes ondeggia {
      from { rotate: -1.2deg; }
      to { rotate: 1.5deg; }
    }
    @media (prefers-reduced-motion: reduce) {
      .palma, .riflesso { animation: none; }
    }

    header { text-align: center; padding: 52px 20px 34px; }
    header h1 {
      margin: 0;
      font-size: clamp(1.9rem, 6vw, 3rem);
      font-weight: 800;
      letter-spacing: 6px;
      text-transform: uppercase;
      color: #fff;
      text-shadow: 0 2px 24px rgba(238, 74, 140, 0.35);
    }
    .filetto {
      width: 72px;
      height: 3px;
      margin: 14px auto 14px;
      background: linear-gradient(90deg, var(--arancio), var(--rosa));
    }
    header p {
      margin: 0;
      font-size: 13px;
      letter-spacing: 2px;
      text-transform: uppercase;
      color: #cfc8e6;
    }
    .stato {
      display: inline-block;
      margin-top: 18px;
      padding: 6px 14px;
      border-radius: 4px;
      background: rgba(7, 5, 13, 0.65);
      border: 1px solid rgba(255, 255, 255, 0.14);
      font-size: 13px;
      color: #cfc8e6;
    }
    .stato strong { color: #fff; }

    main {
      width: min(820px, calc(100% - 24px));
      margin: 0 auto 40px;
      padding: 8px 18px 28px;
      background: rgba(7, 5, 13, 0.78);
      -webkit-backdrop-filter: blur(5px);
      backdrop-filter: blur(5px);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 10px;
    }
    .sezione {
      margin: 30px 0 14px;
      font-size: 0.95rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 3px;
      color: var(--testo-soft);
    }

    /* Schede con immagine */
    .card {
      display: flex;
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-left: 3px solid var(--rosa);
      border-radius: 6px;
      margin-bottom: 12px;
      overflow: hidden;
      text-decoration: none;
      color: inherit;
      transition: background 0.15s ease, border-color 0.15s ease;
    }
    .card:hover { background: var(--scheda-hover); border-left-color: var(--arancio); }
    .thumb {
      width: 220px;
      flex-shrink: 0;
      object-fit: cover;
      background: #0e0b1a;
    }
    .corpo { padding: 16px 20px; display: flex; flex-direction: column; min-width: 0; }
    .meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      font-size: 12px;
      margin-bottom: 8px;
    }
    .fonte {
      padding: 2px 8px;
      border-radius: 3px;
      background: rgba(255, 255, 255, 0.09);
      color: #d8d2ec;
      font-weight: 600;
      letter-spacing: 0.3px;
    }
    .nuovo {
      padding: 2px 7px;
      border-radius: 3px;
      background: var(--rosa);
      color: #fff;
      font-weight: 800;
      font-size: 10px;
      letter-spacing: 1px;
    }
    .data { color: var(--testo-soft); margin-left: auto; }
    .card h3 { margin: 0 0 10px; font-size: 1.1rem; line-height: 1.35; font-weight: 700; }
    .leggi { font-size: 13px; color: var(--arancio); font-weight: 600; margin-top: auto; }
    .vuoto { text-align: center; color: var(--testo-soft); padding: 40px 0; }

    /* Etichette di verifica */
    .badge {
      padding: 2px 7px;
      border-radius: 3px;
      font-weight: 800;
      font-size: 10px;
      letter-spacing: 1px;
      cursor: help;
    }
    .v-ufficiale { background: #23805a; color: #fff; }
    .v-confermato { background: #2f6fb5; color: #fff; }
    .v-rumor { background: #d9902b; color: #1a1005; }
    .v-nessuna { background: #4f4b5e; color: #f1eef8; }
    .info {
      display: inline-block;
      width: 18px;
      height: 18px;
      margin-left: 10px;
      border: 1px solid var(--testo-soft);
      border-radius: 50%;
      font-size: 11px;
      font-weight: 700;
      font-style: italic;
      line-height: 16px;
      text-align: center;
      text-transform: none;
      letter-spacing: 0;
      color: var(--testo-soft);
      text-decoration: none;
      vertical-align: middle;
    }
    .info:hover { color: #fff; border-color: #fff; }
    .legenda {
      width: min(820px, calc(100% - 24px));
      margin: 0 auto 14px;
      padding: 14px 18px;
      text-align: left;
      background: rgba(7, 5, 13, 0.78);
      border: 1px solid rgba(255, 255, 255, 0.08);
      border-radius: 8px;
      font-size: 13px;
    }
    .legenda .titolo-legenda {
      margin-bottom: 8px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: var(--testo-soft);
    }
    .legenda .voce { margin: 6px 0; }
    .legenda .voce span { color: #d8d2ec; margin-left: 4px; }
    .legenda .nota { margin-top: 10px; font-size: 12px; color: var(--testo-soft); }
    .rm .badge { margin-right: 6px; }

    [hidden] { display: none !important; }

    /* Scheda rapida */
    .scheda-rapida {
      margin: 18px 0 6px;
      padding: 14px 18px;
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-left: 3px solid var(--arancio);
      border-radius: 6px;
    }
    .titolo-scheda {
      margin-bottom: 10px;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 2px;
      color: var(--testo-soft);
    }
    .voci-scheda { display: flex; flex-wrap: wrap; gap: 14px 32px; }
    .vs { display: flex; flex-direction: column; gap: 2px; }
    .vs-e { font-size: 11px; color: var(--testo-soft); text-transform: uppercase; letter-spacing: 1px; }
    .vs-v { font-size: 15px; font-weight: 700; }
    .nota-scheda { margin-top: 10px; font-size: 12px; color: var(--testo-soft); }
    .nota-scheda a { color: var(--arancio); }

    /* Ricerca e filtri */
    .filtri { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; }
    .filtri input, .filtri select, .filtri button {
      font: inherit;
      font-size: 14px;
      color: var(--testo);
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.14);
      border-radius: 6px;
      padding: 9px 12px;
    }
    .filtri input { flex: 1 1 100%; min-width: 0; }
    .filtri select { flex: 1 1 150px; min-width: 0; }
    .filtri select option { background: #141120; color: #f1eef8; }
    .filtri input:focus, .filtri select:focus, .filtri button:focus { outline: 2px solid var(--rosa); outline-offset: 1px; }
    .filtri button { cursor: pointer; }
    .filtri button:hover { background: var(--scheda-hover); }
    .risultati { margin: 0 0 12px; font-size: 12px; color: var(--testo-soft); }
    .risultati:empty { display: none; }

    /* Archivio */
    details {
      background: var(--scheda);
      border: 1px solid rgba(255, 255, 255, 0.07);
      border-radius: 6px;
      margin-bottom: 8px;
      overflow: hidden;
    }
    summary { cursor: pointer; padding: 13px 18px; font-weight: 700; list-style: none; }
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

    footer { text-align: center; padding: 0 20px 40px; color: #cfc8e6; font-size: 12px; }
    footer > span {
      display: inline-block;
      padding: 8px 16px;
      border-radius: 4px;
      background: rgba(7, 5, 13, 0.75);
    }

    @media (max-width: 600px) {
      .sfondo { --orizzonte: 11vh; --sole: 78vw; --sole-x: 58%; }
      .skyline.lontano { height: 24vh; }
      .skyline.vicino { height: 12vh; }
      .palma { opacity: 0.8; }
      .palma.sx2 { display: none; }
      header h1 { letter-spacing: 4px; }
      .card { flex-direction: column; }
      .thumb { width: 100%; height: 190px; }
      .data { margin-left: 0; width: 100%; }
    }
  </style>
</head>
<body>
  <div class="sfondo" aria-hidden="true">
    <svg class="stelle" viewBox="0 0 1600 420" preserveAspectRatio="xMidYMin slice"><g fill="#fff2e0"><circle cx="1175" cy="420" r="0.8" opacity="0.9"/><circle cx="1561" cy="133" r="0.8" opacity="0.35"/><circle cx="298" cy="339" r="1.2" opacity="0.9"/><circle cx="1555" cy="376" r="1" opacity="0.7"/><circle cx="1577" cy="11" r="1" opacity="0.9"/><circle cx="405" cy="373" r="1" opacity="0.35"/><circle cx="395" cy="288" r="1.2" opacity="0.7"/><circle cx="1357" cy="411" r="1.2" opacity="0.35"/><circle cx="869" cy="171" r="0.8" opacity="0.7"/><circle cx="839" cy="412" r="1" opacity="0.9"/><circle cx="1432" cy="48" r="0.8" opacity="0.7"/><circle cx="199" cy="23" r="1.2" opacity="0.5"/><circle cx="1342" cy="184" r="1" opacity="0.5"/><circle cx="1054" cy="294" r="1.6" opacity="0.35"/><circle cx="1297" cy="185" r="0.8" opacity="0.9"/><circle cx="623" cy="182" r="1.2" opacity="0.35"/><circle cx="183" cy="256" r="1.6" opacity="0.5"/><circle cx="239" cy="311" r="1.6" opacity="0.7"/><circle cx="639" cy="368" r="0.8" opacity="0.9"/><circle cx="990" cy="114" r="0.8" opacity="0.5"/><circle cx="1429" cy="267" r="0.8" opacity="0.5"/><circle cx="1593" cy="86" r="0.8" opacity="0.7"/><circle cx="1142" cy="343" r="1.2" opacity="0.7"/><circle cx="767" cy="193" r="1.2" opacity="0.9"/><circle cx="592" cy="64" r="1.6" opacity="0.9"/><circle cx="110" cy="94" r="1" opacity="0.9"/><circle cx="196" cy="225" r="0.8" opacity="0.35"/><circle cx="1235" cy="343" r="1" opacity="0.9"/><circle cx="778" cy="407" r="0.8" opacity="0.9"/><circle cx="964" cy="155" r="1.6" opacity="0.9"/><circle cx="175" cy="98" r="1.6" opacity="0.7"/><circle cx="924" cy="249" r="1.6" opacity="0.5"/><circle cx="37" cy="11" r="1.2" opacity="0.35"/><circle cx="514" cy="301" r="1" opacity="0.5"/><circle cx="524" cy="257" r="1" opacity="0.7"/><circle cx="1058" cy="130" r="1" opacity="0.9"/><circle cx="1253" cy="248" r="1" opacity="0.9"/><circle cx="1344" cy="245" r="1" opacity="0.5"/><circle cx="1477" cy="193" r="1" opacity="0.7"/><circle cx="1299" cy="412" r="1" opacity="0.7"/><circle cx="750" cy="337" r="0.8" opacity="0.9"/><circle cx="1422" cy="308" r="1" opacity="0.7"/><circle cx="1323" cy="203" r="1" opacity="0.5"/><circle cx="595" cy="286" r="0.8" opacity="0.9"/><circle cx="116" cy="93" r="0.8" opacity="0.35"/><circle cx="1396" cy="367" r="1" opacity="0.7"/><circle cx="1018" cy="301" r="0.8" opacity="0.5"/><circle cx="316" cy="137" r="1.2" opacity="0.35"/><circle cx="864" cy="412" r="1.2" opacity="0.9"/><circle cx="155" cy="240" r="0.8" opacity="0.35"/><circle cx="759" cy="185" r="0.8" opacity="0.5"/><circle cx="1242" cy="162" r="0.8" opacity="0.35"/><circle cx="1286" cy="342" r="0.8" opacity="0.35"/><circle cx="92" cy="330" r="1" opacity="0.9"/><circle cx="1482" cy="35" r="1.6" opacity="0.35"/><circle cx="1436" cy="282" r="0.8" opacity="0.35"/><circle cx="329" cy="316" r="1.6" opacity="0.7"/><circle cx="1339" cy="231" r="1" opacity="0.35"/><circle cx="1305" cy="70" r="0.8" opacity="0.9"/><circle cx="981" cy="398" r="1" opacity="0.9"/><circle cx="1143" cy="141" r="1" opacity="0.35"/><circle cx="597" cy="186" r="1" opacity="0.7"/><circle cx="69" cy="42" r="1.2" opacity="0.7"/><circle cx="573" cy="140" r="1" opacity="0.9"/><circle cx="909" cy="190" r="0.8" opacity="0.35"/><circle cx="511" cy="417" r="1.2" opacity="0.5"/><circle cx="1096" cy="381" r="0.8" opacity="0.5"/><circle cx="688" cy="189" r="0.8" opacity="0.35"/><circle cx="1515" cy="391" r="0.8" opacity="0.9"/><circle cx="703" cy="39" r="0.8" opacity="0.35"/></g></svg>
    <div class="bagliore"></div>
    <div class="sole"></div>
    <svg class="skyline lontano" viewBox="0 0 1600 300" preserveAspectRatio="xMidYMax slice"><path d="M0 300V231H42V300ZM20 231V202H22V231ZM42 300V114H87V300ZM87 300V195H114V300ZM99 195V166H101V195ZM117 300V178H142V300ZM128 178V148H130V178ZM142 300V176H200V300ZM200 300V233H257V300ZM227 233V218H229V233ZM261 300V179H302V300ZM280 179V149H282V179ZM306 300V226H368V300ZM368 300V243H426V300ZM430 300V151H479V300ZM482 300V212H527V300ZM503 212V193H505V212ZM527 300V212H585V300ZM590 300V214H640V300ZM614 214V186H616V214ZM643 300V154H675V300ZM678 300V98H702V300ZM708 300V207H750V300ZM754 300V242H805V300ZM808 300V98H874V300ZM876 300V177H939V300ZM941 300V201H1008V300ZM1011 300V229H1055V300ZM1056 300V234H1096V300ZM1102 300V240H1155V300ZM1157 300V195H1187V300ZM1171 195V170H1173V195ZM1189 300V202H1254V300ZM1220 202V185H1222V202ZM1255 300V166H1291V300ZM1295 300V217H1328V300ZM1310 217V188H1312V217ZM1330 300V178H1391V300ZM1359 178V150H1361V178ZM1395 300V164H1458V300ZM1464 300V179H1529V300ZM1529 300V169H1581V300ZM1554 169V151H1556V169ZM1584 300V236H1616V300ZM1599 236V224H1601V236Z" fill="#150c25"/><path d="M19 250h3v4h-3ZM47 143h3v4h-3ZM47 263h3v4h-3ZM54 203h3v4h-3ZM54 243h3v4h-3ZM68 153h3v4h-3ZM68 213h3v4h-3ZM75 213h3v4h-3ZM75 263h3v4h-3ZM99 224h3v4h-3ZM122 207h3v4h-3ZM129 197h3v4h-3ZM129 227h3v4h-3ZM161 195h3v4h-3ZM161 215h3v4h-3ZM161 235h3v4h-3ZM168 205h3v4h-3ZM168 275h3v4h-3ZM175 225h3v4h-3ZM247 272h3v4h-3ZM280 228h3v4h-3ZM318 255h3v4h-3ZM325 265h3v4h-3ZM353 235h3v4h-3ZM353 255h3v4h-3ZM435 240h3v4h-3ZM442 250h3v4h-3ZM449 160h3v4h-3ZM449 210h3v4h-3ZM456 290h3v4h-3ZM508 221h3v4h-3ZM508 261h3v4h-3ZM595 233h3v4h-3ZM595 263h3v4h-3ZM595 273h3v4h-3ZM623 273h3v4h-3ZM648 203h3v4h-3ZM662 163h3v4h-3ZM662 193h3v4h-3ZM683 167h3v4h-3ZM690 107h3v4h-3ZM690 277h3v4h-3ZM727 286h3v4h-3ZM741 216h3v4h-3ZM813 147h3v4h-3ZM820 207h3v4h-3ZM820 287h3v4h-3ZM834 187h3v4h-3ZM841 167h3v4h-3ZM848 167h3v4h-3ZM855 147h3v4h-3ZM862 107h3v4h-3ZM862 207h3v4h-3ZM902 246h3v4h-3ZM909 226h3v4h-3ZM909 276h3v4h-3ZM916 266h3v4h-3ZM916 276h3v4h-3ZM946 230h3v4h-3ZM960 210h3v4h-3ZM960 290h3v4h-3ZM974 220h3v4h-3ZM1044 258h3v4h-3ZM1075 253h3v4h-3ZM1169 204h3v4h-3ZM1201 241h3v4h-3ZM1215 251h3v4h-3ZM1260 195h3v4h-3ZM1267 245h3v4h-3ZM1274 265h3v4h-3ZM1281 225h3v4h-3ZM1281 265h3v4h-3ZM1300 266h3v4h-3ZM1335 217h3v4h-3ZM1342 217h3v4h-3ZM1349 207h3v4h-3ZM1349 267h3v4h-3ZM1349 277h3v4h-3ZM1363 217h3v4h-3ZM1414 283h3v4h-3ZM1421 283h3v4h-3ZM1428 253h3v4h-3ZM1428 263h3v4h-3ZM1449 253h3v4h-3ZM1490 188h3v4h-3ZM1497 278h3v4h-3ZM1534 218h3v4h-3ZM1534 268h3v4h-3ZM1541 208h3v4h-3ZM1541 248h3v4h-3ZM1541 268h3v4h-3ZM1541 288h3v4h-3ZM1548 198h3v4h-3ZM1548 208h3v4h-3ZM1548 228h3v4h-3ZM1548 248h3v4h-3ZM1555 198h3v4h-3ZM1562 258h3v4h-3ZM1569 218h3v4h-3ZM1603 275h3v4h-3Z" fill="#ffb36b" opacity="0.7"/><path d="M33 250h3v4h-3ZM33 260h3v4h-3ZM33 270h3v4h-3ZM47 273h3v4h-3ZM54 183h3v4h-3ZM61 173h3v4h-3ZM61 253h3v4h-3ZM68 243h3v4h-3ZM75 273h3v4h-3ZM92 214h3v4h-3ZM122 247h3v4h-3ZM154 235h3v4h-3ZM212 262h3v4h-3ZM240 242h3v4h-3ZM240 252h3v4h-3ZM280 238h3v4h-3ZM346 275h3v4h-3ZM360 235h3v4h-3ZM435 170h3v4h-3ZM435 190h3v4h-3ZM456 230h3v4h-3ZM456 240h3v4h-3ZM463 180h3v4h-3ZM595 223h3v4h-3ZM616 223h3v4h-3ZM616 263h3v4h-3ZM630 273h3v4h-3ZM630 283h3v4h-3ZM648 283h3v4h-3ZM655 223h3v4h-3ZM655 253h3v4h-3ZM655 273h3v4h-3ZM683 187h3v4h-3ZM683 287h3v4h-3ZM690 267h3v4h-3ZM734 216h3v4h-3ZM813 137h3v4h-3ZM813 157h3v4h-3ZM827 247h3v4h-3ZM862 227h3v4h-3ZM881 186h3v4h-3ZM881 286h3v4h-3ZM888 276h3v4h-3ZM895 216h3v4h-3ZM902 226h3v4h-3ZM916 286h3v4h-3ZM923 206h3v4h-3ZM946 210h3v4h-3ZM988 250h3v4h-3ZM995 240h3v4h-3ZM1068 283h3v4h-3ZM1107 259h3v4h-3ZM1114 269h3v4h-3ZM1135 289h3v4h-3ZM1194 281h3v4h-3ZM1201 271h3v4h-3ZM1208 251h3v4h-3ZM1243 251h3v4h-3ZM1267 235h3v4h-3ZM1307 236h3v4h-3ZM1321 246h3v4h-3ZM1321 266h3v4h-3ZM1335 227h3v4h-3ZM1335 237h3v4h-3ZM1342 237h3v4h-3ZM1349 227h3v4h-3ZM1363 237h3v4h-3ZM1363 287h3v4h-3ZM1377 197h3v4h-3ZM1377 207h3v4h-3ZM1384 197h3v4h-3ZM1400 223h3v4h-3ZM1400 233h3v4h-3ZM1400 253h3v4h-3ZM1414 253h3v4h-3ZM1428 223h3v4h-3ZM1428 283h3v4h-3ZM1476 268h3v4h-3ZM1511 188h3v4h-3ZM1518 218h3v4h-3ZM1518 288h3v4h-3ZM1534 278h3v4h-3ZM1541 238h3v4h-3ZM1562 198h3v4h-3ZM1569 228h3v4h-3ZM1589 265h3v4h-3Z" fill="#ffb36b" opacity="0.35"/></svg>
    <svg class="skyline vicino" viewBox="0 0 1600 300" preserveAspectRatio="xMidYMax slice"><path d="M0 300V249H32V300ZM37 300V245H77V300ZM83 300V224H135V300ZM136 300V242H190V300ZM190 300V252H212V300ZM215 300V266H241V300ZM242 300V197H278V300ZM283 300V236H331V300ZM333 300V244H389V300ZM394 300V274H439V300ZM445 300V268H472V300ZM472 300V265H523V300ZM525 300V244H572V300ZM577 300V245H601V300ZM602 300V226H628V300ZM633 300V227H697V300ZM701 300V271H769V300ZM772 300V223H829V300ZM831 300V241H862V300ZM864 300V243H914V300ZM917 300V237H963V300ZM963 300V230H995V300ZM998 300V216H1020V300ZM1024 300V242H1093V300ZM1097 300V240H1139V300ZM1139 300V233H1172V300ZM1174 300V253H1217V300ZM1219 300V269H1256V300ZM1262 300V226H1295V300ZM1296 300V273H1361V300ZM1366 300V249H1403V300ZM1404 300V207H1473V300ZM1475 300V243H1528V300ZM1529 300V265H1566V300ZM1569 300V226H1617V300Z" fill="#06040b"/></svg>
    <div class="mare"><div class="riflesso secondo"></div><div class="riflesso"></div></div>
    <div class="grana"></div>
    <svg class="palma sx" viewBox="0 0 260 400">
      <defs>
        <g id="palma" fill="#06040b">
          <path d="M100 400 C104 300 118 220 130 150" fill="none" stroke="#06040b" stroke-width="8"/>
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
    <svg class="palma sx2" viewBox="0 0 260 400"><use href="#palma"/></svg>
    <svg class="palma dx" viewBox="0 0 260 400"><use href="#palma"/></svg>
  </div>
  <header>
    <h1>GTA 6 News</h1>
    <div class="filetto"></div>
    <p>Tutte le ultime notizie, raccolte in automatico</p>
    <div class="stato"><strong>{{NUMERO}}</strong> notizie raccolte &middot; aggiornato il {{AGGIORNATO}}</div>
  </header>
  <main>
    {{SCHEDA_RAPIDA}}
    <h2 class="sezione">Ultime notizie{{INFO}}</h2>
    {{FILTRI}}
    {{SCHEDE}}
    {{ARCHIVIO}}
  </main>
  <footer>
    {{LEGENDA}}
    <span>Ogni notizia rimanda all'articolo originale.{{NOTA}} Sito non ufficiale, non affiliato a Rockstar Games.</span>
  </footer>
  <script>
    (function () {
      var cerca = document.getElementById('cerca');
      if (!cerca) return;
      var fFonte = document.getElementById('f-fonte');
      var fVer = document.getElementById('f-verifica');
      var fArg = document.getElementById('f-argomento');
      var azzera = document.getElementById('azzera');
      var risultati = document.getElementById('risultati');
      var nessuno = document.getElementById('nessuno');
      var arch = document.getElementById('archivio');
      var voci = Array.prototype.slice.call(document.querySelectorAll('[data-testo]'));
      var dettagli = Array.prototype.slice.call(document.querySelectorAll('details'));

      function normalizza(s) {
        return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
      }

      function applica() {
        var t = normalizza(cerca.value.trim());
        var f = fFonte.value, v = fVer.value, a = fArg.value;
        var attivo = !!(t || f || v || a);
        var visibili = 0;
        voci.forEach(function (el) {
          var ok = (!t || el.getAttribute('data-testo').indexOf(t) !== -1) &&
                   (!f || el.getAttribute('data-fonte') === f) &&
                   (!v || el.getAttribute('data-verifica') === v) &&
                   (!a || (' ' + el.getAttribute('data-argomenti') + ' ').indexOf(' ' + a + ' ') !== -1);
          el.hidden = !ok;
          if (ok) visibili++;
        });
        dettagli.forEach(function (d) {
          var n = d.querySelectorAll('[data-testo]:not([hidden])').length;
          d.hidden = attivo && n === 0;
          d.open = attivo && n > 0;
        });
        if (arch) arch.hidden = attivo && arch.querySelectorAll('[data-testo]:not([hidden])').length === 0;
        azzera.hidden = !attivo;
        risultati.textContent = attivo ? (visibili === 1 ? 'Mostrata 1 notizia su ' : 'Mostrate ' + visibili + ' notizie su ') + voci.length : '';
        nessuno.hidden = !(attivo && visibili === 0);
      }

      cerca.addEventListener('input', applica);
      [fFonte, fVer, fArg].forEach(function (el) { el.addEventListener('change', applica); });
      azzera.addEventListener('click', function () {
        cerca.value = ''; fFonte.value = ''; fVer.value = ''; fArg.value = '';
        applica();
        cerca.focus();
      });
    })();
  </script>
</body>
</html>
"""

pagina = (
    MODELLO.replace("{{NUMERO}}", str(len(tutte)))
    .replace("{{AGGIORNATO}}", aggiornato)
    .replace("{{LEGENDA}}", legenda)
    .replace("{{INFO}}", info)
    .replace("{{SCHEDA_RAPIDA}}", scheda_rapida)
    .replace("{{FILTRI}}", filtri)
    .replace("{{DESCRIZIONE}}", descrizione)
    .replace("{{SITO_URL}}", SITO_URL)
    .replace("{{NOTA}}", " I titoli delle fonti inglesi sono tradotti automaticamente." if TRADUZIONE_ATTIVA else "")
    .replace("{{SCHEDE}}", schede)
    .replace("{{ARCHIVIO}}", archivio_html)
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(pagina)

print("Fatto! Apri index.html nel browser.")
