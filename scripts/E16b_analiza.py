"""E16-1b — analiza diagnostyki zgodnie z PREREG Iteracja 110. python scripts/E16b_analiza.py [katalog_danych] [wyjscie.json]
Wybór kombinacji (wariant etykiety × predyktor) tylko na światach treningowych (leave-one-world-out), jedna ocena na walidacyjnych; kryteria K1–K4."""
import json
import sys
from pathlib import Path

import numpy as np
import torch

BODIES = ("KW", "PR")
WAR = ("A0", "A1", "A2", "A3")
M_SG = 0.5  # nic; progi poniżej zgodne z PREREG


def rangi(x):
    r = np.empty(len(x)); r[np.argsort(x, kind="stable")] = np.arange(len(x)); return r


def spear(a, b):
    if len(a) < 4 or np.std(a) < 1e-12 or np.std(b) < 1e-12:
        return np.nan
    return float(np.corrcoef(rangi(a), rangi(b))[0, 1])


def zs(x):
    return (x - x.mean()) / (x.std() + 1e-9)


def wczytaj(dir_, rola, body):
    """Lista światów; świat = lista migawek (słowniki tablic)."""
    out = []
    for f in sorted(Path(dir_).glob(f"{rola}_{body}_s*.npz")):
        d = np.load(f)
        out.append(dict(seed=int(f.stem.split("_s")[1]), migawki=[{n: d[f"{n}_{t}"] for n in ("X", "own5", "own20", "task5", "task20")} for t in d["T"]]))
    return out


def etyk(m, w, held=False):
    """Etykieta wariantu w: uczące powtórki 0–3 (A0: 0); wstrzymane 4–7 (to samo)."""
    r = slice(4, 8) if held else slice(0, 4)
    if w == "A0":
        return m["own5"][:, 4:8].mean(1) if held else m["own5"][:, 0]
    return {"A1": m["own5"], "A2": m["own20"], "A3": m["task20"]}[w][:, r].mean(1)


def dane(swiaty, w, held=False):
    X, Y, G = [], [], []
    for gi, sw in enumerate(swiaty):
        for si, m in enumerate(sw["migawki"]):
            ok = np.isfinite(m["X"]).all(1) & np.isfinite(m["own5"]).all(1) & np.isfinite(m["task20"]).all(1)
            if ok.sum() < 6:
                continue
            y = etyk(m, w, held)[ok]
            X.append(m["X"][ok]); Y.append(zs(y)); G.append(np.full(ok.sum(), gi * 100 + si))
    return np.concatenate(X), np.concatenate(Y), np.concatenate(G)


def ridge(X, y, lam=10.0):
    mx, sx = X.mean(0), X.std(0) + 1e-6
    A = (X - mx) / sx
    wv = np.linalg.solve(A.T @ A + lam * np.eye(A.shape[1]), A.T @ (y - y.mean()))
    return lambda Z: ((Z - mx) / sx) @ wv


def mlp(X, y, ep=200):
    mx, sx = X.mean(0), X.std(0) + 1e-6
    torch.manual_seed(0)
    A, B = torch.tensor((X - mx) / sx, dtype=torch.float32), torch.tensor(y, dtype=torch.float32)[:, None]
    net = torch.nn.Sequential(torch.nn.Linear(X.shape[1], 32), torch.nn.Tanh(), torch.nn.Linear(32, 32), torch.nn.Tanh(), torch.nn.Linear(32, 1))
    opt = torch.optim.Adam(net.parameters(), lr=1e-2, weight_decay=1e-3)
    for _ in range(ep):
        opt.zero_grad(); l = ((net(A) - B) ** 2).mean(); l.backward(); opt.step()
    return lambda Z: net(torch.tensor((Z - mx) / sx, dtype=torch.float32)).detach().numpy()[:, 0]


PRED = dict(ridge=ridge, mlp=mlp)


def ocen_swiat(sw, f, w):
    """Dla jednego świata i predyktora f: średnie po migawkach Spearman z etykietą wstrzymaną, R² w obrębie migawki, Spearman z TV, zysk top-1."""
    r = dict(sp_lab=[], r2=[], sp_tv=[], top1=[])
    for m in sw["migawki"]:
        ok = np.isfinite(m["X"]).all(1) & np.isfinite(m["own5"]).all(1) & np.isfinite(m["task20"]).all(1)
        if ok.sum() < 6:
            continue
        p = f(m["X"][ok]); lab = zs(etyk(m, w, True)[ok]); tv = zs(m["task20"][ok][:, 4:8].mean(1))
        r["sp_lab"].append(spear(p, lab)); pc = p - p.mean(); r["r2"].append(1 - ((lab - pc) ** 2).sum() / (lab ** 2).sum())
        r["sp_tv"].append(spear(p, tv)); r["top1"].append(float(tv[int(np.argmax(p))]))
    return {k: float(np.nanmean(v)) for k, v in r.items()}


def polowkowa(sw, w):
    """Zgodność połówkowa etykiety (Pearson w obrębie migawki, Fisher) z korektą Spearmana–Browna."""
    rs = []
    for m in sw["migawki"]:
        ok = np.isfinite(m["own5"]).all(1) & np.isfinite(m["task20"]).all(1)
        if ok.sum() < 6:
            continue
        if w == "A0":
            a, b = m["own5"][ok][:, 0], m["own5"][ok][:, 1]
        else:
            M = {"A1": m["own5"], "A2": m["own20"], "A3": m["task20"]}[w][ok]
            a, b = M[:, :2].mean(1), M[:, 2:4].mean(1)
        if a.std() > 1e-12 and b.std() > 1e-12:
            rs.append(np.arctanh(np.clip(np.corrcoef(a, b)[0, 1], -0.999, 0.999)))
    r = float(np.tanh(np.mean(rs))) if rs else np.nan
    return r if w == "A0" else 2 * r / (1 + r)


def tv_polowkowa(sw):
    rs = []
    for m in sw["migawki"]:
        ok = np.isfinite(m["task20"]).all(1)
        if ok.sum() < 6:
            continue
        a, b = m["task20"][ok][:, 4:6].mean(1), m["task20"][ok][:, 6:8].mean(1)
        if a.std() > 1e-12 and b.std() > 1e-12:
            rs.append(np.arctanh(np.clip(np.corrcoef(a, b)[0, 1], -0.999, 0.999)))
    r = float(np.tanh(np.mean(rs))) if rs else np.nan
    return 2 * r / (1 + r)


def baz_wyn(sw, par):
    pw = par["w"]
    funk = {"-koszt": lambda X: -X[:, 13], "logU": lambda X: X[:, 11], "logV": lambda X: X[:, 12], "nowosc": lambda X: X[:, 14],
            "E16-0": lambda X: pw[0] * zs(X[:, 11]) + pw[1] * zs(X[:, 12]) + pw[2] * zs(X[:, 14]) - pw[3] * zs(X[:, 13])}
    return {k: ocen_swiat(sw, f, "A3")["sp_tv"] for k, f in funk.items()}


def boot(v, n=5000, seed=0):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    rng = np.random.default_rng(seed)
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(n)]
    return float(v.mean()), [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def main(dir_="logs/E16b/diag", wyj="logs/E16b/analiza.json"):
    tr = {b: wczytaj(dir_, "tr", b) for b in BODIES}
    va = {b: wczytaj(dir_, "v", b) for b in BODIES}
    pars = {b: json.loads(Path("logs/E16/strojenie", b, "wynik.json").read_text())["najlepsza"] for b in BODIES}
    # wybór na treningu (leave-one-world-out)
    wybor = {}
    for w in WAR:
        for pn, pf in PRED.items():
            sc = []
            for b in BODIES:
                for i in range(len(tr[b])):
                    X, Y, _ = dane(tr[b][:i] + tr[b][i + 1:], w)
                    f = pf(X, Y)
                    sc.append(ocen_swiat(tr[b][i], f, w)["sp_lab"])
            wybor[f"{w}|{pn}"] = float(np.nanmean(sc))
    best = max(wybor, key=wybor.get)
    out = dict(wybor_trening_loo_spearman=wybor, wybrana=best)
    # walidacja: wszystkie kombinacje (eksploracyjnie), kryteria dla wybranej
    wal = {}
    for w in WAR:
        for pn, pf in PRED.items():
            jed = []
            for b in BODIES:
                X, Y, _ = dane(tr[b], w)
                f = pf(X, Y)
                for sw in va[b]:
                    r = ocen_swiat(sw, f, w); r.update(body=b, seed=sw["seed"], polowkowa=polowkowa(sw, w), tv_polowkowa=tv_polowkowa(sw))
                    jed.append(r)
            wal[f"{w}|{pn}"] = jed
    def streszcz(jed):
        s = {k: boot([j[k] for j in jed]) for k in ("sp_lab", "r2", "sp_tv", "top1", "polowkowa", "tv_polowkowa")}
        s["po_klockach"] = {b: {k: float(np.nanmean([j[k] for j in jed if j["body"] == b])) for k in ("sp_lab", "sp_tv", "top1")} for b in BODIES}
        return s
    out["walidacja_wszystkie"] = {k: streszcz(v) for k, v in wal.items()}
    wv, pv = best.split("|")
    S = out["walidacja_wszystkie"][best]
    bl = {b: [baz_wyn(sw, pars[b]) for sw in va[b]] for b in BODIES}
    nm = list(bl["KW"][0])
    out["odniesienia_sp_tv"] = {k: boot([np.nanmean(x[k]) for b in BODIES for x in bl[b]]) for k in nm}
    best_base = max(out["odniesienia_sp_tv"], key=lambda k: out["odniesienia_sp_tv"][k][0])
    kr = {}
    kr["K1"] = S["polowkowa"][0] >= 0.5
    kr["K2"] = S["sp_lab"][0] >= 0.15 and S["sp_lab"][1][0] > 0 and S["r2"][0] >= 0.02
    kr["TV_wiarygodna"] = S["tv_polowkowa"][0] >= 0.3
    kr["K3"] = bool(kr["TV_wiarygodna"] and S["sp_tv"][0] >= 0.15 and S["sp_tv"][1][0] > 0 and S["sp_tv"][0] >= out["odniesienia_sp_tv"][best_base][0] + 0.05 and S["top1"][1][0] > 0)
    kr["K4"] = all(S["po_klockach"][b]["sp_lab"] > 0 and S["po_klockach"][b]["sp_tv"] > 0 for b in BODIES)
    out["najlepsze_odniesienie"] = best_base
    out["kryteria"] = {k: bool(v) for k, v in kr.items()}
    out["decyzja"] = "KONTYNUUJ" if all(kr[k] for k in ("K1", "K2", "K3", "K4")) else "ZAMYKAM"
    Path(wyj).write_text(json.dumps(out, indent=1, default=float))
    print("wybrana:", best, "| trening LOO Spearman:", {k: round(v, 3) for k, v in wybor.items()})
    print("walidacja (wybrana):", {k: (round(v[0], 3), [round(x, 3) for x in v[1]]) if isinstance(v, tuple) or (isinstance(v, list) and len(v) == 2 and isinstance(v[1], list)) else v for k, v in S.items() if k != "po_klockach"}, S["po_klockach"])
    print("odniesienia Spearman z TV:", {k: round(v[0], 3) for k, v in out["odniesienia_sp_tv"].items()})
    print("kryteria:", out["kryteria"], "->", out["decyzja"])
    return out


if __name__ == "__main__":
    main(*(sys.argv[1:3]))
