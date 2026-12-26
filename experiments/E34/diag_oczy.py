"""E34, etap 2: same oczy na tych samych klatkach. D415=1 python diag_oczy.py ZIARNO KTO(n|SIEC.pt) SIEC1.pt SIEC2.pt ... ; zapisuje też arkusz najgorszych klatek"""
import sys
import cv2, numpy as np, torch
import uczen as U
from egzamin import WAR, wczytaj


def main():
    z, kto = int(sys.argv[1]), sys.argv[2]; n = 100; kl = U.Klasa(n, z, 4, wyg=700_000_000 + z * 1000, bank=300, **WAR["S2"]); sw = kl.sw; sw.lmin = 1.; na = U.nauczyciel("logs/E34/nauczyciel_d415.pt"); st = None if kto == "n" else wczytaj(kto); h = torch.zeros((1, n, 512), device=U.URZ); X = [[], [], [], [], []]
    for t in range(90):
        i1, i2, c = kl.widok(); q = kl.pomoc(); w = sw.wid.copy(); an = na(torch.as_tensor(sw.obs()), False)[2].detach().numpy()
        for l, v in zip(X, (i1[w], c[w].copy(), q[w], an[w], kl.op1[w] * 1.)): l.append(v)
        if st is None: a = an
        else: a, h = st.krok(i1, i2, c, h)
        kon = kl.krok(a)[3]["koniec"]; h = h * torch.as_tensor(1. - kon, device=U.URZ, dtype=torch.float32)[None, :, None]
    kl.oczy.koniec(); I, c, q, an, op = (np.concatenate(x) for x in X); od = np.linalg.norm(q[:, :3], axis=1) * 100; print(f"{len(I)} klatek, kieruje {kto}, udział odległości 0–30–60–120–250: {np.histogram(od, [0, 30, 60, 120, 250, 900])[0] / len(od)}")
    for p in sys.argv[3:]:
        s = wczytaj(p); e, zz = [], []
        for k in range(0, len(I), 500):
            with torch.no_grad(): g = s.oczy(U.T1(I[k:k + 500]), torch.zeros((len(I[k:k + 500]), 1, U.HN, U.WN), device=U.URZ), torch.as_tensor(c[k:k + 500], device=U.URZ))[1].cpu().numpy()
            e.append(np.linalg.norm(g[:, :3] - q[k:k + 500, :3], axis=1) * 100); zz.append(g)
        e = np.concatenate(e); zz = np.concatenate(zz); print(p.split("/")[-2] + ":", " | ".join(f"{a}–{b}: {np.median(e[g]):.0f} (90% {np.percentile(e[g], 90):.0f})" for a, b in ((0, 30), (30, 60), (60, 120), (120, 250), (250, 900)) for g in [(od >= a) & (od < b)]), f"| całość {np.median(e):.1f} mm; opóźnienie 1 krok {np.median(e[op == 1]):.1f}, 2 kroki {np.median(e[op == 2]):.1f}")
    g = np.flatnonzero((od > 30) & (od < 120)); j = g[np.argsort(-e[g])]; pick = np.r_[j[:len(j) // 5][::max(1, len(j) // 5 // 16)][:16], j[len(j) // 2:][:: max(1, len(j) // 2 // 16)][:16]]; A = []
    for k in pick: im = cv2.resize(I[k][:, :, ::-1], (320, 176)); cv2.putText(im, f"odl {od[k]:.0f} blad {e[k]:.0f} mm", (4, 14), 0, .45, (0, 255, 255), 1); A.append(im)
    cv2.imwrite("/private/tmp/claude-501/s/105023931708/scratchpad/film/oczy.png", np.vstack([np.hstack(A[r:r + 6]) for r in range(0, 30, 6)]))


if __name__ == "__main__": main()
