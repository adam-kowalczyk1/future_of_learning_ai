"""E15: tabele markdown z logs/E15/main_analiza.json, main_dodatkowe.json i main_transfer_lancuch.json (żeby liczby w raporcie pochodziły z plików, nie z pamięci)."""
import json
from pathlib import Path

O = Path("logs/E15")
a, d = json.loads((O / "main_analiza.json").read_text()), json.loads((O / "main_dodatkowe.json").read_text())
tl = json.loads((O / "main_transfer_lancuch.json").read_text()) if (O / "main_transfer_lancuch.json").exists() else {}
f = lambda x, p=3: "–" if x is None or x.get("srednia") is None else f"{x['srednia']:+.{p}f}" + (f" [{x['przedzial95'][0]:+.{p}f}; {x['przedzial95'][1]:+.{p}f}]" if "przedzial95" in x else "")
out = [f"**Jednostek:** {a['jednostek']}; werdykt: **{a['werdykt']}**\n"]
out.append("| ramię | start (t=0) | pole przyrostu | sukces po 300 | zapominanie świata A | przyrost L1 / L2 w serii |\n|---|---|---|---|---|---|")
for k, r in a["ramiona"].items():
    l = a["ramiona_lancuch"][k]
    out.append(f"| {k} | {r['start']:.3f} | {r['przyrost']:.3f} | {r['koniec']:.3f} | {r['zapominanie']:+.3f} | {l['L1']:.3f} / {l['L2']:.3f} |")
out.append(f"\nZ+ (od zera, 2300 pchnięć), sukces po 2300: **{a['Zplus_koniec_2300']:.3f}**\n")
out.append("| różnica | szybkość (przyrost) | p_Holm | start | wynik końcowy | pole pod krzywą | seria: przyrost w zad. 3 (L2) |\n|---|---|---|---|---|---|---|")
for k, v in a["porownania"].items():
    out.append(f"| {k} | {f(v['przyrost'])} | {v['przyrost'].get('p_holm', float('nan')):.3f} | {f(v['start'])} | {f(v['koniec'])} | {f(v['pole'])} | {f(v['lancuch_L2'])} |")
p = d.get("POSTHOC_start", {})
if p:
    out.append("\n**Post hoc (kontrola startu, ANCOVA, bootstrap po jednostkach):** przyrost: " + "; ".join(f"{k} {v['wsp']:+.3f} [{v['przedzial95'][0]:+.3f}; {v['przedzial95'][1]:+.3f}]" for k, v in p["przyrost_kontrola_startu"].items() if k != "start") +
               "; wynik końcowy bez kontroli: " + "; ".join(f"{k.split('_')[-1]} {f(v)}" for k, v in p.items() if k.startswith("koniec_bez")) + "\n")
out.append("**Według rodzaju zmiany** (start → po 300; Z+ po 2300):\n\n| zmiana | start K0 / K1 / K3 / Z0 | po 300 K0 / K1 / K3 / Z0 | Z+ po 2300 |\n|---|---|---|---|")
for z, m in d["wg_zmiany"].items():
    out.append(f"| {z} | " + " / ".join(f"{m[x]['start']:.2f}" for x in ('K0', 'K1', 'K3', 'Z0')) + " | " + " / ".join(f"{m[x]['koniec']:.2f}" for x in ('K0', 'K1', 'K3', 'Z0')) + f" | {d['Zplus_wg_zmiany_2300'][z]:.2f} |")
out.append("\n**Przeszczep strategii (reguła eksploracji, 300 pchnięć; start / przyrost / wynik):** " + "; ".join(f"{k} {v['start']:.3f} / {v['przyrost']:.3f} / {v['koniec']:.3f}" for k, v in a["przeszczep"].items() if "start" in v))
out.append("kontrasty (przyrost): wagi T3−T1 " + f(a["przeszczep"]["wagi_T3-T1"]) + "; statystyki T2−T1 " + f(a["przeszczep"]["statystyki_T2-T1"]) + "; T4−T3 " + f(a["przeszczep"]["wagi_i_statystyki_T4-T3"]) + "; wzmacnianie (T4−T3)−(T2−T1) " + f(a["przeszczep"]["wzmacnianie_(T4-T3)-(T2-T1)"]))
out.append("\n**Nachylenie przyrostu w serii zadań (od numeru zadania):** " + "; ".join(f"{k} {f(v)}" for k, v in a["nachylenie_lancucha"].items()))
if tl:
    out.append("\n**Transfer w łańcuchu — start na kolejnym zadaniu po adaptacji do poprzednich minus start niezależny:** " + "; ".join(f"{k} {f(v['start_lancuch_minus_niezalezne'])}" for k, v in tl.items() if k.startswith(("K0", "K3", "K1"))))
E, F, D = d["E15-E_ABA"], d["E15-F_obrot"], d["E15-D_ciekawosc"]
out.append("\n**E15-D (ciekawość; start / przyrost / koniec):** " + "; ".join(f"{k}: {D[k]['start']['srednia']:.3f} / {D[k]['przyrost']['srednia']:.3f} / {D[k]['koniec']['srednia']:.3f}" for k in ("D0", "D", "K1", "K3", "K0")) + "; różnice w starcie: " + "; ".join(f"{k} {f(D[k]['start'])}" for k in ("D0-K1", "D-K1", "K3-D0", "K3-D")))
out.append("**E15-E (A→B→A; ABA − pierwsze uczenie):** " + "; ".join(f"{k}: start {f(v['start_ABA_minus_N0'])}, przyrost {f(v['przyrost_ABA_minus_N0'])}" for k, v in E.items() if k in ("K0", "K1", "K3")))
out.append("**E15-F (obrót w miejscu, sukces):** " + "; ".join(f"{k} {F[k]['srednia']:.3f}" for k in ("K0", "K1", "K3", "POM", "Z0")) + "; K3−K1 " + f(F["K3-K1"]) + "; K3−K0 " + f(F["K3-K0"]))
if "E15-B_dlugosc" in d:
    out.append("\n**E15-B (długość dzieciństwa; n jednostek; start / wynik końcowy przy równym budżecie / przyrost 300):**\n\n| c | n | start | koniec (równy łączny budżet) | przyrost |\n|---|---|---|---|---|")
    for k, v in d["E15-B_dlugosc"].items():
        out.append(f"| {k} | {v['n']} | {f(v['start'])} | {f(v['koniec_rowny_budzet'])} | {f(v['przyrost300'])} |")
    out.append("\n**E15-C (różnorodność dzieciństwa; start / przyrost):** " + "; ".join(f"{k}: {f(v['start'])} / {f(v['przyrost'])}" for k, v in d["E15-C_roznorodnosc"].items()))
Path("to_human/_tabele_E15.md").write_text("\n".join(out))
print("\n".join(out)[:3000])
