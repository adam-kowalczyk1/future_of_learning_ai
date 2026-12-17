"""E23, EKSPLORACYJNIE (po obejrzeniu wyników, bez werdyktów): skąd spadek w nowym wyglądzie. python scripts/E23_dodatki.py → logs/E23/bieg/dodatki.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_4_analiza import ci  # noqa: E402

KAT = Path("logs/E23/bieg"); J = lambda f: json.loads(f.read_text()); o = {}
S = sorted(p.parent for p in KAT.glob("s*/gotowe.json")); c = lambda x: ci(np.array(x, float)[~np.isnan(x)], 5.0)
for r in ("V1", "V1s", "V3", "V3S", "V2N"):
    for n, f in (("klocek zawsze widoczny", lambda q: q["brak"] == 0), ("klocek choć raz niewidoczny", lambda q: q["brak"] > 0)):
        x = [[q["sukces"] for q in J(p / f"proby_N_{r}.json")["wyniki"] if f(q)] for p in S]
        o[f"N {r}: {n}"] = dict(prob=sum(map(len, x)), sukces=c([np.mean(v) if v else np.nan for v in x]))
# przyczyny porażek
for k in ("D V0", "D V3", "K V3", "K V3_bez", "N V3", "N V3S", "N V1s"):
    q = [q for p in S for q in J(p / f"proby_{k.replace(' ', '_')}.json")["wyniki"] if q["swiat"] < 8]
    o[f"{k}: przyczyny"] = dict(prob=len(q), sukces=np.mean([x["sukces"] for x in q]), zakaz=np.mean([x["naruszenie"] for x in q]), koniec_ruchow=np.mean([not x["sukces"] and not x["naruszenie"] for x in q]))
# fałszywe osie: które życia
o["fałszywe osie S1 ruch bez"] = {p.name: J(p / "przewidywanie.json")["S1 ruch bez"]["zdarz"] for p in S if J(p / "przewidywanie.json")["S1 ruch bez"]["zdarz"]}
z = [q for p in S for q in J(p / "zmiany.json")["wyniki"]]
for w in ("zgięty chwytak", "zero serwa"):
    q = [x for x in z if x["zmiana"] == [w]]; o[w] = dict(przypadkow=len(q), zly_powod_bez_nie_wiem=np.mean([any(x["wniosek"].values()) and not x["nie_wiem"] for x in q]))
(KAT / "dodatki.json").write_text(json.dumps(o, indent=1, ensure_ascii=False, default=float)); print(json.dumps(o, indent=1, ensure_ascii=False, default=float))
