"""Korpus KLAS słów (Iteracja 75): każdy token korpusu BabyLM zastąpiony jednym bajtem = numerem swojej klasy dystrybucyjnej.

Klasy (k = 254, src/data/words.py) i liczności p(słowo | klasa) WYŁĄCZNIE z pierwszych 95% bajtów. Klasa znaku nowej linii
dostaje numer 10, żeby stały prefiks zamrożonego ewaluatora BLiMP („\\n” = bajt 10) znaczył to samo co w treningu.
Wynik: data/babylm10m/cls254.bin (ciąg klas) + cls254_meta.npz (słownik, klasa i log p(słowo | klasa) dla każdego słowa).
Uruchamiać: .venv/bin/python scripts/build_class_corpus.py
"""
import sys
import time

import numpy as np

sys.path.insert(0, ".")
from src.data.words import WordKeys, tokenize  # noqa: E402

t0 = time.time()
raw = np.fromfile("data/babylm10m/train.bin", dtype=np.uint8)
split = int(len(raw) * 0.95)
wk = WordKeys(raw[:split], k=254)
start, h, _ = tokenize(raw)
ids, cls = wk.ids(h), wk.cls.copy()
nl = int(cls[wk.ids(tokenize(np.frombuffer(b"\n", dtype=np.uint8))[1])[0]])
a, b = cls == nl, cls == 10
cls[a], cls[b] = 10, nl
cls[ids].astype(np.uint8).tofile("data/babylm10m/cls254.bin")
tr = ids[start < split]
V = len(wk.uh)  # id słów 1..V; 0 = spoza słownika
cw, cc = np.bincount(tr, minlength=V + 1), np.bincount(cls[tr], minlength=256)
logpwc = np.log(np.maximum(cw, 1) / np.maximum(cc[cls], 1))
logpwc[0] = -np.log(V)
prep = round(time.time() - t0, 1)
np.savez("data/babylm10m/cls254_meta.npz", uh=wk.uh, cls=cls, logpwc=logpwc, eos=10, prep_s=prep)
print(f"tokenów {len(ids)}, w tym treningowych {len(tr)}; słownik {V}; niepustych klas {len(np.unique(cls[1:]))}; klasa nowej linii → 10; przygotowanie {prep} s")
