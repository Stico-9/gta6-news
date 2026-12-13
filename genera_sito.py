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
from datetime import datetime, timezone
from email.utils import format_datetime
from urllib.parse import quote, urlencode, urlparse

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

# Nome della fonte ricavato dall'indirizzo dell'articolo: così ogni testata ha un nome solo,
# anche per le notizie vecchie salvate col titolo del feed ("IGN All", "GameSpot - All News"...).
FONTI_PER_SITO = {
    "it.ign.com": "IGN Italia",
    "multiplayer.it": "Multiplayer.it",
    "everyeye.it": "Everyeye.it",
    "spaziogames.it": "SpazioGames",
    "ign.com": "IGN",
    "eurogamer.net": "Eurogamer",
    "gamespot.com": "GameSpot",
    "videogameschronicle.com": "VGC",
    "pcgamer.com": "PC Gamer",
    "kotaku.com": "Kotaku",
    "polygon.com": "Polygon",
    "rockpapershotgun.com": "Rock Paper Shotgun",
    "gamesindustry.biz": "GamesIndustry.biz",
    "insider-gaming.com": "Insider Gaming",
    "gameinformer.com": "Game Informer",
}

# Sulla pagina vanno solo le notizie che nel titolo parlano di GTA o di Rockstar,
# e niente promozioni. Le altre restano in notizie.json ma non si mostrano.
TEMA_NEL_TITOLO = re.compile(r"\b(gta|grand theft auto|rockstar|vice city|leonida)\b", re.I)
PROMOZIONE = re.compile(r"#ad\b|^\s*amazon\b|\bofferte?\b|\bin sconto\b|\bscontat|\bcoupon\b|\bcodice sconto\b", re.I)

# Traduzione dei titoli inglesi (servizio gratuito MyMemory).
# L'email serve solo per avere più traduzioni al giorno: arriva da un "secret" di GitHub.
EMAIL_MYMEMORY = os.environ.get("MYMEMORY_EMAIL", "").strip()
# Traduzione migliore con DeepL: la chiave arriva da un "secret" di GitHub (mai scriverla nel codice!)
CHIAVE_DEEPL = os.environ.get("DEEPL_API_KEY", "").strip()
MAX_TRADUZIONI_PER_GIRO = 40     # per non consumare tutto il limite giornaliero in una volta
TRADUZIONE_ATTIVA = True         # True = traduce in italiano i titoli inglesi. False = titoli nella lingua originale

SITO_URL = "https://stico-9.github.io/gta6-news/"   # indirizzo del sito (serve per l'anteprima nei link condivisi)
# Come si presenta lo script ai siti delle fonti. Un semplice "Mozilla/5.0" sembra un bot che
# finge di essere un browser, e alcuni siti (Polygon, Insider Gaming) lo bloccano.
AGENTE = "gta6-news/1.0 (+" + SITO_URL + ")"
FILE_STATO = "stato.json"        # scheda rapida con i dati ufficiali, da aggiornare a mano
FILE_ARCHIVIO = "notizie.json"   # qui si accumulano tutte le notizie
FILE_RSS = "feed.xml"            # feed RSS con le ultime notizie, per i lettori di notizie
MAX_ARCHIVIO = 2000              # numero massimo di notizie conservate
ULTIME = 30                      # quante notizie mostrare "in grande" in alto

GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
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
    "online": ("GTA Online", r"\b(gta|grand theft auto) (6 |vi )?online\b|\b(multiplayer|multigiocatore)\b"),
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


def fonte_di(link, attuale):
    host = urlparse(link or "").netloc.lower()
    for sito in sorted(FONTI_PER_SITO, key=len, reverse=True):
        if host == sito or host.endswith("." + sito):
            return FONTI_PER_SITO[sito]
    return attuale


def da_mostrare(n):
    """Vero se la notizia parla di GTA nel titolo e non è una promozione."""
    titoli = [n.get("titolo_originale") or "", n.get("titolo") or ""]
    return any(TEMA_NEL_TITOLO.search(t) for t in titoli) and not any(PROMOZIONE.search(t) for t in titoli)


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
        feed = feedparser.parse(indirizzo, agent=AGENTE)
        letti = len(feed.entries)
        print("  Articoli letti:", letti)
        if feed.bozo:
            print("  Avviso feed:", feed.get("bozo_exception"))

        fonte = NOMI.get(indirizzo) or feed.feed.get("title", indirizzo)

        for articolo in feed.entries:
            titolo = articolo.get("title", "")
            riassunto = articolo.get("summary", "")
            link = articolo.get("link", "")

            if link and parla_di_gta6(titolo + " " + riassunto) and da_mostrare({"titolo": titolo}):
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
    # ricalcolati ogni volta, così una regola corretta vale anche per le notizie già salvate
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
        n["aggiunta"] = int(ora)  # quando è comparsa sul sito: serve al segnale "Nuova"
        per_link[n["link"]] = n
        nuove += 1
    elif not vecchia.get("immagine") and n.get("immagine"):
        vecchia["immagine"] = n["immagine"]

for n in per_link.values():
    n["fonte"] = fonte_di(n.get("link"), n.get("fonte", ""))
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

nascoste = [n for n in tutte if not da_mostrare(n)]
tutte = [n for n in tutte if da_mostrare(n)]
print("Notizie nascoste perché fuori tema o promozioni:", len(nascoste))


# --- Stessa notizia da più fonti: si mostra una volta sola ---
# Due notizie sono la stessa se arrivano a meno di 2 giorni l'una dall'altra da fonti diverse e i
# titoli hanno in comune almeno 3 parole importanti e più della metà delle parole in tutto.
# Ogni notizia si confronta solo con la prima che l'ha data, così non si formano catene.
# Le doppie restano salvate in notizie.json: spariscono solo dalla pagina.
PAROLE_VUOTE = set("""gta grand theft auto rockstar games il lo la gli le una uno di da in con su per tra fra
    ma che chi non del della dei delle degli dello al alla ai alle agli nel nella nei nelle sul sulla sui sulle
    come piu anche gia ecco sono stato stata ha hanno essere tutto tutti tutte questo questa cosa cosi
    the an of to on for with and or but is are was were be been it its this that from at by as you your we
    our they their has have had not no all how what why who will can new about after into more than just""".split())
SOGLIA_DOPPIA = 0.55


def parole(titolo):
    """Le parole importanti di un titolo, accorciate a 6 lettere così 'vince' e 'vincitori' si avvicinano."""
    trovate = re.findall(r"[a-z0-9]+", senza_accenti(titolo or ""))
    return {p[:6] for p in trovate if len(p) > 2 and p not in PAROLE_VUOTE}


def stessa_notizia(a, b):
    for x, y in ((a.get("titolo"), b.get("titolo")),
                 (a.get("titolo_originale") or a.get("titolo"), b.get("titolo_originale") or b.get("titolo"))):
        pa, pb = parole(x), parole(y)
        comuni = len(pa & pb)
        if comuni >= 3 and comuni / len(pa | pb) >= SOGLIA_DOPPIA:
            return True
    return False


def unisci_doppie(lista):
    prime = []
    for n in sorted(lista, key=lambda n: max(n.get("timestamp") or 0, n.get("aggiunta") or 0)):
        arr = max(n.get("timestamp") or 0, n.get("aggiunta") or 0)
        unita = False
        for p in reversed(prime):
            if arr - max(p.get("timestamp") or 0, p.get("aggiunta") or 0) > 2 * 86400:
                break  # le prime più vecchie di 2 giorni non contano
            fonti = {p["fonte"]} | {d["fonte"] for d in p.get("_anche", [])}
            if n["fonte"] not in fonti and stessa_notizia(p, n):
                p.setdefault("_anche", []).append(n)
                unita = True
                break
        if not unita:
            prime.append(n)
    return sorted(prime, key=lambda n: n.get("timestamp", 0), reverse=True)


prima_unione = len(tutte)
tutte = unisci_doppie(tutte)
print("Notizie doppie unite a quella della prima fonte:", prima_unione - len(tutte))

print()
print("Notizie nuove aggiunte:", nuove, "| Notizie sulla pagina:", len(tutte))

# --- 3) Costruzione della pagina ---
FILE_POSTER = "poster.jpg"   # poster di GTA 6 per la scheda rapida: basta metterlo nella cartella del sito

def arrivo(n):
    """Quando la notizia è comparsa sul sito: l'ora di pubblicazione, o più tardi se il feed l'ha data in ritardo."""
    return int(max(n.get("timestamp") or 0, n.get("aggiunta") or 0))


TETTO_FONTE = ULTIME // 4    # nessuna fonte oltre un quarto delle ultime notizie
TETTO_APERTURA = 2           # e al massimo 2 delle 5 in apertura


def scegli_recenti(lista):
    """Le ultime notizie in ordine d'arrivo, senza mai rimescolarle: così le nuove stanno tutte
    in cima. Se una fonte supera il suo tetto, le sue notizie in più passano all'archivio."""
    recenti, resto, conta = [], [], {}
    for n in sorted(lista, key=arrivo, reverse=True):
        f = n["fonte"]
        tetto = TETTO_APERTURA if len(recenti) < 5 else TETTO_FONTE
        if len(recenti) < ULTIME and conta.get(f, 0) < tetto:
            recenti.append(n)
            conta[f] = conta.get(f, 0) + 1
        else:
            resto.append(n)
    return recenti, resto


recenti, vecchie = scegli_recenti(tutte)
# Sotto l'apertura (1 grande + 4 laterali) la griglia tiene un multiplo di 6 notizie, così le
# righe sono sempre piene a 3, 2 o 1 colonna; quelle che avanzano passano all'archivio.
in_griglia = max(0, (len(recenti) - 5) // 6 * 6)
# l'archivio resta in ordine di pubblicazione
vecchie = sorted(recenti[5 + in_griglia:] + vecchie, key=lambda n: n.get("timestamp", 0), reverse=True)
recenti = recenti[:5 + in_griglia]
oggi = datetime.now(FUSO).date()

# --- Etichette: solo NOTIZIA e GUIDA, assegnate dalle parole del titolo ---
TIPI = {
    "notizia": ("NOTIZIA", "Notizia", "articolo di notizie su GTA 6: verifica sempre la fonte"),
    "guida": ("GUIDA", "Guida", "guida, soluzione di una missione, trucchi o consigli per giocare"),
}


def tipo_di(n):
    return "guida" if "guide" in n.get("argomenti", []) else "notizia"


def chip(tipo):
    """Solo GUIDA ha un'etichetta visibile: una notizia senza etichetta è un articolo di notizie."""
    if tipo == "notizia":
        return ""
    testo, _, spiegazione = TIPI[tipo]
    return f'<span class="chip c-{tipo}" title="{html.escape(spiegazione[:1].upper() + spiegazione[1:], quote=True)}. Etichetta automatica.">{testo}</span>'


def dati_voce(n):
    """Attributi HTML usati dalla ricerca e dai filtri della pagina. Le doppie unite contano anche loro:
    la notizia si trova cercando il loro titolo o filtrando per la loro fonte."""
    gruppo = [n] + n.get("_anche", [])
    testo = senza_accenti(" ".join(m.get(k, "") for m in gruppo for k in ("titolo", "titolo_originale", "fonte")))
    return (
        ' data-testo="' + html.escape(testo, quote=True) + '"'
        ' data-fonte="' + html.escape("|".join(m["fonte"] for m in gruppo), quote=True) + '"'
        ' data-etichetta="' + tipo_di(n) + '"'
        ' data-argomenti="' + " ".join(n.get("argomenti", [])) + '"'
        ' data-arrivo="' + str(arrivo(n)) + '"'
    )


def in_ritardo(n):
    """Vero se la notizia è arrivata sul sito più di 15 minuti dopo l'ora di pubblicazione."""
    return arrivo(n) - (n.get("timestamp") or 0) > 900


def titolo_orario(n):
    """Per le notizie arrivate in ritardo, il suggerimento spiega i due orari."""
    if not in_ritardo(n):
        return ""
    pub = data_da_timestamp(n["timestamp"]).strftime("%d/%m alle %H:%M")
    arr = data_da_timestamp(arrivo(n)).strftime("%H:%M")
    return f' title="Pubblicata da {html.escape(n["fonte"], quote=True)} il {pub}, arrivata qui alle {arr}"'


def quando(n):
    """'Oggi, 22:45', 'Ieri, 18:10' oppure '01/12/2026'. Per le notizie arrivate in ritardo
    conta l'ora d'arrivo, così l'orario segue l'ordine della pagina e il segnale "Nuova"."""
    d = data_da_timestamp(arrivo(n))
    giorni = (oggi - d.date()).days
    if giorni == 0:
        return "Oggi, " + d.strftime("%H:%M")
    if giorni == 1:
        return "Ieri, " + d.strftime("%H:%M")
    return d.strftime("%d/%m/%Y")


def immagine_di(n):
    """L'anteprima della fonte; se non si carica, resta il segnaposto colorato sotto."""
    if not n.get("immagine"):
        return ""
    return (
        f'<img src="{html.escape(n["immagine"])}" alt="" '
        f'loading="lazy" referrerpolicy="no-referrer" onerror="this.remove()">'
    )


def titolo_html(n):
    # "GTA 6" non deve andare a capo tra le due parole
    return re.sub(r"\b(GTA) (6|VI)\b", r"\1&nbsp;\2", html.escape(n["titolo"]))


def link_di(n, classe):
    return f'<a class="{classe}" href="{html.escape(n["link"])}" target="_blank" rel="noopener"{dati_voce(n)}>'


def titolo_di(n, tag):
    return f'<{tag}{attributo_originale(n)}>{titolo_html(n)}</{tag}>'


def anche_su(n):
    """'anche su Multiplayer.it' oppure 'anche su 3 fonti', con l'elenco completo nel suggerimento."""
    altre = [m["fonte"] for m in n.get("_anche", [])]
    if not altre:
        return ""
    testo = "anche su " + (altre[0] if len(altre) == 1 else f"{len(altre)} fonti")
    return (f'<span class="anche" title="La stessa notizia è uscita anche su: {html.escape(", ".join(altre), quote=True)}">'
            f'{html.escape(testo)}</span>')


def meta_di(n):
    return (f'<span class="meta">{chip(tipo_di(n))}<span class="fonte">{html.escape(n["fonte"])}</span>'
            f'{anche_su(n)}<span class="data"{titolo_orario(n)}>{quando(n)}</span></span>')


# Apertura: la notizia più recente in grande, le quattro successive a lato
apertura = ""
if recenti:
    n = recenti[0]
    laterali = ""
    for m in recenti[1:5]:
        laterali += (
            link_di(m, "laterale")
            + f'<span class="mini">{immagine_di(m)}</span>'
            + '<span class="laterale-testo">' + titolo_di(m, "h3") + meta_di(m) + "</span></a>"
        )
    apertura = (
        '<div class="apertura">'
        + link_di(n, "principale")
        + f'<span class="media">{immagine_di(n)}</span>'
        + '<span class="principale-testo">' + titolo_di(n, "h3") + meta_di(n) + "</span></a>"
        + f'<div class="laterali">{laterali}</div>'
        + "</div>"
    )

# Griglia: le altre notizie recenti
schede = ""
for n in recenti[5:]:
    schede += (
        link_di(n, "card")
        + f'<span class="media">{immagine_di(n)}</span>'
        + '<span class="corpo">' + titolo_di(n, "h3") + meta_di(n) + "</span></a>"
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
        voci, giorno_prec = "", None
        for n in gruppi[(anno, mese)]:
            d = data_da_timestamp(n["timestamp"])
            if d.date() != giorno_prec:
                if giorno_prec is not None:
                    voci += "</div>"
                giorno_prec = d.date()
                voci += (f'<div class="giorno"><h3 class="giorno-titolo">'
                         f'{GIORNI[d.weekday()].capitalize()} {d.day} {MESI[d.month - 1].lower()}</h3>')
            voci += (
                link_di(n, "riga")
                + f'<span class="riga-data">{d.strftime("%H:%M")}</span>'
                + f'<span class="rt"{attributo_originale(n)}>{titolo_html(n)}</span>'
                + f'<span class="rm">{chip(tipo_di(n))}<span class="fonte">{html.escape(n["fonte"])}</span>{anche_su(n)}</span>'
                + "</a>"
            )
        voci += "</div>"
        archivio_html += (
            f'<details><summary>{MESI[mese - 1]} {anno} '
            f'<span class="conta">{len(gruppi[(anno, mese)])} notizie</span></summary>'
            f'<div class="righe">{voci}</div></details>'
        )
    archivio_html += "</section>"

# Legenda delle etichette
def maiuscola(t):
    return t[:1].upper() + t[1:]


righe = (f'<li>{chip("guida")}<span>{maiuscola(TIPI["guida"][2])}.</span></li>'
         f'<li><span class="senza">Senza etichetta</span><span>{maiuscola(TIPI["notizia"][2])}.</span></li>')
aiuto = (
    '<div id="aiuto-etichette" class="aiuto" popover>'
    '<h2>Come leggere le etichette</h2>'
    f'<ul>{righe}</ul>'
    '<p>Sono assegnate in automatico dalle parole del titolo e possono sbagliare.</p>'
    '<button type="button" class="aiuto-chiudi" popovertarget="aiuto-etichette" popovertargetaction="hide">Ho capito</button>'
    '</div>'
)
legenda = aiuto + (
    '<section class="legenda" id="etichette" aria-labelledby="titolo-legenda">'
    '<h2 class="titolo-sezione" id="titolo-legenda">Come leggere le etichette</h2>'
    f"<ul>{righe}</ul>"
    '<p class="nota">Le etichette sono assegnate in automatico dalle parole del titolo e possono sbagliare. '
    "Non sono una verifica dell'affidabilità: ogni notizia rimanda all'articolo originale, da cui conviene sempre partire.</p>"
    "</section>"
)
# Condivisione: link ai social, copia link e condivisione del telefono
TESTO_CONDIVISIONE = "GTA 6 News: tutte le ultime notizie su GTA 6 in un posto solo, aggiornate circa ogni ora"
_u, _t = quote(SITO_URL, safe=""), quote(TESTO_CONDIVISIONE, safe="")
ICONE = {
    "whatsapp": '<path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.2 20.8l4.5-1.2A8.8 8.8 0 1 0 12 3.2z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>'
                '<path d="M8.9 8.3c.2-.4.5-.5.8-.5h.5l1 2.2-.7.9c.5 1.1 1.3 1.9 2.4 2.4l.9-.7 2.2 1v.5c0 .3-.1.6-.5.8-.8.5-2.1.4-3.5-.4-1.5-.9-2.6-2.1-3.2-3.5-.3-.9-.3-1.7.1-2.2z" fill="currentColor"/>',
    "telegram": '<path d="M21 3.8 2.8 10.9l6.1 2.1L11 19.4l3.2-4 5 3.7zM8.9 13 21 3.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/>',
    "x": '<path d="M4 4h4.6L20 20h-4.6z" fill="currentColor"/><path d="M19.4 4l-6.2 7M4.6 20l6.2-7" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "facebook": '<path d="M13.6 21v-7.4h2.6l.4-3.1h-3V8.6c0-.9.3-1.5 1.6-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.3H8v3.1h2.6V21z" fill="currentColor"/>',
    "link": '<path d="M10 14a4.2 4.2 0 0 0 6 0l3-3a4.2 4.2 0 0 0-6-6l-1 1M14 10a4.2 4.2 0 0 0-6 0l-3 3a4.2 4.2 0 0 0 6 6l1-1" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/>',
    "nativa": '<path d="M12 15V3.5M7.5 7.5 12 3l4.5 4.5M5 12v7.5h14V12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
}

def icona(nome):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONE[nome]}</svg>'

social = [
    ("whatsapp", "WhatsApp", f"https://wa.me/?text={_t}%20{_u}"),
    ("telegram", "Telegram", f"https://t.me/share/url?url={_u}&text={_t}"),
    ("x", "X", f"https://x.com/intent/post?url={_u}&text={_t}"),
    ("facebook", "Facebook", f"https://www.facebook.com/sharer/sharer.php?u={_u}"),
]
pulsanti = "".join(
    f'<a class="pulsante p-{k}" href="{html.escape(u)}" target="_blank" rel="noopener" '
    f'aria-label="Condividi su {n}">{icona(k)}<span>{n}</span></a>'
    for k, n, u in social
)
condividi = (
    '<section class="condividi" id="condividi" aria-labelledby="titolo-condividi">'
    '<div class="condividi-testo">'
    '<h2 id="titolo-condividi">Condividi GTA 6 News</h2>'
    "<p>Hai un amico che aspetta ogni novità su GTA 6? Mandagli il sito: trova tutte le notizie in un posto solo.</p>"
    f'<p class="rss">Usi un lettore di notizie? C\'è anche il <a href="{FILE_RSS}">feed RSS</a>.</p>'
    "</div>"
    f'<div class="pulsanti">{pulsanti}'
    f'<button type="button" class="pulsante p-copia" data-url="{SITO_URL}">{icona("link")}<span>Copia link</span></button>'
    f'<button type="button" class="pulsante p-nativa" hidden data-messaggio="{html.escape(TESTO_CONDIVISIONE)}" data-url="{SITO_URL}">{icona("nativa")}<span>Altro…</span></button>'
    "</div>"
    '<p class="copiato" role="status" aria-live="polite"></p>'
    "</section>"
)

info = ('<button class="info" type="button" popovertarget="aiuto-etichette" title="Come leggere le etichette" '
        'aria-label="Come leggere le etichette"><svg viewBox="0 0 16 16" aria-hidden="true">'
        '<circle cx="8" cy="8" r="6.6"/><path d="M8 7.2v4.2"/><circle class="punto" cx="8" cy="4.9" r=".55"/></svg></button>')

# --- Scheda rapida (dati inseriti a mano in stato.json) con il poster ---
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
    # La nota mostra solo la fonte. La data di controllo non si vede, ma se ha più di
    # 30 giorni compare un avviso (scelta dell'utente, dicembre 2026).
    note = []
    try:
        data_controllo = datetime.strptime(str(stato.get("ultimo_controllo", "")), "%Y-%m-%d").date()
        if (datetime.now(FUSO).date() - data_controllo).days > 30:
            note.append("Dati da ricontrollare")
    except ValueError:
        pass
    fonte_stato = stato.get("fonte") or {}
    url_fonte = str(fonte_stato.get("url", ""))
    if url_fonte.startswith(("http://", "https://")):
        note.append(
            'Fonte: <a href="' + html.escape(url_fonte, quote=True) + '" target="_blank" rel="noopener">'
            + html.escape(str(fonte_stato.get("nome", "link"))) + "</a>"
        )
    poster = ""
    if os.path.exists(FILE_POSTER):
        poster = f'<img src="{FILE_POSTER}" alt="Poster di GTA 6" onerror="this.remove()">'
    titolo_scheda = html.escape(str(stato.get("titolo", "Scheda rapida")))
    scheda_rapida = (
        f'<aside class="scheda-rapida" aria-label="{titolo_scheda}">'
        f'<div class="poster">{poster}<span class="poster-nota">Sito non ufficiale</span></div>'
        '<div class="scheda-testo">'
        f"<h2>{titolo_scheda}</h2>"
        "<dl>" + elementi + "</dl>"
        + ('<p class="nota-scheda">' + " &middot; ".join(note) + "</p>" if note else "")
        + "</div></aside>"
    )

# --- Ricerca e filtri ---
filtri = ""
ricerca = ""
scorciatoie = ""
if tutte:
    opzioni_fonti = "".join(
        f'<option value="{html.escape(x, quote=True)}">{html.escape(x)}</option>'
        for x in sorted({n["fonte"] for n in tutte}, key=str.lower)
    )
    opzioni_tipi = "".join(f'<option value="{k}">{v[1]}</option>' for k, v in TIPI.items())
    pres_arg = {a for n in tutte for a in n.get("argomenti", [])}
    # "Guide" è già un'etichetta: nel menu degli argomenti non serve ripeterla
    opzioni_arg = "".join(
        f'<option value="{k}">{ARGOMENTI[k][0]}</option>' for k in ARGOMENTI if k in pres_arg and k != "guide"
    )
    ricerca = (
        '<label class="cerca"><span class="sr">Cerca nelle notizie</span>'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>'
        '<input id="cerca" type="search" placeholder="Cerca nelle notizie" autocomplete="off"></label>'
    )
    filtri = (
        '<div class="filtri">'
        '<button id="apri-filtri" class="apri-filtri" type="button" aria-expanded="false">'
        '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M7 12h10M10 18h4"/></svg><span>Filtri</span></button>'
        '<select id="f-fonte" aria-label="Filtra per fonte"><option value="">Tutte le fonti</option>' + opzioni_fonti + "</select>"
        '<select id="f-etichetta" aria-label="Filtra per etichetta"><option value="">Tutte le etichette</option>' + opzioni_tipi + "</select>"
        + ('<select id="f-argomento" aria-label="Filtra per argomento"><option value="">Tutti gli argomenti</option>' + opzioni_arg + "</select>" if opzioni_arg else "")
        + '<button id="solo-nuove" class="nuove" type="button" aria-pressed="false" hidden>'
        '<span class="nuove-testo"></span></button>'
        '<button id="azzera" type="button" hidden>Azzera tutto</button>'
        '<span id="risultati" class="risultati" aria-live="polite"></span>'
        "</div>"
        '<div id="nessuno" class="vuoto" hidden><p class="vuoto-testo"></p>'
        '<button id="mostra-tutto" type="button">Mostra tutte le notizie</button></div>'
    )
    if any(tipo_di(n) == "guida" for n in tutte):
        scorciatoie += '<a href="#ultime" data-filtro="f-etichetta" data-valore="guida">Guide</a>'
    for k in ("online", "pc"):
        if sum(k in n.get("argomenti", []) for n in tutte) >= 5:  # niente scorciatoie quasi vuote
            scorciatoie += f'<a href="#ultime" data-filtro="f-argomento" data-valore="{k}">{ARGOMENTI[k][0]}</a>'


def skyline():
    """Profilo di grattacieli per lo sfondo, sempre uguale da un giro all'altro."""
    import random
    caso = random.Random(6)
    x, pezzi = 0, ["M0 200"]
    while x < 1600:
        largo = caso.randint(26, 70)
        alto = caso.choice([40, 55, 70, 85, 100, 120, 150, 175])
        pezzi.append(f"V{200 - alto}H{x + largo}")
        x += largo
        if caso.random() < 0.25:
            pezzi.append(f"V{200 - caso.randint(15, 35)}H{x + caso.randint(8, 22)}")
            x = int(pezzi[-1].split("H")[1])
    pezzi.append("V200Z")
    return "".join(pezzi)


descrizione = (
    "Tutte le ultime notizie su GTA 6, raccolte in automatico da %d fonti italiane e internazionali "
    "e aggiornate circa ogni ora." % len({n["fonte"] for n in tutte} or FEED)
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
  <link rel="icon" href="favicon.ico" sizes="48x48">
  <link rel="icon" type="image/png" sizes="192x192" href="icona-192.png">
  <link rel="apple-touch-icon" href="apple-touch-icon.png">
  <link rel="manifest" href="site.webmanifest">
  <link rel="canonical" href="{{SITO_URL}}">
  <link rel="alternate" type="application/rss+xml" title="GTA 6 News" href="{{SITO_URL}}feed.xml">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="it_IT">
  <meta property="og:site_name" content="GTA 6 News">
  <meta property="og:title" content="GTA 6 News: tutte le ultime notizie">
  <meta property="og:description" content="{{DESCRIZIONE}}">
  <meta property="og:url" content="{{SITO_URL}}">
  <meta property="og:image" content="{{SITO_URL}}social.jpg?v=5">
  <meta property="og:image:alt" content="GTA 6 News: tutte le ultime notizie su GTA 6, in un posto solo">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="GTA 6 News: tutte le ultime notizie">
  <meta name="twitter:description" content="{{DESCRIZIONE}}">
  <meta name="twitter:image" content="{{SITO_URL}}social.jpg?v=5">
  <link rel="preload" href="font/barlow-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="font/barlow-700.woff2" as="font" type="font/woff2" crossorigin>
  <style>
    /* Caratteri ospitati sul sito (Barlow, licenza SIL OFL): nessuna richiesta a Google */
    @font-face { font-family: "Barlow"; font-style: normal; font-weight: 400; font-display: swap; src: url("font/barlow-400.woff2") format("woff2"); }
    @font-face { font-family: "Barlow"; font-style: normal; font-weight: 500; font-display: swap; src: url("font/barlow-500.woff2") format("woff2"); }
    @font-face { font-family: "Barlow"; font-style: normal; font-weight: 600; font-display: swap; src: url("font/barlow-600.woff2") format("woff2"); }
    @font-face { font-family: "Barlow"; font-style: normal; font-weight: 700; font-display: swap; src: url("font/barlow-700.woff2") format("woff2"); }
    @font-face { font-family: "Barlow"; font-style: normal; font-weight: 800; font-display: swap; src: url("font/barlow-800.woff2") format("woff2"); }
    @font-face { font-family: "Barlow Condensed"; font-style: normal; font-weight: 600; font-display: swap; src: url("font/barlow-condensed-600.woff2") format("woff2"); }
    @font-face { font-family: "Barlow Condensed"; font-style: normal; font-weight: 700; font-display: swap; src: url("font/barlow-condensed-700.woff2") format("woff2"); }
    :root {
      --fondo: #0e0f13;
      --superficie: #1a1c23;
      --superficie-2: #1f222a;
      --linea: #2a2e38;
      --testo: #f4f2ee;
      --testo-2: #a3a7b6;
      --rosa: #ff4f86;
      --rosa-chiaro: #ffd1df;
      --arancio: #ff9a55;
      --tramonto: linear-gradient(160deg, #1a0c30 0%, #5a1745 38%, #c23f5e 70%, #ff9a55 100%);
      --largh: 1360px;
      --lato: 280px;
      --alto-apertura: 440px;   /* altezza della notizia d'apertura */
      --alto-testa: 118px;      /* titolo "Ultime notizie" + filtri sopra l'apertura */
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

    /* Sfondo soft: bagliore del tramonto in alto, la città e le palme appena accennate in basso */
    .sfondo { position: fixed; inset: 0; z-index: -1; overflow: hidden; pointer-events: none; }
    .sfondo::before {
      content: "";
      position: absolute;
      inset: 0;
      background:
        radial-gradient(55% 45% at 88% -8%, rgba(255, 79, 134, 0.13) 0%, transparent 70%),
        radial-gradient(45% 40% at 6% -12%, rgba(255, 154, 85, 0.08) 0%, transparent 70%),
        radial-gradient(80% 55% at 50% 118%, rgba(122, 29, 82, 0.34) 0%, rgba(90, 23, 69, 0.12) 45%, transparent 75%);
    }
    .sfondo .citta { position: absolute; left: 0; bottom: 0; width: 100%; height: 24vh; }
    .sfondo .palma { position: absolute; bottom: -8px; height: min(46vh, 420px); aspect-ratio: 260 / 400; }
    .sfondo .palma.sx { left: -40px; }
    .sfondo .palma.dx { right: -50px; height: min(36vh, 330px); transform: scaleX(-1); }

    /* Barra in alto */
    .barra {
      position: sticky;
      top: 0;
      z-index: 10;
      background: rgba(14, 15, 19, 0.9);
      -webkit-backdrop-filter: saturate(140%) blur(10px);
      backdrop-filter: saturate(140%) blur(10px);
    }
    .barra::after { content: ""; display: block; height: 3px; background: linear-gradient(90deg, #5a1745 0%, #c23f5e 35%, #ff4f86 60%, #ff9a55 100%); }
    .barra .contenitore { display: flex; align-items: center; gap: 28px; height: 64px; }
    .logo { font-weight: 800; font-size: 22px; letter-spacing: 0.06em; text-decoration: none; text-transform: uppercase; white-space: nowrap; }
    .logo b { color: var(--rosa); font-weight: 800; }
    .naviga { display: flex; gap: 22px; }
    .naviga a { font-weight: 600; font-size: 15px; color: var(--testo-2); text-decoration: none; padding: 6px 0; border-bottom: 2px solid transparent; }
    .naviga a:hover { color: var(--testo); border-bottom-color: var(--rosa); }
    .naviga a.attivo, .naviga-mobile a.attivo { color: var(--testo); border-bottom-color: var(--rosa); }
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
    .aggiornato strong.in-ritardo, .fresco strong.in-ritardo { color: var(--arancio); }

    /* Pagina: scheda rapida a sinistra, notizie a destra */
    .pagina { margin-top: 28px; }
    /* La scheda rapida sta accanto a titolo, filtri e apertura; la griglia e il resto usano tutta la larghezza */
    #ultime { display: grid; grid-template-columns: var(--lato) minmax(0, 1fr); column-gap: 36px; }
    #ultime > * { grid-column: 2; }
    #ultime > .scheda-rapida { grid-column: 1; grid-row: 1 / span 3; align-self: stretch; }
    #ultime > .griglia { grid-column: 1 / -1; margin-top: 40px; }
    #ultime > .apertura { margin-bottom: 0; }

    /* Scheda rapida con poster */
    /* La scheda finisce dove finisce la notizia d'apertura: il poster riempie lo spazio che resta */
    .scheda-rapida {
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow: hidden;
      background:
        radial-gradient(120% 70% at 100% 100%, rgba(255, 154, 85, 0.22) 0%, transparent 60%),
        linear-gradient(170deg, rgba(90, 23, 69, 0.6) 0%, rgba(194, 63, 94, 0.26) 55%, rgba(26, 28, 35, 0.92) 100%),
        var(--superficie);
      border: 1px solid rgba(255, 154, 85, 0.28);
      border-radius: 12px;
    }
    .poster { position: relative; flex: 0 1 auto; aspect-ratio: 1; min-height: 120px; background: var(--tramonto); }
    .poster img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: 30% 0; }
    .poster-nota { position: absolute; left: 12px; bottom: 10px; z-index: 1; font-size: 12px; font-weight: 600; color: #e6dfe9; text-shadow: 0 1px 4px rgba(14, 15, 19, 0.8); }
    .poster::after { content: ""; position: absolute; inset: auto 0 0 0; height: 30%; background: linear-gradient(180deg, transparent, rgba(26, 12, 32, 0.55)); }
    .scheda-testo { padding: 18px 20px 20px; flex: 1 0 auto; display: flex; flex-direction: column; }
    .scheda-testo .nota-scheda { margin-top: auto; }
    .scheda-rapida h2 { margin: 0 0 12px; font-size: 20px; font-weight: 800; letter-spacing: 0.02em; }
    .scheda-rapida dl { margin: 0; display: grid; gap: 12px; }
    .vs dt { font-size: 13px; color: #c9bfd0; }
    .vs dd { margin: 0; font-size: 16px; font-weight: 700; line-height: 1.3; }
    .nota-scheda { margin: 16px 0 0; padding-top: 12px; border-top: 1px solid rgba(255, 255, 255, 0.12); font-size: 13px; color: #c9bfd0; }
    .nota-scheda a { color: var(--arancio); text-underline-offset: 3px; }

    /* Etichette */
    .chip {
      display: inline-block;
      padding: 3px 7px 2px;
      border-radius: 4px;
      font-family: "Barlow Condensed", "Barlow", sans-serif;
      font-weight: 700;
      font-size: 12px;
      line-height: 1.2;
      letter-spacing: 0.08em;
      cursor: help;
    }
    .c-guida { background: var(--arancio); color: #1d0e04; }
    .meta { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; font-size: 14px; color: var(--testo-2); }
    .meta .fonte { font-weight: 600; color: var(--testo); }
    .anche { font-weight: 500; }

    /* Segnaposto quando manca la foto della fonte */
    .media, .mini { display: block; position: relative; overflow: hidden; background: var(--tramonto); }
    .media img, .mini img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; transition: transform 0.5s cubic-bezier(.2, .8, .2, 1); }

    /* Sezioni */
    .blocco { margin-top: 56px; }
    #ultime { margin-top: 0; }
    #ultime > .titolo-sezione { height: 36px; }
    .titolo-sezione { display: flex; align-items: center; gap: 12px; margin: 0 0 18px; font-size: 26px; font-weight: 800; letter-spacing: -0.005em; }
    .titolo-sezione::before { content: ""; width: 12px; height: 12px; border-radius: 3px; background: linear-gradient(135deg, #ff4f86, #ff9a55); }
    .info {
      display: inline-grid; place-items: center; width: 22px; height: 22px; padding: 0; border: 1px solid var(--linea); border-radius: 50%;
      background: none; color: var(--testo-2); cursor: pointer; position: relative;
    }
    .info::before { content: ""; position: absolute; inset: -11px; }  /* area di tocco di 44px */
    .aiuto {
      margin: auto; width: min(440px, calc(100vw - 32px)); padding: 22px 24px; color: var(--testo);
      background: var(--superficie); border: 1px solid var(--linea); border-radius: 12px;
    }
    .aiuto::backdrop { background: rgba(8, 8, 12, 0.6); }
    .aiuto h2 { margin: 0 0 14px; font-size: 20px; font-weight: 800; }
    .aiuto ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
    .aiuto li { display: flex; align-items: flex-start; gap: 12px; font-size: 15px; color: #d3d5de; }
    .aiuto li > :first-child { flex: 0 0 auto; min-width: 76px; text-align: center; }
    .aiuto p { margin: 14px 0 18px; font-size: 14px; color: var(--testo-2); }
    .aiuto-chiudi {
      font: inherit; font-weight: 600; color: var(--testo); background: var(--superficie-2); border: 1px solid var(--linea);
      border-radius: 999px; padding: 10px 18px; min-height: 42px; cursor: pointer;
    }
    .aiuto-chiudi:hover { border-color: #444958; }
    .senza { font-size: 13px; font-weight: 600; color: var(--testo-2); }
    .salta {
      position: absolute; left: 12px; top: -80px; z-index: 100; padding: 10px 16px; border-radius: 8px;
      background: var(--rosa); color: #14060c; font-weight: 700; text-decoration: none;
    }
    .salta:focus { top: 12px; }
    .info:hover { color: var(--testo); border-color: var(--testo-2); }
    .info svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; }
    .info .punto { fill: currentColor; }
    .fresco { margin-left: auto; font-size: 14px; font-weight: 500; color: var(--testo-2); display: none; }
    .fresco strong { color: var(--testo); font-weight: 600; }

    /* Filtri */
    .filtri { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; min-height: 42px; margin: 0 0 22px; }
    .filtri select, .filtri button {
      font: inherit;
      font-size: 15px;
      font-weight: 500;
      color: var(--testo);
      background-color: var(--superficie-2);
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
    .filtri select option { background: #1a1c23; color: #f4f2ee; }
    .filtri select:hover, .filtri button:hover { border-color: #444958; }
    .filtri select.attivo { border-color: var(--rosa); background-color: rgba(255, 79, 134, 0.08); color: var(--testo); }
    .filtri button { padding-right: 12px; cursor: pointer; color: var(--rosa); }
    /* Segnale "Nuova": notizie arrivate dopo l'ultima visita (lo calcola il browser) */
    .filtri button.nuove {
      order: -1; display: inline-flex; align-items: center; gap: 8px; padding: 9px 14px; min-height: 42px;
      background: rgba(255, 79, 134, 0.14); border-color: rgba(255, 79, 134, 0.55); color: var(--rosa-chiaro); font-weight: 700;
    }
    .filtri button.nuove::before, .segno-nuova::before {
      content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--rosa); flex: 0 0 auto;
      box-shadow: 0 0 0 3px rgba(255, 79, 134, 0.25);
    }
    .filtri button.nuove:hover { border-color: var(--rosa); }
    .filtri button.nuove[aria-pressed="true"] { background: var(--rosa); border-color: var(--rosa); color: #14060c; }
    .filtri button.nuove[aria-pressed="true"]::before { background: #14060c; box-shadow: none; }
    .segno-nuova { display: inline-flex; align-items: center; gap: 6px; font-weight: 700; color: var(--rosa); }
    .principale .segno-nuova { color: var(--rosa-chiaro); }
    /* Confine tra le notizie nuove e quelle già viste all'ultima visita */
    .gia-viste { display: flex; align-items: center; gap: 12px; font-size: 14px; font-weight: 600; color: var(--testo-2); }
    .gia-viste strong { color: var(--testo); font-weight: 700; }
    .gia-viste::after { content: ""; flex: 1; height: 1px; background: var(--linea); }
    .gia-viste button { order: 2; }
    .griglia > .gia-viste { grid-column: 1 / -1; margin: -8px 0; }
    .laterali > .gia-viste { padding: 10px 0; font-size: 13px; }
    .apri-filtri { display: none; }
    .filtri button.apri-filtri { align-items: center; gap: 8px; padding: 9px 14px; min-height: 42px; color: var(--testo); font-weight: 600; }
    .apri-filtri svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; }
    .apri-filtri[aria-expanded="true"] { border-color: #444958; }
    /* Scorciatoie su telefono e tablet: una fila che scorre sotto la barra */
    .naviga-mobile { display: none; }
    .risultati { font-size: 14px; color: var(--testo-2); }
    .risultati:empty { display: none; }
    .vuoto { text-align: center; color: var(--testo-2); padding: 40px 0; }
    .vuoto-testo { margin: 0 0 16px; }
    .vuoto button, .gia-viste button {
      font: inherit; font-weight: 600; color: var(--testo); background: var(--superficie-2); border: 1px solid var(--linea);
      border-radius: 999px; padding: 10px 18px; min-height: 42px; cursor: pointer;
    }
    .vuoto button:hover, .gia-viste button:hover { border-color: #444958; }
    .gia-viste button { font-size: 13px; padding: 6px 14px; min-height: 34px; flex: none; }
    .copiato input {
      font: inherit; color: var(--testo); background: var(--superficie); border: 1px solid var(--linea);
      border-radius: 6px; padding: 6px 10px; width: min(100%, 420px); margin-left: 8px;
    }

    /* Apertura */
    .apertura { display: grid; grid-template-columns: minmax(0, 2fr) minmax(0, 1fr); gap: 24px; margin-bottom: 40px; }
    .principale { position: relative; display: block; min-height: var(--alto-apertura); border-radius: 12px; overflow: hidden; text-decoration: none; }
    .principale .media { position: absolute; inset: 0; }
    .principale .media::after { content: ""; position: absolute; inset: 0; background: linear-gradient(180deg, rgba(8, 8, 12, 0) 35%, rgba(8, 8, 12, 0.6) 62%, rgba(8, 8, 12, 0.94) 100%); }
    .principale-testo { position: absolute; left: 0; right: 0; bottom: 0; padding: 30px; display: flex; flex-direction: column; gap: 12px; }
    .principale h3 { margin: 0; font-size: clamp(1.6rem, 2.3vw, 2.25rem); line-height: 1.12; font-weight: 800; letter-spacing: -0.01em; max-width: 26ch; text-wrap: balance; }
    .principale .meta { color: #d3d5de; }
    .principale .meta .fonte { color: #fff; }
    .principale:hover img, .card:hover img, .laterale:hover img { transform: scale(1.04); }
    .principale:hover h3 { text-decoration: underline; text-decoration-color: var(--rosa); text-decoration-thickness: 2px; text-underline-offset: 5px; }
    .laterali { display: flex; flex-direction: column; }
    .laterale { display: grid; grid-template-columns: 108px minmax(0, 1fr); gap: 14px; padding: 14px 0; border-bottom: 1px solid var(--linea); text-decoration: none; }
    .laterale:first-child { padding-top: 0; }
    .laterale:last-child { border-bottom: 0; }
    .mini { aspect-ratio: 16 / 10; border-radius: 8px; }
    .laterale-testo { display: flex; flex-direction: column; gap: 8px; min-width: 0; }
    .laterale h3 { margin: 0; font-size: 17px; line-height: 1.28; font-weight: 700; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; overflow: hidden; }
    .laterale:hover h3, .card:hover h3 { color: var(--rosa-chiaro); }
    .laterale .meta { font-size: 13px; gap: 4px 10px; }

    /* Griglia */
    .griglia { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 32px 24px; }
    .card { display: flex; flex-direction: column; gap: 14px; text-decoration: none; }
    .card .media { aspect-ratio: 16 / 9; border-radius: 10px; }
    .corpo { display: flex; flex-direction: column; gap: 10px; }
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
    summary:hover { color: var(--rosa-chiaro); }
    .conta { font-size: 14px; font-weight: 500; color: var(--testo-2); }
    .righe { padding-bottom: 12px; }
    .riga { display: grid; grid-template-columns: 56px minmax(0, 1fr) auto; gap: 16px; align-items: baseline; padding: 11px 4px; border-top: 1px solid var(--superficie-2); text-decoration: none; }
    .riga:hover { background: rgba(26, 28, 35, 0.8); }
    .riga:hover .rt { color: var(--rosa-chiaro); }
    .riga-data { font-size: 14px; color: var(--testo-2); font-variant-numeric: tabular-nums; }
    .giorno-titolo { margin: 18px 4px 6px; font-size: 13px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; color: var(--testo-2); }
    .giorno:first-child .giorno-titolo { margin-top: 4px; }
    .rt { font-size: 16px; font-weight: 500; line-height: 1.35; }
    .rm { display: flex; align-items: center; gap: 10px; font-size: 13px; color: var(--testo-2); white-space: nowrap; }

    /* Legenda e piè di pagina */
    .legenda { margin-top: 56px; padding: 24px; background: rgba(26, 28, 35, 0.92); border: 1px solid var(--linea); border-radius: 12px; }
    .legenda .titolo-sezione { font-size: 20px; }
    .legenda ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 10px; }
    .legenda li { display: flex; align-items: flex-start; gap: 12px; font-size: 15px; color: #d3d5de; }
    .legenda li > :first-child { flex: 0 0 auto; min-width: 76px; text-align: center; }
    .legenda .nota { margin: 16px 0 0; font-size: 14px; color: var(--testo-2); max-width: 62ch; }
    .condividi {
      margin-top: 56px; padding: 24px 28px; display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 16px 32px; align-items: center;
      background:
        linear-gradient(110deg, rgba(90, 23, 69, 0.42) 0%, rgba(194, 63, 94, 0.14) 60%, rgba(26, 28, 35, 0.92) 100%),
        var(--superficie);
      border: 1px solid var(--linea); border-radius: 12px;
    }
    .condividi h2 { margin: 0 0 6px; font-size: 22px; font-weight: 800; letter-spacing: -0.01em; }
    .condividi-testo p { margin: 0; font-size: 15px; color: #d3d5de; max-width: 52ch; }
    .condividi-testo p.rss { margin-top: 8px; font-size: 14px; color: var(--testo-2); }
    .condividi-testo p.rss a { color: var(--arancio); text-underline-offset: 3px; }
    .pulsanti { display: flex; flex-wrap: wrap; gap: 10px; justify-content: flex-end; }
    .pulsante {
      display: inline-flex; align-items: center; gap: 8px; height: 42px; padding: 0 16px; border-radius: 999px;
      background: rgba(14, 15, 19, 0.78); border: 1px solid rgba(255, 255, 255, 0.14); color: var(--testo);
      font: 600 15px/1 Barlow, sans-serif; text-decoration: none; cursor: pointer; transition: border-color .15s, background .15s;
    }
    .pulsante svg { width: 20px; height: 20px; flex: 0 0 auto; }
    .pulsante:hover { border-color: var(--arancio); background: rgba(14, 15, 19, 0.95); }
    .pulsante:focus-visible { outline: 2px solid #ff9a55; outline-offset: 2px; }
    .p-whatsapp svg { color: #4fd47a; }
    .p-telegram svg { color: #5fb8ef; }
    .p-copia { border-color: rgba(255, 154, 85, 0.7); }
    .p-copia svg { color: var(--arancio); }
    .p-copia:hover { background: rgba(255, 154, 85, 0.12); }
    .copiato { grid-column: 1 / -1; margin: 0; min-height: 0; font-size: 14px; font-weight: 600; color: var(--arancio); text-align: right; }
    .copiato:empty { display: none; }
    footer { margin: 48px 0 0; padding: 24px 0 40px; border-top: 1px solid var(--linea); font-size: 14px; color: var(--testo-2); background: rgba(14, 15, 19, 0.85); }
    footer .contenitore { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 24px; }
    footer .logo { font-size: 16px; color: var(--testo); }
    footer .non-ufficiale { flex-basis: 100%; font-weight: 600; color: #d3d5de; }

    @media (prefers-reduced-motion: reduce) {
      html { scroll-behavior: auto; }
      .media img, .mini img { transition: none; }
    }
    @media (max-width: 1280px) {
      :root { --lato: 250px; }
      .pagina { gap: 28px; }
      .apertura { grid-template-columns: 1fr; }
      .laterali { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0 24px; }
      .laterale, .laterale:first-child { padding: 14px 0; border-bottom: 1px solid var(--linea); }
    }
    @media (max-width: 1080px) {
      .naviga, .aggiornato { display: none; }
      .naviga-mobile { display: flex; gap: 22px; overflow-x: auto; padding: 0 20px 10px; scrollbar-width: none; white-space: nowrap; }
      .naviga-mobile::-webkit-scrollbar { display: none; }
      .naviga-mobile a { flex: 0 0 auto; font-weight: 600; font-size: 15px; color: var(--testo-2); text-decoration: none; padding: 6px 0; border-bottom: 2px solid transparent; }
      .naviga-mobile a:hover { color: var(--testo); border-bottom-color: var(--rosa); }
      .fresco { display: inline; }
      .griglia { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 900px) {
      .pagina { margin-top: 20px; }
      #ultime { grid-template-columns: minmax(0, 1fr); }
      #ultime > *, #ultime > .scheda-rapida { grid-column: 1; grid-row: auto; }
      #ultime > .scheda-rapida { margin-bottom: 24px; }
      .scheda-rapida { display: grid; grid-template-columns: 132px minmax(0, 1fr); height: auto; }
      .poster { flex: none; min-height: 100%; aspect-ratio: auto; }
      .poster-nota { display: none; }
      .scheda-testo { padding: 14px 16px; }
      .scheda-rapida h2 { font-size: 17px; margin-bottom: 8px; }
      .scheda-rapida dl { gap: 6px; }
      .vs dd { font-size: 15px; }
      .nota-scheda { margin-top: 10px; padding-top: 8px; font-size: 12px; }
      :root { --alto-apertura: 380px; }
    }
    @media (max-width: 900px) {
      .condividi { grid-template-columns: 1fr; }
      .pulsanti { justify-content: flex-start; }
      .copiato { text-align: left; }
    }
    @media (max-width: 600px) {
      .condividi { padding: 20px; }
      .pulsanti { display: grid; grid-template-columns: 1fr 1fr; }
      .pulsante { justify-content: center; }
      .p-copia { grid-column: 1 / -1; }
      .pulsanti:has(.p-nativa:not([hidden])) .p-copia { grid-column: auto; }
      .contenitore { width: calc(100% - 28px); }
      .barra .contenitore { gap: 14px; height: 58px; }
      .logo { font-size: 19px; }
      .cerca { width: auto; flex: 1; }
      /* Al telefono la scheda rapida diventa una striscia compatta, così il primo titolo si vede subito */
      .scheda-rapida { grid-template-columns: 64px minmax(0, 1fr); }
      #ultime > .scheda-rapida { margin-bottom: 18px; }
      .scheda-testo { padding: 10px 14px; }
      .scheda-rapida h2 { display: none; }
      .scheda-rapida dl { display: block; font-size: 13px; line-height: 1.45; }
      .vs { display: inline; }
      .vs dt, .vs dd { display: inline; font-size: 13px; }
      .vs dt::after { content: ": "; }
      .vs dd { font-weight: 700; }
      .vs + .vs::before { content: " · "; color: #c9bfd0; }
      .nota-scheda { display: none; }
      .naviga-mobile { padding: 0 14px 10px; }
      .apri-filtri { display: inline-flex; }
      .filtri:not(.aperti) select { display: none; }
      .filtri { margin-bottom: 18px; }
      :root { --alto-apertura: 340px; }
      .principale { border-radius: 10px; }
      .principale-testo { padding: 20px; }
      .laterali { display: flex; }
      .laterale { grid-template-columns: 104px minmax(0, 1fr); }
      .griglia { grid-template-columns: 1fr; gap: 28px; }
      .griglia .card:nth-child(n+4) { display: grid; grid-template-columns: 104px minmax(0, 1fr); gap: 14px; padding-top: 16px; border-top: 1px solid var(--linea); margin-top: -12px; }
      .griglia .card:nth-child(n+4) .media { aspect-ratio: 16 / 10; border-radius: 8px; }
      .griglia .card:nth-child(n+4) h3 { font-size: 17px; }
      .griglia .card:nth-child(n+4) .meta { font-size: 13px; }
      .filtri select { flex: 1 1 100%; }
      .riga { grid-template-columns: 44px minmax(0, 1fr); }
      .rm { grid-column: 2; white-space: normal; }
      .blocco { margin-top: 44px; }
      .sfondo .palma { display: none; }
      .titolo-sezione { flex-wrap: wrap; row-gap: 4px; font-size: 24px; }
      #ultime > .titolo-sezione { height: auto; }
      .fresco { flex-basis: 100%; margin-left: 24px; font-size: 13px; }
    }
    /* Con un filtro attivo le notizie diventano un elenco unico di righe, senza scheda rapida */
    #ultime.filtrato > * { grid-column: 1 / -1; }
    #ultime.filtrato > .scheda-rapida { display: none; }
    #ultime.filtrato .apertura { display: block; }
    #ultime.filtrato .laterali, #ultime.filtrato .griglia { display: block; margin-top: 0; }
    #ultime.filtrato .principale, #ultime.filtrato .laterale, #ultime.filtrato .card {
      display: grid; grid-template-columns: 180px minmax(0, 1fr); gap: 18px; align-items: start;
      min-height: 0; height: auto; padding: 16px 0; margin: 0; border: 0; border-bottom: 1px solid var(--linea); border-radius: 0; overflow: visible;
    }
    #ultime.filtrato .principale .media, #ultime.filtrato .card .media, #ultime.filtrato .mini {
      position: relative; inset: auto; aspect-ratio: 16 / 10; border-radius: 8px; overflow: hidden;
    }
    #ultime.filtrato .principale .media::after { display: none; }
    #ultime.filtrato .principale-testo, #ultime.filtrato .laterale-testo, #ultime.filtrato .corpo { position: static; padding: 0; gap: 8px; }
    #ultime.filtrato .principale h3, #ultime.filtrato .laterale h3, #ultime.filtrato .card h3 {
      font-size: 19px; line-height: 1.28; font-weight: 700; max-width: none; display: block; -webkit-line-clamp: none;
    }
    #ultime.filtrato .principale .meta, #ultime.filtrato .principale .meta .fonte { color: inherit; }
    #ultime.filtrato .principale .meta { color: var(--testo-2); font-size: 14px; }
    #ultime.filtrato .principale .meta .fonte { color: var(--testo); }
    #ultime.filtrato .gia-viste { display: none; }
    @media (max-width: 600px) {
      #ultime.filtrato .principale, #ultime.filtrato .laterale, #ultime.filtrato .card { grid-template-columns: 104px minmax(0, 1fr); gap: 14px; }
      #ultime.filtrato .principale h3, #ultime.filtrato .laterale h3, #ultime.filtrato .card h3 { font-size: 17px; }
    }
  </style>
</head>
<body>
  <a class="salta" href="#ultime">Vai alle notizie</a>
  <div class="sfondo" aria-hidden="true">
    <svg class="citta" viewBox="0 0 1600 200" preserveAspectRatio="xMidYMax slice"><path d="{{SKYLINE}}" fill="#160f20" opacity="0.85"/></svg>
    <svg class="palma sx" viewBox="0 0 260 400">
      <defs>
        <g id="palma" fill="#170f21">
          <path d="M100 400 C104 300 118 220 130 150" fill="none" stroke="#170f21" stroke-width="8"/>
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
  <header class="barra">
    <div class="contenitore">
      <a class="logo" href="./" title="Torna alla home">GTA <b>6</b> News</a>
      <nav class="naviga" aria-label="Sezioni">
        <a class="vai-home attivo" href="#ultime">Ultime</a>
        {{SCORCIATOIE}}
        <a href="#archivio">Archivio</a>
      </nav>
      {{RICERCA}}
      <span class="aggiornato">Aggiornato <strong data-ora="{{ORA_EPOCH}}">alle {{AGGIORNATO_BREVE}}</strong> &middot; {{NUMERO}} notizie salvate</span>
    </div>
    <nav class="naviga-mobile" aria-label="Sezioni">
      <a class="vai-home attivo" href="#ultime">Ultime</a>
      {{SCORCIATOIE}}
      <a href="#archivio">Archivio</a>
    </nav>
  </header>
  <div class="contenitore pagina">
    <main>
      <h1 class="sr">GTA 6 News: tutte le ultime notizie su GTA 6, aggiornate il {{AGGIORNATO}}</h1>
      <section id="ultime" class="blocco">
        {{SCHEDA_RAPIDA}}
        <h2 class="titolo-sezione">Ultime notizie {{INFO}}<span class="fresco">Aggiornato <strong data-ora="{{ORA_EPOCH}}">alle {{AGGIORNATO_BREVE}}</strong></span></h2>
        {{FILTRI}}
        {{APERTURA}}
        {{SCHEDE}}
      </section>
      {{ARCHIVIO}}
      {{LEGENDA}}
      {{CONDIVIDI}}
    </main>
  </div>
  <footer>
    <div class="contenitore">
      <span class="logo">GTA <b>6</b> News</span>
      <span>Ogni notizia rimanda all'articolo originale.{{NOTA}} Aggiornato il {{AGGIORNATO}}.</span>
      <strong class="non-ufficiale">Sito non ufficiale, non affiliato a Rockstar Games o Take‑Two Interactive.</strong>
    </div>
  </footer>
  <script>
    (function () {
      var copia = document.querySelector('.p-copia');
      var nativa = document.querySelector('.p-nativa');
      var avviso = document.querySelector('.copiato');
      var timer;
      function mostra(t) {
        avviso.textContent = t;
        clearTimeout(timer);
        timer = setTimeout(function () { avviso.textContent = ''; }, 3000);
      }
      if (copia) copia.addEventListener('click', function () {
        var url = copia.getAttribute('data-url');
        function riserva() {
          var c = document.createElement('textarea');
          c.value = url; c.setAttribute('readonly', ''); c.style.position = 'fixed'; c.style.opacity = '0';
          document.body.appendChild(c); c.select();
          var ok = false; try { ok = document.execCommand('copy'); } catch (e) {}
          document.body.removeChild(c);
          if (ok) { mostra('Link copiato: incollalo dove vuoi.'); return; }
          clearTimeout(timer);
          avviso.textContent = 'Copia questo link:';
          var campo = document.createElement('input');
          campo.value = url; campo.readOnly = true; campo.setAttribute('aria-label', 'Link del sito');
          avviso.appendChild(campo);
          campo.focus(); campo.select();
        }
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(url).then(function () { mostra('Link copiato: incollalo dove vuoi.'); }, riserva);
        } else riserva();
      });
      // F9: i salti alle sezioni tengono conto dell'altezza vera della barra (sul telefono è più alta)
      var barra = document.querySelector('.barra');
      function margineSalti() {
        if (barra) document.documentElement.style.scrollPaddingTop = Math.ceil(barra.getBoundingClientRect().height + 16) + 'px';
      }
      margineSalti();
      window.addEventListener('resize', margineSalti);
      // Orario dell'aggiornamento: "adesso", "12 min fa", "alle 13:22", "ieri alle 13:22"
      function due(n) { return ('0' + n).slice(-2); }
      function orarioAggiornamento() {
        Array.prototype.forEach.call(document.querySelectorAll('[data-ora]'), function (el) {
          var t = +el.getAttribute('data-ora') * 1000, d = new Date(t), ora = new Date();
          var min = Math.floor((ora - t) / 60000), ieri = new Date(); ieri.setDate(ora.getDate() - 1);
          var hm = due(d.getHours()) + ':' + due(d.getMinutes());
          el.textContent = min < 1 ? 'adesso' : min < 60 ? min + ' min fa'
            : d.toDateString() === ora.toDateString() ? 'alle ' + hm
            : d.toDateString() === ieri.toDateString() ? 'ieri alle ' + hm
            : 'il ' + due(d.getDate()) + '/' + due(d.getMonth() + 1) + ' alle ' + hm;
          var tardi = min > 180;  // GitHub avvia lo script in media ogni 70 minuti, a volte dopo 2 ore e mezza
          el.classList.toggle('in-ritardo', tardi);
          el.title = tardi ? "L'aggiornamento automatico è in ritardo: le notizie più recenti potrebbero mancare." : '';
        });
      }
      orarioAggiornamento();
      setInterval(orarioAggiornamento, 60000);
      if (nativa && navigator.share) {
        nativa.hidden = false;
        nativa.addEventListener('click', function () {
          navigator.share({ title: 'GTA 6 News', text: nativa.getAttribute('data-messaggio'), url: nativa.getAttribute('data-url') }).catch(function () {});
        });
      }
    })();
  </script>
  <script>
    (function () {
      var cerca = document.getElementById('cerca');
      if (!cerca) return;
      var fFonte = document.getElementById('f-fonte');
      var fEt = document.getElementById('f-etichetta');
      var fArg = document.getElementById('f-argomento');
      var azzera = document.getElementById('azzera');
      var risultati = document.getElementById('risultati');
      var nessuno = document.getElementById('nessuno');
      var arch = document.getElementById('archivio');
      var apertura = document.querySelector('.apertura');
      var voci = Array.prototype.slice.call(document.querySelectorAll('[data-arrivo]'));  // solo le notizie
      var dettagli = Array.prototype.slice.call(document.querySelectorAll('details'));
      var selettori = [fFonte, fEt, fArg].filter(Boolean);
      var soloNuove = document.getElementById('solo-nuove');

      // Ultima visita: il browser ricorda quando sei passato. Le visite a meno di 2 ore
      // di distanza contano come una sola, così il segnale non sparisce dopo una breve pausa;
      // "Segna tutte come viste" lo azzera quando vuoi.
      var CHIAVE = 'gta6news-visita', adesso = Math.floor(Date.now() / 1000), base = 0;
      try {
        var salvata = JSON.parse(localStorage.getItem(CHIAVE) || 'null');
        if (salvata && salvata.vista) {
          base = (adesso - salvata.vista < 7200) ? (salvata.base || 0) : salvata.vista;
        }
        localStorage.setItem(CHIAVE, JSON.stringify({ base: base, vista: adesso }));
      } catch (e) {}
      var quanteNuove = 0;
      if (base) voci.forEach(function (el) {
        if (+el.getAttribute('data-arrivo') > base) {
          el.classList.add('e-nuova');
          quanteNuove++;
          var data = el.querySelector('.meta .data');
          if (data) {
            var segno = document.createElement('span');
            segno.className = 'segno-nuova';
            segno.textContent = 'Nuova';
            segno.title = 'Arrivata dopo la tua ultima visita';
            data.parentNode.insertBefore(segno, data);
          }
        }
      });
      // Riga "Da qui le hai già viste" dopo l'ultima notizia nuova tra le recenti
      if (base && quanteNuove) {
        var recentiDom = Array.prototype.slice.call(document.querySelectorAll('.apertura [data-arrivo], .griglia [data-arrivo]'));
        // le recenti sono in ordine d'arrivo: le nuove stanno tutte prima della prima già vista
        var dopo = null;
        for (var i = 0; i < recentiDom.length; i++) {
          if (!recentiDom[i].classList.contains('e-nuova')) { dopo = recentiDom[i]; break; }
        }
        if (dopo && dopo !== recentiDom[0]) {
          var d = new Date(base * 1000), oggi = new Date();
          var ieri = new Date(); ieri.setDate(oggi.getDate() - 1);
          var hm = ('0' + d.getHours()).slice(-2) + ':' + ('0' + d.getMinutes()).slice(-2);
          var giorno = d.toDateString() === oggi.toDateString() ? 'oggi' : d.toDateString() === ieri.toDateString() ? 'ieri'
            : 'il ' + ('0' + d.getDate()).slice(-2) + '/' + ('0' + (d.getMonth() + 1)).slice(-2);
          var riga = document.createElement('div');
          riga.className = 'gia-viste';
          riga.setAttribute('role', 'separator');
          riga.innerHTML = '<span><strong>Da qui le hai già viste</strong> · ultima visita ' + giorno + ' alle ' + hm + '</span>'
            + '<button type="button">Segna tutte come viste</button>';
          dopo.parentNode.insertBefore(riga, dopo);
          riga.querySelector('button').addEventListener('click', function () {
            try { localStorage.setItem(CHIAVE, JSON.stringify({ base: adesso, vista: adesso })); } catch (e) {}
            voci.forEach(function (v) { v.classList.remove('e-nuova'); });
            Array.prototype.forEach.call(document.querySelectorAll('.segno-nuova'), function (x) { x.remove(); });
            riga.remove();
            if (soloNuove) { soloNuove.setAttribute('aria-pressed', 'false'); soloNuove.hidden = true; }
            applica();
          });
        }
      }
      if (soloNuove && quanteNuove) {
        soloNuove.querySelector('.nuove-testo').textContent =
          quanteNuove === 1 ? '1 nuova dalla tua ultima visita' : quanteNuove + ' nuove dalla tua ultima visita';
        soloNuove.title = 'Mostra solo le notizie arrivate dopo la tua ultima visita';
        soloNuove.hidden = false;
        soloNuove.addEventListener('click', function () {
          soloNuove.setAttribute('aria-pressed', soloNuove.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
          applica();
        });
      }
      var apriFiltri = document.getElementById('apri-filtri');
      function etichettaFiltri() {
        if (!apriFiltri) return;
        var scelti = selettori.filter(function (s) { return s.value; });
        apriFiltri.querySelector('span').textContent = scelti.length === 1
          ? 'Filtri · ' + scelti[0].options[scelti[0].selectedIndex].text
          : scelti.length ? 'Filtri · ' + scelti.length : 'Filtri';
      }
      if (apriFiltri) apriFiltri.addEventListener('click', function () {
        var aperti = apriFiltri.parentNode.classList.toggle('aperti');
        apriFiltri.setAttribute('aria-expanded', aperti ? 'true' : 'false');
      });
      function azzeraTutto() {
        cerca.value = '';
        selettori.forEach(function (s) { s.value = ''; });
        if (soloNuove) soloNuove.setAttribute('aria-pressed', 'false');
      }

      function normalizza(s) {
        return s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '');
      }

      var daRicerca = false, daIndirizzo = false;
      function salvaIndirizzo(f, e, a) {
        if (daIndirizzo) return;
        var q = new URLSearchParams();
        if (cerca.value.trim()) q.set('q', cerca.value.trim());
        if (f) q.set('fonte', f);
        if (e) q.set('etichetta', e);
        if (a) q.set('argomento', a);
        var nuovo = location.pathname + (q.toString() ? '?' + q.toString() : '');
        if (nuovo === location.pathname + location.search) return;
        try { history[daRicerca ? 'replaceState' : 'pushState'](null, '', nuovo); } catch (err) {}
      }
      function leggiIndirizzo() {
        var q = new URLSearchParams(location.search);
        cerca.value = q.get('q') || '';
        fFonte.value = q.get('fonte') || '';
        fEt.value = q.get('etichetta') || '';
        if (fArg) fArg.value = q.get('argomento') || '';
        selettori.forEach(function (s) { if (s.selectedIndex < 0) s.value = ''; });
      }

      function applica() {
        var t = normalizza(cerca.value.trim());
        var f = fFonte.value, e = fEt.value, a = fArg ? fArg.value : '';
        etichettaFiltri();
        salvaIndirizzo(f, e, a);
        var sn = !!soloNuove && soloNuove.getAttribute('aria-pressed') === 'true';
        var attivo = !!(t || f || e || a || sn);
        var visibili = 0;
        voci.forEach(function (el) {
          var ok = (!t || el.getAttribute('data-testo').indexOf(t) !== -1) &&
                   (!f || ('|' + el.getAttribute('data-fonte') + '|').indexOf('|' + f + '|') !== -1) &&
                   (!e || el.getAttribute('data-etichetta') === e) &&
                   (!a || (' ' + el.getAttribute('data-argomenti') + ' ').indexOf(' ' + a + ' ') !== -1) &&
                   (!sn || el.classList.contains('e-nuova'));
          el.hidden = !ok;
          if (ok) visibili++;
        });
        Array.prototype.forEach.call(document.querySelectorAll('.giorno'), function (g) {
          g.hidden = attivo && !g.querySelector('[data-testo]:not([hidden])');
        });
        dettagli.forEach(function (d) {
          var n = d.querySelectorAll('[data-testo]:not([hidden])').length;
          d.hidden = attivo && n === 0;
          d.open = attivo && n > 0;
        });
        if (arch) arch.hidden = attivo && arch.querySelectorAll('[data-testo]:not([hidden])').length === 0;
        if (apertura) apertura.hidden = attivo && apertura.querySelectorAll('[data-testo]:not([hidden])').length === 0;
        var sezione = document.getElementById('ultime');
        if (sezione) sezione.classList.toggle('filtrato', attivo);
        azzera.hidden = !attivo;
        risultati.textContent = attivo ? (visibili === 1 ? 'Mostrata 1 notizia su ' : 'Mostrate ' + visibili + ' notizie su ') + voci.length : '';
        nessuno.hidden = !(attivo && visibili === 0);
        if (!nessuno.hidden) {
          var parola = cerca.value.trim();
          var conFiltri = !!(f || e || a || sn);
          nessuno.querySelector('.vuoto-testo').textContent = parola
            ? 'Nessuna notizia contiene “' + parola + '”' + (conFiltri ? ' con i filtri scelti' : '') + ' tra le ' + voci.length + ' salvate sul sito.'
            : 'Nessuna notizia corrisponde ai filtri scelti.';
        }
        // Menu con un valore scelto e scorciatoia attiva ben visibili
        selettori.forEach(function (s) { s.classList.toggle('attivo', !!s.value); });
        Array.prototype.forEach.call(document.querySelectorAll('[data-filtro]'), function (link) {
          var sel = document.getElementById(link.getAttribute('data-filtro'));
          var on = !!sel && sel.value === link.getAttribute('data-valore') && !t;
          link.classList.toggle('attivo', on);
          if (on) link.setAttribute('aria-current', 'true'); else link.removeAttribute('aria-current');
        });
        Array.prototype.forEach.call(document.querySelectorAll('.barra a.vai-home'), function (link) {
          link.classList.toggle('attivo', !attivo);
        });
      }

      cerca.addEventListener('input', function () {
        daRicerca = true;
        applica();
        daRicerca = false;
        if (cerca.value.trim()) {
          var ultime = document.getElementById('ultime');
          var alto = document.querySelector('.barra').getBoundingClientRect().height;
          var y = ultime ? ultime.getBoundingClientRect().top : 0;
          if (ultime && (y < alto || y > window.innerHeight)) ultime.scrollIntoView();
        }
      });
      selettori.forEach(function (el) { el.addEventListener('change', applica); });
      Array.prototype.forEach.call(document.querySelectorAll('[data-filtro]'), function (link) {
        link.addEventListener('click', function (ev) {
          var sel = document.getElementById(link.getAttribute('data-filtro'));
          if (!sel) return;
          ev.preventDefault();
          selettori.forEach(function (s) { s.value = ''; });
          if (soloNuove) soloNuove.setAttribute('aria-pressed', 'false');
          sel.value = link.getAttribute('data-valore');
          applica();
          document.getElementById('ultime').scrollIntoView();
        });
      });
      // Il logo e "Ultime" riportano alla home: tolgono ricerca e filtri e tornano in cima
      Array.prototype.forEach.call(document.querySelectorAll('.barra .logo, .barra a.vai-home'), function (link) {
        link.addEventListener('click', function (ev) {
          ev.preventDefault();
          azzeraTutto();
          applica();
          if (location.hash) history.replaceState(null, '', location.pathname + location.search);  // i filtri li ha già tolti applica()
          window.scrollTo(0, 0);
        });
      });
      document.getElementById('mostra-tutto').addEventListener('click', function () {
        azzeraTutto();
        applica();
        cerca.focus();
      });
      // All'apertura: filtri presi dall'indirizzo; con Indietro/Avanti si torna ai filtri di prima
      if (location.search) { daIndirizzo = true; leggiIndirizzo(); applica(); daIndirizzo = false; }
      window.addEventListener('popstate', function () {
        daIndirizzo = true; leggiIndirizzo(); applica(); daIndirizzo = false;
      });
      // "/" porta alla ricerca, come su molti siti
      document.addEventListener('keydown', function (ev) {
        if (ev.key !== '/' || ev.ctrlKey || ev.metaKey || ev.altKey) return;
        var tag = (ev.target.tagName || '').toLowerCase();
        if (tag === 'input' || tag === 'textarea' || tag === 'select' || ev.target.isContentEditable) return;
        ev.preventDefault();
        cerca.focus();
      });
      azzera.addEventListener('click', function () {
        azzeraTutto();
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
    .replace("{{ORA_EPOCH}}", str(int(adesso.timestamp())))
    .replace("{{AGGIORNATO}}", aggiornato)
    .replace("{{SKYLINE}}", skyline())
    .replace("{{LEGENDA}}", legenda)
    .replace("{{CONDIVIDI}}", condividi)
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

# --- Feed RSS: le ultime notizie in ordine d'arrivo, con la data d'arrivo sul sito ---
def voce_rss(n):
    altre = [m["fonte"] for m in n.get("_anche", [])]
    descrizione = "Fonte: " + n["fonte"] + (" (anche su " + ", ".join(altre) + ")" if altre else "")
    return (
        "<item>"
        f"<title>{html.escape(n['titolo'])}</title>"
        f"<link>{html.escape(n['link'])}</link>"
        f'<guid isPermaLink="true">{html.escape(n["link"])}</guid>'
        f"<pubDate>{format_datetime(datetime.fromtimestamp(arrivo(n), timezone.utc), usegmt=True)}</pubDate>"
        f'<source url="{SITO_URL}{FILE_RSS}">{html.escape(n["fonte"])}</source>'
        f"<description>{html.escape(descrizione)}</description>"
        "</item>"
    )


rss = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
    "<title>GTA 6 News</title>"
    f"<link>{SITO_URL}</link>"
    f'<atom:link href="{SITO_URL}{FILE_RSS}" rel="self" type="application/rss+xml"/>'
    "<description>Le ultime notizie su GTA 6 da siti italiani e internazionali. Sito non ufficiale.</description>"
    "<language>it</language>"
    f"<lastBuildDate>{format_datetime(datetime.now(timezone.utc), usegmt=True)}</lastBuildDate>"
    + "".join(voce_rss(n) for n in sorted(tutte, key=arrivo, reverse=True)[:ULTIME])
    + "</channel></rss>\n"
)
with open(FILE_RSS, "w", encoding="utf-8") as f:
    f.write(rss)

print("Fatto! Apri index.html nel browser.")
