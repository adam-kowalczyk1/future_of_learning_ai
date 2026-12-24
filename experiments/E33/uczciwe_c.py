"""E33, sprawdzenie uczciwości H2 (po wyniku): zapisane przewidywanie C powstało PRZED ruchem, z komendy; geometria dostaje enkodery PO ruchu.
Tu uczeń C jest odtwarzany z zapisu (te same obserwacje, bez symulatora) i dostaje te same enkodery po ruchu. Kontrola odtworzenia: jego zwykłe przewidywanie musi się zgadzać z zapisanym.
  python uczciwe_c.py ROBOT  → logs/E33/c_enk/sROBOT.json: na życie lista [błąd C z enkoderami, |odtworzone − zapisane|]"""
import json, sys
from pathlib import Path
import numpy as np
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / d) for d in ("E28", "E29", "E30", "E31")]
import e31 as Q, jednostki as J
J.torch.set_num_threads(1); s = int(sys.argv[1]); W = {}
for kat in ("egzP", "egzP2"):
    z = json.load(open(f"logs/E31/{kat}/s{s}_C.json")); M = Q.model(s); c0 = J.C(M, np.asarray(z["sw_k"]) if "sw_k" in z else np.ones(6), s); out = []
    for o in z["okresy"]:
        for c in o["cele"]:
            if not c["kroki"]: continue
            g = np.array(c["g"]); c0.nowy_cel(np.array(c["kroki"][0]["u"], float), g)
            for k in c["kroki"]:
                u, u2, e, e2, a, b = (np.array(k[x], float) for x in ("u", "u2", "e", "e2", "c", "cn")); p = c0.przewiduj(u, e, a, b); X = c0.X(np.stack([e, e2])); pe = u + c0.skutek(X[:1], X[1:], c0.w)[0] + c0.Rm @ (b - a)
                out.append([round(float(np.hypot(*(pe - u2))), 2), round(float(np.hypot(*(p - k["pred"]))), 2)]); c0.obserwuj(u, e, a, b, u2, e2, g, p)
    W[kat] = out; d = np.array(out)[:, 1]; print(s, kat, len(out), "odtworzenie: mediana różnicy", np.median(d), "p95", np.percentile(d, 95).round(2), "max", d.max(), flush=True)
Path("logs/E33/c_enk").mkdir(exist_ok=True); Path(f"logs/E33/c_enk/s{s}.json").write_text(json.dumps(W))
