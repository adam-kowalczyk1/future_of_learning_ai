"""Zestawienie pilotażu: python pilot_zest.py KATALOG..."""
import glob, json, sys
import numpy as np
for k in sys.argv[1:]:
    for w in ("ideal", "stare", "kom", "wag", "pew", "ideal+Wkotu", "stare+Wkotu", "kom+Wkotu", "wag+Wkotu", "pew+Wkotu"):
        F = sorted(glob.glob(f"/Users/admin/future_of_learning_ai/logs/E30/{k}/z*/s*_{w}.json")); O = [o for f in F for o in json.load(open(f))["okresy"]]
        if O:
            C = [c for o in O for c in o["cele"]]; K = [x for c in C for x in c["kroki"]]
            print(f"{k:12s} {w:12s} okresów {len(O):2d} trafienia/okres {np.mean([sum(c['trafiony'] for c in o['cele']) for o in O]):.2f} dom {np.mean([sum(c['trafiony'] for c in o['cele']) for o in O if o['nazwa'] == 'P0']):.2f} zmiana {np.mean([sum(c['trafiony'] for c in o['cele']) for o in O if o['nazwa'] != 'P0'] or [np.nan]):.2f} | śledzenie med {np.median([x['sled'] for x in K]):.1f} ≤5 {np.mean([x['sled'] <= 5 for x in K]):.2f} | fałszywe „trafiłem” {np.mean([c['zadekl'] and not c['trafiony'] for c in C]):.2f} z {len(C)} celów | powroty {np.mean([x['powrot'] for x in K]):.2f} | {np.mean([o['sek'] for o in O]):.0f} s/okres")
