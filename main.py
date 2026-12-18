"""Einfaches Glasfaser-Link-Budget-Tool.

Das Programm liest eine CSV-Datei mit Haushalten, berechnet für jeden
Haushalt den optischen Gesamtverlust und prüft, ob der Verlust im
GPON-Budget (Klasse B+, max. 28 dB) liegt.

Danach erstellt es automatisch:
  - results/ergebnisse.csv   (Tabelle, kann in Excel geöffnet werden)
  - results/bericht.md       (einfache technische Dokumentation)
  - results/diagramm.png     (Balkendiagramm mit dem Verlust pro Haushalt)

Start:
    python main.py
"""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

# --- Feste Werte (typische Planungswerte) -----------------------------------
FASER_DAEMPFUNG_DB_PRO_KM = 0.35   # bei 1310 nm (Upstream, ungünstigster Fall)
STECKER_VERLUST_DB = 0.3           # pro Steckverbindung
SPLEISS_VERLUST_DB = 0.1           # pro Spleiß
SICHERHEITSRESERVE_DB = 3.0        # Reserve für Alterung und Reparaturen
MAX_VERLUST_DB = 28.0              # GPON Klasse B+

# Typischer Verlust eines optischen Splitters, je nach Teilungsverhältnis
SPLITTER_VERLUST_DB = {8: 10.5, 16: 13.8, 32: 17.0, 64: 20.5}


def gesamtverlust_db(faser_laenge_km, splitter, stecker_anzahl, spleiss_anzahl):
    """Berechnet den optischen Gesamtverlust einer Verbindung in dB."""
    verlust = faser_laenge_km * FASER_DAEMPFUNG_DB_PRO_KM
    verlust += SPLITTER_VERLUST_DB[splitter]
    verlust += stecker_anzahl * STECKER_VERLUST_DB
    verlust += spleiss_anzahl * SPLEISS_VERLUST_DB
    verlust += SICHERHEITSRESERVE_DB
    return round(verlust, 2)


def daten_pruefen(zeilen):
    """Findet einfache Datenfehler: fehlende Werte und doppelte IDs.

    Gibt zwei Listen zurück: (gute Zeilen, Liste mit Fehlertexten).
    """
    gute_zeilen = []
    fehler = []
    gesehene_ids = set()

    for nummer, zeile in enumerate(zeilen, start=2):  # Zeile 1 ist die Kopfzeile
        haushalt_id = zeile["haushalt_id"].strip()

        if haushalt_id in gesehene_ids:
            fehler.append(f"Zeile {nummer}: doppelte ID '{haushalt_id}'")
            continue
        gesehene_ids.add(haushalt_id)

        if not zeile["faser_laenge_km"].strip():
            fehler.append(f"Zeile {nummer}: Faserlänge fehlt bei '{haushalt_id}'")
            continue

        gute_zeilen.append(zeile)

    return gute_zeilen, fehler


def main():
    eingabe = Path("data/haushalte.csv")
    ausgabe_ordner = Path("results")
    ausgabe_ordner.mkdir(exist_ok=True)

    with open(eingabe, newline="", encoding="utf-8") as datei:
        zeilen = list(csv.DictReader(datei))

    gute_zeilen, fehler = daten_pruefen(zeilen)

    ergebnisse = []
    for zeile in gute_zeilen:
        verlust = gesamtverlust_db(
            faser_laenge_km=float(zeile["faser_laenge_km"]),
            splitter=int(zeile["splitter"]),
            stecker_anzahl=int(zeile["stecker_anzahl"]),
            spleiss_anzahl=int(zeile["spleiss_anzahl"]),
        )
        status = "OK" if verlust <= MAX_VERLUST_DB else "ZU HOCH"
        ergebnisse.append(
            {
                "haushalt_id": zeile["haushalt_id"],
                "faser_laenge_km": zeile["faser_laenge_km"],
                "gesamtverlust_db": verlust,
                "restreserve_db": round(MAX_VERLUST_DB - verlust, 2),
                "status": status,
            }
        )

    # 1) Tabelle speichern (Excel kann CSV-Dateien öffnen)
    with open(ausgabe_ordner / "ergebnisse.csv", "w", newline="", encoding="utf-8") as datei:
        writer = csv.DictWriter(datei, fieldnames=list(ergebnisse[0].keys()))
        writer.writeheader()
        writer.writerows(ergebnisse)

    # 2) Einfache Dokumentation als Markdown-Bericht speichern
    ok_anzahl = sum(1 for e in ergebnisse if e["status"] == "OK")
    bericht = [
        "# Glasfaser Link-Budget – Bericht",
        "",
        f"- Geprüfte Haushalte: {len(ergebnisse)}",
        f"- Davon OK (Verlust ≤ {MAX_VERLUST_DB:.0f} dB): {ok_anzahl}",
        f"- Davon zu hoher Verlust: {len(ergebnisse) - ok_anzahl}",
        f"- Datenfehler gefunden: {len(fehler)}",
        "",
        "| Haushalt | Faserlänge [km] | Gesamtverlust [dB] | Restreserve [dB] | Status |",
        "|---|---:|---:|---:|---|",
    ]
    for e in ergebnisse:
        bericht.append(
            f"| {e['haushalt_id']} | {e['faser_laenge_km']} | "
            f"{e['gesamtverlust_db']} | {e['restreserve_db']} | {e['status']} |"
        )
    if fehler:
        bericht += ["", "## Datenfehler", ""] + [f"- {f}" for f in fehler]
    (ausgabe_ordner / "bericht.md").write_text("\n".join(bericht) + "\n", encoding="utf-8")

    # 3) Diagramm speichern
    namen = [e["haushalt_id"] for e in ergebnisse]
    werte = [e["gesamtverlust_db"] for e in ergebnisse]
    farben = ["tab:green" if e["status"] == "OK" else "tab:red" for e in ergebnisse]

    plt.figure(figsize=(10, 5))
    plt.bar(namen, werte, color=farben)
    plt.axhline(MAX_VERLUST_DB, color="red", linestyle="--", label="GPON B+ Limit (28 dB)")
    plt.ylabel("Gesamtverlust [dB]")
    plt.xlabel("Haushalt")
    plt.title("Optischer Gesamtverlust pro Haushalt (FTTH / GPON)")
    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()
    plt.savefig(ausgabe_ordner / "diagramm.png", dpi=200)
    plt.close()

    # Ergebnis auch im Terminal zeigen
    print(f"{'Haushalt':<12} {'Länge [km]':>10} {'Verlust [dB]':>13} {'Status':>8}")
    print("-" * 46)
    for e in ergebnisse:
        print(f"{e['haushalt_id']:<12} {e['faser_laenge_km']:>10} "
              f"{e['gesamtverlust_db']:>13} {e['status']:>8}")
    for f in fehler:
        print("Datenfehler:", f)
    print(f"\nFertig. Ergebnisse liegen im Ordner: {ausgabe_ordner.resolve()}")


if __name__ == "__main__":
    main()
