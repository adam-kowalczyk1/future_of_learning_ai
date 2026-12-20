"""Diagnostyka śledzenia (eksperymentator, NIE uczeń): robot 199, N = 300, te same narożniki ucznia śledzone trzema sposobami:
surowy (jak e28b), gladki (DIS z propagacją i wygładzaniem), gladki_fb (gładki + odrzucenie toru, który po śledzeniu wstecz nie wraca na < 3 px).
Prawda z kotwic (głębia + segmentacja). Mierzy błąd śledzenia i trafność reguły członów (w5z.etykiety) dla odcinków 1, 2 i 5 interakcji.
  python diagnoza_sledzenia.py"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5z as Wz  # noqa: E402

R = Path(__file__).resolve().parents[2]; OUT = R / "logs/E28/w5z/diagnoza"
SPOSOBY = ("surowy", "gladki", "gladki_fb")

if __name__ == "__main__":
    s, N = 199, 300; w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); z = w.zmysly
    try:
        B.kamera_ucznia(w, s, B.KAMERA); P = B.program(s, N, B.klucz(w.prawda()["perm"])); ns = N // B.SEG
        DIS = {"surowy": B.dis(False), "gladki": B.dis(True), "gladki_fb": B.dis(True)}
        U = {m: np.full((ns, B.MAXP, B.SEG + 1, 2), np.nan, np.float32) for m in SPOSOBY}; V = np.full((ns, B.MAXP, B.SEG + 1, 2), np.nan, np.float32); C = np.full((ns, B.MAXP), -1); E = np.zeros((ns, B.SEG + 1, 6), np.float32)
        o = z.krok(np.zeros(6), B.KR); g = B.szary(o["rgb"][0])
        for sg in range(ns):
            x0 = cv2.goodFeaturesToTrack(g, B.MAXP, 0.01, 8).reshape(-1, 2).astype(np.float32); n = len(x0); X = {m: x0.copy() for m in SPOSOBY}; zy = {m: np.ones(n, bool) for m in SPOSOBY}
            q = w.punkty(x0); C[sg, :n] = np.where(q["na_ramieniu"], q["czlon"], -1); V[sg, :n, 0] = x0; E[sg, 0] = o["enkodery"]
            for m in SPOSOBY:
                U[m][sg, :n, 0] = x0
            for t in range(B.SEG):
                kl = [g]
                for _ in range(B.KR):
                    o = z.krok(P[sg * B.SEG + t], 1); g2 = B.szary(o["rgb"][0]); kl.append(g2)
                    for m in SPOSOBY:
                        X[m] = X[m] + B.probka(DIS[m].calc(g, g2, None), np.clip(X[m], 0, [B.W - 1, B.H - 1]).astype(np.float32))
                    g = g2
                xs = U["gladki_fb"][sg, :n, t].copy(); xb = X["gladki_fb"].copy()
                for i in range(B.KR, 0, -1):
                    xb = xb + B.probka(DIS["gladki_fb"].calc(kl[i], kl[i - 1], None), np.clip(xb, 0, [B.W - 1, B.H - 1]).astype(np.float32))
                zy["gladki_fb"] &= ~(np.linalg.norm(xb - xs, axis=1) >= 3.0)
                p = w.rzut(); V[sg, :n, t + 1] = np.where(p["widoczny"][:, None], p["uv"], np.nan); E[sg, t + 1] = o["enkodery"]
                for m in SPOSOBY:
                    zy[m] &= (X[m][:, 0] >= 0) & (X[m][:, 0] <= B.W - 1) & (X[m][:, 1] >= 0) & (X[m][:, 1] <= B.H - 1); X[m] = np.clip(X[m], 0, [B.W - 1, B.H - 1]).astype(np.float32)
                    U[m][sg, :n, t + 1] = np.where(zy[m][:, None], X[m], np.nan)
    finally:
        w.zamknij()
    czl = sorted(set(C[C >= 0].tolist())); KT = np.where(C >= 0, np.searchsorted(czl, C) + 1, 0)
    np.savez_compressed(OUT / "sledzenie.npz", V=V, C=C, KT=KT, E=E, **{f"U_{m}": U[m] for m in SPOSOBY})
    perm = np.load(R / "logs/E28/e28b/pilot/dane_s199.npz")["perm"]; kol = [int(np.flatnonzero(perm == j)[0]) for j in range(6)]; wyn = {}
    for m in SPOSOBY:
        ram = (C >= 0)[:, :, None] & ~np.isnan(U[m][..., 0]) & ~np.isnan(V[..., 0]); bl = np.linalg.norm(U[m] - V, axis=-1)
        wyn[m] = {"blad": {t: dict(mediana=round(float(np.median(bl[:, :, t][ram[:, :, t]])), 2), p90=round(float(np.percentile(bl[:, :, t][ram[:, :, t]], 90)), 1), zachowane_na_ramieniu=int(ram[:, :, t].sum())) for t in (1, 2, 5)}}
        for L in (1, 2, 5):  # odcinki krótsze: każde okno L kolejnych interakcji jako osobny odcinek (start = granica odcinka 0)
            Ul, El = U[m][:, :, :L + 1], E[:, :L + 1]; D = dict(U=Ul, E=El); em = E.reshape(-1, 6).mean(0); Tr = B.tory(D, ns, em)
            ok = (~np.isnan(Ul[:, :, 0, 0])) & (np.nanmax(np.linalg.norm(Ul - Ul[:, :, :1], axis=-1), -1) >= B.RUCH_PX); kt = torch.tensor(KT[ok])
            dol, gora, do_dop, jedn = Wz.etykiety(Tr, kol); poz = torch.tensor([kol.index(j) for j in range(6)])
            Ec = torch.cat([Tr["e0"][:, None], Tr["Et"]], 1); zm = (Ec[:, 1:] - Ec[:, :-1]).abs().max(1).values > Wz.ZERO  # [n,6] kanały ruszone
            zm_poz = zm[:, poz.argsort()]; rown = torch.ones(len(kt), dtype=torch.bool)  # etykieta równoważna prawdzie: między dol a prawdą żaden kanał się nie ruszał
            for i in range(len(kt)):
                a, b = sorted((int(dol[i]), int(kt[i])))
                rown[i] = (kt[i] > 0) and not bool(zm_poz[i, a:b].any())
            wyn[m][f"odcinek_{L}"] = dict(poruszone=len(kt), poruszone_na_ramieniu=round(float((kt > 0).float().mean()), 3), do_dop=int(do_dop.sum()),
                                           do_dop_rownowazne_prawdzie=round(float(rown[do_dop].float().mean()), 3), jednoznaczne=int(jedn.sum()), jednoznaczne_trafne=round(float((dol[jedn] == kt[jedn]).float().mean()), 3))
        print(m, json.dumps(wyn[m], ensure_ascii=False), flush=True)
    (OUT / "sledzenie.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
