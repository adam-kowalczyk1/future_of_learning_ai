"""E33, opis po wyniku (bez werdyktu): zasłonięte przez ramię czy poza kadrem; jakość modelu z dzieciństwa a błąd robota; ile błędu to jeden wspólny zły świat."""
import glob, json, re, sys
import numpy as np
sys.path.insert(0, "experiments/E33")
import e33 as G
Z = {}
for f in sorted(glob.glob("logs/E33/zycia/*.json")):
    for k, v in json.load(open(f)).items():
        zr, w = k.split("|")
        if w != "G1": continue
        s = int(re.search(r"s(\d+)_C", zr)[1]); K = [q for o in json.load(open(zr))["okresy"] for c in o["cele"] for q in c["kroki"]]
        Z.setdefault(s, []).append(np.c_[np.array(v, float), [0 <= q["u2"][0] < 640 and 0 <= q["u2"][1] < 480 for q in K], [q["u2"] for q in K]])
A = {s: np.concatenate(x) for s, x in Z.items()}; R = sorted(A)
mr = lambda war, c=4: (round(float(np.median([np.median(A[s][war(A[s]), c]) for s in R if war(A[s]).any()])), 1), int(sum(war(A[s]).sum() for s in R)), round(float(np.mean(np.concatenate([A[s][war(A[s]), c] for s in R]) <= 10)), 2))
for n, kadr in (("za ramieniem, w kadrze", 1), ("poza kadrem", 0)):
    print(n, "| wszystkie", mr(lambda a: (a[:, 3] == 0) & (a[:, 8] == kadr)), "| ≥3", mr(lambda a: (a[:, 3] == 0) & (a[:, 8] == kadr) & (a[:, 2] >= 3)), "| pierwszy raz G1", mr(lambda a: (a[:, 6] == 1) & (a[:, 8] == kadr)), "C", mr(lambda a: (a[:, 6] == 1) & (a[:, 8] == kadr), 7))
print("ta sama długość ruchu (≥40 px), pozy widoczne po ≥3:", mr(lambda a: (a[:, 3] == 1) & (a[:, 2] >= 3) & (a[:, 5] >= 40)), "zasłonięte po ≥3:", mr(lambda a: (a[:, 3] == 0) & (a[:, 2] >= 3) & (a[:, 5] >= 40)))
for s in R:
    M = G.model(s); C = G.Cialo(M); a = A[s]; h = (a[:, 3] == 0); g = h & (a[:, 2] >= 3); ok = [round(float(np.median(a[g & (a[:, 0] == i), 4])), 0) if (g & (a[:, 0] == i)).any() else None for i in range(10)]
    print(s, "przeguby nieznane z dzieciństwa", len(C.slabe), "| ≥3:", round(float(np.median(a[g, 4])), 1), "n", int(g.sum()), "| wszystkie", round(float(np.median(a[h, 4])), 1), "| widoczne", round(float(np.median(a[~h, 4])), 1), "| ≥3 wg okresu", ok)
