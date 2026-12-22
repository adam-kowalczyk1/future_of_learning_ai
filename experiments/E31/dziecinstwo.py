"""E31: dzieciństwo nowych robotów (potrzebne tylko wariantowi B): dane jak w E28.5 pakiet A (ten sam zamrożony kod), potem jeden model W5c_wyr i mapa komenda → enkoder.
Bez egzaminu E28 i bez pozostałych modeli.   python dziecinstwo.py ROBOT"""
import pickle
import sys
import time
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / "experiments/E28"))
import e285_pakiet as K  # noqa: E402

B, C, X5 = K.B, K.C, K.X5


def robot(s, N=1000):
    O = R / "logs/E31/dzieci"; fd, fm = O / f"dane_s{s}.npz", O / f"modele_s{s}.pkl"; ns = N // B.SEG
    if not fd.exists():
        t0 = time.time(); w = B.Swiat(robot=s, rozmiar=(B.H, B.W)); r = np.random.default_rng([s, 41]); r_ev = np.random.default_rng([s, 43])
        try:
            B.kamera_ucznia(w, s, B.KAMERA); P = B.program(s, N, B.klucz(w.prawda()["perm"])); ck = O / f"ck_s{s}.npz"; D, EV = K.dziecinstwo_okno(w.zmysly, P, lambda: C.zdarzenie_lampy(w, r), r_ev, ck); perm = w.prawda()["perm"]
        finally:
            w.zamknij()
        np.savez_compressed(fd, **D, EV=EV, perm=perm, czas_sym_s=time.time() - t0); ck.unlink()
    if not fm.exists():
        Z = np.load(fd); LP = Z["LP3"][np.arange(len(Z["EV"])), :, Z["EV"] - 1]; base = dict(U=Z["U"], E=Z["E"], F=np.zeros(Z["U"].shape[:3] + (16,), np.float16))
        kol = B.kolejnosc_zagniezdzenie(dict(base, LP=LP, U=np.where((LP < 1.0)[:, :, None, None], Z["U"], np.nan)), ns)[0]; M = C.uczen_W5c(dict(base, LP=LP), ns, s, kol)
        pickle.dump(dict(M=dict(W5c_wyr=M), mapa=X5.mapa_komend(s, fd)[0], kol=dict(wyr=kol)), open(fm, "wb")); print(time.strftime("%H:%M:%S"), s, "model gotowy", flush=True)


if __name__ == "__main__":
    robot(int(sys.argv[1]))
