"""E14: diagnoza pętli pytań (na zapisanych grach oceny; bez ponownego treningu).
Dla każdego modelu: rozkład liczby pytań na grę, powtórzenia pytań (ta sama trójka w tej samej rundzie / w całej grze),
oraz czy odpowiedź na pytanie zmienia ocenę następnej próby: |P(TAK | prawdziwa odpowiedź) − P(TAK | odwrócona odpowiedź)| dla próby,
którą sieć naprawdę zrobiła jako pierwszą po tym pytaniu (historia ucięta tuż po odpowiedzi).
  python scripts/E14_pytania.py logs/E14/r2_A_N0_s0_b240k …  (bez rozszerzenia; potrzebne .json i .pt)"""
import json
import sys
from pathlib import Path

import numpy as np
import torch

sys.path[:0] = [str(Path(__file__).resolve().parents[1]), str(Path(__file__).resolve().parent)]
import E14  # noqa: E402
from src.learning import mozg as Z  # noqa: E402


def zdarzenia(h):
    """[(pozycja znacznika, rodzaj, klocki, pozycja lampy, numer rundy)]."""
    out, i, r = [], 1, 0
    while i < len(h):
        n = Z.ILE[h[i]]
        if h[i] == Z.PRZ:
            r += 1; i += 1 + n
            continue
        out.append((i, h[i], tuple(h[i + 1:i + 1 + n]), i + 1 + n, r)); i += 2 + n
    return out


def main(nazwy, ile=400):
    torch.set_num_threads(4)
    wynik = {}
    for nz in nazwy:
        z = json.loads(Path(nz + ".json").read_text())
        st = torch.load(nz + ".pt", weights_only=False)
        u = st["ust"]
        m = Z.Mozg(d=u["d"], warstw=u["warstw"], glow=u["glow"])
        m.load_state_dict(st["stan"])
        G = E14.Gracz(m.eval(), kawalek=32)
        pyt, pow_r, pow_g, n_pyt, par = [], 0, 0, 0, []
        for g in z["gry"]:
            ev = zdarzenia(g["historia"])
            q = [e for e in ev if e[1] == Z.PYT]
            pyt.append(len(q)); n_pyt += len(q)
            pow_r += len(q) - len({(e[2], e[4]) for e in q})
            pow_g += len(q) - len({e[2] for e in q})
            for a, e in enumerate(ev):
                if e[1] == Z.PYT:
                    nast = next((f for f in ev[a + 1:] if f[1] == Z.PRO), None)
                    if nast is not None and nast[4] == e[4]:
                        par.append((g["historia"][:e[3] + 1], np.array(nast[2]) - Z.KL))
        rng = np.random.default_rng(0)
        par = [par[i] for i in rng.permutation(len(par))[:ile]]
        dp = []
        for a in range(0, len(par), 32):
            cz = par[a:a + 32]
            h1 = [list(h) for h, _ in cz]
            h2 = [h[:-1] + [Z.NIE if h[-1] == Z.TAK else Z.TAK] for h in h1]
            pr = np.stack([p for _, p in cz])[:, None]
            dp += list(np.abs(G._ocen(h1, pr) - G._ocen(h2, pr))[:, 0])
        pyt = np.array(pyt)
        wynik[Path(nz).name] = dict(pytan_na_gre=float(pyt.mean()), gier_przy_limicie_22plus_pytan=float(np.mean(pyt >= 22)), rozklad=np.bincount(pyt, minlength=31).tolist(),
                                    powtorzen_w_rundzie=pow_r / max(1, n_pyt), powtorzen_w_grze=pow_g / max(1, n_pyt),
                                    zmiana_oceny_proby_po_odwroceniu=float(np.mean(dp)) if dp else None, par=len(dp))
        w = wynik[Path(nz).name]
        print(Path(nz).name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in w.items() if k != "rozklad"}, flush=True)
    Path("logs/E14/pytania_diagnoza.json").write_text(json.dumps(wynik, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
