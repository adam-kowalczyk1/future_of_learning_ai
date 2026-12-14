"""E17-0: raport wizualny z logs/E17/analiza_*.json. python scripts/E17_raport_html.py to_human/RAPORT_E17_0.html"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_raport_html as H  # noqa: E402

OUT = Path("logs/E17")
T5 = ["0", "50", "100", "200", "300"]
SW = ["klocek", "t_naped", "t_rozmiar", "t_srodek", "t_stol", "t_tarcie"]
KOL = ["#1f77b4", "#d62728", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b"]


def linie(serie, tytul, ylab, ymin, ymax, xs, w=470, h=290, xlab="pchnięcia po zmianie"):
    ml, mb, mt, mr = 50, 40, 30, 12
    X = lambda i: ml + (w - ml - mr) * (i / (len(xs) - 1))
    Y = lambda v: mt + (h - mt - mb) * (1 - (v - ymin) / (ymax - ymin))
    s = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11"><text x="{w / 2}" y="16" text-anchor="middle" font-size="13" font-weight="bold">{tytul}</text>']
    for k in range(6):
        v = ymin + (ymax - ymin) * k / 5
        s.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#ddd"/><text x="{ml - 5}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.2f}</text>')
    if ymin < 0 < ymax:
        s.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#444"/>')
    for i, x in enumerate(xs):
        s.append(f'<text x="{X(i):.1f}" y="{h - mb + 16}" text-anchor="middle">{x}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle">{xlab}</text><text transform="rotate(-90 12 {h / 2})" x="12" y="{h / 2}" text-anchor="middle">{ylab}</text>')
    for j, (nm, (m, lo, hi)) in enumerate(serie.items()):
        c = KOL[j % len(KOL)]
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="' + " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(m)) + '"/>')
        for i, (v, a, b) in enumerate(zip(m, lo, hi)):
            s.append(f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{Y(min(ymax, b)):.1f}" y2="{Y(max(ymin, a)):.1f}" stroke="{c}" opacity="0.5"/><circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="3" fill="{c}"/>')
        s.append(f'<rect x="{ml + 6 + 105 * j}" y="{mt + 2}" width="9" height="9" fill="{c}"/><text x="{ml + 18 + 105 * j}" y="{mt + 11}">{nm}</text>')
    return "".join(s) + "</svg>"


def main(wyj):
    h = ["<html><head><meta charset='utf-8'><title>E17-0 — raport</title><style>body{font-family:sans-serif;max-width:1050px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}td,th{border:1px solid #ccc;padding:3px 8px}table{border-collapse:collapse}</style></head><body><h1>E17-0: dlaczego uczenie po zmianie świata pomaga albo szkodzi</h1><p>Źródło: logs/E17/. Przedziały 95% bootstrap po jednostkach (światy E16 = diagnostyka, nie werdykty).</p>"]
    f = OUT / "analiza_x1.json"
    if f.exists():
        a = json.loads(f.read_text())["swiaty"]
        h.append("<h2>X1. Uczenie minus zamrożone wagi (sukces w nowym świecie)</h2><div class='r'>")
        h.append(linie({z: ([a[z]["delta_nowy"][t][0] for t in T5], [a[z]["delta_nowy"][t][1][0] for t in T5], [a[z]["delta_nowy"][t][1][1] for t in T5]) for z in SW if z in a and a[z].get("n")}, "uczenie − zamrożone, nowy świat", "Δ sukcesu", -0.45, 0.35, T5, w=1000, h=340))
        h.append("</div><h2>X1. Błąd przewidywania po 300 pchnięciach względem t = 0 (ujemny = lepiej)</h2><div class='r'>")
        for k, nm in (("nowy", "sonda własna, nowy świat"), ("zad", "sonda zadaniowa, nowy świat"), ("stary", "sonda starego świata")):
            h.append(H.svg_slupki({z.replace("t_", ""): (a[z]["blad_wzgl"][k]["300"][0], (a[z]["blad_wzgl"][k]["300"][1][1] - a[z]["blad_wzgl"][k]["300"][1][0]) / 3.92, "#1f77b4") for z in SW if z in a and a[z].get("n")}, nm, w=330, h=250, minv=-0.8, maxv=(3.0 if k == "stary" else 1.2)))
        h.append("</div><table><tr><th>świat</th><th>Δ300 nowy</th><th>Δ300 stary</th><th>zmiana starego świata (uczenie)</th><th>flagi N/S/P/U↓</th></tr>")
        for z in SW:
            if z in a and a[z].get("n"):
                v = a[z]
                h.append(f"<tr><td>{z}</td><td>{v['delta_nowy']['300'][0]:+.3f} [{v['delta_nowy']['300'][1][0]:+.3f}; {v['delta_nowy']['300'][1][1]:+.3f}]</td><td>{v['delta_stary']['300'][0]:+.3f}</td><td>{v['stary_zmiana_uczenie'][0]:+.3f}</td><td>{v['flagi']}</td></tr>")
        h.append("</table>")
    f = OUT / "analiza_x3.json"
    if f.exists() and f.stat().st_size > 5:
        a = json.loads(f.read_text())
        if a:
            k = a["komorki"]
            h.append(f"<h2>X3. Tempo × liczba kroków (12 jednostek)</h2><p>Kandydaci zgodni z regułą z prerejestracji: <b>{a['kandydaci']}</b>; wybór: <b>{a['wybor']}</b></p><div class='r'>")
            h.append(H.svg_slupki({c: (v["delta"]["t_stol"][0], (v["delta"]["t_stol"][1][1] - v["delta"]["t_stol"][1][0]) / 3.92, "#d62728") for c, v in k.items()}, "stół: uczenie − zamrożone", w=520, h=290, minv=-0.4, maxv=0.15))
            h.append(H.svg_slupki({c: (v["korzysci"][0], (v["korzysci"][1][1] - v["korzysci"][1][0]) / 3.92, "#2ca02c") for c, v in k.items()}, "korzyści (klocek, napęd, rozmiar): średnia Δ", w=520, h=290, minv=-0.05, maxv=0.25))
            h.append("</div>")
    f = OUT / "analiza_x4.json"
    if f.exists() and f.stat().st_size > 5:
        a = json.loads(f.read_text())["swiaty"]
        h.append("<h2>X4. Wykrywanie zmiany z własnych błędów: AUC (zmieniony vs stary) w funkcji liczby pchnięć</h2><div class='r'>")
        for st in ("S1", "S2"):
            h.append(linie({z: ([a[z][str(n)][st][0] for n in (5, 10, 20, 40, 60) if str(n) in a[z]], [a[z][str(n)][st][1][0] for n in (5, 10, 20, 40, 60) if str(n) in a[z]], [a[z][str(n)][st][1][1] for n in (5, 10, 20, 40, 60) if str(n) in a[z]]) for z in SW if z in a}, f"AUC statystyki {st}", "AUC", 0.3, 1.0, [5, 10, 20, 40, 60], w=520, h=300, xlab="liczba pchnięć w strumieniu"))
        h.append("</div><p>Wykrywalne w ≤ 20 pchnięciach (AUC ≥ 0,8, dolna granica ≥ 0,7): " + ", ".join(f"{z}: {a[z].get('wykrywalna_20')}" for z in SW if z in a) + "</p>")
    f = OUT / "analiza_zasoby.json"
    if f.exists():
        a = json.loads(f.read_text())
        h.append("<h2>Zasoby</h2><pre>" + json.dumps(a, indent=1, ensure_ascii=False) + "</pre>")
    h.append("</body></html>")
    Path(wyj).write_text("".join(h))
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1])
