"""R4b: analiza etapu (pilot | main | inny znacznik biegu) — miary i werdykty według plans/R4b.json. Zapis: logs/R4b/analysis_<etap>.json.

GŁÓWNA 1: pole pod krzywą PRAWDZIWEGO sukcesu po zmianie (oceny po 0…60 próbach), średnia z 4 epizodów ziarna; pary po ziarnie.
GŁÓWNA 2: próby do odzyskania = pierwsza ocena, od której sukces ≥ 0,9 × własny sukces sprzed zmiany w 2 kolejnych ocenach (None = brak).
WERDYKT 1: H − lepszy z (BAYES, IDENT) ≥ 0,05 (p < 0,01) na obu ciałach oraz H − POMIESZANE > 0 (p < 0,01); ODRZUCONE: ≤ 0,02 na obu.
WERDYKT 2: lepszy z (BAYES, IDENT, H) − lepszy z (A_KOREKTA, C_PIEC) ≥ 0,05 (p < 0,01/3) na obu; ODRZUCONE: ≤ 0,02 na obu.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.analysis.trials import sign_flip_p  # noqa: E402

OUT = Path("logs/R4b")
PROGI = dict(V1=0.05, V1_ODRZ=0.02, V2=0.05, V2_ODRZ=0.02, P=0.01, P_V2=0.01 / 3, ODZYSKANIE=0.9, SUSTAIN=2)
KLASYCZNE_DIAGNOZY, BEZ_DIAGNOZY = ("BAYES", "IDENT"), ("A_KOREKTA", "C_PIEC")
OSOBNO = [("H", "H_BEZ_PYTAN"), ("H", "H_BEZ_PO_SUKCESIE"), ("H", "H_JEDEN"), ("H", "POMIESZANE"), ("H", "BAYES"), ("H", "IDENT"), ("BAYES", "IDENT"), ("BAYES", "A_KOREKTA"),
          ("IDENT", "A_KOREKTA"), ("BAYES", "C_PIEC"), ("IDENT", "C_PIEC"), ("A_KOREKTA", "C_PIEC")]
PRAWDA = lambda z: "zadna" if z["przyczyna"] == "stol" else z["przyczyna"]


def krzywa(e):
    t = sorted(map(int, e["oceny"]))
    return np.array(t, float), np.array([e["oceny"][str(x)]["sukces"] for x in t])


def pole(e):
    t, s = krzywa(e)
    return float(((s[1:] + s[:-1]) / 2 * np.diff(t)).sum() / (t[-1] - t[0]))


def odzyskanie(e, przed):
    t, s = krzywa(e)
    for i in range(len(s) - PROGI["SUSTAIN"] + 1):
        if all(v >= PROGI["ODZYSKANIE"] * przed for v in s[i:i + PROGI["SUSTAIN"]]):
            return int(t[i])
    return None


def rodzaje(n):
    """Jakie naprawy są włączone we wpisie z listy napraw (progi: skala skutku ±5%, przesunięcie 1 mm, obrót 0,5°, droga 1%)."""
    r = set()
    if n.get("rodzaj") == "wolniej":
        r.add("wolniej")
    if "a" in n:
        if max(abs(x - 1) for x in n["a"]) > 0.05:
            r.add("tarcie")
        if float(np.hypot(*n["przes_mm"])) > 1.0 or abs(n["obrot_deg"]) > 0.5:
            r.add("kamera")
        if abs(n["droga"] - 1) > 0.01:
            r.add("naped")
    return r


def zbedne(e, budzet):
    """(czy była naprawa zbędna, liczba prób przeżytych z włączoną naprawą zbędną). Zbędna = inna niż prawdziwa przyczyna (przy niewinnej: każda)."""
    dobre = set(PRAWDA(e["zmiana"]).split("+")) - {"opoznienie", "zadna"}
    stan, tempo, ile, byla, wpisy = set(), False, 0, False, sorted(e["naprawy"], key=lambda n: n["t"])
    for t in range(budzet):
        for n in [n for n in wpisy if n["t"] == t]:
            if "rodzaj" in n:
                tempo = n["rodzaj"] == "wolniej"
            else:
                stan = rodzaje(n)
        zle = (stan | ({"wolniej"} if tempo else set())) - dobre
        ile += bool(zle)
        byla |= bool(zle)
    return byla, ile


def opis_biegu(o):
    ep, przed, budzet = o["epizody"], o["przed"]["sukces"], o["budzet"]
    odz = [odzyskanie(e, przed) for e in ep]
    zb = [zbedne(e, budzet) for e in ep]
    d = dict(przed=przed, pole=float(np.mean([pole(e) for e in ep])), pole_wzgl=float(np.mean([pole(e) for e in ep])) - przed, pole_po_przyczynie={p: float(np.mean([pole(e) for e in ep if PRAWDA(e["zmiana"]) == p])) for p in {PRAWDA(e["zmiana"]) for e in ep}},  # wersja (b): dwa epizody „zadna” na ziarno → średnia krzywa=np.mean([krzywa(e)[1] for e in ep], 0).tolist(),
             odzyskanie=odz, trafne=[None if e["deklaracja_koncowa"] is None else e["deklaracja_koncowa"] == PRAWDA(e["zmiana"]) for e in ep],
             deklaracje=[(PRAWDA(e["zmiana"]), e["deklaracja_koncowa"]) for e in ep], zbedna_naprawa=[z[0] for z in zb], proby_ze_zbedna_naprawa=[z[1] for z in zb],
             pytania=[e["liczniki"]["pytania"] for e in ep], sprawdzenia=[e["liczniki"]["sprawdzenia"] for e in ep],
             falszywe_sukcesy=[e["liczniki"]["falszywe_sukcesy"] for e in ep], falszywe_zlapane=[e["liczniki"]["falszywe_zlapane"] for e in ep],
             falszywe_w_ocenie_koncowej=float(np.mean([e["oceny"][str(max(map(int, e["oceny"])))]["falszywe_sukcesy"] for e in ep])),
             koncowy=float(np.mean([krzywa(e)[1][-1] for e in ep])), przesuniete_5mm=float(np.mean([e["przesuniete_5mm"]["sukces"] for e in ep])), czas_s=o["czas_s"],
             koszt_z_gory=ep[0]["koszt_z_gory"])
    if "n_wywolan" in ep[0]:
        d["llm"] = dict(model=ep[0]["model"], effort=ep[0]["effort"], skrot_zapytan=ep[0]["skrot_zapytan"], wywolan=[e["n_wywolan"] for e in ep], koszt_usd=[e["koszt_usd"] for e in ep],
                        opoznienie_s=[e["opoznienie_s"] for e in ep], tokeny_we=[e["tokeny_we"] for e in ep], tokeny_wy=[e["tokeny_wy"] for e in ep],
                        rozroznienie_sigma=[x["rozroznienie_sigma"] for e in ep for x in e["dziennik"] if "rozroznienie_sigma" in x])
    return d


def zbierz(etap):
    R = defaultdict(dict)
    for f in sorted(OUT.glob(f"{etap}_*.json")):
        o = json.loads(f.read_text())
        R[(o["cialo"], o["uczen"])][o["seed"]] = opis_biegu(o)
    return R


def tabela(biegi):
    sp = lambda k: [x for b in biegi.values() for x in b[k]]
    odz, tr = sp("odzyskanie"), [x for x in sp("trafne") if x is not None]
    d = dict(n_ziaren=len(biegi), przed=float(np.mean([b["przed"] for b in biegi.values()])), pole=float(np.mean([b["pole"] for b in biegi.values()])), pole_wzgl=float(np.mean([b["pole_wzgl"] for b in biegi.values()])),
             pole_po_przyczynie={p: float(np.mean([b["pole_po_przyczynie"][p] for b in biegi.values() if p in b["pole_po_przyczynie"]])) for p in sorted({p for b in biegi.values() for p in b["pole_po_przyczynie"]})},
             krzywa=np.mean([b["krzywa"] for b in biegi.values()], 0).round(3).tolist(), koncowy=float(np.mean([b["koncowy"] for b in biegi.values()])),
             odzyskalo=f"{sum(x is not None for x in odz)} z {len(odz)}", odzyskanie_mediana=None if sum(x is None for x in odz) * 2 >= len(odz) else float(np.median([60 if x is None else x for x in odz])),
             trafne_deklaracje=None if not tr else float(np.mean(tr)), trafne_n=f"{sum(tr)} z {len(tr)}" if tr else None,
             trafne_po_przyczynie={p: f"{sum(k == p for pp, k in sp('deklaracje') if pp == p)} z {sum(pp == p for pp, _ in sp('deklaracje'))}" for p in sorted({pp for pp, _ in sp("deklaracje")})} if tr else None,
             epizody_ze_zbedna_naprawa=float(np.mean(sp("zbedna_naprawa"))), proby_ze_zbedna_naprawa=float(np.mean(sp("proby_ze_zbedna_naprawa"))),
             pytania=float(np.mean(sp("pytania"))), sprawdzenia=float(np.mean(sp("sprawdzenia"))), falszywe_sukcesy=int(sum(sp("falszywe_sukcesy"))), falszywe_zlapane=int(sum(sp("falszywe_zlapane"))),
             falszywe_w_ocenie_koncowej=float(np.mean([b["falszywe_w_ocenie_koncowej"] for b in biegi.values()])), przesuniete_5mm=float(np.mean([b["przesuniete_5mm"] for b in biegi.values()])),
             czas_biegu_s=float(np.mean([b["czas_s"] for b in biegi.values()])), koszt_z_gory=next(iter(biegi.values()))["koszt_z_gory"])
    if "llm" in next(iter(biegi.values())):
        L = [b["llm"] for b in biegi.values()]
        s = lambda k: [x for l in L for x in l[k]]
        d["llm"] = dict(model=L[0]["model"], effort=L[0]["effort"], skrot_zapytan=L[0]["skrot_zapytan"], wywolan_na_epizod=float(np.mean(s("wywolan"))), usd_na_epizod=float(np.mean(s("koszt_usd"))),
                        usd_razem=float(np.sum(s("koszt_usd"))), sekund_na_epizod=float(np.mean(s("opoznienie_s"))), tokeny_we_na_epizod=float(np.mean(s("tokeny_we"))), tokeny_wy_na_epizod=float(np.mean(s("tokeny_wy"))),
                        ruch_rozroznial_hipotezy=None if not s("rozroznienie_sigma") else float(np.mean([x >= 1.0 for x in s("rozroznienie_sigma")])))
    return d


def roznica(R, b, a_, b_, k="pole"):
    A, B = R.get((b, a_), {}), R.get((b, b_), {})
    z = sorted(set(A) & set(B))
    if not z:
        return None
    d = [A[s][k] - B[s][k] for s in z]
    t = sign_flip_p(d)
    return dict(t, p=t["p_jednostronne"], dodatnie=int(sum(v > 0 for v in d)), n=len(d))


if __name__ == "__main__":
    etap = sys.argv[1]
    R = zbierz(etap)
    ciala = sorted({b for b, _ in R})
    wyn = dict(etap=etap, progi=PROGI)
    v1, v2 = {}, {}
    for b in ciala:
        T = {u: tabela(biegi) for (bb, u), biegi in R.items() if bb == b}
        naj = lambda grupa: max((u for u in grupa if u in T), key=lambda u: T[u]["pole"], default=None)
        kd, bd, wd = naj(KLASYCZNE_DIAGNOZY), naj(BEZ_DIAGNOZY), naj(KLASYCZNE_DIAGNOZY + ("H",))
        testy = {f"{x} - {y}": roznica(R, b, x, y) for x, y in OSOBNO if roznica(R, b, x, y)}
        wzgl = {f"{x} - {y}": roznica(R, b, x, y, "pole_wzgl") for x, y in OSOBNO if roznica(R, b, x, y)}  # pole minus własny sukces sprzed zmiany (opisowo, bez wpływu na werdykty)
        r1, rp, r2 = roznica(R, b, "H", kd) if kd else None, roznica(R, b, "H", "POMIESZANE"), roznica(R, b, wd, bd) if wd and bd else None
        if r1:
            v1[b] = dict(wobec=kd, roznica=r1["srednia"], p=r1["p"], potwierdza=bool(r1["srednia"] >= PROGI["V1"] and r1["p"] < PROGI["P"] and rp and rp["srednia"] > 0 and rp["p"] < PROGI["P"]),
                         odrzuca=bool(r1["srednia"] <= PROGI["V1_ODRZ"]))
        if r2:
            v2[b] = dict(diagnoza=wd, bez=bd, roznica=r2["srednia"], p=r2["p"], potwierdza=bool(r2["srednia"] >= PROGI["V2"] and r2["p"] < PROGI["P_V2"]), odrzuca=bool(r2["srednia"] <= PROGI["V2_ODRZ"]))
        wyn[b] = dict(tabela=T, testy=testy, testy_wzgledem_wlasnego_poziomu=wzgl)
        print(f"\n== {b} ==")
        for u, t in sorted(T.items(), key=lambda kv: -kv[1]["pole"]):
            print(f"{u:18s} przed {t['przed']:.3f} pole {t['pole']:.3f} końc. {t['koncowy']:.3f} | {' '.join(f'{p[:4]} {v:.2f}' for p, v in t['pole_po_przyczynie'].items())} | odzyskało {t['odzyskalo']} (med. {t['odzyskanie_mediana']})"
                  f" | trafne {t['trafne_n']} | zbędna napr. {t['epizody_ze_zbedna_naprawa']:.2f} ep., {t['proby_ze_zbedna_naprawa']:.1f} prób | pytań {t['pytania']:.1f} spr. {t['sprawdzenia']:.1f}"
                  f" | fałsz. {t['falszywe_sukcesy']} złap. {t['falszywe_zlapane']} | +5 mm {t['przesuniete_5mm']:.2f} | {t['czas_biegu_s']:.0f} s" + (
                      f" | LLM {t['llm']['model']} {t['llm']['wywolan_na_epizod']:.1f} wyw., {t['llm']['usd_na_epizod']:.3f} USD, {t['llm']['sekund_na_epizod']:.0f} s na epizod" if "llm" in t else ""))
        for k, r in testy.items():
            print(f"   pole {k}: {r['srednia']:+.3f} (p = {r['p']:.4f}, {r['dodatnie']} z {r['n']}) | względem własnego poziomu sprzed zmiany: {wzgl[k]['srednia']:+.3f} (p = {wzgl[k]['p']:.4f})")
    werdykt = lambda v: "brak danych" if len(v) < len(ciala) or not v else "POTWIERDZONE" if all(x["potwierdza"] for x in v.values()) else "ODRZUCONE" if all(x["odrzuca"] for x in v.values()) else "NIEROZSTRZYGNIĘTE"
    wyn.update(werdykt_1=dict(wynik=werdykt(v1), ciala=v1), werdykt_2=dict(wynik=werdykt(v2), ciala=v2))
    print("\nWERDYKT 1 (model językowy):", wyn["werdykt_1"]["wynik"], v1, "\nWERDYKT 2 (diagnoza):", wyn["werdykt_2"]["wynik"], v2)
    (OUT / f"analysis_{etap}.json").write_text(json.dumps(wyn, ensure_ascii=False, indent=1))
