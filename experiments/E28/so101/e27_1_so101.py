"""Most E27.1 → SO-101: ten sam kod E27.1 (dzieciństwo, egzamin T0–T6, modele M0–M5, B0) bez zmian, tylko ciało z ./cialo.py (SO-101).
Pliki E27 nie są modyfikowane; wyniki idą do logs/E28/so101/, nie do logs/E27/.
  python e27_1_so101.py egzamin 100-111
  python e27_1_so101.py bieg 100-111 100,300,1000 [-P 5] [--modele M0,M1,M2,M3,M4,M5]"""
import sys
from pathlib import Path

TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU.parents[1] / "E27"))
import e27_1  # noqa: E402  (wstawia katalog E27 na początek ścieżki)

sys.path.insert(0, str(TU))  # ./cialo.py przesłania cialo z E27
import egzamin  # noqa: E402

assert Path(sys.modules[egzamin.Cialo.__module__].__file__).resolve().parent == TU, "egzamin używa nie tego ciała"
e27_1.K = TU.parents[2] / "logs/E28/so101"

if __name__ == "__main__":
    import hashlib
    import os
    import pickle
    import time
    from multiprocessing import Pool
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    co, zakres = sys.argv[1], sys.argv[2]
    z0, z1 = map(int, zakres.split("-"))
    e27_1.K.mkdir(parents=True, exist_ok=True)
    if co == "egzamin":
        for s in range(z0, z1 + 1):
            f = e27_1.K / f"egzamin_s{s}.pkl"
            if not f.exists():
                T = egzamin.egzamin(s); pickle.dump(T, open(f, "wb"))
                print(s, {t: len(v.get("Y", v.get("Ya"))) for t, v in T.items() if t != "T6"}, "zasięg", round(float(T["T6"]["zasieg"]), 3), hashlib.sha256(f.read_bytes()).hexdigest()[:12], flush=True)
    else:
        import argparse
        p = argparse.ArgumentParser(); p.add_argument("co"); p.add_argument("ziarna"); p.add_argument("N"); p.add_argument("-P", type=int, default=5); p.add_argument("--modele", default="M0,M1,M2,M3,M4,M5"); a = p.parse_args()
        L = [(s, n, a.modele.split(",")) for n in map(int, a.N.split(",")) for s in range(z0, z1 + 1)]; t0 = time.time()
        with Pool(a.P) as pool:
            for i, r in enumerate(pool.imap_unordered(e27_1.jedno, sorted(L, key=lambda q: -q[1])), 1):
                if r:
                    print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {r} ({time.time() - t0:.0f} s)", flush=True)
        print("GOTOWE", flush=True)
