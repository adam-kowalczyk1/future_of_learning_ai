"""E17-4, EKSPLORACYJNIE (PREREG Iteracja 115, dopisek 4): testy falsyfikujące kontekst ODKRYTY. PR, zestaw A, wagi zamrożone, k = 5.
  python scripts/E17_4_falsyfikacja.py bieg [--pilot] [-P 5] | analiza [--pilot]"""
import json
import os
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
import E17_4_odkryty as O  # noqa: E402

E9, K, SWIATY = T.E9, 5, (0, 14)
N_SYT = 100


def dryf(X, Y):
    """Przesunięcie klocka wzdłuż osi x stołu minus zadana długość pchnięcia w tym kierunku [w 5 cm]; bez żadnego modelu."""
    c, n = X[..., 2], X[..., 3]
    return (Y[..., 0] * c - Y[..., 1] * n - X[..., 7] * 0.09 * c) / 0.05


def reszta_x(mix, X, Y):
    return T.reszty_stol(mix, X, Y)[..., 0]


def skala_c(f, X, Y, c):
    """Liniowe przeliczenie średniej cechy z 5 kolejnych pchnięć dzieciństwa na własne c robota (bez etykiet świata)."""
    w = np.convolve(f(X, Y), np.ones(K) / K, "valid")
    cs = np.convolve(c, np.ones(K) / K, "valid")
    a, b = np.polyfit(w, cs, 1)
    return lambda HX, HY: np.clip(a * f(HX, HY).mean(1) + b, -1, 1)


def jednostka(a):
    seed, kat = a
    torch.set_num_threads(1)
    f = Path(kat) / "falsyfikacja" / f"PR_s{seed}.json"
    if f.exists():
        return f.name
    t0, kat = time.time(), Path(kat)
    W = lambda nm, p: (lambda M: (M.wczytaj(torch.load(p)), M)[1])(T.Kon(seed, 1e-3, nm))
    mix, ora, odk = W("MIX", kat / "wagi" / f"A_PR_s{seed}_MIX.pt"), W("ORACLE", kat / "wagi" / f"A_PR_s{seed}_ORACLE.pt"), W("ORACLE", kat / "odkryty" / f"A_PR_s{seed}.pt")
    X, Y, C, _ = T.strumien("PR", seed, "A")
    c_dz = O.wygladz(O.wiar(odk, X, Y)) @ O.SI  # własna ocena kontekstu w dzieciństwie
    D = {d: T.ocenowe("PR", seed, d) for d in SWIATY}
    oc = T.Oceniacz(dict(MIX=mix, ORACLE=ora, ODK=odk), D, "A", seed)
    rng = np.random.default_rng([seed, 210])
    kont = lambda HX, HY: O.filtr(O.wiar(odk, HX, HY)) @ O.SI
    cw = {d: kont(D[d]["SX"][:, :K], D[d]["SY"][:, :K]) for d in SWIATY}
    st = {"prosta": skala_c(lambda x, y: reszta_x(mix, x, y), X, Y, c_dz), "dryf": skala_c(dryf, X, Y, c_dz)}
    Z = lambda c: T.T32(np.asarray(c, float))[None, :, None].expand(T.E_, -1, 1)
    r = dict(seed=seed, blad={}, szum={}, decyzje={}, zadanie={})
    for d in SWIATY:
        inny, zle = SWIATY[1 - SWIATY.index(d)], np.where(rng.random(T.N_SESJI) < 0.5, cw[0][rng.permutation(T.N_SESJI)], cw[14][rng.permutation(T.N_SESJI)])
        H = (D[d]["SX"][:, :K], D[d]["SY"][:, :K])
        B = lambda M, z: oc.blad(M, d, *H, z=z)
        r["blad"][str(d)] = dict(MIX=B("MIX", None), ORACLE=B("ORACLE", "licz"), wlasciwy=B("ODK", Z(cw[d])), pomieszany=B("ODK", Z(zle)), podmieniony=B("ODK", Z(cw[inny])), usuniety=B("ODK", Z(np.zeros(T.N_SESJI))),
                                 **{nm: B("ODK", Z(s(*H))) for nm, s in st.items()})
        for m in (2, 3):  # sesje z większym szumem obserwacji
            w, k = T.swiat("PR", d, 50_000 + 100 * seed + 10 * m + d)
            w.sigma = w.sigma * m
            g = np.random.default_rng([seed, 211, m, d])
            S = [T.sesja(w, k, g, K)[:2] for _ in range(T.N_SESJI)]
            r["szum"][f"{m}|{d}"] = B("ODK", Z(kont(np.array([s[0] for s in S]), np.array([s[1] for s in S]))))
    for d in SWIATY:  # jedna decyzja z tego samego stanu, wykonana naprawdę
        inny = SWIATY[1 - SWIATY.index(d)]
        w, kl = T.swiat("PR", d, 60_000 + 100 * seed + d)
        g, sym, kosz, inne = np.random.default_rng([seed, 212, d]), kl.sym, {}, 0
        for i in range(N_SYT):
            while True:
                s0 = np.array([g.uniform(-0.08, 0.08), g.uniform(-0.225, -0.165), g.uniform(-np.pi, np.pi)])
                kier, dl = g.uniform(-np.pi, np.pi), g.uniform(0.02, 0.06)
                cel = s0 + np.array([dl * np.cos(kier), dl * np.sin(kier), np.radians(g.uniform(-40, 40))])
                w.reset(s0)
                kand = E9.kandydaci(w, s0, g)
                if T.E15.w_prostokacie(cel[:2], T.E15.STOL) and kand is not None:
                    break
            F, wyb = E9.cechy(s0, *kand, sym), {}
            for nm, M, c in (("MIX", mix, None), ("ORACLE", ora, float(T.skala(d))), ("wlasciwy", odk, cw[d][i % T.N_SESJI]), ("podmieniony", odk, cw[inny][i % T.N_SESJI]), ("usuniety", odk, 0.0)):
                M.z = None if c is None else torch.full((T.E_, 1), float(c))
                p, a_ = E9.koszt(E9.nastepny(s0, kand[0], M(F)[0]), cel, sym)
                wyb[nm] = int(np.argmin(p + a_))
            inne += wyb["wlasciwy"] != wyb["podmieniony"]
            po = {}
            for j in set(wyb.values()):
                w.reset(s0)
                w.pchnij(kand[0][j], kand[1][j], kand[2][j], przed=s0)
                p, a_ = E9.koszt(w.stan(), cel, sym)
                po[j] = float(p + a_)
            for nm, j in wyb.items():
                kosz.setdefault(nm, []).append(po[j])
        r["decyzje"][str(d)] = dict(inna_akcja=inne / N_SYT, koszt={nm: float(np.minimum(v, 150).mean()) for nm, v in kosz.items()})
    for d in SWIATY:  # pełne zadanie
        inny = SWIATY[1 - SWIATY.index(d)]
        for nm, c in (("wlasciwy", cw[d]), ("podmieniony", cw[inny]), ("usuniety", np.zeros(T.N_SESJI))):
            oc.z = lambda arm, deg, HX, HY, c=c: Z(c)
            r["zadanie"][f"{nm}|{d}"] = T.zadanie(oc, "ODK", "PR", seed, d, K)
    r["calosc_s"] = time.time() - t0
    f.parent.mkdir(parents=True, exist_ok=True)
    Path(str(f) + ".tmp").write_text(json.dumps(r)); os.replace(str(f) + ".tmp", f)
    return f.name


def analiza(pilot):
    import glob
    from E17_4_analiza import ci, iloraz, wzgl
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(T.OUT / ("pilot/" if pilot else "") / "falsyfikacja/PR_s*.json")))]
    L = {a: np.mean([np.log([r["blad"][d][a] for r in R]) for d in ("0", "14")], 0) for a in R[0]["blad"]["0"]}
    S = {m: np.mean([np.log([r["szum"][f"{m}|{d}"] for r in R]) for d in SWIATY], 0) for m in (2, 3)}
    prz = L["MIX"] - L["ORACLE"]
    q = lambda a: np.mean([[r["decyzje"][str(d)]["koszt"][a] for r in R] for d in SWIATY], 0)
    z = lambda a, m: np.mean([[r["zadanie"][f"{a}|{d}"][m] for r in R] for d in SWIATY], 0)
    o = dict(n=len(R), blad_wobec_wlasciwego={a: wzgl(v - L["wlasciwy"]) for a, v in L.items() if a != "wlasciwy"}, odzyskane={**{a: iloraz(L["MIX"] - v, prz) for a, v in L.items() if a not in ("MIX", "ORACLE")}, **{f"szum x{m}": iloraz(L["MIX"] - S[m], prz) for m in S}},
             inna_akcja=ci(np.mean([[r["decyzje"][str(d)]["inna_akcja"] for r in R] for d in SWIATY], 0)), koszt_po_ruchu={a: ci(q(a)) for a in R[0]["decyzje"]["0"]["koszt"]}, koszt_minus_wlasciwy={a: ci(q(a) - q("wlasciwy")) for a in R[0]["decyzje"]["0"]["koszt"] if a != "wlasciwy"},
             sukces={a: ci(z(a, "sukces")) for a in ("wlasciwy", "podmieniony", "usuniety")}, sukces_minus_wlasciwy={a: ci(z(a, "sukces") - z("wlasciwy", "sukces")) for a in ("podmieniony", "usuniety")}, pchniec_minus_wlasciwy={a: ci(z(a, "pchniec") - z("wlasciwy", "pchniec")) for a in ("podmieniony", "usuniety")})
    o["uzywana"] = bool(o["blad_wobec_wlasciwego"]["podmieniony"][1] > 0 and o["koszt_minus_wlasciwy"]["podmieniony"][1] > 0)
    o["niezastapiona_prosta_statystyka"] = {a: bool(o["blad_wobec_wlasciwego"][a][1] > 0) for a in ("prosta", "dryf")}
    Path("logs/E17/analiza_e174_falsyfikacja" + ("_pilot" if pilot else "") + ".json").write_text(json.dumps(o, indent=1, ensure_ascii=False))
    for k, v in o.items():
        print(k, {a: x if isinstance(x, bool) else np.round(x, 3).tolist() for a, x in v.items()} if isinstance(v, dict) else v)


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    if sys.argv[1] == "analiza":
        sys.exit(analiza(pilot))
    kat, P = str(T.OUT / "pilot") if pilot else str(T.OUT), int(sys.argv[sys.argv.index("-P") + 1]) if "-P" in sys.argv else 5
    Z, t0 = [(s, kat) for s in ([T.PILOT] if pilot else T.SEEDY["PR"])], time.time()
    with Pool(P) as p:
        for i, f in enumerate(p.imap_unordered(jednostka, Z), 1):
            print(f"{time.strftime('%H:%M:%S')} falsyfikacja {i}/{len(Z)} {f}, {time.time() - t0:.0f} s", flush=True)
