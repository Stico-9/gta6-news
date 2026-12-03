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
# La griglia sotto l'apertura (1 grande + 4 laterali) tiene un multiplo di 6 notizie, così le
# righe sono sempre piene a 3, 2 o 1 colonna; quelle che avanzano passano all'archivio.
in_griglia = max(0, (len(recenti) - 5) // 6 * 6)
vecchie = recenti[5 + in_griglia:] + vecchie
recenti = recenti[:5 + in_griglia]
oggi = datetime.now(FUSO).date()


def quando(n, con_ora=True):
    """'Oggi, 22:45', 'Ieri, 18:10' oppure '01/12/2026'."""
    d = data_da_timestamp(n["timestamp"])
    giorni = (oggi - d.date()).days
    if giorni == 0:
        return "Oggi, " + d.strftime("%H:%M") if con_ora else "Oggi"
    if giorni == 1:
        return "Ieri, " + d.strftime("%H:%M") if con_ora else "Ieri"
    return d.strftime("%d/%m/%Y")


def immagine_di(n, classe="foto"):
    """L'anteprima della fonte; se non si carica, resta il segnaposto colorato sotto."""
    if not n.get("immagine"):
        return ""
    return (
        f'<img class="{classe}" src="{html.escape(n["immagine"])}" alt="" '
        f'loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
    )


def etichette_di(n):
    nuovo = '<span class="nuovo">NUOVO</span>' if ora - n["timestamp"] < 86400 else ""
    return nuovo + badge(n.get("verifica", ""))


def link_di(n, classe):
    return f'<a class="{classe}" href="{html.escape(n["link"])}" target="_blank" rel="noopener"{dati_notizia(n)}>'


def titolo_di(n, tag):
    titolo = re.sub(r"\b(GTA) (6|VI)\b", r"\1&nbsp;\2", html.escape(n["titolo"]))
    return f'<{tag}{attributo_originale(n)}>{titolo}</{tag}>'


def fonte_e_data(n):
    return (f'<span class="fonte">{html.escape(n["fonte"])}</span>'
            f'<span class="data">{quando(n)}</span>')


# Apertura: la notizia più recente in grande, le quattro successive a lato
apertura = ""
if recenti:
    n = recenti[0]
    laterali = ""
    for m in recenti[1:5]:
        laterali += (
            link_di(m, "laterale")
            + f'<span class="mini">{immagine_di(m)}</span>'
            + '<span class="laterale-testo">'
            + f'<span class="etichette">{etichette_di(m)}</span>'
            + titolo_di(m, "h3")
            + f'<span class="meta">{fonte_e_data(m)}</span>'
            + "</span></a>"
        )
    apertura = (
        '<section class="apertura" aria-label="Notizie principali">'
        + link_di(n, "principale")
        + f'<span class="media">{immagine_di(n)}</span>'
        + '<span class="principale-testo">'
        + f'<span class="etichette">{etichette_di(n)}</span>'
        + titolo_di(n, "h2")
        + f'<span class="meta">{fonte_e_data(n)}</span>'
        + "</span></a>"
        + f'<div class="laterali">{laterali}</div>'
        + "</section>"
    )

# Griglia: le altre notizie recenti
schede = ""
for n in recenti[5:]:
    schede += (
        link_di(n, "card")
        + f'<span class="media">{immagine_di(n)}</span>'
        + '<span class="corpo">'
        + f'<span class="etichette">{etichette_di(n)}</span>'
        + titolo_di(n, "h3")
        + f'<span class="meta">{fonte_e_data(n)}</span>'
        + "</span></a>"
    )
if schede:
    schede = f'<div class="griglia">{schede}</div>'
if not recenti:
    schede = '<p class="vuoto">Nessuna notizia trovata al momento. Riprova tra poco.</p>'

# Archivio: le notizie più vecchie, raggruppate per mese
archivio_html = ""
if vecchie:
    gruppi = {}
    for n in vecchie:
        d = data_da_timestamp(n["timestamp"])
        gruppi.setdefault((d.year, d.month), []).append(n)

    archivio_html = '<section id="archivio" class="blocco"><h2 class="titolo-sezione">Archivio</h2>'
    for (anno, mese) in sorted(gruppi.keys(), reverse=True):
        voci = ""
        for n in gruppi[(anno, mese)]:
            voci += (
                link_di(n, "riga")
                + f'<span class="riga-data">{data_da_timestamp(n["timestamp"]).strftime("%d/%m")}</span>'
                + f'<span class="rt"{attributo_originale(n)}>{re.sub(r"\b(GTA) (6|VI)\b", r"\1&nbsp;\2", html.escape(n["titolo"]))}</span>'
                + f'<span class="rm">{badge(n.get("verifica", ""))}<span class="fonte">{html.escape(n["fonte"])}</span></span>'
                + "</a>"
            )
        archivio_html += (
            f'<details><summary>{MESI[mese - 1]} {anno} '
            f'<span class="conta">{len(gruppi[(anno, mese)])} notizie</span></summary>'
            f'<div class="righe">{voci}</div></details>'
        )
    archivio_html += "</section>"

# Legenda delle etichette: sempre visibile in fondo alla pagina, con tutte le etichette
DESCRIZIONI = [
    ('<span class="nuovo">NUOVO</span>', "pubblicata nelle ultime 24 ore"),
    (badge("ufficiale"), "pubblicata direttamente da Rockstar Games o Take-Two"),
    (badge("confermato"), "il titolo riporta una conferma o un annuncio di Rockstar o Take-Two"),
    (badge("rumor"), "il titolo parla di indiscrezioni, leak o voci non confermate: da leggere con cautela"),
    (badge("nessuna"), "nessun segnale di rumor né di conferma ufficiale nel titolo: verifica sempre la fonte"),
]
righe = "".join(f'<li>{etichetta}<span>{testo}</span></li>' for etichetta, testo in DESCRIZIONI)
legenda = (
    '<section class="legenda" id="etichette" aria-labelledby="titolo-legenda">'
    '<h2 class="titolo-sezione" id="titolo-legenda">Come leggere le etichette</h2>'
    f"<ul>{righe}</ul>"
    '<p class="nota">Le etichette sono assegnate in automatico da fonte e parole del titolo: '
    'non sono una verifica giornalistica e possono sbagliare. Nel dubbio vince "Rumor". '
    '"Notizia" non è una garanzia di affidabilità: indica solo che il titolo non contiene '
    "segnali di rumor né di conferma ufficiale.</p></section>"
)
info = ('<a class="info" href="#etichette" title="Come funzionano le etichette" '
        'aria-label="Come funzionano le etichette"><svg viewBox="0 0 16 16" aria-hidden="true">'
        '<circle cx="8" cy="8" r="6.6"/><path d="M8 7.2v4.2"/><circle class="punto" cx="8" cy="4.9" r=".55"/></svg></a>')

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
            '<div class="vs"><dt>' + html.escape(str(voce.get("etichetta", ""))) + "</dt>"
            "<dd>" + html.escape(str(voce.get("valore", ""))) + "</dd></div>"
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
        '<section class="scheda-rapida" aria-label="' + html.escape(str(stato.get("titolo", "Scheda rapida")), quote=True) + '">'
        '<h2>' + html.escape(str(stato.get("titolo", "Scheda rapida"))) + "</h2>"
        "<dl>" + elementi + "</dl>"
        '<p class="nota-scheda">' + " &middot; ".join(note) + "</p></section>"
    )

# --- Ricerca e filtri ---
filtri = ""
ricerca = ""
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
    ricerca = (
        '<label class="cerca"><span class="sr">Cerca nelle notizie</span>'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>'
        '<input id="cerca" type="search" placeholder="Cerca nelle notizie" autocomplete="off"></label>'
    )
    filtri = (
        '<div class="filtri">'
        '<select id="f-fonte" aria-label="Filtra per fonte"><option value="">Tutte le fonti</option>' + opzioni_fonti + "</select>"
        '<select id="f-verifica" aria-label="Filtra per etichetta"><option value="">Tutte le etichette</option>' + opzioni_ver + "</select>"
        '<select id="f-argomento" aria-label="Filtra per argomento"><option value="">Tutti gli argomenti</option>' + opzioni_arg + "</select>"
        '<button id="azzera" type="button" hidden>Azzera filtri</button>'
        '<span id="risultati" class="risultati" aria-live="polite"></span>'
        "</div>"
        '<p id="nessuno" class="vuoto" hidden>Nessuna notizia corrisponde ai filtri.</p>'
    )

# Scorciatoie per argomento nella barra in alto (solo quelli presenti in archivio)
scorciatoie = "".join(
    f'<a href="#ultime" data-argomento="{k}">{ARGOMENTI[k][0]}</a>'
    for k in ("guide", "online", "pc")
    if tutte and any(k in n.get("argomenti", []) for n in tutte)
)

descrizione = (
    "Tutte le ultime notizie su GTA 6, raccolte in automatico da %d fonti italiane e internazionali "
    "e aggiornate ogni ora." % len(FEED)
)

adesso = datetime.now(FUSO)
aggiornato = adesso.strftime("%d/%m/%Y alle %H:%M")
aggiornato_breve = adesso.strftime("%H:%M")

MODELLO = """<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>GTA 6 News: tutte le ultime notizie</title>
  <meta name="description" content="{{DESCRIZIONE}}">
  <meta name="theme-color" content="#0e0f13">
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
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700;800&family=Barlow+Condensed:wght@600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --fondo: #0e0f13;
      --superficie: #1a1c23;
      --superficie-2: #1f222a;
      --linea: #2a2e38;
      --testo: #f4f2ee;
      --testo-2: #a3a7b6;
      --rosa: #ff4f86;
      --arancio: #ff9a55;
      --tramonto: linear-gradient(160deg, #1a0c30 0%, #5a1745 38%, #c23f5e 70%, #ff9a55 100%);
      --largh: 1240px;
      color-scheme: dark;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; scroll-padding-top: 84px; }
    body {
      margin: 0;
      font-family: "Barlow", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
      font-size: 16px;
      background: var(--fondo);
      color: var(--testo);
      line-height: 1.45;
      -webkit-font-smoothing: antialiased;
      caret-color: var(--rosa);
      scrollbar-color: #3a3e4a var(--fondo);
    }
    ::selection { background: var(--rosa); color: #14060c; }
    a { color: inherit; }
    :focus-visible { outline: 2px solid var(--rosa); outline-offset: 3px; border-radius: 4px; }
    [hidden] { display: none !important; }
    .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
    .contenitore { width: min(var(--largh), calc(100% - 40px)); margin: 0 auto; }

    /* Barra in alto */
    .barra {
      position: sticky;
      top: 0;
      z-index: 10;
      background: rgba(14, 15, 19, 0.92);
      -webkit-backdrop-filter: saturate(140%) blur(10px);
      backdrop-filter: saturate(140%) blur(10px);
      border-bottom: 0;
    }
    .barra::after { content: ""; display: block; height: 3px; background: linear-gradient(90deg, #5a1745 0%, #c23f5e 35%, #ff4f86 60%, #ff9a55 100%); }
    .barra .contenitore { display: flex; align-items: center; gap: 28px; height: 64px; }
    .logo { font-weight: 800; font-size: 22px; letter-spacing: 0.06em; text-decoration: none; text-transform: uppercase; white-space: nowrap; }
    .logo b { color: var(--rosa); font-weight: 800; }
    .naviga { display: flex; gap: 22px; }
    .naviga a { font-weight: 600; font-size: 15px; color: var(--testo-2); text-decoration: none; padding: 6px 0; border-bottom: 2px solid transparent; }
    .naviga a:hover { color: var(--testo); border-bottom-color: var(--rosa); }
    .cerca { position: relative; margin-left: auto; width: min(340px, 34vw); }
    .cerca svg { position: absolute; left: 12px; top: 50%; width: 18px; height: 18px; transform: translateY(-50%); fill: none; stroke: var(--testo-2); stroke-width: 2; stroke-linecap: round; }
    .cerca input {
      width: 100%;
      font: inherit;
      font-size: 15px;
      color: var(--testo);
      background: var(--superficie-2);
      border: 1px solid var(--linea);
      border-radius: 8px;
      padding: 9px 12px 9px 38px;
    }
    .cerca input::placeholder { color: #8f93a3; }
    .cerca input:focus { outline: none; border-color: var(--rosa); background: var(--superficie); }
    .aggiornato { font-size: 13px; color: var(--testo-2); white-space: nowrap; }
    .aggiornato strong { color: var(--testo); font-weight: 600; }

    /* Etichette */
    .etichette { display: flex; flex-wrap: wrap; gap: 6px; }
    .nuovo, .badge {
      display: inline-block;
      padding: 3px 7px 2px;
      border-radius: 4px;
      font-family: "Barlow Condensed", "Barlow", sans-serif;
      font-weight: 700;
      font-size: 12px;
      line-height: 1.2;
      letter-spacing: 0.08em;
    }
    .nuovo { background: var(--rosa); color: #14060c; }
    .badge { cursor: help; }
    .v-ufficiale { background: #1a7a4f; color: #fff; }
    .v-confermato { background: #2f6fb5; color: #fff; }
    .v-rumor { background: #e09a2f; color: #1a1005; }
    .v-nessuna { background: transparent; color: #b9bccb; box-shadow: inset 0 0 0 1px #464a58; }
    .principale .v-nessuna { background: rgba(14, 15, 19, 0.72); color: #e8e9ef; box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.28); }
    .meta { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 14px; color: var(--testo-2); }
    .meta .fonte { font-weight: 600; color: var(--testo); }

    /* Segnaposto quando manca la foto della fonte */
    .media, .mini { display: block; position: relative; overflow: hidden; background: var(--tramonto); }
    .media img, .mini img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s cubic-bezier(.2, .8, .2, 1); }

    /* Apertura */
    .apertura { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: 24px; margin-top: 28px; }
    .principale { position: relative; display: block; min-height: 460px; border-radius: 12px; overflow: hidden; text-decoration: none; }
    .principale .media { position: absolute; inset: 0; }
    .principale .media::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(8, 8, 12, 0) 35%, rgba(8, 8, 12, 0.6) 62%, rgba(8, 8, 12, 0.94) 100%); }
    .principale-testo { position: absolute; left: 0; right: 0; bottom: 0; padding: 32px; display: flex; flex-direction: column; gap: 12px; }
    .principale h2 { margin: 0; font-size: clamp(1.6rem, 2.6vw, 2.35rem); line-height: 1.12; font-weight: 800; letter-spacing: -0.01em; max-width: 26ch; text-wrap: balance; }
    .principale .meta { color: #d3d5de; }
    .principale:hover img, .card:hover img, .laterale:hover img { transform: scale(1.04); }
    .principale:hover h2 { text-decoration: underline; text-decoration-color: var(--rosa); text-decoration-thickness: 2px; text-underline-offset: 5px; }

    .laterali { display: flex; flex-direction: column; }
    .laterale { display: grid; grid-template-columns: 128px minmax(0, 1fr); gap: 14px; padding: 14px 0; border-bottom: 1px solid var(--linea); text-decoration: none; }
    .laterale:first-child { padding-top: 0; }
    .laterale:last-child { border-bottom: 0; }
    .mini { aspect-ratio: 16 / 10; border-radius: 8px; }
    .laterale-testo { display: flex; flex-direction: column; gap: 6px; min-width: 0; }
    .laterale h3 { margin: 0; font-size: 17px; line-height: 1.28; font-weight: 700; }
    .laterale:hover h3, .card:hover h3 { color: #ffd1df; }
    .laterale .meta { font-size: 13px; }

    /* Scheda rapida */
    .scheda-rapida {
      display: grid;
      grid-template-columns: auto 1fr;
      align-items: center;
      gap: 6px 28px;
      margin-top: 28px;
      padding: 18px 24px;
      background:
        radial-gradient(120% 180% at 100% 100%, rgba(255, 154, 85, 0.22) 0%, transparent 55%),
        linear-gradient(100deg, rgba(90, 23, 69, 0.55) 0%, rgba(194, 63, 94, 0.28) 55%, rgba(26, 28, 35, 0.9) 100%),
        var(--superficie);
      border: 1px solid rgba(255, 154, 85, 0.28);
      border-radius: 12px;
    }
    .scheda-rapida h2 { margin: 0; font-size: 20px; font-weight: 800; letter-spacing: 0.02em; }
    .scheda-rapida dl { margin: 0; display: flex; flex-wrap: wrap; gap: 10px 36px; }
    .vs dt { font-size: 13px; color: var(--testo-2); }
    .vs dd { margin: 0; font-size: 16px; font-weight: 700; }
    .nota-scheda { grid-column: 1 / -1; margin: 6px 0 0; font-size: 13px; color: var(--testo-2); }
    .nota-scheda a { color: var(--arancio); text-underline-offset: 3px; }

    /* Sezioni */
    .blocco { margin-top: 56px; }
    .titolo-sezione { display: flex; align-items: center; gap: 12px; margin: 0 0 18px; font-size: 26px; font-weight: 800; letter-spacing: -0.005em; }
    .titolo-sezione::before { content: ""; width: 12px; height: 12px; border-radius: 3px; background: linear-gradient(135deg, #ff4f86, #ff9a55); }
    .info {
      display: inline-grid;
      place-items: center;
      width: 22px;
      height: 22px;
      border: 1px solid var(--linea);
      border-radius: 50%;
      font-size: 13px;
      font-weight: 700;
      color: var(--testo-2);
      text-decoration: none;
    }
    .info:hover { color: var(--testo); border-color: var(--testo-2); }
    .info svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; }
    .info .punto { fill: currentColor; }
    .fresco { margin-left: auto; font-size: 14px; font-weight: 500; color: var(--testo-2); display: none; }
    .fresco strong { color: var(--testo); font-weight: 600; }

    /* Filtri */
    .filtri { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin: 0 0 22px; }
    .filtri select, .filtri button {
      font: inherit;
      font-size: 15px;
      font-weight: 500;
      color: var(--testo);
      background: var(--superficie-2);
      border: 1px solid var(--linea);
      border-radius: 8px;
      padding: 9px 34px 9px 12px;
      min-width: 0;
    }
    .filtri select {
      -webkit-appearance: none;
      appearance: none;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath d='M1 1.5 6 6.5 11 1.5' fill='none' stroke='%23a3a7b6' stroke-width='1.6'/%3E%3C/svg%3E");
      background-repeat: no-repeat;
      background-position: right 12px center;
      background-size: 12px 8px;
      cursor: pointer;
    }
    .filtri select option { background: #17191f; color: #f4f2ee; }
    .filtri select:hover, .filtri button:hover { border-color: #444958; }
    .filtri button { padding-right: 12px; cursor: pointer; color: var(--rosa); }
    .risultati { font-size: 14px; color: var(--testo-2); }
    .risultati:empty { display: none; }
    .vuoto { text-align: center; color: var(--testo-2); padding: 40px 0; }

    /* Griglia */
    .griglia { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px 24px; }
    .card { display: flex; flex-direction: column; gap: 14px; text-decoration: none; }
    .card .media { aspect-ratio: 16 / 9; border-radius: 10px; }
    .corpo { display: flex; flex-direction: column; gap: 8px; }
    .card h3 { margin: 0; font-size: 19px; line-height: 1.28; font-weight: 700; text-wrap: pretty; }

    /* Archivio */
    details { border-top: 1px solid var(--linea); }
    details:last-child { border-bottom: 1px solid var(--linea); }
    summary { display: flex; align-items: baseline; gap: 12px; padding: 16px 4px; cursor: pointer; list-style: none; font-size: 19px; font-weight: 700; }
    summary::-webkit-details-marker { display: none; }
    summary::after {
      content: "";
      margin-left: auto;
      align-self: center;
      width: 14px;
      height: 14px;
      background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 14 14'%3E%3Cpath d='M1 7h12M7 1v12' fill='none' stroke='%23a3a7b6' stroke-width='1.6' stroke-linecap='round'/%3E%3C/svg%3E") no-repeat center / contain;
    }
    details[open] summary::after { background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 14 14'%3E%3Cpath d='M1 7h12' fill='none' stroke='%23a3a7b6' stroke-width='1.6' stroke-linecap='round'/%3E%3C/svg%3E"); }
    summary:hover { color: #ffd1df; }
    .conta { font-size: 14px; font-weight: 500; color: var(--testo-2); }
    .righe { padding-bottom: 12px; }
    .riga { display: grid; grid-template-columns: 56px minmax(0, 1fr) auto; gap: 16px; align-items: baseline; padding: 11px 4px; border-top: 1px solid #1f222a; text-decoration: none; }
    .riga:hover { background: var(--superficie); }
    .riga:hover .rt { color: #ffd1df; }
    .riga-data { font-size: 14px; color: var(--testo-2); font-variant-numeric: tabular-nums; }
    .rt { font-size: 16px; font-weight: 500; line-height: 1.35; }
    .rm { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--testo-2); white-space: nowrap; }

    /* Legenda e piè di pagina */
    .legenda { margin-top: 56px; padding: 24px; background: var(--superficie); border: 1px solid var(--linea); border-radius: 12px; }
    .legenda .titolo-sezione { font-size: 20px; }
    .legenda ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
    .legenda li { display: flex; align-items: flex-start; gap: 12px; font-size: 15px; color: #d3d5de; }
    .legenda li > :first-child { flex: 0 0 auto; min-width: 92px; text-align: center; }
    .legenda .nota { margin: 16px 0 0; font-size: 14px; color: var(--testo-2); max-width: 75ch; }
    footer { margin: 40px 0 0; padding: 24px 0 40px; border-top: 1px solid var(--linea); font-size: 14px; color: var(--testo-2); }
    footer .contenitore { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 24px; }
    footer .logo { font-size: 16px; color: var(--testo); }

    @media (prefers-reduced-motion: reduce) {
      html { scroll-behavior: auto; }
      .media img, .mini img { transition: none; }
    }
    @media (max-width: 1080px) {
      .naviga, .aggiornato { display: none; }
      .fresco { display: inline; }
      .griglia { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 860px) {
      .apertura { grid-template-columns: 1fr; }
      .principale { min-height: 380px; }
      .scheda-rapida { grid-template-columns: 1fr; }
    }
    @media (max-width: 600px) {
      .contenitore { width: calc(100% - 28px); }
      .barra .contenitore { gap: 14px; height: 58px; }
      .logo { font-size: 19px; }
      .cerca { width: auto; flex: 1; }
      .principale { min-height: 340px; border-radius: 10px; }
      .principale-testo { padding: 20px; }
      .laterale { grid-template-columns: 104px minmax(0, 1fr); }
      .griglia { grid-template-columns: 1fr; gap: 28px; }
      .griglia .card:nth-child(n+4) { display: grid; grid-template-columns: 104px minmax(0, 1fr); gap: 14px; padding-top: 16px; border-top: 1px solid var(--linea); margin-top: -12px; }
      .griglia .card:nth-child(n+4) .media { aspect-ratio: 16 / 10; border-radius: 8px; }
      .griglia .card:nth-child(n+4) h3 { font-size: 17px; }
      .griglia .card:nth-child(n+4) .meta { font-size: 13px; }
      .filtri select { flex: 1 1 calc(50% - 10px); }
      .riga { grid-template-columns: 44px minmax(0, 1fr); }
      .rm { grid-column: 2; white-space: normal; }
      .blocco { margin-top: 44px; }
    }
  </style>
</head>
<body>
  <header class="barra">
    <div class="contenitore">
      <a class="logo" href="#">GTA <b>6</b> News</a>
      <nav class="naviga" aria-label="Sezioni">
        <a href="#ultime">Ultime</a>
        <a href="#archivio">Archivio</a>
        {{SCORCIATOIE}}
        <a href="#etichette">Etichette</a>
      </nav>
      {{RICERCA}}
      <span class="aggiornato">Aggiornato alle <strong>{{AGGIORNATO_BREVE}}</strong> &middot; {{NUMERO}} notizie</span>
    </div>
  </header>
  <main class="contenitore">
    <h1 class="sr">GTA 6 News: tutte le ultime notizie su GTA 6, aggiornate il {{AGGIORNATO}}</h1>
    {{APERTURA}}
    {{SCHEDA_RAPIDA}}
    <section id="ultime" class="blocco">
      <h2 class="titolo-sezione">Ultime notizie {{INFO}}<span class="fresco">Aggiornato alle <strong>{{AGGIORNATO_BREVE}}</strong></span></h2>
      {{FILTRI}}
      {{SCHEDE}}
    </section>
    {{ARCHIVIO}}
    {{LEGENDA}}
  </main>
  <footer>
    <div class="contenitore">
      <span class="logo">GTA <b>6</b> News</span>
      <span>Ogni notizia rimanda all'articolo originale.{{NOTA}} Sito non ufficiale, non affiliato a Rockstar Games. Aggiornato il {{AGGIORNATO}}.</span>
    </div>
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
      var apertura = document.querySelector('.apertura');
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
        if (apertura) apertura.hidden = attivo && apertura.querySelectorAll('[data-testo]:not([hidden])').length === 0;
        azzera.hidden = !attivo;
        risultati.textContent = attivo ? (visibili === 1 ? 'Mostrata 1 notizia su ' : 'Mostrate ' + visibili + ' notizie su ') + voci.length : '';
        nessuno.hidden = !(attivo && visibili === 0);
      }

      cerca.addEventListener('input', function () {
        applica();
        if (cerca.value.trim()) {
          var ultime = document.getElementById('ultime');
          if (ultime && ultime.getBoundingClientRect().top > window.innerHeight) ultime.scrollIntoView();
        }
      });
      [fFonte, fVer, fArg].forEach(function (el) { el.addEventListener('change', applica); });
      Array.prototype.forEach.call(document.querySelectorAll('[data-argomento]'), function (a) {
        a.addEventListener('click', function (e) {
          e.preventDefault();
          fArg.value = a.getAttribute('data-argomento');
          applica();
          document.getElementById('ultime').scrollIntoView();
        });
      });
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
    .replace("{{AGGIORNATO_BREVE}}", aggiornato_breve)
    .replace("{{AGGIORNATO}}", aggiornato)
    .replace("{{LEGENDA}}", legenda)
    .replace("{{INFO}}", info)
    .replace("{{SCHEDA_RAPIDA}}", scheda_rapida)
    .replace("{{RICERCA}}", ricerca)
    .replace("{{SCORCIATOIE}}", scorciatoie)
    .replace("{{FILTRI}}", filtri)
    .replace("{{DESCRIZIONE}}", descrizione)
    .replace("{{SITO_URL}}", SITO_URL)
    .replace("{{NOTA}}", " I titoli delle fonti inglesi sono tradotti automaticamente." if TRADUZIONE_ATTIVA else "")
    .replace("{{APERTURA}}", apertura)
    .replace("{{SCHEDE}}", schede)
    .replace("{{ARCHIVIO}}", archivio_html)
)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(pagina)

print("Fatto! Apri index.html nel browser.")
