"""E17-4: raport wizualny (SVG, bez zależności). python scripts/E17_4_raport_html.py to_human/RAPORT_E17_4.html [--pilot]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_3_raport_html import las  # noqa: E402

KS = (0, 1, 2, 3, 5, 10, 20)
NAZ = {"MIX": "bez kontekstu", "ORACLE": "oracle (zna świat)", "EST": "estymator z reszt", "ENC": "uczony enkoder", "POM": "historia pomieszana", "BAYES": "filtr z etykietami", "ODKRYTY": "kontekst odkryty"}
KOL = {"MIX": "#6b7280", "ORACLE": "#111827", "EST": "#c2410c", "ENC": "#1d4ed8", "POM": "#a16207", "BAYES": "#7c3aed", "ODKRYTY": "#047857"}
pl = lambda v, n=2, z=False: (f"{v:+.{n}f}" if z else f"{v:.{n}f}").replace(".", ",").replace("-", "−")


def linie(serie, tytul, lo, hi, w=520, h=320, xs=KS, xlab="własne pchnięcia w nowym świecie", prog=(), f=pl):
    """serie: {nazwa ramienia: [[średnia, dół, góra], …]}; pasmo = przedział."""
    X, Y = lambda i: 52 + (w - 72) * i / (len(xs) - 1), lambda v: 34 + (h - 84) * (1 - (min(max(v, lo), hi) - lo) / (hi - lo))
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="16" class="t">{tytul}</text>']
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        s.append(f'<line x1="52" x2="{w - 20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="siatka"/><text x="46" y="{Y(v) + 4:.1f}" text-anchor="end">{f(v)}</text>')
    for v in (0, *prog):
        if lo < v < hi:
            s.append(f'<line x1="52" x2="{w - 20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="{"zero" if v == 0 else "prog"}"/>')
    for i, x in enumerate(xs):
        s.append(f'<text x="{X(i):.1f}" y="{h - 32}" text-anchor="middle">{x}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 12}" text-anchor="middle">{xlab}</text>')
    for a, v in serie.items():
        s.append(f'<polygon fill="{KOL[a]}" opacity="0.13" points="' + " ".join(f"{X(i):.1f},{Y(q[1]):.1f}" for i, q in enumerate(v)) + " " + " ".join(f"{X(i):.1f},{Y(v[i][2]):.1f}" for i in reversed(range(len(v)))) + '"/>')
        s.append(f'<polyline fill="none" stroke="{KOL[a]}" stroke-width="2.5" points="' + " ".join(f"{X(i):.1f},{Y(q[0]):.1f}" for i, q in enumerate(v)) + '"/>' + "".join(f'<circle cx="{X(i):.1f}" cy="{Y(q[0]):.1f}" r="3.5" fill="{KOL[a]}"/>' for i, q in enumerate(v)))
    return "".join(s) + "</svg>"


def legenda(arms):
    return "<p>" + " &nbsp; ".join(f"<b style='color:{KOL[a]}'>{NAZ[a]}</b>" for a in arms) + "</p>"


def odczyt_wykres(o, arm, widz, w=400, h=320):
    """Średni odczyt pochylenia z kontekstu wobec prawdziwego; puste kółka = pochylenia niewidziane w nauce."""
    lo, hi = -2, 20
    X, Y = lambda v: 46 + (w - 62) * (v - lo) / (hi - lo), lambda v: 34 + (h - 84) * (1 - (min(max(v, lo), hi) - lo) / (hi - lo))
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="odczyt pochylenia, {NAZ[arm]}"><text x="0" y="16" class="t">{NAZ[arm]}</text>']
    for v in (0, 5, 10, 15, 20):
        s.append(f'<line x1="{X(lo):.1f}" x2="{X(hi):.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="siatka"/><text x="40" y="{Y(v) + 4:.1f}" text-anchor="end">{v}°</text><text x="{X(v):.1f}" y="{h - 32}" text-anchor="middle">{v}°</text>')
    s.append(f'<line x1="{X(0):.1f}" y1="{Y(0):.1f}" x2="{X(16):.1f}" y2="{Y(16):.1f}" class="prog"/><text x="{w / 2}" y="{h - 12}" text-anchor="middle">prawdziwe pochylenie</text>')
    for d, v in o.items():
        g = int(d)
        s.append(f'<line x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{Y(v[1]):.1f}" y2="{Y(v[2]):.1f}" stroke="{KOL[arm]}" stroke-width="2"/><circle cx="{X(g):.1f}" cy="{Y(v[0]):.1f}" r="5" fill="{KOL[arm] if d in widz else "#fff"}" stroke="{KOL[arm]}" stroke-width="2"/>')
    return "".join(s) + "</svg>"


def ewolucja(o, w=1060, h=330):
    """Odkryta zmienna pchnięcie po pchnięciu; świat zmienia się co 20 pchnięć bez zapowiedzi."""
    n = len(o["srednia"])
    X, Y = lambda t: 52 + (w - 72) * t / (n - 1), lambda v: 40 + (h - 90) * (1 - (v + 1) / 2)
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="ewolucja odkrytej zmiennej"><text x="0" y="16" class="t">Odkryta zmienna w czasie (średnia 24 ziaren, pasmo 95%; cienkie linie: cztery pojedyncze przebiegi)</text>']
    for i, d in enumerate(o["ciag"]):
        s.append(f'<rect x="{X(20 * i):.1f}" y="40" width="{X(20 * (i + 1)) - X(20 * i):.1f}" height="{h - 90}" fill="{["#f8fafc", "#fef3c7", "#e0f2fe", "#f8fafc"][i]}"/><text x="{X(20 * i + 10):.0f}" y="34" text-anchor="middle">stół {d}°{" (niewidziany)" if d == 7 else ""}</text>')
    for v in (-1, -0.5, 0, 0.5, 1):
        s.append(f'<line x1="52" x2="{w - 20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="siatka"/><text x="46" y="{Y(v) + 4:.1f}" text-anchor="end">{pl(v, 1)}</text>')
    for t in range(0, n, 10):
        s.append(f'<text x="{X(t):.0f}" y="{h - 32}" text-anchor="middle">{t}</text>')
    s.append(f'<text x="{w / 2}" y="{h - 12}" text-anchor="middle">kolejne pchnięcia</text>')
    for p in o["przyklady"]:
        s.append('<polyline fill="none" stroke="#6ee7b7" stroke-width="1" points="' + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in enumerate(p)) + '"/>')
    s.append('<polygon fill="#047857" opacity="0.2" points="' + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in enumerate(o["dol"])) + " " + " ".join(f"{X(t):.1f},{Y(o['gora'][t]):.1f}" for t in reversed(range(n))) + '"/>')
    return "".join(s) + '<polyline fill="none" stroke="#047857" stroke-width="3" points="' + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in enumerate(o["srednia"])) + '"/></svg>'


def dodatki():
    """Sekcje z analiz eksploracyjnych, jeśli istnieją."""
    L, h = lambda n: (json.loads(Path(n).read_text()) if Path(n).exists() else None), []
    e, f, w, ob, r = L("logs/E17/ewolucja_e174.json"), L("logs/E17/analiza_e174_falsyfikacja.json"), L("logs/E17/analiza_e174_wyjasnienie.json"), L("logs/E17/analiza_e174_obiekt.json"), L("logs/E17/analiza_e171r.json")
    pr = lambda v: f"{100 * v:+.0f}%"
    if e:
        h.append("<h2>Jak robot zmienia zdanie o świecie</h2>" + ewolucja(e))
    if w:
        q = w["swiaty"]
        h.append("<h2>Nachylenie czy dryf? (eksploracyjnie)</h2><p>Odkryta zmienna po 20 pchnięciach. Gdyby opisywała kąt, punkty w jednym kolorze miałyby tę samą wartość.</p><div class='r'>")
        h.append(las([(f"{d}°, tarcie {m.replace('.', ',')}", q[f"{d}|{m}"]["c20"], {"0": "#6b7280", "7": "#0284c7", "14": "#b45309"}[d]) for d in ("0", "7", "14") for m in ("0.27", "0.3", "0.4", "0.6")], "Wartość zmiennej: kąt × tarcie", -1, 1, -1, "lewo"))
        h.append(las([(n, q[k]["c_wobec_MIX"], "#047857") for k, n in (("14|0.27", "14°, śliski"), ("14|0.3", "14°, znany"), ("14|0.6", "14°, szorstki"), ("masa x2 |14", "14°, masa ×2"), ("naped 0,7 |0", "krótszy napęd"), ("-14", "−14°"), ("bok 14", "14° w bok"))], "Zmiana błędu po użyciu zmiennej", -0.6, 0.6, 0, "prawo", True) + "</div>")
    if f:
        N = {"MIX": "bez kontekstu", "ORACLE": "zna świat", "pomieszany": "kontekst losowy", "podmieniony": "kontekst drugiego świata", "usuniety": "kontekst usunięty", "prosta": "prosta statystyka reszt", "dryf": "goły dryf bez modelu"}
        h.append("<h2>Próby obalenia (eksploracyjnie)</h2><div class='r'>" + las([(N[k], v, KOL["ODKRYTY"] if k in ("prosta", "dryf") else "#b91c1c") for k, v in f["blad_wobec_wlasciwego"].items()], "Błąd wobec właściwego kontekstu odkrytego", -0.5, 3, -0.5, "lewo", True))
        h.append(las([(N[k], v, "#1d4ed8") for k, v in f["koszt_minus_wlasciwy"].items()], "Koszt po jednym ruchu: różnica [mm + °]", -4, 14, -4, "lewo") + "</div>")
    if ob:
        O_ = {"prostokat_z_nauki": "prostokąt z dzieciństwa", "szorstki_ciezszy": "cięższy i szorstki", "mniejszy": "mniejszy", "sliski": "śliski", "kwadrat": "kwadrat"}
        h.append("<h2>Inny przedmiot, bez douczania (eksploracyjnie)</h2><div class='r'>" + las([(f"{O_[k]}, {d}°", v["po_swiatach_k5"][d]["ODKRYTY"], {"0": "#6b7280", "14": "#b45309"}[d]) for k, v in ob["obiekty"].items() for d in ("0", "14")], "ODKRYTY: zmiana błędu wobec modelu bez kontekstu", -0.6, 0.4, 0, "prawo", True) + "</div>")
    if r:
        h.append("<h2>Replikacja E17-1: skąd brała się „szkoda uczenia na stole”</h2><div class='r'>")
        for k, t in (("delta", "Stoły: zmiana sukcesu po 300 pchnięciach"), ("stary", "Stary świat: zmiana sukcesu")):
            h.append(las([(n, r[k][f"std|{x}"]["razem"], c) for x, n, c in (("pierwotne", "pierwotne dane", "#b91c1c"), ("obciete", "zjazdy obcięte", "#047857"), ("pominiete", "zjazdy pominięte", "#047857"))], t, -0.5, 0.2, -0.05, "lewo"))
        h.append("</div>")
    return h


def main(wyj, pilot=False):
    a = json.loads(Path("logs/E17/analiza_e174" + ("_pilot" if pilot else "") + ".json").read_text())
    P, K, B = a["A_PR"], a.get("A_KW"), a.get("B_PR")
    wst = Path("logs/E17/e174/wstep.html")
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E17-4 — raport</title><style>body{font:15px/1.5 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1f2937;background:#fff}"
         "svg{max-width:100%;height:auto;font:12px system-ui,sans-serif}svg text{fill:#374151}.t{font-weight:600;font-size:13px}.m{font-size:11px}.zle{fill:#fee2e2}.siatka{stroke:#e5e7eb}.zero{stroke:#374151}.prog{stroke:#6b7280;stroke-dasharray:4 4}"
         ".r{display:flex;flex-wrap:wrap;gap:20px}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #d1d5db;padding:4px 8px;text-align:left}.tw{overflow-x:auto}.w{border:1px solid #d1d5db;background:#f9fafb;padding:12px 16px}</style></head><body>"]
    h.append("<h1>E17-4: czy robot sam rozpozna świat z kilku własnych pchnięć?</h1>" + (wst.read_text() if wst.exists() and not pilot else ""))
    ar = [x for x in ("BAYES", "ODKRYTY", "ENC", "EST", "POM") if x in P["odzyskane"]]
    h.append("<h2>Odzyskana część przewagi oracle (prostokąt)</h2><p>0 = jak model bez kontekstu, 1 = jak model znający świat. Linia przerywana: próg 0,5. Pasmo: przedział 95% po jednostkach.</p>" + legenda(ar) + "<div class='r'>")
    h.append(linie({x: P["odzyskane"][x] for x in ar}, "Świat stały: po k pchnięciach", -0.4, 1.2, prog=(0.5,)))
    zm = [x for x in ar if x in P["zmiana"]]
    h.append(linie({x: P["zmiana"][x]["wobec_MIX"] for x in zm}, "Po niezapowiedzianej zmianie: błąd wobec modelu bez kontekstu", -0.5, 1.5, xlab="pchnięcia od zmiany świata", f=lambda v: f"{100 * v:+.0f}%") + "</div>")
    h.append("<h2>Skuteczność zadaniowa po 5 pchnięciach diagnostycznych</h2><p>Różnica sukcesu wobec modelu bez kontekstu (100 celów na świat).</p><div class='r'>")
    for nm, q in (("prostokąt", P), ("kwadrat (kontrola)", K)):
        if q:
            w_ = [(NAZ[x], q["sukces"][f"{x}|{k}"]["minus_MIX"], KOL[x]) for x, k in (("ORACLE", 0), ("BAYES", 5), ("ODKRYTY", 5), ("ENC", 5), ("EST", 5), ("POM", 5)) if f"{x}|{k}" in q["sukces"]]
            h.append(las(w_, f"{nm}: Δ sukcesu", -0.15, 0.15, -0.15, "lewo"))
    h.append("</div>")
    if B:
        h.append("<h2>Niewidziane pochylenia (nauka na 0°, 4°, 10°, 14°)</h2><div class='r'>")
        for g, t in (("interpolacja", "2°, 7°, 12° (między widzianymi)"), ("16", "16° (poza zakresem)")):
            h.append(linie({x: B["niewidziane"][g]["odzyskane"][x] for x in ar if x in B["niewidziane"][g]["odzyskane"]}, "Odzyskana przewaga: " + t, -0.4, 1.2, prog=(0.5,)))
        h.append("</div><h3>Czy kontekst jest ciągły?</h3><p>Pochylenie odczytane liniowo z kontekstu po 20 pchnięciach. Odczyt dopasowany na kątach z nauki (pełne punkty), puste punkty to kąty niewidziane.</p><div class='r'>" + "".join(odczyt_wykres(v["srednia"], x, ("0", "4", "10", "14")) for x, v in B["odczyt"].items()) + "</div>")
    if "A1000_PR" in a:
        h.append("<h2>Budżet 1000 pchnięć dzieciństwa (eksploracyjnie)</h2><div class='r'>" + linie({x: a["A1000_PR"]["odzyskane"][x] for x in ar if x in a["A1000_PR"]["odzyskane"]}, "Odzyskana przewaga oracle, 1000 zamiast 4000", -0.4, 1.2, prog=(0.5,)) + "</div>")
    h += dodatki()
    h.append("<h2>Błąd przewidywania, liczby (prostokąt, k = 5)</h2><div class='tw'><table><tr><th>ramię</th><th>0°</th><th>14°</th><th>zmiana wobec MIX, 0°</th><th>zmiana wobec MIX, 14°</th><th>odzyskane R(5)</th></tr>")
    for x in ("MIX", "ORACLE", *ar):
        wm = P["wobec_MIX"].get(x)
        f = lambda v: f"{100 * v[0]:+.0f}% [{100 * v[1]:+.0f}; {100 * v[2]:+.0f}]".replace("-", "−")
        R = P["odzyskane"].get(x)
        h.append(f"<tr><td>{NAZ[x]}</td><td>{pl(P['blad'][x]['0'][4], 3)}</td><td>{pl(P['blad'][x]['14'][4], 3)}</td>" + (f"<td>{f(wm['0'][4])}</td><td>{f(wm['14'][4])}</td><td>{pl(R[4][0])} [{pl(R[4][1])}; {pl(R[4][2])}]</td></tr>" if wm else (f"<td>{f(P['ORACLE_wobec_MIX']['0'])}</td><td>{f(P['ORACLE_wobec_MIX']['14'])}</td><td>1</td></tr>" if x == "ORACLE" else "<td></td><td></td><td>0</td></tr>")))
    h.append("</table></div>")
    Path(wyj).write_text("".join(h) + "</body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
