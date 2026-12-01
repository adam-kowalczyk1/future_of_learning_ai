"""Iteracja 5 (Robotyka, TYLKO symulacja): odporność poza rozkładem. Polityka z modelu świata (50 epizodów na
obiekcie nominalnym) vs PID-oracle, PD+kompensacja-oracle i PID-50, wszystkie BEZ ponownego strojenia, na obiektach
zaburzonych: masa członu 2, tarcie, opóźnienie aktuacji, szum czujników. Potem adaptacja: +10 epizodów na
zaburzonym obiekcie (polityka: dotrenowanie modelu i polityki; PID-50: 10 epizodów strojenia wokół własnych wzmocnień).
Metryka: J jak w arm_wm.py, na tych samych 30 zadaniach testowych. Uruchamiać z katalogu projektu.
"""
import json, sys, time
import torch

import argparse
_ap = argparse.ArgumentParser()
_ap.add_argument("--hist", type=int, default=0)
_ap.add_argument("--out", default="logs/iter05_ood.json")
_a = _ap.parse_args()
sys.argv = [sys.argv[0], "--hist", str(_a.hist)]
sys.path.insert(0, "experiments")
import arm_wm as m

NOM = dict(M2=m.M2, BV=m.BV, TC=m.TC, delay=m.DELAY, noise=1.0)
PLANTS = {"nominalny": {}, "masa2 x1.5": {"M2": 0.30}, "masa2 x2 (ładunek)": {"M2": 0.40}, "tarcie x2": {"BV": 0.4, "TC": 0.06},
          "tarcie x0.5": {"BV": 0.1, "TC": 0.015}, "opóźnienie 30 ms": {"delay": 3}, "opóźnienie 80 ms": {"delay": 8},
          "szum czujników x5": {"noise": 5.0}}
STATE = dict(NOM)


def set_plant(**kw):
    STATE.update({**NOM, **kw})
    m.M2, m.BV, m.TC = STATE["M2"], STATE["BV"], STATE["TC"]
    m.A_ = m.M1 * m.L1**2 / 12 + m.M2 * m.L2**2 / 12 + m.M1 * m.LC1**2 + m.M2 * (m.L1**2 + m.LC2**2) + m.IR
    m.B_ = m.M2 * m.L1 * m.LC2
    m.D_ = m.M2 * m.L2**2 / 12 + m.M2 * m.LC2**2 + m.IR
    m.G1, m.G2 = (m.M1 * m.LC1 + m.M2 * m.L1) * 9.81, m.M2 * m.LC2 * 9.81


def rollout(ctrl, q0, qt, gen, noise=0.0):
    """Jak m.rollout, ale prawdziwe opóźnienie i szum czujników pochodzą ze STATE; regulator nadal widzi 5 ostatnich akcji."""
    n, d, ns = q0.shape[0], STATE["delay"], STATE["noise"]
    q, dq, eps = q0.clone(), torch.zeros(n, 2), torch.zeros(n, 2)
    hist = torch.zeros(n, max(d, m.HIST) * 2)  # najstarsza akcja pierwsza
    err, fin, rec = torch.zeros(n), torch.zeros(n), []
    for t in range(m.T):
        qo = q + ns * 0.002 * torch.randn(n, 2, generator=gen)
        dqo = dq + ns * 0.02 * torch.randn(n, 2, generator=gen)
        buf = hist[:, -m.HIST * 2 :]
        u = ctrl(qo, dqo, qt, buf)
        if noise:
            eps = 0.9 * eps + noise * torch.randn(n, 2, generator=gen)
            u = u + eps
        u = u.clamp(-m.UMAX, m.UMAX)
        rec.append((qo, dqo, buf, u))
        applied = hist[:, -d * 2 : hist.shape[1] - d * 2 + 2]
        hist = torch.cat([hist[:, 2:], u], 1)
        for _ in range(m.SUB):
            dq = (dq + m.DT / m.SUB * m.accel(q, dq, applied)).clamp(-100, 100)
            q = q + m.DT / m.SUB * dq
        e = (q - qt).abs().mean(1)
        err += e
        if t >= m.T - 50:
            fin += e
    return torch.nan_to_num(err / m.T, nan=1e9, posinf=1e9), torch.nan_to_num(fin / 50, nan=1e9, posinf=1e9), rec


def test(ctrl_fn):
    J, _, _ = rollout(ctrl_fn(), m.Q0E, m.QTE, torch.Generator().manual_seed(4242))
    return round(J.mean().item(), 4)


def train_wm(seed):
    """Dokładnie procedura m.run_wm (ten sam seed), ale zwraca model, politykę i dane."""
    gen = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    model, pi, D = m.mlp(8 + 2 * m.HIST, 128, 4), m.mlp(12 + 2 * m.HIST, 64, 2), None
    for rnd in range(5):
        q0, qt = m.tasks(10, gen)
        if rnd == 0:
            Kx = torch.cat([1 + 7 * torch.rand(10, 2, generator=gen), torch.zeros(10, 2), 0.05 + 0.25 * torch.rand(10, 2, generator=gen)], 1)
            _, _, rec = m.rollout(m.pid(Kx), q0, qt, gen, noise=0.15)
        else:
            _, _, rec = m.rollout(m.policy_ctrl(pi), q0, qt, gen, noise=0.05)
        D = m.to_data(rec, D)
        ostd, _ = m.fit_model(model, D, gen)
        m.train_policy(pi, model, ostd, D, gen)
    return model, pi, D, gen


if __name__ == "__main__":
    t0 = time.time()
    it2 = json.load(open("logs/iter02_arm.json"))
    Ko, Kg = torch.tensor(it2["pid_oracle_K"]), torch.tensor(it2["pd_gravcomp_oracle_K"])
    grav_nom = lambda qt: torch.stack([(m.M1 * m.LC1 + NOM["M2"] * m.L1) * 9.81 * torch.cos(qt[:, 0]) + NOM["M2"] * m.LC2 * 9.81 * torch.cos(qt[:, 0] + qt[:, 1]),
                                       NOM["M2"] * m.LC2 * 9.81 * torch.cos(qt[:, 0] + qt[:, 1])], 1)  # kompensacja wg NOMINALNEGO modelu
    seeds = range(3)
    K50 = [m.tune_pid_50(torch.Generator().manual_seed(100 + s)) for s in seeds]
    wm = [train_wm(s) for s in seeds]
    print(f"trening nominalny gotowy ({time.time()-t0:.0f}s)", flush=True)
    out = {"zero_shot": {}, "adaptacja_10ep": {}}
    for name, kw in PLANTS.items():
        set_plant(**kw)
        r = {"pid_oracle": test(lambda: m.pid(Ko.repeat(30, 1))), "pd_gravcomp_oracle": test(lambda: m.pid(Kg.repeat(30, 1), grav_nom)),
             "pid50": [test(lambda: m.pid(K.repeat(30, 1))) for K in K50], "wm": [test(lambda: m.policy_ctrl(pi)) for _, pi, _, _ in wm]}
        out["zero_shot"][name] = r
        print("ZERO-SHOT", name, json.dumps(r), flush=True)
    for name in ("masa2 x2 (ładunek)", "opóźnienie 80 ms", "tarcie x2"):  # adaptacja: +10 epizodów na zaburzonym obiekcie
        set_plant(**PLANTS[name])
        r = {"pid50": [], "wm": []}
        for s in seeds:
            g = torch.Generator().manual_seed(500 + s)
            q0, qt = m.tasks(5, g)  # PID: 2 perturbacje własnych wzmocnień × 5 zadań = 10 epizodów; zostaje lepszy z {stary, nowe}
            Kc = torch.cat([K50[s][None], K50[s] * (0.4 * torch.randn(2, 6, generator=g)).exp()])
            Jc, _, _ = rollout(m.pid(Kc[1:].repeat_interleave(5, 0)), q0.repeat(2, 1), qt.repeat(2, 1), g)
            Jc = Jc.view(2, 5).mean(1)
            J_old = test(lambda: m.pid(K50[s].repeat(30, 1)))
            best_new = Kc[1 + int(Jc.argmin())]
            r["pid50"].append(min(J_old, test(lambda: m.pid(best_new.repeat(30, 1)))))  # optymistycznie dla PID: wybór po teście
            model, pi, D, gen = wm[s]
            import copy
            model2, pi2 = copy.deepcopy(model), copy.deepcopy(pi)
            q0, qt = m.tasks(10, gen)
            _, _, rec = rollout(m.policy_ctrl(pi2), q0, qt, gen, noise=0.05)
            D2 = m.to_data(rec, None)
            D2 = {k: torch.cat([D2[k]] * 4 + [D[k]]) for k in D2}  # nowe dane ważone ~4:5 względem starych
            ostd, _ = m.fit_model(model2, D2, gen)
            m.train_policy(pi2, model2, ostd, m.to_data(rec, None), gen)  # starty wyobraźni tylko z nowego obiektu
            r["wm"].append(test(lambda: m.policy_ctrl(pi2)))
        out["adaptacja_10ep"][name] = r
        print("ADAPTACJA", name, json.dumps(r), flush=True)
    json.dump(out, open(_a.out, "w"), indent=1, ensure_ascii=False)
    print(f"WYNIK zapisany ({time.time()-t0:.0f}s)")
