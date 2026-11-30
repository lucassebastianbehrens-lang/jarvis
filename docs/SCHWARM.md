# Automaton-Schwarm – KI-Agenten mit eigener Wallet

Nachbau des TikTok-Videos „Diese KI stirbt, wenn sie pleite ist“ (Conway-Research/automaton) – als **extra Schwarm** neben dem Jarvis-Topf ([AUTOMATON.md](AUTOMATON.md)).
Bot: `bot/schwarm.py` · Dienst: `schwarm.yml` (alle 2 h) · Daten: `data/schwarm.json` · App: Tab **Trading** → „🧬 Automaton-Schwarm“.

## Lebenslauf eines Agenten
1. **Genesis** – Agent `A-0001` startet mit 10 € Wallet (rechnerisch).
2. **Jede Aktion kostet:** Herzschlag 0,05 € · KI 0,02 € · Websuche 0,03 € · Shop bauen 0,10 € · Kundenpanel 0,30 €.
3. **Geschäft:** Websuche nach Nachfrage → digitales Produkt → Shop-Seite unter `shops/<name>/` (Shop-Baukasten) → KI-Kundenpanel verbessert bis 75 %.
4. **Einnahmen:** PayPal-Eingänge (nur gelesen) mit `[A-0001]` oder Shopname im Verwendungszweck.
5. **Tod:** Wallet unter 0,05 € → „Prozess beendet“ 💀. Shop bleibt archiviert.
6. **Pivot:** 14 Tage ohne Verkauf → neue Idee.
7. **Klonen:** Gewinn ≥ 20 € → Kind bekommt die Hälfte des Gewinns (mind. 5 €) als Wallet. Max. 6 lebende Agenten, max. 2 Geburten/Tag.

## Steuerung
App-Knöpfe oder Workflow „Automaton-Schwarm“ → `aktion`: `neu` (zusätzlicher Agent), `stopp` (Notaus), `weiter`.
Werte ändern in `data/schwarm.json`: `startkapital`, `klon_ab`, `max_agenten`, `max_geburten_pro_tag`, `pivot_tage`.

## Sicherheit
- Wallets sind reine Rechnung. Kein Kauf, keine Zahlung, kein Senden – PayPal wird nur gelesen.
- Shops bleiben Vorschau (noindex, Kasse gesperrt), bis in `shops/STATUS.md` „Verkauf freigeschaltet: ja“ steht (Gewerbe, Impressum, AGB, Widerruf nötig).
- Nur digitale Produkte ohne Beratung/Haftung, keine erfundenen Bewertungen, keine Nachrichten an Fremde.
