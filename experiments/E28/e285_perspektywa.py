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

STARTY = [np.zeros(3)] + [np.eye(3)[i] * sg * np.radians(25) for i in range(3) for sg in (-1, 1)]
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


def _model_w_pozie(M, Rr, t):
    L2 = copy.deepcopy(M["L"])
    with torch.no_grad():
        L2.w.data = M["L"].w.data @ Rr.T; L2.p.data = M["L"].p.data @ Rr.T + t
    return dict(M, L=L2, Xr=M["Xr"] @ Rr.T + t)


def poza(M, Tr, seed, starty=None):
    """Uczeń szacuje tylko 6 parametrów (obrót, przesunięcie) całego swojego łańcucha: na przemian łączy każdy nowy tor z najbliższym przednim punktem własnego
    modelu ciała (promień malejący 30 → 8 px) i dopasowuje położenie kamery tak, by punkty modelu leżały na torach i ruszały się tak samo. 7 startów obrotu
    wokół środka modelu ciała; wybór startu po średnim błędzie uciętym na 50 (niepołączony tor = 50)."""
    L, Xr, kc = M["L"], M["Xr"], M["k"]; n = len(Tr["u0"]); u0, Ut, wa = Tr["u0"], Tr["Ut"], Tr["wa"]; seg = np.asarray(Tr["seg"]); sr = Xr.median(0).values; H = torch.nn.functional.huber_loss; naj = None
    for r0 in starty if starty is not None else STARTY:
        rv = torch.nn.Parameter(torch.tensor(r0, dtype=torch.float32)); t = torch.nn.Parameter((sr - sr @ Rm(rv).T).detach().clone()); prom = 30.0
        for _ in range(12):
            with torch.no_grad():
                Mp = _model_w_pozie(M, Rm(rv), t); idx = torch.full((n,), -1)
                for sg in np.unique(seg):
                    it = np.flatnonzero(seg == sg); X = Mp["L"].ruch(Mp["Xr"], Tr["e0"][it[0]].expand(len(Xr), 6), kc); uv, z = Mp["L"].rzut(X), X[:, 2]
                    dd = torch.cdist(u0[it], uv); z_ = torch.where(dd < prom, z.expand_as(dd), torch.inf); prz = z_ <= 1.03 * z_.min(1, keepdim=True).values; dd = torch.where(prz, dd, torch.inf); m = dd.min(1)
                    idx[it] = torch.where(m.values < prom, m.indices, -1)
            ok = idx >= 0; prom = max(8.0, 0.7 * prom)
            if int(ok.sum()) < 20:
                break
            x, kk, a, b, w_, e0, E = Xr[idx[ok]], kc[idx[ok]], u0[ok], Ut[ok], wa[ok], Tr["e0"][ok], Tr["Et"][ok]; o = torch.optim.LBFGS([rv, t], max_iter=40, line_search_fn="strong_wolfe")

            def strata():
                Rr = Rm(rv); f = lambda e: L.rzut(L.ruch(x, e, kk) @ Rr.T + t); p0 = f(e0); q = H(p0, a, delta=5.0, reduction="none").sum(-1)
                r_ = torch.stack([H(f(E[:, i]) - p0, b[:, i] - a, delta=5.0, reduction="none").sum(-1) * w_[:, i] for i in range(E.shape[1])], 1).sum(1) / w_.sum(1).clamp(min=1)
                return q + r_

            def zam():
                o.zero_grad(); l = strata().mean(); l.backward(); return l
            try:
                o.step(zam)
            except RuntimeError:
                break
        with torch.no_grad():
            q = torch.full((n,), 50.0)
            if int(ok.sum()) >= 20:
                q[ok] = strata().clamp(max=50.0)
            q = float(q.mean())  # średnia ucięta na 50: niepołączony albo źle przewidziany tor kosztuje tyle samo
        if naj is None or q < naj[0]:
            naj = (q, Rm(rv).detach(), t.detach().clone(), float(ok.float().mean()))
    q, Rr, t, po = naj
    return _model_w_pozie(M, Rr, t), dict(strata=q, polaczone=po, obrot_st=float(np.degrees(np.arccos(np.clip((float(Rr.trace()) - 1) / 2, -1, 1)))), t=t.tolist())


def robot(s, modele, kat):
    O = R / kat; O.mkdir(parents=True, exist_ok=True); f = O / f"s{s}.json"
    if f.exists():
        return
    t0 = time.time(); MOD = pickle.load(open(R / modele, "rb")); M = MOD["M"]["W5c_wyr"] if "W5c_wyr" in MOD["M"] else MOD["M"]["W5c"]; W1 = MOD["M"]["W1_f"]
    fd = O / f"dane_s{s}.pkl"
    if not fd.exists():  # świat i egzamin w nowym widoku osobno od dopasowań (do ponownych analiz)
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
        pickle.dump(dict(D=D, T=T), open(fd, "wb"))
    Z = pickle.load(open(fd, "rb")); D, T = Z["D"], Z["T"]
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
