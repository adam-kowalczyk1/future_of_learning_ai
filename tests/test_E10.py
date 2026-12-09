"""Testy pętli rund E10 (krótkie biegi na własnym, małym uczniu E9)."""
import importlib.util
import json

import numpy as np
import pytest

spec = importlib.util.spec_from_file_location("E10", "scripts/E10.py")
E10 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E10)
E9 = E10.E9


def test_omylny_sedzia_uznaje_28_procent_porazek_najblizszych_celu_a_losowy_tyle_samo_innych():
    suk = np.array([True] * 5 + [False] * 25)
    blad = np.arange(30.0)
    c = E10.omylny(suk, blad, 0.28)
    assert c[:5].all() and c.sum() == 5 + 7 and c[5:12].all() and not c[12:].any()  # 7 = 28% z 25, najmniejsze błędy
    los = E10.omylny(suk, blad, 0.28, np.random.default_rng(0))
    assert los[:5].all() and los.sum() == 12 and not (los == c).all()


def test_zbiory_celow_sa_rozlaczne():
    z = [E10.cele(3, n, b) for n, b in ((100, 21_000), (50, 31_000), (150, 41_000))]
    klucze = [{tuple(np.round(np.r_[a, b], 9)) for a, b in zb} for zb in z]
    assert len(klucze[0]) == 100 and not (klucze[0] & klucze[1]) and not (klucze[0] & klucze[2]) and not (klucze[1] & klucze[2])


def test_przyklady_A_biora_wszystko_ze_zmierzonym_skutkiem_a_B_tylko_sukcesy_z_celem_jako_skutkiem():
    st, po, cel = np.array([0.0, -0.2, 0.0]), np.array([0.03, -0.2, 0.1]), np.array([0.05, -0.2, 0.0])
    pch = [np.r_[st, 0.0, 0.0, 0.04, po]]
    proby = [dict(cel=cel, pch=pch, sukces=True), dict(cel=cel, pch=pch, sukces=False)]
    XA, YA = E10.przyklady(proby, None, 4, False)
    XB, YB = E10.przyklady(proby, np.array([True, False]), 4, True)
    assert XA.shape == (2, 8) and XB.shape == (1, 8)
    assert np.allclose(YA[0], E9.skutek(st, po, 0.0, 4)) and np.allclose(YB[0], E9.skutek(st, cel, 0.0, 4))


def test_rozrzut_kata():
    assert E10.rozrzut_kata(np.full(50, 1.0)) < 1e-9
    assert E10.rozrzut_kata(np.linspace(-np.pi, np.pi, 400, endpoint=False)) > 0.99


@pytest.fixture(scope="module")
def maly_uczen(tmp_path_factory):
    """Mały uczeń E9 (50 pchnięć, stan zapisany po 25) jako runda 0."""
    d = tmp_path_factory.mktemp("e9")
    stary, E9.OUT = E9.OUT, d
    E9.bieg("L", "KW", 0, True, n_push=50, co_ile=25, n_celow=2, zapisz_po=(25,))
    E9.OUT = stary
    return d


@pytest.mark.parametrize("wariant", E10.WARIANTY)
def test_krotki_bieg_kazdego_wariantu_zapisuje_rundy_miary_i_archiwum(wariant, maly_uczen, tmp_path, monkeypatch):
    for k, v in dict(SRC=maly_uczen, OUT=tmp_path, T0=25, N_WAL=4, N_TEST=3, N_LATWE=2, N_KAND_LATWE=4, PROB_TEST=2).items():
        monkeypatch.setattr(E10, k, v)
    o = E10.bieg(wariant, "KW", 0, "E9", "L", rundy=2, n_runda=30)
    r = o["rundy"]
    assert [x["runda"] for x in r] == [0, 1, 2] and r[0]["pula"] == 25
    for x in r:
        assert 0 <= x["sukces"] <= x["co_najmniej_raz_na_5"] <= 1 and x["blad_mm"] >= 0 and "walidacja" in x and "odleglosc_wag" in x
    if not o["zatrzymana"]:
        assert all(k in r[2] for k in ("pokrycie", "rozrzut_phi", "dodane", "przyjeta", "alarmy", "czas_symulacji_s"))
    if wariant in ("A", "D", "NEG", "LOS") and not o["zatrzymana"]:
        assert r[2]["pula"] == 25 + r[1]["dodane"] + r[2]["dodane"] and r[1]["dodane"] > 15  # dane się dokłada, nie zastępuje
    if wariant in ("C", "CLOS"):
        assert r[1]["falszywe_sukcesy"] is not None
    assert all((tmp_path / f"E10_KW_{wariant}_s0_r{i}.pt").exists() for i in (0, 1))
    assert json.loads((tmp_path / f"E10_KW_{wariant}_s0.json").read_text())["koszt_z_gory"] == dict(proby_e9=25, proby_petli=60)
    if not r[1]["przyjeta"]:  # odrzucona wersja nie zmienia wyniku pętli
        assert r[1]["sukces"] == r[0]["sukces"]


def test_klasyka_bez_uczenia_na_celach_testowych(tmp_path, monkeypatch):
    for k, v in dict(OUT=tmp_path, N_TEST=3, PROB_TEST=2).items():
        monkeypatch.setattr(E10, k, v)
    o = E10.klasyka("KW", 0, 500.0)
    assert 0 <= o["sukces"] <= o["co_najmniej_raz_na_5"] <= 1 and (tmp_path / "E10_KW_HEUR_s0.json").exists()


def test_analiza_na_sztucznych_wynikach_petla_zamykajaca_luke_przez_dwie_rundy_daje_potwierdzenie(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("E10_analyze", "scripts/E10_analyze.py")
    an = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(an)
    monkeypatch.setattr(an, "D", tmp_path)
    rng = np.random.default_rng(0)
    (tmp_path / "progi.json").write_text(json.dumps(dict(sufit_uczen="LP", alarmy=dict(KW=dict(pokrycie=0.03), PR=dict(pokrycie=0.03)))))
    # sufit 0,8, runda 0 0,5: luka 0,3; A zamyka 50% w rundzie 1 i 33% w rundzie 2, potem staje
    krzywe = dict(A=[0.5, 0.65, 0.75, 0.76], B=[0.5, 0.55, 0.6, 0.6], C=[0.5, 0.5, 0.5, 0.45], CLOS=[0.5, 0.52, 0.55, 0.55], D=[0.5, 0.6, 0.62, 0.63], NEG=[0.5] * 4, LOS=[0.5, 0.58, 0.6, 0.62])
    for b in an.BODIES:
        for s in range(12):
            for v, k in krzywe.items():
                rundy = [dict(runda=r, przyjeta=True, sukces=x + rng.normal(0, 0.01), pokrycie=0.25, latwe=1.0, rozrzut_phi=0.9, alarmy=[], kandydat=dict(sukces=x)) for r, x in enumerate(k)]
                (tmp_path / f"main_{b}_{v}_s{s}.json").write_text(json.dumps(dict(uczen0="LP", rundy=rundy, zatrzymana=None)))
            (tmp_path / f"main_{b}_HEUR_s{s}.json").write_text(json.dumps(dict(sukces=0.4)))
            (tmp_path / f"main_{b}_SUFIT-LP_s{s}.json").write_text(json.dumps(dict(sukces=0.8)))
    an.analiza("main")
    o = json.loads((tmp_path / "analysis_main.json").read_text())
    assert o["werdykt"] == "POTWIERDZONE" and o["KW"]["petla_staje_po_rundzie"] == 2 and o["KW"]["petla_staje_po_rundzie_2pkt"] == 2 and o["KW"]["testy"]["A3 − B3"]["spelnione"]
    assert abs(o["KW"]["odsetek_luki_na_runde"][0] - 0.5) < 0.05 and abs(o["KW"]["luka"] - 0.3) < 0.02
    assert o["KW"]["testy"]["B3 − C3"]["spelnione"] and not o["KW"]["testy"]["NEG3 − NEG0 (ma nie być zysku)"]["spelnione"]
    # ta sama pętla przy sufitowi tuż nad rundą 0: luka za mała, kryteria rund niespełnione
    for b in an.BODIES:
        for s in range(12):
            (tmp_path / f"main_{b}_SUFIT-LP_s{s}.json").write_text(json.dumps(dict(sukces=0.51)))
    an.analiza("main")
    o = json.loads((tmp_path / "analysis_main.json").read_text())
    assert o["KW"]["luka_za_mala"] and o["werdykt"] != "POTWIERDZONE"


def test_progi_alarmow_z_pilota_to_dwa_rozrzuty_wariantu_D_a_sufit_to_najlepszy_uczen(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("E10_analyze", "scripts/E10_analyze.py")
    an = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(an)
    monkeypatch.setattr(an, "D", tmp_path)
    for b in an.BODIES:
        for i, s in enumerate(an.S_D):
            rundy = [dict(runda=r, pokrycie=0.2 + 0.01 * (i % 2), rozrzut_phi=0.9) for r in range(4)]
            (tmp_path / f"pilot_{b}_D_s{s}.json").write_text(json.dumps(dict(rundy=rundy)))
        for s in (100, 101):
            for u, x in zip(an.UCZ9, (0.8, 0.7, 0.85, 0.75)):
                (tmp_path / f"pilot_{b}_SUFIT-{u}_s{s}.json").write_text(json.dumps(dict(sukces=x)))
    pr = an.progi_z_pilota()
    sd = np.std([0.2, 0.21] * 4, ddof=1)
    assert pr["sufit_uczen"] == "D" and abs(pr["alarmy"]["KW"]["pokrycie"] - 2 * sd) < 1e-9 and pr["alarmy"]["PR"]["rozrzut_phi"] < 1e-9


def test_alarm_pokrycia_korzysta_z_progu_z_pliku(tmp_path, monkeypatch):
    monkeypatch.setattr(E10, "OUT", tmp_path)
    assert E10.progi_alarmow("KW") == {}
    (tmp_path / "progi.json").write_text(json.dumps(dict(alarmy=dict(KW=dict(pokrycie=0.02)))))
    assert E10.progi_alarmow("KW") == dict(pokrycie=0.02)


def test_runda0_pilota_i_sufit_powstaja_w_katalogu_E10_i_petla_z_nich_rusza(tmp_path, monkeypatch):
    src = tmp_path / "e9"
    src.mkdir()
    (src / "wybor.json").write_text(json.dumps(dict(KW=dict(lr=1e-3, kroki=20, k_obr=500.0))))
    for k, v in dict(SRC=src, OUT=tmp_path, T0=25, N_WAL=3, N_TEST=3, N_LATWE=2, N_KAND_LATWE=3, PROB_TEST=2).items():
        monkeypatch.setattr(E10, k, v)
    E10.uczen_e9("L", "KW", 0, 50, "r0", 25, (25,))
    assert (tmp_path / "r0_KW_lata1_L_s0_t25.pt").exists() and E9.OUT != tmp_path  # katalog E9 przywrócony
    o = E10.bieg("A", "KW", 0, "r0", "L", rundy=1, n_runda=20)
    assert o["rundy"][0]["pula"] == 25 and o["lr"] == 1e-3 and o["kroki"] == 20
    s = E10.sufit("L", "KW", 0, n_push=50)
    assert s["n_push"] == 50 and 0 <= s["sukces"] <= 1 and (tmp_path / "E10_KW_SUFIT-L_s0.json").exists()
