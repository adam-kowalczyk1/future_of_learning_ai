"""E14: test lampy na wytrenowanych modelach (bez ponownego treningu). Każdy model gra te same gry trzy razy:
  A1 prawdziwa — sieć widzi prawdziwe odpowiedzi lampy;
  A2 przemieszana — w każdym ruchu odpowiedzi pokazane sieciom są przemieszane między grami (ta sama częstość TAK w tym ruchu);
  A3 ukryta — znak lampy w ogóle nie trafia do historii (sieć takich zapisów nie widziała w treningu — zastrzeżenie).
Sędzia zawsze ocenia prawdziwą lampą. Spadek A1 → A2/A3 = model w grze korzysta z odpowiedzi świata.
  python scripts/E14_lampa.py logs/E14/r2_A_N0_s0_b240k.pt …  → logs/E14/lampa_<nazwa>.json"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402

E3, M = E14.E3, E14.M


def gra(rot, lista, G, tryb, rng, budzet=30):
    """Jak PRAC_E3.gra (te same przykłady), ale historia pokazywana sieci może mieć zmienioną albo usuniętą lampę."""
    P = M.przestrzen()
    pr = [E3.B.G_PLUS_B[h] if k == "G+" else P.prawo(h) for k, h, _ in lista]
    prz = lambda i, n: M.E.przyklad(pr[i], rot * 1000 + lista[i][2], 0, n)
    e = [prz(i, 0) for i in range(len(pr))]
    hist = [[Z.START] + Z.znaki("przyklad", x) for x in e]
    seria, proby, kryt = [0] * len(pr), [0] * len(pr), [None] * len(pr)
    akt = list(range(len(pr)))
    for ruch in range(1, budzet + 1):
        R = G.ruchy([hist[i] for i in akt])
        lampy = []
        for i, (rodzaj, co) in zip(akt, R):
            co = np.asarray(co)
            lampy.append(bool(pr[i].rzedy(co[None], e[i])[0]) if rodzaj == "pytanie" else bool(pr[i].plansze(np.vstack([e[i], co])[None])[0]))
        pokaz = rng.permutation(lampy) if tryb == "przemieszana" else lampy
        for i, (rodzaj, co), lampa, lp in zip(akt, R, lampy, pokaz):
            zn = Z.znaki(rodzaj, np.asarray(co), bool(lp))
            hist[i] += zn[:-1] if tryb == "ukryta" else zn
            if rodzaj == "pytanie":
                continue
            seria[i], proby[i] = (seria[i] + 1 if lampa else 0), proby[i] + 1
            if seria[i] == 3:
                kryt[i] = ruch
            else:
                e[i] = prz(i, proby[i])
                hist[i] += Z.znaki("przyklad", e[i])
        akt = [i for i in akt if kryt[i] is None]
        if not akt:
            break
    return [dict(warstwa=k, h=h, kryterium=c) for (k, h, _), c in zip(lista, kryt)]


def podsumuj(w):
    t = {}
    for k in dict.fromkeys(g["warstwa"] for g in w):
        x = [g["kryterium"] for g in w if g["warstwa"] == k]
        t[k] = dict(wygranych=float(np.mean([c is not None for c in x])), ruchow=float(np.mean([31 if c is None else c for c in x])))
    return t


def main(pliki, rot=2, n=30):
    dev = E14.urzadzenie()
    for f in pliki:
        z = torch.load(f, weights_only=False)
        u = z["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(z["stan"])
        m = m.to(dev).eval()
        N = int(Path(f).stem.split("_N")[1].split("_")[0])
        h, _ = E14.pula_N(rot, N, 0)
        lista = E14.lista_testu(rot, h, n)
        out = {}
        js = Path(f).with_suffix(".json")
        tr = json.loads(js.read_text()).get("tryb", "stary") if js.exists() else "stary"  # ten sam sposób gry co w ocenie modelu
        for tryb in ("prawdziwa", "przemieszana", "ukryta"):
            G = E14.Gracz(m, kawalek=32, seed=7, tryb=tr)
            out[tryb] = podsumuj(gra(rot, lista, G, tryb, np.random.default_rng(11)))
            print(Path(f).stem, tryb, {k: (round(v["wygranych"], 2), round(v["ruchow"], 1)) for k, v in out[tryb].items()}, flush=True)
        (E14.OUT / f"lampa_{Path(f).stem}.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
