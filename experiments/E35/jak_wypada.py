"""E35: jak rysik wypada (w dół przez szczęki, w górę czy w bok). python jak_wypada.py WAR CHWYT_MM MALA.npy DUZA.pt|-  (z katalogu repo; ziarno robocze 501)"""
import sys; sys.path.insert(0,"experiments/E35")
import numpy as np, torch, nauczyciel_palce as N, ewolucja as E
war,ch,mala,duza=sys.argv[1],float(sys.argv[2]),sys.argv[3],sys.argv[4]; N.CEL_A=ch/1000; N.URZ="cpu"; torch.set_num_threads(1); n=64
sw=N.Swiat(n,501,war,bank=64,lot=0.,watki=1); sw.W=np.load(mala); ak=N.Aktor(len(N.STER[war]))
if duza!="-": p=torch.load(duza,map_location="cpu",weights_only=False); ak.load_state_dict(p["akt"]); sw.pop=p["pop"]
z=np.ones(n,bool); pow_=np.full(n,""); ob=np.zeros(n); T=400; hz=[]; A=[]; kon=np.full(n,T); obs=[]
for t in range(T):
    with torch.no_grad(): a=ak(torch.as_tensor(sw.obs()),False)[0].numpy() if duza!="-" else np.zeros((n,len(N.STER[war])))
    _,up,i=sw.krok(a); q,v,o,do,g,aa,odl=sw.czytaj(); k=z&up
    pow_[k]=np.where(aa[k]>.078,"G",np.where(aa[k]<-.078,"D","B")); kon[k]=t; z&=~up; ob+=i["obr"]*z*(t>=T//2); hz.append(np.where(z,q[:,2],np.nan)); A.append(np.where(z[:,None],np.abs(a),np.nan)); obs.append(np.where(z,aa,np.nan))
v=ob/4; H=np.array(hz)*1000; print(f"{war}{ch:.0f} {'duza' if duza!='-' else 'MALA'}: trzyma {z.mean():.2f} kreci {(z&(v>=1)).mean():.2f}; wypadł: zsunął się w dół/górę/bok", *(int((pow_==c).sum()) for c in "GDB"), f"; mediana chwili s {np.median(kon[~z])*.02 if (~z).any() else -1:.1f}; wysokość chwytaka mm 5/50/95%:", np.nanpercentile(H,[5,50,95]).round(1), "poprawka |a| śr", np.nanmean(np.array(A),(0,1)).round(2), "chwyt mm 5/50/95:", (np.nanpercentile(np.array(obs),[5,50,95])*1000).round())
