"""Werdykty H2c3 (dopisek 2) z logs/NEURON/h2c3/{plat}_s{300..311}.json → logs/NEURON/h2c3/analiza.json"""
import json
from pathlib import Path

K = Path(__file__).resolve().parents[2] / "logs/NEURON/h2c3"
PROG = dict(a=(11, 8, lambda o: o["czysto"]), b=(10, 6, lambda o: o["szum"]["1.0"]), c=(11, 8, lambda o: o["skale"]), d=(10, 6, lambda o: o["N"]["300"]))
W = {}
for p in ("e27", "so101"):
    O = [json.load(open(K / f"{p}_s{s}.json")) for s in range(300, 312)]; assert len(O) == 12
    W[p] = {k: sum(f(o)["trafiona"] for o in O) for k, (_, _, f) in PROG.items()}
    W[p].update(k=sum(o["pomieszane"]["trafiona"] for o in O), razem=sum(o["razem"]["trafiona"] for o in O),
                szum={sz: sum(o["szum"][sz]["trafiona"] for o in O) for sz in O[0]["szum"]}, N={n: sum(o["N"][n]["trafiona"] for o in O) for n in O[0]["N"]})
wer = {}
for k, (tak, nie, _) in PROG.items():
    v = [W[p][k] for p in W]; wer["H2c3-" + k] = "POTWIERDZONE" if min(v) >= tak else "ODRZUCONE" if min(v) <= nie else "NIEROZSTRZYGNIĘTE"
v = [W[p]["k"] for p in W]; wer["H2c3-k"] = "POTWIERDZONE" if max(v) <= 1 else "ODRZUCONE" if max(v) >= 3 else "NIEROZSTRZYGNIĘTE"
(K / "analiza.json").write_text(json.dumps(dict(trafienia=W, werdykty=wer), ensure_ascii=False, indent=1)); print(json.dumps(dict(trafienia=W, werdykty=wer), ensure_ascii=False))
