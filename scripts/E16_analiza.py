"""E16 — analiza zgodna z prerejestracją (PREREG, Iteracja 109 i dopisek 1). Wejście: logs/E16/<tag>/*.json (jednostki klocek × ziarno), logs/E16/trening|strojenie.
Wyjście: logs/E16/<tag>_analiza.json. Werdykt główny: sukces po 300 pchnięciach, uśredniony po sześciu światach testowych, parami po jednostkach (test znaków przestawień, jednostronnie, Holm dla 3 porównań;
ODRZUCONE gdy przedziały 95% różnic E16-1 − E16-0 i E16-1 − K0 w ±0,03 albo górna granica < 0). Osobno: światy poza zakresem treningu i nowe rodzaje zmian.
  python scripts/E16_analiza.py main"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_analiza as A  # noqa: E402
import E16  # noqa: E402

OUT = Path("logs/E16")
ARMS = ("K0", "K0los", "K1", "K3", "E160", "E161", "E161s")
T = [0, 50, 100, 200, 300]
RODZAJE = {"t_tarcie": "poza_zakresem", "t_rozmiar": "poza_zakresem", "t_stol": "poza_zakresem", "klocek": "nowy", "t_naped": "nowy", "t_srodek": "nowy"}
MARG = 0.03


def wczytaj(tag):
    return {(d["body"], d["seed"]): d for d in (json.loads(p.read_text()) for p in sorted((OUT / tag).glob("*_s*.json"))) if d.get("koniec")}


def kr(r):
    return np.array([r["krzywa"][str(t)]["sukces"] for t in T])


def wektor(jed, arm, worlds, f):
    """Dla każdej jednostki: średnia po światach z f(składowa)."""
    return np.array([np.mean([f(d["skladowe"][f"{arm}|{z}"]) for z in worlds if f"{arm}|{z}" in d["skladowe"]]) for d in jed.values()])


def werdykt(tab):
    rng = np.random.default_rng(1)
    t = {k: A.test(v, rng) for k, v in tab.items()}
    ps = [t[k].get("p_jednostronne", 1.0) for k in tab]
    for k, h in zip(tab, A.holm(ps)):
        t[k]["p_holm"] = h
    ok = lambda x: (x["przedzial95"][0] > -MARG and x["przedzial95"][1] < MARG) or x["przedzial95"][1] < 0
    pot = all(t[k]["p_holm"] < 0.05 for k in tab)
    odrz = ok(t["E161-E160"]) and ok(t["E161-K0"])
    return t, ("POTWIERDZONE" if pot else ("ODRZUCONE" if odrz else "NIEROZSTRZYGNIĘTE"))


def main(tag="main"):
    jed = wczytaj(tag)
    rng = np.random.default_rng(2)
    swiaty = sorted({k.split("|")[1] for d in jed.values() for k in d["skladowe"] if k.split("|")[0] == "K0"})
    s300 = lambda r: r["krzywa"]["300"]["sukces"]
    out = dict(tag=tag, jednostek=len(jed), swiaty=swiaty)
    kat = {"wszystkie": swiaty, "poza_zakresem": [z for z in swiaty if RODZAJE.get(z) == "poza_zakresem"], "nowy": [z for z in swiaty if RODZAJE.get(z) == "nowy"]}
    out["werdykty"], out["porownania"] = {}, {}
    for nm, ws in kat.items():
        v = {a: wektor(jed, a, ws, s300) for a in ARMS}
        tab = {"E161-E160": v["E161"] - v["E160"], "E161-K0": v["E161"] - v["K0"], "E161-K0los": v["E161"] - v["K0los"]}
        t, w = werdykt(tab)
        out["werdykty"][nm] = w
        dod = {"E160-K0": v["E160"] - v["K0"], "K0los-K0": v["K0los"] - v["K0"], "E161s-E160": v["E161s"] - v["E160"], "E161s-K0": v["E161s"] - v["K0"], "K1-K0": v["K1"] - v["K0"], "K3-K0": v["K3"] - v["K0"]}
        out["porownania"][nm] = dict(glowne=t, dodatkowe={k: A.test(x, rng) for k, x in dod.items()}, srednie={a: float(v[a].mean()) for a in ARMS})
    # po świecie
    out["wg_swiata"] = {z: {a: dict(s0=float(wektor(jed, a, [z], lambda r: r["krzywa"]["0"]["sukces"]).mean()), s300=float(wektor(jed, a, [z], s300).mean()), przyrost=float(wektor(jed, a, [z], lambda r: np.trapezoid(kr(r) - kr(r)[0], T) / 300).mean()),
                                zapominanie=float(wektor(jed, a, [z], lambda r: r["stary"]["300"]["sukces"] - r["stary"]["0"]["sukces"]).mean())) for a in ARMS} for z in swiaty}
    out["krzywe"] = {a: [float(np.mean([kr(d["skladowe"][f"{a}|{z}"])[i] for d in jed.values() for z in swiaty if f"{a}|{z}" in d["skladowe"]])) for i in range(len(T))] for a in ARMS}
    # kontrola zamrożona: uczące (z modelu bazowego) − zamrożone, po świecie
    zam = {}
    for base, arm in (("K0", "K0"), ("K1", "K1"), ("K3", "K3")):
        for z in swiaty:
            v = np.array([d["skladowe"][f"{arm}|{z}"]["krzywa"]["300"]["sukces"] - d["skladowe"][f"zamrozony|{base}"]["swiaty"][z]["sukces_300"] for d in jed.values()])
            zam[f"{arm}|{z}"] = A.test(v, rng)
    out["uczenie_minus_zamrozone"] = zam
    out["zamrozone_wartosci"] = {f"{b}|{z}": float(np.mean([d["skladowe"][f"zamrozony|{b}"]["swiaty"][z]["sukces_300"] for d in jed.values()])) for b in ("K0", "K1", "K3") for z in swiaty}
    # negatywny transfer w serii A→B: start na B po adaptacji do A minus start na B z bazy
    nt = {}
    for arm in ("K0", "E160", "E161"):
        v = [d["skladowe"][f"lancuch|{arm}"]["krzywa_B"]["0"]["sukces"] - d["skladowe"][f"K0|{d['skladowe'][f'lancuch|{arm}']['B']}"]["krzywa"]["0"]["sukces"] for d in jed.values()]
        w_ = [d["skladowe"][f"lancuch|{arm}"]["krzywa_B"]["300"]["sukces"] - d["skladowe"][f"K0|{d['skladowe'][f'lancuch|{arm}']['B']}"]["krzywa"]["300"]["sukces"] for d in jed.values()]
        nt[arm] = dict(start_B_po_A_minus_z_bazy=A.test(v, rng), koniec_B_po_A_minus_z_bazy=A.test(w_, rng))
    out["negatywny_transfer_seria"] = nt
    # koszt
    kosz = {}
    for b in ("KW", "PR"):
        try:
            st = json.loads((OUT / "strojenie" / b / "wynik.json").read_text())
            tl = json.loads((OUT / "trening" / b / "log.json").read_text())
            eps = sorted((OUT / "trening" / b).glob("r*_s*.npz"))
            metas = [json.loads(str(E16.lad(f)["meta"])) for f in eps]
            czas = sum(m["czas"] for m in metas)
            pch = sum(m["pchniecia"] for m in metas)
            kosz[b] = dict(E160_strojenie_pchniec=st["pchniecia"], E160_strojenie_czas_s=st["czas_s"], E161_trening_epizodow=len(eps), E161_trening_pchniec=pch, E161_trening_czas_s=czas,
                           wybor_E160=st["najlepsza"], srednie_s300_konfiguracji=st["srednie_s300"], wariant_etykiety=json.loads((OUT / "trening" / b / "wariant_etykiety.json").read_text()),
                           rundy=[x for x in tl if "runda" in x], niespodzianka_r2=[x for x in tl if "niespodzianka_r2" in x], wybor_rundy=json.loads((OUT / "strojenie" / b / "wynik_vnet.json").read_text()))
        except FileNotFoundError:
            pass
    out["koszt_i_trening"] = kosz
    out["koszt_adaptacji_na_komponent_s"] = {a: float(np.mean([d["skladowe"][k]["s_wall"] for d in jed.values() for k in d["skladowe"] if k.startswith(a + "|")])) for a in ARMS}
    (OUT / f"{tag}_analiza.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    f = lambda x: "-" if x.get("srednia") is None else f"{x['srednia']:+.3f} [{x['przedzial95'][0]:+.3f}; {x['przedzial95'][1]:+.3f}]" + (f" p_Holm {x['p_holm']:.3f}" if "p_holm" in x else "")
    print("jednostek:", len(jed), "| werdykty:", out["werdykty"])
    for nm in kat:
        print(f"== {nm}: średnie s300", {a: round(v, 3) for a, v in out["porownania"][nm]["srednie"].items()})
        for k, v in out["porownania"][nm]["glowne"].items():
            print("  ", k, f(v))
        print("   dod:", {k: f(v) for k, v in out["porownania"][nm]["dodatkowe"].items()})
    return out


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
