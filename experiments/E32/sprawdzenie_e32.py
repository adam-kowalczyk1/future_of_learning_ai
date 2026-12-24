"""E32: niezależna kontrola bramki: trafienia od nowa z surowych położeń (bez pól „trafiony” i „d”), 40 ruchów na okres, te same cele co w E31, mediany różnic."""
import json, pathlib, statistics as st

L = pathlib.Path(__file__).resolve().parents[2] / "logs"
def licz(p):
    out, cele = [], []
    for o in json.loads(p.read_text())["okresy"][:2]:
        t = r = 0
        for c in o["cele"]:
            r += len(c["kroki"]); cele.append((o["nazwa"], c["gi"], tuple(c["g"])))
            if c["kroki"]:
                x, y = c["kroki"][-1]["u2"]; t += (x - c["g"][0]) ** 2 + (y - c["g"][1]) ** 2 <= 10.005 ** 2
        assert r == 40, (p, r); out.append(t)
    return sum(out) / 2, dict((k[:2], k[2]) for k in cele)
B = {s: licz(L / f"E31/egzW/s{s}_C@tapir512.json") for s in range(236, 242)}
for w in ("O", "O0", "OK"):
    P = [L / f"E32/pilot/s{s}_{w}.json" for s in range(236, 242)]
    if not all(p.exists() for p in P): print(w, "brak kompletu"); continue
    X = {s: licz(p) for s, p in zip(range(236, 242), P)}
    for s in X:
        wsp = set(X[s][1]) & set(B[s][1]); rozne = [k for k in wsp if X[s][1][k] != B[s][1][k]]; assert len(rozne) <= 1; rozne and print("  robot", s, w, "inny cel niż w E31:", rozne, "z", len(wsp))
    d = [X[s][0] - B[s][0] for s in X]; print(w, "− T:", d, "mediana", st.median(d), "średnia", round(st.mean(d), 2))
