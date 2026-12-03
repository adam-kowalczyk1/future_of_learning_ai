"""Diagnoza zestawów trudnych (Iteracja 79): ten sam model zliczeniowy na klasach, różne sposoby zamiany jego liczb na wynik zdania.
Zestaw trudny = trafność zwykłej sumy log-prawdopodobieństw < 40%. Uruchamiać po `scripts/blimp_count.py dump`.
  pełny      log p(zdanie) = log p(klasy | klasy) + log p(słowa | klasy)
  klasy      sam człon klasowy
  −częstość  log p(zdanie) − suma log p(słowo) (bez częstości samych słów)
  średnia    log p(zdanie) / liczba tokenów
  SLOR       (log p(zdanie) − suma log p(słowo)) / liczba tokenów
"""
import json
import sys

import numpy as np

sys.path.insert(0, ".")
from src.eval.blimp_eval import load_blimp  # noqa: E402

pairs = load_blimp("data/blimp")
uid = np.array([p[0] for p in pairs])
uids = sorted(set(uid.tolist()))
z = np.load("logs/blimp_count_parts_Cc512.npz")
var = {"pełny": z["lp"], "klasy": z["cls"], "−częstość": z["lp"] - z["uni"], "średnia": z["lp"] / z["ntok"], "SLOR": (z["lp"] - z["uni"]) / z["ntok"]}
by = {n: np.array([(v[: len(pairs)] > v[len(pairs) :])[uid == u].mean() for u in uids]) * 100 for n, v in var.items()}
hard = by["pełny"] < 40
out = {"n_hard": int(hard.sum()), "hard_sets": [u for u, h in zip(uids, hard) if h]}
for n, a in by.items():
    out[n] = {"macro": round(float(a.mean()), 2), "hard": round(float(a[hard].mean()), 2), "rest": round(float(a[~hard].mean()), 2), "below40": int((a < 40).sum()), "below20": int((a < 20).sum())}
    print(n.ljust(10), out[n])
good_len, bad_len = z["ntok"][: len(pairs)], z["ntok"][len(pairs) :]
gu, bu = z["uni"][: len(pairs)], z["uni"][len(pairs) :]
h = np.isin(uid, out["hard_sets"])
out["uni_favors_bad"] = {"hard": round(float((bu > gu)[h].mean()) * 100, 1), "rest": round(float((bu > gu)[~h].mean()) * 100, 1)}
out["bad_shorter"] = {"hard": round(float((bad_len < good_len)[h].mean()) * 100, 1), "rest": round(float((bad_len < good_len)[~h].mean()) * 100, 1)}
print("pary, w których zdanie złe ma częstsze słowa (suma log p słów): trudne", out["uni_favors_bad"]["hard"], "% | pozostałe", out["uni_favors_bad"]["rest"], "%")
print("pary, w których zdanie złe jest krótsze w tokenach: trudne", out["bad_shorter"]["hard"], "% | pozostałe", out["bad_shorter"]["rest"], "%")
json.dump(out, open("logs/blimp_diag.json", "w"), indent=1, ensure_ascii=False)
