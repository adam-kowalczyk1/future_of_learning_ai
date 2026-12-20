"""Diagnostyka W5z (strona eksperymentatora, NIE uczeń): dzieciństwo jak w e28b (robot 199, N = 300), ale eksperymentator kotwiczy narożniki ucznia
w ciele (głębia + segmentacja) i na każdej granicy interakcji zapisuje ich prawdziwe położenie, widoczność i człon. Mierzy:
(1) błąd śledzenia ucznia, (2) trafność reguły członów (`w5z.etykiety`) na prawdziwych torach, (3) W5z z prawdziwymi etykietami i/lub prawdziwymi torami.
  python diagnoza_w5z.py"""
import json
import pickle
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5z as Wz  # noqa: E402

R = Path(__file__).resolve().parents[2]; OUT = R / "logs/E28/w5z/diagnoza"

if __name__ == "__main__":
    s, N = 199, 300; OUT.mkdir(parents=True, exist_ok=True); w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); z = w.zmysly
    try:
        B.kamera_ucznia(w, s, B.KAMERA); k2 = B.klucz(w.prawda()["perm"]); P = B.program(s, N, k2); D1 = B.dis(False); ns = N // B.SEG
        U = np.full((ns, B.MAXP, B.SEG + 1, 2), np.nan, np.float32); V = U.copy(); C = np.full((ns, B.MAXP), -1); E = np.zeros((ns, B.SEG + 1, 6), np.float32)
        o = z.krok(np.zeros(6), B.KR); g = B.szary(o["rgb"][0])
        for sg in range(ns):
            x = cv2.goodFeaturesToTrack(g, B.MAXP, 0.01, 8).reshape(-1, 2).astype(np.float32); n = len(x); zyje = np.ones(n, bool)
            q = w.punkty(x); C[sg, :n] = np.where(q["na_ramieniu"], q["czlon"], -1); U[sg, :n, 0] = V[sg, :n, 0] = x; E[sg, 0] = o["enkodery"]
            for t in range(B.SEG):
                for _ in range(B.KR):
                    o = z.krok(P[sg * B.SEG + t], 1); g2 = B.szary(o["rgb"][0]); x = x + B.probka(D1.calc(g, g2, None), x); g = g2
                zyje &= (x[:, 0] >= 0) & (x[:, 0] <= B.W - 1) & (x[:, 1] >= 0) & (x[:, 1] <= B.H - 1); x = np.clip(x, 0, [B.W - 1, B.H - 1]).astype(np.float32)
                p = w.rzut(); U[sg, :n, t + 1] = np.where(zyje[:, None], x, np.nan); V[sg, :n, t + 1] = np.where(p["widoczny"][:, None], p["uv"], np.nan); E[sg, t + 1] = o["enkodery"]
    finally:
        w.zamknij()
    czl = sorted(set(C[C >= 0].tolist())); KT = np.where(C >= 0, np.searchsorted(czl, C) + 1, 0)  # człon = pozycja w łańcuchu (ciała w kolejności drzewa)
    np.savez_compressed(OUT / "dane.npz", U=U, V=V, C=C, KT=KT, E=E, czlony=np.array(czl))
    wyn = {"czlony_ciala_id": czl}
    ram = (C >= 0)[:, :, None] & ~np.isnan(U[..., 0]) & ~np.isnan(V[..., 0]); bl = np.linalg.norm(U - V, axis=-1)
    wyn["blad_sledzenia_px"] = {f"po_{t}_interakcjach": dict(mediana=float(np.median(bl[:, :, t][ram[:, :, t]])), p90=float(np.percentile(bl[:, :, t][ram[:, :, t]], 90)), n=int(ram[:, :, t].sum())) for t in range(1, B.SEG + 1)}
    perm = np.load(R / "logs/E28/e28b/pilot/dane_s199.npz")["perm"]; kol = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]
    D = dict(U=U, E=E, F=np.zeros(U.shape[:3] + (16,), np.float16)); em = E.reshape(-1, 6).mean(0); Tr = B.tory(D, ns, em)
    kt = torch.tensor(KT[Tr["seg"], np.nonzero((~np.isnan(U[:, :, 0, 0])) & (np.nanmax(np.linalg.norm(U - U[:, :, :1], axis=-1), -1) >= B.RUCH_PX))[1]])
    dol, gora, do_dop, jedn = Wz.etykiety(Tr, kol)
    wyn["tory_poruszone"] = len(kt); wyn["poruszone_na_ramieniu"] = float((kt > 0).float().mean())
    wyn["etykiety"] = dict(jednoznaczne=int(jedn.sum()), jednoznaczne_na_ramieniu=float((kt[jedn] > 0).float().mean()), jednoznaczne_trafne=float((dol[jedn] == kt[jedn]).float().mean()),
                           do_dopasowania=int(do_dop.sum()), do_dop_na_ramieniu=float((kt[do_dop] > 0).float().mean()))
    T = pickle.load(open(R / "logs/E28/e28b/pilot/egzamin_s199.pkl", "rb")); q = {t: (T[t]["u0"], T[t]["e0"], T[t]["e1"]) for t in ("T0", "T3")}

    def ocen(nazwa, Tr_, etyk):
        Tr_ = {k: v for k, v in Tr_.items()}; m = etyk > 0; S = {k: v[m] if torch.is_tensor(v) else v[m.numpy()] for k, v in Tr_.items()}; kk = etyk[m]
        # W5z z podanymi etykietami: te same kroki co w5z.W5z (wiele startów LBFGS, odrzucenie, chmura)
        naj = None
        for st in range(8):
            L = B.Lan(kol, torch.Generator().manual_seed(7000 + st)); ld = torch.nn.Parameter(torch.zeros(len(kk)))
            try:
                Wz._lbfgs(L, ld, S, kk, 300)
            except RuntimeError:
                continue
            with torch.no_grad():
                sc = B._strata(L.przewiduj(S["u0"], ld.exp(), S["e0"], S["Et"], kk), S["Ut"], S["wa"])
            if naj is None or float(sc.median()) < naj[0]:
                naj = (float(sc.median()), L, ld, sc)
        mq, L, ld, sc = naj; dob = sc < 4.0
        with torch.no_grad():
            Xr = L.ruch(L.wstecz(S["u0"][dob], ld.exp()[dob]), S["e0"][dob], kk[dob], True)
        M = dict(L=L, Xr=Xr, k=kk[dob], em=em); w_ = {t: float(np.median(np.linalg.norm(B.W5_pred(M, *v) - T[t]["u1"], axis=1))) for t, v in q.items()}
        wyn[nazwa] = dict(mediana_straty=mq, w_modelu=int(dob.sum()), egzamin_mediana_px=w_); print(nazwa, wyn[nazwa], flush=True)
    # (a) prawdziwe tory (rzut kotwic) + prawdziwe etykiety → górna granica klasy modelu i przewidywania przez chmurę
    TrV = B.tory(dict(U=np.where(np.isnan(V), np.nan, V), E=E, F=D["F"]), ns, em); ktV = torch.tensor(KT[TrV["seg"], np.nonzero((~np.isnan(V[:, :, 0, 0])) & (np.nanmax(np.linalg.norm(V - V[:, :, :1], axis=-1), -1) >= B.RUCH_PX))[1]])
    ocen("prawdziwe_tory_prawdziwe_czlony", TrV, ktV)
    ocen("tory_ucznia_prawdziwe_czlony", Tr, kt)
    ocen("tory_ucznia_czlony_z_reguly_jednoznaczne", Tr, torch.where(jedn, dol, torch.zeros_like(dol)))
    wyn["W0_mediana_px"] = {t: float(np.median(np.linalg.norm(T[t]["u0"] - T[t]["u1"], axis=1))) for t in q}
    (OUT / "wynik.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1)); print(json.dumps({k: v for k, v in wyn.items() if k in ("blad_sledzenia_px", "etykiety", "poruszone_na_ramieniu", "W0_mediana_px")}, ensure_ascii=False))
