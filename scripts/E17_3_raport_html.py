"""E17-3: raport wizualny (SVG, bez zależności). python scripts/E17_3_raport_html.py to_human/RAPORT_E17_3.html [--pilot]"""
import json
import sys
from pathlib import Path

NAZ = {"stary": "specjalista: stary", "stol": "specjalista: stół", "SEQ": "sekwencyjny", "MIX": "przemieszany", "ORACLE": "ORACLE (zna świat)", "KTRL9": "kontrola 9 wejść",
       "stol300": "tylko stół, 300", "SEQ300": "sekwencyjny, 300", "MIX300": "przemieszany, 300"}
KOL = {"stary": "#6b7280", "stol": "#6b7280", "SEQ": "#c2410c", "MIX": "#1d4ed8", "ORACLE": "#047857", "KTRL9": "#a16207", "stol300": "#6b7280", "SEQ300": "#c2410c", "MIX300": "#1d4ed8"}
SW = {"stary": "stary świat", "stol": "stół 14°"}


def las(wiersze, tytul, lo, hi, prog, zly, proc=False, w=520):
    """Wykres punktów z przedziałami; pole poza dopuszczalną stratą zacieniowane."""
    h, L, G = 62 + 30 * len(wiersze), 175, 34
    X = lambda v: L + (w - L - 20) * (min(max(v, lo), hi) - lo) / (hi - lo)
    f = (lambda v: f"{100 * v:+.0f}%") if proc else (lambda v: f"{v:+.2f}".replace(".", ","))
    a, b = (X(lo), X(prog)) if zly == "lewo" else (X(prog), X(hi))
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="16" class="t">{tytul}</text><rect x="{a:.1f}" y="{G - 6}" width="{b - a:.1f}" height="{h - G - 22}" class="zle"/>']
    for k in range(5):
        v = lo + (hi - lo) * k / 4
        s.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{G - 6}" y2="{h - 28}" class="siatka"/><text x="{X(v):.1f}" y="{h - 12}" text-anchor="middle">{f(v)}</text>')
    s.append(f'<line x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{G - 6}" y2="{h - 28}" class="zero"/>')
    for i, (nm, v, c) in enumerate(wiersze):
        y = G + 10 + 30 * i
        s.append(f'<text x="{L - 10}" y="{y + 4}" text-anchor="end">{nm}</text><line x1="{X(v[1]):.1f}" x2="{X(v[2]):.1f}" y1="{y}" y2="{y}" stroke="{c}" stroke-width="3"/><circle cx="{X(v[0]):.1f}" cy="{y}" r="5" fill="{c}"/>'
                 f'<text x="{min(X(v[2]) + 7, w - 42):.1f}" y="{y - 6}" class="m">{f(v[0])}</text>')
    return "".join(s) + "</svg>"


def krzywe(K, sw, w=520, h=300):
    ar = [a for a in ("SEQ", "MIX", "ORACLE") if a in K]
    xs = [int(t) for t in K["MIX"] if int(t) > 0]
    mx = 1.1 * max(K[a][str(x)][sw][0] for a in ar for x in xs if x >= 2000)
    X, Y = lambda t: 50 + (w - 70) * t / 48000, lambda v: 34 + (h - 84) * (1 - min(v, mx) / mx)
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="błąd w trakcie nauki, {SW[sw]}"><text x="0" y="16" class="t">{SW[sw]}: błąd na odłożonych danych w trakcie nauki</text>']
    for k in range(5):
        v = mx * k / 4
        s.append(f'<line x1="50" x2="{w - 20}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="siatka"/><text x="44" y="{Y(v) + 4:.1f}" text-anchor="end">{v:.1f}</text>'.replace(f">{v:.1f}<", f">{v:.1f}<".replace(".", ",")))
    for t in (0, 12000, 24000, 36000, 48000):
        s.append(f'<text x="{X(t):.1f}" y="{h - 32}" text-anchor="middle">{t // 1000} tys.</text>')
    s.append(f'<line x1="{X(24000):.1f}" x2="{X(24000):.1f}" y1="34" y2="{h - 50}" class="prog"/><text x="{X(24000) + 5:.1f}" y="46" class="m">SEQ: start nauki na stole</text><text x="{w / 2}" y="{h - 12}" text-anchor="middle">kroki optymalizatora</text>')
    for a in ar:
        s.append(f'<polyline fill="none" stroke="{KOL[a]}" stroke-width="2.5" points="' + " ".join(f"{X(x):.1f},{Y(K[a][str(x)][sw][0]):.1f}" for x in xs) + '"/>')
    return "".join(s) + "</svg>"


def sekcja(a, ram):
    o = a["wobec_specjalisty"]
    h = []
    for sw in SW:
        zb = [r for r in ram if r != sw and r in o]
        h.append(las([(NAZ[r], o[r][sw]["sukces"], KOL[r]) for r in zb], f"{SW[sw]}: różnica sukcesu wobec specjalisty", -0.4, 0.2, -0.05, "lewo"))
        h.append(las([(NAZ[r], o[r][sw]["blad"], KOL[r]) for r in zb], f"{SW[sw]}: zmiana błędu wobec specjalisty", -0.5, 1.5, 0.25, "prawo", True))
    return "<div class='r'>" + "".join(h) + "</div>"


def tabela(a, ram):
    p2 = lambda v, n=3: f"{v:.{n}f}".replace(".", ",")
    h = ["<div class='tw'><table><tr><th>ramię</th><th>kroki</th><th>parametry na sieć</th><th>oceniane w</th><th>sukces</th><th>błąd</th><th>Δ sukcesu [95%]</th><th>Δ błędu [95%]</th><th>stan</th></tr>"]
    for r in ram:
        if r not in a["poziomy"]:
            continue
        for sw in SW:
            p, d = a["poziomy"][r][sw], a["wobec_specjalisty"][r][sw]
            ds, db = d["sukces"], d["blad"]
            wl = r == sw
            h.append(f"<tr><td>{NAZ[r]}</td><td>{a['kroki'][r]}</td><td>{a['parametry'][r]}</td><td>{SW[sw]}</td><td>{p2(p['sukces'][0])}</td><td>{p2(p['blad'][0], 2)}</td>" + ("<td>odniesienie</td><td>odniesienie</td><td></td></tr>" if wl else
                     f"<td>{p2(ds[0])} [{p2(ds[1])}; {p2(ds[2])}]</td><td>{100 * db[0]:+.0f}% [{100 * db[1]:+.0f}; {100 * db[2]:+.0f}]</td><td>{a['stany'][r][sw]}</td></tr>"))
    return "".join(h) + "</table></div>"


def main(wyj, pilot=False):
    a = json.loads(Path("logs/E17/analiza_e173" + ("_pilot" if pilot else "") + ".json").read_text())
    f = Path("logs/E17/analiza_e173_surowe.json")
    s = json.loads(f.read_text()) if f.exists() and not pilot else None
    wst = Path("logs/E17/e173/wstep.html")
    fb = Path("logs/E17/analiza_e173_czesc_b.json")
    cb = json.loads(fb.read_text()) if fb.exists() and "ORACLE" not in a["poziomy"] else None
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E17-3 — raport</title><style>body{font:15px/1.5 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1f2937;background:#fff}"
         "svg{max-width:100%;height:auto;font:12px system-ui,sans-serif}svg text{fill:#374151}.t{font-weight:600;font-size:13px}.m{font-size:11px}.zle{fill:#fee2e2}.siatka{stroke:#e5e7eb}.zero{stroke:#374151}.prog{stroke:#6b7280;stroke-dasharray:4 4}"
         ".r{display:flex;flex-wrap:wrap;gap:20px}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #d1d5db;padding:4px 8px;text-align:left}.tw{overflow-x:auto}.w{border:1px solid #d1d5db;background:#f9fafb;padding:12px 16px}</style></head><body>"]
    h.append("<h1>E17-3: czy jeden model opisuje naraz stary świat i stół 14°?</h1>")
    h.append(wst.read_text() if wst.exists() else f"<p>Decyzja: {a['decyzja']}</p>")
    h.append("<h2>Strata względem specjalisty</h2><p>Punkt to średnia, kreska to przedział 95%. Czerwone pole to strata większa niż dopuszczalna. Wartości poza osią są przycięte do jej krawędzi; pełne liczby są w tabeli.</p>")
    h.append(sekcja(a, ["SEQ", "MIX", "ORACLE", "KTRL9"]))
    if cb:
        h.append(f"<h2>Kontrola ORACLE: wynik częściowy, {cb['n']} z 24 jednostek</h2><p>Bieg zatrzymany na polecenie użytkownika. Tylko ziarna 44–48, oba klocki. Wszystkie punkty w tej części są z tych samych {cb['n']} jednostek; nie rozstrzygają o decyzji.</p>" + sekcja(cb, ["MIX", "ORACLE", "KTRL9"]) + tabela(cb, ["MIX", "ORACLE", "KTRL9"]))
    if "stol_wobec_S_stary" in a:
        h.append("<h2>Osobno dla klocków (analiza po fakcie, po 12 jednostek)</h2><p>Kwadrat ma tarcie 0,6 i prawie nie odczuwa pochylenia. Prostokąt ma tarcie 0,3, a 14° odpowiada 0,25, więc jest blisko zsuwania.</p><div class='r'>")
        for sw in SW:
            for m, t, lo, hi, pr, zl, pc in (("sukces", "różnica sukcesu", -0.4, 0.2, -0.05, "lewo", False), ("blad", "zmiana błędu", -0.5, 3.5, 0.25, "prawo", True)):
                h.append(las([(f"{NAZ[r]}, {n}", a["po_klockach"][b][r][sw][m], KOL[r]) for r in ("SEQ", "MIX") for b, n in (("KW", "kwadrat"), ("PR", "prostokąt"))], f"{SW[sw]}: {t} wobec specjalisty", lo, hi, pr, zl, pc))
        h.append("</div>")
    h.append("<h2>Przebieg nauki</h2><p>" + ", ".join(f"<b style='color:{KOL[r]}'>{NAZ[r]}</b>" for r in ("SEQ", "MIX", "ORACLE") if r in a["krzywe"]) + "</p><div class='r'>" + "".join(krzywe(a["krzywe"], sw) for sw in SW) + "</div>")
    h.append("<h2>Wszystkie ramiona</h2>" + tabela(a, ["stary", "stol", "SEQ", "MIX", "ORACLE", "KTRL9"]))
    h.append("<h2>Zestaw drugorzędny: tylko 300 przejść ze stołu</h2>" + sekcja(a, ["stol300", "SEQ300", "MIX300"]) + tabela(a, ["stol300", "SEQ300", "MIX300"]))
    if s:
        h.append("<h2>Wersja pierwotna: zjazdy klocka na metry zostają w danych</h2><p>Ten sam protokół bez ograniczenia skutku do 0,15 m. Błąd liczony na wszystkich odłożonych pchnięciach.</p>" + tabela(s, ["stary", "stol", "SEQ", "MIX", "ORACLE", "KTRL9", "stol300", "SEQ300", "MIX300"]))
    Path(wyj).write_text("".join(h) + "</body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
