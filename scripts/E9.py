"""E9: rozwój bez sędziego — robot uczy się pchać klocek tylko z tego, co sam spowodował, i sam wybiera ćwiczenia.

Uczenie: wyłącznie przypisanie z perspektywy czasu (każde pchnięcie = przykład swojego skutku); żadnej etykiety sukcesu.
Model w przód: zespół 5 sieci (średnia i wariancja przesunięcia klocka). Model odwrotny: przeszukanie modelu w przód.
Uczniowie różnią się tylko tym, JAK wybierają pchnięcia do nauki:
  L           losowe spośród osiągalnych
  D0          największa niezgoda zespołu, bez zabezpieczeń
  D           niezgoda minus przewidziany szum, 25% losowych, bramka postępu, odrzut pchnięć pod krawędź
  LP          własne cele w rejonach, gdzie robot się poprawia (postęp × brak kompetencji), 20% rejonów losowo
  POMIESZANE  jak L, ale skutki przypisane innym pchnięciom (kontrola negatywna)
Bez uczenia: HEUR (model analityczny „pchnij od tyłu w kierunku celu”) i LOS0 (losowe pchnięcia w teście).
Tylko symulacja.
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.sim.pchanie import D, KWADRAT, LATA, PHI, PROSTOKAT, S, STOL, Pchanie, roznica_kata, w_prostokacie  # noqa: E402

OUT = Path("logs/E9")
BODIES = {"KW": KWADRAT, "PR": PROSTOKAT}
UCZNIOWIE = ("L", "D0", "D", "LP", "POMIESZANE")
N_PUSH, CO_ILE, N_CELOW, MAX_NA_CEL, N_KAND = 2000, 100, 50, 10, 512
KRYTERIA = ((15.0, 15.0), (5.0, 5.0))  # progi sukcesu (mm, °): oba liczone w każdej ocenie
WCZESNE = (25, 50)  # dodatkowe oceny przed pierwszą setką pchnięć
SK = np.array([0.05, 0.02, 0.3])  # skala wyjść modelu: wzdłuż pchnięcia [m], w poprzek [m], obrót [rad]
REG = (4, 2, 2)  # rejony: 4 × 2 położenia × 2 przedziały kąta; łata szumu to jedna komórka położenia
K_REG = REG[0] * REG[1] * REG[2]
LP_NA_CEL = 5  # w LP najwyżej tyle pchnięć na jeden własny cel


# ---------- geometria ----------
def kierunki(stan, phi):
    a = stan[..., 2] + phi
    u = np.stack([np.cos(a), np.sin(a)], -1)
    return u, np.stack([-u[..., 1], u[..., 0]], -1)


def cechy(stan, phi, s, d, sym):
    """Wejście modelu: położenie klocka, kierunek pchnięcia w świecie, ustawienie klocka wobec pchnięcia, punkt styku, długość."""
    stan = np.asarray(stan, float)
    a = stan[..., 2] + phi
    return np.stack(np.broadcast_arrays(stan[..., 0] / 0.12, (stan[..., 1] + 0.195) / 0.055, np.cos(a), np.sin(a), np.cos(sym * phi), np.sin(sym * phi),
                                        np.asarray(s) / 0.03, np.asarray(d) / 0.09), -1)


def skutek(przed, po, phi, sym):
    """Przesunięcie klocka w układzie pchnięcia: wzdłuż, w poprzek, obrót."""
    u, n = kierunki(przed, phi)
    dxy = po[..., :2] - przed[..., :2]
    return np.stack([(dxy * u).sum(-1), (dxy * n).sum(-1), roznica_kata(po[..., 2], przed[..., 2], sym)], -1)


def nastepny(stan, phi, out):
    """Stan klocka po pchnięciu o skutku `out` (odwrotność `skutek`)."""
    u, n = kierunki(stan, phi)
    return np.concatenate([stan[..., :2] + out[..., :1] * u + out[..., 1:2] * n, (stan[..., 2] + out[..., 2])[..., None]], -1)


def koszt(stan, cel, sym):
    """Błąd położenia [mm] i kąta [°] względem celu. Przy wyborze pchnięcia sumowane (1 mm waży tyle co 1°)."""
    return np.linalg.norm(stan[..., :2] - cel[:2], axis=-1) * 1e3, np.abs(np.degrees(roznica_kata(stan[..., 2], cel[2], sym)))


def blisko(p, a, kryt):
    return (p <= kryt[0]) & (a <= kryt[1])


def rejon(stan, sym):
    ix = np.clip(((stan[..., 0] - STOL[0]) / (STOL[1] - STOL[0]) * REG[0]).astype(int), 0, REG[0] - 1)
    iy = np.clip(((stan[..., 1] - STOL[2]) / (STOL[3] - STOL[2]) * REG[1]).astype(int), 0, REG[1] - 1)
    p = 2 * np.pi / sym
    ia = np.clip(((stan[..., 2] % p) / p * REG[2]).astype(int), 0, REG[2] - 1)
    return (ix * REG[1] + iy) * REG[2] + ia


def komorka(stan, sym):
    """Komórka pokrycia: 2 × 2 cm × 8 przedziałów kąta."""
    p = 2 * np.pi / sym
    return int((stan[0] - STOL[0]) / 0.02), int((stan[1] - STOL[2]) / 0.02), int((stan[2] % p) / p * 8) % 8


N_KOMOREK = int(np.ceil((STOL[1] - STOL[0]) / 0.02 - 1e-9)) * int(np.ceil((STOL[3] - STOL[2]) / 0.02 - 1e-9)) * 8


def kandydaci(w, st, rng, n=N_KAND):
    """Losowe pchnięcia w zasięgu ramienia, po których klocek według prostej geometrii zostaje na stole."""
    phi, s, d = rng.uniform(*PHI, n), rng.uniform(*S, n), rng.uniform(*D, n)
    ok = w.mozna(st, phi, s, d) & w_prostokacie(st[:2] + d[:, None] * kierunki(st, phi)[0], STOL)
    return (phi[ok], s[ok], d[ok]) if ok.any() else None


# ---------- model w przód ----------
class Zespol(torch.nn.Module):
    """E małych sieci 2×64 liczonych naraz; każda zwraca średnią i logarytm wariancji skutku."""

    def __init__(s, E=5, nin=8, h=64, nout=3, seed=0):
        super().__init__()
        g = torch.Generator().manual_seed(seed)
        s.E, s.nout = E, nout
        s.W = torch.nn.ParameterList([torch.nn.Parameter(torch.randn(E, a, b, generator=g) / a ** 0.5) for a, b in ((nin, h), (h, h), (h, 2 * nout))])
        s.b = torch.nn.ParameterList([torch.nn.Parameter(torch.zeros(E, 1, b)) for b in (h, h, 2 * nout)])

    def forward(s, x):
        if x.dim() == 2:
            x = x.expand(s.E, -1, -1)
        h = torch.tanh(x @ s.W[0] + s.b[0])
        h = torch.tanh(h @ s.W[1] + s.b[1])
        o = h @ s.W[2] + s.b[2]
        return o[..., :s.nout], o[..., s.nout:].clamp(-9, 3)


class Model:
    def __init__(s, seed, lr, pomieszane=False):
        s.Z, s.pom = Zespol(seed=seed), pomieszane
        s.opt = torch.optim.Adam(s.Z.parameters(), lr=lr)
        s.g, s.rng = torch.Generator().manual_seed(seed + 1), np.random.default_rng(seed + 2)
        s.X, s.Y, s.Wb = [], [], []

    def dodaj(s, x, y):
        """Nowy przykład: cechy pchnięcia i jego skutek (w jednostkach SK). Każda sieć dostaje własną wagę (bootstrap)."""
        s.X.append(x); s.Y.append(y / SK); s.Wb.append(s.rng.poisson(1.0, s.Z.E))
        if s.pom and len(s.Y) > 1:  # kontrola negatywna: skutek zamieniony ze skutkiem innego pchnięcia
            j = s.rng.integers(len(s.Y) - 1)
            s.Y[-1], s.Y[j] = s.Y[j], s.Y[-1]

    def ucz(s, kroki, B=64):
        X, Y, W = (torch.tensor(np.array(v), dtype=torch.float32) for v in (s.X, s.Y, s.Wb))
        for _ in range(kroki):
            idx = torch.randint(len(X), (s.Z.E, B), generator=s.g)
            mu, lv = s.Z(X[idx])
            loss = (W.T.gather(1, idx)[..., None] * 0.5 * (lv + (Y[idx] - mu) ** 2 / lv.exp())).mean()
            s.opt.zero_grad(); loss.backward(); s.opt.step()

    @torch.no_grad()
    def __call__(s, F):
        """Zwraca: średni przewidziany skutek [m, m, rad], niezgodę zespołu U i przewidziany szum V (oba w jednostkach SK²)."""
        mu, lv = s.Z(torch.tensor(np.atleast_2d(F), dtype=torch.float32))
        return mu.mean(0).numpy() * SK, mu.var(0).sum(-1).numpy(), lv.exp().mean(0).sum(-1).numpy()


def heur(k_obr):
    """Klasyka: klocek jedzie o d wzdłuż pchnięcia, a pchnięcie obok środka obraca go o −k·s·d."""
    return lambda st, phi, s, d: np.stack([d, 0 * d, -k_obr * s * d], -1)


# ---------- ocena (sędzia geometryczny tylko tutaj) ----------
def zadania(klocek, seed, n=N_CELOW):
    rng = np.random.default_rng(3000 + seed)
    los = lambda m: np.array([rng.uniform(STOL[0] + m, STOL[1] - m), rng.uniform(STOL[2] + m, STOL[3] - m), rng.uniform(-np.pi, np.pi)])
    return [(los(0.02), los(0.03)) for _ in range(n)]


def ocen(przew, we, zad, rng, sym, kryt, max_p=MAX_NA_CEL):
    """Dla każdego celu najwyżej max_p pchnięć wybieranych przez przeszukanie modelu `przew` (None = losowo).
    Robot kończy, gdy według obserwacji jest w kryterium; sukces liczony z prawdziwego stanu."""
    wyn = []
    for st0, cel in zad:
        we.reset(st0)
        n = 0
        while True:
            st = we.obs()
            p, a = koszt(st, cel, sym)
            if blisko(p, a, kryt) or n == max_p:
                break
            c = kandydaci(we, st, rng)
            if c is None:
                break
            i = 0
            if przew is not None:
                p, a = koszt(nastepny(st, c[0], przew(st, *c)), cel, sym)
                i = int(np.argmin(p + a))
            n += 1
            if we.pchnij(c[0][i], c[1][i], c[2][i], przed=st)["poza"]:
                break
        p, a = koszt(we.stan(), cel, sym)
        wyn.append((bool(blisko(p, a, kryt) and we.lezy()), n, float(p), float(a)))
    w = np.array(wyn, dtype=float)
    return dict(sukces=float(w[:, 0].mean()), pchniec_na_cel=float(w[:, 1].mean()), blad_mm=float(np.median(w[:, 2])), blad_deg=float(np.median(w[:, 3])))


def odlozone(klocek, seed, lata, n=400):
    """Stały zbiór odłożony: losowe osiągalne pchnięcia z losowych stanów (nigdy w treningu)."""
    w, rng, rows = Pchanie(klocek, seed=4000 + seed, lata=lata), np.random.default_rng(4500 + seed), []
    while len(rows) < n:
        w.reset()
        st = w.obs()
        c = kandydaci(w, st, rng, 64)
        if c is None:
            continue
        r = w.pchnij(c[0][0], c[1][0], c[2][0], przed=st)
        if r["wykonane"]:
            rows.append(np.r_[st, c[0][0], c[1][0], c[2][0], skutek(st, r["po"], c[0][0], klocek.sym), r["w_lacie"]])
    return np.array(rows)


def blad_modelu(przew, hold, srednia=None):
    """Błąd przewidywania na zbiorze odłożonym poza łatą szumu [mm, °]; osobno rzadkie skutki (obrót > 30° albo > 8 cm)."""
    h = hold[hold[:, 9] == 0]
    pred = przew(h[:, :3], h[:, 3], h[:, 4], h[:, 5]) if srednia is None else np.tile(srednia, (len(h), 1))
    mm, deg = np.linalg.norm(pred[:, :2] - h[:, 6:8], axis=1) * 1e3, np.abs(np.degrees(pred[:, 2] - h[:, 8]))
    rz = (np.abs(np.degrees(h[:, 8])) > 30) | (np.linalg.norm(h[:, 6:8], axis=1) > 0.08)
    return dict(mm=float(mm.mean()), deg=float(deg.mean()), rzadkie_mm=float(mm[rz].mean()) if rz.any() else None,
                rzadkie_deg=float(deg[rz].mean()) if rz.any() else None, n_rzadkich=int(rz.sum()))


# ---------- nauka ----------
def bieg(uczen, body, seed, lata, lr=1e-3, kroki=100, n_push=N_PUSH, co_ile=CO_ILE, n_celow=N_CELOW, tag="E9", zapisz_po=(250, 500)):
    torch.manual_seed(seed)
    OUT.mkdir(parents=True, exist_ok=True)
    nazwa = f"{tag}_{body}_lata{int(lata)}_{uczen}_s{seed}"
    k = BODIES[body]
    sym = k.sym
    w, we = Pchanie(k, seed=1000 + seed, lata=lata), Pchanie(k, seed=2000 + seed, lata=lata)
    rng, rng_o = np.random.default_rng(5000 + seed), np.random.default_rng(6000 + seed)
    M = Model(seed, lr, pomieszane=(uczen == "POMIESZANE"))
    przew = lambda st, phi, s, d: M(cechy(st, phi, s, d, sym))[0]
    zad, hold = zadania(k, seed, n_celow), odlozone(k, seed, lata)
    zm = dict(brak_kandydatow=0, kinematyka=0, poza_stolem=0, ruch_ponizej_2mm=0)
    log = dict(pchniecia=[], ocena={f"{int(kr[0])}": dict(sukces=[], pchniec_na_cel=[], blad_mm=[], blad_deg=[]) for kr in KRYTERIA}, model=[], model_srednia=[], pokrycie=[], w_lacie=[], udzial_rejonow=[], zmarnowane=[])
    odwiedzone, n_lata, licz_rej, dane = set(), 0, np.zeros(K_REG, int), []
    bledy, bramka = [[] for _ in range(K_REG)], np.zeros(K_REG, int)  # D: błędy przewidywania w rejonach i do kiedy rejon wyłączony
    cel, n_cel, hist = None, 0, [[] for _ in range(K_REG)]  # LP: bieżący cel i historia (koszt końcowy, osiągnięty) w rejonach
    t_wybor, t0 = 0.0, time.time()
    for t in range(n_push):
        st = w.obs()
        tw = time.perf_counter()
        c = kandydaci(w, st, rng)
        if c is None:
            zm["brak_kandydatow"] += 1
            w.reset(); cel = None
        else:
            phi, s, d = c
            i = 0
            if uczen == "D0":
                i = int(np.argmax(M(cechy(st, phi, s, d, sym))[1]))
            elif uczen == "D" and rng.random() >= 0.25:
                mu, U, V = M(cechy(st, phi, s, d, sym))
                nxt = nastepny(st, phi, mu)
                ok = w_prostokacie(nxt[:, :2], STOL, 0.03) & (bramka[rejon(nxt, sym)] <= t)
                i = int(np.argmax(np.where(ok, U - V, -np.inf) if ok.any() else U - V))
            elif uczen == "LP":
                if cel is None:
                    wagi = np.full(K_REG, np.nan)
                    for r_, h in enumerate(hist):
                        if len(h) >= 4:
                            kk = np.array(h[-10:])
                            m = len(kk) // 2
                            wagi[r_] = max(0.0, kk[:m, 0].mean() - kk[m:, 0].mean()) * (1 - kk[:, 1].mean()) + 0.02
                    wagi[np.isnan(wagi)] = max(np.nanmax(wagi), 0.05) if np.isfinite(wagi).any() else 1.0  # rejony nieznane: optymistycznie
                    reg = rng.integers(K_REG) if rng.random() < 0.2 else rng.choice(K_REG, p=wagi / wagi.sum())
                    ix, iy, ia = reg // (REG[1] * REG[2]), reg // REG[2] % REG[1], reg % REG[2]
                    dx, dy, p = (STOL[1] - STOL[0]) / REG[0], (STOL[3] - STOL[2]) / REG[1], 2 * np.pi / sym
                    cel = np.array([STOL[0] + (ix + rng.random()) * dx, STOL[2] + (iy + rng.random()) * dy, (ia + rng.random()) * p / REG[2]])
                    cel_reg, n_cel = int(reg), 0
                pk, ak = koszt(nastepny(st, phi, M(cechy(st, phi, s, d, sym))[0]), cel, sym)
                i = int(np.argmin(pk + ak))
                z = np.array([phi[i] + rng.normal(0, 0.1), np.clip(s[i] + rng.normal(0, 0.003), *S), np.clip(d[i] + rng.normal(0, 0.005), *D)])  # mały szum
                if w.mozna(st, *z):
                    phi, s, d, i = z[:1], z[1:2], z[2:], 0
            t_wybor += time.perf_counter() - tw
            r = w.pchnij(phi[i], s[i], d[i], przed=st)
            if not r["wykonane"]:
                zm["kinematyka"] += 1
            else:
                x, y = cechy(st, phi[i], s[i], d[i], sym), skutek(st, r["po"], phi[i], sym)
                reg0 = int(rejon(st, sym))
                if uczen == "D":  # bramka postępu: błąd przewidywania przed nauką na tym przykładzie
                    bledy[reg0].append(float(np.linalg.norm((M(x)[0][0] - y) / SK)))
                    if len(bledy[reg0]) >= 10 and np.mean(bledy[reg0][-5:]) >= np.mean(bledy[reg0][-10:-5]):
                        bramka[reg0] = t + 50
                M.dodaj(x, y)
                dane.append(np.r_[t, st, phi[i], s[i], d[i], r["po"], r["poza"], r["w_lacie"]])  # kolumna 0: numer pchnięcia
                licz_rej[reg0] += 1
                n_lata += bool(w_prostokacie(st[:2], LATA))
                zm["ruch_ponizej_2mm"] += bool(np.linalg.norm(r["po"][:2] - st[:2]) < 0.002)
                if not r["poza"]:
                    odwiedzone.add(komorka(w.stan(), sym))
                if uczen == "LP":
                    n_cel += 1
                    pk, ak = koszt(r["po"], cel, sym)
                    if blisko(pk, ak, KRYTERIA[-1]) or n_cel == LP_NA_CEL or r["poza"]:  # własny cel: ostrzejszy próg
                        hist[cel_reg].append((float(pk + ak), float(blisko(pk, ak, KRYTERIA[-1]))))
                        cel = None
                if r["poza"]:
                    zm["poza_stolem"] += 1
                    w.reset()
        if (t + 1) % 25 == 0 and len(M.X) >= 8:
            M.ucz(kroki)
        if t + 1 in zapisz_po:  # stan ucznia po 250 pchnięciach (runda 0 w E10) i po 500
            torch.save(M.Z.state_dict(), OUT / f"{nazwa}_t{t + 1}.pt")
        if (t + 1) % co_ile == 0 or (t + 1) in WCZESNE:
            for kr in KRYTERIA:
                o = ocen(przew, we, zad, rng_o, sym, kr)
                for kk, v in o.items():
                    log["ocena"][f"{int(kr[0])}"][kk].append(v)
            log["pchniecia"].append(t + 1)
            log["model"].append(blad_modelu(przew, hold))
            log["model_srednia"].append(blad_modelu(None, hold, srednia=np.mean(M.Y, 0) * SK))
            log["pokrycie"].append(len(odwiedzone) / N_KOMOREK)
            log["w_lacie"].append(n_lata)
            log["udzial_rejonow"].append(licz_rej.tolist())
            log["zmarnowane"].append(dict(zm))
            print(f"{uczen} {body} lata={int(lata)} s{seed} t={t + 1} sukces15={log['ocena']['15']['sukces'][-1]:.2f} sukces5={log['ocena']['5']['sukces'][-1]:.2f} model={log['model'][-1]['mm']:.1f}mm/{log['model'][-1]['deg']:.1f}° pokrycie={log['pokrycie'][-1]:.2f} czas={time.time() - t0:.0f}s", flush=True)
    out = dict(uczen=uczen, cialo=body, seed=seed, lata=lata, lr=lr, kroki=kroki, n_push=n_push, max_na_cel=MAX_NA_CEL, **log,
               koszt_z_gory=dict(proby=n_push, kroki_uczenia=int(n_push // 25 * kroki), czas_symulacji_s=w.czas_sym),
               czas_wyboru_ms=1e3 * t_wybor / n_push, czas_s=time.time() - t0)
    torch.save(M.Z.state_dict(), OUT / f"{nazwa}.pt")
    np.savez_compressed(OUT / f"dane_{nazwa}.npz", dane=np.array(dane), X=np.array(M.X), Y=np.array(M.Y))
    (OUT / f"{nazwa}.json").write_text(json.dumps(out))
    return out


def ocena_bez_uczenia(uczen, body, seed, lata, k_obr=500.0, tag="E9", n_celow=N_CELOW):
    k = BODIES[body]
    we = Pchanie(k, seed=2000 + seed, lata=lata)
    przew = heur(k_obr) if uczen == "HEUR" else None
    zad, rng = zadania(k, seed, n_celow), np.random.default_rng(6000 + seed)
    out = dict(uczen=uczen, cialo=body, seed=seed, lata=lata, k_obr=k_obr, max_na_cel=MAX_NA_CEL, ocena={f"{int(kr[0])}": ocen(przew, we, zad, rng, k.sym, kr) for kr in KRYTERIA})
    if przew is not None:
        out["model"] = blad_modelu(przew, odlozone(k, seed, lata))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{tag}_{body}_lata{int(lata)}_{uczen}_s{seed}.json").write_text(json.dumps(out))
    return out


if __name__ == "__main__":
    torch.set_num_threads(1)
    ap = argparse.ArgumentParser()
    ap.add_argument("--uczen", required=True, choices=UCZNIOWIE + ("HEUR", "LOS0"))
    ap.add_argument("--body", default="KW", choices=list(BODIES))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--lata", type=int, default=1)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--kroki", type=int, default=100)
    ap.add_argument("--n_push", type=int, default=N_PUSH)
    ap.add_argument("--k_obr", type=float, default=500.0)
    ap.add_argument("--tag", default="E9")
    a = ap.parse_args()
    if a.uczen in UCZNIOWIE:
        o = bieg(a.uczen, a.body, a.seed, bool(a.lata), a.lr, a.kroki, a.n_push, tag=a.tag)
        print("koniec", a.uczen, a.body, a.seed, "sukces", {k: v["sukces"][-1] for k, v in o["ocena"].items()}, "czas", round(o["czas_s"]))
    else:
        o = ocena_bez_uczenia(a.uczen, a.body, a.seed, bool(a.lata), a.k_obr, a.tag)
        print("koniec", a.uczen, a.body, a.seed, "sukces", {k: v["sukces"] for k, v in o["ocena"].items()}, "k_obr", a.k_obr)
