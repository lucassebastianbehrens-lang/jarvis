"""Jarvis Royale – 6 Memecoin-Bots treten gegeneinander an (NUR Spielgeld, kein echtes Geld).

Nach Lucas' TikTok-Vorlage (29.11.2026):
  * 6 Bots × 50 € Spielgeld, jeder mit eigener Strategie und eigenem Konto (Ledger)
  * Start 09:00 (Berlin). Jede volle Stunde von 10 bis 14 Uhr fliegt der Bot mit dem
    kleinsten Kontostand raus: seine Coins werden zum Marktpreis verkauft, sein Geld geht an
    den Führenden – dessen nächste Käufe werden größer.
  * 18:30 verkauft der letzte Bot alles. Ergebnis → Verlauf + Telegram.
Kurse: DexScreener (Solana, öffentlich), Sicherheitsprüfung: RugCheck – beides aus bot/agents.py.
Stand → data/royale.json (die App zeigt ihn im Tab „Trading“).
Start: python3 bot/royale.py [--once]    Laufzeit begrenzen: ROYALE_MIN=55
"""
import json, os, sys, time
from datetime import datetime
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agents as A  # get, pairs, rugcheck, usd_eur, notify (Meme-Makler Max)

OUT = os.environ.get("ROYALE_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "royale.json"))
TZ = ZoneInfo("Europe/Berlin")
START_EUR = 50.0
START_H, CUT_HOURS, END_HM = 9, (10, 11, 12, 13, 14), (18, 30)
STAKE, MAX_OPEN, MIN_STAKE = 0.60, 2, 3.0     # 60 % des eigenen Geldes je Kauf, max. 2 Coins je Bot
COST = A.COST                                 # Gebühren + Slippage je Seite
LOOP, SCAN_EVERY, COOLDOWN = 15, 60, 2 * 3600

# name: (Beschreibung, Stop, Trailing, Take-Profit)
BOTS = {
    "Sniper":   ("Coins unter 3 Stunden mit Kaufdruck", -0.15, 0.15, None),
    "Runner":   ("hält Gewinner, weiter Trailing-Stop", -0.20, 0.25, None),
    "Grad Watch": ("frisch graduierte Pump.fun-Coins", -0.15, 0.15, None),
    "Momentum": ("Volumen-Ausbrüche", -0.10, 0.10, None),
    "Dip Buyer": ("kauft Erholung nach −35 %-Absturz", -0.12, 0.12, 0.25),
    "Trending": ("Spitze der DexScreener-Trends", -0.10, 0.12, None),
}


_now = None  # Uhr des aktuellen Durchlaufs (in Tests nachgestellt)


def clock():
    return int(_now or time.time())


def de(x, sign=False):
    """Betrag deutsch: 1234.5 -> 1.234,50 €"""
    t = f"{x:+,.2f}" if sign else f"{x:,.2f}"
    return t.replace(",", "X").replace(".", ",").replace("X", ".") + " €"


def _f(p, *keys):
    for k in keys:
        p = (p or {}).get(k) if isinstance(p, dict) else None
    return p or 0


def features(p, now):
    tx = _f(p, "txns", "m5") or {}
    return {"liq": _f(p, "liquidity", "usd"), "mc": p.get("marketCap") or p.get("fdv") or 0,
            "vol1": _f(p, "volume", "h1"), "vol5": _f(p, "volume", "m5"),
            "ch5": _f(p, "priceChange", "m5"), "ch1": _f(p, "priceChange", "h1"), "ch6": _f(p, "priceChange", "h6"),
            "buys": tx.get("buys", 0), "sells": tx.get("sells", 0), "dex": p.get("dexId", ""),
            "age": (now - (p.get("pairCreatedAt") or now * 1000) / 1000) / 3600}


def wants(name, f, rank):
    """Einstiegsregel je Strategie. rank = Platz in den DexScreener-Top-Trends (None = nicht drin)."""
    if f["liq"] < 10000 or f["mc"] < 30000 or f["ch5"] > 40 or f["liq"] / max(f["mc"], 1) < 0.03:
        return False
    druck = f["buys"] / max(1, f["sells"])
    if name == "Sniper":
        return 0.1 <= f["age"] < 3 and druck >= 1.3 and 1 <= f["ch5"] <= 30
    if name == "Runner":
        return f["liq"] >= 20000 and f["mc"] >= 100000 and 10 <= f["ch1"] <= 200 and f["ch5"] > 0
    if name == "Grad Watch":
        return f["dex"] in ("pumpswap", "pumpfun") and f["age"] < 2 and 40000 <= f["mc"] <= 200000 and druck > 1
    if name == "Momentum":
        return f["vol1"] >= 100000 and f["vol5"] >= f["vol1"] / 12 * 2 and 2 <= f["ch5"] <= 20
    if name == "Dip Buyer":
        return f["liq"] >= 20000 and f["age"] >= 1 and min(f["ch1"], f["ch6"]) <= -35 and f["ch5"] > 0.5
    if name == "Trending":
        return rank is not None and rank < 10 and f["liq"] >= 20000 and f["ch5"] >= 0
    return False


def berlin(ts=None):
    return datetime.fromtimestamp(ts or time.time(), TZ)


def new_day(day):
    return {"day": day, "phase": "läuft", "start": START_EUR * len(BOTS), "started": clock(),
            "bots": {n: {"info": d[0], "cash": START_EUR, "open": {}, "alive": True, "value": START_EUR,
                         "trades": 0, "wins": 0, "out": None} for n, d in BOTS.items()},
            "cuts": [], "log": [], "equity": [], "watch": [], "trend": [], "cool": {}, "errors": []}


def load():
    try:
        with open(OUT, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:
        return {"phase": "wartet", "history": []}


def save(S):
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT + ".tmp", "w", encoding="utf-8") as fh:
        json.dump(S, fh, ensure_ascii=False)
    os.replace(OUT + ".tmp", OUT)


def bot_value(b):
    return b["cash"] + sum(p["qty"] * p["now"] * (1 - COST) for p in b["open"].values())


def total(S):
    return sum(bot_value(b) for b in S["bots"].values())


def alive(S):
    return [n for n, b in S["bots"].items() if b["alive"]]


def leader(S, among=None):
    names = among or alive(S)
    return max(names, key=lambda n: bot_value(S["bots"][n])) if names else None


def log(S, bot, kind, sym, eur, pnl=None, note=""):
    S["log"].insert(0, {"t": clock(), "bot": bot, "kind": kind, "sym": sym, "eur": round(eur, 2),
                        "pnl": None if pnl is None else round(pnl, 2), "note": note})
    del S["log"][200:]


def sell(S, name, addr, price, why):
    b = S["bots"][name]
    p = b["open"].pop(addr)
    val = p["qty"] * price * (1 - COST)
    pnl = val - p["cost"]
    b["cash"] += val
    b["wins"] += pnl > 0
    S["cool"][f"{name}|{addr}"] = clock()
    log(S, name, "Verkauft", p["sym"], val, pnl, why)
    return pnl


def buy(S, name, addr, q, fx, why):
    b = S["bots"][name]
    stake = round(b["cash"] * STAKE, 2)
    if stake < MIN_STAKE:
        return False
    px = float(q["priceUsd"]) * fx
    b["cash"] -= stake
    b["open"][addr] = {"sym": q["baseToken"].get("symbol", "?"), "price": px, "now": px, "peak": px,
                       "qty": stake * (1 - COST) / px, "cost": stake, "t": clock(),
                       "liq": _f(q, "liquidity", "usd"), "url": q.get("url", "")}
    b["trades"] += 1
    log(S, name, "Gekauft", b["open"][addr]["sym"], stake, None, why)
    return True


def scan(S):
    found, trend = [], []
    for path in ("/token-boosts/top/v1", "/token-boosts/latest/v1", "/token-profiles/latest/v1"):
        try:
            for t in A.get(A.API + path):
                if t.get("chainId") == "solana" and t.get("tokenAddress"):
                    found.append(t["tokenAddress"])
                    if path.startswith("/token-boosts/top"):
                        trend.append(t["tokenAddress"])
        except Exception as e:
            S["errors"] = (S["errors"] + [f"Scanner {path}: {e}"])[-5:]
    if trend:
        S["trend"] = list(dict.fromkeys(trend))[:30]
    wl = list(dict.fromkeys(found + S["watch"]))
    S["watch"] = wl[:90]
    fx = A.usd_eur()
    if fx:
        S["usd_eur"] = fx


def cut(S, hour):
    """Stündlicher Rauswurf: kleinster Kontostand fliegt, sein Geld geht an den Führenden."""
    names = alive(S)
    if len(names) < 2:
        return
    out = min(names, key=lambda n: bot_value(S["bots"][n]))
    b = S["bots"][out]
    for a in list(b["open"]):
        sell(S, out, a, b["open"][a]["now"], f"Rauswurf {hour}:00 – Verkauf zum Marktpreis")
    lead = leader(S, [n for n in names if n != out])
    money = round(b["cash"], 2)
    S["bots"][lead]["cash"] += b["cash"]
    b.update(cash=0.0, alive=False, value=0.0, out={"t": clock(), "hour": hour, "value": money, "to": lead})
    S["cuts"].append({"hour": hour, "t": clock(), "out": out, "value": money, "to": lead})
    log(S, out, "Rausgeflogen", out, money, None, f"{de(money)} → {lead}")
    rest = len(alive(S))
    A.notify(f"🎰 Royale {hour}:00 – {out} fliegt raus mit {de(money)}. Geld geht an {lead}. "
             f"{rest} Bots übrig · gesamt {de(total(S))} (Spielgeld)")


def finish(S):
    for n in alive(S):
        for a in list(S["bots"][n]["open"]):
            sell(S, n, a, S["bots"][n]["open"][a]["now"], "18:30 – Royale vorbei, alles verkauft")
    win = leader(S)
    S["phase"], S["winner"], S["value"] = "vorbei", win, round(total(S), 2)
    for b in S["bots"].values():
        b["value"] = round(bot_value(b), 2)
    S["history"] = ([{"day": S["day"], "winner": win, "start": S["start"], "value": S["value"]}]
                    + S.get("history", []))[:60]
    diff = S["value"] - S["start"]
    log(S, win, "Gewonnen", win, S["value"], diff, "Royale vorbei")
    A.notify(f"🏆 Royale vorbei: {win} gewinnt. {de(S['start'])} → {de(S['value'])} ({de(diff, True)}) – Spielgeld")


def tick(S, do_scan, P=None, now=None):
    now = now or time.time()
    if do_scan:
        scan(S)
    fx = S.get("usd_eur") or 0.92
    opens = [a for b in S["bots"].values() for a in b["open"]]
    if P is None:
        P = A.pairs(list(dict.fromkeys(opens + S["watch"])))
    # Risiko: Ausstiege je Bot
    for n in alive(S):
        b, (_, stop, trail, tp) = S["bots"][n], BOTS[n]
        for a in list(b["open"]):
            p, q = b["open"][a], P.get(a)
            if not q or not q.get("priceUsd"):
                continue
            px = float(q["priceUsd"]) * fx
            p["now"], p["peak"] = px, max(p["peak"], px)
            if _f(q, "liquidity", "usd") < p["liq"] * 0.5:
                sell(S, n, a, px, "Rug-Schutz: Liquidität weg")
            elif tp and px >= p["price"] * (1 + tp):
                sell(S, n, a, px, f"Take-Profit +{tp*100:.0f} %")
            elif px <= p["price"] * (1 + stop):
                sell(S, n, a, px, f"Stop {stop*100:.0f} %")
            elif p["peak"] > p["price"] * 1.03 and px <= p["peak"] * (1 - trail):
                sell(S, n, a, px, f"Trailing {trail*100:.0f} %")
    # Einstiege: jede Strategie sucht ihren besten Kandidaten
    rank = {a: i for i, a in enumerate(S.get("trend", []))}
    checks = 0
    for n in alive(S):
        b = S["bots"][n]
        if len(b["open"]) >= MAX_OPEN or b["cash"] * STAKE < MIN_STAKE:
            continue
        for a in S["watch"]:
            q = P.get(a)
            if (not q or not q.get("priceUsd") or a in b["open"]
                    or now - S["cool"].get(f"{n}|{a}", 0) < COOLDOWN):
                continue
            if not wants(n, features(q, now), rank.get(a)):
                continue
            if checks >= 4:            # max. 4 Sicherheitsprüfungen je Runde (RugCheck schonen)
                break
            checks += 1
            ok, why = A.rugcheck(a)
            if not ok:
                S["cool"][f"{n}|{a}"] = int(now)
                continue
            if buy(S, n, a, q, fx, f"{BOTS[n][0]} · {why}"):
                A.notify(f"🟢 Royale · {n} kauft {b['open'][a]['sym']} für {de(b['open'][a]['cost'])} – Spielgeld")
            break
    for b in S["bots"].values():
        b["value"] = round(bot_value(b), 2) if b["alive"] else 0.0
    S["value"] = round(total(S), 2)
    if not S["equity"] or now - S["equity"][-1][0] >= 300:
        S["equity"] = (S["equity"] + [[int(now)] + [S["bots"][n]["value"] for n in BOTS]])[-200:]
    S["leader"] = leader(S)
    S["updated"] = int(now)
    S["cool"] = {k: v for k, v in S["cool"].items() if now - v < COOLDOWN}


def step(S, now=None, do_scan=True, P=None):
    """Ein Durchlauf inkl. Tagesablauf. Gibt den (evtl. neuen) Stand zurück."""
    global _now
    now = _now = now or time.time()
    t = berlin(now)
    day = t.strftime("%Y-%m-%d")
    end = t.hour * 60 + t.minute >= END_HM[0] * 60 + END_HM[1]
    if S.get("day") != day:
        if t.hour < START_H or end:
            return S                       # vor 9 Uhr / nach 18:30: alter Stand bleibt sichtbar
        hist, fx = S.get("history", []), S.get("usd_eur")
        S = new_day(day)
        S["history"], S["usd_eur"] = hist, fx
        A.notify("🎰 Royale gestartet: 6 Bots × 50 € Spielgeld. Erster Rauswurf um 10:00 – der kleinste Kontostand fliegt.")
    if S["phase"] != "läuft":
        return S
    if end:
        finish(S)
        return S
    tick(S, do_scan, P, now)
    for h in CUT_HOURS:
        if t.hour >= h and h not in [c["hour"] for c in S["cuts"]]:
            cut(S, h)
    return S


def main():
    once = "--once" in sys.argv
    minuten = float(os.environ.get("ROYALE_MIN", "0") or 0)
    deadline = time.time() + minuten * 60 if minuten else None
    S, n = load(), 0
    while True:
        try:
            S = step(S, do_scan=n % (SCAN_EVERY // LOOP) == 0)
            save(S)
            print(f"{time.strftime('%H:%M:%S')} {S.get('phase')} | gesamt {S.get('value', 0):.2f} EUR | "
                  f"übrig {len(alive(S)) if S.get('bots') else 0} | Führend {S.get('leader')}", flush=True)
        except Exception as e:
            if isinstance(S.get("errors"), list):
                S["errors"] = (S["errors"] + [str(e)])[-5:]
            print("Fehler:", e, flush=True)
        if once or S.get("phase") != "läuft" or deadline and time.time() >= deadline:
            break
        n += 1
        time.sleep(LOOP)


if __name__ == "__main__":
    main()
