"""E15: raport wizualny HTML z RZECZYWISTYCH danych (logs/E15/<tag>/*.json), bez zewnętrznych bibliotek (SVG). Użycie: python scripts/E15_raport_html.py main to_human/RAPORT_PORANNY_E15_2026-12-14.html"""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path("logs/E15")
T = [0, 50, 100, 200, 300]
KOL = dict(K0="#7a7a7a", K1="#1f77b4", K3="#d62728", POM="#9467bd", Z0="#8c564b", D0="#e377c2", D="#17becf", Zplus="#2ca02c")


def wczytaj(tag):
    return {(d["body"], d["seed"]): d for d in (json.loads(p.read_text()) for p in sorted((OUT / tag).glob("*_s*.json")))}


def kr(jed, arm, reg="cel", rodzaj="N", ciala=None):
    """Średnia krzywa i błąd standardowy po jednostkach (średnia po zadaniach 0–2 w jednostce)."""
    per = []
    for (b, s), d in jed.items():
        if ciala and b not in ciala:
            continue
        w = [[d["skladowe"][f"{arm}|{reg}|{rodzaj}{j}"]["krzywa"][str(t)]["sukces"] for t in T] for j in range(3) if f"{arm}|{reg}|{rodzaj}{j}" in d["skladowe"]]
        if w:
            per.append(np.mean(w, 0))
    per = np.array(per)
    return (per.mean(0), per.std(0, ddof=1) / np.sqrt(len(per)) if len(per) > 1 else np.zeros(len(T)), len(per)) if len(per) else (None, None, 0)


def svg_krzywe(serie, tytul, w=470, h=300):
    ml, mb, mt, mr = 46, 38, 30, 12
    X = lambda t: ml + (w - ml - mr) * t / 300
    Y = lambda v: mt + (h - mt - mb) * (1 - v)
    s = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11"><text x="{w / 2}" y="16" text-anchor="middle" font-size="13" font-weight="bold">{tytul}</text>']
    for v in np.arange(0, 1.01, 0.2):
        s.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#ddd"/><text x="{ml - 5}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.1f}</text>')
    for t in T:
        s.append(f'<text x="{X(t):.1f}" y="{h - mb + 16}" text-anchor="middle">{t}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle">pchnięcia na nowym zadaniu</text><text transform="rotate(-90 12 {h / 2})" x="12" y="{h / 2}" text-anchor="middle">sukces na 50 celach</text>')
    for i, (nazwa, (m, se, n)) in enumerate(serie.items()):
        if m is None:
            continue
        c = KOL.get(nazwa.split(" ")[0], "#000")
        pts = " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in zip(T, m))
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="{pts}"/>')
        for t, v, e in zip(T, m, se):
            s.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{Y(min(1, v + 1.96 * e)):.1f}" y2="{Y(max(0, v - 1.96 * e)):.1f}" stroke="{c}" opacity="0.5"/><circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="3" fill="{c}"/>')
        s.append(f'<rect x="{ml + 8 + 78 * i}" y="{mt + 2}" width="10" height="10" fill="{c}"/><text x="{ml + 21 + 78 * i}" y="{mt + 11}">{nazwa} (n={n})</text>')
    return "".join(s) + "</svg>"


def svg_slupki(dane, tytul, w=470, h=260, minv=None, maxv=None):
    """dane: {nazwa: (wartość, błąd, kolor)}"""
    ml, mb, mt = 50, 56, 30
    v = [x[0] for x in dane.values() if x[0] is not None]
    lo, hi = (min(0, min(v)) if minv is None else minv), (max(v) * 1.2 + 1e-9 if maxv is None else maxv)
    Y = lambda x: mt + (h - mt - mb) * (1 - (x - lo) / (hi - lo))
    bw = (w - ml - 10) / max(1, len(dane))
    s = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11"><text x="{w / 2}" y="16" text-anchor="middle" font-size="13" font-weight="bold">{tytul}</text>']
    for k in range(6):
        g = lo + (hi - lo) * k / 5
        s.append(f'<line x1="{ml}" x2="{w - 10}" y1="{Y(g):.1f}" y2="{Y(g):.1f}" stroke="#ddd"/><text x="{ml - 5}" y="{Y(g) + 4:.1f}" text-anchor="end">{g:.2f}</text>')
    for i, (n, (val, e, c)) in enumerate(dane.items()):
        if val is None:
            continue
        x = ml + bw * i + bw * 0.15
        s.append(f'<rect x="{x:.1f}" y="{min(Y(val), Y(0)):.1f}" width="{bw * 0.7:.1f}" height="{abs(Y(val) - Y(0)):.1f}" fill="{c}"/>')
        if e:
            s.append(f'<line x1="{x + bw * 0.35:.1f}" x2="{x + bw * 0.35:.1f}" y1="{Y(val + 1.96 * e):.1f}" y2="{Y(val - 1.96 * e):.1f}" stroke="black"/>')
        s.append(f'<text x="{x + bw * 0.35:.1f}" y="{h - mb + 14}" text-anchor="middle">{n}</text>')
    return "".join(s) + "</svg>"


def svg_rozrzut(jed, w=520, h=330):
    """Punkty: (start, przyrost) dla każdej pary (jednostka, zadanie) ramion K0, K1, K3; proste regresji liniowej (wspólna dla trzech ramion)."""
    ml, mb, mt = 46, 38, 30
    pts = {a: [] for a in ("K0", "K1", "K3")}
    for d in jed.values():
        for a in pts:
            for j in range(3):
                r = d["skladowe"].get(f"{a}|cel|N{j}")
                if r:
                    c = np.array([r["krzywa"][str(t)]["sukces"] for t in T])
                    pts[a].append((c[0], np.trapezoid(c - c[0], T) / 300))
    X = lambda v: ml + (w - ml - 10) * v
    Y = lambda v: mt + (h - mt - mb) * (1 - (v + 0.3) / 0.8)
    s = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11"><text x="{w / 2}" y="16" text-anchor="middle" font-size="13" font-weight="bold">start a przyrost (każdy punkt = jednostka × zadanie)</text>']
    for v in np.arange(0, 1.01, 0.2):
        s.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{h - mb}" stroke="#eee"/><text x="{X(v):.1f}" y="{h - mb + 14}" text-anchor="middle">{v:.1f}</text>')
    for v in np.arange(-0.3, 0.51, 0.1):
        s.append(f'<line x1="{ml}" x2="{w - 10}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#eee"/><text x="{ml - 5}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.1f}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle">sukces w t = 0 (start)</text><text transform="rotate(-90 12 {h / 2})" x="12" y="{h / 2}" text-anchor="middle">pole przyrostu</text>')
    allp = np.array([q for v in pts.values() for q in v])
    for a, v in pts.items():
        for x, y in v:
            s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2.5" fill="{KOL[a]}" opacity="0.55"/>')
    if len(allp) > 3:
        b = np.polyfit(allp[:, 0], allp[:, 1], 1)
        s.append(f'<line x1="{X(0):.1f}" y1="{Y(b[1]):.1f}" x2="{X(1):.1f}" y2="{Y(b[0] + b[1]):.1f}" stroke="black" stroke-width="2"/><text x="{X(0.55):.1f}" y="{Y(b[0] * 0.55 + b[1]) - 8:.1f}">nachylenie {b[0]:+.2f}</text>')
    for i, a in enumerate(pts):
        s.append(f'<rect x="{ml + 8 + 50 * i}" y="{mt + 2}" width="10" height="10" fill="{KOL[a]}"/><text x="{ml + 21 + 50 * i}" y="{mt + 11}">{a}</text>')
    return "".join(s) + "</svg>"


def przyrosty(jed, arm, reg="cel", rodzaj="N", j=None, pole="przyrost"):
    v = []
    for d in jed.values():
        ks = [f"{arm}|{reg}|{rodzaj}{q}" for q in ([j] if j is not None else range(3)) if f"{arm}|{reg}|{rodzaj}{q}" in d["skladowe"]]
        w = []
        for k in ks:
            c = np.array([d["skladowe"][k]["krzywa"][str(t)]["sukces"] for t in T])
            w.append(np.trapezoid(c - c[0], T) / 300 if pole == "przyrost" else c[0])
        if w:
            v.append(np.mean(w))
    v = np.array(v)
    return (float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else 0.0) if len(v) else (None, 0)


def main(tag, wyjscie):
    jed = wczytaj(tag)
    kompl = {u: d for u, d in jed.items() if d.get("koniec")}
    an = json.loads((OUT / f"{tag}_analiza.json").read_text()) if (OUT / f"{tag}_analiza.json").exists() else {}
    arms = ("K0", "K1", "K3", "POM", "Z0")
    h = ["<html><head><meta charset='utf-8'><title>E15 — raport poranny</title><style>body{font-family:sans-serif;max-width:1000px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}td,th{border:1px solid #ccc;padding:3px 8px}table{border-collapse:collapse}</style></head><body>"]
    h.append(f"<h1>E15 — dzieciństwo w świecie pchania: wykresy z rzeczywistych danych</h1><p>Źródło: logs/E15/{tag}/ ({len(jed)} jednostek, w tym {len(kompl)} kompletnych). Słupki błędów: 95% (1,96 × błąd standardowy po jednostkach). Werdykt wg prerejestracji: <b>{an.get('werdykt', 'brak analizy')}</b>.</p>")
    h.append("<h2>Krzywe uczenia po zmianie świata (średnia po jednostkach i trzech zadaniach)</h2><div class='r'>")
    for ciala, nazwa in ((None, "oba klocki"), (("KW",), "klocek KW"), (("PR",), "klocek PR")):
        serie = {a: kr(jed, a, ciala=ciala) for a in arms}
        h.append(svg_krzywe(serie, f"zadania niezależne, {nazwa}"))
    h.append("</div><h2>Wiedza początkowa (t = 0) i szybkość uczenia (pole przyrostu ponad własny start)</h2><div class='r'>")
    h.append(svg_slupki({a: (*przyrosty(jed, a, pole="start"), KOL[a]) for a in arms}, "A. wiedza początkowa: sukces tuż po zmianie"))
    h.append(svg_slupki({a: (*przyrosty(jed, a), KOL[a]) for a in arms}, "B/D. szybkość: pole przyrostu w 300 pchnięciach"))
    h.append("</div><h2>Dlaczego miara „przyrost ponad własny start” myli: im niższy start, tym większy przyrost</h2><div class='r'>")
    h.append(svg_rozrzut(jed))
    h.append("</div><h2>Seria z przenoszeniem wag: przyrost na kolejnych zadaniach</h2><div class='r'>")
    for a_ in arms:
        pass
    ser = {}
    for a in arms:
        for lab, rod, j in (("z1", "N", 0), ("z2", "L", 1), ("z3", "L", 2)):
            ser[f"{a} {lab}"] = (*przyrosty(jed, a, rodzaj=rod, j=j), KOL[a])
    h.append(svg_slupki(ser, "I. przyrost w zadaniu 1, 2 i 3 serii (po 3 słupki na ramię)", w=900))
    h.append("</div><h2>Przeszczep strategii uczenia (T0–T4)</h2><div class='r'>")
    tr = {f"T{i}": (*przyrosty(jed, f"T{i}", reg="los" if i == 0 else "lp"), c) for i, c in enumerate(("#bbb", "#aec7e8", "#ffbb78", "#98df8a", "#ff9896"))}
    h.append(svg_slupki(tr, "pole przyrostu; T0 los, T1 świeża+K3 puste, T2 świeża+statystyki, T3 po dzieciństwie+puste, T4 po dzieciństwie+statystyki"))
    h.append(svg_slupki({k: (*przyrosty(jed, k, reg="los" if k == "T0" else "lp", pole="start"), v[2]) for k, v in tr.items()}, "wiedza początkowa przeszczepu"))
    h.append("</div><h2>Odniesienie: Z+ (od zera, pełny budżet na zadaniu)</h2>")
    zp = {}
    for t in (300, 1000, 2300):
        v = [d["skladowe"][f"Zplus|cel|N{j}"]["krzywa"][str(t)]["sukces"] for d in jed.values() for j in range(3) if f"Zplus|cel|N{j}" in d["skladowe"] and str(t) in d["skladowe"][f"Zplus|cel|N{j}"]["krzywa"]]
        if v:
            zp[f"Z+ t={t}"] = (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))) if len(v) > 1 else 0, KOL["Zplus"])
    h.append(svg_slupki(zp, "sukces Z+ po 300, 1000 i 2300 pchnięciach na zadaniu"))
    dod = json.loads((OUT / f"{tag}_dodatkowe.json").read_text()) if (OUT / f"{tag}_dodatkowe.json").exists() else {}
    if dod:
        h.append("<h2>Wiedza początkowa i wynik końcowy według rodzaju zmiany (zadania niezależne)</h2><div class='r'>")
        zm = list(dod["wg_zmiany"])
        for pole, nazwa in (("start", "sukces tuż po zmianie (t=0)"), ("koniec", "sukces po 300 pchnięciach")):
            dane = {f"{z[:6]} {a}": (dod["wg_zmiany"][z][a][pole], 0, KOL[a]) for z in zm for a in ("K0", "K1", "K3", "Z0")}
            h.append(svg_slupki(dane, nazwa + " — po 4 słupki (K0, K1, K3, Z0) na zmianę: " + ", ".join(zm), w=900, h=280))
        zp2 = {f"Z+ {z}": (v, 0, KOL["Zplus"]) for z, v in dod["Zplus_wg_zmiany_2300"].items()}
        h.append(svg_slupki(zp2, "Z+ (od zera, 2300 pchnięć) według zmiany: stół 0,05 — od zera się nie da"))
        F = dod["E15-F_obrot"]
        h.append(svg_slupki({a: (F[a]["srednia"], (F[a]["przedzial95"][1] - F[a]["przedzial95"][0]) / 3.92, KOL[a]) for a in ("K0", "K1", "K3", "POM", "Z0")}, "E15-F: obrót w miejscu (cel jakościowo inny), sukces"))
        if "E15-B_dlugosc" in dod:
            B = dod["E15-B_dlugosc"]
            h.append(svg_slupki({k: (v["koniec_rowny_budzet"]["srednia"], 0, "#1f77b4") for k, v in B.items()}, f"E15-B: wynik końcowy przy równym łącznym budżecie (n={list(B.values())[0]['n']} jednostek)"))
            h.append(svg_slupki({k: (v["start"]["srednia"], 0, "#ff7f0e") for k, v in B.items()}, "E15-B: wiedza początkowa po dzieciństwie o długości c"))
        if "E15-C_roznorodnosc" in dod:
            C = dod["E15-C_roznorodnosc"]
            h.append(svg_slupki({k: (v["start"]["srednia"], 0, "#9467bd") for k, v in C.items()}, "E15-C: wiedza początkowa po różnych dzieciństwach"))
        h.append("</div>")
    if an:
        h.append("<h2>Tabela z analizy</h2><table><tr><th>ramię</th><th>start</th><th>pole</th><th>przyrost</th><th>koniec</th><th>zapominanie</th></tr>")
        for a, r in an["ramiona"].items():
            h.append(f"<tr><td>{a}</td>" + "".join(f"<td>{r[k]:.3f}</td>" for k in ("start", "pole", "przyrost", "koniec", "zapominanie")) + "</tr>")
        h.append("</table>")
    h.append("</body></html>")
    Path(wyjscie).write_text("".join(h))
    print("zapisano", wyjscie)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
