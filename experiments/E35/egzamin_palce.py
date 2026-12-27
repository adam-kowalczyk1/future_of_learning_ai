"""E35: sprawdzian nauczyciela (E35_KRYTERIA.md). [TWARDE=1] python egzamin_palce.py SIEC.pt WAR CHWYT_MM ZIARNO [ILE] [slepy]"""
import json, os, sys
from pathlib import Path
import numpy as np, torch, nauczyciel_palce as N, ewolucja as E


def main():
    pl, war, zi = sys.argv[1], sys.argv[2], int(sys.argv[4]); N.CEL_A = float(sys.argv[3]) / 1000; n = int(sys.argv[5]) if len(sys.argv) > 5 else 512; sl = "slepy" in sys.argv; p = torch.load(pl, map_location="cpu", weights_only=False); assert p["war"] == war and abs(p["chwyt"] - N.CEL_A) < 1e-9
    ak = N.Aktor(len(N.STER[war])); ak.load_state_dict(p["akt"]); sw = N.Swiat(n, zi, war, bank=n, lot=0., watki=4, baza=8_000_000); sw.idx[:] = np.arange(n); sw.W = p["mala"]; sw.pop = p.get("pop", .7); T = int(10 / N.KROK); z = np.ones(n, bool); O, A, D, NA = [], [], [], []
    if sl:  # zasłonięte położenie rysika: duża sieć widzi zera w miejscu rysika, mała tylko stałą
        f0, o0 = E.cechy, sw.obs
        E.cechy = lambda s: np.concatenate([np.ones((s.n, 1)), np.zeros((s.n, E.NF - 1))], 1)
        def ob(): o = o0(); o[:, :10] = 0; return o
        sw.obs = ob
    for t in range(T):
        with torch.no_grad(): a = ak(torch.as_tensor(sw.obs()), False)[0].numpy()
        _, up, i = sw.krok(a); z &= ~up; O.append(i["obr"] * z); A.append(np.where(z, i["a"], np.nan)); NA.append(i["nach"]); D.append(np.where(z, np.linalg.norm(sw.stan[:, 1:4], axis=1), np.nan))
    v = np.sum(O[T // 2:], 0) / 5; ok = z & (v >= 1); m = ok.mean(); b = 1.96 * (m * (1 - m) / n) ** .5; s = np.ptp(np.array(A)[T // 2:, z], axis=0) * 1000 if z.any() else np.array([np.nan])
    w = dict(siec=pl, war=war, twarde=os.environ.get("TWARDE") == "1", slepy=sl, ziarno=zi, prob=n, zaliczone=round(float(m), 3), przedzial95=[round(float(m - b), 3), round(float(m + b), 3)], trzyma=round(float(z.mean()), 3), obr_na_s_zaliczone=round(float(np.median(v[ok])), 2) if ok.any() else None, obroty_mediana_10s=round(float(np.median(np.sum(O, 0))), 1), slizg_mm=round(float(np.median(s)), 1), dlon_max_mm=round(float(np.nanmax(D)) * 1000, 1))
    print(json.dumps(w, ensure_ascii=False)); k = Path(pl).parent; np.savez(k / f"egz_{'t' if w['twarde'] else 'm'}{'_slepy' if sl else ''}_{zi}.npz", ok=ok, trzyma=z, v=v, obroty=np.sum(O, 0))
    with open(k / "egzamin.jsonl", "a") as f: f.write(json.dumps(w, ensure_ascii=False) + "\n")


if __name__ == "__main__": main()
