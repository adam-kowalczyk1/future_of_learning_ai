"""E16: raport wizualny HTML z rzeczywistych danych (logs/E16/<tag>/*.json, logs/E16/trening|strojenie). python scripts/E16_raport_html.py main to_human/RAPORT_E16.html"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_raport_html as H  # noqa: E402
import E16_analiza as A  # noqa: E402

KOL = dict(K0="#7a7a7a", K0los="#bbbbbb", K1="#1f77b4", K3="#d62728", E160="#2ca02c", E161="#ff7f0e", E161s="#9467bd")
H.KOL.update(KOL)
OUT = Path("logs/E16")


def sr_se(v):
    return float(np.mean(v)), (float(np.std(v, ddof=1) / np.sqrt(len(v))) if len(v) > 1 else 0.0)


def main(tag, wyj):
    jed = A.wczytaj(tag)
    an = json.loads((OUT / f"{tag}_analiza.json").read_text())
    s300 = lambda r: r["krzywa"]["300"]["sukces"]
    sw = an["swiaty"]
    kat = {"wszystkie światy": sw, "poza zakresem": [z for z in sw if A.RODZAJE.get(z) == "poza_zakresem"], "nowe rodzaje": [z for z in sw if A.RODZAJE.get(z) == "nowy"]}
    h = ["<html><head><meta charset='utf-8'><title>E16 — raport</title><style>body{font-family:sans-serif;max-width:1000px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}td,th{border:1px solid #ccc;padding:3px 8px}table{border-collapse:collapse}</style></head><body>"]
    h.append(f"<h1>E16-0 i E16-1: czy sieć sama nauczyła się wybierać doświadczenia?</h1><p>Źródło: logs/E16/{tag}/ ({len(jed)} jednostek). Słupki błędów: 95% (1,96 × błąd standardowy po jednostkach). Werdykty wg prerejestracji: <b>{an['werdykty']}</b>.</p>")
    h.append("<h2>Sukces po 300 pchnięciach w światach testowych</h2><div class='r'>")
    for nm, ws in kat.items():
        d = {a: (*sr_se(A.wektor(jed, a, ws, s300)), KOL[a]) for a in A.ARMS}
        h.append(H.svg_slupki(d, f"{nm} (n={len(jed)} jednostek)", minv=0.3, maxv=0.9))
    h.append("</div><h2>Krzywe adaptacji (średnia po jednostkach i światach)</h2><div class='r'>")
    h.append(H.svg_krzywe({a: (np.array(an["krzywe"][a]), np.zeros(5), len(jed)) for a in A.ARMS}, "sukces w funkcji pchnięć w nowym świecie", w=620))
    h.append("</div><h2>Według świata: sukces po 300 pchnięciach</h2><div class='r'>")
    for z in sw:
        h.append(H.svg_slupki({a: (an["wg_swiata"][z][a]["s300"], 0, KOL[a]) for a in A.ARMS}, f"{z} ({A.RODZAJE.get(z)})", w=330, h=230, minv=0, maxv=1))
    h.append("</div><h2>Czy dalsza nauka pogarsza wynik? Uczące − zamrożone wagi (po 300 pchnięciach), model bazowy K0</h2><div class='r'>")
    zz = {z: (an["uczenie_minus_zamrozone"][f"K0|{z}"]["srednia"], (an["uczenie_minus_zamrozone"][f"K0|{z}"]["przedzial95"][1] - an["uczenie_minus_zamrozone"][f"K0|{z}"]["przedzial95"][0]) / 3.92, "#7a7a7a") for z in sw}
    h.append(H.svg_slupki(zz, "K0: uczące minus zamrożone (ujemne = nauka pogarsza)", w=620))
    k = an["koszt_i_trening"]
    if k:
        h.append("</div><h2>Trening E16-1 i strojenie E16-0: diagnostyka</h2><div class='r'>")
        for b, v in k.items():
            r2 = v["wariant_etykiety"]["r2_ridge"]
            h.append(H.svg_slupki({w: (x, 0, "#ff7f0e") for w, x in r2.items()}, f"{b}: R² regresji (CV po epizodach) dla wariantów etykiety", w=420, h=240))
            nr = [x["r2_walidacja"] for x in v["rundy"]] + [x["niespodzianka_r2"] for x in v["niespodzianka_r2"]]
            h.append(H.svg_slupki({**{f"runda {i}": (x, 0, "#ff7f0e") for i, x in enumerate(nr[:-1])}, "niespodzianka": (nr[-1], 0, "#9467bd")}, f"{b}: R² sieci wartości (walidacja epizodów)", w=420, h=240))
        h.append("</div><table><tr><th>klocek</th><th>E16-0 wybór (wagi, ε)</th><th>strojenie: pchnięcia / czas [s]</th><th>E16-1 trening: epizodów / pchnięć / czas [s]</th><th>wybrana runda</th></tr>")
        for b, v in k.items():
            h.append(f"<tr><td>{b}</td><td>{[round(x, 2) for x in v['wybor_E160']['w']]}, ε {v['wybor_E160']['eps']}</td><td>{v['E160_strojenie_pchniec']} / {v['E160_strojenie_czas_s']:.0f}</td><td>{v['E161_trening_epizodow']} / {v['E161_trening_pchniec']} / {v['E161_trening_czas_s']:.0f}</td><td>{v['wybor_rundy']['wybor']}</td></tr>")
        h.append("</table>")
    h.append("</body></html>")
    Path(wyj).write_text("".join(h))
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
