import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))

from main import daten_pruefen, gesamtverlust_db  # noqa: E402


def test_gesamtverlust_beispiel():
    # 5 km * 0,35 + 17,0 (1:32 Splitter) + 4 * 0,3 + 6 * 0,1 + 3,0 Reserve
    assert gesamtverlust_db(5.0, 32, 4, 6) == 23.55


def test_laengere_faser_mehr_verlust():
    assert gesamtverlust_db(10.0, 32, 4, 6) > gesamtverlust_db(2.0, 32, 4, 6)


def test_groesserer_splitter_mehr_verlust():
    assert gesamtverlust_db(2.0, 64, 4, 6) > gesamtverlust_db(2.0, 16, 4, 6)


def test_daten_pruefen_findet_fehler():
    zeilen = [
        {"haushalt_id": "Haus_01", "faser_laenge_km": "2.0"},
        {"haushalt_id": "Haus_01", "faser_laenge_km": "3.0"},  # doppelte ID
        {"haushalt_id": "Haus_02", "faser_laenge_km": ""},     # Wert fehlt
    ]
    gute_zeilen, fehler = daten_pruefen(zeilen)
    assert len(gute_zeilen) == 1
    assert len(fehler) == 2
