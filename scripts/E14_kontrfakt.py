"""E14: test kontrfaktyczny odpowiedzi (bez treningu, istniejące wagi). Czy sieć UŻYWA odpowiedzi lampy przy wyborze próby?
Para praw X, Y zgodnych z pokazanym przykładem e, które różnie odpowiadają na pytanie q. Sieć dostaje historię [przykład e, pytanie q, odpowiedź]
z odpowiedzią prawa X albo prawa Y i wybiera próbę (najwyższa własna szansa na TAK spośród swoich kandydatek, jak w ocenie).
Miara na parę: Δ = ½ [P(próba poprawna wg X | odp. X) − P(poprawna wg X | odp. Y)] + ½ [to samo dla Y]. Δ = 0: odpowiedź nic nie zmienia.
X: prawa warstwy (T0 = prawa z puli treningowej; T1, T3a, T4 = nowe), po 2 przykłady na prawo; Y: losowe prawo całej gramatyki zgodne z przykładem,
różniące się od X na co najmniej jednej trójce; q: losowa taka trójka. Przedział: bootstrap po parach.
  python scripts/E14_kontrfakt.py logs/E14/r2_A_N0_s0_b240k.pt …  → logs/E14/kontrfakt.json"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402
from src.sim.pracownia import TR, ind  # noqa: E402

E3, M = E14.E3, E14.M
WARSTWY = ("T0", "T1", "T3a", "T4")


def pary(rot=2, n=30, na_prawo=2, seed=5):
    """[(warstwa, X, Y, przykład, q, odp_X, odp_Y)] — ten sam zestaw dla wszystkich modeli."""
    P, rng = M.przestrzen(), np.random.default_rng(seed)
    h, _ = E14.pula_N(rot, 0, 0)
    lista = [x for x in E14.lista_testu(rot, h, n) if x[0] in WARSTWY]
    wszystkie = np.arange(len(P.z))
    out = []
    for k, X, nr in lista:
        for j in range(na_prawo):
            e = M.E.przyklad(P.prawo(X), rot * 1000 + nr, 0, j)
            zg = wszystkie[(P.z == 1) | P.linie(wszystkie, [ind(*e)])[:, 0]]
            lx = P.linie(np.array([X]), np.arange(len(TR)))[0]
            for _ in range(50):
                Y = int(rng.choice(zg))
                if Y == X:
                    continue
                rozne = np.flatnonzero(P.linie(np.array([Y]), np.arange(len(TR)))[0] != lx)
                if len(rozne):
                    q = int(rng.choice(rozne))
                    out.append((k, int(X), Y, e, TR[q], bool(lx[q]), not bool(lx[q])))
                    break
    return out


def pary_proby(rot=2, n=30, na_prawo=2, seed=6):
    """Kierunek 1: [(warstwa, X, Y, e1, próba t, lampa_X(t), e2)] — próba t daje TAK według X i NIE według Y (przy przykładzie e1);
    e2 = następny przykład zgodny z oboma prawami. Sieć widzi [e1, t, wynik, e2] z wynikiem prawdziwym dla X albo dla Y."""
    P, rng = M.przestrzen(), np.random.default_rng(seed)
    h, _ = E14.pula_N(rot, 0, 0)
    lista = [x for x in E14.lista_testu(rot, h, n) if x[0] in WARSTWY]
    wszystkie = np.arange(len(P.z))
    out = []
    for k, X, nr in lista:
        for j in range(na_prawo):
            e1 = M.E.przyklad(P.prawo(X), rot * 1000 + nr, 0, j)
            t = E3.B.wypelnienie(P.tab(X), int(P.z[X]), e1, rng)
            if t is None:
                continue
            zg = wszystkie[(P.z == 1) | P.linie(wszystkie, [ind(*e1)])[:, 0]]
            zg = zg[~P.lampa(zg, np.vstack([e1, t]))]  # Y: zgodne z przykładem, ale próba t wg nich = NIE
            for _ in range(30):
                if not len(zg):
                    break
                Y = int(rng.choice(zg))
                for a in range(20):
                    e2 = M.E.przyklad(P.prawo(X), rot * 1000 + nr, 1, 10 * j + a)
                    if P.z[Y] == 1 or P.linie(np.array([Y]), [ind(*e2)])[0, 0]:
                        out.append((k, int(X), Y, e1, t, e2))
                        break
                else:
                    continue
                break
    return out


def main_proby(pliki, rot=2):
    """Δ dla wyniku próby: o ile częściej następna próba pasuje do prawa zgodnego z pokazanym wynikiem (TAK = świat X, NIE = świat Y)."""
    dev = E14.urzadzenie()
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.4)
    P = M.przestrzen()
    pr = pary_proby(rot)
    print("par (wynik próby):", {k: sum(p[0] == k for p in pr) for k in WARSTWY}, flush=True)
    ok = lambda h, e, t: bool(P.prawo(h).plansze(np.vstack([e, t])[None])[0])
    wyn = {}
    for f in pliki:
        z = torch.load(f, weights_only=False)
        u = z["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(z["stan"])
        m = m.to(dev).eval()
        js = Path(f).with_suffix(".json")
        G = E14.Gracz(m, kawalek=32, seed=7, tryb=json.loads(js.read_text()).get("tryb", "stary") if js.exists() else "stary")
        hist = lambda wynik: [[Z.START] + Z.znaki("przyklad", e1) + Z.znaki("gotowe", t, wynik) + Z.znaki("przyklad", e2) for _, _, _, e1, t, e2 in pr]
        wx, wy = wybory(G, hist(True)), wybory(G, hist(False))
        d = [(k, 0.5 * ((ok(X, e2, a) - ok(X, e2, b)) + (ok(Y, e2, b) - ok(Y, e2, a)))) for (k, X, Y, _, _, e2), a, b in zip(pr, wx, wy)]
        r, rng = {}, np.random.default_rng(0)
        for k in WARSTWY + ("nowe",):
            v = np.array([x for kk, x in d if kk == k or (k == "nowe" and kk != "T0")])
            bs = [v[rng.integers(len(v), size=len(v))].mean() for _ in range(4000)]
            r[k] = dict(delta=float(v.mean()), przedzial95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], par=len(v))
        wyn[Path(f).stem] = r
        print(Path(f).stem, {k: (round(v["delta"], 3), [round(x, 3) for x in v["przedzial95"]]) for k, v in r.items()}, flush=True)
        (E14.OUT / "kontrfakt_proby.json").write_text(json.dumps(wyn, indent=1))


def wybory(G, hist):
    """Próba, którą sieć wybrałaby po tej historii (najwyższa własna szansa na TAK spośród kandydatek)."""
    G.ruchy(hist)
    return [kp[int(pp.argmax())].reshape(2, 3) for kp, pp in G.kand]


def main(pliki, rot=2):
    dev = E14.urzadzenie()
    if dev == "mps":
        torch.mps.set_per_process_memory_fraction(0.4)
    P = M.przestrzen()
    pr = pary(rot)
    print("par:", {k: sum(p[0] == k for p in pr) for k in WARSTWY}, flush=True)
    wyn = {}
    for f in pliki:
        z = torch.load(f, weights_only=False)
        u = z["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(z["stan"])
        m = m.to(dev).eval()
        js = Path(f).with_suffix(".json")
        tryb = json.loads(js.read_text()).get("tryb", "stary") if js.exists() else "stary"
        G = E14.Gracz(m, kawalek=32, seed=7, tryb=tryb)
        hx = [[Z.START] + Z.znaki("przyklad", e) + Z.znaki("pytanie", q, ax) for _, _, _, e, q, ax, _ in pr]
        hy = [[Z.START] + Z.znaki("przyklad", e) + Z.znaki("pytanie", q, ay) for _, _, _, e, q, _, ay in pr]
        wx, wy = wybory(G, hx), wybory(G, hy)
        ok = lambda h, e, t: bool(P.prawo(h).plansze(np.vstack([e, t])[None])[0])
        d, traf = [], []
        for (k, X, Y, e, q, _, _), tx, ty in zip(pr, wx, wy):
            dx = ok(X, e, tx) - ok(X, e, ty)
            dy = ok(Y, e, ty) - ok(Y, e, tx)
            d.append((k, 0.5 * (dx + dy)))
            traf.append((k, 0.5 * (ok(X, e, tx) + ok(Y, e, ty))))
        r, rng = {}, np.random.default_rng(0)
        for k in WARSTWY + ("nowe",):
            v = np.array([x for kk, x in d if kk == k or (k == "nowe" and kk != "T0")])
            t = np.array([x for kk, x in traf if kk == k or (k == "nowe" and kk != "T0")])
            bs = [v[rng.integers(len(v), size=len(v))].mean() for _ in range(4000)]
            r[k] = dict(delta=float(v.mean()), przedzial95=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], trafnosc_proby=float(t.mean()), par=len(v))
        wyn[Path(f).stem] = r
        print(Path(f).stem, {k: (round(v["delta"], 3), [round(x, 3) for x in v["przedzial95"]], round(v["trafnosc_proby"], 2)) for k, v in r.items()}, flush=True)
        (E14.OUT / "kontrfakt.json").write_text(json.dumps(wyn, indent=1))


if __name__ == "__main__":
    (main_proby if sys.argv[1] == "--proby" else main)([a for a in sys.argv[1:] if a != "--proby"])
