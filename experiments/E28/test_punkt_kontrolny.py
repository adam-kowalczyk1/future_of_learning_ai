"""Sprawdzenie punktu kontrolnego W5c (dopisek 5c): dzieciństwo przerwane i wznowione = dzieciństwo bez przerwy, bit w bit. Robot pilotażowy 198, 6 odcinków."""
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e28b as B  # noqa: E402
import w5c  # noqa: E402

S, N = 198, 30


def bieg(ck=None, przerwij=None):
    w = B.Swiat(robot=S, rozmiar=(B.H, B.W)); z = w.zmysly; r = np.random.default_rng([S, 41]); kat = {}; ocena = B.kategorie(w)
    def oko(sg, t, x):
        if sg == przerwij:
            raise KeyboardInterrupt
        if x is not None and sg % 2 == 0:
            kat[sg] = ocena(x)  # zużywa obserwacje (szum enkoderów) jak w biegu
    try:
        B.kamera_ucznia(w, S, B.KAMERA); P = B.program(S, N, B.klucz(w.prawda()["perm"]))
        return w5c.dziecinstwo(z, P, lambda: w5c.zdarzenie_lampy(w, r), oko, ck, co_s=0), kat
    finally:
        w.zamknij()


if __name__ == "__main__":
    ck = Path(tempfile.mkdtemp()) / "ck.npz"; t0 = time.time()
    A, ka = bieg(); t1 = time.time()
    try:
        bieg(ck, przerwij=4)
    except KeyboardInterrupt:
        pass
    assert int(np.load(ck)["s"]) == 4; t2 = time.time()
    C, kc = bieg(ck); t3 = time.time()
    for q in ("U", "E", "LP"):
        assert np.array_equal(A[q], C[q], equal_nan=True), q
    assert ka == kc
    print(f"OK: wznowione = bez przerwy (U, E, LP, kategorie). Czas: pełny {t1 - t0:.0f} s, wznowienie po 4/6 odcinkach {t3 - t2:.0f} s")
