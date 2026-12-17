"""Rysunki i krzywe do raportu FLOWER (z plików logs/FLOWER/glowny). → experiments/FLOWER/FLOWER_RYSUNKI.html"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kartka import Kartka, cel  # noqa: E402

K = Path(__file__).resolve().parents[2] / "logs/FLOWER/glowny"; M = {"F": ("--s1", "F: porażki → oczekiwana poprawa"), "B2": ("--s2", "B2: ciekawość, niezgoda modeli"), "Z": ("--s3", "Z: poprawianie najlepszej próby"), "G": ("--s4", "G: CMA-ES"), "A": ("--s0", "A: los")}
TRYB = {"W": "W: kredka w ręce", "S": "S: kredkę trzeba chwycić", "L": "L: jak S + listek", "H": "H: kredka trzy razy mniejsza"}


def krzywa(t, m):
    E = np.array([json.loads((K / f"{t}_{m}_{s}.json").read_text())["e"] for s in range(24)]); return np.minimum.accumulate(E, 1).mean(0)


def wykres(t):
    X = lambda i: 40 + i / 399 * 250; Y = lambda e: 162 - e * 150; s = "".join(f"<line x1='40' x2='290' y1='{Y(v)}' y2='{Y(v)}' class='s'/><text x='35' y='{Y(v) + 4}' text-anchor='end'>{str(v).replace('.', ',')}</text>" for v in (0, 0.5, 1)) + f"<line x1='40' x2='290' y1='{Y(0.1)}' y2='{Y(0.1)}' class='cel'/><text x='290' y='{Y(0.1) - 4}' text-anchor='end'>sukces</text>" + "".join(f"<text x='{X(i)}' y='182' text-anchor='middle'>{i}</text>" for i in (0, 100, 200, 300, 399))
    for m, (c, n) in M.items():
        k = krzywa(t, m); s += f"<polyline style='stroke:var({c})' points='{' '.join(f'{X(i):.1f},{Y(v):.1f}' for i, v in enumerate(k) if i % 3 == 0 or i == 399)}'><title>{n}: po 400 próbach {k[-1]:.2f}</title></polyline>"
    return f"<figure><figcaption>{TRYB[t]}</figcaption><svg viewBox='0 0 300 190' role='img' aria-label='Najlepszy błąd do danej próby, średnio z 24 światów, tryb {t}'>{s}</svg></figure>"


def rys(p, i, c=None):
    sc = lambda x, y: (60 + x * 50, 60 - y * 50); d = ""
    for k in range(len(i) - 1):
        if i[k] and i[k + 1]:
            (a, b), (e, f) = sc(*p[k]), sc(*p[k + 1]); d += f"M{a:.1f},{b:.1f}L{e:.1f},{f:.1f}"
    kr = f"<circle cx='{sc(*c)[0]:.1f}' cy='{sc(*c)[1]:.1f}' r='3' class='kr'/>" if c is not None else ""
    return f"<svg viewBox='0 0 120 120' class='k'><rect x='5' y='5' width='110' height='110' rx='4' class='pap'/>{kr}<path d='{d}' class='tusz'/></svg>"


def galeria(s):
    w = Kartka(s, "S"); r = np.random.default_rng([s, 1]); g, a = cel(w, r); z = w.wykonaj(a[None], r); W = [f"<div><b>Zamiar</b>{rys(z['p'][0], z['i'][0], w.kredka)}</div>"]
    for m in ("A", "B2", "Z", "F"):
        q = np.load(K / f"S_{m}_{s}.npz"); e = np.array(json.loads((K / f"S_{m}_{s}.json").read_text())["e"]); sl = q["i"].sum(1) > 0; j1 = int(np.argmax(sl)) if sl.any() else None; j = int(np.argmin(e))
        W.append(f"<div><b>{m}: najlepsza z 400</b>{rys(q['p'][j], q['i'][j], w.kredka)}<small>błąd {f'{e[j]:.2f}'.replace('.', ',')}" + (f"; pierwszy ślad w próbie {j1 + 1}" if j1 is not None else "; ani jednego śladu") + "</small></div>")
    return f"<h3>Świat {s}</h3><div class='gal'>{''.join(W)}</div>"


leg = "".join(f"<span><i style='background:var({c})'></i>{n}</span>" for c, n in M.values())
H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>FLOWER: rysunki i krzywe</title><style>
:root{{color-scheme:light;--t:#191919;--m:#666;--g:#e6e6e6;--p:#fff;--s0:#9c9c9c;--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600}}
@media(prefers-color-scheme:dark){{:root{{color-scheme:dark;--t:#efefef;--m:#9c9c9c;--g:#333;--p:#191919;--s0:#7a7a7a;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05}}}}
body{{font:16px/1.55 system-ui,sans-serif;color:var(--t);background:var(--p);max-width:1000px;margin:0 auto;padding:24px 16px}}h1{{font-size:1.5rem}}figure{{margin:0}}figcaption{{font-size:.9rem;font-weight:600}}svg text{{font-size:10px;fill:var(--m)}}.s{{stroke:var(--g)}}.cel{{stroke:var(--m);stroke-dasharray:3 3}}polyline{{fill:none;stroke-width:2}}
.g{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}}.leg{{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:.9rem;margin:8px 0 14px}}.leg i{{display:inline-block;width:14px;height:3px;margin-right:6px;vertical-align:middle}}
.gal{{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}}.gal b{{display:block;font-size:.85rem;font-weight:600}}.gal small{{color:var(--m);font-size:.8rem}}.k{{width:100%;height:auto}}.pap{{fill:none;stroke:var(--g)}}.tusz{{fill:none;stroke:var(--t);stroke-width:2.2;stroke-linecap:round}}.kr{{fill:var(--s2)}}
@media(max-width:600px){{.gal{{grid-template-columns:repeat(3,1fr)}}}}</style></head><body>
<h1>Czego uczy porażka: FLOWER</h1><p>Najlepszy dotąd błąd celu (0 = taki sam rysunek, 1 = pusta kartka), średnio z 24 światów. Linia przerywana: próg sukcesu 0,10.</p><div class="leg">{leg}</div><div class="g">{''.join(wykres(t) for t in "WSLH")}</div>
<h2>Przykładowe rysunki, tryb S</h2><p>Pomarańczowa kropka: gdzie leży kredka. Światy 0, 1 i 2 wzięte po kolei, bez wybierania.</p>{''.join(galeria(s) for s in (0, 1, 2))}</body></html>"""
(Path(__file__).resolve().parent / "FLOWER_RYSUNKI.html").write_text(H); print(len(H) // 1024, "KB")
