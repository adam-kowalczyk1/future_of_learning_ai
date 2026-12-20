"""Podgląd na żywo (okno OpenCV): dzieciństwo E28-B oczami ucznia. Robot 198, kamera ucznia, punkty wybrane przez ucznia (narożniki)
i śledzone jego przepływem DIS. Zielone = poruszyły się w tym odcinku, białe = stoją. Klawisz q kończy.
  python podglad.py [ROBOT] [INTERAKCJE]"""
import sys

import cv2
import numpy as np

from e28b import KR, SEG, H, W, KAMERA, Swiat, dis, kamera_ucznia, klucz, probka, program, szary

if __name__ == "__main__":
    s = int(sys.argv[1]) if len(sys.argv) > 1 else 198; N = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    w = Swiat(robot=s, rozmiar=(H, W)); z = w.zmysly
    try:
        kamera_ucznia(w, s, KAMERA); P = program(s, N, klucz(w.prawda()["perm"])); D1 = dis(False)
        o = z.krok(np.zeros(6), KR); g = szary(o["rgb"][0]); cv2.namedWindow("E28-B: oczami ucznia", cv2.WINDOW_NORMAL); cv2.resizeWindow("E28-B: oczami ucznia", 960, 720)
        for i, c in enumerate(P):
            if i % SEG == 0:
                x = cv2.goodFeaturesToTrack(g, 300, 0.01, 8).reshape(-1, 2).astype(np.float32); x0 = x.copy()
            for _ in range(KR):
                o = z.krok(c, 1); g2 = szary(o["rgb"][0]); x = x + probka(D1.calc(g, g2, None), x); g = g2
                im = cv2.cvtColor(o["rgb"][0], cv2.COLOR_RGB2BGR); ruch = np.linalg.norm(x - x0, axis=1) >= 1.5
                for (u, v), m in zip(x, ruch):
                    cv2.circle(im, (int(u), int(v)), 3, (0, 220, 0) if m else (255, 255, 255), -1)
                cv2.putText(im, f"robot {s}  interakcja {i + 1}/{N}  t={o['czas']:.2f}s  ruszone punkty {int(ruch.sum())}/{len(x)}", (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                cv2.putText(im, "enkodery: " + " ".join(f"{e:+.2f}" for e in o["enkodery"]), (10, 48), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                cv2.imshow("E28-B: oczami ucznia", im)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    raise SystemExit
    finally:
        w.zamknij(); cv2.destroyAllWindows()
