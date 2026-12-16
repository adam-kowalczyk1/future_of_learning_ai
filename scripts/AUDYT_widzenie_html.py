"""Audyt widzenia: strona „świat oczami robota”. python scripts/AUDYT_widzenie_html.py → to_human/AUDYT_WIDZENIA.html"""
import json
from pathlib import Path

D = json.loads(Path("logs/AUDYT/widzenie.json").read_text())
CSS = """*{box-sizing:border-box}body{font:16px/1.5 -apple-system,system-ui,sans-serif;color:#111827;background:#fff;max-width:1120px;margin:0 auto;padding:24px 16px}h1{font-size:28px;line-height:1.2;margin:0 0 8px}h2{font-size:20px;margin:36px 0 8px}p{max-width:72ch;margin:8px 0}
.sek{display:flex;gap:16px;flex-wrap:wrap}.pan{flex:1 1 460px;min-width:0}.pan h3{font-size:15px;margin:0 0 6px}.pan img{width:100%;height:auto;display:block;border-radius:6px;background:#4b4b46}svg{width:100%;display:block}.rob{background:#0b0f14;border-radius:6px}.rob text{fill:#e5e7eb;font-size:11px}
.ster{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:12px 0}select{max-width:100%}select,button{font:inherit;padding:7px 12px;border:1px solid #9ca3af;border-radius:6px;background:#fff;color:#111827}button:hover{background:#f3f4f6}button.wl{background:#111827;color:#fff}button:disabled{opacity:.4}:focus-visible{outline:3px solid #257de0;outline-offset:2px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:6px 10px;border-bottom:1px solid #e5e7eb;vertical-align:top}td.l{font-variant-numeric:tabular-nums;white-space:nowrap}.prz{overflow-x:auto}.szary{color:#4b5563;font-size:14px}.bar text{fill:#111827;font-size:12px}"""
JS = """const D=__D__,q=i=>document.getElementById(i),L=(v,n=2)=>(v<0?'−':'')+Math.abs(v).toFixed(n).replace('.',','),Z={obrot:'obrót w miejscu',przejscie:'wąskie przejście',przeszkoda:'ominięcie przeszkody'};let p=0,k=0,f='przed';
const X=x=>(x+.16)*1500,Y=y=>(-.10-y)*1500,st=a=>a*180/Math.PI;
function kl(s,h,o){const c=Math.cos(s[2]),n=Math.sin(s[2]);return `<polygon points="${[[1,1],[1,-1],[-1,-1],[-1,1]].map(([a,b])=>X(s[0]+a*h[0]*c-b*h[1]*n).toFixed(1)+','+Y(s[1]+a*h[0]*n+b*h[1]*c).toFixed(1)).join(' ')}" ${o}/>`}
function rys(){const P=D.proby[p],K=P.kroki[k],h=P.half,c=P.cel;q('nr').textContent=`Pchnięcie ${k+1} z ${P.kroki.length}`;q('w').disabled=!k;q('n').disabled=k==P.kroki.length-1;
q('foto').src='data:image/jpeg;base64,'+K['obraz_'+f];document.querySelectorAll('[data-f]').forEach(b=>{b.classList.toggle('wl',b.dataset.f==f);b.setAttribute('aria-pressed',b.dataset.f==f)});
let s='';c.zakazane.forEach(z=>{const y1=Math.min(z[3],-.1),y0=Math.max(z[2],-.29);s+=`<rect x="${X(z[0])}" y="${Y(y1)}" width="${(z[1]-z[0])*1500}" height="${(y1-y0)*1500}" fill="#dc2626" opacity=".55"/>`});
if(c.promien)s+=`<circle cx="${X(c.start[0])}" cy="${Y(c.start[1])}" r="${c.promien*1500}" fill="none" stroke="#dc2626" stroke-dasharray="5 4"/>`;
s+=c.kat==null?`<circle cx="${X(c.poz[0])}" cy="${Y(c.poz[1])}" r="${c.tol_mm*1.5}" fill="none" stroke="#22c55e" stroke-width="2"/>`:kl([c.poz[0],c.poz[1],c.kat],h,'fill="none" stroke="#22c55e" stroke-width="2"');
const w=K.widzi,a=w[2]+K.akcja[0],u=[Math.cos(a),Math.sin(a)],n=[-u[1],u[0]],b=[w[0]+K.akcja[1]*n[0],w[1]+K.akcja[1]*n[1]],A=[b[0]-.05*u[0],b[1]-.05*u[1]],B=[b[0]+(K.akcja[2]-.03)*u[0],b[1]+(K.akcja[2]-.03)*u[1]];
s+=kl(w,h,'fill="none" stroke="#f9fafb" stroke-width="2"')+`<circle cx="${X(w[0])}" cy="${Y(w[1])}" r="4" fill="#f9fafb"/><line x1="${X(w[0])}" y1="${Y(w[1])}" x2="${X(w[0]+.022*Math.cos(w[2]))}" y2="${Y(w[1]+.022*Math.sin(w[2]))}" stroke="#f9fafb" stroke-width="2"/>`;
s+=kl(K.przewidywany_stan,h,'fill="none" stroke="#60a5fa" stroke-width="2" stroke-dasharray="6 4"')+`<line x1="${X(A[0])}" y1="${Y(A[1])}" x2="${X(B[0])}" y2="${Y(B[1])}" stroke="#fb923c" stroke-width="3" marker-end="url(#g)"/>`;
if(f=='po')s+=kl(K.widzi_po,h,'fill="#f9fafb" fill-opacity=".25" stroke="#f9fafb" stroke-width="2"');
q('mapa').innerHTML='<defs><marker id="g" markerWidth="7" markerHeight="7" refX="5" refY="3" orient="auto"><path d="M0,0L6,3L0,6z" fill="#fb923c"/></marker></defs>'+s;
const N=['położenie x','położenie y','kierunek pchnięcia, cos','kierunek pchnięcia, sin','ustawienie klocka, cos 2φ','ustawienie klocka, sin 2φ','punkt styku','długość pchnięcia'];
q('bary').innerHTML=N.map((t,i)=>{const v=K.wejscie[i],y=14+i*24,x=Math.max(-1.1,Math.min(1.1,v))*110;return `<text x="178" y="${y+5}" text-anchor="end">${t}</text><line x1="310" x2="310" y1="${y-9}" y2="${y+11}" stroke="#9ca3af"/><rect x="${310+Math.min(0,x)}" y="${y-6}" width="${Math.abs(x)}" height="13" fill="#257de0"/><text x="450" y="${y+5}" text-anchor="end">${L(v)}</text>`}).join('');
const o=K.przewiduje,e=K.skutek,r=(t,a,b,c)=>`<tr><th scope="row">${t}</th><td class="l">${a}</td><td class="l">${b}</td><td class="l">${c}</td></tr>`;
q('licz').innerHTML='<tr><th></th><th>do przodu</th><th>w bok</th><th>obrót</th></tr>'+r('robot przewiduje',L(o[0]*1e3,1)+' mm',L(o[1]*1e3,1)+' mm',L(st(o[2]),1)+'°')+r('robot widzi po pchnięciu',L(e[0]*1e3,1)+' mm',L(e[1]*1e3,1)+' mm',L(st(e[2]),1)+'°');
const d=K.prawda;q('poz').innerHTML='<tr><th></th><th>x</th><th>y</th><th>kąt</th></tr>'+r('odczyt robota',L(w[0]*1e3,1)+' mm',L(w[1]*1e3,1)+' mm',L(st(w[2]),1)+'°')+r('prawda w symulatorze (nie dla robota)',L(d[0]*1e3,1)+' mm',L(d[1]*1e3,1)+' mm',L(st(d[2]),1)+'°');
q('nie').textContent=Object.entries(P.nieznane).map(([a,b])=>a+' '+L(b,a=='napęd'||a.startsWith('dł')?2:1)+(a.startsWith('nach')?'°':'×')).join(', ');q('c').textContent=K.ukryte.length?K.ukryte.map(v=>L(v)).join('; '):'robot nie utworzył żadnej zmiennej';
q('wyn').textContent=P.wynik.sukces?'próba udana':P.wynik.naruszenie?'porażka: naruszony zakaz':'porażka: cel nieosiągnięty'}
q('pr').innerHTML=D.proby.map((P,i)=>`<option value="${i}">${Z[P.zadanie]}, świat z ${P.scenariusz.startsWith('S3')?'dwiema':'czterema'} ukrytymi właściwościami</option>`).join('');q('pr').onchange=e=>{p=+e.target.value;k=0;rys()};q('w').onclick=()=>{k--;rys()};q('n').onclick=()=>{k++;rys()};document.querySelectorAll('[data-f]').forEach(b=>b.onclick=()=>{f=b.dataset.f;rys()});p=1;q('pr').value=1;rys();"""
dz = D["dziecinstwo"]
lic = lambda v, n=2: f"{v:.{n}f}".replace("-", "−").replace(".", ",")
wier = "".join("<tr><td class='l'>" + str(i + 1) + "</td><td class='l'>" + "; ".join(lic(v) for v in x) + "</td><td class='l'>" + f"{lic(1e3 * y[0], 1)} mm; {lic(1e3 * y[1], 1)} mm; {lic(57.2958 * y[2], 1)}°" + "</td></tr>" for i, (x, y) in enumerate(zip(dz["X"], dz["Y"])))
H = f"""<!DOCTYPE html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Świat oczami robota</title><style>{CSS}</style></head><body>
<h1>Świat oczami robota</h1>
<p><b>Robot nie widzi obrazu.</b> Przed pchnięciem i po nim dostaje trzy liczby: położenie klocka (x, y) i jego kąt. Pochodzą prosto z symulatora, z dodanym losowym szumem 1,5 mm i 1°.</p>
<p class="szary">Cztery prawdziwe próby robota CREATE z E21, odtworzone krok po kroku; wynik każdej zgadza się z zapisem. To pierwsze ziarno, pierwszy świat i pierwsza konfiguracja, bez wybierania udanych.</p>
<div class="ster"><label for="pr">Próba</label><select id="pr"></select><button id="w">Poprzednie</button><button id="n">Następne</button><b id="nr" aria-live="polite"></b><span id="wyn"></span></div>
<div class="sek"><div class="pan"><h3>Widok dla człowieka. Robot go nie dostaje.</h3><img id="foto" alt="Ramię i klocek w symulatorze" width="480" height="360"><div class="ster"><button data-f="przed">przed</button><button data-f="w_trakcie">w trakcie</button><button data-f="po">po</button></div><p class="szary">Ten sam kierunek co na mapie obok. Obraz zrobiony tylko na potrzeby audytu. Stref zakazanych i celu nie ma w symulatorze jako przedmiotów, a nachylony stół wygląda na płaski, bo przechylamy grawitację.</p></div>
<div class="pan"><h3>Wszystko, co wie planista robota</h3><svg id="mapa" class="rob" viewBox="0 0 480 285" role="img" aria-label="Mapa świata robota"></svg><p class="szary">Biały: odczytany klocek. Niebieski przerywany: przewidywany skutek. Pomarańczowy: wybrane pchnięcie. Zielony: cel. Czerwony: zakaz. Po wybraniu „po” wypełniony biały to nowy odczyt. Planista zna też zasięg ramienia. Ruchu klocka w trakcie pchnięcia nie widzi.</p></div></div>
<h2>Dokładne wejście modelu ruchu</h2><p>Model ruchu nie dostaje nawet tej mapy. Dostaje osiem liczb, które wyliczamy za niego:</p>
<div class="sek"><div class="pan"><svg id="bary" class="bar" viewBox="0 0 460 206" role="img" aria-label="Osiem liczb wejściowych"></svg></div><div class="pan"><div class="prz"><table id="poz"></table><br><table id="licz"></table></div><p class="szary">Ukryte właściwości tego świata, których robot nie zna: <span id="nie"></span>.<br>Jego własna ukryta zmienna: <span id="c"></span>.</p></div></div>
<h2>Tak wygląda jego dzieciństwo</h2><p>Pierwszych osiem z 1000 doświadczeń w jednym życiu. Każdy wiersz to całe wspomnienie: osiem liczb przed pchnięciem i trzy po nim.</p><div class="prz"><table><tr><th>nr</th><th>co robot zapamiętał przed pchnięciem</th><th>co się stało (do przodu; w bok; obrót)</th></tr>{wier}</table></div>
<script>{JS.replace("__D__", json.dumps(dict(proby=D["proby"])))}</script></body></html>"""
Path("to_human/AUDYT_WIDZENIA.html").write_text(H)
print(len(H) // 1024, "KB")
