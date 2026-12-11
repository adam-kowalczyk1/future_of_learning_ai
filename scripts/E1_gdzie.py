"""Analiza dodatkowa „E1: błąd modelu ciała tam, gdzie potrzebna precyzja” (skill, eksperymenty.md). Tylko symulacja.
  bieg     — odtwarza ucznia L2 (wagi z E1 nie były zapisane), sprawdza krzywą z zapisanym wynikiem i zapisuje wagi modelu i polityki: logs/E1/wagi_L2_<usterka>_s<ziarno>.pt
             (migawki: po gaworzeniu i po ostatnim douczaniu, 16 prób)
  analiza  — błąd przewidywania w przedziałach odległości końcówki od celu (<1, 1–3, >3 cm) i wielkości korekty; liczba przykładów z gaworzenia → logs/E1/gdzie_analiza.json"""
import copy
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E1  # noqa: E402

E2, OUT, Arm = E1.E2, E1.OUT, E1.Arm


def odtworz(a):
    fault, seed = a
    f = OUT / f"wagi_L2_{fault}_s{seed}.pt"
    if f.exists():
        return f.name
    torch.set_num_threads(1)
    mig, org = [], E1.train_in_model

    def ucz(L, ens, D, steps, gen, **k):
        org(L, ens, D, steps, gen, **k)
        mig.append(dict(modele=[copy.deepcopy(m.state_dict()) for m in ens.models], ostd=ens.ostd.clone(), polityka=copy.deepcopy(L.state_dict())))
    E1.train_in_model = ucz
    try:
        r = E1.run_learner("L2", fault, seed, E1.threshold(fault))
    finally:
        E1.train_in_model = org
    z = json.loads((OUT / f"L2_{fault}_s{seed}.json").read_text())
    mig = [mig[0], mig[-1]]  # po gaworzeniu i po 16 próbach
    torch.save(dict(migawki=mig, krzywa=r["curve"], zgodna=r["curve"] == z["curve"], najwieksza_roznica=max(abs(x - y) for x, y in zip(r["curve"], z["curve"]))), f)
    return f"{f.name} zgodna {r['curve'] == z['curve']}"


koncowka = lambda q, p: torch.stack([p.l1 * torch.cos(q[:, 0]) + p.l2 * torch.cos(q[:, 0] + q[:, 1]), p.l1 * torch.sin(q[:, 0]) + p.l2 * torch.sin(q[:, 0] + q[:, 1])], 1)


def przejazd(arm, ctrl, q0, tgt, gen, noise, act_noise=0.0):
    """Jak E1.rollout, ale zapisuje też PRAWDZIWE stany: słownik [T, n, ·] q, dq, buf (10 ostatnich komend), u, qt."""
    p, n = arm.p, q0.shape[0]
    q, dq, acts, z = q0.clone(), torch.zeros(n, 2), torch.zeros(n, E1.HIST * 2), {k: [] for k in ("q", "dq", "buf", "u", "qt")}
    for t in range(p.T):
        qo, dqo = q + noise * 0.002 * torch.randn(n, 2, generator=gen), dq + noise * 0.02 * torch.randn(n, 2, generator=gen)
        qt, dqt = tgt(t)
        u = ctrl(qo, dqo, qt, dqt, acts)
        if act_noise:
            u = u + act_noise * torch.randn(n, 2, generator=gen)
        u = u.clamp(-E1.UMAX, E1.UMAX)
        for k, v in zip(z, (q, dq, acts, u, qt)):
            z[k].append(v)
        applied = acts[:, (E1.HIST - p.delay) * 2: (E1.HIST - p.delay) * 2 + 2]
        acts = torch.cat([acts[:, 2:], u], 1)
        for _ in range(p.sub):
            dq = (dq + p.dt / p.sub * arm.accel(q, dq, applied)).clamp(-100, 100)
            q = q + p.dt / p.sub * dq
    return {k: torch.stack(v) for k, v in z.items()}


def krok_swiata(arm, q, dq, buf):
    p = arm.p
    a = buf[:, (E1.HIST - p.delay) * 2: (E1.HIST - p.delay) * 2 + 2]
    for _ in range(p.sub):
        dq = (dq + p.dt / p.sub * arm.accel(q, dq, a)).clamp(-100, 100)
        q = q + p.dt / p.sub * dq
    return q, dq


BINY = (0.0, 1.0, 3.0, 99.0)
KOR = (0.0, 0.1, 0.3, 9.0)
H = 30  # okno przewidywania: 0,3 s


@torch.no_grad()
def bledy(ens, arm, z):
    """Z prawdziwych stanów z: okna po H kroków co 10. Zwraca [okna]: odległość od celu [cm], korekta [N·m], błąd końcówki po 0,3 s [mm], ruch końcówki w oknie [mm], względny błąd przyspieszenia w 1 kroku."""
    T, out = z["q"].shape[0], []
    for t in range(0, T - H, 10):
        q, dq, buf = z["q"][t], z["dq"][t], z["buf"][t]
        odl = 100 * (koncowka(q, arm.p) - koncowka(z["qt"][t], arm.p)).norm(dim=1)
        kor = (buf[:, 10:12] - arm.gravity(q)).abs().max(1).values
        qm, dm, bm, qw, dw = q, dq, buf, q, dq
        for j in range(H):
            u = z["u"][t + j]
            qm, dm = ens.step(qm, dm, bm, u)
            qw, dw = krok_swiata(arm, qw, dw, bm)
            if j == 0:
                wzg = ((dm - dw).norm(dim=1) / (dw - dq).norm(dim=1).clamp(min=0.02))
            bm = torch.cat([bm[:, 2:], u], 1)
        pw = koncowka(qw, arm.p)
        out.append(torch.stack([odl, kor, 1000 * (koncowka(qm, arm.p) - pw).norm(dim=1), 1000 * (pw - koncowka(q, arm.p)).norm(dim=1), wzg], 1))
    return torch.cat(out)


def zespol(m):
    e = E1.Ensemble(0)
    for x, w in zip(e.models, m["modele"]):
        x.load_state_dict(w)
    e.ostd = m["ostd"]
    return e


def jedno(a):
    fault, seed = a
    torch.set_num_threads(1)
    W = torch.load(OUT / f"wagi_L2_{fault}_s{seed}.pt")
    g = torch.Generator().manual_seed(80_000 + seed)
    q0, qt = E1.tasks(E1.BABBLE_EPS, g)  # to samo gaworzenie co w E1 (te same losowania w tej samej kolejności)
    kp, kd = 1 + 7 * torch.rand(E1.BABBLE_EPS, 2, generator=g), 0.05 + 0.25 * torch.rand(E1.BABBLE_EPS, 2, generator=g)
    gaw = przejazd(Arm(), lambda q, dq, t, dt_, b: kp * (t - q) - kd * dq, q0, E2.static_target(qt), g, 1.0, 0.15)
    p = Arm().p
    odl = 100 * (koncowka(gaw["q"].reshape(-1, 2), p) - koncowka(gaw["qt"].reshape(-1, 2), p)).norm(dim=1)
    kor = (gaw["buf"].reshape(-1, 20)[:, 10:12] - Arm().gravity(gaw["q"].reshape(-1, 2))).abs().max(1).values
    o = dict(fault=fault, seed=seed, zgodna=W["zgodna"], roznica_krzywej=W["najwieksza_roznica"], przyklady_odl=[int(((odl >= x) & (odl < y)).sum()) for x, y in zip(BINY, BINY[1:])],
             przyklady_kor=[int(((kor >= x) & (kor < y)).sum()) for x, y in zip(KOR, KOR[1:])])
    q0b, tgb = E2.moving_tasks()
    g2 = torch.Generator().manual_seed(1)
    swiat = E1.FaultArm(fault)
    for nazwa, i in (("po gaworzeniu", 0), ("po 16 próbach", -1)):
        m = W["migawki"][i]
        ens, L = zespol(m), E2.make("NN", seed)
        L.load_state_dict(m["polityka"])
        with torch.no_grad():
            z = przejazd(swiat, E1.ctrl_of(L), q0b, tgb, g2, 0.0)
        for s, arm in (("zdrowe ramię", Arm()), ("ramię z usterką", swiat)):
            b = bledy(ens, arm, z)
            for n, kol, gr in (("odl", 0, BINY), ("kor", 1, KOR)):
                o[f"{nazwa}|{s}|{n}"] = [[int(w.sum()), float(b[w, 2].median()) if w.any() else None, float(b[w, 3].median()) if w.any() else None, float(b[w, 4].median()) if w.any() else None, float(b[w, 2].sum())]
                                          for x, y in zip(gr, gr[1:]) for w in [(b[:, kol] >= x) & (b[:, kol] < y)]]
        e = 100 * (koncowka(z["q"].reshape(-1, 2), p) - koncowka(z["qt"].reshape(-1, 2), p)).norm(dim=1)
        o[f"{nazwa}|czas"] = [float(((e >= x) & (e < y)).float().mean()) for x, y in zip(BINY, BINY[1:])]
    # to samo na osobnym gaworzeniu (nowe losowania) — błąd modelu w jego własnym rozkładzie
    g3 = torch.Generator().manual_seed(990_000 + seed)
    q0, qt = E1.tasks(E1.BABBLE_EPS, g3)
    kp, kd = 1 + 7 * torch.rand(E1.BABBLE_EPS, 2, generator=g3), 0.05 + 0.25 * torch.rand(E1.BABBLE_EPS, 2, generator=g3)
    b = bledy(zespol(W["migawki"][0]), Arm(), przejazd(Arm(), lambda q, dq, t, dt_, bb: kp * (t - q) - kd * dq, q0, E2.static_target(qt), g3, 1.0, 0.15))
    for n, kol, gr in (("odl", 0, BINY), ("kor", 1, KOR)):
        o[f"nowe gaworzenie|{n}"] = [[int(w.sum()), float(b[w, 2].median()) if w.any() else None, float(b[w, 3].median()) if w.any() else None, float(b[w, 4].median()) if w.any() else None] for x, y in zip(gr, gr[1:]) for w in [(b[:, kol] >= x) & (b[:, kol] < y)]]
    return o


if __name__ == "__main__":
    zad = [(f, s) for s in range(12) for f in E1.FAULTS]
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as pool:
        if sys.argv[1] == "bieg":
            for n in pool.imap_unordered(odtworz, zad, chunksize=1):
                print("koniec", n, flush=True)
            print("koniec biegu E1", flush=True)
        else:
            w = pool.map(jedno, [z for z in zad if (OUT / f"wagi_L2_{z[0]}_s{z[1]}.pt").exists()], chunksize=1)
            (OUT / "gdzie_dane.json").write_text(json.dumps(w))
            print(len(w), "biegów; zgodnych co do liczby", sum(x["zgodna"] for x in w))
