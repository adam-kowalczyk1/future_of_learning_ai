"""Jeden zbiorczy raport (E21, E22-0, E23, projekt E24). python scripts/NOC_raport_html.py [katalog E23] [wyjście]
Liczby wyłącznie z plików w logs/. Teksty wniosków: logs/NOC/teksty.json (pisane po obejrzeniu wyników)."""
import json
import sys
from pathlib import Path

KAT = Path(sys.argv[1] if len(sys.argv) > 1 else "logs/E23/bieg"); WYJ = Path(sys.argv[2] if len(sys.argv) > 2 else "to_human/RAPORT_ZBIORCZY_E21_E24.html")
J = lambda f: json.loads(Path(f).read_text()) if Path(f).exists() else None
A, ZAP = J(KAT / "analiza.json"), J(KAT / "zapis.json") or []
E21, E21Z, E21D, E21R = J("logs/E21/bieg/analiza_1000.json"), J("logs/E21/bieg/zadania/analiza.json"), J("logs/E21/bieg/diagnoza/analiza.json"), J("logs/E21/bieg/rozwoj/analiza.json")
ET = J("logs/DEMO/statystyka.json")
E22, E22W, E22S, E22K = J("logs/E22/diagnoza/analiza.json"), J("logs/E22/wybor/analiza.json"), J("logs/E22/diagnoza/sprawdzenie.json"), J("logs/E22/wybor/koszt.json")
TX = J("logs/NOC/teksty.json") or {}
t = lambda k: TX.get(k, f"<p class='szary'>[brak tekstu: {k}]</p>")
pl = lambda v, n=0: f"{v:.{n}f}".replace(".", ",").replace("-", "−")
p = lambda v, n=0: pl(100 * v, n) + "%"
pp = lambda v: ("+" if v[0] > 0 else "") + f"{pl(100 * v[0], 1)} p.p. [{pl(100 * v[1], 1)}; {pl(100 * v[2], 1)}]"
OP = {"V0": "V0: gotowe współrzędne", "V0s": "V0s: współrzędne ze stałym błędem", "V1": "V1: geometria", "V1s": "V1s: geometria dostrojona", "V2": "V2: sieć z samego ruchu", "V3": "V3: sieć i geometria", "V3S": "V3S: sama sieć", "V2N": "V2N: nauczyciel z symulatora", "V1 bez": "V1 bez samokalibracji", "V3 bez": "V3 bez samokalibracji"}


def slupki(tyt, W, mx=1.0, jedn="%", opis="", L=230, w=640, odn=None):
    """Poziome słupki z przedziałem 95%. W: [(nazwa, [śr, od, do], wyróżniony)]. Jedna barwa; wyróżniony pełny, reszta szara."""
    h = 34 + 30 * len(W) + 22; X = lambda v: L + (w - L - 64) * max(0, min(v / mx, 1)); f = (lambda v: pl(100 * v) + "%") if jedn == "%" else (lambda v: pl(v, 1) + jedn)
    s = [f'<figure><figcaption>{tyt}</figcaption><svg viewBox="0 0 {w} {h}" role="img" aria-label="{tyt}">']
    for i in range(5):
        v = mx * i / 4; s.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="8" y2="{h - 22}" class="siatka"/><text x="{X(v):.1f}" y="{h - 6}" text-anchor="middle" class="os">{f(v)}</text>')
    for i, (n, v, wyr) in enumerate(W):
        y = 14 + 30 * i; dl = max(X(v[0]) - L, 1); r = min(4, dl)
        s.append(f'<g class="zn" tabindex="0" data-o="{n}: {f(v[0])}, przedział 95%: {f(v[1])}–{f(v[2])}"><rect x="0" y="{y - 4}" width="{w}" height="28" fill="transparent"/><text x="{L - 10}" y="{y + 14}" text-anchor="end">{n}</text><path d="M{L},{y}h{dl - r:.1f}q{r},0 {r},{r}v{18 - 2 * r}q0,{r} -{r},{r}h-{dl - r:.1f}z" class="{"s1" if wyr else "s0"}"/><line x1="{X(v[1]):.1f}" x2="{X(v[2]):.1f}" y1="{y + 9}" y2="{y + 9}" class="prz"/><text x="{X(max(v[2], v[0])) + 7:.1f}" y="{y + 14}" class="war">{f(v[0])}</text></g>')
    if odn:
        s.append(f'<line x1="{X(odn[0]):.1f}" x2="{X(odn[0]):.1f}" y1="8" y2="{h - 22}" class="odn"/>')
    return "".join(s) + f"</svg>{f'<p class=szary>{opis}</p>' if opis else ''}</figure>"


def linie(tyt, S, xs, opis="", w=640, h=300, log=False, xop="", mx=1.0):
    """S: [(nazwa, klasa, [śr...], [od...], [do...])]; wartości w procentach."""
    import math
    L, R, T, B = 52, 128, 12, 42; q = (lambda x: math.log10(x)) if log else (lambda x: x); a, b = q(xs[0]), q(xs[-1]); X = lambda x: L + (w - L - R) * (q(x) - a) / (b - a); Y = lambda v: T + (h - T - B) * (1 - min(v / mx, 1))
    s = [f'<figure><figcaption>{tyt}</figcaption><svg viewBox="0 0 {w} {h}" role="img" aria-label="{tyt}">']
    for i in range(5):
        v = mx * i / 4; s.append(f'<line x1="{L}" x2="{w - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="siatka"/><text x="{L - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" class="os">{p(v)}</text>')
    for x in xs:
        s.append(f'<text x="{X(x):.1f}" y="{h - 22}" text-anchor="middle" class="os">{x}</text>')
    s.append(f'<text x="{(L + w - R) / 2}" y="{h - 4}" text-anchor="middle" class="os">{xop}</text>'); kon = sorted([[Y(v[2][-1]), v[0]] for v in S])
    for i in range(1, len(kon)):
        kon[i][0] = max(kon[i][0], kon[i - 1][0] + 16)
    for n, k, v, lo, hi in S:
        s.append(f'<polygon points="{" ".join(f"{X(x):.1f},{Y(a_):.1f}" for x, a_ in zip(xs, lo))} {" ".join(f"{X(x):.1f},{Y(a_):.1f}" for x, a_ in reversed(list(zip(xs, hi))))}" class="{k} pole"/><polyline points="{" ".join(f"{X(x):.1f},{Y(a_):.1f}" for x, a_ in zip(xs, v))}" class="{k} lin"/>' + "".join(f'<circle cx="{X(x):.1f}" cy="{Y(a_):.1f}" r="5" class="{k} kr zn" tabindex="0" data-o="{n}, {x}: {p(a_)}"/>' for x, a_ in zip(xs, v)) + f'<text x="{w - R + 12}" y="{next(z for z, m in kon if m == n) + 4:.1f}">{n}</text>')
    return "".join(s) + f"</svg>{f'<p class=szary>{opis}</p>' if opis else ''}</figure>"


def tab(gl, W, opis=""):
    return f"<div class='tw'><table>{f'<caption>{opis}</caption>' if opis else ''}<tr>" + "".join(f"<th scope='col'>{x}</th>" for x in gl) + "</tr>" + "".join("<tr>" + "".join((f"<th scope='row'>{x}</th>" if i == 0 else f"<td>{x}</td>") for i, x in enumerate(w)) + "</tr>" for w in W) + "</table></div>"


def cieplo(D, wier, kol, nk):
    """Tabela udziałów: jeden odcień, ciemniejszy = więcej; liczba zawsze widoczna."""
    k = lambda v: f"<td class='c' style='--v:{v[0]:.2f}' title='{p(v[0])} [{p(v[1])}; {p(v[2])}]'>{p(v[0])}</td>"
    return "<div class='tw'><table class='cieplo'><tr><th></th>" + "".join(f"<th scope='col'>{n}</th>" for n in nk) + "</tr>" + "".join(f"<tr><th scope='row'>{n}</th>" + "".join(k(D[z][r]) for r in kol) + "</tr>" for z, n in wier) + "</table></div>"


def e23():
    S, h = A["sukces"], []
    g = lambda kom, L, wyr: [(OP[r], S[f"{kom} {r}"], r in wyr) for r in L if f"{kom} {r}" in S]
    h.append(slupki("Sukces pierwszej próby: znany wygląd", g("D", ["V0", "V0s", "V1", "V1s", "V3", "V3S", "V2", "V2N"], ("V3",)), opis=f"Nowe światy, trzy zadania, {A['n']} ziaren, po 24 próby na ziarno. Kreska: przedział 95%. Niebieski: główny system."))
    h.append(slupki("Sukces pierwszej próby: nowy wygląd (światło, barwy, materiał, owal)", g("N", ["V1", "V1s", "V3", "V3S", "V2", "V2N"], ("V3",)), opis="Te same światy. Klocek, którego robot nie widzi, liczy się jako porażka."))
    h.append(slupki("Sukces pierwszej próby: przestawiona kamera", g("K", ["V3", "V3 bez", "V1", "V1 bez"], ("V3", "V1")), opis="Niebieski: z samokalibracją. Szary: bez niej. Samokalibracja zabiera ok. 220 z 1000 interakcji."))
    W = [A[k]["werdykt"] for k in ("W1", "W2", "W3", "W4")]
    v = [tab(["Pytanie zapisane przed pomiarem", "Wynik [przedział 98,75%]", "Próg", "Werdykt"], [
        ["W1. Robot patrzący kamerą działa nie gorzej niż z gotowymi współrzędnymi", pp(A["W1"]["roznica"]), "dolna granica powyżej −5 p.p.", W[0]],
        ["W2. Sieć widzi w nowych warunkach lepiej niż dostrojona geometria", pp(A["W2"]["roznica"]), "co najmniej +10 p.p.", W[1]],
        ["W3. Samokalibracja usuwa fałszywe zmienne", pp(A["W3"]["roznica"]), "co najmniej +20 p.p.", W[2]],
        ["W4. Robot trafnie mówi, co się zmieniło", f"{p(A['W4']['trafnie'][0], 1)} [{p(A['W4']['trafnie'][1], 1)}; {p(A['W4']['trafnie'][2], 1)}]", "dolna granica co najmniej 70%", W[3]]])]
    od = cieplo(A["odczyt_dobrze"], [("D", "jak w dzieciństwie"), ("światło", "nowe światło"), ("barwa", "nowe barwy i materiały"), ("kształt", "nowe kształty"), ("N", "wszystko naraz"), ("K", "przestawiona kamera, bez samokalibracji")], ["V1", "V1s", "V3", "V3S", "V2", "V2N"], ["V1", "V1s", "V3", "V3S", "V2", "V2N"])
    ks = tab(["Kształt", "V1s", "V3", "V3S"], [[n, *[p(A["odczyt_ksztalt"][k][r]) for r in ("V1s", "V3", "V3S")]] for k, n in (("owal", "owal"), ("trojkat", "trójkąt"), ("szesciokat", "sześciokąt"))])
    kn = linie("Dobre odczyty a różnica barwy klocka i stołu", [(r, k, [x for x in A["odczyt_a_kontrast"][r]], [x for x in A["odczyt_a_kontrast"][r]], [x for x in A["odczyt_a_kontrast"][r]]) for r, k in (("V1s", "k2"), ("V3", "k1"))], [1, 2, 3, 4], "1: prawie ta sama barwa, 4: bardzo różna. Zestaw „nowe barwy i materiały”.", xop="różnica barwy, od małej do dużej")
    kz = ""
    if A.get("krzywa"):
        xs = [x for x in (10, 50, 100, 250, 500, 990) if f"{x}x2" in A["krzywa"]]
        if len(xs) > 2:
            m = lambda a, i: [A["krzywa"][f"{x}x2"][a][i] for x in xs]; n = min(A["krzywa"][f"{x}x2"]["n"] for x in xs)
            kz = "<div class='r'>" + "".join(linie(f"Ile interakcji trzeba, żeby nauczyć się widzieć: {nz}", [(r, k, m(f"{z} {r}", 0), m(f"{z} {r}", 1), m(f"{z} {r}", 2)) for r, k in (("V3", "k1"), ("V3S", "k2"))], xs, f"Dobre odczyty, {n} ziaren, 2 zdjęcia na interakcję.", log=True, xop="własne interakcje") for z, nz in (("D", "znany wygląd"), ("N", "nowy wygląd"))) + "</div>"
            pary = [x for x in xs if f"{x}x10" in A["krzywa"]]
            kz += tab(["Interakcje", "V3, 2 zdjęcia", "V3, 10 zdjęć", "V3S, 2 zdjęcia", "V3S, 10 zdjęć"], [[x, *[p(A["krzywa"][f"{x}x{k}"][f"N {r}"][0]) for r in ("V3", "V3S") for k in (2, 10)]] for x in pary], "Nowy wygląd: czy pomaga więcej zdjęć tej samej sceny?")
    Z = A["W3"]["zycia_z_osia"]
    os3 = slupki("Życia z fałszywą zmienną, choć w świecie nic się nie zmienia", [("kamera stoi, bez samokalibracji", Z["S1 bez"], False), ("kamera stoi, z samokalibracją", Z["S1 z"], False), ("kamera przestawiana, bez", Z["S1 ruch bez"], False), ("kamera przestawiana, z samokalibracją", Z["S1 ruch z"], True)], opis="Prawidłowa wartość: 0%.", L=290)
    zm = tab(["Co się naprawdę zmieniło", "wszystko trafnie", "kamera", "ramię", "przedmiot", "fizyka", "„nie wiem”"], [[k, p(q["trafnie"]), *[p(q[a]) for a in ("kamera", "ramię", "przedmiot", "fizyka", "nie_wiem")]] for k, q in A["W4"]["wg_zmiany"].items()], "Jak często robot wskazuje daną przyczynę")
    C = A["czas_ms"]; kk = [r for r in ("V0", "V1", "V1s", "V3", "V3S", "V2")]
    ko = tab(["Wersja", "oczy, na zdjęcie", "plan ruchu", "pamięć wzroku"], [[OP[r], f"{pl(C[f'D {r}']['oczy'])} ms" if r != "V0" else "–", f"{pl(C[f'D {r}']['plan'])} ms", "0,52 MB" if r in ("V3", "V3S", "V2") else "–"] for r in kk], "Mediany, jeden rdzeń, przy pięciu procesach naraz. Czas rysowania zdjęć pominięty.")
    return dict(wyniki="<div class='r'>" + "".join(h) + "</div>", werdykty=v[0], odczyt=od, ksztalt=ks, kontrast=kn, krzywa=kz, osie=os3, zmiany=zm, koszt=ko)


def etapy():
    if not ET:
        return ""
    xs = [x for x in ET["etapy"] if x]; g = lambda i: [ET["sukces"][str(x)][i] for x in xs]
    return "<div class='r'>" + linie("Cały robot: sukces pierwszej próby po kolejnych interakcjach", [("sukces", "k1", g(0), g(1), g(2))], xs, f"{ET['ziaren']} ziaren, {ET['prob_na_etap']} prób na etap, znany wygląd, oczy V1. Pole: przedział 95%. Pomiar eksploracyjny.", log=True, xop="własne interakcje (skala logarytmiczna)") + f"<div>{t('etapy')}</div></div>"


def e22():
    d = E22["drabina"]; n = {"obecny": "nic (obecny robot)", "stała": "stały błąd", "oceniona": "sam ocenia błąd", "idealna wielkość": "prawdziwa wielkość", "pełna": "prawdziwy skutek"}
    h = slupki("E22: sukces, gdy robot zna o pierwszym ruchu…", [(n[k], d["sukces"][k], k == "oceniona") for k in n], opis="24 ziarna, światy już wcześniej oglądane. Dwa ostatnie wiersze używają symulatora i są tylko górną granicą.")
    h += tab(["Co robot wie o błędzie", "sukces", "złamany zakaz", "skończyły się ruchy"], [[n[k], p(E22S[k]["sukces"]), p(E22S[k]["naruszenie"]), p(E22S[k]["w_tym_na_limicie_pchniec"])] for k in n])
    w = ""
    if E22W and "proby" in E22W:
        q = E22W["proby"]; KT = ["obecny", "prosta statystyka", "wielkość oceniona", "kierunek oceniony", "ranking", "wielkość idealna", "kierunek idealny", "pierwszy ruch", "weryfikacja 16"]; NK = dict(zip(KT, ["obecny planista", "prosta statystyka", "oceniona wielkość błędu", "oceniony kierunek błędu", "ranking z własnych pomyłek", "idealna wielkość", "idealny kierunek", "prawdziwy pierwszy ruch", "symulator sprawdza 16"]))
        w = slupki("E22: wybór spośród tych samych 16 propozycji", [(NK[k], q["sukces"][k], k in ("wielkość oceniona", "kierunek oceniony", "ranking")) for k in KT], opis="Niebieskie: wiedza z 1000 własnych pchnięć. Ostatnie cztery korzystają z symulatora (górna granica).")
    return "<div class='r'>" + h.replace("</figure>", "</figure><div class='kol'>", 1) + "</div>" + w + "</div>"


def e21():
    Z, N_ = E21Z["sukces"], {"H": "H: zna właściwości świata", "CREATE": "CREATE: sam tworzy zmienne", "K1": "1 stała zmienna", "F regresja": "prosta statystyka", "K0": "bez zmiennej", "K2": "2 stałe zmienne", "K4": "4 stałe zmienne"}
    h = slupki("E21: sukces pierwszej próby w nowych światach", [(N_[k], Z[k], k == "CREATE") for k in N_], opis="24 ziarna, 1728 prób na robota.")
    k = E21R["krzywa"]; s = []
    xs = [0, 500, 1000, 1500, 2000, 2500, 3000, 3500, 4000]
    import numpy as np
    S = [(nz, kl, *[[float(f(np.array(k[f"{sc}_4000"]["zycia"])[:, x // 50])) / 4 for x in xs] for f in (lambda v: v.mean(), lambda v: v.min(), lambda v: v.max())]) for sc, nz, kl in (("S1", "nic się nie zmienia", "k3"), ("S3", "2 właściwości", "k1"), ("S4", "4 właściwości", "k2"))]
    g = linie("E21: ile zmiennych utworzył robot", S, xs, "Średnia z 12 żyć; pole od najmniejszej do największej liczby.", xop="własne pchnięcia")
    for i, v in ((4, "4"), (3, "3"), (2, "2"), (1, "1"), (0, "0")):
        g = g.replace(f'class="os">{p(i / 4)}</text>', f'class="os">{v}</text>')
    import re
    g = re.sub(r'data-o="([^"]+): (\d+)%"', lambda m: f'data-o="{m[1]} pchnięć: średnio {pl(int(m[2]) / 25, 1)}"', g)
    return "<div class='r'>" + h + g + "</div>"


CSS = """:root{color-scheme:light;--t:#fff;--a:#191919;--b:#5c5c5c;--l:#e4e4e4;--p:#f5f6f8;--s1:#257de0;--s0:#b4bac4;--k2:#f47230;--k3:#00b894}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--t:#191919;--a:#efefef;--b:#a8a8a8;--l:#3a3a3a;--p:#242424;--s1:#338ced;--s0:#666d78;--k2:#e76624;--k3:#00a888}}
*{box-sizing:border-box}body{font:16px/1.6 -apple-system,system-ui,sans-serif;color:var(--a);background:var(--t);max-width:1180px;margin:0 auto;padding:28px 18px 80px}h1{font-size:30px;line-height:1.2;margin:0 0 6px;text-wrap:balance}h2{font-size:23px;margin:52px 0 10px;line-height:1.3;text-wrap:balance}h3{font-size:17px;margin:26px 0 6px}p,li{max-width:74ch}p{margin:10px 0}li{margin:4px 0}
.szary{color:var(--b);font-size:14px;margin:6px 0}.r{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:26px 34px;align-items:start;margin:16px 0}figure{margin:0}.r>*,.ob>*{min-width:0}figcaption{font-weight:600;font-size:15px;margin-bottom:4px}svg{width:100%;height:auto;display:block;font:13px -apple-system,system-ui,sans-serif}svg text{fill:var(--a)}svg .os{fill:var(--b);font-size:12px}.siatka{stroke:var(--l)}.s1{fill:var(--s1)}.s0{fill:var(--s0)}.prz{stroke:var(--a);stroke-width:1.5}.odn{stroke:var(--b);stroke-width:1.5;stroke-dasharray:6 4}.war{font-weight:600}
.k1{--c:var(--s1)}.k2{--c:var(--k2)}.k3{--c:var(--k3)}.lin{fill:none;stroke:var(--c);stroke-width:2;stroke-linejoin:round}.pole{fill:var(--c);opacity:.12}.kr{fill:var(--c);stroke:var(--t);stroke-width:2}.zn:focus{outline:none}.zn:focus-visible{outline:2px solid var(--s1)}
table{border-collapse:collapse;font-size:14.5px;width:100%}caption{text-align:left;color:var(--b);padding:0 0 6px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--l);vertical-align:top}td{font-variant-numeric:tabular-nums}.tw{overflow-x:auto;margin:14px 0}.cieplo td{background:color-mix(in srgb,var(--s1) calc(var(--v)*55%),var(--t));text-align:center}.cieplo th{white-space:nowrap}
.odp{background:var(--p);padding:18px 22px;border-radius:8px;margin:18px 0}.odp h3:first-child{margin-top:0}nav{margin:14px 0 0;display:flex;flex-wrap:wrap;gap:4px 16px}nav a{color:var(--s1);white-space:nowrap}a{color:var(--s1)}
#dym{position:fixed;pointer-events:none;background:var(--a);color:var(--t);padding:6px 10px;border-radius:6px;font-size:13px;max-width:280px;display:none;z-index:9}
.ster{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:12px 0}select,button{font:inherit;padding:7px 12px;border:1px solid var(--b);border-radius:6px;background:var(--t);color:var(--a);max-width:100%}button:disabled{opacity:.4}:focus-visible{outline:3px solid var(--s1);outline-offset:2px}.ob{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px}.ob h4{font-size:14px;margin:0 0 4px}.ob svg{border-radius:6px;background:#111827}.leg{display:flex;flex-wrap:wrap;gap:4px 18px;font-size:14px;margin:12px 0}.leg span{display:inline-flex;align-items:center;gap:6px}.leg i{width:22px;border-top:3px solid}"""
JS = """const P=__P__,q=i=>document.getElementById(i),L=(v,n=1)=>(v<0?'−':'')+Math.abs(v).toFixed(n).replace('.',','),d_=q('dym');
document.querySelectorAll('.zn').forEach(e=>{const f=x=>{const r=e.getBoundingClientRect();d_.textContent=e.dataset.o;d_.style.display='block';d_.style.left=Math.min((x&&x.clientX||r.left)+12,innerWidth-290)+'px';d_.style.top=((x&&x.clientY||r.top)+14)+'px'};e.onmousemove=f;e.onfocus=()=>f();e.onmouseleave=e.onblur=()=>d_.style.display='none'});
const KR=[[0,2],[2,6],[6,4],[4,0],[1,3],[3,7],[7,5],[5,1],[0,1],[2,3],[4,5],[6,7]],ZN={obrot:'obrót w miejscu',przejscie:'wąskie przejście',przeszkoda:'ominięcie przeszkody'},KO={D:'znany wygląd',N:'nowy wygląd',K:'przestawiona kamera'};let p=0,k=0;
const r=(R,c,d,w=1.6)=>R?KR.map(([a,b])=>`<line x1="${R[a][0]}" y1="${R[a][1]}" x2="${R[b][0]}" y2="${R[b][1]}" stroke="${c}" stroke-width="${w}" ${d?'stroke-dasharray="4 3"':''}/>`).join(''):'',ob=b=>`<image href="data:image/jpeg;base64,${b}" width="320" height="240"/>`,U=v=>(v||[]).map(x=>x.join()).join(' '),wy=Z=>Z.wynik.sukces?'udana':Z.wynik.naruszenie?'porażka: złamany zakaz lub klocek zgubiony':'porażka: skończyły się ruchy';
function rys(){const Z=P[p],K=Z.kroki[k];q('nr').textContent=`Ruch ${k+1} z ${Z.kroki.length}`;q('a').disabled=!k;q('b').disabled=k==Z.kroki.length-1;q('wyn').textContent='Próba '+wy(Z);
const c=Z.strefy.map(s=>`<polygon points="${U(s)}" fill="#dc2626" opacity=".45"/>`).join('')+(Z.cel?r(Z.cel,'#22c55e',0,1.2):`<polygon points="${U(Z.kolo)}" fill="none" stroke="#22c55e" stroke-width="2"/>`),[A,B]=K.strzalka,pk=K.punkt,st='<defs><marker id="g" markerWidth="6" markerHeight="6" refX="4" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#fb923c"/></marker></defs>';
q('s1').innerHTML=ob(K.obraz);q('s2').innerHTML=ob(K.obraz)+(K.widoczny?`<polygon points="${U(K.kontur)}" fill="none" stroke="#facc15" stroke-width="2"/>`+r(K.rama,'#f472b6',0,1.2):'<rect y="100" width="320" height="40" fill="#111827"/><text x="160" y="125" text-anchor="middle" style="fill:#fff">robot nie widzi klocka</text>');
q('s3').innerHTML=K.mapa?ob(K.mapa)+`<circle cx="${pk[0]}" cy="${pk[1]}" r="4" fill="#fff"/>`:'<text x="160" y="120" text-anchor="middle" style="fill:#fff">ta wersja nie używa sieci</text>';
q('s4').innerHTML=st+ob(K.obraz)+c+r(K.rama,'#f472b6')+r(K.rama_przew,'#60a5fa',1)+`<polygon points="${U(K.niepewnosc)}" fill="#22d3ee" fill-opacity=".3" stroke="#22d3ee" stroke-width="1.5"/><polyline points="${U(K.plan)}" fill="none" stroke="#60a5fa" stroke-width="2"/><line x1="${A[0]}" y1="${A[1]}" x2="${B[0]}" y2="${B[1]}" stroke="#fb923c" stroke-width="3" marker-end="url(#g)"/>`;
q('s5').innerHTML=ob(K.obraz_po)+c+r(K.rama_przew,'#60a5fa',1)+r(K.rama_po,'#f472b6')+`<polyline points="${U(K.tor)}" fill="none" stroke="#fff" stroke-width="2.5"/>`;
const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])*1e3,E=(a,b)=>{let d=((a[2]-b[2])*180/Math.PI%180+270)%180-90;return Math.abs(d)},w=(t,a,b)=>`<tr><th scope="row">${t}</th><td>${L(D(a,b))} mm</td><td>${L(E(a,b))}°</td></tr>`;
q('tb').innerHTML='<tr><th></th><th>położenie</th><th>kąt</th></tr>'+w('błąd oczu',K.widzi,K.prawda)+w('błąd przewidywania ruchu',K.przewiduje,K.prawda_po)+`<tr><th scope="row">tyle błędu robot się spodziewał</th><td>${L(K.niepewnosc_mm)} mm</td><td>${L(K.niepewnosc_st)}°</td></tr>`}
function lista(){const f=q('fi').value;q('pr').innerHTML=P.map((Z,i)=>[Z,i]).filter(([Z])=>f=='w'||(f=='u')==Z.wynik.sukces).map(([Z,i])=>`<option value="${i}">${Z.tryb}, ${KO[Z.komorka]}, ${ZN[Z.zadanie]}, świat ${Z.swiat+1}: ${Z.wynik.sukces?'udana':'porażka'}</option>`).join('');if(q('pr').value!==''){p=+q('pr').value;k=0;rys()}}
if(P.length){q('fi').onchange=lista;q('pr').onchange=e=>{p=+e.target.value;k=0;rys()};q('a').onclick=()=>{k--;rys()};q('b').onclick=()=>{k++;rys()};lista()}"""

if __name__ == "__main__":
    B = e23(); pan = lambda i, n: f'<div><h4>{n}</h4><svg id="s{i}" viewBox="0 0 320 240" role="img" aria-label="{n}"></svg></div>'
    pod = f"""<div class="ster"><label for="fi">Pokaż</label><select id="fi"><option value="w">wszystkie</option><option value="u">udane</option><option value="p">porażki</option></select><label for="pr">Próba</label><select id="pr"></select><button id="a">Poprzedni ruch</button><button id="b">Następny ruch</button><b id="nr" aria-live="polite"></b><span id="wyn"></span></div>
<div class="ob">{pan(1, "1. Surowe zdjęcie")}{pan(2, "2. Co robot uznał za klocek")}{pan(3, "3. Mapa sieci")}{pan(4, "4. Plan i spodziewany błąd")}{pan(5, "5. Co się naprawdę stało")}<div class="tw"><table id="tb"></table></div></div>
<p class="leg"><span><i style="border-color:#f472b6"></i>gdzie robot widzi klocek</span><span><i style="border-color:#facc15"></i>kontur</span><span><i style="border-color:#60a5fa;border-top-style:dashed"></i>gdzie się go spodziewa</span><span><i style="border-color:#22d3ee"></i>spodziewany błąd</span><span><i style="border-color:#9ca3af"></i>prawdziwy tor (biały, tylko dla nas)</span><span><i style="border-color:#fb923c"></i>pchnięcie</span><span><i style="border-color:#22c55e"></i>cel</span><span><i style="border-color:#dc2626"></i>zakaz</span></p>""" if ZAP else "<p>Brak zapisu prób.</p>"
    H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Czy robot widzi, przewiduje i działa po 1000 interakcji? Raport E21–E24</title><style>{CSS}</style></head><body><div id="dym" role="tooltip"></div>
<h1>Czy robot widzi, przewiduje i działa po 1000 własnych interakcji?</h1>{t("wstep")}<nav><a href="#etapy">Ile doświadczenia</a><a href="#proby">Prawdziwe próby</a><a href="#e23">E23: wzrok</a><a href="#e22">E22: własne błędy</a><a href="#e21">E21: własne zmienne</a><a href="#e24">E24: projekt</a><a href="#zle">Wyniki negatywne</a></nav>
<section class="odp">{t("odpowiedz")}</section><h2>Co robot wyuczył, a co zaprogramowaliśmy</h2>{t("wyuczone")}<h2>Co najbardziej ogranicza generalizację</h2>{t("ograniczenia")}
<h2 id="etapy">Ile doświadczenia potrzeba</h2>{etapy()}
<h2 id="proby">Prawdziwe próby z symulacji</h2>{t("proby")}{pod}
<h2 id="e23">E23: robot patrzy kamerą</h2>{t("e23")}{B["werdykty"]}{B["wyniki"]}<h3>Jak dobrze różne oczy widzą w nowych warunkach</h3>{t("odczyt")}{B["odczyt"]}<div class="r"><div>{B["kontrast"]}</div><div><h3 style="margin-top:0">Nieznane kształty</h3>{B["ksztalt"]}</div></div>
<h3>Ile trzeba, żeby nauczyć się widzieć</h3>{t("krzywa")}{B["krzywa"]}<h3>Samokalibracja i fałszywe zmienne</h3>{t("osie")}<div class="r"><div>{B["osie"]}</div><div>{t("samokalibracja")}</div></div><h3>Czy robot wie, co się zmieniło?</h3>{t("zmiany")}{B["zmiany"]}<h3>Czas i pamięć</h3>{B["koszt"]}
<h2 id="e22">E22: czy robot zna własne błędy i umie z tego skorzystać?</h2>{t("e22")}{e22()}{t("e22plan")}
<h2 id="e21">E21: czy robot sam tworzy potrzebne pojęcia?</h2>{t("e21")}{e21()}{t("e21b")}
<h2 id="e24">E24: projekt odkrywania własnego ciała</h2>{t("e24")}<h2 id="zle">Wyniki negatywne, błędy i ograniczenia</h2>{t("zle")}{t("pliki")}
<script>{JS.replace("__P__", json.dumps(ZAP))}</script></body></html>"""
    WYJ.write_text(H); print(WYJ, len(H) // 1024, "KB")
