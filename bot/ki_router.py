"""KI-Weiche: Wenn Groq ausfällt (Limit, Fehler, kein Schlüssel), weicht Jarvis automatisch auf andere
kostenlose KIs aus – kein Claude-Verbrauch. Reihenfolge (nur Anbieter mit Schlüssel/Adresse werden probiert):
  1. Groq           GROQ_KEY        (läuft schon in jlib/video_auto)
  2. Google Gemini  GEMINI_KEY      kostenloser Schlüssel: https://aistudio.google.com/apikey
  3. OpenRouter     OPENROUTER_KEY  kostenlose Modelle:    https://openrouter.ai/keys
  4. Ollama         OLLAMA_URL      eigene KI auf Laptop/Server, z. B. http://localhost:11434
Neu (15.12.2026, aus Lucas' OmniRoute-Video): Prompts werden verlustfrei komprimiert, Modelle mit Limit (429)
pausieren kurz und die Kette springt zum nächsten, Nutzung pro Modell steht in statistik().
Modelle lassen sich per GEMINI_MODEL / OPENROUTER_MODEL / OLLAMA_MODEL ändern (Komma-Liste)."""
import json, os, re, time, urllib.error, urllib.request

ZAEHLER = {}  # welcher Anbieter wie oft geantwortet hat (steht im Log)
MODELLE = {}  # "Anbieter/Modell" -> Anzahl Antworten (Nutzung pro Modell)
GESPART = [0]  # grob gesparte Zeichen durch Komprimierung
_KUEHL = {}  # "Anbieter/Modell" -> Zeitpunkt, bis zu dem es nach einem Limit (429) pausiert (Abkühlzeit)


def komprimiere(msgs):
    """Verlustfreie Prompt-Komprimierung (Idee „komprimiert“ aus OmniRoute): überflüssige Leerzeichen und
    Leerzeilen weg, direkt doppelte Zeilen nur einmal. Inhalt und Zahlen bleiben unverändert -> weniger Tokens."""
    out = []
    for m in msgs:
        c = m.get("content")
        if not isinstance(c, str):
            out.append(m)
            continue
        zeilen, letzte = [], None
        for z in c.replace("\r", "").split("\n"):
            z = re.sub(r"[ \t]{2,}", " ", z).rstrip()
            if z and z == letzte:
                continue
            zeilen.append(z)
            letzte = z or letzte
        neu = re.sub(r"\n{3,}", "\n\n", "\n".join(zeilen)).strip()
        GESPART[0] += max(0, len(c) - len(neu))
        out.append({**m, "content": neu})
    return out


def kuehl(name, modell, sekunden):
    """Modell nach einem Limit für ein paar Sekunden aussetzen, statt es bei jeder Anfrage erneut zu belasten."""
    _KUEHL[name + "/" + modell] = time.time() + sekunden


def bereit(name, modell):
    return _KUEHL.get(name + "/" + modell, 0) <= time.time()


def statistik():
    """Kurzer Nutzungsbericht für das Log: Antworten pro Anbieter/Modell und gesparte Zeichen."""
    return {"anbieter": dict(ZAEHLER), "modelle": dict(MODELLE), "gespart_zeichen": GESPART[0],
            "pausiert": sorted(k for k, t in _KUEHL.items() if t > time.time())}


def _liste(env, standard):
    return [m.strip() for m in (os.environ.get(env) or standard).split(",") if m.strip()]


def anbieter():
    """Alle Ausweich-Anbieter, für die ein Schlüssel bzw. eine Adresse da ist: (name, url, schlüssel, modelle)."""
    out = []
    if os.environ.get("GEMINI_KEY"):
        out.append(("Gemini", "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions",
                    os.environ["GEMINI_KEY"], _liste("GEMINI_MODEL", "gemini-flash-latest,gemini-flash-lite-latest")))
    if os.environ.get("OPENROUTER_KEY"):
        out.append(("OpenRouter", "https://openrouter.ai/api/v1/chat/completions", os.environ["OPENROUTER_KEY"],
                    _liste("OPENROUTER_MODEL", "openrouter/free,meta-llama/llama-3.3-70b-instruct:free")))
    if os.environ.get("OLLAMA_URL"):
        out.append(("Ollama", os.environ["OLLAMA_URL"].rstrip("/") + "/v1/chat/completions", "ollama",
                    _liste("OLLAMA_MODEL", "qwen3.5:2b")))
    return out


def _post(url, key, body, timeout):
    req = urllib.request.Request(url, json.dumps(body).encode(), {
        "Content-Type": "application/json", "Authorization": "Bearer " + key, "User-Agent": "jarvis-bot",
        "HTTP-Referer": "https://github.com/lucassebastianbehrens-lang/jarvis", "X-Title": "Jarvis"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def weiter(msgs, json_mode=False, temp=None, timeout=150):
    """Fragt der Reihe nach die Ausweich-Anbieter. Rückgabe: Antworttext oder "" wenn keiner kann."""
    msgs = komprimiere(msgs)
    for name, url, key, modelle in anbieter():
        for m in modelle:
            if not bereit(name, m):
                continue  # pausiert wegen Limit -> nächstes Modell der Kette
            body = {"model": m, "messages": msgs}
            if temp is not None:
                body["temperature"] = temp
            if json_mode:
                body["response_format"] = {"type": "json_object"}
            try:
                j = _post(url, key, body, timeout)
                txt = (j["choices"][0]["message"].get("content") or "").strip()
                if txt:
                    ZAEHLER[name] = ZAEHLER.get(name, 0) + 1
                    MODELLE[name + "/" + m] = MODELLE.get(name + "/" + m, 0) + 1
                    print(f"KI-Weiche: Antwort von {name} ({m})")
                    return txt
            except urllib.error.HTTPError as e:
                print("KI-Weiche", name, m, e.code, e.read()[:160])
                if e.code == 429:  # Limit erreicht -> dieses Modell pausieren, gleich das nächste nehmen
                    try:
                        warte = float(e.headers.get("retry-after") or 60)
                    except ValueError:
                        warte = 60
                    kuehl(name, m, min(600, warte))
                if e.code in (401, 403):
                    break  # Schlüssel ungültig -> nächster Anbieter
            except Exception as e:
                print("KI-Weiche", name, m, e)
    return ""
