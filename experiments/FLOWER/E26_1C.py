"""E26.1C: brak doświadczenia czy budowa modelu? Ten sam model M0 i te same 4000 kroków nauki co w E26.1B. Do obu dawnych żyć (2000 ruchów) dokładam 2000 WŁASNYCH ruchów robota z transferu: z życia, w którym kierował nim zamiar, albo z życia na ślepo (te same 16 przedmiotów, po 125 ostatnich z pierwszych 2000 ruchów). Bez ręcznych chwytów. Ocena: zamrożony egzamin E26.1B.
 python E26_1C.py dane|nauka|ocena  [--reg zamiar]"""
import argparse
import json
import pickle
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "scripts"), str(ROOT), str(Path(__file__).resolve().parent)]
import E26_1B as B  # noqa: E402
import E26_dane as D  # noqa: E402
import E26_etap1 as E  # noqa: E402
import robot as R  # noqa: E402
from src.learning import ruch_swiata as M  # noqa: E402

KAT = ROOT / "logs/FLOWER/E26_1C"; REG = ("zamiar", "slepy")


def odtworz(a):
    """Odtwarza zapisane ruchy z życia „jeden” (ten sam przedmiot, to samo miejsce) razem z torem chwytaka w powietrzu; sprawdza zgodność ze skutkiem z zapisu."""
    reg, seed = a; q = json.loads((ROOT / f"logs/FLOWER/robot/jeden_{reg}_{seed}.json").read_text()); r, ro = np.random.default_rng([seed, 290]), np.random.default_rng([seed, 281]); rob = D.Robot(*D.przedmiot(ro)); rob.poloz(r); st = rob.w.d.qpos[rob.w.bq : rob.w.bq + 7].copy(); st0 = np.array([st[0], st[1], 2 * np.arctan2(st[6], st[3])]); L, roz = [], []
    for k in range(len(q["A"]) - 125, len(q["A"])):
        rob.poloz(st=st0); z = rob.wykonaj(np.array(q["A"][k])); z.pop("Gp"); z["rodzaj"] = D.rodzaj(z); L.append(z); roz.append(abs(R.opis(z)[1] - q["skutek"][k][1]))
    return L, rob.jaw, float(np.mean(np.array(roz) < 5))


def dane():
    KAT.mkdir(parents=True, exist_ok=True)
    with Pool(5) as p:
        for reg in REG:
            W = p.map(odtworz, [(reg, s) for s in range(16)]); L = [z for w in W for z in w[0]]; pickle.dump(dict(L=L, jaw=W[0][1]), open(KAT / f"zycie_{reg}.pkl", "wb")); print(reg, len(L), "uniesionych na końcu", sum(z["rodzaj"] == "uniesiony" for z in L), "zgodność odtworzenia", round(float(np.mean([w[2] for w in W])), 3), flush=True)


def ucz(a):
    reg, j = a; f = KAT / f"M0_{reg}_{j}.pt"
    if f.exists():
        return f.name
    torch.set_num_threads(1); L, jaw = B.zycia(); L = L + pickle.load(open(KAT / f"zycie_{reg}.pkl", "rb"))["L"]; t0 = time.time(); m, _ = M.ucz(D.paczka(L, jaw), 144_000 + 100 + j, 4000); torch.save(m.state_dict(), f); return f"{f.name} {time.time() - t0:.0f} s"


def ocena():
    torch.set_num_threads(4); Z = pickle.load(open(ROOT / "logs/E26/1B/egzamin.pkl", "rb")); jaw = Z.pop("jaw"); o = {}; Mo = {r: E.modele([torch.load(KAT / f"M0_{r}_{j}.pt") for j in range(3)]) for r in REG}
    for nm, L in Z.items():
        X = D.paczka(L, jaw); o[nm] = dict(rodzaj=[z["rodzaj"] for z in L], przedmiot=[z["przedmiot"] for z in L], modele={})
        for n, ms in Mo.items():
            o[nm]["modele"][n] = [np.round(B.miary(torch.cat([E.tor(m, {k: (v if k == "jaw" else v[i : i + 150]) for k, v in X.items()}) for i in range(0, len(L), 150)]), X), 2).tolist() for m in ms]
        print(nm, flush=True)
    (KAT / "wyniki.json").write_text(json.dumps(o, ensure_ascii=False)); S = json.loads((ROOT / "logs/E26/1B/wyniki.json").read_text()); r = np.random.default_rng(0); W = {}
    for nm, war in (("podniesienie udane", lambda n, x: n == "podniesienie" and x == "uniesiony"), ("podniesienie nieudane", lambda n, x: n == "podniesienie" and x != "uniesiony"), ("znane: przesunięty", lambda n, x: n in ("pchnięcie", "pchnięcie wysoko", "na oślep") and x == "przesunięty"), ("znane: przewrócony", lambda n, x: n in ("pchnięcie", "pchnięcie wysoko", "na oślep") and x == "przewrócony"), ("znane: nietknięty", lambda n, x: n in ("pchnięcie", "pchnięcie wysoko", "na oślep") and x == "nietknięty")):
        V = {}; P = []
        for n in ("zamiar", "slepy", "M0", "B0", "nic"):
            w = []
            for t in o:
                s = (o if n in REG else S)[t]["modele"][n]; i = [k for k, x in enumerate(o[t]["rodzaj"]) if war(t, x)]; w.append(np.array(s)[:, i]); P += [f"{t}{o[t]['przedmiot'][k]}" for k in i] if n == "zamiar" else []
            V[n] = np.concatenate(w, 1)
        ob = np.unique(P); gr = [np.flatnonzero(np.array(P) == q) for q in ob]; bl = {n: np.minimum(v[..., 1], 200) for n, v in V.items()}; W[nm] = dict(n=len(P))
        los = [np.concatenate([gr[q] for q in r.integers(len(ob), size=len(ob))]) for _ in range(3000)]; zi = [r.integers(3, size=3) for _ in los]; sr = lambda n: np.array([bl[n][z if len(bl[n]) == 3 else [0]][:, i].mean() for z, i in zip(zi, los)])
        for n in V:
            W[nm][n] = dict(koniec=[round(float(v), 1) for v in (bl[n].mean(), *np.quantile(sr(n), [0.025, 0.975]))], zauwazone_uniesienia=round(float((V[n][..., 2] > 15).mean()), 3))
        W[nm]["zamiar − slepy"] = [round(float(v), 1) for v in (bl["zamiar"].mean() - bl["slepy"].mean(), *np.quantile(sr("zamiar") - sr("slepy"), [0.025, 0.975]))]; W[nm]["zmiana_procent"] = round(100 * float(bl["zamiar"].mean() / bl["slepy"].mean() - 1), 1)
    (KAT / "analiza.json").write_text(json.dumps(W, indent=1, ensure_ascii=False)); print(json.dumps(W, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("co"); a.add_argument("--reg"); a = a.parse_args()
    if a.co == "dane":
        dane()
    elif a.co == "nauka":
        with Pool(3) as p:  # ok. 4 GB pamięci na proces
            for w in p.imap_unordered(ucz, [(r, j) for j in range(3) for r in REG]):
                print(time.strftime("%H:%M:%S"), w, flush=True)
    else:
        ocena()
