"""Buduje korpus bajtowy BabyLM 2026 Strict-Small (10 mln słów) do treningu: pliki źródłowe pocięte na bloki ~64 KB
na granicach linii, bloki przetasowane stałym ziarnem i sklejone — żeby ostatnie 5% (walidacja val bpb) miało ten sam
skład źródeł co trening. Wynik: data/babylm10m/train.bin. Uruchamiać: .venv/bin/python -I scripts/build_babylm.py"""
import glob
import random

blocks = []
for f in sorted(glob.glob("data/babylm10m/*.train.txt")):
    raw, a = open(f, "rb").read(), 0
    while a < len(raw):
        b = raw.find(b"\n", min(a + 65536, len(raw) - 1))
        b = len(raw) if b < 0 else b + 1
        blocks.append(raw[a:b])
        a = b
random.Random(0).shuffle(blocks)
out = b"".join(blocks)
open("data/babylm10m/train.bin", "wb").write(out)
print(len(blocks), "bloków,", len(out), "bajtów,", len(out.split()), "słów")
