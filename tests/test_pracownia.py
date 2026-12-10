"""Testy gry „Pracownia” (etap 0): gramatyka, sędzia, generator, uczniowie."""
import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.sim import pracownia as G  # noqa: E402

spec = importlib.util.spec_from_file_location("PRAC_E0", ROOT / "scripts" / "PRAC_E0.py")
E0 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E0)
P = E0.przestrzen()


def test_literaly_rozne_i_niestale():
    assert G.K == 268 and len({t.tobytes() for t in G.LIT}) == G.K
    assert not G.LIT.all(1).any() and G.LIT.any(1).all()
    assert {m["rodzina"] for m in G.META} == set(G.RODZINY)


def test_sedzia_na_recznych_planszach():
    stale_kolor = next(i for i, m in enumerate(G.META) if (m["rodzina"], m["atrybut"], m["neg"]) == ("STALE", "kolor", False))
    cz, zi = G.kod(0, 0, 0), G.kod(1, 2, 1)
    B = np.array([[[cz, G.kod(0, 1, 1), G.kod(0, 2, 0)], [zi, zi, G.kod(1, 0, 0)], [cz, cz, cz]], [[cz, zi, cz], [zi, zi, zi], [cz, cz, cz]]])
    assert G.Prawo.z_formuly(0, stale_kolor).plansze(B).tolist() == [True, False]  # każdy wiersz jednego koloru
    assert G.Prawo.z_formuly(1, stale_kolor).plansze(B).tolist() == [False, False]
    assert G.Prawo.z_formuly(1, stale_kolor).plansze(B.transpose(0, 2, 1)).tolist() == [True, False]


def test_runda_spelnia_warunki_generatora_i_przestrzen_zgadza_sie_z_sedzia():
    rng = np.random.default_rng(0)
    for h in rng.choice(np.flatnonzero(P.gra), 25, replace=False):
        prawo, r = P.prawo(h), None
        r = G.runda(prawo, rng)
        p = G.poprawne(prawo, r["przyklady"], r["zapas"])
        assert 1 <= p.sum() <= G.MAKS_POPRAWNYCH and len(np.unique(r["zapas"][G.PERM][p], axis=0)) >= G.MIN_ROZNYCH
        F, Q = P.macierze(np.array([h]), r)
        assert (F[0] == p).all() and (Q[0] == prawo.rzedy(r["zapas"][G.PERM])).all()


def test_g_plus_plansze_losowe_spelniaja_prawo():
    rng = np.random.default_rng(1)
    for q in G.G_PLUS:
        assert q.plansze(np.array([q.plansza_losowa(rng) for _ in range(20)])).all()
        assert not q.plansze(rng.integers(G.N, size=(200, 3, 3))).all()


def test_losowy_ponizej_progu():
    assert E0.kryterium_losowego(G.MAKS_POPRAWNYCH / len(G.PERM)) < 1e-4 < E0.kryterium_losowego(8 / len(G.PERM))
    assert abs(E0.kryterium_losowego(1.0) - 1) < 1e-12 and E0.kryterium_losowego(0.0) == 0


def test_sesja_te_same_plansze_dla_roznych_uczniow_i_cenzurowanie():
    h = int(np.flatnonzero(P.gra & (P.g == 1) & (P.z == 1))[0])
    a = E0.sesja(E0.Bayes(tryb="eig"), [P.prawo(h)], 5)[0]
    b = E0.sesja(E0.Bayes(tryb="eig"), [P.prawo(h)], 5)[0]
    assert a == b and a["proby_do_kryterium"] is not None and a["pole"] == (E0.BUDZET - a["proby_do_kryterium"] + 1) / E0.BUDZET
    los = E0.sesja(E0.Losowy(np.random.default_rng(0)), [P.prawo(h)], 5)[0]
    assert los["proby_do_kryterium"] is None and los["pole"] == 0.0 and los["prob_gotowe"] == E0.BUDZET


def test_uczen_po_zmianie_prawa_zaczyna_od_nowa():
    gra = np.flatnonzero(P.gra & (P.g == 1))
    u = E0.Bayes(tryb="eig", zmiana="sprzecznosc")
    w = E0.sesja(u, [P.prawo(gra[0]), P.prawo(gra[-1])], 3)
    assert w[0]["proby_do_kryterium"] is not None and w[1]["proby_do_kryterium"] is not None and u.od_nowa >= 1


def test_podzial_i_indeks_pokrycia():
    e = G.podzial(P, rot=0)
    assert set(e) == set(np.flatnonzero(P.gra).tolist()) and {"trening", "T1", "T2", "T3a", "T4", "wal_T4"} <= set(e.values())
    for h, w in list(e.items())[:3000]:
        rodz = {G.META[x]["rodzina"] for x in (P.i[h], P.j[h]) if x >= 0}
        assert (G.RODZINY[0] in rodz) == (w == "T4")
    ip = G.indeks_pokrycia(P, e)
    assert all(ip[h] >= 1 for h, w in e.items() if w == "trening") and all(ip[h] == 0 for h, w in e.items() if w == "T4")
