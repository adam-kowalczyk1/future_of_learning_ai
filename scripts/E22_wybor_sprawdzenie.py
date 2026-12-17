import json,glob,random,statistics as st
from collections import defaultdict
S=defaultdict(lambda: defaultdict(list)); P=defaultdict(lambda: defaultdict(list))
keys=None
for f in glob.glob("logs/E22/wybor/w_S*.json"):
    r=json.load(open(f))
    for q in r["wyniki"]:
        S[q["tryb"]][r["seed"]].append(q["sukces"])
        P[q["tryb"]][r["seed"]].append((r["scenariusz"][:2],q["swiat"],q["zadanie"],bool(q["sukces"]),bool(q["naruszenie"]),q["pchniec"]))
    keys=r["wyniki"][0].keys()
for s in S["ranking"]:
    for sc in("S3","S4"):
        for q in json.load(open(f"logs/E21/bieg/zadania/{sc}_s{s}.json"))["wyniki"]:
            if q["arm"]=="CREATE" and q["konf"]==0 and q["swiat"]<4:
                P["obecny"][s].append((sc,q["swiat"],q["zadanie"],bool(q["sukces"]),bool(q["naruszenie"]),q["pchniec"])); S["obecny"][s].append(q["sukces"])
# drabina B na tych samych swiatach
print(keys); d=sorted(glob.glob("logs/E22/diagnoza/*.json")); print(len(d),d[:3])
for f in d:
    r=json.load(open(f))
    if not isinstance(r,dict) or "seed" not in r: continue
    for k,v in r.items():
        if isinstance(v,list) and v and isinstance(v[0],dict) and "sukces" in v[0]:
            if f.endswith("480.json") and "S3" in f: print(k,len(v),list(v[0])[:14],{x.get("szczebel",x.get("tryb",x.get("arm"))) for x in v})
            for q in v:
                t=q.get("szczebel",q.get("tryb"))
                if t and q.get("konf",0)==0 and q["swiat"]<4:
                    S["B:"+t][r["seed"]].append(q["sukces"]); P["B:"+t][r["seed"]].append((r["scenariusz"][:2],q["swiat"],q["zadanie"],bool(q["sukces"]),bool(q["naruszenie"]),q["pchniec"]))
M={t:{s:sum(v)/len(v) for s,v in x.items()} for t,x in S.items()}
random.seed(1)
def ci(d):
    b=sorted(st.mean(random.choices(d,k=len(d))) for _ in range(4000)); return "%+.3f [%+.3f; %+.3f]"%(st.mean(d),b[100],b[3899])
for t in M: print(t,len(M[t]),sum(len(v) for v in S[t].values()),round(st.mean(M[t].values()),3),"narusz %.3f"%st.mean(st.mean(q[4] for q in P[t][s]) for s in P[t]),"wyczerp %.3f"%st.mean(st.mean((not q[3]) and (not q[4]) for q in P[t][s]) for s in P[t]))
def r(a,b): print(a,"-",b,ci([M[a][s]-M[b][s] for s in M[a] if s in M[b]]))
r("wielkość oceniona","obecny");r("wielkość oceniona","prosta statystyka");r("ranking","obecny");r("ranking","wielkość oceniona")
for b in M:
    if b.startswith("B:"): r("wielkość oceniona",b)
