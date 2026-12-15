"""E17-2: raport wizualny. python scripts/E17_2_raport_html.py to_human/RAPORT_E17_2.html"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E15_raport_html as H  # noqa: E402
from E17_raport_html import linie  # noqa: E402

T9 = ["0", "1", "5", "10", "25", "50", "100", "200", "300"]
W = ["e171_stol14", "e171_stol7", "e171_naped07", "e171_tarcie3", "e171_rozmiar07", "klocek"]
NAZ = {"e171_stol14": "stół 14°", "e171_stol7": "stół 7°", "e171_naped07": "napęd 0,7", "e171_tarcie3": "tarcie ×3", "e171_rozmiar07": "rozmiar 0,7", "klocek": "inny klocek"}
KOL = {"std": "#d62728", "kand": "#1f77b4", "bram4": "#2ca02c"}
G = "bram4"


def main(wyj):
    a = json.loads(Path("logs/E17/analiza_e172.json").read_text())
    S = a["swiaty"]
    se = lambda x: (x[2] - x[1]) / 3.92
    czes = a.get("czesciowy")
    h = ["<html><head><meta charset='utf-8'><title>E17-2 — raport</title><style>body{font-family:sans-serif;max-width:1050px;margin:20px auto}.r{display:flex;flex-wrap:wrap;gap:12px}td,th{border:1px solid #ccc;padding:3px 8px}table{border-collapse:collapse}.cz{background:#fff3cd;padding:8px}</style></head><body>"]
    h.append(f"<h1>E17-2: bramka akceptacji aktualizacji</h1>")
    if czes:
        h.append(f"<p class='cz'><b>WYNIKI CZĘŚCIOWE — bez końcowego werdyktu.</b> Kompletnych jednostek: {a['jednostki_kompletne']} z 24 (rozpoczętych: {a['jednostki_wszystkie_rozpoczete']}).</p>")
    h.append(f"<p>Werdykt wg prerejestracji (Iteracja 113): <b>{a.get('werdykt')}</b>; kryteria {a['C_spelnione']}; wartość dodana bramki względem ×¼: <b>{a['kryteria']['V']['wartosc_dodana']}</b>. Jednostki: {a['jednostki_kompletne']}; przedziały 95% bootstrap po jednostkach.</p><h2>Krzywe adaptacji Δ = ramię − zamrożone</h2><div class='r'>")
    for w in W:
        ser = {nm: ([S[w][arm]["delta"][t][0] for t in T9], [S[w][arm]["delta"][t][1] for t in T9], [S[w][arm]["delta"][t][2] for t in T9]) for nm, arm in (("standard", "std"), ("×¼", "kand"), ("bramka ×¼", G))}
        h.append(linie(ser, NAZ[w], "Δ sukcesu", -0.45, 0.4, T9, w=340, h=260))
    h.append("</div><h2>Δ po 300 pchnięciach i stary świat</h2><div class='r'>")
    for nm, fn, lo, hi in (("nowy świat: Δ sukcesu po 300", lambda o, arm: o[arm]["delta"]["300"], -0.5, 0.35), ("stary świat: Δ sukcesu po 300", lambda o, arm: o[arm]["stary_300"], -0.5, 0.2), ("stary świat: wzrost błędu sondy po 300", lambda o, arm: o[arm]["blad_wzgl"]["stary"]["300"], -0.5, 4.5)):
        d = {f"{NAZ[w].split()[-1]} {n}": (fn(S[w], arm)[0], se(fn(S[w], arm)), KOL[arm]) for w in W for n, arm in (("std", "std"), ("×¼", "kand"), ("G", G))}
        h.append(H.svg_slupki(d, nm, w=620, h=270, minv=lo, maxv=hi))
    h.append("</div><h2>Eksploracyjnie: bramka ×1 (G1) i kontrola „losowe przerzedzenie” (ta sama akceptacja, bez testu) — Δ po 300</h2><div class='r'>")
    X = a["eksploracyjnie_G1_i_los"]
    d2 = {}
    for w in W:
        n_ = NAZ[w].split()[-1] + (" 14" if w == "e171_stol14" else (" 7" if w == "e171_stol7" else ""))
        d2[n_ + " G"] = (S[w][G]["delta"]["300"][0], se(S[w][G]["delta"]["300"]), "#2ca02c")
        d2[n_ + " los"] = (X[w]["los_delta300"][0], se(X[w]["los_delta300"]), "#8c564b")
        d2[n_ + " G1"] = (X[w]["bram1_delta300"][0], se(X[w]["bram1_delta300"]), "#9467bd")
    h.append(H.svg_slupki(d2, "G (bramka ×¼), los (losowe przerzedzenie ×¼), G1 (bramka ×1)", w=900, h=290, minv=-0.3, maxv=0.3))
    h.append("</div><h2>Ile aktualizacji faktycznie przeszło? (bramka czy tylko przerzedzenie)</h2><div class='r'>")
    h.append(H.svg_slupki({NAZ[w].split()[-1] + (" 14" if w == "e171_stol14" else (" 7" if w == "e171_stol7" else "")): (S[w][G]["aktualizacje"]["odsetek_akceptacji"][0], se(S[w][G]["aktualizacje"]["odsetek_akceptacji"]), "#2ca02c") for w in W}, "odsetek zaakceptowanych aktualizacji (z 59 podjętych)", w=520, h=250, minv=0, maxv=1))
    h.append(H.svg_slupki({NAZ[w].split()[-1] + (" 14" if w == "e171_stol14" else (" 7" if w == "e171_stol7" else "")): (S[w][G]["aktualizacje"]["odsetek_niejednoznacznych"][0], se(S[w][G]["aktualizacje"]["odsetek_niejednoznacznych"]), "#9467bd") for w in W}, "odsetek decyzji niejednoznacznych (odrzuconych)", w=520, h=250, minv=0, maxv=1))
    ex = a["eksploracyjnie"]["po_swiatach"]
    h.append("</div><h2>Pierwsze 50 pchnięć: czy bramka odrzuca szkodliwe, a nie blokuje dobre? (EKSPLORACYJNIE; prawda wg błędu sondy zadaniowej: szkodliwa = kandydat > 1,05 × M, dobra = < 1,0 × M)</h2><table><tr><th>świat</th><th>bloków do t = 50</th><th>akceptacja</th><th>szkodliwych / odrzucono</th><th>dobrych / zablokowano</th><th>ρ(statystyka bramki, poprawa sondy zad.)</th><th>to samo dla całości: odrzucono szkodliwych</th><th>zablokowano dobrych</th></tr>")
    for w in W:
        e, c = ex[w]["do_50"], ex[w]["calosc"]
        fm = lambda x: "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.2f}"
        h.append(f"<tr><td>{NAZ[w]}</td><td>{e['n']}</td><td>{fm(e['odsetek_akceptacji'])}</td><td>{e['szkodliwych']} / {fm(e['odrzucono_szkodliwych'])}</td><td>{e['dobrych']} / {fm(e['zablokowano_dobrych'])}</td><td>{fm(e['spearman_stat_vs_poprawa_zad'])}</td><td>{fm(c['odrzucono_szkodliwych'])}</td><td>{fm(c['zablokowano_dobrych'])}</td></tr>")
    h.append("</table><h2>Łańcuchy A→B</h2><div class='r'>")
    L = a["lancuchy"]
    for gn, nm in (("A_stol", "A = stół: start na B po A minus start z bazy"), ("B_stol", "B = stół: start na B")):
        h.append(H.svg_slupki({n: (L[gn][f"{arm}|start"][0], se(L[gn][f"{arm}|start"][:3]) if L[gn][f"{arm}|start"][3] > 1 else 0, KOL[arm]) for n, arm in (("std", "std"), ("×¼", "kand"), ("G", G))}, nm, w=330, h=250, minv=-0.4, maxv=0.1))
    for gn, nm in (("A_stol", "A = stół: koniec B minus zamrożone"), ("B_stol", "B = stół: koniec B minus zamrożone")):
        h.append(H.svg_slupki({n: (L[gn][f"{arm}|koniec"][0], se(L[gn][f"{arm}|koniec"][:3]) if L[gn][f"{arm}|koniec"][3] > 1 else 0, KOL[arm]) for n, arm in (("std", "std"), ("×¼", "kand"), ("G", G))}, nm, w=330, h=250, minv=-0.5, maxv=0.2))
    k = a["eksploracyjnie"]["korelacja_blad_sukces"]
    h.append("</div><h2>Czy niższy błąd predykcji przekłada się na sukces? (eksploracyjnie)</h2><p>ρ Spearmana między względną zmianą błędu sondy zadaniowej (wobec t = 0) a Δ sukcesu (ramię − zamrożone), po jednostkach, światach i punktach t ≥ 5: wszystkie " + f"{k['wszystkie_zad']:.2f}" + f"; t ≤ 50: {k['do_50_zad']:.2f}; sonda nowego świata: {k['wszystkie_nowy']:.2f}; po światach: " + ", ".join(f"{NAZ[w]} {v:.2f}" for w, v in k["po_swiatach_zad"].items()) + "</p>")
    h.append("<h2>Zasoby</h2><pre>" + json.dumps(a["zasoby"], indent=1, ensure_ascii=False) + "</pre></body></html>")
    Path(wyj).write_text("".join(h))
    print("zapisano", wyj)


if __name__ == "__main__":
    main(sys.argv[1])
