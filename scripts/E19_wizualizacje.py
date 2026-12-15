"""E19: prawdziwe przebiegi z symulacji (widok z góry) jako SVG z odtwarzaniem. Używane przez raport E19 i PODSUMOWANIE_NOCY.html.
  python scripts/E19_wizualizacje.py podglad wyj.html [--pilot] [seed]"""
import json
import sys
from pathlib import Path

import numpy as np

SK, X0, Y0, W, HH = 1300, -0.17, -0.10, 442, 250  # px na metr; lewy górny róg; rozmiar obrazka
ZN = {"obrot": "obrót w miejscu", "przejscie": "wąskie przejście", "przeszkoda": "omijanie przeszkody"}
KOL = {"ODK1000": "#047857", "ODK4000": "#065f46", "MIX1000": "#1d4ed8", "MIX200": "#93c5fd", "WIELOMIAN1000": "#7c3aed", "NIEUCZONY": "#6b7280", "HEUR": "#c2410c", "LOSOWY": "#9ca3af", "BOGATY": "#334155", "PRAWDA": "#111827"}
NAZ = {"ODK1000": "1000 własnych pchnięć, kontekst odkryty", "ODK4000": "4000 pchnięć, kontekst odkryty", "MIX1000": "1000 pchnięć, bez kontekstu", "MIX200": "200 pchnięć", "WIELOMIAN1000": "wielomian na tych samych 1000", "NIEUCZONY": "model niewytrenowany",
       "HEUR": "wzór fizyczny bez uczenia", "LOSOWY": "losowe pchnięcia", "BOGATY": "40 000 pchnięć, zna pochylenie", "PRAWDA": "prawdziwa dynamika (górna granica)", "ODK1000_H1": "1000 pchnięć, planuje 1 ruch", "HEUR_H1": "wzór, planuje 1 ruch"}
px = lambda x: round((x - X0) * SK, 1)
py = lambda y: round((Y0 - y) * SK, 1)


def klocek(st, styl):
    c, s, (a, b) = np.cos(st[2]), np.sin(st[2]), (0.03, 0.015)
    p = [(st[0] + u * c - v * s, st[1] + u * s + v * c) for u, v in ((a, b), (a, -b), (-a, -b), (-a, b))]
    return f'<polygon points="{" ".join(f"{px(x)},{py(y)}" for x, y in p)}" {styl}/>'


def tor_caly(t):
    """Klatki: poza klocka i numer pchnięcia."""
    return [(*p, i + 1) for i, r in enumerate(t["ruchy"]) for p in r["tor"]]


def scena(t, tytul, kolor, nr):
    c, w = t["cel"], t["wynik"]
    s = [f'<svg viewBox="0 0 {W} {HH + 46}" width="340" role="img" aria-label="{tytul}"><text x="0" y="15" class="t">{tytul}</text><g transform="translate(0,24)"><rect width="{W}" height="{HH}" fill="#f8fafc" stroke="#d1d5db"/>'
         f'<clipPath id="k{nr}"><rect width="{W}" height="{HH}"/></clipPath><g clip-path="url(#k{nr})">']
    for x0, x1, y0, y1 in c["zakazane"]:
        s.append(f'<rect x="{px(x0)}" y="{py(y1)}" width="{(x1 - x0) * SK:.1f}" height="{(y1 - y0) * SK:.1f}" fill="#fecaca" stroke="#dc2626"/>')
    if c["promien"]:
        s.append(f'<circle cx="{px(c["start"][0])}" cy="{py(c["start"][1])}" r="{c["promien"] * SK:.1f}" fill="none" stroke="#dc2626" stroke-dasharray="5 4"/>')
    if c["kat"] is not None:
        s.append(klocek([*c["poz"], c["kat"]], 'fill="none" stroke="#16a34a" stroke-width="2" stroke-dasharray="6 3"'))
    else:
        s.append(f'<circle cx="{px(c["poz"][0])}" cy="{py(c["poz"][1])}" r="{c["tol_mm"] / 1e3 * SK:.1f}" fill="#dcfce7" stroke="#16a34a"/>')
    s.append(klocek(c["start"], 'fill="none" stroke="#6b7280" stroke-width="1.5"'))
    K = tor_caly(t)
    if K:
        s.append('<polyline fill="none" stroke="' + kolor + '" stroke-width="1.5" opacity="0.8" points="' + " ".join(f"{px(k[0])},{py(k[1])}" for k in K) + '"/>')
    for r in t["ruchy"]:
        phi, sk, d = r["akcja"]
        x, y, th = r["przed"]
        u = np.array([np.cos(th + phi), np.sin(th + phi)])
        b = np.array([x, y]) + sk * np.array([-u[1], u[0]])
        p, q = b - 0.05 * u, b + (d - 0.03) * u
        s.append(f'<line class="strz" x1="{px(p[0])}" y1="{py(p[1])}" x2="{px(q[0])}" y2="{py(q[1])}" stroke="#f59e0b" stroke-width="2" opacity="0.35"/>')
    kon = K[-1] if K else (*c["start"], 0)
    s.append(klocek(kon, f'class="ruch" data-n="{nr}" fill="{kolor}" fill-opacity="0.55" stroke="{kolor}" stroke-width="2"') + "</g></g>")
    wy = "sukces" if w["sukces"] else "naruszenie strefy albo zepchnięcie" if w["naruszenie"] else "cel nieosiągnięty"
    s.append(f'<text x="0" y="{HH + 40}" class="m" fill="{"#15803d" if w["sukces"] else "#b91c1c"}">{wy}, pchnięć: {w["pchniec"]}</text></svg>')
    return "".join(s), [[round(v, 4) for v in k[:3]] for k in K[:: 1 if len(K) < 260 else 2]]


JS = """<script>
const SK=%d,X0=%f,Y0=%f,T=%s;
function wiel(p){const c=Math.cos(p[2]),s=Math.sin(p[2]);return [[.03,.015],[.03,-.015],[-.03,-.015],[-.03,.015]].map(([u,v])=>((p[0]+u*c-v*s-X0)*SK).toFixed(1)+','+((Y0-p[1]-u*s-v*c)*SK).toFixed(1)).join(' ')}
let t0=null,gra=false;
function klatka(t){if(!gra)return;if(t0===null)t0=t;const i=Math.floor((t-t0)/33);let konca=true;document.querySelectorAll('.ruch').forEach(e=>{const K=T[e.dataset.n];if(!K.length)return;if(i<K.length)konca=false;e.setAttribute('points',wiel(K[Math.min(i,K.length-1)]))});if(!konca)requestAnimationFrame(klatka);else{gra=false;document.getElementById('odtworz').textContent='Odtwórz ruch jeszcze raz'}}
document.getElementById('odtworz').onclick=()=>{t0=null;if(!gra){gra=true;requestAnimationFrame(klatka)}};
</script>"""


def galeria(seed=400, arms=("ODK1000", "HEUR", "NIEUCZONY"), pary=None, kat=Path("logs/E19")):
    """Przebiegi pierwszej konfiguracji danego ziarna (bez wybierania udanych). Zwraca HTML z przyciskiem odtwarzania."""
    t = json.loads((kat / "tory" / f"s{seed}.json").read_text())
    pary = pary or [(z, d) for z in ZN for d in (0, 14)]
    h, dane, n = ['<p><button id="odtworz" style="font:inherit;padding:6px 14px">Odtwórz ruch</button></p>'], [], 0
    for z, d in pary:
        h.append(f"<h3>{ZN[z][0].upper() + ZN[z][1:]}, stół {d}°</h3><div class='r'>")
        for a in arms:
            if f"{a}|{z}|{d}" in t:
                s, k = scena(t[f"{a}|{z}|{d}"], NAZ[a], KOL[a], n)
                h.append(s); dane.append(k); n += 1
        h.append("</div>")
    return "".join(h) + JS % (SK, X0, Y0, json.dumps(dane))


if __name__ == "__main__":
    pilot = "--pilot" in sys.argv
    h = "<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><style>body{font:15px system-ui;margin:20px}.r{display:flex;flex-wrap:wrap;gap:16px}.t{font-weight:600;font-size:13px}.m{font-size:12px}svg{font-family:system-ui}</style></head><body>"
    h += galeria(110 if pilot else 400, kat=Path("logs/E19/pilot") if pilot else Path("logs/E19"))
    Path(sys.argv[2]).write_text(h + "</body></html>")
