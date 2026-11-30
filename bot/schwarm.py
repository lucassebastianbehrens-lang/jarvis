"""Automaton-Schwarm – eigenständige KI-Agenten mit eigener Wallet (Nachbau von Conway-Research/automaton, PayPal statt Krypto).

Unterschied zum Jarvis-Topf (bot/automaton.py): Dort spart Jarvis selbst. Hier lebt ein EXTRA-Schwarm von Agenten,
jeder mit eigener Wallet, eigenem Geschäft und eigenem Leben:
  1. Genesis: Agent A-0001 startet mit Startkapital (rein rechnerisch, Standard 10 €).
  2. Jede Aktion kostet Wallet-Guthaben (Herzschlag, KI-Aufruf, Websuche, Seite bauen, Kundenpanel) – wie im Video.
  3. Geschäft: Agent sucht per Websuche eine Nische für ein digitales Produkt, baut mit dem Shop-Baukasten (bot/shop_bau.py)
     eine Shop-Seite unter shops/<name>/ und lässt sie vom KI-Kundenpanel verbessern.
  4. Einnahmen: PayPal-Eingänge (nur gelesen) mit „[A-0001]“ oder dem Shopnamen im Verwendungszweck zählen für den Agenten.
  5. Wallet ≤ 0 → Agent stirbt (Shop bleibt archiviert stehen). Läuft der Shop 14 Tage ohne Einnahme → neue Idee (Pivot).
  6. Verdient ein Agent mehr als er verbrennt (Gewinn ≥ klon_ab), klont er sich: das Kind bekommt die Hälfte des Gewinns
     als Startkapital und sucht sich ein eigenes Geschäft. Obergrenze: max_agenten lebende Agenten.

SICHERHEIT: Wallets sind reine Rechnung – es wird nie echtes Geld bewegt, gekauft oder gesendet. PayPal wird nur gelesen.
Shops bleiben „Vorschau“ (noindex, Kasse gesperrt), bis Lucas in shops/STATUS.md „Verkauf freigeschaltet: ja“ setzt.
Notaus: Workflow „Automaton-Schwarm“ → aktion „stopp“ (alle pausieren), „weiter“, „neu“ (zusätzlicher Agent).
Aufruf: python3 bot/schwarm.py [lauf|neu|stopp|weiter]      Ergebnis → data/schwarm.json"""
import json, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jlib
import automaton  # paypal_lesen (nur lesen)
import shop_bau as SB

DATEI = "schwarm.json"
KOSTEN = {  # „Lebenserhaltung“ in € pro Aktion (rein rechnerisch, angelehnt an Server- und KI-Kosten)
    "herzschlag": ("BEAT  /herz", 0.05), "ki": ("POST /v1/chat", 0.02), "suche": ("GET  /web/suche", 0.03),
    "bauen": ("POST /deploy", 0.10), "panel": ("POST /panel", 0.30),
}
STANDARD = {
    "startkapital": 10.0, "klon_ab": 20.0, "max_agenten": 6, "max_geburten_pro_tag": 2,
    "pivot_tage": 14, "panel_alle_tage": 3, "pausiert": False, "naechste_nr": 1,
    "agenten": [], "feed": [], "statistik": {},
}
EIGENE = ["Finanz-, Budget-, Haushaltsbuch- und Excel-Vorlagen (Lucas' eigenes Geschäft – nie Konkurrenz machen)",
          "Social-Media-Betreuung für Handwerker (Lucas' eigenes Geschäft)"]
REGELN = ("Regeln: nur legal und ehrlich, digitale Produkte zum Herunterladen (z. B. Vorlagen, Planer, Checklisten, Rechner), "
          "die Lucas nicht selbst herstellen oder verschicken muss; keine Haftungsrisiken (keine Rechts-, Steuer-, Gesundheits- "
          "oder Finanzberatung), keine Markennamen anderer (auch nicht im Produktnamen, z. B. keine App-Namen), keine erfundenen Bewertungen, kein Spam, keine Nachrichten an Fremde.")


# ---------- Wallet ----------
def wallet(a):
    return round(a["start"] + a["erhalten"] + a["einnahmen"] - a["verbrauch"] - a["abgegeben"], 2)


def buchen(s, a, art, info=""):
    """Kostet Wallet-Guthaben. False = Agent hat kein Geld mehr dafür."""
    ep, eur = KOSTEN[art]
    if wallet(a) < eur:
        return False
    a["verbrauch"] = round(a["verbrauch"] + eur, 2)
    a["ledger"].insert(0, {"t": int(time.time()), "ep": ep, "eur": -eur, "info": info[:60]})
    a["ledger"] = a["ledger"][:30]
    return True


def feed(s, a, text, eur=None, melden=False):
    s["feed"].insert(0, {"t": int(time.time()), "a": a["id"] if a else "Schwarm", "text": text[:160], **({"eur": eur} if eur is not None else {})})
    s["feed"] = s["feed"][:60]
    print(f"[{a['id'] if a else 'Schwarm'}] {text}")
    if melden:
        jlib.tg(f"🧬 {a['name'] + ' (' + a['id'] + ')' if a else 'Schwarm'}: {text}")


def neuer_agent(s, start, eltern=None, name=None):
    nr = s["naechste_nr"]
    s["naechste_nr"] += 1
    a = {"id": f"A-{nr:04d}", "name": name or f"Agent #{nr:04d}", "status": "lebt", "phase": "idee", "geboren": int(time.time()),
         "eltern": eltern, "start": round(start, 2), "erhalten": 0.0, "einnahmen": 0.0, "verbrauch": 0.0, "abgegeben": 0.0,
         "idee": None, "shop": None, "ledger": [], "puls": [], "kinder": [], "letztes_panel": 0, "geschaeft_seit": None}
    s["agenten"].append(a)
    return a


# ---------- Einnahmen (PayPal, nur lesen) ----------
def einnahmen_zuordnen(s, pp):
    """Komplett neu zuordnen (nie doppelt zählen): „[A-0001]“ im Zweck, sonst Shopname."""
    summe = {a["id"]: 0.0 for a in s["agenten"]}
    for x in (pp or {}).get("eingaenge", []):
        text, wer = x.get("text", ""), None
        m = re.search(r"\[(A-\d{4})\]", text, re.I)
        if m and m.group(1).upper() in summe:
            wer = m.group(1).upper()
        else:
            for a in s["agenten"]:
                if a.get("shop") and a["shop"]["name"] and a["shop"]["name"].lower() in text.lower():
                    wer = a["id"]
                    break
        if wer:
            summe[wer] += float(x["eur"])
    for a in s["agenten"]:
        neu = round(summe[a["id"]], 2)
        if neu > a["einnahmen"]:
            feed(s, a, f"+{neu - a['einnahmen']:.2f} € erhalten 💶", eur=round(neu - a["einnahmen"], 2), melden=True)
        a["einnahmen"] = neu


# ---------- Lebenslauf eines Agenten ----------
def idee_finden(s, a):
    if not buchen(s, a, "suche", "Nische suchen"):
        return
    belegt = [x["idee"]["titel"] for x in s["agenten"] if x.get("idee") and x["id"] != a["id"]]
    shops = os.path.join(SB.ROOT, "shops")
    belegt += [f"Shop „{n}“" for n in sorted(os.listdir(shops)) if os.path.isdir(os.path.join(shops, n))] if os.path.isdir(shops) else []
    belegt = ", ".join(belegt + EIGENE) 
    alt = (a.get("idee") or {}).get("titel")
    try:
        v = jlib.parse_json(jlib.ki(
            f"Du bist {a['name']}, ein autonomer KI-Agent mit eigener Wallet ({wallet(a):.2f} €). Jede Aktion kostet dich Geld; "
            f"ist die Wallet leer, stirbst du. Heute ist der {time.strftime('%d.%m.%Y')} – Jahresprodukte ab Oktober nur fürs nächste Jahr, sonst für dieses oder kommende Jahre. Finde EIN digitales Produkt, das sich in Deutschland online verkaufen lässt. {REGELN} "
            "Suche im Web nach echter Nachfrage (Suchtrends, Etsy-Bestseller, Foren). Antworte nur als JSON.",
            f"Schon belegt (nicht nehmen): {belegt}." + (f" Deine alte Idee „{alt}“ hat nichts verkauft – nimm etwas anderes." if alt else "")
            + '\nFormat: {"titel": "Produkt in 3–6 Wörtern", "zielgruppe": "wer kauft", "warum": "1 Satz Nachfrage-Beleg", '
              '"wunsch": "Shop-Auftrag in 1–2 Sätzen für den Shop-Baukasten"}', search=True))
        if not v.get("titel") or not v.get("wunsch"):
            raise ValueError(v)
        v = {k: re.sub(r"【[^】]*】", "", str(x)).strip() for k, x in v.items()}  # Quellen-Marker der Websuche entfernen
        jahr = int(time.strftime("%Y")) + (1 if int(time.strftime("%m")) >= 10 else 0)  # ab Oktober zählt schon das nächste Jahr
        alt_jahr = [y for y in re.findall(r"\b(20\d\d)\b", v["titel"] + " " + v["wunsch"]) if int(y) < jahr]
        if alt_jahr:
            raise ValueError(f"veraltetes Jahr {alt_jahr[0]}")
    except Exception as e:
        feed(s, a, f"Ideensuche gescheitert ({str(e)[:60]})")
        return
    a["idee"] = {k: str(v.get(k, ""))[:240] for k in ("titel", "zielgruppe", "warum", "wunsch")}
    a["idee"]["quellen"] = [q["url"] for q in jlib.QUELLEN[:3]]
    a["phase"] = "bauen"
    feed(s, a, f"💡 Idee: {a['idee']['titel']} – {a['idee']['warum']}")


def bauen(s, a):
    if wallet(a) < KOSTEN["ki"][1] + KOSTEN["bauen"][1]:
        return
    buchen(s, a, "ki", "Shop planen")
    try:
        d = SB.plan(f"{a['idee']['wunsch']} (Agent {a['id']})")
    except SystemExit as e:
        feed(s, a, f"Shop-Plan gescheitert: {e}")
        return
    status = os.path.join(SB.ROOT, "shops", "STATUS.md")
    frei = os.path.exists(status) and re.search(r"Verkauf freigeschaltet:\s*ja", open(status).read(), re.I) is not None
    name = SB.slug(d["name"])
    if os.path.exists(os.path.join(SB.ROOT, "shops", name)):  # nie fremde Shops überschreiben
        name = f"{name[:33]}-{a['id'].lower()}"
    url = f"https://lucassebastianbehrens-lang.github.io/jarvis/shops/{name}/"
    h = SB.baue_html(d, url, frei)
    fehler = SB.pruefen(d, h, frei)
    if fehler:
        feed(s, a, "Seite nicht bestanden: " + "; ".join(fehler)[:100])
        return
    buchen(s, a, "bauen", name)
    SB.speichern(os.path.join(SB.ROOT, "shops", name), a["idee"]["wunsch"], d, h, [], [], 0.0, url)
    a["shop"] = {"slug": name, "name": d["name"], "url": url, "frei": frei}
    a["phase"], a["geschaeft_seit"] = "verkaufen", int(time.time())
    feed(s, a, f"🌐 Shop „{d['name']}“ gebaut ({'Verkauf offen' if frei else 'Vorschau'})", melden=True)
    panel_starten(s, a)


def panel_starten(s, a):
    """KI-Kundenpanel (100.000 virtuelle Kunden) verbessert den Shop im Workflow „Shop bauen“."""
    if not jlib.GH_TOKEN or not buchen(s, a, "panel", a["shop"]["slug"]):
        return
    try:
        jlib.gh(f"repos/{jlib.REPO}/actions/workflows/shop-bau.yml/dispatches", {"ref": "main", "inputs": {"weiter": a["shop"]["slug"]}}, "POST")
        a["letztes_panel"] = int(time.time())
        feed(s, a, "🧪 Kundenpanel prüft und verbessert den Shop")
    except Exception as e:
        a["verbrauch"] = round(a["verbrauch"] - KOSTEN["panel"][1], 2)  # nicht gestartet → nicht bezahlen
        a["ledger"].pop(0)
        print("Panel-Start", e)


def quote(a):
    try:
        return json.load(open(os.path.join(SB.ROOT, "shops", a["shop"]["slug"], "panel.json"))).get("beste_quote", 0)
    except Exception:
        return 0


def verkaufen(s, a, jetzt):
    if a["einnahmen"] == 0 and jetzt - (a["geschaeft_seit"] or jetzt) > s["pivot_tage"] * 86400:
        a["phase"] = "idee"
        feed(s, a, f"🔄 {s['pivot_tage']} Tage ohne Verkauf – suche neue Idee (Shop bleibt archiviert)")
        return
    if quote(a) < SB.ZIEL and jetzt - a["letztes_panel"] > s["panel_alle_tage"] * 86400:
        panel_starten(s, a)


def klonen(s, a, jetzt):
    gewinn = a["einnahmen"] - a["verbrauch"]
    lebend = [x for x in s["agenten"] if x["status"] == "lebt"]
    heute = [x for x in s["agenten"] if x["geboren"] > jetzt - 86400]
    if gewinn < s["klon_ab"] or len(lebend) >= s["max_agenten"] or len(heute) >= s["max_geburten_pro_tag"]:
        return
    mitgift = round(max(5.0, gewinn / 2), 2)
    if wallet(a) - mitgift < 5:
        return
    k = neuer_agent(s, 0.0, eltern=a["id"])
    k["erhalten"], a["abgegeben"] = mitgift, round(a["abgegeben"] + mitgift, 2)
    a["kinder"].append(k["id"])
    feed(s, a, f"🧬 Gewinn {gewinn:.2f} € reinvestiert: {k['id']} geboren, Wallet {mitgift:.2f} €", melden=True)


def herzschlag(s, a, jetzt):
    if not buchen(s, a, "herzschlag"):
        a["status"], a["gestorben"] = "tot", jetzt
        feed(s, a, f"💀 Wallet 0,00 € – Prozess beendet. Verdient: {a['einnahmen']:.2f} €, verbraucht: {a['verbrauch']:.2f} €", melden=True)
        return False
    return True


def leben(s, a, jetzt):
    if not herzschlag(s, a, jetzt):
        return
    {"idee": idee_finden, "bauen": bauen}.get(a["phase"], lambda s, a: verkaufen(s, a, jetzt))(s, a)
    klonen(s, a, jetzt)


# ---------- Ablauf ----------
def laden():
    s = {**json.loads(json.dumps(STANDARD)), **jlib.load(DATEI, {})}  # echte Kopie: Listen nie zwischen Läufen teilen
    return s


def statistik(s):
    lebend = [a for a in s["agenten"] if a["status"] == "lebt"]
    for a in s["agenten"]:
        a["wallet"] = wallet(a)
        a["puls"] = (a["puls"] + [a["wallet"]])[-48:]
    s["statistik"] = {"lebend": len(lebend), "tot": len(s["agenten"]) - len(lebend),
                      "wallets": round(sum(a["wallet"] for a in lebend), 2),
                      "einnahmen": round(sum(a["einnahmen"] for a in s["agenten"]), 2),
                      "verbrauch": round(sum(a["verbrauch"] for a in s["agenten"]), 2),
                      "shops": sum(1 for a in s["agenten"] if a.get("shop"))}
    s["statistik"]["gewinn"] = round(s["statistik"]["einnahmen"] - s["statistik"]["verbrauch"], 2)


def main(aktion="lauf"):
    s, jetzt = laden(), int(time.time())
    if aktion == "stopp":
        s["pausiert"] = True
        feed(s, None, "⏸️ Notaus: alle Agenten pausiert", melden=True)
    elif aktion == "weiter":
        s["pausiert"] = False
        feed(s, None, "▶️ Schwarm läuft wieder")
    if aktion == "neu" or not s["agenten"]:
        if len([a for a in s["agenten"] if a["status"] == "lebt"]) < s["max_agenten"]:
            a = neuer_agent(s, s["startkapital"])
            feed(s, a, f"⚡ Genesis: Wallet {s['startkapital']:.2f} € erstellt – Agent startet", melden=True)
    pp = None
    try:
        pp = automaton.paypal_lesen(min([a["geboren"] for a in s["agenten"]] or [jetzt]))
    except Exception as e:
        print("PayPal", e)
    s["paypal"] = pp is not None
    einnahmen_zuordnen(s, pp)
    if not s["pausiert"] and aktion in ("lauf", "neu"):
        for a in list(s["agenten"]):
            if a["status"] == "lebt":
                leben(s, a, jetzt)
    statistik(s)
    s["updated"] = jetzt
    jlib.store(DATEI, s)
    return s


if __name__ == "__main__":
    main((sys.argv[1:] or [os.environ.get("AKTION") or "lauf"])[0])
