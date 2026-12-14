"""E17-0 — analiza zgodna z PREREG Iteracja 111. python scripts/E17_analiza.py x1|x2|x3|x4|wyzwalacze|zasoby
Wszystkie przedziały: 95% bootstrap po jednostkach (opis i wyjaśnianie na światach E16, nie werdykty)."""
import glob
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path("logs/E17")
T5 = ["0", "50", "100", "200", "300"]
SW = ["klocek", "t_naped", "t_rozmiar", "t_srodek", "t_stol", "t_tarcie"]
STOL = "t_stol"
KOR, OBOJ = ["klocek", "t_naped", "t_rozmiar"], ["t_tarcie", "t_srodek"]
RNG = np.random.default_rng(17)


def wczytaj(exp):
    d = {}
    for f in glob.glob(str(OUT / exp / "*.json")):
        r = json.loads(Path(f).read_text())
        d[(r["body"], r["seed"], r["klucz"])] = r
    return d


def ci(v, n=4000):
    v = np.asarray([x for x in v if np.isfinite(x)], float)
    if len(v) < 2:
        return float(v.mean()) if len(v) else np.nan, [np.nan, np.nan]
    b = [v[RNG.integers(len(v), size=len(v))].mean() for _ in range(n)]
    return float(v.mean()), [float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))]


def jednostki(d):
    return sorted({(b, s) for b, s, _ in d})


def x1():
    d = wczytaj("x1")
    U = jednostki(d)
    out = dict(jednostek=len(U), swiaty={})
    for z in SW:
        o = {}
        ok = [u for u in U if (u[0], u[1], f"uczenie__{z}") in d and (u[0], u[1], f"zamrozony__{z}") in d]
        g = lambda arm, u: d[(u[0], u[1], f"{arm}__{z}")]
        o["n"] = len(ok)
        if not ok:
            out["swiaty"][z] = o; continue
        o["sukces_uczenie"] = {t: ci([g("uczenie", u)["krzywa"][t]["sukces"] for u in ok]) for t in T5}
        o["sukces_zamrozone"] = {t: ci([g("zamrozony", u)["krzywa"][t]["sukces"] for u in ok]) for t in T5}
        o["delta_nowy"] = {t: ci([g("uczenie", u)["krzywa"][t]["sukces"] - g("zamrozony", u)["krzywa"][t]["sukces"] for u in ok]) for t in T5}
        o["delta_stary"] = {t: ci([g("uczenie", u)["stary"][t]["sukces"] - g("zamrozony", u)["stary"][t]["sukces"] for u in ok]) for t in ("0", "100", "300")}
        o["stary_zmiana_uczenie"] = ci([g("uczenie", u)["stary"]["300"]["sukces"] - g("uczenie", u)["stary"]["0"]["sukces"] for u in ok])
        # względna zmiana błędu sond (t wobec 0), ramię uczenie
        o["blad_wzgl"] = {k: {t: ci([g("uczenie", u)["bl"][t][k] / (g("uczenie", u)["bl"]["0"][k] + 1e-9) - 1 for u in ok]) for t in T5[1:]} for k in ("nowy", "zad", "stary")}
        o["U_wzgl"] = {t: ci([g("uczenie", u)["U"][t] / (g("uczenie", u)["U"]["0"] + 1e-9) - 1 for u in ok]) for t in T5[1:]}
        o["blad_poczatkowy"] = {k: float(np.mean([g("uczenie", u)["bl"]["0"][k] for u in ok])) for k in ("nowy", "zad", "stary")}
        # flagi mechanizmu (t = 300)
        rw = lambda k: o["blad_wzgl"][k]["300"]
        rosnie = lambda k: rw(k)[0] >= 0.10 and rw(k)[1][0] > 0
        o["flagi"] = dict(N=bool(rosnie("nowy") or rosnie("zad")), S=bool(rosnie("stary")),
                          P=bool(all(rw(k)[0] <= 0.05 for k in ("nowy", "zad", "stary")) and o["delta_nowy"]["300"][0] <= -0.10),
                          U_dol=bool(o["U_wzgl"]["300"][0] <= -0.30 and rw("nowy")[0] >= 0))
        out["swiaty"][z] = o
    return out


def x3(o1):
    d3, d1 = wczytaj("x3"), wczytaj("x1")
    U = jednostki(d3)
    kom = sorted({k.split("__")[0] for _, _, k in d3})
    if not U:
        return {}
    def delta(u, z, cell):
        zam = d1[(u[0], u[1], f"zamrozony__{z}")]["krzywa"]["300"]["sukces"]
        if cell == "lr1.0_st60":
            return d1[(u[0], u[1], f"uczenie__{z}")]["krzywa"]["300"]["sukces"] - zam
        r = d3.get((u[0], u[1], f"{cell}__{z}"))
        return np.nan if r is None else r["krzywa"]["300"]["sukces"] - zam
    out = dict(jednostek=len(U), komorki={})
    base = {z: np.array([delta(u, z, "lr1.0_st60") for u in U]) for z in SW}
    for cell in ["lr1.0_st60"] + kom:
        D = {z: np.array([delta(u, z, cell) for u in U]) for z in SW}
        r = dict(delta={z: ci(D[z]) for z in SW})
        r["stol_poprawa_wzgl_bazowej"] = ci(D[STOL] - base[STOL])
        dk, dk0 = np.mean([D[z] for z in KOR], 0), np.mean([base[z] for z in KOR], 0)
        r["korzysci"] = ci(dk); r["korzysci_baza"] = float(dk0.mean())
        r["oboj_roznica_wzgl_bazowej"] = float(np.mean([(D[z] - base[z]).mean() for z in OBOJ]))
        r["srednia_6"] = float(np.mean([D[z].mean() for z in SW]))
        r["blad300_wzgl"] = {k: ci([d3[(u[0], u[1], f"{cell}__" + STOL)]["bl"]["300"][k] / (d3[(u[0], u[1], f"{cell}__" + STOL)]["bl"]["0"][k] + 1e-9) - 1 for u in U if (u[0], u[1], f"{cell}__{STOL}") in d3]) for k in ("nowy", "zad", "stary")} if cell != "lr1.0_st60" else None
        r["kandydat"] = bool(cell != "lr1.0_st60" and r["stol_poprawa_wzgl_bazowej"][0] >= 0.10 and r["stol_poprawa_wzgl_bazowej"][1][0] > 0 and r["korzysci"][0] >= 0.75 * r["korzysci_baza"] and r["oboj_roznica_wzgl_bazowej"] >= -0.03)
        out["komorki"][cell] = r
    kand = [c for c, r in out["komorki"].items() if r["kandydat"]]
    out["kandydaci"] = kand
    out["wybor"] = max(kand, key=lambda c: out["komorki"][c]["srednia_6"]) if kand else None
    return out


def x2():
    d2, d1 = wczytaj("x2"), wczytaj("x1")
    U = jednostki(d2)
    if not U:
        return {}
    out = {}
    for nm in ("nowe", "pula"):
        out[nm] = {}
        for z in sorted({k.split("__")[1] for _, _, k in d2}):
            dd = [d2[(u[0], u[1], f"f{nm}__{z}")]["krzywa"]["300"]["sukces"] - d1[(u[0], u[1], f"zamrozony__{z}")]["krzywa"]["300"]["sukces"] for u in U if (u[0], u[1], f"f{nm}__{z}") in d2]
            bb = [d1[(u[0], u[1], f"uczenie__{z}")]["krzywa"]["300"]["sukces"] - d1[(u[0], u[1], f"zamrozony__{z}")]["krzywa"]["300"]["sukces"] for u in U if (u[0], u[1], f"f{nm}__{z}") in d2]
            out[nm][z] = dict(delta=ci(dd), delta_baza_0_5=ci(bb), poprawa=ci(np.array(dd) - np.array(bb)))
    return out


# ---------------- X4
def auc(a, b):
    a, b = np.asarray(a), np.asarray(b)
    return float(((a[:, None] > b[None]).sum() + 0.5 * (a[:, None] == b[None]).sum()) / (len(a) * len(b)))


def stat(r, n, mu, sd):
    r = np.array(r)[:n]
    s = np.minimum((r ** 2).sum(1), 50.0)
    S1 = float(np.log1p(s).mean())
    S2 = float(n * (((r.mean(0) - mu) / sd) ** 2).sum())
    return S1, S2


def struktura(r, n):
    r = np.array(r)[:n]
    ev = np.linalg.eigvalsh(r.T @ r)
    return dict(poziom=float(np.log1p(np.minimum((r ** 2).sum(1), 50.0)).mean()), spojnosc=float(np.linalg.norm(r.mean(0)) / (np.linalg.norm(r, axis=1).mean() + 1e-9)), pc1=float(ev[-1] / (ev.sum() + 1e-9)))


def x4():
    d = wczytaj("x4")
    U = jednostki(d)
    NS = [5, 10, 20, 40, 60]
    out = dict(jednostek=len(U), swiaty={})
    zs = [z for z in SW]
    res = {z: {n: {"S1": [], "S2": [], "tpr1": [], "tpr2": [], "fpr1": [], "fpr2": []} for n in NS} for z in zs}
    struk = {n: [] for n in (40,)}
    for u in U:
        if (u[0], u[1], "stary_cal") not in d or (u[0], u[1], "stary_test") not in d:
            continue
        cal = d[(u[0], u[1], "stary_cal")]["strumienie"]; test = d[(u[0], u[1], "stary_test")]["strumienie"]
        allr = np.concatenate([np.array(s) for s in cal]); mu, sd = allr.mean(0), allr.std(0) + 1e-9
        for z in zs:
            if (u[0], u[1], f"zmiana__{z}") not in d:
                continue
            ch = d[(u[0], u[1], f"zmiana__{z}")]["strumienie"]
            for n in NS:
                if min(len(s) for s in ch + test + cal) < n:
                    continue
                sc = np.array([stat(s, n, mu, sd) for s in cal]); st = np.array([stat(s, n, mu, sd) for s in test]); sh = np.array([stat(s, n, mu, sd) for s in ch])
                for i, nm in enumerate(("S1", "S2")):
                    res[z][n][nm].append(auc(sh[:, i], st[:, i]))
                    th = np.percentile(sc[:, i], 90)
                    res[z][n][f"tpr{i + 1}"].append(float((sh[:, i] > th).mean())); res[z][n][f"fpr{i + 1}"].append(float((st[:, i] > th).mean()))
    for z in zs:
        out["swiaty"][z] = {n: {k: ci(v) for k, v in res[z][n].items() if v} for n in NS}
        w = out["swiaty"][z].get(20)
        if w:
            best = max(("S1", "S2"), key=lambda k: w[k][0])
            out["swiaty"][z]["wykrywalna_20"] = bool(w[best][0] >= 0.8 and w[best][1][0] >= 0.7)
            out["swiaty"][z]["najlepsza_statystyka_20"] = best
        mn = [n for n in NS if out["swiaty"][z].get(n) and max(out["swiaty"][z][n]["S1"][0], out["swiaty"][z][n]["S2"][0]) >= 0.8 and max(out["swiaty"][z][n]["S1"][1][0], out["swiaty"][z][n]["S2"][1][0]) >= 0.7]
        out["swiaty"][z]["min_n_wykrywalnosci"] = mn[0] if mn else None
    # eksploracyjnie: stół vs (klocek ∪ napęd), cechy struktury, n = 40
    ex = {k: [] for k in ("poziom", "spojnosc", "pc1")}
    for u in U:
        try:
            A = [struktura(s, 40) for s in d[(u[0], u[1], f"zmiana__{STOL}")]["strumienie"]]
            B = [struktura(s, 40) for z in ("klocek", "t_naped") for s in d[(u[0], u[1], f"zmiana__{z}")]["strumienie"]]
        except KeyError:
            continue
        for k in ex:
            ex[k].append(auc([a[k] for a in A], [b[k] for b in B]))
    out["stol_vs_klocek_naped_n40_AUC"] = {k: ci(v) for k, v in ex.items() if v}
    return out


def x5():
    d5 = wczytaj("x5")
    U = jednostki(d5)
    if not U:
        return {}
    cells = ["zachowaj_zA", "zachowaj_bezA", "reset_zA", "reset_bezA"]
    out = dict(jednostek=len(U), komorki={})
    # odniesienie: start na B z modelu bazowego = E16 'K0|B' t = 0; kontrola odtworzenia: zachowaj_zA vs E16 lancuch|K0
    ref = {}
    for b, sd in U:
        e16 = json.loads(Path(f"logs/E16/main/{b}_s{sd}.json").read_text())["skladowe"]
        B = d5[(b, sd, "zachowaj_zA")]["B"]
        ref[(b, sd)] = dict(start_baza=e16[f"K0|{B}"]["krzywa"]["0"]["sukces"], koniec_baza=e16[f"K0|{B}"]["krzywa"]["300"]["sukces"], lanc0=e16["lancuch|K0"]["krzywa_B"]["0"]["sukces"], lanc300=e16["lancuch|K0"]["krzywa_B"]["300"]["sukces"])
    out["odtworzenie_E16_lancuch"] = bool(all(d5[(b, sd, "zachowaj_zA")]["krzywa"]["0"]["sukces"] == ref[(b, sd)]["lanc0"] and d5[(b, sd, "zachowaj_zA")]["krzywa"]["300"]["sukces"] == ref[(b, sd)]["lanc300"] for b, sd in U))
    for c in cells:
        o = {}
        o["start_minus_baza"] = ci([d5[(b, sd, c)]["krzywa"]["0"]["sukces"] - ref[(b, sd)]["start_baza"] for b, sd in U])
        o["koniec_minus_baza"] = ci([d5[(b, sd, c)]["krzywa"]["300"]["sukces"] - ref[(b, sd)]["koniec_baza"] for b, sd in U])
        o["koniec_minus_zachowaj_zA"] = ci([d5[(b, sd, c)]["krzywa"]["300"]["sukces"] - d5[(b, sd, "zachowaj_zA")]["krzywa"]["300"]["sukces"] for b, sd in U])
        o["blad_start_nowy_wzgl_bazy"] = ci([d5[(b, sd, c)]["bl"]["0"]["nowy"] / (d5[(b, sd, "reset_bezA")]["bl"]["0"]["nowy"] + 1e-9) - 1 for b, sd in U])
        out["komorki"][c] = o
    return out


def zasoby():
    out = {}
    for e in ("x1", "x2", "x3", "x4", "x5"):
        fs = glob.glob(str(OUT / e / "*.json"))
        if not fs:
            continue
        r = [json.loads(Path(f).read_text()) for f in fs]
        w = np.array([x["wall_s"] for x in r])
        pch = sum(x.get("pchniecia", 0) for x in r)
        out[e] = dict(skladowych=len(r), wall_suma_h=float(w.sum() / 3600), wall_srednia_s=float(w.mean()), wall_max_s=float(w.max()), rss_max_mb=float(max(x["rss_mb"] for x in r)), pchniecia_ramion_lub_strumieni=int(pch),
                      kroki_uczenia=int(sum(x.get("kroki_uczenia", 0) for x in r)))
    b = OUT / "bench.json"
    if b.exists():
        out["rownolegle"] = json.loads(b.read_text())
    return out


if __name__ == "__main__":
    e = sys.argv[1]
    if e == "x1":
        o = x1()
    elif e == "x2":
        o = x2()
    elif e == "x3":
        o = x3(None)
    elif e == "x4":
        o = x4()
    elif e == "x5":
        o = x5()
    else:
        o = zasoby()
    (OUT / f"analiza_{e}.json").write_text(json.dumps(o, indent=1, default=float))
    print(json.dumps(o, indent=1, default=float)[:6000] if e in ("zasoby",) else f"zapisano analiza_{e}.json")
