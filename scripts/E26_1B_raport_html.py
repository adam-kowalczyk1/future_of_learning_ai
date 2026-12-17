"""Raport HTML E26.1B: tory z logs/E26/1B/tory.json. → to_human/RAPORT_E26_1B.html"""
import json
from pathlib import Path

import numpy as np

T = json.loads(Path("logs/E26/1B/tory.json").read_text()); A = json.loads(Path("logs/E26/1B/analiza.json").read_text())["bledy"]["podniesienie udane"]; nr = T.pop("nr"); T = {k: np.array(v) for k, v in T.items()}
KOL = {"prawda": ("#111", "#eee", "prawda"), "B0": ("#eb6834", "#d95926", "reguła z wpisanym chwytem"), "M0": ("#2a78d6", "#3987e5", "M0 dotychczasowy"), "M2": ("#1baf7a", "#199e70", "M2 składa dotyki")}
X = lambda t: 34 + t / 106 * 250; Y = lambda h: 120 - max(-15, min(110, h)) * 0.9


def wykres(i):
    s = "".join(f"<line x1='34' x2='284' y1='{Y(h):.1f}' y2='{Y(h):.1f}' class='s'/><text x='30' y='{Y(h) + 4:.1f}' text-anchor='end'>{h}</text>" for h in (0, 50, 100)) + "".join(f"<text x='{X(20 * q):.0f}' y='150' text-anchor='middle'>{q} s</text>" for q in (0, 1, 2, 3, 4, 5))
    for k in ("B0", "M0", "M2", "prawda"):
        h = 1e3 * T[k][i][..., 2].min(-1) if T[k].ndim == 4 else 1e3 * T[k][i].reshape(107, -1, 3)[..., 2].min(-1); s += f"<polyline class='{k}' points='{' '.join(f'{X(t):.1f},{Y(v):.1f}' for t, v in enumerate(h))}'><title>{KOL[k][2]}: na końcu {h[-1]:.0f} mm</title></polyline>"
    return f"<figure><figcaption>{'Udane podniesienie' if i < 6 else 'Nieudane podniesienie'} (ruch {nr[i]})</figcaption><svg viewBox='0 0 292 156' role='img' aria-label='Wysokość spodu przedmiotu w czasie'>{s}</svg></figure>"


N = ["M0", "M1", "M2", "M2 miesza", "M0 duży", "B0", "B0 bez chwytu", "nic"]; pl = lambda v: f"{v:.1f}".replace(".", ",")
slup = "".join(f"<tr><th scope='row'>{n}</th><td><div class='b' style='width:{A[n]['koniec'][0]:.1f}%'></div></td><td class='l'>{pl(A[n]['koniec'][0])} [{pl(A[n]['koniec'][1])}; {pl(A[n]['koniec'][2])}]</td></tr>" for n in N)
css = "".join(f".{k}{{stroke:{a}}}" for k, (a, b, _) in KOL.items()); ciem = "".join(f".{k}{{stroke:{b}}}" for k, (a, b, _) in KOL.items())
H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E26.1B: tory podnoszenia</title><style>
:root{{color-scheme:light dark;--t:#1c1c1a;--m:#62625d;--s:#e3e2dc;--p:#fcfcfb}}body{{font:16px/1.55 system-ui,sans-serif;color:var(--t);background:var(--p);max-width:960px;margin:0 auto;padding:24px 16px}}h1{{font-size:1.6rem;line-height:1.25}}h2{{font-size:1.15rem;margin-top:2rem}}
.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}}figure{{margin:0}}figcaption{{font-size:.9rem}}svg{{width:100%;height:auto}}svg text{{font-size:10px;fill:var(--m)}}.s{{stroke:var(--s)}}polyline{{fill:none;stroke-width:2}}{css}.prawda{{stroke-width:3;stroke-dasharray:5 4}}
.leg{{display:flex;flex-wrap:wrap;gap:6px 18px;margin:10px 0}}.leg svg{{width:26px;height:10px;vertical-align:middle;margin-right:6px}}table{{border-collapse:collapse;width:100%}}th{{text-align:left;font-weight:500;white-space:nowrap;padding:4px 10px 4px 0}}td{{padding:4px 0;width:60%}}.l{{width:auto;white-space:nowrap;padding-left:10px}}.b{{height:14px;border-radius:0 4px 4px 0;background:#2a78d6}}
@media(prefers-color-scheme:dark){{:root{{--t:#ecebe6;--m:#a3a29b;--s:#34332f;--p:#1a1a19}}{ciem}}}</style></head><body>
<h1>Żaden uczony model nie przewidział uniesienia</h1><p>E26.1B, jeden robot roboczy, tylko symulacja. Wysokość spodu przedmiotu w milimetrach. Chwytak rusza w górę po 4. sekundzie. Pełny opis i werdykt: <a href="RAPORT_E26_1B.md">RAPORT_E26_1B.md</a>.</p>
<div class="leg">{''.join(f"<span><svg viewBox='0 0 26 10'><polyline class='{k}' points='0,5 26,5'/></svg>{v[2]}</span>" for k, v in KOL.items())}</div><div class="g">{''.join(wykres(i) for i in range(9))}</div>
<p>To pierwsze sześć udanych i pierwsze trzy nieudane ruchy z egzaminu, bez wybierania.</p>
<h2>Błąd na końcu 294 udanych podniesień, mm [przedział 95%]</h2><table>{slup}</table><p>„B0” ma chwyt wpisany przez nas. Bez tej wiedzy („B0 bez chwytu”) nie jest lepsza niż założenie, że nic się nie rusza.</p></body></html>"""
Path("to_human/RAPORT_E26_1B.html").write_text(H); print(len(H) // 1024, "KB")
