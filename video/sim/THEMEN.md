# Simulations-Videos „Was ist besser?“ – Themen & Regeln

## Regeln gegen Sperren / „unoriginal“
- Jede Folge ist ein **eigenes Thema** mit eigenem Skript, eigenen Zahlen und eigener Grafik (per Code gezeichnet). Nie ein fremdes Video nachbauen, nie Clips anderer Kanäle verwenden.
- Ein Thema, das andere Kanäle auch haben, nur mit **eigenem Blickwinkel** (andere Strecke/Mengen, andere Pointe, eigener Text). Titel und Caption nie 1:1 übernehmen.
- Stimme, Sprechtempo, Farben und Hintergrund wechseln automatisch je Folge (sim.py). Keine Folge gleicht der anderen.
- Jede Zahl braucht eine Quelle (Feld `quelle` im Spec, wird in die Beschreibung geschrieben). Lieber runde, vorsichtige Werte als falsche.
- KI-Kennzeichnung bei TikTok immer an. Familienfreundlich, keine Marken/Logos, keine echten Personen.
- Erledigte Themen unten abhaken – nichts doppelt. Ist der Pool leer, denkt sich Jarvis selbst neue Themen aus (bot/video_auto.py).

## Ablauf je Folge (seit 24.11.2026)
1. Idee (Pool oder eigene Idee über den Workflow-Knopf „idee“) → 2. Fakten mit Quelle sammeln → 3. Skript nur aus diesen Fakten,
3 Hook-Varianten für Sekunde 1 → 4. Prüfer-KI checkt Zahlen/Hook/Familientauglichkeit, wählt den besten Hook, bei Fehlern 1× neu schreiben
→ Schluss-Frage an die Zuschauer („Was hättest du getippt?“) für mehr Kommentare → Rendern → video_check.py.

## Spec-Format (generisch)
`modell.typ = "generisch"`, je Seite `a`/`b`: `name`, `figur` (geher|laeufer|auto|rad), `dauer_s` (wie lange es in der Simulation dauert), `menge` (Endwert), `info` (kleine Zeile).
`modell.einheit`, `modell.zaehler` (z. B. „Liter“), `modell.besser` (weniger|mehr), optional `modell.wetter = "regen"`, `skala` (3 Beschriftungen), `ergebnis` ("{p} % weniger …").
`lines` mit `phase` intro → race → result (die Rennen-Phase bestimmt das Tempo der Animation).

## Themen-Pool
- [x] Rennen vs Gehen im Regen – wer wird weniger nass? (sim-01)
- [x] Treppe vs Aufzug – 5 Stockwerke, was ist schneller? (sim-02)
- [x] Auto vs Fahrrad in der Stadt – 5 km im Berufsverkehr (sim-03-auto-vs-fahrrad-in-der-stadt)
- [x] Wasserkocher vs Herd – 1 Liter Wasser, Zeit & Strom (sim-04-wasserkocher-vs-herd)
- [x] Fön vs Lufttrocknen – Haare, Zeit & Strom (sim-05-foen-vs-lufttrocknen)
- [x] Spülmaschine vs Handspülen – Wasser pro Ladung (sim-06-spuelmaschine-vs-handspuelen)
- [x] Laden vs Tanken – 100 km E-Auto vs Benziner, Kosten (sim-07-laden-vs-tanken)
- [x] Standby vs Aus – 10 Geräte ein Jahr, Stromkosten (sim-08-standby-vs-aus)
- [x] Laufen vs Radfahren – 30 Minuten, Kalorien (sim-09-laufen-vs-radfahren)
- [x] Mikrowelle vs Backofen – Pizza aufwärmen, Strom (sim-10-mikrowelle-vs-backofen)
- [x] Rolltreppe gehen vs stehen – wer ist zuerst oben? (sim-11-rolltreppe-gehen-vs-stehen)
- [x] Kaffee vs Energydrink – Koffein pro Getränk (sim-12-kaffee-vs-energydrink)
- [x] Bus vs Carpool – 10 km zur Arbeit, Kosten & CO₂ (sim-13-bus-vs-carpool)
- [x] Duschkopf mit Durchflussbegrenzer vs normaler Duschkopf – 5 Minuten, Wasserverbrauch (sim-14-duschkopf-mit-durchflussbegren)
- [x] LED-Lampe vs Glühbirne – 8 Stunden Nutzung, Strom & Kosten (sim-15-led-lampe-vs-gluehbirne)
- [x] Kochbuch folgen vs Meal-Prep App – 1 Woche, Zeitaufwand (sim-16-kochbuch-folgen-vs-meal-prep-a)
- [x] Kondensmilch vs Vollmilch im Kaffee – 200 ml, Kalorien (sim-17-kondensmilch-vs-vollmilch-im-k)
- [x] Elektrogrill vs Gasgrill – 1 kg Steak, Energieverbrauch (sim-18-elektrogrill-vs-gasgrill)
- [x] Smartphone-Ladegerät vs Powerbank – 50% Aufladung, Zeit (sim-19-smartphone-ladegeraet-vs-power)
- [x] Papiernotiz vs digitale Notiz-App – 100 Einträge, Materialverbrauch (sim-20-papiernotiz-vs-digitale-notiz-)
- [x] Öffentliche Bibliothek vs E‑Book – 2 Stunden Lesen, Kosten (sim-21-oeffentliche-bibliothek-vs-e-b)
- [x] Wäschetrockner vs Wäscheständer – 5 kg Wäsche, Energie & Zeit (sim-22-waeschetrockner-vs-waeschestae)
- [x] Zug vs Fernbus – 200 km Strecke, Reisezeit & Preis (sim-23-zug-vs-fernbus)
- [x] Solarofen vs Grill – 1 Pizza, Strom‑ & Gasverbrauch (sim-24-solarofen-vs-grill)
- [x] Bleistift vs Kugelschreiber – 1000 Schreibungen, Kosten (sim-25-bleistift-vs-kugelschreiber)
- [x] Handwäsche vs Waschmaschine – 20 T‑Shirts, Wasser & Zeit (sim-26-handwaesche-vs-waschmaschine)
- [x] Induktionskochfeld vs Gasherd – 1 l Suppe, Kochzeit & Energie (sim-27-induktionskochfeld-vs-gasherd)
- [x] Laptop‑Normalmodus vs Stromsparmodus – 8 h Nutzung, Stromverbrauch (sim-28-laptop-normalmodus-vs-stromspa)
- [x] Kaffeemaschine vs French Press – 250 ml Kaffee, Zeit & Strom? (sim-29-kaffeemaschine-vs-french-press)
- [x] Brot toasten vs Pfanne – 2 Scheiben, Energie & Zeit? (sim-30-brot-toasten-vs-pfanne)
- [x] Kartonverpackung vs Plastikverpackung – 1 kg Produkt, CO₂ & Kosten? (sim-31-kartonverpackung-vs-plastikver)
- [x] Handy‑Streaming vs Radio – 1 Stunde, Datenverbrauch & Strom? (sim-32-handy-streaming-vs-radio)
- [x] Klimaanlage vs Ventilator – 4 Stunden Nutzung, Strom & Kühlleistung? (sim-33-klimaanlage-vs-ventilator)
- [x] Batterie‑Handy vs Solarladegerät – 1 Tag Nutzung, Strombedarf? (sim-34-batterie-handy-vs-solarladeger)
- [x] Glas‑Wasserflasche vs Plastikflasche – 1 Liter, Gewicht & Umweltimpact? (sim-35-glas-wasserflasche-vs-plastikf)
- [x] Bettwäsche aus Baumwolle vs Mikrofaser – 1 Woche Waschen, Wasser & Energie? (sim-36-bettwaesche-aus-baumwolle-vs-m)
- [x] Smartwatch vs Smartphone-Schrittzähler – 10.000 Schritte, Akkuverbrauch (sim-37-smartwatch-vs-smartphone-schri)
- [x] Pizzakarton im Ofen vs Pizzastein – 1 Pizza, Backzeit & Knusprigkeit (sim-38-pizzakarton-im-ofen-vs-pizzast)
- [x] Gebraucht-Smartphone vs Neu-Kauf – 2 Jahre Nutzung, CO₂-Bilanz (sim-39-gebraucht-smartphone-vs-neu-ka)
- [x] Wassermelone schneiden: Messer vs Fadentechnik – 1 ganzer Kopf, Zeitaufwand (sim-40-wassermelone-schneiden-messer-)
- [x] E-Scooter vs Inlineskates – 3 km Pendelstrecke, Fahrzeit (sim-41-e-scooter-vs-inlineskates)
- [x] Brotdose aus Edelstahl vs Alufolie – 1 Monat Pausenbrot, Kosten & Müll (sim-42-brotdose-aus-edelstahl-vs-aluf)
- [x] Seifenstück vs Flüssigseife im Pumpdispenser – 1 Monat Händewaschen, Plastikmüll (sim-43-seifenstueck-vs-fluessigseife-)
- [x] Staubsauger-Roboter vs Akkustaubsauger – 70 qm Wohnung, Strom & Zeit (sim-44-staubsauger-roboter-vs-akkusta)
- [x] Besen vs Staubsauger – wer reinigt 30 m² schneller? (sim-45-besen-vs-staubsauger)
- [x] Eimer Wasser vs Sprühflasche – wer verbraucht beim Fensterputzen weniger Wasser? (sim-46-eimer-wasser-vs-spruehflasche)
- [x] Kabelgebundene Maus vs Wireless‑Maus – welcher verbraucht über 8 Stunden weniger Strom? (sim-47-kabelgebundene-maus-vs-wireles)
- [ ] Papierstrohhalm vs Metallstrohhalm – welcher verursacht nach einem Tag weniger Müll?
- [ ] Cerankochfeld vs Induktionskochfeld – wer kocht 1 l Suppe schneller?
- [ ] Wasserkocher vs Mikrowelle – welche Methode erhitzt 0,5 l Wasser schneller?
- [ ] Kältepackung vs Eiswürfel – welche Option hält 30 Minuten eine Verletzung kühler?
- [ ] Manuelle Zahnbürste vs elektrische Zahnbürste – welcher verbraucht über ein Jahr weniger Strom?
