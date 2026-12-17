"""Mały transfer FLOWER → robot z E26: to samo życie (1000 ruchów, 50 przedmiotów po 20 ruchów, te same przedmioty i ten sam zakres ruchów co w E26), zmienia się TYLKO reguła wyboru następnego ruchu. Bez nauki modelu, bez pojęcia chwytu, bez pokazów.
 slepy   los z całego zakresu (jak życie „na oślep”)
 zmiana  zmieniony własny ruch, który coś poruszył (tyle pamięci miała ciekawość w E26), bez żadnego kryterium
 zamiar  „przedmiot ma być wysoko”: zmieniony jeden z 10 ruchów, po których spód przedmiotu był najwyżej (najwyższy punkt w trakcie ruchu)
 kamien  zmieniony jeden z 10 ruchów o najrzadszym skutku na przedmiocie; bez zamiaru
 oba     zamiar, a po 10 ruchach bez poprawy na zmianę z kamieniem (F z FLOWER)
 pomiesz zamiar, ale pamięć wysokości przetasowana między ruchami (kontrola)
 cma     CMA-ES na najwyższym położeniu spodu
Wysokość = najwyższe położenie spodu w trakcie ruchu + położenie spodu na końcu. Co 5. ruch (poza cma) jest nowy, losowy. Zmiana ruchu jak we FLOWER (siła 1–30% zakresu).
Sytuacja:  e26  jak w E26: 20 ruchów na przedmiot, przedmiot zostaje tam, gdzie upadł;  powt  20 ruchów na przedmiot, za każdym razem odstawiony w to samo miejsce;  jeden  ten sam przedmiot w tym samym miejscu przez całe życie.
Po życiu: 5 najwyższych własnych ruchów powtórzonych na 20 nowych przedmiotach w nowych miejscach.
  python experiments/FLOWER/robot.py KATALOG ZIARNA N [-P 5]"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "scripts"), str(Path(__file__).resolve().parents[2])]
import E26_dane as D  # noqa: E402

KAT = Path(__file__).resolve().parents[2] / "logs/FLOWER/robot"; ROZ = D.HI - D.LO


def opis(z):
    """Skutek ruchu na przedmiocie [mm, st.], wysokości liczone od położenia na początku ruchu: najwyższe położenie spodu w trakcie, spód na końcu, przesunięcie końcowe i największe, przechylenie końcowe i największe."""
    c, R = z["c"], z["R"]; spod = 1e3 * (c[:, None] + z["P"] @ np.swapaxes(R, 1, 2))[..., 2].min(1); spod -= spod[0]; pr = np.degrees(np.arccos(np.clip((R[0][:, 2][None] * R[:, :, 2]).sum(1), -1, 1))); d = 1e3 * np.linalg.norm(c[:, :2] - c[0, :2], axis=1)
    return np.array([spod.max(), spod[-1], d[-1], d.max(), pr[-1], pr.max()])


def zmien(r, b):
    ma = r.random((D.K, 1)) < 0.5; return np.clip(b + ma * r.normal(size=b.shape) * ROZ * np.exp(r.uniform(np.log(0.01), np.log(0.3))), D.LO, D.HI)


def zycie(reg, syt, seed, n, kat):
    f = Path(kat) / f"{syt}_{reg}_{seed}.json"; f.parent.mkdir(parents=True, exist_ok=True); seria, powt = (n if syt == "jeden" else 20), syt != "e26"
    if f.exists():
        return
    r, ro, rp, t0 = np.random.default_rng([seed, 290]), np.random.default_rng([seed, 281]), np.random.default_rng([seed, 291]), time.time(); A, S, rodz, h, zrod, cma, najl, zast = [], np.zeros((0, 6)), [], [], [], None, 0.0, 0
    for k in range(n):
        if k % seria == 0:
            rob = D.Robot(*D.przedmiot(ro)); rob.poloz(r); st = rob.w.d.qpos[rob.w.bq : rob.w.bq + 7].copy(); st0 = np.array([st[0], st[1], 2 * np.arctan2(st[6], st[3])])
        elif powt:
            rob.poloz(st=st0)
        elif not rob.w_polu():
            rob.poloz(r)
        a, z_ = r.uniform(D.LO, D.HI, (D.K, 6)), "los"; ok = np.flatnonzero(S[:, 3] > 5) if k else []
        if reg == "cma" and k >= 20:
            if cma is None or cma.s < 0.01:
                from uczniowie import CMA
                b = A[int(np.argmax(h))]; cma = CMA(r, 2 * (b - D.LO) / ROZ - 1)
            x = cma.daj(); a, z_ = D.LO + (x.reshape(D.K, 6) + 1) / 2 * ROZ, "cma"
        elif reg not in ("slepy", "cma") and k >= 20 and len(ok) and r.random() > 0.2:
            t = reg if reg != "oba" else ("kamien" if zast >= 10 and r.random() < 0.5 else "zamiar")
            if t == "zmiana":
                j = r.choice(ok[-200:])
            elif t in ("zamiar", "pomiesz"):
                j = r.choice(np.argsort(-np.array(h))[:10])
            else:
                F = S / np.array([10, 10, 50, 50, 45, 45]); d = np.sort(np.linalg.norm(F[:, None] - F[None], axis=-1), 1)[:, min(5, k - 1)]; j = r.choice(np.argsort(-d)[:10])
            a, z_ = zmien(r, A[j]), t
        z = rob.wykonaj(a, G=np.zeros((1,))); o = opis(z); A.append(a); S = np.concatenate([S, o[None]]); rodz.append(D.rodzaj(z)); zrod.append(z_); h.append(float(o[0] + o[1]))
        if reg == "pomiesz":  # każdy ruch dostaje wysokość innego, losowego ruchu
            h[-1] = float(S[rp.integers(len(S)), :2].sum())
        if z_ == "cma":
            cma.wez(x, -h[-1])
        zast = 0 if h[-1] > najl + 1 else zast + 1; najl = max(najl, h[-1])
    e, B = np.random.default_rng([seed, 292]), np.argsort(-S[:, :2].sum(1))[:5]; eg = []
    for _ in range(20):
        rob = D.Robot(*D.przedmiot(e)); st = np.array([e.uniform(-0.06, 0.06), e.uniform(-0.22, -0.175), e.uniform(-np.pi, np.pi)])
        for j in B:
            rob.poloz(st=st); z = rob.wykonaj(A[j], G=np.zeros((1,))); eg.append([D.rodzaj(z), round(float(opis(z)[0]), 1)])
    t = f.with_suffix(".tmp"); t.write_text(json.dumps(dict(reg=reg, syt=syt, seed=seed, rodzaj=rodz, skutek=np.round(S, 1).tolist(), zr=zrod, nowe=eg, czas_s=time.time() - t0, A=np.round(np.array(A), 4).tolist()), ensure_ascii=False)); t.rename(f); return f"{f.stem} uniesionych {int((S[:, 1] > 15).sum())} nowe {sum(q[0] == 'uniesiony' for q in eg)}/100, {time.time() - t0:.0f} s"


def _z(a):
    return zycie(*a)


if __name__ == "__main__":
    from multiprocessing import Pool
    a = argparse.ArgumentParser(); a.add_argument("kat"); a.add_argument("ziarna"); a.add_argument("n", type=int); a.add_argument("-P", type=int, default=5); a = a.parse_args(); z0, z1 = map(int, a.ziarna.split("-"))
    L = [(r, s, z, a.n, a.kat) for z in range(z0, z1 + 1) for s in ("e26", "powt", "jeden") for r in ("slepy", "zmiana", "zamiar", "kamien", "oba", "pomiesz") + (("cma",) if s == "jeden" else ())]
    with Pool(a.P) as p:
        for i, w in enumerate(p.imap_unordered(_z, L), 1):
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(L)} {w}", flush=True)
    print("GOTOWE robot", flush=True)
