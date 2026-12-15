"""E18-0 (PREREG Iteracja 117): pilot TECHNICZNY. Czy dźwięk kontaktu skraca rozpoznanie ukrytych właściwości klocka o tym samym wyglądzie? Tylko symulacja, dźwięk syntetyczny, jedno ziarno: bez wniosków.
  python scripts/E18_0.py pilot [--seed 200]"""
import argparse
import json
import sys
import time
import wave
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4 as T  # noqa: E402
from src.sim import dzwiek as D  # noqa: E402

E9, SK, E_ = T.E9, T.SK, T.E_
OUT, KS = Path("logs/E18/e180"), (0, 1, 2, 3, 5, 10, 20)
N_UCZ, N_TEST, HIST, DEG = 100, 20, 20, 12
SCEN = ("slaby", "silny")
KROKI = 12000


def obiekt(rng):
    lu = lambda a, b: float(np.exp(rng.uniform(np.log(a), np.log(b))))
    sliski = rng.random() < 0.5  # dopisek 2: obiekty śliskie albo szorstkie wobec progu zsuwania tg 12° = 0,21
    return dict(tarcie=lu(0.23, 0.27) if sliski else lu(0.50, 0.70), masa=lu(0.04, 0.30), glosnosc=lu(0.5, 2.0), skala=lu(2e-5, 8e-5))


def zbierz(seed):
    """Pchnięcia wszystkich obiektów: cechy, skutki, cechy dźwięku (oba scenariusze), obciążenie napędów."""
    f = OUT / f"dane_s{seed}.npz"
    if not f.exists():
        rng, H, R, t0 = np.random.default_rng([seed, 180]), D.filtr_stolu(), [], time.time()
        for o in range(N_UCZ + N_TEST):
            ob, n = obiekt(rng), HIST if o < N_UCZ else 2 * HIST
            w = D.Nagrywany(E9.PROSTOKAT, seed=1000 * seed + o, zmiany=T.E16.spec("stol", float(DEG), "x"), lata=False)
            w.obiekt(ob["masa"], ob["tarcie"]); w.reset()
            dt, i = w.m.opt.timestep, 0
            while i < n:
                st = w.obs()
                c = E9.kandydaci(w, st, rng)
                if c is None:
                    w.reset(); continue
                r = w.pchnij(c[0][0], c[1][0], c[2][0], przed=st)
                if not r["wykonane"]:
                    continue
                fal = {s: D.graj(r["zapis"], dt, D.Faktura(ob["glosnosc"], ob["skala"]), s, rng, H) for s in SCEN}
                R.append(dict(o=o, i=i, X=E9.cechy(st, c[0][0], c[1][0], c[2][0], 2), Y=E9.skutek(st, r["po"], c[0][0], 2), ob=[np.log(ob["tarcie"]), np.log(ob["masa"])],
                              u=D.cechy_obciazenia(r["zapis"], r["granice"], dt, rng), **{s: D.cechy_dzwieku(fal[s], r["granice"], dt) for s in SCEN}))
                if o < 3 and i == 0:
                    _wav(OUT / f"przyklad_obiekt{o}_{ob['tarcie']:.2f}tarcie_{1000 * ob['masa']:.0f}g.wav", fal["silny"])
                i += 1
                if r["poza"]:
                    w.reset()
        T.zapisz_npz(f, czas=time.time() - t0, **{k: np.array([r[k] for r in R]) for k in R[0]})
    return T.E16.lad(f)


def _wav(f, x):
    f.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(D.FS)
        w.writeframes((np.clip(x / np.abs(x).max(), -1, 1) * 30000).astype("<i2").tobytes())


class Sluch(torch.nn.Module):
    """Zespół 5 niezależnych sieci: wpis historii (pchnięcie, skutek, opcjonalnie sygnał po własnym małym enkoderze 8 liczb) → h → h → ważona suma → nz liczb → model ruchu 2×64."""

    def __init__(s, seed, n_syg=0, h=32, nz=4, oracle=False):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        s.Z, s.oracle = E9.Zespol(seed=seed), oracle
        nz = 2 if oracle else nz
        w = lambda a, b: torch.nn.Parameter(torch.randn(E_, a, b, generator=g) / a ** 0.5)
        z = lambda b: torch.nn.Parameter(torch.zeros(E_, 1, b))
        s.Z.W[0] = torch.nn.Parameter(torch.cat([s.Z.W[0].detach(), torch.randn(E_, nz, 64, generator=g) / (8 + nz) ** 0.5], 1))
        s.n_syg = n_syg
        if not oracle:
            n_we = 11 + (8 if n_syg else 0)
            s.W1, s.b1, s.W2, s.b2, s.Wg, s.bg, s.Wo = w(n_we, h), z(h), w(h, h), z(h), w(h, 1), z(1), w(h, nz)
            if n_syg:
                s.Wa, s.ba = w(n_syg, 8), z(8)

    def kontekst(s, H, S, m):
        e, b, k, _ = H.shape
        x = H.reshape(e, b * k, -1)
        if s.n_syg:
            x = torch.cat([x, torch.tanh(S.reshape(e, b * k, -1) @ s.Wa + s.ba)], -1)
        f = torch.tanh(torch.tanh(x @ s.W1 + s.b1) @ s.W2 + s.b2)
        g = torch.sigmoid(f @ s.Wg + s.bg).reshape(e, b, k) * m
        return ((g[..., None] * f.reshape(e, b, k, -1)).sum(2) / (g.sum(2, keepdim=True) + 1.0)) @ s.Wo

    def forward(s, x, z):
        return s.Z(torch.cat([x, z], -1))


def h_dla_D(cel):
    """Szerokość enkodera, przy której A ma tyle parametrów co B."""
    return min(range(16, 96), key=lambda h: abs(sum(p.numel() for p in Sluch(0, 0, h).parameters()) // E_ - cel))


def ucz(M, d, S, seed, kroki=KROKI, lr=1e-3):
    """Cel: pchnięcie i obiektu o; historia: k wcześniejszych pchnięć tego obiektu (k losowe 0…i)."""
    g, n = torch.Generator().manual_seed(seed), N_UCZ * HIST
    X, Y, H, ob = T.T32(d["X"][:n]), T.T32(d["Y"][:n] / SK), T.T32(np.concatenate([d["X"], d["Y"] / SK], 1)[:n]), T.T32(d["ob_n"][:n])
    S = None if S is None else T.T32(S[:n])
    opt, j = torch.optim.Adam(M.parameters(), lr=lr), torch.arange(HIST)
    for _ in range(kroki):
        o, i = torch.randint(N_UCZ, (E_, T.B_), generator=g), torch.randint(HIST, (E_, T.B_), generator=g)
        k = (torch.rand((E_, T.B_), generator=g) * (i + 1)).long()
        t = o * HIST + i
        if M.oracle:
            z = ob[t]
        else:
            ih = (t[..., None] - 1 - j).clamp(min=0)
            z = M.kontekst(H[ih], None if S is None else S[ih], (j < k[..., None]).float())
        mu, lv = M(X[t], z)
        loss = (0.5 * (lv + (Y[t] - mu) ** 2 / lv.exp())).mean()
        opt.zero_grad(); loss.backward(); opt.step()
    return M


@torch.no_grad()
def ocen(M, d, S):
    """Błąd na 20 celach każdego nowego obiektu po k pchnięciach historii."""
    out, n0 = [], N_UCZ * HIST
    for k in KS:
        ee = []
        for o in range(N_TEST):
            a = n0 + o * 2 * HIST
            ih, ce = np.arange(a, a + k), np.arange(a + HIST, a + 2 * HIST)
            x = T.T32(d["X"][ce]).expand(E_, -1, -1)
            if M.oracle:
                z = T.T32(d["ob_n"][ce]).expand(E_, -1, -1)
            elif k == 0:
                z = torch.zeros(E_, HIST, M.Z.W[0].shape[1] - 8)
            else:
                z = M.kontekst(T.T32(np.concatenate([d["X"], d["Y"] / SK], 1)[ih]).expand(E_, 1, -1, -1), None if S is None else T.T32(S[ih]).expand(E_, 1, -1, -1), torch.ones(E_, 1, k)).expand(-1, HIST, -1)
            mu = M(x, z)[0].mean(0).numpy()
            ee.append(np.minimum(((mu - d["Y"][ce] / SK) ** 2).sum(1), 50).mean())
        out.append(ee)
    return np.array(out)  # [k, obiekt]


def odczyt(d, F):
    """Diagnostyka z etykietami: regresja grzbietowa log tarcia i log masy ze średniej cech po k pierwszych pchnięciach; korelacja na nowych obiektach."""
    n, o = N_UCZ * HIST, {}
    for k in (1, 5, 20):
        A = F[:n].reshape(N_UCZ, HIST, -1)[:, :k].mean(1)
        B = F[n:].reshape(N_TEST, 2 * HIST, -1)[:, :k].mean(1)
        ya, yb = d["ob"][:n].reshape(N_UCZ, HIST, 2)[:, 0], d["ob"][n:].reshape(N_TEST, 2 * HIST, 2)[:, 0]
        m, s = A.mean(0), A.std(0) + 1e-6
        A, B = (A - m) / s, (B - m) / s
        w = np.linalg.solve(A.T @ A + 30 * np.eye(A.shape[1]), A.T @ (ya - ya.mean(0)))
        p = B @ w + ya.mean(0)
        o[str(k)] = dict(tarcie=float(np.corrcoef(p[:, 0], yb[:, 0])[0, 1]), masa=float(np.corrcoef(p[:, 1], yb[:, 1])[0, 1]), tarcie_razy_masa=float(np.corrcoef(p.sum(1), yb.sum(1))[0, 1]))
    return o


def pilot(seed):
    torch.set_num_threads(1)
    d = zbierz(seed)
    n = N_UCZ * HIST
    norm = lambda F: (F - F[:n].mean(0)) / (F[:n].std(0) + 1e-6)
    d["ob_n"] = norm(d["ob"])
    rng = np.random.default_rng([seed, 182])
    pu, pt = rng.permutation(n), n + rng.permutation(len(d["X"]) - n)  # dźwięk pomieszany między obiektami, osobno nauka i test
    pom = np.r_[pu, pt]
    syg = {s: norm(d[s]) for s in SCEN}
    n_par = lambda M: sum(p.numel() for p in M.parameters()) // E_
    cel = n_par(Sluch(0, D.PASMA * D.FAZY))
    R = dict(seed=seed, czas_danych_s=float(d["czas"]), pchniecia=len(d["X"]), ms_na_pchniecie=1e3 * float(d["czas"]) / len(d["X"]), ramiona={})
    plan = [("A", None, {}), ("D", None, dict(h=h_dla_D(cel))), ("E obciążenie", norm(d["u"]), {}), ("ORACLE", None, dict(oracle=True))]
    for s in SCEN:
        plan += [(f"B {s}", syg[s], {}), (f"C {s}", syg[s][pom], {})]
    for nm, S, kw in plan:
        t0 = time.time()
        M = ucz(Sluch(seed, 0 if S is None else S.shape[1], **kw), d, S, seed)
        e = ocen(M, d, S)
        R["ramiona"][nm] = dict(parametry=n_par(M), trening_s=time.time() - t0, blad=np.exp(np.log(e).mean(1)).tolist(), po_obiektach=e.tolist())
        print(f"{nm:14s} par {n_par(M)} trening {time.time() - t0:.0f} s błąd", np.round(R["ramiona"][nm]["blad"], 3), flush=True)
    XY = np.concatenate([d["X"], d["Y"] / SK, np.abs(d["Y"] / SK)], 1)
    R["odczyt_z_etykietami"] = {"skutki": odczyt(d, XY), "obciążenie": odczyt(d, d["u"]), **{f"dźwięk {s}": odczyt(d, d[s]) for s in SCEN}, "dźwięk pomieszany": odczyt(d, d["silny"][pom])}
    for k, v in R["odczyt_z_etykietami"].items():
        print(f"{k:18s}", {a: {x: round(y, 2) for x, y in b.items()} for a, b in v.items()})
    (OUT / f"pilot_s{seed}.json").write_text(json.dumps(R, indent=1, ensure_ascii=False))
    print("ms na pchnięcie z dźwiękiem (2 scenariusze):", round(R["ms_na_pchniecie"], 1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("co", choices=["pilot"])
    ap.add_argument("--seed", type=int, default=201)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pilot(a.seed)
