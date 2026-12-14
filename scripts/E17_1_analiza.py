"""E17-1 — analiza zgodna z PREREG Iteracja 112 (kryteria C1–C5, margines 0,05 / 25%, t½ i t90). python scripts/E17_1_analiza.py [katalog]
Wszystkie przedziały: 95% bootstrap po 24 jednostkach (klocek × ziarno 20–31); ×⅛ tylko eksploracyjnie (12 jednostek)."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

DIR = Path("logs/E17/e171")
T9 = ["0", "1", "5", "10", "25", "50", "100", "200", "300"]
W = ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
STOLE, NSW = ["e171_stol14", "e171_stol7"], ["e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
MARG, MARG_BL, PROG_POPR, FRAC = 0.05, 0.25, 0.10, 0.75
RNG = np.random.default_rng(171)


def wczytaj(d=DIR):
    out = {}
    for f in glob.glob(str(Path(d) / "*.json")):
        r = json.loads(Path(f).read_text())
        out[(r["body"], r["seed"], r["klucz"])] = r
    return out


def ci(v, n=4000):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    if len(v) < 2:
        return [float(v.mean()) if len(v) else np.nan, np.nan, np.nan]
    b = [v[RNG.integers(len(v), size=len(v))].mean() for _ in range(n)]
    return [float(v.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def krok_czasu(srednie, frac, d300, minimum=0.05):
    """Pierwszy punkt siatki z Δ(t) ≥ frac·Δ(300); None gdy Δ(300) < minimum."""
    if d300 < minimum:
        return None
    for t, v in zip(T9, srednie):
        if v >= frac * d300:
            return int(t)
    return 300


def main(d=DIR, wyj="logs/E17/analiza_e171.json"):
    D = wczytaj(d)
    U = sorted({(b, s) for b, s, _ in D if (b, s, "zam_stary") in D})
    n_osma = sorted({(b, s) for b, s, k in D if k.startswith("osma__")})
    out = dict(jednostek=len(U), jednostek_osma=len(n_osma), swiaty={}, lancuchy={}, kryteria={})
    g = lambda b, s, k: D.get((b, s, k))
    surv = lambda r, t: r["krzywa"][t]["sukces"]
    kl = {}
    for w in W:
        ok = [u for u in U if all(g(*u, f"{p}__{w}") for p in ("zam", "std", "kand"))]
        o = dict(n=len(ok))
        for arm in ("std", "kand"):
            o[arm] = dict(
                delta={t: ci([surv(g(*u, f"{arm}__{w}"), t) - surv(g(*u, f"zam__{w}"), t) for u in ok]) for t in T9},
                sukces={t: ci([surv(g(*u, f"{arm}__{w}"), t) for u in ok]) for t in T9},
                stary_300=ci([g(*u, f"{arm}__{w}")["stary"]["300"]["sukces"] - g(*u, "zam_stary")["stary"]["300"]["sukces"] for u in ok]),
                stary_100=ci([g(*u, f"{arm}__{w}")["stary"]["100"]["sukces"] - g(*u, "zam_stary")["stary"]["100"]["sukces"] for u in ok]),
                blad_wzgl={k: {t: ci([g(*u, f"{arm}__{w}")["bl"][t][k] / (g(*u, f"{arm}__{w}")["bl"]["0"][k] + 1e-9) - 1 for u in ok]) for t in T9[1:]} for k in ("nowy", "zad", "stary")},
                U_wzgl={t: ci([g(*u, f"{arm}__{w}")["U"][t] / (g(*u, f"{arm}__{w}")["U"]["0"] + 1e-9) - 1 for u in ok]) for t in T9[1:]},
                dw={t: float(np.mean([g(*u, f"{arm}__{w}")["dw"][t] for u in ok])) for t in T9},
                nupd={t: float(np.mean([g(*u, f"{arm}__{w}")["nupd"][t] for u in ok])) for t in T9})
        o["kand_minus_std_300"] = ci([surv(g(*u, f"kand__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for u in ok])
        d_std, d_kand = o["std"]["delta"]["300"], o["kand"]["delta"]["300"]
        o["klasa"] = "szkodliwy" if d_std[2] < -MARG else ("korzystny" if d_std[1] > MARG else "obojetny")
        o["zam_szum_t1_minus_t0_sd"] = float(np.std([surv(g(*u, f"zam__{w}"), "1") - surv(g(*u, f"zam__{w}"), "0") for u in ok], ddof=1))
        # interakcje potrzebne (ramię kandydat i standard)
        for arm in ("std", "kand"):
            sr = np.array([[surv(g(*u, f"{arm}__{w}"), t) - surv(g(*u, f"zam__{w}"), t) for t in T9] for u in ok])
            m = sr.mean(0)
            o[arm]["t_polowa"], o[arm]["t_90"] = krok_czasu(m, 0.5, m[-1]), krok_czasu(m, 0.9, m[-1])
            bt = {"t_polowa": [], "t_90": []}
            for _ in range(1000):
                mm = sr[RNG.integers(len(ok), size=len(ok))].mean(0)
                bt["t_polowa"].append(krok_czasu(mm, 0.5, mm[-1]) or -1); bt["t_90"].append(krok_czasu(mm, 0.9, mm[-1]) or -1)
            o[arm]["t_przedzial"] = {k: [int(np.percentile(v, 2.5)), int(np.percentile(v, 97.5))] for k, v in bt.items()}
            o[arm]["pierwszy_punkt_ge_005"] = next((int(t) for t, v in zip(T9, m) if v >= 0.05), None)
        # ×⅛ eksploracyjnie (12 jednostek)
        ok8 = [u for u in n_osma if g(*u, f"osma__{w}")]
        if ok8:
            o["osma"] = dict(n=len(ok8), delta300=ci([surv(g(*u, f"osma__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for u in ok8]),
                             kand_delta300_te_same=ci([surv(g(*u, f"kand__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for u in ok8]),
                             stary_300=ci([g(*u, f"osma__{w}")["stary"]["300"]["sukces"] - g(*u, "zam_stary")["stary"]["300"]["sukces"] for u in ok8]))
        out["swiaty"][w] = o; kl[w] = ok
    S = out["swiaty"]
    # ---------- C1: stoły szkodliwe dla standardu
    szk = [w for w in STOLE if S[w]["klasa"] == "szkodliwy"]
    if szk:
        per_u = [np.mean([surv(g(*u, f"kand__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for w in szk]) for u in U]
        c1 = dict(swiaty=szk, poprawa=ci(per_u), delta_kand={w: S[w]["kand"]["delta"]["300"] for w in szk})
        c1["spelnione"] = bool(c1["poprawa"][0] >= PROG_POPR and c1["poprawa"][1] > 0 and all(c1["delta_kand"][w][1] >= -MARG for w in szk))
    else:
        c1 = dict(swiaty=[], spelnione=None, uwaga="żaden stół nie jest szkodliwy dla standardu (górna granica Δ_std < −0,05) — brak szkody do usunięcia")
    out["kryteria"]["C1"] = c1
    # ---------- C2: światy korzystne
    kor = [w for w in W if S[w]["klasa"] == "korzystny"]
    if kor:
        ds = [np.mean([surv(g(*u, f"std__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for w in kor]) for u in U]
        dk = [np.mean([surv(g(*u, f"kand__{w}"), "300") - surv(g(*u, f"zam__{w}"), "300") for w in kor]) for u in U]
        roz = ci(np.array(dk) - np.array(ds))
        c2 = dict(swiaty=kor, delta_std=ci(ds), delta_kand=ci(dk), roznica=roz)
        c2["spelnione"] = bool(c2["delta_kand"][0] >= FRAC * c2["delta_std"][0] and roz[1] >= -MARG)
    else:
        c2 = dict(swiaty=[], spelnione=None, uwaga="brak światów korzystnych dla standardu")
    out["kryteria"]["C2"] = c2
    # ---------- C3: brak szkody w każdym świecie
    c3 = {w: dict(delta_kand=S[w]["kand"]["delta"]["300"], ok=bool(S[w]["kand"]["delta"]["300"][1] >= -MARG)) for w in W}
    out["kryteria"]["C3"] = dict(po_swiatach=c3, spelnione=bool(all(v["ok"] for v in c3.values())))
    # ---------- C4: stary świat
    c4 = {w: dict(stary_300=S[w]["kand"]["stary_300"], blad_stary_300=S[w]["kand"]["blad_wzgl"]["stary"]["300"], ok=bool(S[w]["kand"]["stary_300"][1] >= -MARG and S[w]["kand"]["blad_wzgl"]["stary"]["300"][2] <= MARG_BL)) for w in W}
    out["kryteria"]["C4"] = dict(po_swiatach=c4, spelnione=bool(all(v["ok"] for v in c4.values())))
    # ---------- łańcuchy
    ch = {}
    for arm in ("std", "kand", "osma"):
        for u in U:
            for (b, s, k), r in [((b, s, k), D[(b, s, k)]) for (b, s, k) in D if (b, s) == u and k.startswith(f"lan__{arm}__")]:
                A, B = r["A"], r["B"]
                if not g(*u, f"zam__{B}") or not g(*u, f"std__{B}"):
                    continue
                ch.setdefault(arm, []).append(dict(u=u, A=A, B=B, start=r["krzywa"]["0"]["sukces"] - surv(g(*u, f"zam__{B}"), "0"),
                                                   koniec_minus_pojedynczy=r["krzywa"]["300"]["sukces"] - surv(g(*u, f"{'kand' if arm == 'kand' else arm}__{B}"), "300") if g(*u, f"{arm}__{B}") else np.nan,
                                                   koniec_minus_zam=r["krzywa"]["300"]["sukces"] - surv(g(*u, f"zam__{B}"), "300"), blad_start=r["bl"]["0"]["nowy"] / (g(*u, f"zam__{B}")["bl"]["0"]["nowy"] + 1e-9) - 1))
    def agg(arm, wh, pole):
        per = {}
        for c in ch.get(arm, []):
            if wh(c):
                per.setdefault(c["u"], []).append(c[pole])
        return per
    grupy = dict(A_stol=lambda c: c["A"] in STOLE, B_stol=lambda c: c["B"] in STOLE and c["A"] not in STOLE, A_nonstol_B_nonstol=lambda c: c["A"] not in STOLE and c["B"] not in STOLE)
    for gn, wh in grupy.items():
        out["lancuchy"][gn] = {}
        for arm in ("std", "kand", "osma"):
            for pole in ("start", "koniec_minus_zam"):
                per = agg(arm, wh, pole)
                out["lancuchy"][gn][f"{arm}|{pole}"] = ci([np.mean(v) for v in per.values()]) + [len(per)]
        # różnica kandydat − standard (po jednostkach)
        for pole in ("start", "koniec_minus_zam"):
            a, b = agg("kand", wh, pole), agg("std", wh, pole)
            us = sorted(set(a) & set(b))
            out["lancuchy"][gn][f"kand_minus_std|{pole}"] = ci([np.mean(a[u]) - np.mean(b[u]) for u in us]) + [len(us)]
    if "A_stol" in out["lancuchy"]:
        r = out["lancuchy"]["A_stol"]["kand_minus_std|start"]; dk = out["lancuchy"]["A_stol"]["kand|start"]
        out["kryteria"]["C5"] = dict(poprawa_deficytu=r, deficyt_kand=dk, liczba_lancuchow_A_stol=int(sum(1 for c in ch.get("kand", []) if c["A"] in STOLE)), spelnione=bool(r[0] >= PROG_POPR and r[1] > 0 and dk[1] >= -MARG))
    # ---------- werdykt
    k = out["kryteria"]
    stol_popr = ci([np.mean([surv(g(*u, f"kand__{w}"), "300") - surv(g(*u, f"std__{w}"), "300") for w in STOLE]) for u in U])
    out["stol_poprawa_srednia_obu"] = stol_popr
    viol = [w for w in W if S[w]["kand"]["delta"]["300"][2] < -MARG]
    ocen = [k["C1"]["spelnione"], k["C2"]["spelnione"], k["C3"]["spelnione"], k["C4"]["spelnione"], k.get("C5", {}).get("spelnione")]
    if all(x is True for x in ocen):
        out["werdykt"] = "POTWIERDZONE"
    elif stol_popr[2] < MARG or len(viol) >= 2:
        out["werdykt"] = "ODRZUCONE"
    else:
        out["werdykt"] = "NIEROZSTRZYGNIĘTE"
    out["C_spelnione"] = dict(zip(["C1", "C2", "C3", "C4", "C5"], ocen))
    # zasoby
    fs = [json.loads(Path(f).read_text()) for f in glob.glob(str(Path(d) / "*.json"))]
    out["zasoby"] = dict(skladowych=len(fs), wall_suma_h=float(sum(f["wall_s"] for f in fs) / 3600), rss_max_mb=float(max(f["rss_mb"] for f in fs)), pchniecia=int(sum(f.get("pchniecia", 0) for f in fs)), kroki_uczenia=int(sum(f.get("kroki_uczenia", 0) for f in fs)),
                         wall_srednia_s=dict((p, float(np.mean([f["wall_s"] for f in fs if f["klucz"].startswith(p)]))) for p in ("zam__", "std__", "kand__", "osma__", "lan__")))
    Path(wyj).write_text(json.dumps(out, indent=1, default=float))
    print("jednostek", len(U), "| werdykt:", out["werdykt"], "| C:", out["C_spelnione"], "| stół poprawa", [round(x, 3) for x in stol_popr])
    for w in W:
        o = S[w]; f3 = lambda x: f"{x[0]:+.3f} [{x[1]:+.3f};{x[2]:+.3f}]"
        print(w.ljust(15), o["klasa"].ljust(10), "std", f3(o["std"]["delta"]["300"]), "kand", f3(o["kand"]["delta"]["300"]), "| stary kand", f3(o["kand"]["stary_300"]), "błąd stary", f"{o['kand']['blad_wzgl']['stary']['300'][0]:+.2f}", "| t½/t90 kand", o["kand"]["t_polowa"], o["kand"]["t_90"])
    return out


if __name__ == "__main__":
    main(*(sys.argv[1:2] or [DIR]))
