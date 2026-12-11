"""Testy etapu 1 Pracowni: hipotezy modelu, piaskownica wyrażeń, nauczyciel, uczniowie z podstawionym modelem (bez wywołań sieciowych)."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
pytestmark = pytest.mark.skipif(not (ROOT / "logs" / "PRAC" / "przestrzen_b12.npz").exists(), reason="brak policzonej przestrzeni praw")


@pytest.fixture(scope="module")
def M():
    spec = importlib.util.spec_from_file_location("PRAC_E1", ROOT / "scripts" / "PRAC_E1.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.przestrzen()
    return m


def jako_odpowiedz(M, P, h):
    """Prawo h z przestrzeni zapisane tak, jak podałby je model."""
    lit = lambda l: dict(nie=bool(M.META[l]["neg"]), warunek=M.nazwa_literalu(l).removeprefix("NIE ")) if l >= 0 else dict(nie=False, warunek="-")
    i, j, k, f = int(P.i[h]), int(P.j[h]), int(P.k[h]), int(P.f[h])
    forma, (a, b, c) = {0: ("a", (i, -1, -1)), 1: ("a I b", (i, j, -1)), 2: ("a LUB b", (i, j, -1)), 3: ("a I b I c", (i, j, k)), 4: ("a LUB b LUB c", (i, j, k)), 5: ("(a I b) LUB c", (i, j, k)),
                         6: ("(a I b) LUB c", (i, k, j)), 7: ("(a I b) LUB c", (j, k, i)), 8: ("(a LUB b) I c", (i, j, k)), 9: ("(a LUB b) I c", (i, k, j)), 10: ("(a LUB b) I c", (j, k, i))}[f]
    return dict(zakres=M.ZAKRESY[int(P.z[h])], forma=forma, a=lit(a), b=lit(b), c=lit(c), python="")


def test_hipoteza_z_gramatyki_ma_te_sama_tablice(M):
    P, rng = M.przestrzen(), np.random.default_rng(0)
    for h in rng.integers(len(P.z), size=60):
        hip = M.hipoteza(jako_odpowiedz(M, P, int(h)))
        assert hip.z == P.z[h] and (hip.tab == P.tab(int(h))).all()
    with pytest.raises(ValueError):
        M.hipoteza(dict(zakres="wiersz", forma="a", a=dict(nie=False, warunek="STALE(masa)"), b=None, c=None, python=""))


def test_piaskownica_wyrazen(M):
    h = M.HipPython("all(p[2][k][0] == p[0][k][0] and p[1][k][0] != p[0][k][0] for k in range(3))")
    rng = np.random.default_rng(1)
    pl = rng.integers(M.N, size=(300, 3, 3))
    assert (h.plansze(pl) == M.B.G_PLUS_B[0].plansze(pl)).all()
    for zle in ("__import__('os').system('true')", "p.__class__", "open('x')", "(lambda: 1)()", "[x for x in range(10**9)]", "p[0][0][0].upper()", ""):
        with pytest.raises((ValueError, SyntaxError)):
            M.HipPython(zle)


def test_nauczyciel_i_tokeny(M):
    P, rng = M.przestrzen(), np.random.default_rng(2)
    T = M.macierz_tokenow(P)
    for h in rng.integers(len(P.z), size=40):
        prawo = P.prawo(int(h))
        tok = M.tokeny_prawa(prawo)
        assert tok[0] == M.ZAKRESY[prawo.z] and sorted(tok) == sorted(np.array(M.TOKENY)[T[h]].tolist())
    prawo = P.prawo(int(np.flatnonzero(P.g == 2)[5]))
    slowa = [M.Nauczyciel("slownik", 7).wiadomosc(0, r, prawo, P)[1] for r in range(3)]
    al = M.Nauczyciel("alias", 7)
    assert slowa == M.tokeny_prawa(prawo)[:3] and [al.wiadomosc(0, r, prawo, P)[1] for r in range(3)] == [al.alias[t] for t in slowa]
    assert M.Nauczyciel("alias", 8).alias != al.alias and M.Nauczyciel("brak", 7).wiadomosc(0, 0, prawo, P) is None
    typ, pl, txt = M.Nauczyciel("pokaz", 7).wiadomosc(0, 0, prawo, P)
    assert prawo.plansze(pl[None])[0] and M.Nauczyciel("pokaz", 7).wiadomosc(0, 1, prawo, P) is None
    bez = M.Nauczyciel("slownik", 7, ukryty="kolor")._tokeny(prawo)
    assert "kolor" not in bez and not set(bez) & set(M.ATR["kolor"])
    assert M.tokeny_prawa(M.B.G_PLUS_B[0]) == ["plansza", "kolor"]


def test_uczen_z_eliminacja_i_goly_na_podstawionym_modelu(M, monkeypatch):
    P = M.przestrzen()
    h = int(np.flatnonzero((P.g == 1) & (P.z == 0))[0])
    prawo, b = P.prawo(h), int(np.flatnonzero((P.g == 1) & (P.z == 0))[3])
    zla = dict(zakres="wiersz", forma="a", a=dict(nie=False, warunek="ROZNE(kolor)"), b=dict(nie=False, warunek="-"), c=dict(nie=False, warunek="-"), python="")
    smiec = dict(zla, a=dict(nie=False, warunek="cokolwiek"))
    wolania = []

    def udawany(system, user, schema, model=None, effort=None):
        wolania.append(user)
        if schema is M.S_ELIM:
            odp = dict(hipotezy=[smiec, zla, jako_odpowiedz(M, P, h if "Runda 4" not in user.split("Już odrzucone")[0][-400:] or len(wolania) < 2 else b), jako_odpowiedz(M, P, b)])
        else:
            odp = dict(hipoteza="?", ruch="proba", klocki=[M.NAZWY[0]] * 6, przewidywanie="TAK", pewnosc=0.5)
        return dict(klucz=str(len(wolania)), odpowiedz=odp, koszt_usd=0.001, tokeny_we=10, tokeny_wy=5, opoznienie_s=0.1, z_pamieci=False)

    monkeypatch.setattr(M, "pytaj", udawany)
    u = M.LlmElim(rng=np.random.default_rng(3), tau=0.5)
    w = M.sesja(u, [prawo, P.prawo(b)], 11, M.Nauczyciel("slownik", 11), P)
    assert w[0]["proby_do_kryterium"] is not None and w[0]["proby_do_kryterium"] <= 8 and w[0]["usd"] > 0 and u.nieczytelne >= 0
    assert w[0]["ruchy"][0]["hipotezy"] and "Nauczyciel mówi" in wolania[0] and w[0]["ruchy"][0]["wiadomosc"]
    assert w[1]["proby_do_kryterium"] is not None
    g = M.sesja(M.LlmGoly(), [prawo], 12, M.Nauczyciel("brak", 12), P, budzet=4)
    assert g[0]["niewazne"] == 4 and g[0]["proby_do_kryterium"] is None and g[0]["ruchy"][0]["hipoteza"] == "?"


def test_bayes_slucha_slownika_i_nie_gubi_prawa(M):
    P = M.przestrzen()
    h = int(np.flatnonzero((P.g == 2) & (P.z == 0))[11])
    prawo = P.prawo(h)
    for kanal in ("slownik", "alias", "pokaz", "przemieszane"):
        u = M.ZnawcaK(tryb="eig", tau=0.34, eps=0.05, rng=np.random.default_rng(4))
        w0 = u.w[h] / u.w.sum()
        naucz = M.Nauczyciel(kanal, 5)
        e = M.E.przyklad(prawo, 5, 0, 0)
        u.wiadomosc(*naucz.wiadomosc(0, 0, prawo, P))
        u.akcja(e)
        assert h in u.zyw
        if kanal == "slownik":
            assert u.w[h] / u.w.sum() > w0


def test_przyklad_w_opisie_nie_zdradza_praw_spoza_gramatyki(M):
    """Przykład wyrażenia w opisie dla modelu nie może wynikać z żadnego prawa G⁺ ani być z nim zgodny częściej niż na losowych planszach + 0,2."""
    assert M.PRZYKLAD_PY in M.ROLA_ELIM and "p[2][k]" not in M.WSTEP + M.ROLA_ELIM + M.ROLA_GOLY
    h, rng = M.HipPython(M.PRZYKLAD_PY), np.random.default_rng(5)
    pl = rng.integers(M.N, size=(400000, 3, 3))
    baza = h.plansze(pl[:20000]).mean()
    for prawo in M.B.G_PLUS_B:
        ok = pl[prawo.plansze(pl)]
        assert len(ok) > 50 and abs(h.plansze(ok[:3000]).mean() - baza) < 0.2, (prawo.opis, len(ok))


def test_uklad_warstwowy_kazda_warstwa_rozni_sie_od_treningu_jedna_rzecza(M):
    P = M.przestrzen()
    fam = np.array([M.RODZINY.index(m["rodzina"]) for m in M.META] + [-1])
    for seed in (0, 3, 6):  # trzy różne rodziny odłożone
        rot = seed % 7
        et, ip, il = M.warstwy(rot)
        u = M.uklad_warstwy(seed)
        assert [w for w, _, _ in u] == list(M.WARSTWY) + ["G+"]
        rodz = lambda h: {int(fam[x]) for x in (P.i[h], P.j[h], P.k[h]) if x >= 0}
        d = {w: a for w, a, _ in u}
        odl = {rot, (rot + 1) % 7}  # rodzina testowa i walidacyjna
        for w, a, b in u:
            assert et[b] == 0 and P.g[b] <= 2 and not rodz(b) & odl  # prawo B zawsze z treningu
        assert et[d["T0"]] == 0 and ip[d["T0"]] > 0
        assert ip[d["T1"]] == 0 and il[d["T1"]] == 0 and P.g[d["T1"]] <= 2          # nowa wartość: literał nieznany z treningu
        assert ip[d["T2"]] == 0 and il[d["T2"]] > 0 and P.g[d["T2"]] <= 2           # nowa trójka, ale każdy literał znany
        assert ip[d["T3a"]] > 0 and P.g[d["T3a"]] == 2                               # znane części, nowe złożenie
        assert ip[d["T3b"]] > 0 and P.g[d["T3b"]] == 3                               # znane części, głębiej niż trening
        assert rot in rodz(d["T4"]) and P.g[d["T4"]] <= 2                            # odłożona rodzina, głębokość jak w treningu
    assert M.uklad_warstwy(5) == M.uklad_warstwy(5)


def test_hipoteza_psujaca_sie_w_trakcie_odpada(M):
    h = M.HipPython("p[0][0][0] == p[1][0][0] or r > 1")  # na planszy z samych zer pierwszy człon jest prawdziwy, więc błąd wychodzi dopiero później
    u = M.LlmElim(rng=np.random.default_rng(0))
    B = np.array([[0, 1, 2], [20, 21, 22], [5, 6, 7]])
    assert not u._zgodna(h, ("gotowe", B, False)) and not u._zgodna(h, ("gotowe", B, True)) and h.zepsuta
    with pytest.raises(NameError):
        M.HipPython("r > 1")


ZAPIS_GPLUS = dict(LUSTRO_KOL="all(p[2][k][{a}] == p[0][k][{a}] and p[1][k][{a}] != p[0][k][{a}] for k in range(3))", SASIEDNIE="all(p[w][k][{a}] == p[w-1][(k-{d})%3][{a}] for w in range(1,3) for k in range(3))")


def zapis(prawo):
    return ZAPIS_GPLUS[prawo.rodzaj].format(a=prawo.a, d=prawo.d)


def test_pytanie_przy_prawie_spoza_gramatyki_cos_mowi(M):
    """Dla każdego prawa G⁺ i każdego przykładu są pytania z odpowiedzią TAK i z odpowiedzią NIE, odpowiedź zgadza się z definicją, a każde dwa prawa da się rozróżnić pytaniem."""
    B, rng = M.B, np.random.default_rng(1)
    q = B.TR[B.QTR]
    for _ in range(25):
        e = rng.integers(24, size=3)
        odp = [p.rzedy(q, e) for p in B.G_PLUS_B]
        for p, o in zip(B.G_PLUS_B, odp):
            assert 0.003 < o.mean() < 0.9, (p.opis, o.mean())
    rozne = np.zeros((6, 6), bool)
    for _ in range(25):
        e = rng.integers(24, size=3)
        odp = [p.rzedy(q, e) for p in B.G_PLUS_B]
        rozne |= np.array([[(a != b).any() for a in odp] for b in odp])
    assert (rozne | np.eye(6, dtype=bool)).all()
    w3 = np.array([[a, b, c] for a in range(24) for b in range(24) for c in range(24)])
    for p in B.G_PLUS_B:  # definicja: istnieje wiersz 3, z którym plansza spełnia prawo
        e = rng.integers(24, size=3)
        o = p.rzedy(q, e)
        for i in [*np.flatnonzero(o)[:3], *np.flatnonzero(~o)[:3]]:
            pl = np.stack([np.broadcast_to(e, w3.shape), np.broadcast_to(q[i], w3.shape), w3], 1)
            assert p.plansze(pl).any() == o[i]


def test_kod_umie_zagrac_kazde_trafnie_zaproponowane_prawo_spoza_gramatyki(M, monkeypatch):
    """Model, który od razu podaje prawdziwe prawo G⁺ (jako wyrażenie Pythona), musi wygrać w 3 ruchach; prawda nigdy nie odpada po pytaniach."""
    B, P = M.B, M.przestrzen()
    for j, prawo in enumerate(B.G_PLUS_B):
        h, rng = M.HipPython(zapis(prawo)), np.random.default_rng(j)
        for _ in range(12):
            e = prawo.przyklad(rng)
            x = h.wypelnij(e, rng)
            assert x is not None and prawo.plansze(np.vstack([e, x])[None])[0] and len(set(x.ravel().tolist())) == 6, prawo.opis
            t = rng.permutation(24)[:3]
            assert h.w_wierszu_2(e, t) == bool(prawo.rzedy(t[None], e)[0])
        pusty = dict(nie=False, warunek="-")
        odp = dict(hipotezy=[dict(zakres="plansza", forma="python", a=pusty, b=pusty, c=pusty, python=zapis(prawo))])
        monkeypatch.setattr(M, "pytaj", lambda *a, **k: dict(klucz="x", odpowiedz=odp, koszt_usd=0.0, tokeny_we=1, tokeny_wy=1, opoznienie_s=0.0, z_pamieci=False))
        u = M.LlmElim(rng=np.random.default_rng(j), tau=1.0, slepy="pytanie")
        w = M.sesja(u, [prawo], 50 + j, M.Nauczyciel("brak", 50 + j), P)[0]
        assert w["proby_do_kryterium"] == 3, (prawo.opis, w["proby_do_kryterium"])
        zly = dict(hipotezy=[dict(odp["hipotezy"][0], python="p[0][0][0] != p[0][0][0]")])
        kolej = iter([zly, zly, odp, odp])  # pierwsze dwa wywołania (oba w ruchu 1) dają tylko hipotezę nie do zagrania: odpada, uczeń pyta, potem dostaje prawdę
        monkeypatch.setattr(M, "pytaj", lambda *a, **k: dict(klucz="x", odpowiedz=next(kolej), koszt_usd=0.0, tokeny_we=1, tokeny_wy=1, opoznienie_s=0.0, z_pamieci=False))
        u = M.LlmElim(rng=np.random.default_rng(j), tau=1.0, slepy="pytanie")
        w = M.sesja(u, [prawo], 70 + j, M.Nauczyciel("brak", 70 + j), P, budzet=6)[0]
        assert w["ruchy"][0]["rodzaj"] == "pytanie" and w["proby_do_kryterium"] is not None and w["proby_do_kryterium"] <= 5
