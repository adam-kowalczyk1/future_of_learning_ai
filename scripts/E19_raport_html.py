"""E19: raport wizualny. python scripts/E19_raport_html.py to_human/RAPORT_E19.html [--pilot]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from E17_3_raport_html import las  # noqa: E402
from E19_wizualizacje import KOL, NAZ, ZN, galeria  # noqa: E402

CSS = ("<style>body{font:15px/1.5 system-ui,sans-serif;max-width:1120px;margin:24px auto;padding:0 16px;color:#1f2937;background:#fff}svg{max-width:100%;height:auto;font:12px system-ui,sans-serif}svg text{fill:#374151}.t{font-weight:600;font-size:13px}.m{font-size:12px}"
       ".zle{fill:#fee2e2}.siatka{stroke:#e5e7eb}.zero{stroke:#374151}.prog{stroke:#6b7280;stroke-dasharray:4 4}.r{display:flex;flex-wrap:wrap;gap:20px}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #d1d5db;padding:4px 8px;text-align:left}.tw{overflow-x:auto}.w{border:1px solid #d1d5db;background:#f9fafb;padding:12px 16px}</style>")
pl = lambda v, n=2: f"{v:.{n}f}".replace(".", ",").replace("-", "−")
prz = lambda v: f"{pl(v[0])} [{pl(v[1])}; {pl(v[2])}]"


def slupki(w_, tytul, w=520, L=250):
    """Słupki z przedziałem 95%, skala 0–1."""
    h = 46 + 28 * len(w_)
    X = lambda v: L + (w - L - 50) * max(0, min(v, 1))
    s = [f'<svg viewBox="0 0 {w} {h}" width="{w}" role="img" aria-label="{tytul}"><text x="0" y="16" class="t">{tytul}</text>']
    for q in (0, 0.25, 0.5, 0.75, 1):
        s.append(f'<line x1="{X(q):.0f}" x2="{X(q):.0f}" y1="26" y2="{h - 18}" class="siatka"/><text x="{X(q):.0f}" y="{h - 4}" text-anchor="middle">{pl(q)}</text>')
    for i, (n, v, c) in enumerate(w_):
        y = 30 + 28 * i
        s.append(f'<text x="{L - 8}" y="{y + 14}" text-anchor="end">{n}</text><rect x="{L}" y="{y}" width="{X(v[0]) - L:.1f}" height="20" rx="3" fill="{c}" opacity="0.8"/><line x1="{X(v[1]):.1f}" x2="{X(v[2]):.1f}" y1="{y + 10}" y2="{y + 10}" stroke="#111827" stroke-width="1.5"/><text x="{X(max(v[2], v[0])) + 6:.1f}" y="{y + 14}">{pl(v[0])}</text>')
    return "".join(s) + "</svg>"


def kontekst():
    """Wartość odkrytego kontekstu w nowych czynnościach: bieg E19 (po fakcie) i niezależna replikacja E19-R."""
    h = []
    for f, t in (("analiza_replika", "Replikacja na świeżych ziarnach (test zapisany przed pomiarem)"), ("analiza_kontekst", "Pierwsze ziarna (analiza po fakcie)")):
        f = Path("logs/E19") / f"{f}.json"
        if f.exists():
            a = json.loads(f.read_text())
            h.append(f"<h3>{t}</h3><div class='r'>" + "".join(slupki([(n, a["pierwsza"][x], k) for n, x, k in (("rozpoznaje świat", f"ODK{b}", "#047857"), ("ignoruje obserwacje", f"ODK{b}_C0", "#93c5fd"), ("model bez kontekstu", f"MIX{b}", "#1d4ed8"), ("myli świat (znak odwrócony)", f"ODK{b}_ODWR", "#c2410c"))], f"{b} pchnięć, {a['n']} ziaren") for b in ("4000", "1000")) + "</div>")
    return "<h2>Czy pomaga rozpoznawanie świata?</h2><p>Ten sam planista, te same zadania, sukces pierwszej próby. Robot nie wie, czy stół jest poziomy, czy nachylony.</p>" + "".join(h) if h else ""


def main(wyj, pilot=False):
    a = json.loads(Path("logs/E19/analiza_e19" + ("_pilot" if pilot else "") + ".json").read_text())
    wst, K = Path("logs/E19/wstep.html"), a["kryteria"]
    kolej = [x for x in ("PRAWDA", "BOGATY", "ODK4000", "ODK1000", "MIX1000", "WIELOMIAN1000", "MIX200", "HEUR", "NIEUCZONY", "LOSOWY") if x in a["pierwsza_proba"] or x == "PRAWDA"]
    w = lambda x: a["prawda"]["pierwsza_proba"] if x == "PRAWDA" else a["pierwsza_proba"][x]
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E19 — raport</title>" + CSS + "</head><body><h1>E19: nowe czynności bez dotrenowywania</h1>" + (wst.read_text() if wst.exists() and not pilot else "")]
    h.append("<h2>Sukces pierwszej próby</h2><p>Średnia z trzech zadań i dwóch światów. Kreska: przedział 95% po ziarnach. Górne odniesienie (prawdziwa dynamika) liczone na mniejszej liczbie konfiguracji.</p><div class='r'>" + slupki([(NAZ[x], w(x), KOL[x]) for x in kolej], "Wszystkie zadania razem"))
    h.append(las([(n, a["roznice"][f"ODK1000 - {x}"], KOL[x]) for n, x in (("model niewytrenowany", "NIEUCZONY"), ("wzór fizyczny", "HEUR"), ("200 pchnięć", "MIX200"), ("wielomian, 1000", "WIELOMIAN1000"), ("bez kontekstu", "MIX1000"), ("4000 pchnięć", "ODK4000")) if f"ODK1000 - {x}" in a["roznice"]], "Przewaga modelu z 1000 pchnięć nad:", -0.3, 0.7, 0, "lewo") + "</div>")
    h.append("<h2>Każde zadanie osobno</h2><div class='r'>" + "".join(slupki([(NAZ[x], (a["prawda"]["po_zadaniu"] if x == "PRAWDA" else a["po_zadaniu"][x])[z], KOL[x]) for x in kolej if x != "LOSOWY"], ZN[z][0].upper() + ZN[z][1:]) for z in ZN) + "</div>")
    h.append("" if pilot else kontekst())
    h.append("<h2>Skąd bierze się wynik: model czy planista?</h2><div class='tw'><table><tr><th></th><th>planuje 1 ruch</th><th>planuje 4 ruchy</th></tr>" + "".join(f"<tr><td>{n}</td><td>{prz(a['pierwsza_proba'][x + '_H1'])}</td><td>{prz(a['pierwsza_proba'][x])}</td></tr>" for n, x in (("model z 1000 pchnięć", "ODK1000"), ("wzór fizyczny", "HEUR"))) + f"<tr><td>model niewytrenowany</td><td>–</td><td>{prz(a['pierwsza_proba']['NIEUCZONY'])}</td></tr></table></div>")
    h.append("<h2>Kolejne próby bez zmiany wag</h2><div class='tw'><table><tr><th>ramię</th><th>1. próba</th><th>do 3 prób</th><th>naruszenia w 1. próbie</th><th>czas decyzji</th></tr>" + "".join(f"<tr><td>{NAZ[x]}</td><td>{prz(a['pierwsza_proba'][x])}</td><td>{prz(a['do_3_prob'][x])}</td><td>{pl(a['naruszenia'][x][0])}</td><td>{a['plan_ms'][x]:.0f} ms</td></tr>" for x in a["pierwsza_proba"]) + "</table></div>")
    h.append("<h2>Prawdziwe przebiegi z symulacji</h2><p>Pierwsza konfiguracja pierwszego ziarna, bez wybierania udanych. Szary obrys: start. Zielony: cel. Czerwone: strefy zakazane. Pomarańczowe kreski: pchnięcia.</p>" + galeria(110 if pilot else 400, ("ODK1000", "HEUR", "PRAWDA"), kat=Path("logs/E19/pilot") if pilot else Path("logs/E19")))
    Path(wyj).write_text("".join(h) + "</body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
