"""E18-0 pełny: raport wizualny (SVG). python scripts/E18_0_raport_html.py to_human/RAPORT_E18_0.html [--pilot]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E17_4_raport_html as H  # noqa: E402
from E17_3_raport_html import las  # noqa: E402
from E18_raport_html import slupki  # noqa: E402

KS, SC = (0, 1, 2, 3, 4, 5, 10, 20), {"slaby": "słaby", "silny": "silny"}
KOL = {"A": "#6b7280", "B": "#93c5fd", "C": "#a16207", "D": "#9ca3af", "E": "#c2410c", "E+": "#fdba74", "F": "#1d4ed8", "G": "#a16207", "E_id": "#7c3aed", "ORACLE": "#111827"}
NAZ = {"A": "A ruch", "B": "B ruch + dźwięk", "C": "C dźwięk pomieszany", "D": "D ruch, większa sieć", "E": "E ruch + obciążenie", "E+": "E+ większa sieć", "F": "F ruch + obciążenie + dźwięk", "G": "G obciążenie + dźwięk pomieszany", "E_id": "obciążenie idealne", "ORACLE": "zna tarcie i masę"}
WAR = {"halas_x3": "hałas ×3", "halas_x033": "hałas ×⅓", "inny_mikrofon": "inny mikrofon i stół", "inna_synteza": "inna synteza", "inny_scenariusz": "drugi scenariusz dźwięku", "inne_serwo": "inne serwo", "szum_serwa_x3": "szum serwa ×3", "wszystko": "wszystko naraz"}
pr = lambda v: f"{100 * v[0]:+.1f}% [{100 * v[1]:+.1f}; {100 * v[2]:+.1f}]".replace(".", ",").replace("-", "−")


def main(wyj, pilot=False):
    a = json.loads(Path("logs/E18/analiza_e180" + ("_pilot" if pilot else "") + ".json").read_text())
    wst = Path("logs/E18/pelny/wstep.html")
    H.KOL.update(KOL)
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E18-0 — raport</title><style>body{font:15px/1.5 system-ui,sans-serif;max-width:1080px;margin:24px auto;padding:0 16px;color:#1f2937;background:#fff}"
         "svg{max-width:100%;height:auto;font:12px system-ui,sans-serif}svg text{fill:#374151}.t{font-weight:600;font-size:13px}.m{font-size:11px}.zle{fill:#fee2e2}.siatka{stroke:#e5e7eb}.zero{stroke:#374151}.prog{stroke:#6b7280;stroke-dasharray:4 4}"
         ".r{display:flex;flex-wrap:wrap;gap:20px}table{border-collapse:collapse;font-size:13px}td,th{border:1px solid #d1d5db;padding:4px 8px;text-align:left}.tw{overflow-x:auto}.w{border:1px solid #d1d5db;background:#f9fafb;padding:12px 16px}</style></head><body>"]
    h.append("<h1>E18-0: czy dźwięk mówi robotowi więcej niż ruch i obciążenie napędów?</h1>" + (wst.read_text() if wst.exists() and not pilot else ""))
    h.append("<h2>Błąd przewidywania na nowych przedmiotach</h2><p>20 przyszłych pchnięć każdego nowego przedmiotu, wagi zamrożone. Mniej = lepiej. Pasmo: przedział 95% po ziarnach. Testy niżej porównują ramiona w parach, w tym samym ziarnie, więc różnica może być pewna, mimo że pasma się nakładają.</p><p>" + " &nbsp; ".join(f"<b style='color:{KOL[x]}'>{NAZ[x]}</b>" for x in ("A", "B", "E", "F", "ORACLE")) + "</p><div class='r'>")
    v = [x[0] for q in ("A", "ORACLE") for x in a["krzywe"][q]]
    lo, hi = round(min(v) - 0.03, 2), round(max(v) + 0.03, 2)
    for s, n in SC.items():
        h.append(H.linie({x: a["krzywe"][x if x in ("A", "E", "ORACLE") else f"{x}|{s}"] for x in ("A", "B", "E", "F", "ORACLE")}, f"Dźwięk „{n}”", lo, hi, xs=KS, xlab="interakcje z nowym przedmiotem"))
    h.append("</div><h2>Testy główne: średnia dla 1–5 interakcji</h2><p>Zmiana błędu po dodaniu dźwięku, przedziały 98,75%. Na lewo od zera dźwięk pomaga. Czerwone pole: zysk mniejszy niż wymagane 5% albo strata.<br>A ruch · B ruch + dźwięk · C jak B, dźwięk pomieszany · D jak A, większa sieć · E ruch + obciążenie · F wszystko · G jak F, dźwięk pomieszany · E+ jak E, większa sieć.</p><div class='r'>")
    for s, n in SC.items():
        t = a["testy"][s]
        w_ = [(f"B wobec {x}", t["T1"]["B_wobec"][x], KOL["B"]) for x in ("A", "D", "C")] + [(f"F wobec {x}", t["T2"]["F_wobec"][x], KOL["F"]) for x in ("E", "E+", "G")]
        h.append(las(w_, f"Dźwięk „{n}”", -0.2, 0.2, -0.05, "prawo", True))
    h.append("</div><div class='tw'><table><tr><th>pytanie</th><th>scenariusz</th><th>wobec ramienia bez dźwięku</th><th>wobec większej sieci</th><th>wobec dźwięku pomieszanego</th><th>werdykt</th></tr>")
    for t, w, n, ko in (("T1", "B_wobec", "dźwięk ponad ruch", ("A", "D", "C")), ("T2", "F_wobec", "dźwięk ponad obciążenie", ("E", "E+", "G"))):
        for s in SC:
            q = a["testy"][s][t]
            h.append(f"<tr><td>{n}</td><td>{SC[s]}</td>" + "".join(f"<td>{pr(q[w][x])}</td>" for x in ko) + f"<td><b>{q['werdykt']}</b></td></tr>")
    h.append("</table></div><h2>Ile interakcji do tej samej jakości?</h2><p>Punkt: ze średniej krzywej, kreska: 95% z bootstrapu. 20 oznacza, że poziomu nie osiągnięto wcześniej.</p><div class='r'>")
    for c, n in (("blad A po 10", "do jakości, którą sam ruch daje po 10"), ("blad E po 5", "do jakości, którą ruch z obciążeniem daje po 5")):
        q = a["interakcje_do"][c]
        nz = lambda x: NAZ[x.split("|")[0]].split(" ", 1)[0] + (" " + SC[x.split("|")[1]] if "|" in x else "") if x != "E_id" else "obc. idealne"
        h.append(las([(nz(x), v, KOL[x.split("|")[0]]) for x, v in q.items()], "Interakcje " + n, 0, 20, 20, "prawo").replace("+", ""))
    h.append("</div><h2>Odporność: warunki testu inne niż w nauce</h2><p>F wobec E w tych samych warunkach. Na prawo od zera dźwięk szkodzi.</p><div class='r'>")
    for s, n in SC.items():
        h.append(las([(WAR[w], a["odpornosc"][f"{s}|{w}"]["F_wobec_E"], KOL["F"]) for w in WAR], f"Dźwięk „{n}”: błąd F wobec E", -0.2, 0.6, 0.05, "prawo", True))
    h.append("</div><h2>Co wiadomo z samego sygnału?</h2><p>Korelacja odczytu z prawdziwą właściwością nowego przedmiotu. Odczyt uczony z etykietami, poza uczeniem robota.</p><div class='r'>")
    nz = {"skutki": ("skutki ruchu", KOL["A"]), "serwo": ("obciążenie jak w serwie", KOL["E"]), "idealne": ("obciążenie idealne", KOL["E_id"]), "slaby": ("dźwięk słaby", KOL["B"]), "silny": ("dźwięk silny", KOL["F"])}
    for w, n in (("tarcie", "Tarcie"), ("masa", "Masa")):
        h.append(slupki([(f"{nz[c][0]}, {k} interakcji", max(0, a["odczyt"][c][k][w][0]), nz[c][1]) for k in ("3", "20") for c in nz], n, 1.0))
    h.append("</div><h2>Dzieciństwo 1000 zamiast 2000 interakcji</h2><div class='r'>" + H.linie({x: a["budzet1000"]["krzywe"][y] for x, y in (("A", "A"), ("E", "E"), ("F", "F|silny"), ("ORACLE", "ORACLE"))}, "1000 interakcji (F: dźwięk „silny”)", lo, hi + 0.06, xs=KS, xlab="interakcje z nowym przedmiotem") + "</div>")
    h.append("<h2>Wszystkie ramiona</h2><div class='tw'><table><tr><th>ramię</th><th>parametry na sieć</th>" + "".join(f"<th>k = {k}</th>" for k in KS) + "<th>średnio 1–5</th></tr>")
    for x, v in a["krzywe"].items():
        b = x.split("|")
        h.append(f"<tr><td>{NAZ[b[0]]}{', ' + SC[b[1]] if len(b) > 1 else ''}</td><td>{a['parametry'][x]}</td>" + "".join(f"<td>{H.pl(y[0], 3)}</td>" for y in v) + f"<td>{H.pl(a['sredni_blad_1_5'][x][0], 3)}</td></tr>")
    Path(wyj).write_text("".join(h) + "</table></div></body></html>")
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1], "--pilot" in sys.argv)
