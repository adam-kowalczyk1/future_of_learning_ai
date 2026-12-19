"""E27_RESULTS.html z plików: logs/E27/wizualizacja.json (prawdziwe przebiegi MuJoCo), e27_1, analiza.json, analiza2.json."""
import json
from pathlib import Path

import numpy as np

K = Path(__file__).resolve().parents[2] / "logs/E27"; W = json.loads((K / "wizualizacja.json").read_text()); A = json.loads((K / "analiza.json").read_text()); B = json.loads((K / "analiza2.json").read_text()) if (K / "analiza2.json").exists() else {}
# błąd względem odległości od dzieciństwa (12 robotów, N = 1000), przedziały co 25 mm
bins = np.arange(0, 301, 25); krz = {}
for nm in ("M1", "M5", "M0", "M3"):
    E_, D_ = [], []
    for f in sorted((K / "e27_1").glob("s*_n1000.json")):
        q = json.loads(f.read_text())
        if q["seed"] > 11:
            continue
        for t in ("T0", "T3"):
            E_ += q["modele"][nm][t]["bledy"]; D_ += q["odleglosc"][t]["czubek"]
    E_, D_ = np.array(E_), np.array(D_); krz[nm] = [round(float(np.median(E_[(D_ >= a) & (D_ < a + 25)])), 1) if ((D_ >= a) & (D_ < a + 25)).sum() >= 10 else None for a in bins[:-1]]
DANE = dict(w=W, krz=krz, bins=bins[:-1].tolist(), a1=A["e27_1"], a2=A["e27_2"], b=B)
H = """<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>E27: robot poznaje własne ciało</title><style>
:root{color-scheme:light;--t:#191919;--m:#666;--g:#e6e6e6;--p:#fff;--k:#f6f6f4;--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac;--s0:#9c9c9c}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--t:#efefef;--m:#9c9c9c;--g:#333;--p:#191919;--k:#222;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b;--s0:#7a7a7a}}
body{font:16px/1.55 system-ui,sans-serif;color:var(--t);background:var(--p);max-width:1040px;margin:0 auto;padding:24px 16px}h1{font-size:1.55rem;line-height:1.25}h2{font-size:1.15rem;margin-top:2.2rem}
.k{background:var(--k);border-radius:8px;padding:12px 14px;margin:10px 0}.g2{display:grid;grid-template-columns:1fr 1fr;gap:14px}@media(max-width:700px){.g2{grid-template-columns:1fr}}
svg{width:100%;height:auto;display:block}svg text{font-size:11px;fill:var(--m)}.os{stroke:var(--g)}.leg{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:.88rem;margin:6px 0}.leg i{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px;vertical-align:-1px}
button,select{font:inherit;padding:4px 10px;border-radius:6px;border:1px solid var(--g);background:var(--p);color:var(--t)}input[type=range]{width:100%}table{border-collapse:collapse;width:100%;font-size:.92rem}td,th{padding:4px 8px;border-bottom:1px solid var(--g);text-align:right}th:first-child,td:first-child{text-align:left}
.tip{position:fixed;pointer-events:none;background:var(--p);border:1px solid var(--g);border-radius:6px;padding:4px 8px;font-size:.85rem;display:none}</style></head><body>
<h1>E27: czy robot poznał własne ciało?</h1>
<p>Wszystko poniżej pochodzi z zapisanych przebiegów symulacji MuJoCo (ramię SO-ARM100) i plików wyników. Nic tu nie jest animacją pokazową. Robot 0, chyba że napisano inaczej. Pełny raport: <a href="E27_FINAL_REPORT.md">E27_FINAL_REPORT.md</a>.</p>
<div class="k" id="kluczowe"></div>
<h2>1. Prawdziwy ruch ramienia i przewidywania modeli</h2>
<p>Szare linie: ramię w kolejnych chwilach ruchu (bark, łokieć, nadgarstek, czubek), z symulacji. Na końcu ruchu: prawdziwy czubek (czarny), przewidywania modeli (kolory) i linia błędu. Koło wokół przewidywania: niepewność modelu (rozrzut kopii).</p>
<div><select id="zestaw"><option value="ruchy_w_pudelku">ruchy w obszarze dzieciństwa</option><option value="ruchy_poza">ruchy poza obszarem dzieciństwa</option><option value="zmiana">po zmianie ciała: przedramię +10%</option></select> <select id="ruch"></select> <button id="graj">▶ odtwórz</button></div>
<input type="range" id="czas" min="0" max="39" value="39"><div class="leg" id="legr"></div><div class="g2"><svg id="gora" viewBox="0 0 400 320" role="img" aria-label="Widok z góry"></svg><svg id="bok" viewBox="0 0 400 320" role="img" aria-label="Widok z boku"></svg></div>
<div id="opisr" style="font-size:.9rem;color:var(--m)"></div>
<h2>2. Poznana i prawdziwa przestrzeń robocza</h2><p>Niebieskie: gdzie czubek był w dzieciństwie (1000 ruchów, co trzeci punkt). Szare: punkty egzaminu, czyli przestrzeń osiągalna bezpiecznie.</p><div class="g2"><svg id="pg" viewBox="0 0 400 320" role="img" aria-label="Przestrzeń z góry"></svg><svg id="pb" viewBox="0 0 400 320" role="img" aria-label="Przestrzeń z boku"></svg></div>
<h2>3. Błąd poza zbadanym obszarem</h2><p>Mediana błędu przewidywania czubka w zależności od odległości od najbliższego punktu z dzieciństwa. 12 robotów, 1000 ruchów dzieciństwa, egzaminy T0 i T3.</p><div class="leg" id="leg3"></div><svg id="ods" viewBox="0 0 640 300" role="img" aria-label="Błąd a odległość"></svg>
<h2>4. Czy model wie, czego nie wie?</h2><p>Każdy punkt to jedno ustawienie spoza obszaru dzieciństwa (T3, robot 0). Oś pozioma: niepewność modelu, oś pionowa: prawdziwy błąd (skale logarytmiczne).</p><div class="g2"><svg id="n1" viewBox="0 0 400 300" role="img" aria-label="Niepewność MLP"></svg><svg id="n2" viewBox="0 0 400 300" role="img" aria-label="Niepewność łańcucha"></svg></div>
<h2>5. Zmiana ciała: przed, tuż po i po adaptacji</h2><p>Błąd przewidywania skutku polecenia (mm) po k interakcjach z nowym ciałem, średnio z 12 robotów. Wybierz rodzaj zmiany.</p><select id="zm"></select><div class="leg" id="leg5"></div><svg id="adapt" viewBox="0 0 640 300" role="img" aria-label="Adaptacja"></svg><div id="wykr" style="font-size:.9rem"></div>
<h2>6. Wybór eksperymentów przy poznawaniu ciała (E27.3)</h2><div id="e3"></div>
<h2>7. Od wiedzy do działania: sięganie do celu (E27.5, E27.6)</h2><div id="e5"></div>
<div class="tip" id="tip"></div>
<script>const D=__DANE__;
const ns='http://www.w3.org/2000/svg',el=(t,a,p)=>{const e=document.createElementNS(ns,t);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
const KOL={'MLP':'var(--s2)','łańcuch':'var(--s1)','łańcuch przed adaptacją':'var(--s2)','łańcuch po 25 (Ł nowe)':'var(--s1)','MLP po 25 (okno 20)':'var(--s3)'};
const tip=document.getElementById('tip');function pokaz(e,t){tip.style.display='block';tip.textContent=t;tip.style.left=(e.clientX+12)+'px';tip.style.top=(e.clientY+12)+'px'}document.addEventListener('mouseout',e=>{if(e.target.tagName=='circle')tip.style.display='none'});
const b=D.w.przestrzen.baza;const G=p=>[200+(p[0]-b[0])*0.38,160-(p[1]-b[1])*0.38];const S=p=>[60+Math.hypot(p[0]-b[0],p[1]-b[1])*0.55,250-(p[2]-b[2])*0.55];
function siatka(s,f){el('line',{x1:0,x2:400,y1:f([b[0],b[1],0])[1],y2:f([b[0],b[1],0])[1],class:'os'},s)}
function rysujRuch(){const z=document.getElementById('zestaw').value,L=z=='zmiana'?D.w.zmiana_ciala.ruchy:D.w[z],i=+document.getElementById('ruch').value||0,r=L[i],t=Math.min(+document.getElementById('czas').value,r.tor.length-1);
 for(const [id,f] of [['gora',G],['bok',S]]){const s=document.getElementById(id);s.innerHTML='';el('text',{x:6,y:14},s).textContent=id=='gora'?'z góry (x, y)':'z boku (odległość od osi, wysokość)';if(id=='bok')el('line',{x1:0,x2:400,y1:270,y2:270,class:'os'},s);
  for(let k=0;k<=t;k+=3){const q=r.tor[k].map(f);el('polyline',{points:q.map(p=>p.join(',')).join(' '),fill:'none',stroke:'var(--s0)','stroke-opacity':k==t?1:0.25,'stroke-width':k==t?3:1.5},s)}
  if(t==r.tor.length-1){const c=f(r.czubek);for(const m in r.przewidywania){const p=f(r.przewidywania[m]);el('line',{x1:c[0],y1:c[1],x2:p[0],y2:p[1],stroke:KOL[m],'stroke-width':1.5},s);el('circle',{cx:p[0],cy:p[1],r:Math.max(3,r.niepewnosc[m]*0.55),fill:'none',stroke:KOL[m],'stroke-dasharray':'3 2'},s);el('circle',{cx:p[0],cy:p[1],r:4,fill:KOL[m]},s)}el('circle',{cx:c[0],cy:c[1],r:4.5,fill:'var(--t)'},s)}}
 if(t==r.tor.length-1){document.getElementById('opisr').textContent=Object.keys(r.przewidywania).map(m=>m+': błąd '+Math.hypot(...r.przewidywania[m].map((v,j)=>v-r.czubek[j])).toFixed(1)+' mm, niepewność '+r.niepewnosc[m]+' mm').join(' · ')}else document.getElementById('opisr').textContent='ruch trwa: '+(t*0.03).toFixed(2)+' s'}
function zestaw(){const z=document.getElementById('zestaw').value,L=z=='zmiana'?D.w.zmiana_ciala.ruchy:D.w[z];const s=document.getElementById('ruch');s.innerHTML=L.map((_,i)=>'<option value='+i+'>ruch '+(i+1)+'</option>').join('');document.getElementById('legr').innerHTML='<span><i style="background:var(--t)"></i>prawdziwy czubek</span>'+Object.keys(L[0].przewidywania).map(m=>'<span><i style="background:'+KOL[m]+'"></i>'+m+'</span>').join('');document.getElementById('czas').max=L[0].tor.length-1;document.getElementById('czas').value=L[0].tor.length-1;rysujRuch()}
['zestaw'].forEach(i=>document.getElementById(i).onchange=zestaw);['ruch','czas'].forEach(i=>document.getElementById(i).oninput=rysujRuch);
document.getElementById('graj').onclick=()=>{const c=document.getElementById('czas');let t=0;const h=setInterval(()=>{c.value=t;rysujRuch();if(++t>+c.max)clearInterval(h)},60)};zestaw();
for(const [id,f] of [['pg',G],['pb',S]]){const s=document.getElementById(id);el('text',{x:6,y:14},s).textContent=id=='pg'?'z góry':'z boku';for(const p of D.w.przestrzen.osiagalna){const q=f(p);el('circle',{cx:q[0],cy:q[1],r:2,fill:'var(--s0)','fill-opacity':0.5},s)}for(const p of D.w.przestrzen.dziecinstwo){const q=f(p);el('circle',{cx:q[0],cy:q[1],r:2,fill:'var(--s1)','fill-opacity':0.6},s)}}
function linie(id,xs,ser,ymax,xl,yl){const s=document.getElementById(id);s.innerHTML='';const X=x=>60+x/xs[xs.length-1]*560,Y=y=>270-Math.min(y,ymax)/ymax*250;for(let v=0;v<=ymax;v+=ymax/4){el('line',{x1:60,x2:620,y1:Y(v),y2:Y(v),class:'os'},s);el('text',{x:54,y:Y(v)+4,'text-anchor':'end'},s).textContent=Math.round(v)}xs.forEach((x,i)=>{if(i%2==0)el('text',{x:X(x),y:288,'text-anchor':'middle'},s).textContent=x});el('text',{x:620,y:298,'text-anchor':'end'},s).textContent=xl;el('text',{x:60,y:12},s).textContent=yl;
 for(const [n,c,v] of ser){const p=v.map((y,i)=>y==null?null:[X(xs[i]),Y(y)]).filter(q=>q);el('polyline',{points:p.map(q=>q.join(',')).join(' '),fill:'none',stroke:c,'stroke-width':2},s);v.forEach((y,i)=>{if(y!=null){const q=el('circle',{cx:X(xs[i]),cy:Y(y),r:4,fill:c},s);q.onmousemove=e=>pokaz(e,n+': '+y+' przy '+xs[i])}})}}
const K3={'M1':['MLP (bez wiedzy o ciele)','var(--s2)'],'M5':['łańcuch, kolejność odkryta (M5)','var(--s1)'],'M3':['suma kanałów i par (M3)','var(--s3)'],'M0':['najbliżsi sąsiedzi (M0)','var(--s0)']};
document.getElementById('leg3').innerHTML=Object.values(K3).map(v=>'<span><i style="background:'+v[1]+'"></i>'+v[0]+'</span>').join('');linie('ods',D.bins,Object.keys(K3).map(k=>[K3[k][0],K3[k][1],D.krz[k]]),200,'mm odległości od dzieciństwa','mediana błędu, mm');
for(const [id,m,c] of [['n1','MLP','var(--s2)'],['n2','łańcuch','var(--s1)']]){const s=document.getElementById(id),q=D.w.egzamin_T3[m],lx=v=>60+(Math.log10(Math.max(v,0.1))+1)/4*320,ly=v=>270-(Math.log10(Math.max(v,0.3))+0.5)/3.5*250;el('text',{x:60,y:12},s).textContent=m+': błąd (pion) i niepewność (poziom), mm';[1,10,100].forEach(v=>{el('line',{x1:60,x2:380,y1:ly(v),y2:ly(v),class:'os'},s);el('text',{x:54,y:ly(v)+4,'text-anchor':'end'},s).textContent=v;el('text',{x:lx(v),y:288,'text-anchor':'middle'},s).textContent=v});
 q.blad.forEach((e,i)=>{const p=el('circle',{cx:lx(q.niepewnosc[i]),cy:ly(e),r:2.5,fill:c,'fill-opacity':0.6},s);p.onmousemove=ev=>pokaz(ev,'błąd '+e+' mm, niepewność '+q.niepewnosc[i]+' mm')})}
const K5={'zamrożony':'var(--s0)','okno5':'var(--s4)','kontekst':'var(--s3)','od zera':'var(--s5)','Ł nowe':'var(--s1)','Ł kontekst':'var(--s2)'},Z=D.a2.krzywe;const zs=document.getElementById('zm');zs.innerHTML=Object.keys(Z).map(z=>'<option>'+z+'</option>').join('');
document.getElementById('leg5').innerHTML=Object.keys(K5).map(k=>'<span><i style="background:'+K5[k]+'"></i>'+k+'</span>').join('');
function adapt(){const z=zs.value,ks=['0','1','5','10','25','50','100'];const s=document.getElementById('adapt');s.innerHTML='';const X=i=>60+i/6*560,ym=Math.max(30,...Object.keys(K5).filter(k=>k!='od zera').map(k=>Math.max(...ks.map(x=>Z[z][k][x]['T0 akcja'][0])))),Y=y=>270-Math.min(y,ym)/ym*250;
 for(let v=0;v<=ym;v+=ym/4){el('line',{x1:60,x2:620,y1:Y(v),y2:Y(v),class:'os'},s);el('text',{x:54,y:Y(v)+4,'text-anchor':'end'},s).textContent=Math.round(v)}ks.forEach((k,i)=>el('text',{x:X(i),y:288,'text-anchor':'middle'},s).textContent=k);el('text',{x:620,y:298,'text-anchor':'end'},s).textContent='interakcje z nowym ciałem';
 for(const k in K5){const v=ks.map(x=>Z[z][k][x]['T0 akcja'][0]);el('polyline',{points:v.map((y,i)=>X(i)+','+Y(y)).join(' '),fill:'none',stroke:K5[k],'stroke-width':2},s);v.forEach((y,i)=>{const p=el('circle',{cx:X(i),cy:Y(y),r:4,fill:K5[k]},s);p.onmousemove=e=>pokaz(e,k+': '+y.toFixed(1)+' mm po '+ks[i])})}
 const w=D.a2.wykrycie[z],dg=D.a2.diagnoza[z];document.getElementById('wykr').innerHTML='Wykrycie (CUSUM): '+w.wykryto+' z '+w.n+' robotów, mediana po '+(w.mediana_interakcji??'–')+' interakcjach. Diagnoza: '+Object.entries(dg.wskazania).map(e=>e[0]+' '+e[1]).join(', ')+'. „od zera” poza skalą do ok. 50 interakcji.'}
zs.onchange=adapt;adapt();
function tab(id,nag,wiersze){document.getElementById(id).innerHTML='<table><tr>'+nag.map(h=>'<th>'+h+'</th>').join('')+'</tr>'+wiersze.map(w=>'<tr>'+w.map(c=>'<td>'+c+'</td>').join('')+'</tr>').join('')+'</table>'}
const f=v=>v?v[0].toFixed(1)+' ['+v[1].toFixed(1)+'; '+v[2].toFixed(1)+']':'–';
if(D.b.e27_3&&D.b.e27_3.opis){const o=D.b.e27_3.opis,N={A:'losowe ruchy',B:'największy błąd',C:'niezgoda zespołu',D:'postęp uczenia',E:'rozstrzyganie hipotez o ciele',F:'niezgoda ważona celami',G:'plan D-optymalny (struktura od człowieka)'};tab('e3',['Reguła','MLP T3 po 50','MLP T3 po 100','łańcuch T3 po 50','łańcuch T3 po 100'],Object.keys(o).map(g=>[N[g]||g,f(o[g]['50']['MLP T3']),f(o[g]['100']['MLP T3']),f(o[g]['50']['łańcuch T3']),f(o[g]['100']['łańcuch T3'])]))}
if(D.b.e27_5&&D.b.e27_5.opis){const o=D.b.e27_5.opis,N={A:'los',Bc:'CMA-ES na prawdziwych próbach',C:'plan zamrożonym modelem',D:'plan + douczanie po próbie',Fj:'lokalny Jacobian (Broyden)',G:'prawdziwa kinematyka (uprzywilejowane)',D6:'E27.6: eksperyment pod zamiar',B6:'E27.6: eksperyment pod wiedzę ogólną',C6:'E27.6: eksperyment pod postęp',E6:'E27.6: pod zamiar, bez douczania',F6:'E27.6: pod zamiar, wyniki podmienione'};tab('e5',['Reguła','dzieciństwo','cele (z 8)','w obszarze (z 4)','poza (z 4)','błąd modelu T3 po'],Object.keys(o).sort().map(k=>{const [n,g]=k.split(' ');return [N[g]||g,n,f(o[k].cele),f(o[k].cele_w_pudelku),f(o[k].cele_poza),f(o[k].model_T3_po)]}))}
const P=D.a1.opis['1000'];document.getElementById('kluczowe').innerHTML='<b>12 robotów, 1000 ruchów dzieciństwa.</b> Błąd w obszarze dzieciństwa (T0) / poza nim (T3): MLP '+P.M1.T0[0].toFixed(1)+' / '+P.M1.T3[0].toFixed(1)+' mm; łańcuch z odkrytą kolejnością (M5) '+P.M5.T0[0].toFixed(1)+' / '+P.M5.T3[0].toFixed(1)+' mm; prawdziwa kinematyka '+P.B0.T0[0].toFixed(1)+' / '+P.B0.T3[0].toFixed(1)+' mm. Kolejność przegubów odkryta u '+P.M5.kolejnosc_trafiona+' z '+P.M5.n+' robotów. Klasę „łańcuch obrotowy” podał człowiek.';
</script></body></html>"""
(Path(__file__).resolve().parent / "E27_RESULTS.html").write_text(H.replace("__DANE__", json.dumps(DANE, ensure_ascii=False))); print("ok", (Path(__file__).resolve().parent / "E27_RESULTS.html").stat().st_size // 1024, "KB")
