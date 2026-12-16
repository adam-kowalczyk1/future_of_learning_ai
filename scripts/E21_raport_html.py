"""E21: raport wizualny (interaktywny). python scripts/E21_raport_html.py to_human/RAPORT_E21.html [katalog]"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E19_wizualizacje as V  # noqa: E402
import E20_raport_html as H20  # noqa: E402
from E17_3_raport_html import las  # noqa: E402
from E19_raport_html import CSS, pl  # noqa: E402

WYJ, KAT = Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else Path("logs/E21/bieg")
KOL = {"CREATE": "#257de0", "K1": "#f47230", "K2": "#00b894", "K4": "#f2a600", "F regresja": "#6a4ce2", "H": "#111827", "K0": "#6b7280"}
NAZ = {"K0": "bez osi (A)", "K1": "1 stała oś (B)", "K2": "2 stałe osie (C)", "K3": "3 stałe osie", "K4": "4 stałe osie (D)", "K6": "6 stałych osi", "CREATE": "CREATE (E)", "WYBÓR": "liczba wybrana po całym życiu", "F średnia": "średnia reszt (F)", "F regresja": "regresja reszt (F)", "G": "4 osie, przestawiony czas (G)", "H": "wyrocznia (H)"}
SC = {"S1": "S1: nic się nie zmienia", "S2": "S2: nachylenie", "S3": "S3: nachylenie i napęd", "S4": "S4: cztery właściwości", "S5a": "S5a: szum ×3", "S5b": "S5b: szum skorelowany", "S6": "S6: związek zerwany w połowie", "S7": "S7: nowy czynnik od połowy", "S8": "S8: powrót do nachyleń"}
WL = ["nachylenie x", "nachylenie y", "tarcie", "masa", "długość", "napęd"]
proc = lambda v: f"{v:+.0f}%".replace("-", "−")
przp = lambda v: f"{pl(v[0], 1)}% [{pl(v[1], 1)}; {pl(v[2], 1)}]"


def slupki_etap1():
    d = json.loads(Path("logs/E21/etap1.json").read_text())["warianty"]["szum i błąd nauczonego modelu, ruch"]
    w, s = 640, ['<svg viewBox="0 0 640 250" width="640" role="img" aria-label="Rozpoznawalność właściwości"><text x="0" y="16" class="t">Ile niepewności znika po 20 pchnięciach (z samego ruchu klocka)</text>']
    X = lambda v: 130 + 440 * v
    for q in (0, .25, .5, .75, 1):
        s.append(f'<line x1="{X(q)}" x2="{X(q)}" y1="28" y2="226" class="siatka"/><text x="{X(q)}" y="242" text-anchor="middle">{100 * q:.0f}%</text>')
    for i, (n, a, b) in enumerate(zip(WL, d["losowe"]["20"]["usuniete"], d["pod_jedna"]["20"])):
        y = 34 + 32 * i
        for j, (v, k, o) in enumerate(((a, "#257de0", "losowe"), (b, "#f47230", "dobrane pod tę właściwość"))):
            s.append(f'<rect x="{X(0)}" y="{y + 12 * j}" width="{440 * v:.1f}" height="10" rx="3" fill="{k}"><title>{n}, pchnięcia {o}: {100 * v:.0f}%</title></rect><text x="{X(v) + 5:.1f}" y="{y + 9 + 12 * j}" class="m">{100 * v:.0f}%</text>')
        s.append(f'<text x="122" y="{y + 15}" text-anchor="end">{n}</text>')
    return "".join(s) + "</svg>" + H20.legenda([("pchnięcia losowe", "#257de0", "solid"), ("pchnięcia dobrane pod jedną właściwość", "#f47230", "solid")])


def zmiany(g, arms, sc, tytul):
    """Zmiana błędu wobec K0 w % z przedziałem 95%."""
    W = [(NAZ[a], (g["sredni_blad"][a] if sc is None else g["po_scenariuszach"][a][sc]), KOL.get(a, "#9ca3af")) for a in arms if a in g["sredni_blad"]]
    s = las([(n, [v[0] / 100, v[1] / 100, v[2] / 100], k) for n, v, k in W], tytul, -0.4, 0.4, 0, "prawo", True, 540)
    return s.replace('x="165"', 'x="190"')


def zycia(n_zia=4):
    D = {}
    for s in SC:
        for f in sorted(glob.glob(str(KAT / f"{s}_1000_s*.json")))[:n_zia]:
            r = json.loads(Path(f).read_text())
            U, C = np.array(r["U"]).reshape(1000, -1), np.array(r["C"]).reshape(1000, -1)
            D.setdefault(s, {})[r["seed"]] = dict(
                zm=[WL[i] for i in r["zm"]], U=U[::5].round(2).T.tolist(), C=C[::5].round(2).T.tolist(), gp=r["granice_prawdziwe"], gr=r["granice_robota"], zd=r["zdarzenia"], K=r["K_koncowe"],
                kap=[[q[0], q[1], *[round(max(v, -1), 2) for v in q[2:]]] for q in r["kapital"][::5]])
    return D


JS = """<script>
const D=__D__,SC=__SC__,OS=['#257de0','#f47230','#00b894','#f2a600','#6a4ce2','#008a17'],WL=['#111827','#9ca3af','#b45309','#be185d'];
const q=i=>document.getElementById(i),X=t=>60+t*0.9,E=(a,b)=>a.toFixed(2).replace('.',',').replace('-','−')+(b||'');
function schody(v,y,k,w,d){let s='';for(let i=0;i<v.length;i++){s+=(i?'L':'M')+X(i*5).toFixed(1)+','+y(v[i]).toFixed(1)}return `<path d="${s}" fill="none" stroke="${k}" stroke-width="${w}" ${d?'stroke-dasharray="5 4"':''}/>`}
function rama(y0,h,t,os){return `<text x="0" y="${y0-10}" class="t">${t}</text>`+os.map(([v,l])=>`<line x1="60" x2="960" y1="${v}" y2="${v}" class="siatka"/><text x="54" y="${v+4}" text-anchor="end">${l}</text>`).join('')}
function rysuj(){const s=q('sc').value,z=q('zi').value,d=D[s][z];let h='';
 const y1=v=>190-Math.max(-0.5,Math.min(1.2,v))*110;
 h+=rama(40,0,'Dowody za nową osią (1 = próg przyjęcia)',[[y1(0),'0'],[y1(.5),'0,5']]);
 h+=`<line x1="60" x2="960" y1="${y1(1)}" y2="${y1(1)}" stroke="#374151" stroke-dasharray="6 4"/><text x="54" y="${y1(1)+4}" text-anchor="end">próg</text>`;
 for(const j of [0,1]){let p='',pk=null;d.kap.forEach(a=>{if(a.length<=2+j){pk=null;return}p+=(pk===a[1]?'L':'M')+X(a[0]).toFixed(1)+','+y1(a[2+j]).toFixed(1);pk=a[1]});h+=`<path d="${p}" fill="none" stroke="${j?'#9ca3af':'#257de0'}" stroke-width="2"/>`}
 const y2=v=>340-v*30;h+=rama(270,0,'Liczba osi w użyciu',[0,1,2].map(v=>[y2(v),v]));
 let p='M60,'+y2(0),k=0;d.zd.forEach(t=>{p+=`L${X(t)},${y2(k)}`;k++;p+=`L${X(t)},${y2(k)}`});p+=`L${X(1000)},${y2(k)}`;h+=`<path d="${p}" fill="none" stroke="#257de0" stroke-width="3"/>`;
 d.zd.forEach((t,i)=>{h+=`<circle cx="${X(t)}" cy="${y2(i+1)}" r="5" fill="#257de0"/><text x="${X(t)+9}" y="${y2(i+1)-7}">oś ${i+1}: pchnięcie ${t}</text>`});
 const y3=v=>440-v*38;h+=rama(398,0,'Prawdziwe właściwości świata (robot ich nie zna)',[[y3(1),'+1'],[y3(0),'0'],[y3(-1),'−1']]);
 d.U.forEach((v,i)=>h+=schody(v,y3,WL[i],2,i%2));
 d.zm.forEach((n,i)=>h+=`<line x1="${330+i*150}" x2="${352+i*150}" y1="384" y2="384" stroke="${WL[i]}" stroke-width="2" ${i%2?'stroke-dasharray="5 4"':''}/><text x="${358+i*150}" y="388">${n}</text>`);
 const y4=v=>562-v*20;h+=rama(520,0,'Wartości osi, które robot przypisał przeszłości (ocena na koniec życia)',[[y4(2),'+2'],[y4(0),'0'],[y4(-2),'−2']]);
 if(d.K)d.C.forEach((v,i)=>{h+=schody(v,y4,OS[i],2);h+=`<line x1="${500+i*80}" x2="${522+i*80}" y1="506" y2="506" stroke="${OS[i]}" stroke-width="3"/><text x="${528+i*80}" y="510">oś ${i+1}</text>`});else h+=`<text x="500" y="${y4(0)-8}" text-anchor="middle">robot nie utworzył żadnej osi</text>`;
 d.gp.forEach(t=>h+=`<line x1="${X(t)}" x2="${X(t)}" y1="636" y2="648" stroke="#111827" stroke-width="1.5"/>`);d.gr.forEach(t=>h+=`<line x1="${X(t)}" x2="${X(t)}" y1="652" y2="664" stroke="#257de0" stroke-width="1.5"/>`);
 h+='<text x="0" y="632" class="t">Chwile zmiany świata: czarne prawdziwe, niebieskie wykryte przez robota</text>';
 [0,200,400,600,800,1000].forEach(t=>h+=`<text x="${X(t)}" y="684" text-anchor="middle">${t}</text>`);h+='<text x="510" y="700" text-anchor="middle" class="m">pchnięcie w życiu robota</text><line id="kur" y1="50" y2="664" stroke="#374151" stroke-width="1" visibility="hidden"/>';
 q('zycie').innerHTML=h;q('opis').textContent=d.K?`Robot skończył życie z ${d.K} ${d.K==1?'osią':'osiami'}.`:'Robot skończył życie bez żadnej osi.'}
function zia(){const s=q('sc').value;q('zi').innerHTML=Object.keys(D[s]).map(z=>`<option>${z}</option>`).join('');rysuj()}
q('sc').innerHTML=Object.keys(D).map(s=>`<option value="${s}">${SC[s]}</option>`).join('');q('sc').value='S4';q('sc').onchange=zia;q('zi').onchange=rysuj;zia();
q('zycie').onmousemove=e=>{const b=q('zycie').getBoundingClientRect(),x=(e.clientX-b.left)*980/b.width,t=Math.round((x-60)/0.9),d=D[q('sc').value][q('zi').value],g=q('kur');if(t<0||t>=1000){q('dym').style.display='none';g.setAttribute('visibility','hidden');return}
 g.setAttribute('x1',x);g.setAttribute('x2',x);g.setAttribute('visibility','visible');const i=Math.min(199,Math.floor(t/5));let h=`<b>pchnięcie ${t}</b><br>osi: ${d.zd.filter(v=>v<t).length}`;const kp=d.kap.find(a=>a[0]>=t);if(t>=100&&kp&&kp.length>2)h+=`<br>dowody za kolejną: ${E(kp[2])}`;d.U.forEach((v,j)=>h+=`<br>${d.zm[j]}: ${E(v[i])}`);if(d.K)d.C.forEach((v,j)=>h+=`<br>oś ${j+1}: ${E(v[i])}`);
 const m=q('dym');m.innerHTML=h;m.style.display='block';m.style.left=Math.min(e.pageX+14,document.documentElement.scrollWidth-220)+'px';m.style.top=(e.pageY+14)+'px'};
q('zycie').onmouseleave=()=>{q('dym').style.display='none';q('kur').setAttribute('visibility','hidden')};
</script>"""


def znaczenie(s, n=6):
    """Podobieństwo wpływu każdej osi CREATE do wpływu prawdziwych właściwości: pierwsze ziarna z osiami, bez wybierania."""
    h, ile = [], 0
    for f in sorted(glob.glob(str(KAT / f"{s}_1000_s*.json"))):
        r = json.loads(Path(f).read_text())
        if "CREATE" not in r.get("interwencje", {}) or ile >= n:
            continue
        ile += 1
        C, zm = np.abs(np.array(r["interwencje"]["CREATE"]["cos"])), [WL[i] for i in r["zm"]]
        h.append(f"<table><tr><th>ziarno {r['seed']}</th>" + "".join(f"<th>{z}</th>" for z in zm) + "</tr>" + "".join(f"<tr><td>oś {i + 1}</td>" + "".join(f'<td style="text-align:center;background:rgba(37,125,224,{0.55 * v:.2f})">{pl(v)}</td>' for v in w) + "</tr>" for i, w in enumerate(C)) + "</table>")
    return "<div class='r'>" + "".join(h) + "</div>"


def zadania():
    f = KAT / "zadania" / "analiza.json"
    if not f.exists():
        return "<h2>Nowe czynności</h2><p>Ten etap nie był liczony, bo warunek wstępny (T1 i T2) nie został spełniony.</p>"
    a = json.loads(f.read_text())
    W = [(NAZ[x], a["sukces"][x], KOL.get(x, "#9ca3af")) for x in ("H", "K4", "K2", "K1", "CREATE", "F regresja", "K0")]
    h = ["<h2>Nowe czynności w nowych światach</h2><p>Sukces pierwszej próby: obrót, wąskie przejście, ominięcie przeszkody. Wagi zamrożone, 5 pchnięć rozpoznawczych. Przedziały 95% po ziarnach.</p><div class='r'>", H20.slupki(W, "Średnia ze światów S3 i S4", L=200)]
    h.append(las([(H20.ZAD[z], a["CREATE_K0_zadania"][z], KOL["CREATE"]) for z in H20.ZAD] + [("wszystkie (98,3%)", a["T4"]["roznica"], "#111827")], "CREATE minus robot bez osi", -0.2, 0.2, 0, "lewo") + "</div>")
    t = {}
    for s in ("S3", "S4"):
        for g in sorted(glob.glob(str(KAT / "zadania" / f"tory_{s}_s*.json")))[:1]:
            t[s] = json.loads(Path(g).read_text())
    if t:
        h.append('<h3>Prawdziwe przebiegi z symulacji</h3><p>Pierwsze ziarno, pierwszy nowy świat, pierwsza konfiguracja, bez wybierania udanych. Szary obrys: start, zielony: cel, czerwone: strefy zakazane, pomarańczowe kreski: pchnięcia.</p><p><button id="odtworz" style="font:inherit;padding:6px 14px">Odtwórz ruch</button></p>')
        dane, n, kl = [], 0, V.klocek
        for s, d in t.items():
            for z in H20.ZAD:
                h.append(f"<h3>{SC[s]}: {V.ZN[z]}</h3><div class='r'>")
                for x in ("CREATE", "K0", "K2", "H"):
                    q = d[f"{x}|{z}|0"]; hx, hy = q["half"]

                    def klocek(st, styl, a_=hx, b_=hy):
                        c, v = np.cos(st[2]), np.sin(st[2])
                        return f'<polygon points="{" ".join(f"{V.px(st[0] + u * c - w * v)},{V.py(st[1] + u * v + w * c)}" for u, w in ((a_, b_), (a_, -b_), (-a_, -b_), (-a_, b_)))}" {styl}/>'
                    V.klocek = klocek
                    o, K = V.scena(q, NAZ[x], KOL[x], n)
                    h.append(o); dane.append(dict(k=K, h=[hx, hy])); n += 1
                h.append("</div>")
        V.klocek = kl
        js = V.JS.replace("function wiel(p){", "function wiel(p,h){").replace("[[.03,.015],[.03,-.015],[-.03,-.015],[-.03,.015]]", "[[h[0],h[1]],[h[0],-h[1]],[-h[0],-h[1]],[-h[0],h[1]]]").replace("const K=T[e.dataset.n];", "const K=T[e.dataset.n].k;").replace("wiel(K[Math.min(i,K.length-1)])", "wiel(K[Math.min(i,K.length-1)],T[e.dataset.n].h)").replace("const SK=", "{const SK=").replace("</script>", "}</script>")
        h.append(js % (V.SK, V.X0, V.Y0, json.dumps(dane)))
    return "".join(h)


def rozwoj():
    """Diagnostyka eksploracyjna (Dopiski 4 i 5): wzrost reprezentacji, znaczenie osi, czekanie, działanie."""
    f, g = KAT / "rozwoj" / "analiza.json", KAT / "diagnoza" / "analiza.json"
    if not (f.exists() and g.exists()):
        return ""
    r, d = json.loads(f.read_text()), json.loads(g.read_text())
    h = ["<h2>Diagnostyka eksploracyjna: jak rosną zmienne i co z nich wynika</h2><p>Zapisana i policzona po poznaniu wyników głównych. Niczego nie potwierdza i nie zmienia werdyktów.</p>"]
    k = r["krzywa"]
    h.append("<h3>Liczba osi w czasie życia</h3>" + H20.legenda([(SC[s], c, "solid") for s, c in (("S1", "#6b7280"), ("S3", "#257de0"), ("S4", "#f47230"))]) + "<div class='r'>" + "".join(H20.linie([(s, c, [[v, v, v] for v in k[f"{s}_{b}"]["srednia"][::len(k[f"{s}_{b}"]["t"]) // 10]]) for s, c in (("S1", "#6b7280"), ("S3", "#257de0"), ("S4", "#f47230"))], k[f"S3_{b}"]["t"][::len(k[f"S3_{b}"]["t"]) // 10], f"Życie {b} pchnięć ({k[f'S3_{b}']['n']} ziaren)", 4, 0, w=440, h=260, xl="pchnięcia", pasy=False, fmt=0) for b in (1000, 4000)) + "</div><p>Krzywych nie wolno łączyć: długie życia uczą się co 200 pchnięć, krótkie co 50.</p>")
    z = r["przestrzen"]
    h.append("<h3>Czy da się odczytać prawdziwą właściwość z tego, co robot stworzył?</h3><p>Odczyt liniowy ze wszystkich osi naraz w 60 nowych światach (0 nic, 1 wszystko). Oś czysta: co najmniej 80% jej wpływu pochodzi z jednej właściwości.</p><div class='tw'><table><tr><th>świat i życie</th><th>właściwość</th><th>CREATE</th><th>wyrocznia</th><th>czyste osie CREATE</th></tr>" + "".join(f"<tr><td>{s}, {b}</td><td>{w}</td><td>{pl(v[0])}</td><td>{pl(z[f'{s}_{b}_H']['odczyt'][w][0])}</td><td>{100 * z[f'{s}_{b}_CREATE']['czystosc']['co_najmniej_0_8']:.0f}% z {z[f'{s}_{b}_CREATE']['czystosc']['osi']}</td></tr>" for s in ("S3", "S4") for b in (1000, 4000) for w, v in z[f"{s}_{b}_CREATE"]["odczyt"].items()) + "</table></div>")
    c = r["czekanie"]
    h.append("<h3>Na co robot czeka: na informację czy na pewność?</h3><p>Mediana liczby pchnięć. Informacja: od kiedy kandydat naprawdę pomaga w nowych światach. Potwierdzenie: ile potem trwa zebranie wymaganych dowodów.</p><div class='tw'><table><tr><th>oś</th><th>informacja</th><th>potwierdzenie</th><th>przyjęta / szukana</th></tr>" + "".join(f"<tr><td>{n}</td><td>{c[q]['informacja']:.0f}</td><td>{c[q]['potwierdzenie']:.0f}</td><td>{c[q]['przyjelo']} / {c[q]['szukalo']}</td></tr>" for n, q in (("S2, życie 1000, pierwsza", "S2_1000_os1"), ("S3, życie 1000, pierwsza", "S3_1000_os1"), ("S4, życie 1000, pierwsza", "S4_1000_os1"), ("S3, życie 4000, druga", "S3_4000_os2"), ("S4, życie 4000, druga", "S4_4000_os2"))) + "</table></div>")
    b = r["blizniaki"]["obie kolejności"]["roznica"]
    h.append("<h3>Czy pierwsza zmienna przyspiesza znalezienie następnej?</h3>" + las([("różnica (w lewo: szybciej)", [v / 400 for v in b], KOL["CREATE"])], "Pchnięcia do następnej osi: robot ze zmienną minus bez niej (1 = 400 pchnięć)", -0.5, 0.5, 0, "prawo") + f"<p>Różnica {b[0]:.0f} pchnięć [{b[1]:.0f}; {b[2]:.0f}]: nie widać przyspieszenia.</p>".replace("-", "−"))
    q = d["prawdziwa_dynamika"]["(0, 1)"]
    h.append("<h3>Skąd niepowodzenia w zadaniach?</h3><p>Ten sam planista, ale 16 najlepszych pomysłów sprawdzono w kopii symulatora (górna granica, robot tego nie ma).</p><div class='r'>" + H20.slupki([(NAZ[x], q["zwykly"][x], KOL[x]) for x in ("H", "CREATE", "K2", "K0", "K4")], "Plan z nauczonego modelu", L=200) + H20.slupki([(NAZ[x], q["prawda"][x], KOL[x]) for x in ("H", "CREATE", "K2", "K0", "K4")], "Plan sprawdzony w symulatorze", L=200) + "</div>")
    y = r["zadania_4000"]["sukces"]
    h.append("<h3>Działanie po 4000 pchnięć (12 ziaren)</h3>" + H20.slupki([(NAZ[x], y[x], KOL.get(x, "#9ca3af")) for x in ("H", "K2", "CREATE", "K3", "K4", "K0")], "Sukces pierwszej próby, S3 i S4", L=200))
    return "".join(h)


def main():
    a = json.loads((KAT / "analiza_1000.json").read_text())
    g, w = a["glowne"], Path("logs/E21/wstep.html")
    h = ["<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>E21 CREATE — raport</title>" + CSS + "<style>#dym{display:none;position:absolute;background:#fff;border:1px solid #9ca3af;padding:6px 10px;font-size:13px;pointer-events:none;box-shadow:0 2px 8px #0002}select{font:inherit;padding:4px 8px;margin-right:12px}</style></head><body><div id='dym'></div><h1>E21 CREATE: czy robot sam decyduje, ilu zmiennych potrzebuje?</h1>" + (w.read_text() if w.exists() else "")]
    h.append("<h2>Życie robota: jak powstają zmienne</h2><p>Wybierz świat i ziarno (cztery pierwsze, bez wybierania). Niebieska linia dowodów rośnie, gdy model z dodatkową osią lepiej przewiduje <b>przyszłe</b> pchnięcia. Szara: dowody za następną osią, zbierane z wyprzedzeniem. Przyjęcie wymaga też ostatniego zysku co najmniej 2%.</p><p><label>Świat: <select id='sc'></select></label><label>Ziarno: <select id='zi'></select></label><span id='opis'></span></p><svg id='zycie' viewBox='0 0 980 710' width='980' role='img' aria-label='Przebieg życia robota'></svg>")
    h.append(JS.replace("__D__", json.dumps(zycia())).replace("__SC__", json.dumps(SC, ensure_ascii=False)))
    f = lambda t: [t["zmiana_bledu"][0] / 100, t["zmiana_bledu"][1] / 100, t["zmiana_bledu"][2] / 100]
    h.append(f"<h2>Testy zapisane przed biegiem</h2><p>Zmiana błędu przewidywania w niewidzianych światach; w lewo znaczy lepiej. Przedziały 98,3%.</p>" + las([("T1: wobec braku osi", f(g["T1"]), KOL["CREATE"]), (f"T3: wobec {g['T3']['wobec']}", f(g["T3"]), KOL["K1"])], "CREATE, 1000 pchnięć", -0.3, 0.3, 0, "prawo", True) + f"<p>T2: zbędne osie w {a['T2']['zbedne']} z {a['T2']['z']} żyć bez ukrytych zmian. Werdykt CREATE: <b>{a['werdykt_CREATE']}</b>. T3: <b>{g['T3']['odczyt']}</b>.</p>")
    A = ["H", "WYBÓR", "CREATE", "K1", "K2", "K3", "K4", "K6", "F regresja", "F średnia", "G"]
    h.append("<h2>Wszyscy uczniowie: błąd wobec robota bez osi</h2><p>Średnia po 5, 10 i 20 pchnięciach rozpoznawczych. W lewo znaczy lepiej. Przedziały 95%.</p><div class='r'>" + zmiany(g, A, None, "Średnia z czterech światów S1–S4") + "".join(zmiany(g, A, s, SC[s]) for s in ("S1", "S2", "S3", "S4")) + "</div>")
    if "budzety" in a:
        B = list(a["budzety"])
        mx = lambda x, s: [[v for v in (a["budzety"][b]["sredni_blad"][x] if s is None else a["budzety"][b]["po_scenariuszach"][x][s])] for b in B]
        h.append("<h2>Im dłuższe życie, tym więcej dają osie</h2><p>Zmiana błędu w procentach wobec robota bez osi (0). Poniżej zera znaczy lepiej.</p>" + H20.legenda([(NAZ[x], KOL[x], "solid") for x in ("CREATE", "K1", "K2", "K4")]) + "<div class='r'>" + "".join(H20.linie([(x, KOL[x], mx(x, s)) for x in ("CREATE", "K1", "K2", "K4")], B, t, 40, -30, w=420, h=260, xl="pchnięcia w życiu", fmt=0) for s, t in ((None, "Średnia S1–S4"), ("S1", "S1: nic się nie zmienia"), ("S4", "S4: cztery właściwości"))) + "</div>")
    if "po_k" in a:
        h.append("<h2>Ile pchnięć potrzeba, żeby rozpoznać nowy świat?</h2><p>Zmiana błędu w procentach wobec robota bez osi po 1000 pchnięciach życia. Poniżej zera znaczy lepiej.</p>" + H20.legenda([(NAZ[x], KOL[x], "solid") for x in ("CREATE", "K1", "K2", "K4", "F regresja", "H")]) + "<div class='r'>" + "".join(H20.linie([(x, KOL[x], [[v for v in q] for q in a["po_k"][s][x]]) for x in ("CREATE", "K1", "K2", "K4", "F regresja", "H")], (0, 1, 2, 5, 10, 20), SC[s], 40, -40, w=420, h=260, xl="pchnięcia rozpoznawcze", pasy=False, fmt=0) for s in ("S1", "S2", "S3", "S4")) + "</div>")
    h.append("<h2>Ile osi utworzył robot?</h2><div class='tw'><table><tr><th>świat</th><th>0 osi</th><th>1 oś</th><th>2 osie</th><th>3 i więcej</th><th>średnio</th><th>mediana chwili pierwszej osi</th></tr>" + "".join(f"<tr><td>{SC[s]}</td>" + "".join(f"<td>{sum(1 for k in q['K'] if (k == j if j < 3 else k >= 3))}</td>" for j in range(4)) + f"<td>{pl(q['srednia'], 1)}</td><td>{int(np.median([z[0] for z in q['zdarzenia'] if z])) if any(q['zdarzenia']) else '–'}</td></tr>" for s, q in a["osie"].items()) + "</table></div>")
    d = KAT / "analiza_4000.json"
    if d.exists():
        b = json.loads(d.read_text())
        if "glowne" in b:
            h.append("<h2>Dłuższe życie: 4000 pchnięć (drugorzędne, 12 ziaren)</h2><div class='r'>" + zmiany(b["glowne"], A, None, "Średnia z S1, S3 i S4") + zmiany(b["glowne"], A, "S3", SC["S3"]) + zmiany(b["glowne"], A, "S4", SC["S4"]) + "</div><p>Liczba osi: " + "; ".join(f"{s}: {', '.join(map(str, q['K']))}" for s, q in b["osie"].items()) + ".</p>")
    h.append("<h2>Czy oś odpowiada właściwości świata?</h2><p>Podobieństwo wpływu osi na skutki pchnięć do wpływu prawdziwej właściwości: 0 żadne, 1 identyczne. Jedna oś często miesza kilka właściwości.</p><h3>S3</h3>" + znaczenie("S3") + "<h3>S4</h3>" + znaczenie("S4"))
    h.append("<h2>Które właściwości w ogóle da się rozpoznać?</h2>" + slupki_etap1())
    h.append(zadania())
    h.append(rozwoj())
    WYJ.write_text("".join(h) + "</body></html>")
    print("zapisano", WYJ, WYJ.stat().st_size)


if __name__ == "__main__":
    main()
