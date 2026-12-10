"""R4b: uczniowie z modelem językowym — testy z atrapą modelu (bez wywołań CLI)."""
import importlib.util
import json
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location("R4b_h", Path(__file__).resolve().parents[1] / "scripts" / "R4b_h.py")
Hm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Hm)
R4b = Hm.R4b
pytestmark = pytest.mark.skipif(not (R4b.R4.SRC / "wybor.json").exists(), reason="brak danych E9 (modele sprzed zmiany)")
MALE = dict(zrodlo="stroj", budzet=14, oceny=(0, 14), n_celow=2, ust=dict(prog=2))
Z = [dict(przyczyna="kamera", przes_mm=10, kierunek_rad=0.7), dict(przyczyna="naped", droga=0.95), dict(przyczyna="opoznienie", kroki=3)]
PRZEW = dict(znacznik_kontakt=True, znacznik_roznica_mm=0.0, pusty_czas_ms=0.0, pusty_roznica_mm=0.0, lekkie_skutek_proc=100.0, dlugie_skutek_proc=100.0)


@pytest.fixture
def atrapa(monkeypatch):
    """Atrapa modelu: dwie hipotezy; pyta, dopóki w historii są mniej niż dwa ruchy-pytania, potem wybiera naprawę kamery."""
    zap = []

    def pytaj(system, user, schema, model=None, effort=None):
        zap.append(user)
        if "hipotezy" not in schema["properties"]:
            o = dict(ruch="znacznik", znacznik_nr=0, kierunek_deg=0, uzasadnienie_ruchu="")
        else:
            hip = [dict(przyczyna="kamera", odmiana="10 mm", prawdopodobienstwo=0.6, uzasadnienie="", przewidywania=dict(PRZEW, znacznik_roznica_mm=10.0, znacznik_kontakt=False)),
                   dict(przyczyna="naped", odmiana="0,95", prawdopodobienstwo=0.4, uzasadnienie="", przewidywania=PRZEW)]
            pytac = "pytaj" in schema["properties"]["decyzja"]["enum"] and user.count("RUCH-PYTANIE") < 2
            o = dict(hipotezy=hip, decyzja="pytaj" if pytac else "napraw", naprawa="kamera")
            dozwolone = schema["properties"]["hipotezy"]["items"]["properties"]["przyczyna"]["enum"]
            if "kamera" not in dozwolone:  # dodatek z krótszą listą przyczyn: atrapa trzyma się schematu
                o.update(hipotezy=[dict(h, przyczyna=dozwolone[0]) for h in hip], naprawa=schema["properties"]["naprawa"]["enum"][-1])
            if "ruch" in schema["properties"]:
                o.update(ruch="pusty", znacznik_nr=1, kierunek_deg=0, uzasadnienie_ruchu="")
        return dict(klucz=str(len(zap)), odpowiedz=o, koszt_usd=0.01, opoznienie_s=0.0, tokeny_we=10, tokeny_wy=5, tokeny_myslenia=0, z_pamieci=False, model="atrapa", effort="-")

    monkeypatch.setattr(Hm, "pytaj", pytaj)
    return zap


@pytest.mark.parametrize("uczen", ["H", "H_BEZ_PYTAN", "H_BEZ_PO_SUKCESIE", "H_JEDEN"])
def test_zero_pamieci_w_zapytaniach(uczen, atrapa):
    """Zapytania epizodu nie zależą od epizodów wykonanych wcześniej: nie zawierają niczego spoza pliku przyczyn, kalibracji i własnej historii."""
    R4b.epizod(uczen, "KW", 90, Z[1], **MALE)
    sam = list(atrapa)
    for z in (Z[0], Z[2]):
        R4b.epizod(uczen, "KW", 90, z, **MALE)
    del atrapa[:]
    o = R4b.epizod(uczen, "KW", 90, Z[1], **MALE)
    assert atrapa == sam and len(sam) >= 1
    assert o["proby"] == sum(o["liczniki"][k] for k in ("pchniecia", "pytania", "sprawdzenia")) <= 14
    assert o["deklaracja_koncowa"] in R4b.U.LISTA and o["n_wywolan"] == len(sam) and abs(o["koszt_usd"] - 0.01 * len(sam)) < 1e-9
    if uczen == "H_BEZ_PYTAN":
        assert o["liczniki"]["pytania"] == 0
    if uczen == "H_BEZ_PO_SUKCESIE":
        assert o["liczniki"]["sprawdzenia"] == 0


def test_pomieszane_czyta_cudza_historie(atrapa):
    k = R4b.E9.BODIES["KW"]
    w = R4b.U.Ukryty(k, seed=1)
    obca = [[0, "CUDZY WPIS A"], [5, "CUDZY WPIS B"]]
    kal = R4b.kalibracja("KW")[0]
    h = Hm.H(w, R4b.Stos(None, k.sym), None, R4b.L.Biblioteka(w, None, k.sym, kal), kal, dict(body="KW"), obca=obca)
    h.t = 3
    h.pisz("WŁASNY WPIS")
    t = h.tekst()
    assert "CUDZY WPIS A" in t and "CUDZY WPIS B" not in t and "WŁASNY WPIS" not in t


def test_skrot_zapytan_staly():
    assert Hm.skrot_zapytan() == Hm.skrot_zapytan() and len(Hm.skrot_zapytan()) == 16


def test_dodatek_krotsza_lista(atrapa):
    """Przy krótszej liście przyczyn zapytanie pokazuje tylko ją, a schemat nie pozwala na inne przyczyny ani naprawy."""
    o = R4b.epizod("H", "KW", 90, dict(przyczyna="tarcie", mnoznik=2.0), **dict(MALE, ust=dict(prog=2, mozliwe="tarcie")))
    assert atrapa and all("możliwe są tylko tarcie" in z and '"naped"' not in z.split("KALIBRACJA")[0] for z in atrapa)
    assert o["deklaracja_koncowa"] == "tarcie" and Hm.schemat(mozliwe=("tarcie",))["properties"]["naprawa"]["enum"] == ["nic", "tarcie"]
