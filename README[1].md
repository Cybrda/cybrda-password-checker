# 🔐 Passwort-Stärke-Analyzer

Moderne Desktop-Anwendung (Python) zur Live-Analyse der Passwortstärke — mit Dark Mode, Entropie-Berechnung, Ampelsystem und konkreten Verbesserungsvorschlägen.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- **Live-Analyse** bei jedem Tastendruck
- **Entropie-Berechnung** in Bit (`E = L · log₂(N)`)
- **Prüfungen:** Länge, Groß-/Kleinbuchstaben, Zahlen, Sonderzeichen
- **Wörterbuch-Erkennung** — inkl. Leetspeak-Normalisierung (`P@ssw0rt` → erkannt)
- **Wiederholungs- & Sequenz-Erkennung** (`aaa`, `abab`, `123`, `qwertz`)
- **Stärke in Prozent** (0–100) mit gewichtetem Scoring
- **Ampelsystem:** 🔴 Schwach · 🟡 Mittel · 🟢 Stark
- **Verbesserungsvorschläge**, priorisiert und konkret
- **Passwort ein-/ausblenden** per Auge-Button
- **Kein Logging des Passworts** — nur Metadaten werden geloggt

## 🚀 Installation & Start

```bash
# 1. Abhängigkeit installieren
pip install customtkinter

# 2. Anwendung starten
python app.py
```

Benötigt Python **3.10+** (wegen moderner Typisierung wie `list[str]`).

## 🧪 Tests ausführen

```bash
python -m unittest discover tests -v
# oder mit pytest:
python -m pytest tests/ -v
```

Alle 15 Tests decken Entropie, Zeichenklassen, Wörterbuch, Wiederholungen, Scoring und Vorschläge ab.

## 🏗️ Architektur

```
password-analyzer/
├── analyzer.py          # Analyse-Engine (GUI-unabhängig, voll testbar)
├── app.py               # customtkinter-GUI (Dark Mode)
├── tests/
│   └── test_analyzer.py # Unit-Tests (unittest, pytest-kompatibel)
└── README.md
```

**Trennung von Logik und UI:** `PasswordAnalyzer` kennt keine GUI. Die GUI ruft nur `analyzer.analyze(pw)` auf und rendert das `AnalysisResult`. Dadurch ist die Engine testbar und z. B. auch als CLI oder Web-API wiederverwendbar.

### Scoring-Modell

| Komponente | Gewicht |
|---|---|
| Entropie (80 Bit = 100 %) | 60 % |
| Zeichenklassen + Länge | 40 % |
| Wörterbuch-Treffer | × 0.5 (Malus) |
| Wiederholung/Sequenz | × 0.6 (Malus) |

Ampel: **< 40 %** rot · **40–69 %** gelb · **≥ 70 %** grün

## ⚠️ Hinweis

Die eingebaute Wortliste ist bewusst klein (Demo). Für realistische Prüfungen kann in `analyzer.py` eine größere Liste (z. B. die *Have I Been Pwned*-Hashes oder eine lokale Wordlist) angebunden werden. Entropie nach Zeichenraum ist eine **obere Schranke** — echte Angreifer nutzen Muster, daher die zusätzlichen Malus-Regeln.

## 📄 Lizenz

MIT
