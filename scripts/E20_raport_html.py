"""E20: raport wizualny. python scripts/E20_raport_html.py to_human/RAPORT_E20.html [--pilot]"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E19_wizualizacje as V  # noqa: E402
from E17_3_raport_html import las  # noqa: E402
from E17_4_analiza import ci  # noqa: E402
from E19_raport_html import CSS, pl, prz, slupki  # noqa: E402

KAT = Path("logs/E20")
KOL = {"A": "#1d4ed8", "B": "#047857", "C": "#334155", "D": "#c2410c", "E": "#7c3aed", "F": "#9ca3af", "S": "#0891b2", "P": "#111827"}
NAZ = {"PRAWDA": "prawdziwa dynamika (górna granica)", "SPEC1000": "uczony od zera w tym świecie, 1000", "A1000": "bez zmiennej (A)", "B1000": "odkryta zmienna, 5 pchnięć (B)", "B1000 zero-shot": "odkryta zmienna, ignoruje obserwacje", "C1000": "najlepsza możliwa zmienna (C)", "D1000": "adaptacja wag (D)", "E1000": "prosta statystyka (E)", "F1000": "losowa zmienna (F)", "B1000 k0": "odkryta zmienna, bez diagnostyki"}
NAZ.update({k.replace("1000", "4000"): v for k, v in NAZ.items() if k[0] in "ABCDEF"})
ZAD = {"obrot": "obrót", "przejscie": "przejście", "przeszkoda": "przeszkoda"}


def linie(serie, xs, tytul, ymax, ymin=0.0, w=340, h=230, xl="", pasy=True, poziome=(), fmt=2):
    """Krzywe z pasem 95%; serie: (nazwa, kolor, [[śr, dół, góra]…] zgodnie z xs); poziome: (nazwa, kolor, wartość)."""
    X, Y = (lambda i: 44 + (w - 60) * i / max(len(xs) - 1, 1)), (lambda v: 26 + (h - 70) * (1 - (min(max(v, ymin), ymax) - ymin) / (ymax - ymin)))
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="14" class="t">{tytul}</text>']
    for q in np.linspace(ymin, ymax, 5):
        s.append(f'<line x1="44" x2="{w - 16}" y1="{Y(q):.1f}" y2="{Y(q):.1f}" class="siatka"/><text x="38" y="{Y(q) + 4:.1f}" text-anchor="end">{pl(q, fmt)}</text>')
    s += [f'<text x="{X(i):.1f}" y="{h - 28}" text-anchor="middle">{x}</text>' for i, x in enumerate(xs)] + [f'<text x="{w / 2}" y="{h - 10}" text-anchor="middle" class="m">{xl}</text>']
    for _, k, v in poziome:
        s.append(f'<line x1="44" x2="{w - 16}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{k}" stroke-width="1.6" stroke-dasharray="6 4"/>')
    for _, k, v in serie:
        if pasy:
            s.append(f'<polygon fill="{k}" opacity="0.13" points="' + " ".join([f"{X(i):.1f},{Y(a[2]):.1f}" for i, a in enumerate(v)] + [f"{X(i):.1f},{Y(a[1]):.1f}" for i, a in reversed(list(enumerate(v)))]) + '"/>')
        s.append(f'<polyline fill="none" stroke="{k}" stroke-width="2.2" points="' + " ".join(f"{X(i):.1f},{Y(a[0]):.1f}" for i, a in enumerate(v)) + '"/>' + "".join(f'<circle cx="{X(i):.1f}" cy="{Y(a[0]):.1f}" r="3" fill="{k}"/>' for i, a in enumerate(v)))
    return "".join(s) + "</svg>"


def legenda(p):
    return "<p class='m'>" + " &nbsp; ".join(f'<span style="display:inline-block;width:20px;border-top:3px {st} {k};vertical-align:middle"></span> {n}' for n, k, st in p) + "</p>"


def macierz(M, tytul):
    SW = list(M)
    kom = lambda v: f'<td style="text-align:center;background:hsl({120 * min(v[0] / 0.95, 1):.0f} 60% 88%)" title="{prz(v)}">{pl(v[0])}</td>'
    return f"<div><b>{tytul}</b><table><tr><th>świat</th>" + "".join(f"<th>{z}</th>" for z in ZAD.values()) + "</tr>" + "".join(f"<tr><td>{w}</td>" + "".join(kom(M[w][z]) for z in ZAD) + "</tr>" for w in SW) + "</table></div>"


def przewidywanie(kat):
    R = [json.loads(Path(f).read_text()) for f in sorted(glob.glob(str(kat / "przewidywanie" / "s*.json")))]
    if not R:
        return ""
    SW, KS, h = list(R[0]["blad"]), (0, 1, 2, 5, 10, 20), []
    v = lambda w, q: ci([r["blad"][w][q] for r in R])
    for b in (1000, 4000):
        h.append(f"<h3>Po {b} pchnięciach dzieciństwa</h3><div class='r'>")
        for w in SW:
            pz = [("A", KOL["A"], v(w, f"A{b}")[0]), ("C", KOL["C"], v(w, f"C{b}")[0]), ("S", KOL["S"], v(w, "SPEC1000")[0])]
            # k = 0: B z neutralną zmienną, D = niezmieniony model A, E = neutralna zmienna
            se = [("B", KOL["B"], [v(w, f"B{b}|{k}") for k in KS]), ("E", KOL["E"], [v(w, f"B{b}|0")] + [v(w, f"E{b}|{k}") for k in KS[1:]]), ("D", KOL["D"], [v(w, f"A{b}")] + [v(w, f"D{b}×1.0|{k}") for k in KS[1:]])]
            mx = max([q[2] for s in se for q in s[2]] + [p[2] for p in pz]) * 1.08
            h.append(linie(se, KS, w, mx, xl="pchnięcia diagnostyczne", poziome=pz, w=270, h=210))
        h.append("</div>")
    leg = legenda([("odkryta zmienna (B)", KOL["B"], "solid"), ("prosta statystyka (E)", KOL["E"], "solid"), ("adaptacja wag (D)", KOL["D"], "solid"), ("bez zmiennej (A)", KOL["A"], "dashed"), ("najlepsza możliwa zmienna (C)", KOL["C"], "dashed"), ("uczony w tym świecie", KOL["S"], "dashed")])
    return f"<h2>Błąd przewidywania a liczba pchnięć diagnostycznych</h2><p>Niżej znaczy lepiej. 200 odłożonych pchnięć na świat, {len(R)} ziaren, 10 sesji diagnostycznych. Osie pionowe różnią się między światami.</p>" + leg + "".join(h)


def galeria(kat, seed, swiaty, arms=("B1000", "A1000", "SPEC1000", "PRAWDA")):
    f = kat / "tory" / f"s{seed}.json"
    if not f.exists():
        return ""
    t, h, dane, n, kl = json.loads(f.read_text()), ['<p><button id="odtworz" style="font:inherit;padding:6px 14px">Odtwórz ruch</button></p>'], [], 0, V.klocek
    for w in swiaty:
        for z in ZAD:
            h.append(f"<h3>{w}: {V.ZN[z]}</h3><div class='r'>")
            for a in arms:
                q = t[f"{a}|{z}|{w}"]
                hx, hy = q["half"]
                def klocek(st, styl, a_=hx, b_=hy):
                    c, s = np.cos(st[2]), np.sin(st[2])
                    return f'<polygon points="{" ".join(f"{V.px(st[0] + u * c - v * s)},{V.py(st[1] + u * s + v * c)}" for u, v in ((a_, b_), (a_, -b_), (-a_, -b_), (-a_, b_)))}" {styl}/>'
                V.klocek = klocek  # obrys klocka tego świata
                s, K = V.scena(q, NAZ[a], KOL[a[0]], n)
                h.append(s); dane.append(dict(k=K, h=[hx, hy])); n += 1
            h.append("</div>")
    V.klocek = kl
    js = V.JS.replace("function wiel(p){", "function wiel(p,h){").replace("[[.03,.015],[.03,-.015],[-.03,-.015],[-.03,.015]]", "[[h[0],h[1]],[h[0],-h[1]],[-h[0],-h[1]],[-h[0],h[1]]]").replace("const K=T[e.dataset.n];", "const K=T[e.dataset.n].k;").replace("wiel(K[Math.min(i,K.length-1)])", "wiel(K[Math.min(i,K.length-1)],T[e.dataset.n].h)")
    return "".join(h) + js % (V.SK, V.X0, V.Y0, json.dumps(dane))


def main(wyj, pilot=False):
    kat = KAT / "pilot2" if pilot else KAT
    a = json.loads((KAT / ("analiza_e20" + ("_pilot" if pilot else "") + ".json")).read_text())
    N, SW = a["nowe_swiaty"], list(a["macierz"]["A1000"])
    wst = KAT / "wstep.html"
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E20 — raport</title>" + CSS + "</head><body><h1>E20: nowe czynności w nieznanych światach</h1>" + (wst.read_text() if wst.exists() and not pilot else "")]
    s = lambda b: [(NAZ[x], a["prawda"]["nowe"] if x == "PRAWDA" else N[x], KOL[x[0]]) for x in ["PRAWDA", "SPEC1000"] + [f"{q}{b}" for q in "CBEDA"] + [f"B{b} zero-shot", f"F{b}"]]
    h.append("<h2>Sukces pierwszej próby w sześciu nieznanych światach</h2><p>Średnia z trzech czynności. Kreska: przedział 95% po ziarnach. Prawdziwa dynamika liczona na 12 ziarnach i 3 konfiguracjach.</p><div class='r'>" + slupki(s(1000), "1000 pchnięć dzieciństwa (miara główna)", L=260) + slupki(s(4000), "4000 pchnięć dzieciństwa (drugorzędna)", L=260) + "</div>")
    k1, k4 = a["kryteria"], a["kryteria_4000"]
    f = lambda k: [("brakiem zmiennej (A)", k["B_A"], KOL["A"]), ("adaptacją wag (D)", k["B_D"], KOL["D"]), ("losową zmienną (F)", k["B_F"], KOL["F"])]
    h.append(f"<h2>Testy zapisane przed biegiem</h2><p>Przewaga odkrytej zmiennej nad… Przedziały 98,3%. Próg wobec A: +0,05.</p><div class='r'>" + las(f(k1), f"1000 pchnięć: {k1['werdykt']}", -0.15, 0.25, 0, "lewo") + las(f(k4), f"4000 pchnięć (drugorzędny): {k4['werdykt']}", -0.15, 0.25, 0, "lewo") + "</div>")
    BUD = (200, 500, 1000, 4000)
    h.append("<h2>Czy więcej doświadczenia pomaga w nieznanych światach?</h2>" + legenda([("bez zmiennej (A)", KOL["A"], "solid"), ("odkryta zmienna (B)", KOL["B"], "solid")]) + "<div class='r'>" + "".join(linie([(q, KOL[q], [src(f"{q}{b}") for b in BUD]) for q in "AB"], BUD, t, 1.0, xl="pchnięcia w dzieciństwie", w=420, h=260) for t, src in (("Sześć nieznanych światów", lambda x: N[x]), ("Znany świat 14°", lambda x: a["po_swiatach"][x][SW[0]]))) + "</div>")
    h.append("<h2>Przewaga odkrytej zmiennej (B − A) w każdym świecie i czynności</h2><div class='r'>" + "".join(las([(w, a["B_A_po_swiatach"][str(b)][w], KOL["B"]) for w in SW] + [(ZAD[z], a["B_A_po_zadaniach"][str(b)][z], "#b45309") for z in ZAD], f"{b} pchnięć, przedziały 95%", -0.3, 0.3, 0, "lewo") for b in (1000, 4000)) + "</div>")
    h.append("<h2>Każdy świat i każda czynność osobno</h2><p>Sukces pierwszej próby. Na komórkę przypada 6 konfiguracji na ziarno. Przedział widać po najechaniu.</p><div class='r'>" + "".join(macierz(a["macierz"][x], NAZ[x] if x[0] == "S" else f"{NAZ[x]}, {x[1:5]}") for x in ("B1000", "A1000", "B4000", "A4000", "D1000", "E1000", "SPEC1000")) + "</div>")
    d = [("0", "B1000 k0"), ("1", "B1000 k1"), ("2", "B1000 k2"), ("5", "B1000")]
    h.append("<h2>Ile dają pchnięcia diagnostyczne?</h2><p>Sukces nowych czynności, 1000 pchnięć dzieciństwa. Robot i tak uczy się z pchnięć wykonywanych w zadaniu.</p><div class='r'>" + linie([("B", KOL["B"], [N[x] for _, x in d])], [x for x, _ in d], "Sukces a liczba pchnięć diagnostycznych", 1.0, xl="pchnięcia diagnostyczne", poziome=[("A", KOL["A"], N["A1000"][0]), ("z", "#6b7280", N["B1000 zero-shot"][0])], w=420, h=260) + las([(n, a["diagnostyka"][q], KOL["B"]) for n, q in (("1 wobec 0", "k1 − k0"), ("2 wobec 0", "k2 − k0"), ("5 wobec 0", "k5 − k0"), ("0, uczy się w zadaniu", "k0 − zero-shot"))], "Różnice (ostatnia: wobec ignorowania obserwacji)", -0.15, 0.15, 0, "lewo") + "</div>" + legenda([("odkryta zmienna", KOL["B"], "solid"), ("bez zmiennej (A)", KOL["A"], "dashed"), ("ignoruje obserwacje", "#6b7280", "dashed")]))
    h.append(przewidywanie(kat))
    o = a["jedna_zmienna"]
    h.append("<h2>Czy jedna zmienna wystarcza?</h2><p>Jaką część błędu, którą usuwa nauka od zera w danym świecie, usuwa samo ustawienie jednej zmiennej na najlepszą wartość. 1 znaczy: tyle samo. Próg zapisany przed biegiem: 0,7.</p>" + las([(w, v["odzysk"], KOL["C"]) for w, v in o.items()], "Odzyskana część błędu, przedziały 95%", -0.25, 1.75, 0.7, "lewo") + "<div class='tw'><table><tr><th>świat</th><th>odzysk</th><th>odczyt</th></tr>" + "".join(f"<tr><td>{w}</td><td>{prz(v['odzysk'])}</td><td>{v['odczyt']}</td></tr>" for w, v in o.items()) + "</table></div>")
    c = a["koszt"]
    h.append("<h2>Koszt osobno: dzieciństwo, diagnostyka, zadanie</h2><div class='tw'><table><tr><th>robot</th><th>dzieciństwo</th><th>pchnięcia diagnostyczne (z nieudanymi)</th><th>pchnięcia w zadaniu</th><th>naruszenie strefy</th></tr>" + "".join(f"<tr><td>{NAZ.get(x, x)}</td><td>{''.join(q for q in x.split()[0] if q.isdigit())}{' w tym świecie' if x[0] == 'S' else ''}</td><td>{c[x]['diag']:.0f} ({pl(c[x]['prob_diag'], 1)})</td><td>{pl(c[x]['pchniec_w_zadaniu'], 1)}</td><td>{pl(c[x]['naruszenie'])}</td></tr>" for x in ("A1000", "B1000 k0", "B1000", "D1000", "E1000", "A4000", "B4000", "SPEC1000")) + "</table></div>")
    g = galeria(kat, 120 if pilot else 430, ("nachylenie 7°", "nachylenie 16°", "kombinacja"))
    h.append("<h2>Prawdziwe przebiegi z symulacji</h2><p>Pierwsza konfiguracja pierwszego ziarna, bez wybierania udanych. Szary obrys: start. Zielony: cel. Czerwone: strefy zakazane. Pomarańczowe kreski: pchnięcia.</p>" + g if g else "")
    Path(wyj).write_text("".join(h) + "</body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
