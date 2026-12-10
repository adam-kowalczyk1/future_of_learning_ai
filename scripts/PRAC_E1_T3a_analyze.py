"""Analiza scripts/PRAC_E1_T3a.py (logs/PRAC/t3a.jsonl); uruchamiać z katalogu głównego repo. Wydruk: logs/PRAC/t3a_analiza.txt."""
import json,sys,collections,numpy as np
sys.path.insert(0,'.')
from src.analysis.trials import sign_flip_p
X=[json.loads(l) for l in open('logs/PRAC/t3a.jsonl')]
for u in ('BAYES_EIG','WYCZERPUJACY'):
    Y=[x for x in X if x['uczen']==u]
    p={w:{x['seed']:x['pole'] for x in Y if x['czesc']=='a' and x['warstwa']==w} for w in('T0','T3a')}
    r=np.array([p['T3a'][s]-p['T0'][s] for s in p['T0']])
    se=r.std(ddof=1)/len(r)**.5
    print(u,'(a) nowe prawa: T0',np.mean(list(p['T0'].values())).round(3),'T3a',np.mean(list(p['T3a'].values())).round(3),'różn',r.mean().round(3),'±',(1.96*se).round(3),len(r),sign_flip_p(r))
    q={w:collections.defaultdict(list) for w in p}
    for x in Y:
        if x['czesc']=='b': q[x['warstwa']][x['seed']].append(x['pole'])
    m={w:np.array([np.mean(q[w][s]) for s in range(12)]) for w in q}
    r=m['T3a']-m['T0']; print('   (b) te same 24 prawa x10: T0',m['T0'].mean().round(3),'T3a',m['T3a'].mean().round(3),'różn',r.mean().round(3),'SE',(r.std(ddof=1)/12**.5).round(3), 'odch. w obrębie prawa',np.mean([np.std(q[w][s],ddof=1) for w in q for s in range(12)]).round(3),'odch. między prawami',np.concatenate(list(m.values())).std(ddof=1).round(3), sign_flip_p(r)['p_dwustronne'])
    for z in range(3):
        a={w:[x['pole'] for x in Y if x['czesc']=='a' and x['warstwa']==w and x['zakres']==z] for w in p}
        al=[x['pole'] for x in Y if x['czesc']=='a' and x['zakres']==z]
        print('   zakres',z,{w:(len(v),np.mean(v).round(3)) for w,v in a.items()},'razem',np.mean(al).round(3), 'bez kryt',np.mean([x['kryterium'] is None for x in Y if x['czesc']=='a' and x['zakres']==z]).round(3))
    if u=='BAYES_EIG':
        a=np.array([x['pole'] for x in Y if x['czesc']=='a']); rng=np.random.default_rng(0)
        # szansa, że przy 6 warstwach z tej samej puli największa różnica między warstwami (po 12 praw) >= 0.111 wśród warstw gł. 2 (5 warstw)
        mx=[np.ptp(rng.choice(a,(5,12)).mean(1)) for _ in range(20000)]; d2=[abs(np.subtract(*rng.choice(a,(2,12)).mean(1))) for _ in range(20000)]
        print('   losowe dwunastki z tej samej puli: P(|różn. dwóch| >= 0,111) =',np.mean(np.array(d2)>=.1111).round(3),' P(rozstęp 5 warstw >= 0,142) =',np.mean(np.array(mx)>=0.7389-0.5972).round(3),'odch. pola',a.std().round(3))
        # wzorzec zakresów z biegu głównego
        sr={z:np.mean([x['pole'] for x in Y if x['czesc']=='a' and x['zakres']==z]) for z in range(3)}
        print('   przewidziane z samego zakresu: T0 (4w,3k,5p)',round((4*sr[0]+3*sr[1]+5*sr[2])/12,3),'T3a (8w,3k,1p)',round((8*sr[0]+3*sr[1]+1*sr[2])/12,3))
