"""E23: interaktywna wizualizacja: obraz → wewnętrzna reprezentacja → przewidywany ruch → rzeczywisty rezultat. python scripts/E23_html.py → to_human/E23_WIZUALIZACJA.html"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import E23 as V  # noqa: E402
from E23_zadania import jpg, rama  # noqa: E402

PIL = V.OUT / "pilot"
OPIS = {"V1": "V1 geometria", "V2": "V2 enkoder z ruchu", "V3": "V3 sieć i geometria", "V3S": "V3S sama sieć", "V2N": "V2N nadzorowany"}


def galeria(kam, seed=140):
    """Ten sam klocek w różnych warunkach, każdy rodzaj wzroku. Stan klocka stały i ustalony z góry (środek stołu, 35°)."""
    st, w, g = np.array([0.04, -0.20, 0.6]), V.PP.Pchanie(V.PR, seed=seed, lata=False), []
    t = V.puste(kam, seed); S = {k: V.wczytaj_siec(k, kam, seed) for k in ("V2", "V3", "V3S", "V2N")}
    for nw, war in V.WAR.items():
        c = V.kamera(V.PR, kam, war, seed + 1); w.reset(st); x = c.zdjecie(w); o = dict(war=nw, obraz=jpg(x), w={})
        for k in OPIS:
            z = V.Wzrok(k, c, t, S.get(k)); e = z(x)
            m = np.zeros(x.shape[:2], bool) if e is None else e["maska"]
            o["w"][k] = dict(maska=jpg(np.repeat(m.astype(np.uint8)[..., None] * 255, 3, 2), 50), rama=None if e is None else rama(z.geo, [e["x"], e["y"], e["kat"], *e["half"]]), blad=None if e is None else [round(v, 1) for v in V.blad(e, st)])
        g.append(o)
    return g


CSS = """*{box-sizing:border-box}body{font:16px/1.5 -apple-system,system-ui,sans-serif;color:#111827;background:#fff;max-width:1160px;margin:0 auto;padding:24px 16px}h1{font-size:28px;line-height:1.2;margin:0 0 8px}h2{font-size:20px;margin:36px 0 8px}p{max-width:74ch;margin:8px 0}.sek{display:flex;gap:16px;flex-wrap:wrap}.pan{flex:1 1 330px;min-width:0}.pan h3{font-size:15px;margin:0 0 6px}svg{width:100%;height:auto;display:block;border-radius:6px;background:#111827}.ster{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:12px 0}select,button{font:inherit;padding:7px 12px;border:1px solid #9ca3af;border-radius:6px;background:#fff;color:#111827;max-width:100%}button:hover{background:#f3f4f6}button:disabled{opacity:.4}:focus-visible{outline:3px solid #257de0;outline-offset:2px}.szary{color:#4b5563;font-size:14px}table{border-collapse:collapse;font-size:14px;width:100%}th,td{text-align:left;padding:6px 10px;border-bottom:1px solid #e5e7eb}td{font-variant-numeric:tabular-nums}.prz{overflow-x:auto}.leg span{display:inline-flex;align-items:center;gap:6px;margin-right:16px;font-size:14px}.leg i{width:22px;height:0;border-top:3px solid}"""
JS = """const P=__P__,G=__G__,q=i=>document.getElementById(i),L=(v,n=1)=>(v<0?'−':'')+Math.abs(v).toFixed(n).replace('.',',');let p=0,k=0,g=0;
const KR=[[0,2],[2,6],[6,4],[4,0],[1,3],[3,7],[7,5],[5,1],[0,1],[2,3],[4,5],[6,7]],ZN={obrot:'obrót w miejscu',przejscie:'wąskie przejście',przeszkoda:'ominięcie przeszkody'},KN={gora:'kamera nad stołem',nadgarstek:'kamera na nadgarstku'},OP=__O__;
const r=(R,c,d,w=1.6)=>R?KR.map(([a,b])=>`<line x1="${R[a][0]}" y1="${R[a][1]}" x2="${R[b][0]}" y2="${R[b][1]}" stroke="${c}" stroke-width="${w}" ${d?'stroke-dasharray="4 3"':''}/>`).join(''):'',ob=b=>`<image href="data:image/jpeg;base64,${b}" width="320" height="240"/>`;
function rys(){const Z=P[p],K=Z.kroki[k];q('nr').textContent=`Pchnięcie ${k+1} z ${Z.kroki.length}`;q('a').disabled=!k;q('b').disabled=k==Z.kroki.length-1;q('wyn').textContent=Z.wynik.sukces?'próba udana':Z.wynik.naruszenie?'porażka: naruszony zakaz':'porażka: cel nieosiągnięty';
let c=Z.strefy.map(s=>`<polygon points="${s.map(v=>v.join()).join(' ')}" fill="#dc2626" opacity=".45"/>`).join('')+(Z.cel?r(Z.cel,'#22c55e',0,1.2):`<polygon points="${Z.kolo.map(v=>v.join()).join(' ')}" fill="none" stroke="#22c55e" stroke-width="2"/>`);
const U=v=>(v||[]).map(x=>x.join()).join(' '),[A,B]=K.strzalka,st='<defs><marker id="g" markerWidth="6" markerHeight="6" refX="4" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#fb923c"/></marker></defs>',pk=K.punkt;
q('s1').innerHTML=ob(K.obraz);
q('s2').innerHTML=ob(K.obraz)+`<polygon points="${U(K.kontur)}" fill="none" stroke="#facc15" stroke-width="2"/>`+r(K.rama,'#f472b6',0,1.2);
q('s3').innerHTML=K.mapa?ob(K.mapa)+`<circle cx="${pk[0]}" cy="${pk[1]}" r="4" fill="#fff"/><line x1="${pk[0]}" y1="${pk[1]}" x2="${pk[0]+22*Math.cos(Math.atan2(pk[3],pk[2])/2)}" y2="${pk[1]-22*Math.sin(Math.atan2(pk[3],pk[2])/2)}" stroke="#fff" stroke-width="2"/>`:'<text x="160" y="120" text-anchor="middle" fill="#fff" font-size="13">ten wzrok nie używa sieci</text>';
q('s4').innerHTML=st+ob(K.obraz)+c+r(K.rama,'#f472b6')+r(K.rama_przew,'#60a5fa',1)+`<polygon points="${U(K.niepewnosc)}" fill="#22d3ee" fill-opacity=".35" stroke="#22d3ee" stroke-width="1.5"/>`+`<polyline points="${U(K.plan)}" fill="none" stroke="#60a5fa" stroke-width="2"/>`+K.plan.slice(1).map((v,i)=>`<circle cx="${v[0]}" cy="${v[1]}" r="3" fill="#60a5fa"/>`).join('')+`<line x1="${A[0]}" y1="${A[1]}" x2="${B[0]}" y2="${B[1]}" stroke="#fb923c" stroke-width="3" marker-end="url(#g)"/>`;
q('s5').innerHTML=ob(K.obraz_po)+c+r(K.rama_przew,'#60a5fa',1)+`<polygon points="${U(K.niepewnosc)}" fill="none" stroke="#60a5fa" stroke-dasharray="3 3"/>`+r(K.rama_po,'#f472b6')+`<polyline points="${U(K.tor)}" fill="none" stroke="#fff" stroke-width="2.5"/>`;
q('np').textContent=`±${L(K.niepewnosc_mm)} mm i ±${L(K.niepewnosc_st)}°`;const D=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])*1e3,E=(a,b)=>{let d=(a[2]-b[2])*180/Math.PI%180;d=(d+270)%180-90;return Math.abs(d)},w=(t,a,b)=>`<tr><th scope="row">${t}</th><td>${L(D(a,b))} mm</td><td>${L(E(a,b))}°</td></tr>`;
q('tab').innerHTML='<tr><th></th><th>położenie</th><th>kąt</th></tr>'+w('błąd oczu przed pchnięciem',K.widzi,K.prawda)+w('błąd oczu po pchnięciu',K.widzi_po,K.prawda_po)+w('błąd przewidywania ruchu',K.przewiduje,K.prawda_po);q('uk').textContent=K.ukryte.length?K.ukryte.map(v=>L(v,2)).join('; '):'brak'}
function gal(){const W=G[q('kg').value][q('wg').value];q('go').innerHTML=ob(W.obraz);q('gw').innerHTML=Object.entries(W.w).map(([k,e])=>`<div class="pan" style="flex-basis:240px"><h3>${OP[k]}</h3><svg viewBox="0 0 320 240" role="img" aria-label="${OP[k]}">${ob(e.maska)}${r(e.rama,'#f472b6',0,2)}</svg><p class="szary">${e.blad?`błąd ${L(e.blad[0])} mm i ${L(e.blad[1])}°`:'nie widzi klocka'}</p></div>`).join('')}
q('pr').innerHTML=P.map((Z,i)=>`<option value="${i}">${ZN[Z.zadanie]}, ${Z.tryb}, ${KN[Z.kam]}, ${Z.war}</option>`).join('');q('pr').onchange=e=>{p=+e.target.value;k=0;rys()};q('a').onclick=()=>{k--;rys()};q('b').onclick=()=>{k++;rys()};
q('kg').innerHTML=Object.keys(G).map(k=>`<option value="${k}">${KN[k]}</option>`).join('');q('wg').innerHTML=G.gora.map((w,i)=>`<option value="${i}">${w.war}</option>`).join('');q('kg').onchange=q('wg').onchange=gal;q('wg').value=4;rys();gal();"""

if __name__ == "__main__":
    Z = []
    for f in sorted(PIL.glob("wizualizacja_*.json")):
        Z += json.loads(f.read_text())
    G_ = {k: galeria(k) for k in ("gora", "nadgarstek")}
    H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E23: od obrazu do ruchu</title><style>{CSS}</style></head><body>
<h1>E23: od obrazu do ruchu</h1><p>Pilot techniczny z jednego ziarna, bez wniosków. Robot dostaje tylko zdjęcia z wirtualnej kamery. Prawdziwe położenie klocka służy wyłącznie do policzenia błędów.</p>
<div class="ster"><label for="pr">Próba</label><select id="pr"></select><button id="a">Poprzednie</button><button id="b">Następne</button><b id="nr" aria-live="polite"></b><span id="wyn"></span></div>
<div class="sek"><div class="pan"><h3>1. Surowy obraz</h3><svg id="s1" viewBox="0 0 320 240" role="img" aria-label="Zdjęcie z kamery"></svg></div><div class="pan"><h3>2. Kontur i dopasowana bryła</h3><svg id="s2" viewBox="0 0 320 240" role="img" aria-label="Kontur klocka"></svg></div><div class="pan"><h3>3. Co widzi sieć</h3><svg id="s3" viewBox="0 0 320 240" role="img" aria-label="Mapa sieci"></svg></div></div><br>
<div class="sek"><div class="pan"><h3>4. Plan i niepewność</h3><svg id="s4" viewBox="0 0 320 240" role="img" aria-label="Przewidywana trajektoria"></svg></div><div class="pan"><h3>5. Co się naprawdę stało</h3><svg id="s5" viewBox="0 0 320 240" role="img" aria-label="Zdjęcie po pchnięciu"></svg></div></div>
<p class="leg"><span><i style="border-color:#f472b6"></i>gdzie robot widzi klocek</span><span><i style="border-color:#facc15"></i>kontur</span><span><i style="border-color:#60a5fa;border-top-style:dashed"></i>gdzie się go spodziewa i plan 4 ruchów</span><span><i style="border-color:#22d3ee"></i>niepewność</span><span><i style="border-color:#9ca3af"></i>prawdziwy tor klocka (biały, tylko dla nas)</span><span><i style="border-color:#fb923c"></i>pchnięcie</span><span><i style="border-color:#22c55e"></i>cel</span><span><i style="border-color:#dc2626"></i>zakaz</span></p>
<div class="sek"><div class="pan prz"><table id="tab"></table></div><div class="pan"><p class="szary">Robot ocenia, że przewidywanie pierwszego ruchu ma błąd <span id="np"></span>.<br>Ukryte zmienne robota w tej chwili: <span id="uk"></span>.<br>Cel i strefy są narysowane na obrazie tylko dla nas; robot dostaje je jako współrzędne.</p></div></div>
<h2>Ten sam klocek, inne warunki</h2><p>Biały obszar to to, co dany wzrok uznał za przedmiot. Ramka to odczytane położenie.</p><div class="ster"><label for="kg">Kamera</label><select id="kg"></select><label for="wg">Warunki</label><select id="wg"></select></div>
<div style="max-width:420px"><div><h3 style="font-size:15px;margin:0 0 6px">Obraz</h3><svg id="go" viewBox="0 0 320 240" role="img" aria-label="Zdjęcie"></svg></div></div><br><div class="sek" id="gw"></div>
<script>{JS.replace("__P__", json.dumps(Z)).replace("__G__", json.dumps(G_, ensure_ascii=False)).replace("__O__", json.dumps(OPIS, ensure_ascii=False))}</script></body></html>"""
    Path("to_human/E23_WIZUALIZACJA.html").write_text(H); print(len(H) // 1024, "KB,", len(Z), "prób")
