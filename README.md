# Glasfaser Link-Budget & Dokumentations-Tool

Ein einfaches Python-Tool für die Planung eines FTTH/GPON-Glasfasernetzes.
Es berechnet den optischen Gesamtverlust für jeden Haushalt, prüft die
Netzdaten auf Fehler und erstellt automatisch eine Dokumentation.

![Diagramm: Gesamtverlust pro Haushalt](results/diagramm.png)

## Was macht das Tool?

1. **Daten einlesen** – eine CSV-Datei mit Haushalten (Faserlänge,
   Splitter, Anzahl Stecker und Spleiße). Die Datei kann in Excel
   bearbeitet werden.
2. **Daten prüfen** – fehlende Werte und doppelte IDs werden gefunden
   und gemeldet (Datenbankpflege / Datenqualität).
3. **Link Budget berechnen** – Gesamtverlust pro Haushalt:

   ```
   Verlust = Faserlänge × 0,35 dB/km      (Faserdämpfung bei 1310 nm)
           + Splitterverlust              (z. B. 17,0 dB bei 1:32)
           + Stecker × 0,3 dB
           + Spleiße × 0,1 dB
           + 3,0 dB Sicherheitsreserve
   ```

   Ist der Verlust ≤ 28 dB (GPON Klasse B+), ist die Verbindung **OK**,
   sonst **ZU HOCH**.
4. **Dokumentation erstellen** – automatisch, ohne Handarbeit:
   - `results/ergebnisse.csv` – Tabelle für Excel
   - `results/bericht.md` – technischer Bericht
   - `results/diagramm.png` – Balkendiagramm

## Beispiel

Haus_04 ist 5 km von der Vermittlungsstelle entfernt:

```
5 km × 0,35 dB/km   =  1,75 dB   Faser
1:32 Splitter       = 17,00 dB
4 Stecker × 0,3 dB  =  1,20 dB
6 Spleiße × 0,1 dB  =  0,60 dB
Sicherheitsreserve  =  3,00 dB
--------------------------------
Gesamtverlust       = 23,55 dB   → OK, Restreserve 4,45 dB
```

Im Beispieldatensatz sind 9 von 10 Haushalten OK. Haus_10 (18 km) liegt
mit 28,1 dB knapp über dem Limit – hier müsste man z. B. einen kleineren
Splitter (1:16) oder eine stärkere Optik (Klasse C+) einplanen.
Zusätzlich findet das Tool 2 Datenfehler (fehlende Faserlänge, doppelte ID).

## Starten

```bash
pip install -r requirements.txt
python main.py
```

Tests:

```bash
python -m pytest -q
```

## Projektstruktur

```text
glasfaser-link-budget/
├── main.py               # Das ganze Programm (bewusst einfach gehalten)
├── data/haushalte.csv    # Beispieldaten (in Excel bearbeitbar)
├── results/              # Automatisch erstellte Ergebnisse
│   ├── ergebnisse.csv
│   ├── bericht.md
│   └── diagramm.png
└── tests/test_main.py    # 4 automatisierte Tests
```

## Hintergrund

In einem GPON-Netz teilt ein passiver optischer Splitter das Signal eines
OLT (Optical Line Terminal) auf viele Haushalte (ONTs) auf. Jeder Splitter,
jeder Stecker und jeder Kilometer Faser kostet optische Leistung. Bei der
Netzplanung muss man deshalb für jeden Haushalt prüfen, ob das
Leistungsbudget (Link Budget) eingehalten wird – genau das automatisiert
dieses Tool.

## Technologien

Python · CSV/Excel · Matplotlib · pytest · Git

## Autor

Ivan Joel Kadjio Gagho — Masterstudent Nachrichtentechnik,
Universität Duisburg-Essen
