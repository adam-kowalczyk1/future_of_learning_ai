"""E17-1: raport wizualny z logs/E17/analiza_e171.json. python scripts/E17_1_raport_html.py to_human/RAPORT_E17_1.html"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_raport_html as H  # noqa: E402
from E17_raport_html import linie  # noqa: E402

T9 = ["0", "1", "5", "10", "25", "50", "100", "200", "300"]
W = ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
NAZ = {"e171_stol14": "stół 14°", "e171_stol7": "stół 7°", "e171_naped07": "napęd 0,7", "e171_tarcie3": "tarcie ×3", "e171_rozmiar07": "rozmiar 0,7", "klocek": "inny klocek"}
KOL = {"std": "#d62728", "kand": "#1f77b4", "osma": "#9467bd"}


def punkty(serie, tytul, xl, yl, ymin, ymax, w=520, h=300):
    """serie: {nazwa: [(x, y), ...]} — oś x liczbowa."""
    ml, mb, mt, mr = 50, 40, 30, 12
    xs = [p[0] for v in serie.values() for p in v]
    x0, x1 = 0, max(xs) * 1.05
    X = lambda v: ml + (w - ml - mr) * (v - x0) / (x1 - x0)
    Y = lambda v: mt + (h - mt - mb) * (1 - (v - ymin) / (ymax - ymin))
    s = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="11"><text x="{w / 2}" y="16" text-anchor="middle" font-size="13" font-weight="bold">{tytul}</text>']
    for k in range(6):
        v = ymin + (ymax - ymin) * k / 5
        s.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="#ddd"/><text x="{ml - 5}" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.2f}</text>')
    s.append(f'<line x1="{ml}" x2="{w - mr}" y1="{Y(0):.1f}" y2="{Y(0):.1f}" stroke="#444"/>')
    for k in range(5):
        v = x1 * k / 4
        s.append(f'<text x="{X(v):.1f}" y="{h - mb + 16}" text-anchor="middle">{v:.0f}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle">{xl}</text><text transform="rotate(-90 12 {h / 2})" x="12" y="{h / 2}" text-anchor="middle">{yl}</text>')
    for j, (nm, pts) in enumerate(serie.items()):
        c = list(KOL.values())[j % 3]
        s.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="' + " ".join(f"{X(a):.1f},{Y(b):.1f}" for a, b in pts) + '"/>' + "".join(f'<circle cx="{X(a):.1f}" cy="{Y(b):.1f}" r="3" fill="{c}"/>' for a, b in pts))
        s.append(f'<rect x="{ml + 6 + 110 * j}" y="{mt + 2}" width="9" height="9" fill="{c}"/><text x="{ml + 18 + 110 * j}" y="{mt + 11}">{nm}</text>')
    return "".join(s) + "</svg>"


def main(wyj):
    a = json.loads(Path("logs/E17/analiza_e171.json").read_text())
    S = a["swiaty"]
    se = lambda x: (x[2] - x[1]) / 3.92
    h = ["<html><head><meta charset='utf-8'><title>E17-1 — raport</title><style>body{font-family:sans-serif;max-width:1050px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}td,th{border:1px solid #ccc;padding:3px 8px}table{border-collapse:collapse}</style></head><body>"]
    h.append(f"<h1>E17-1: potwierdzenie „tempo adaptacji ×¼”</h1><p>Werdykt wg prerejestracji (Iteracja 112): <b>{a['werdykt']}</b>; kryteria {a['C_spelnione']}. 24 jednostki (ziarna 20–31 × 2 klocki); przedziały 95% bootstrap po jednostkach; ×⅛ tylko eksploracyjnie (12 jednostek).</p><h2>Krzywe adaptacji: Δ = ramię − zamrożone (siatka 0, 1, 5, 10, 25, 50, 100, 200, 300 interakcji)</h2><div class='r'>")
    for w in W:
        ser = {arm: ([S[w][arm]["delta"][t][0] for t in T9], [S[w][arm]["delta"][t][1] for t in T9], [S[w][arm]["delta"][t][2] for t in T9]) for arm in ("std", "kand")}
        h.append(linie({"standard": ser["std"], "kandydat ×¼": ser["kand"]}, NAZ[w], "Δ sukcesu", -0.45, 0.4, T9, w=340, h=260))
    h.append("</div><h2>Δ po 300 interakcjach (uczenie − zamrożone) i stary świat</h2><div class='r'>")
    for nm, pole in (("nowy świat: Δ sukcesu po 300", lambda o, arm: o[arm]["delta"]["300"]), ("stary świat: Δ sukcesu po 300 (wobec zamrożonego)", lambda o, arm: o[arm]["stary_300"]), ("stary świat: względny wzrost błędu sondy po 300", lambda o, arm: o[arm]["blad_wzgl"]["stary"]["300"])):
        d = {}
        for w in W:
            for arm in ("std", "kand"):
                v = pole(S[w], arm)
                d[f"{NAZ[w].split()[-1]} {'std' if arm == 'std' else '×¼'}"] = (v[0], se(v), KOL[arm])
        h.append(H.svg_slupki(d, nm, w=1000 if False else 520, h=270, minv=(-0.5 if "Δ" in nm else -0.5), maxv=(0.35 if "Δ" in nm else 4.5)))
    h.append("</div><h2>Interakcje a aktualizacje: Δ w funkcji odległości wag od startu (stoły)</h2><div class='r'>")
    for w in ("e171_stol14", "e171_stol7", "klocek"):
        h.append(punkty({"standard": [(S[w]["std"]["dw"][t], S[w]["std"]["delta"][t][0]) for t in T9], "kandydat ×¼": [(S[w]["kand"]["dw"][t], S[w]["kand"]["delta"][t][0]) for t in T9]}, NAZ[w], "odległość wag od wag początkowych (L2)", "Δ sukcesu", -0.35, 0.3, w=340, h=260))
    h.append("</div><h2>Łańcuchy A→B (24 jednostki; 48 łańcuchów z A = stół na ramię)</h2><div class='r'>")
    for gn, nm in (("A_stol", "A = stół: start na B po A minus start z bazy"), ("B_stol", "B = stół: start na B")):
        v = a["lancuchy"][gn]
        h.append(H.svg_slupki({arm: (v[f"{arm}|start"][0], se(v[f"{arm}|start"][:3]) if v[f"{arm}|start"][3] > 1 else 0, KOL[arm]) for arm in ("std", "kand")}, nm, w=330, h=250, minv=-0.4, maxv=0.1))
    for gn, nm in (("A_stol", "A = stół: sukces na B po 300 minus zamrożone"), ("B_stol", "B = stół: sukces na B po 300 minus zamrożone")):
        v = a["lancuchy"][gn]
        h.append(H.svg_slupki({arm: (v[f"{arm}|koniec_minus_zam"][0], se(v[f"{arm}|koniec_minus_zam"][:3]) if v[f"{arm}|koniec_minus_zam"][3] > 1 else 0, KOL[arm]) for arm in ("std", "kand")}, nm, w=330, h=250, minv=-0.5, maxv=0.2))
    h.append("</div><h2>Ile interakcji potrzeba (kandydat ×¼ / standard)</h2><table><tr><th>świat</th><th>klasa (std)</th><th>Δ300 kand</th><th>1. punkt Δ ≥ 0,05</th><th>t½ kand [95%]</th><th>t₉₀ kand [95%]</th><th>t½ std</th><th>t₉₀ std</th></tr>")
    for w in W:
        o = S[w]
        h.append(f"<tr><td>{NAZ[w]}</td><td>{o['klasa']}</td><td>{o['kand']['delta']['300'][0]:+.3f}</td><td>{o['kand']['pierwszy_punkt_ge_005']}</td><td>{o['kand']['t_polowa']} {o['kand']['t_przedzial']['t_polowa']}</td><td>{o['kand']['t_90']} {o['kand']['t_przedzial']['t_90']}</td><td>{o['std']['t_polowa']}</td><td>{o['std']['t_90']}</td></tr>")
    h.append("</table><h2>Eksploracyjnie ×⅛ (12 jednostek)</h2><table><tr><th>świat</th><th>Δ300 ×⅛</th><th>Δ300 ×¼ (te same jednostki)</th></tr>")
    for w in W:
        if "osma" in S[w]:
            o = S[w]["osma"]
            h.append(f"<tr><td>{NAZ[w]}</td><td>{o['delta300'][0]:+.3f} [{o['delta300'][1]:+.3f}; {o['delta300'][2]:+.3f}]</td><td>{o['kand_delta300_te_same'][0]:+.3f} [{o['kand_delta300_te_same'][1]:+.3f}; {o['kand_delta300_te_same'][2]:+.3f}]</td></tr>")
    h.append("</table><h2>Zasoby</h2><pre>" + json.dumps(a["zasoby"], indent=1, ensure_ascii=False) + "</pre></body></html>")
    Path(wyj).write_text("".join(h))
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1])
