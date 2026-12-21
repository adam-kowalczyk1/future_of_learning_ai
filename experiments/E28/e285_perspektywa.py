"""E28.5 część 2d: nowa perspektywa. Po dzieciństwie eksperymentator przesuwa kamerę (obrót wokół pola pracy o 20–30°, odległość ×0,85–1,15) i nie mówi o tym.
Uczeń wykonuje K = 5, 10, 20 interakcji w nowym widoku (te same zasady co w dzieciństwie W5c: śledzenie, test lampy).
W5c_poza: łańcuch, ogniskowa i model ciała zamrożone; uczeń szacuje tylko 6 parametrów położenia kamery (obrót i przesunięcie całego łańcucha).
W5c_od_zera: cały W5c tylko na nowych interakcjach. W1_dostrojony: MLP z dzieciństwa douczony na nowych interakcjach. W1_stary, W0.
Egzamin: e28b.egzamin w nowym widoku (prawda tylko do oceny).
  python e285_perspektywa.py robot S MODELE KATALOG"""
import copy
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import e285 as X5  # noqa: E402
import w5c as C  # noqa: E402
from kontrole_e28b import lookat  # noqa: E402

R = Path(__file__).resolve().parents[2]; CEL = np.array((0.1, -0.02, 0.12)); KI = (5, 10, 20)


def kamera_nowa(w, s, C0=None):
    """Eksperymentator: ten sam punkt wyjścia co kamera_ucznia (bez szumu obrotu), obrócony wokół pionu przez CEL i oddalony/przybliżony."""
    lk = np.random.default_rng([s, 28]); P = np.add((0.45, 0.115, 0.335), lk.uniform(-1, 1, 3) * 0.03); r = np.random.default_rng([s, 62])
    th = np.radians(r.uniform(20, 30)) * r.choice([-1, 1]); rho = r.uniform(0.85, 1.15); c, si = np.cos(th), np.sin(th)
    P1 = CEL + rho * np.array([[c, -si, 0], [si, c, 0], [0, 0, 1]]) @ (P - CEL); w.kamera(nazwa="front", pos=P1, quat=lookat(P1, CEL))


def Rm(rv):
    th = rv.norm() + 1e-9; k = rv / th; z = torch.zeros(()); K = torch.stack([torch.stack([z, -k[2], k[1]]), torch.stack([k[2], z, -k[0]]), torch.stack([-k[1], k[0], z])])
    return torch.eye(3) + torch.sin(th) * K + (1 - torch.cos(th)) * K @ K


def przewiduj_T(L, Rr, t, u0, d, e0, E, k):
    """Łańcuch w starym układzie kamery; nowy układ = R · stary + t."""
    Xo = (L.wstecz(u0, d) - t) @ Rr; Xr = L.ruch(Xo, e0, k, True)
    return torch.stack([L.rzut(L.ruch(Xr, E[:, i], k) @ Rr.T + t) for i in range(E.shape[1])], 1)


def poza(M, Tr, seed):
    """Uczeń: szacuje (obrót, przesunięcie) całego łańcucha z nowych torów; człon i głębokość toru dobierane na siatce, na przemian z LBFGS. 7 startów obrotu."""
    L = M["L"]; n = len(Tr["u0"]); dm = float(M["Xr"][:, 2].median()) if len(M["Xr"]) else 1.0; naj = None
    starty = [np.zeros(3)] + [np.eye(3)[i] * sg * np.radians(25) for i in range(3) for sg in (-1, 1)]
    for r0 in starty:
        rv = torch.nn.Parameter(torch.tensor(r0, dtype=torch.float32)); t = torch.nn.Parameter(torch.zeros(3)); ld = torch.nn.Parameter(torch.full((n,), float(np.log(dm)))); k = torch.ones(n, dtype=torch.long)
        for _ in range(3):
            with torch.no_grad():
                Rr = Rm(rv); best = torch.full((n,), float("inf"))
                for kk in range(1, 7):
                    for dd in B.DG * dm:
                        l = B._strata(przewiduj_T(L, Rr, t, Tr["u0"], dd.expand(n), Tr["e0"], Tr["Et"], torch.full((n,), kk)), Tr["Ut"], Tr["wa"]); b = l < best
                        best[b], k[b], ld.data[b] = l[b], kk, float(np.log(dd))
            o = torch.optim.LBFGS([rv, t, ld], max_iter=100, line_search_fn="strong_wolfe")
            def zam():
                o.zero_grad(); l = B._strata(przewiduj_T(L, Rm(rv), t, Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], k), Tr["Ut"], Tr["wa"]).mean(); l.backward(); return l
            try:
                o.step(zam)
            except RuntimeError:
                break
        with torch.no_grad():
            q = float(B._strata(przewiduj_T(L, Rm(rv), t, Tr["u0"], ld.exp(), Tr["e0"], Tr["Et"], k), Tr["Ut"], Tr["wa"]).median())
        if naj is None or q < naj[0]:
            naj = (q, Rm(rv).detach(), t.detach().clone())
    q, Rr, t = naj; L2 = copy.deepcopy(L)
    with torch.no_grad():
        L2.w.data = L.w.data @ Rr.T; L2.p.data = L.p.data @ Rr.T + t
    return dict(M, L=L2, Xr=M["Xr"] @ Rr.T + t), dict(strata=q, obrot_st=float(np.degrees(np.arccos(np.clip((float(Rr.trace()) - 1) / 2, -1, 1)))), t=t.tolist())


def robot(s, modele, kat):
    O = R / kat; O.mkdir(parents=True, exist_ok=True); f = O / f"s{s}.json"
    if f.exists():
        return
    t0 = time.time(); MOD = pickle.load(open(R / modele, "rb")); M = MOD["M"]["W5c_wyr"] if "W5c_wyr" in MOD["M"] else MOD["M"]["W5c"]; W1 = MOD["M"]["W1_f"]
    w = B.Swiat(robot=s, szum_ziarno=[s, 61], rozmiar=(B.H, B.W)); z = w.zmysly; r = np.random.default_rng([s, 64])
    try:
        kamera_nowa(w, s); P = B.program(s + 50_000, max(KI), B.klucz(w.prawda()["perm"])); D = C.dziecinstwo(z, P, lambda: C.zdarzenie_lampy(w, r))
    finally:
        w.zamknij()
    stary = B.kamera_ucznia; B.kamera_ucznia = kamera_nowa
    try:
        T = B.egzamin(s)
    finally:
        B.kamera_ucznia = stary
    q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"]) for t in ("T0", "T3")}; Uf = np.where((D["LP"] < C.LAMPA_PX)[:, :, None, None], D["U"], np.nan); wyn = {}; info = {}
    wyn["W0"] = {t: B.miara(v[0].copy(), T[t]["u1"]) for t, v in q.items()}; wyn["W1_stary"] = {t: B.miara(X5.mlp_pred(W1, *v), T[t]["u1"]) for t, v in q.items()}
    wyn["W5c_stary"] = {t: B.miara(B.W5_pred(M, *v), T[t]["u1"]) for t, v in q.items()}
    for K in KI:
        ns = K // B.SEG; Dk = dict(U=Uf[:ns], E=D["E"][:ns], LP=D["LP"][:ns], F=np.zeros(Uf[:ns].shape[:3] + (16,), np.float16)); Tr = B.tory(Dk, ns, M["em"])
        Mp, info[f"poza_K{K}"] = poza(M, Tr, s) if len(Tr["u0"]) else (M, dict(brak_torow=True))
        wyn[f"W5c_poza_K{K}"] = {t: B.miara(B.W5_pred(Mp, *v), T[t]["u1"]) for t, v in q.items()}
        try:
            kol = B.kolejnosc_zagniezdzenie(dict(U=Uf[:ns], E=D["E"][:ns]), ns)[0]; Mz = C.uczen_W5c(dict(U=D["U"][:ns], E=D["E"][:ns], LP=D["LP"][:ns]), ns, s, kol)
            wyn[f"W5c_od_zera_K{K}"] = {t: B.miara(B.W5_pred(Mz, *v), T[t]["u1"]) for t, v in q.items()}
        except Exception as e:  # za mało torów na dopasowanie od zera: uczeń nie przewiduje ruchu
            wyn[f"W5c_od_zera_K{K}"] = {t: B.miara(v[0].copy(), T[t]["u1"]) for t, v in q.items()}; info[f"od_zera_K{K}"] = repr(e)
        u, e0, e1, _, du = B.pary(Dk, ns); Xw = np.c_[u / [B.W, B.H], e0, e1]
        Wd = dict(W1, m=B.Siec(Xw.shape[1], h=128, seed=s).fit(Xw, du, start=W1["m"], kroki=300)) if len(u) else W1
        wyn[f"W1_dostrojony_K{K}"] = {t: B.miara(X5.mlp_pred(Wd, *v), T[t]["u1"]) for t, v in q.items()}
    o = dict(robot=s, wyniki=wyn, info=info, czas_s=time.time() - t0)
    f.write_text(json.dumps(o, ensure_ascii=False, indent=1))
    print(time.strftime("%H:%M:%S"), s, {k: (round(v["T0"]["srednia"], 1), round(v["T3"]["srednia"], 1)) for k, v in wyn.items()}, {k: v.get("obrot_st") for k, v in info.items() if k.startswith("poza")}, flush=True)


if __name__ == "__main__":
    robot(int(sys.argv[2]), sys.argv[3], sys.argv[4])
