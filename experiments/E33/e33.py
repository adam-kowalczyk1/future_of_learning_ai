"""E33: czy robot umie policzyć, gdzie jest jego punkt, gdy zasłania go ramię. TYLKO zapisy E31, bez symulatora.
Robot wie: własne enkodery w każdej pozie, położenie punktu w obrazie w pozach, w których był WIDOCZNY, i model ciała z dzieciństwa (W5c: osie, przeguby, ogniskowa).
Metoda („geometria”): punkt jest przyczepiony do sztywnej części ciała, więc ma 3 stałe liczby X w układzie tej części. Obraz = rzut(Rq·(przeguby(enkodery)·X) + tq); q = 6 liczb kamery wspólnych dla świata.
  Po każdej pozie dopasowanie MAP (Gauss–Newton, odporne na odstające) do widocznych położeń z bieżącego świata; część ciała (5 = chwytak, 6 = szczęka) wybiera mniejszy błąd.
  G0  model ciała zamrożony z dzieciństwa
  G1  model ciała (osie, przeguby, skale kanałów, ogniskowa) doszlifowany na końcu każdego okresu na wszystkich dotychczasowych WIDOCZNYCH pozach życia (tylko przeszłość)
Uproszczenie na korzyść metody: robot wie, kiedy świat się zmienił (nowe q na starcie okresu).
  python e33.py WYJŚCIE.json PLIK_ŻYCIA...      albo z TAPIR: pola m, w zamiast u2, vis (gdy są w zapisie i E33_OKO=tapir)"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("E28", "E29", "E30", "E31")]
torch.set_num_threads(1); torch.set_default_dtype(torch.float64)
vmap, jac = torch.func.vmap, torch.func.jacfwd
W2, H2 = 320.0, 240.0
HP = dict(sig=float(os.environ.get("E33_SIG", 5)), sig1=2.0, sX=float(os.environ.get("E33_SX", 0.05)), sr=0.5, st=0.15, sw=0.05, sp=0.03, sa=0.1, sf=0.05, it=4, it0=15)
CH = int(os.environ.get("E33_CH", 1))
OKO = os.environ.get("E33_OKO", "prawda")


def rot(X, w, t):  # Rodrigues, w: kierunek osi, t: kąt
    k = w / (w.norm() + 1e-9); return X * torch.cos(t) + torch.linalg.cross(k, X) * torch.sin(t) + k * (k @ X) * (1 - torch.cos(t))


def rzut1(th, q, X, e, k, kol, sr):
    """Jedna poza: th = 43 liczby ciała (6 osi ×3, 6 punktów ×3, 6 skal, log ogniskowej)."""
    w, p, a = th[:18].reshape(6, 3), th[18:36].reshape(6, 3), th[36:42]
    for m in reversed(range(6)):
        j = kol[m]; X = rot(X - p[j], w[j], a[j] * e[j] * (k > m)) + p[j]
    Y = rot(X - sr, q[:3] + 1e-12, (q[:3] + 1e-12).norm()) + sr + q[3:]; z = Y[2].clamp(min=0.05); f = th[42].exp(); return torch.stack([f * Y[0] / z + W2, f * Y[1] / z + H2])


class Cialo:
    def __init__(s, M):
        L = M["L"]; s.kol = [int(x) for x in L.kol]; w = L.w.detach().double(); s.em = np.asarray(M["em"], float); s.th0 = torch.cat([(w / w.norm(dim=1, keepdim=True)).flatten(), L.p.detach().double().flatten(), L.a.detach().double(), L.lf.detach().double()[None]]); s.th = s.th0.clone(); k = M["k"]; X = M["Xr"].double(); s.cz = X[k == k.max()].median(0).values; s.sr = X[k >= 3].median(0).values
        s.sth = torch.cat([torch.full((18,), HP["sw"]), torch.full((18,), HP["sp"]), torch.full((6,), HP["sa"]), torch.tensor([HP["sf"]])])
        s.srX = s.cz  # [3] albo [G, 3]: oczekiwane położenie punktu na ciele
        s.slabe = [j for j in s.kol if abs(float(s.th[36 + j])) < 0.5]; s.kol = [j for j in s.kol if j not in s.slabe] + s.slabe  # przeguby, których dzieciństwo nie poznało (skala ≈ 0): na koniec łańcucha, szeroki rozrzut
        for j in s.slabe:
            s.sth[3 * j:3 * j + 3] = 1.0; s.sth[18 + 3 * j:21 + 3 * j] = 0.05; s.sth[36 + j] = 1.5; s.th0[36 + j] = 0; s.th0[18 + 3 * j:21 + 3 * j] = s.cz; s.th0[3 * j:3 * j + 3] = 0
        s.th = s.th0.clone(); s.th[torch.tensor([3 * j for j in s.slabe], dtype=torch.long)] = 1.0; s.nowe = bool(s.slabe)
        g = lambda th, q, X, e, k: rzut1(th, q, X, e, k, s.kol, s.sr); s.F = vmap(g, (None, 0, 0, 0, 0)); s.Jqx = vmap(jac(g, (1, 2)), (None, 0, 0, 0, 0)); s.Jall = vmap(jac(g, (0, 1, 2)), (None, 0, 0, 0, 0))

    def dopasuj(s, O, q0, X0, wq, wx, it, ciało=False):
        """O: e [n,6], u [n,2], k [n]; wq, wx: numer świata i punktu każdej pozy. q0 [P,6], X0 [G,3] = start. Zwraca q, X, koszt."""
        e, u, k = torch.tensor(O["e"]), torch.tensor(O["u"]), torch.tensor(O["k"]); q, X, th = q0.clone(), X0.clone(), s.th.clone(); nP, nG = len(q), len(X); T0 = 43 if ciało else 0; n = T0 + 6 * nP + 3 * nG; sg = HP["sig1"] if ciało else HP["sig"]; iq, ix = torch.tensor(wq), torch.tensor(wx)
        pq, px = torch.tensor([HP["sr"]] * 3 + [HP["st"]] * 3), HP["sX"]; R = lambda th, q, X: (u - s.F(th, q[iq], X[ix], e, k)) / sg
        def koszt(th, q, X): r = R(th, q, X); return float((9 * torch.log1p((r ** 2).sum(1) / 9)).sum() + ((q / pq) ** 2).sum() + (((X - s.srX) / px) ** 2).sum() + ((((th - s.th0) / s.sth) ** 2).sum() if ciało else 0))
        c, lm = koszt(th, q, X), 1e-3; kol = torch.cat([T0 + 6 * iq[:, None] + torch.arange(6), T0 + 6 * nP + 3 * ix[:, None] + torch.arange(3)], 1); kol = torch.cat([torch.arange(43).expand(len(e), 43), kol], 1) if ciało else kol
        for _ in range(it):
            r = R(th, q, X); J = s.Jall(th, q[iq], X[ix], e, k) if ciało else s.Jqx(th, q[iq], X[ix], e, k); J = torch.cat(J, 2) / sg; w = 1 / (1 + (r ** 2).sum(1) / 9)
            A = torch.zeros(n, n); A.index_put_((kol[:, :, None].expand(-1, -1, kol.shape[1]), kol[:, None, :].expand(-1, kol.shape[1], -1)), torch.einsum("n,nai,naj->nij", w, J, J), accumulate=True); b = torch.zeros(n); b.index_put_((kol,), torch.einsum("n,nai,na->ni", w, J, r), accumulate=True)
            d = torch.cat(([1 / s.sth ** 2] if ciało else []) + [(1 / pq ** 2).repeat(nP), torch.full((3 * nG,), 1 / px ** 2)]); od = torch.cat(([(th - s.th0) / s.sth ** 2] if ciało else []) + [(q / pq ** 2).flatten(), ((X - s.srX) / px ** 2).flatten()])
            for _ in range(5):
                x = torch.linalg.solve(A + torch.diag(d * (1 + lm) + lm * A.diagonal()), b - od); th2 = th + x[:43] if ciało else th; q2, X2 = q + x[T0:T0 + 6 * nP].reshape(nP, 6), X + x[T0 + 6 * nP:].reshape(nG, 3); c2 = koszt(th2, q2, X2)
                if c2 < c:
                    ok = c - c2 > 1e-3 * c; th, q, X, c, lm = th2, q2, X2, c2, max(lm / 5, 1e-6); break
                lm = lm * 8 + 1e-4
            else:
                break
            if not ok:
                break
        return th, q, X, c


    def czesc(s, O, q, X, wq, wx):
        """Dla każdego punktu z osobna: która część ciała (5 czy 6 przegubów) lepiej tłumaczy jego widoczne położenia; kamera i ciało ustalone."""
        e, u, iq, ix = torch.tensor(O["e"]), torch.tensor(O["u"]), torch.tensor(wq), torch.tensor(wx); B = []; nG = len(X)
        for kk in (5, 6):
            K = torch.full((len(e),), kk); Y = X.clone(); lam = HP["sig1"] ** 2 / HP["sX"] ** 2
            for _ in range(6):
                r = u - s.F(s.th, q[iq], Y[ix], e, K); J = s.Jqx(s.th, q[iq], Y[ix], e, K)[1]; w = 1 / (1 + (r ** 2).sum(1) / 36); Y = Y + torch.linalg.solve(torch.zeros(nG, 3, 3).index_add_(0, ix, torch.einsum("n,nai,naj->nij", w, J, J)) + lam * torch.eye(3), torch.zeros(nG, 3).index_add_(0, ix, torch.einsum("n,nai,na->ni", w, J, r)) - lam * (Y - s.srX))
            r = (u - s.F(s.th, q[iq], Y[ix], e, K)).norm(dim=1); B.append((torch.zeros(nG).index_add_(0, ix, torch.log1p(r ** 2 / 36)) + lam / 36 * ((Y - s.srX) ** 2).sum(1), Y))
        ch = (B[1][0] < B[0][0] - 0.2).long(); return ch[ix].numpy() + 5, torch.stack([b[1] for b in B])[ch, torch.arange(nG)]

    def dojrzej(s, O, Q, X, wq, wx, szukaj):
        """Doszlifowanie ciała na wszystkich widocznych pozach życia; dla nieznanych przegubów kilka startów (osie w 6 kierunkach), zostaje najtańszy."""
        S = [s.th]
        if szukaj:
            for v in np.vstack([np.eye(3), -np.eye(3)]):
                for v2 in (np.eye(3) if len(s.slabe) > 1 else np.eye(3)[:1]):
                    for z2 in ((1, -1) if len(s.slabe) > 1 else (1,)):
                        th = s.th.clone()
                        for j, a, z in zip(s.slabe, (v, v2), (1, z2)): th[3 * j:3 * j + 3] = torch.tensor(a); th[36 + j] = 1.5 * z; th[18 + 3 * j:21 + 3 * j] = s.cz
                        S.append(th)
        W = []
        for th in S:
            s.th = th; k, X1 = s.czesc(O, Q, X, wq, wx) if s.slabe else (O["k"], X); W.append((*s.dopasuj(dict(O, k=k), Q, X1, wq, wx, 8 if szukaj else 0, True), k))
        W.sort(key=lambda z: z[3])
        naj = None
        for th, q, x, c, k in W[:3 if szukaj else 1]:
            for _ in range(2):
                s.th = th; k, x = s.czesc(O, q, x, wq, wx); th, q, x, c = s.dopasuj(dict(O, k=k), q, x, wq, wx, 12, True)
            naj = (th, q, x, c, k) if naj is None or c < naj[3] else naj
        s.th = naj[0]; return naj[1], naj[2], naj[4]


def zgadnij(C, q, e, u, Xz):
    """Oczekiwane miejsce nowego punktu na ciele: średnia z punktów poznanych wcześniej w życiu, ważona bliskością w obrazie w pozie startowej (30 px); środek chwytaka jako punkt o stałej, małej wadze."""
    if q is None or not len(Xz): return C.cz
    n = len(Xz); d = (C.F(C.th, q[:1].expand(n, 6), Xz, torch.tensor(e).expand(n, 6), torch.full((n,), 5)) - torch.tensor(u)).norm(dim=1); w = torch.exp(-0.5 * (d / 30) ** 2); return (0.3 * C.cz + (w[:, None] * Xz).sum(0)) / (0.3 + w.sum())


STARTY = [np.zeros(3)] + [z * v * 0.4 for v in np.eye(3) for z in (1, -1)]


def zycie(J, M, wer):
    """Jedno życie → lista przewidywań: [okres, nr pozy w okresie, ile widzianych póz w celu, widoczny, błąd, długość ruchu, pierwszy raz zasłonięty, błąd przewidywania C]."""
    C = Cialo(M); out, HE, HU, HK, HP_, HG, Qs, Xs = [], [], [], [], [], [], [], []; MUs = []; pocz = torch.zeros(1, 6)
    for io, o in enumerate(J["okresy"]):
        q, X, E_, U_, K_, G_, MU = None, torch.zeros(0, 3), [], [], [], [], []; nr = 0
        for g, c in enumerate(o["cele"]):
            if not c["kroki"]:
                continue
            k0 = c["kroki"][0]; E_.append(np.array(k0["e"]) - C.em); U_.append(k0["u"]); G_.append(len(X)); K_.append(5); wid = 1; pv = True; m0 = zgadnij(C, q, E_[-1], np.array(U_[-1], float), torch.cat(Xs + [X])) if CH else C.cz; MU.append(m0); C.srX = torch.stack(MU); Xn = torch.cat([X, m0[None]])
            hipo = {}
            def fit(starty=False):
                b = None
                for kk in (5, 6):
                    K2 = [x if y != len(Xn) - 1 else kk for x, y in zip(K_, G_)]; O = dict(e=np.array(E_), u=np.array(U_), k=np.array(K2)); S = [hipo[kk]] if kk in hipo else [(q0, Xn) for q0 in ([torch.cat([torch.tensor(v), torch.zeros(3)])[None] for v in STARTY] + [pocz] if q is None else [q])]
                    for q0, X0 in S:
                        _, q1, X1, c1 = C.dopasuj(O, q0, X0, [0] * len(E_), G_, HP["it"] if kk in hipo else HP["it0"])
                        if kk not in hipo or c1 < b_k[kk][2] or len(S) == 1:
                            if kk not in b_k or len(S) == 1 or c1 < b_k[kk][2]: b_k[kk] = (q1, X1, c1)
                    hipo[kk] = b_k[kk][:2]
                kk = min(b_k, key=lambda x: b_k[x][2]); return kk, *b_k[kk][:2]
            b_k = {}; kk, q1, X1 = fit()
            for i, k in enumerate(c["kroki"]):
                e2 = np.array(k["e2"]) - C.em; pr = C.F(C.th, q1, X1[-1:], torch.tensor(e2)[None], torch.tensor([kk])).numpy()[0]; bl = lambda p: float(np.hypot(*np.subtract(p, k["u2"]))); nr += 1
                out.append([io, nr, wid, int(k["vis"]), round(bl(pr), 2), round(float(np.hypot(*np.subtract(k["u2"], k["u"]))), 1), int(pv and not k["vis"]), round(bl(k["pred"]), 2)]); pv = k["vis"]
                widz, poł = (k["vis"], k["u2"]) if OKO == "prawda" else (k["w"] >= 0.5, k["m"])
                if widz:
                    wid += 1; E_.append(e2); U_.append(poł); G_.append(len(Xn) - 1); K_.append(5); kk, q1, X1 = fit()
            K_ = [x if y != len(Xn) - 1 else kk for x, y in zip(K_, G_)]; q, X = q1, X1
        MUs.append(torch.stack(MU)); C.srX = torch.cat(MUs); nG = len(Xs) and sum(len(x) for x in Xs); HE += E_; HU += U_; HK += K_; HP_ += [io] * len(E_); HG += [y + nG for y in G_]; Qs.append(q); Xs.append(X); pocz = q
        if wer == "G1" and io < len(J["okresy"]) - 1:
            Q, XX, HK = C.dojrzej(dict(e=np.array(HE), u=np.array(HU, float), k=np.array(HK)), torch.cat(Qs), torch.cat(Xs), HP_, HG, io < 3 and bool(C.slabe)); HK = [int(x) for x in HK]; Qs = list(Q[:, None]); XX_ = []; a = 0
            for x in Xs: XX_.append(XX[a:a + len(x)]); a += len(x)
            Xs = XX_; pocz = Qs[-1]
    return out


def model(s):
    import e31 as Q
    M = Q.model(s)["M"]; return M.get("W5c_wyr", M.get("W5c"))


if __name__ == "__main__":
    import time
    W = {}
    for f in sys.argv[2:]:
        J = json.load(open(f)); M = model(J["robot"])
        if "vis" not in J["okresy"][0]["cele"][0]["kroki"][0]: [k.update(vis=True) for o in J["okresy"] for c in o["cele"] for k in c["kroki"]]
        for wer in os.environ.get("E33_WER", "G0,G1").split(","):
            t = time.time(); W[f"{f}|{wer}"] = z = zycie(J, M, wer); A = np.array(z, float); h = A[:, 3] == 0; w3 = A[:, 2] >= 3; md = lambda m: round(float(np.median(A[m, 4])), 1) if m.any() else None
            print(Path(f).stem, wer, "zasłonięte po ≥3 widzianych", md(h & w3), int((h & w3).sum()), "| zasłonięte wszystkie", md(h), int(h.sum()), "| widoczne po ≥3", md(~h & w3), "| po 1", md(~h & (A[:, 2] == 1)), "| długość ruchu", round(float(np.median(A[:, 5]))), "| C widoczne", round(float(np.median(A[~h & w3, 7])), 1), "| okresy (≥3, wszystkie pozy)", [md((A[:, 0] == i) & w3) for i in range(int(A[-1, 0]) + 1)], round(time.time() - t), "s", flush=True)
    Path(sys.argv[1]).write_text(json.dumps(W))
