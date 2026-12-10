"""R4b: wybór ustawień ze strojenia (ziarna 90, 91; cztery przyczyny) — po polu pod krzywą PRAWDZIWEGO sukcesu, średnia z epizodów i ziaren.
Ta sama procedura dla każdej rodziny na obu ciałach: siatka 3 × 3, sprawdzenie, czy optimum leży na brzegu. Zapis: logs/R4b/wybor.json."""
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

OUT = Path("logs/R4b")
OSIE = dict(A_KOREKTA=("K", "forma"), BAYES=("prog", "pewnosc"), IDENT=("lam", "n_pch"))


def pole(e):
    t = np.array(sorted(map(int, e["oceny"])), float)
    s = np.array([e["oceny"][str(int(x))]["sukces"] for x in t])
    return float(((s[1:] + s[:-1]) / 2 * np.diff(t)).sum() / (t[-1] - t[0]))


if __name__ == "__main__":
    R = defaultdict(list)
    for f in sorted(OUT.glob("stroj_*.json")):
        o = json.loads(f.read_text())
        R[(o["cialo"], o["uczen"], json.dumps(o["ustawienia"], sort_keys=True))].append(o)
    wyb = {}
    for b in sorted({k[0] for k in R}):
        wyb[b] = {}
        for u in ("A_KOREKTA", "BAYES", "IDENT", "C_PIEC"):
            tab = {}
            for (bb, uu, ust), biegi in R.items():
                if (bb, uu) != (b, u):
                    continue
                ep = [e for o in biegi for e in o["epizody"]]
                tab[ust] = dict(pole=float(np.mean([pole(e) for e in ep])), n_biegow=len(biegi), po_przyczynie={p: round(float(np.mean([pole(e) for e in ep if e["zmiana"]["przyczyna"] == p])), 3) for p in sorted({e["zmiana"]["przyczyna"] for e in ep})},
                                trafne_deklaracje=None if ep[0]["deklaracja_koncowa"] is None else float(np.mean([e["deklaracja_koncowa"] == e["zmiana"]["przyczyna"] for e in ep])),
                                proby_pytan=float(np.mean([e["liczniki"]["pytania"] + e["liczniki"]["sprawdzenia"] for e in ep])))
            if not tab:
                continue
            zakres = {os_: sorted({json.loads(k)[os_] for k in tab}, key=lambda v: (isinstance(v, str), v)) for os_ in OSIE.get(u, ())}
            na_brzegu = lambda k: {os_: (not isinstance(json.loads(k)[os_], str)) and json.loads(k)[os_] in (w[0], w[-1]) for os_, w in zakres.items()}
            naj = max(tab, key=lambda k: (round(tab[k]["pole"], 6), -sum(na_brzegu(k).values())))  # przy remisie: ustawienie dalej od brzegu siatki
            ust, brzeg = json.loads(naj), na_brzegu(naj)
            wyb[b][u] = dict(ust, _pole=tab[naj]["pole"], _na_brzegu=brzeg, _tabela=tab)
            print(b, u, "wybór", ust, f"pole {tab[naj]['pole']:.3f}", "brzeg", brzeg)
            for k, v in sorted(tab.items(), key=lambda kv: -kv[1]["pole"]):
                print("   ", re.sub(r'[{}"]', "", k), f"pole {v['pole']:.3f}", v["po_przyczynie"], "trafne", v["trafne_deklaracje"], "pytań+sprawdzeń", round(v["proby_pytan"], 1), "n", v["n_biegow"])
    (OUT / "wybor.json").write_text(json.dumps(wyb, ensure_ascii=False, indent=1))
