"""E31 etap 2: pamięć relacji. EWALUATOR (swiaty31, okres): świat, zmiany bez zapowiedzi, cele, idealny pomiar punktu (diagnostyczny, uprzywilejowany; taki sam dla wszystkich).
UCZEŃ (jednostki.py): własne komendy, położenie punktu i celu w obrazie; nie dostaje informacji o zmianie świata, jego nazwie, liczbie światów ani geometrii.
Budżet: 40 ruchów na okres dla każdego wariantu, 10 okresów.
  python e31.py ROBOT KATALOG WARIANT[@POMIAR][,...] [DO_OKRESU] [OD_OKRESU]
Bez POMIARU: idealny, komenda skokowa (część P). Z POMIAREM komenda narasta płynnie (rampa), dla każdego tak samo: ideal = prawda; dis = śledzenie z E29 (36 klatek na ruch); tapir, tapir512, cotr, tapnext = gotowy model (6 klatek na ruch, tylko klatki do bieżącej włącznie), restart na starcie celu;
  hyb = przepływ (dis) prowadzi punkt przez wszystkie 36 klatek, a tapir512 (co 6. klatka) przestawia go na swoje położenie, gdy pewność ≥ PROG_W; gdy nie, zostaje przepływ;
  dopisek + (np. tapir512+) = samoocena: gdy własna pewność modelu < PROG_W, robot nie uczy się z tego ruchu, wraca do ostatniej pewnej komendy (ruch z budżetu; ta sama komenda = to samo miejsce)
  i następny krok robi o połowę krótszy (po udanym kroku skala rośnie ×1,5 do 1)."""
import json
import os
import pickle
import sys
import time

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "E30"))
import e30 as P  # noqa: E402

E, B, V, R = P.E, P.B, P.V, P.R
ZIARNO = int(os.environ.get("E31_ZIARNO", 60))  # przesunięcie numeru okresu w generatorze celów (cele inne niż w E29 i E30)


def skad(ok):
    """Tylko dla sufitu Dwyr i dla oceny: okres, z którego pochodzi właściwe wspomnienie (poziom 2 = kamera, poziom 1 = napędy); brak = świat niewidziany."""
    n = [x[0] for x in ok]; z = {x[0]: x[1] for x in ok}; q = lambda klucz: next((x for x in n[1:5] if z[x][klucz] is not None and z[x][klucz] is z["X1"][klucz]), None); return dict(R0=("P0", "P0"), R1=(n[1], n[1]), X1=(q("K"), q("N")), U1=("P0", "P0"))


def swiaty31(s, sw):
    """9 okresów jak w E29 (dom, 4 zmiany, powrót do domu, powrót do pierwszej zmiany, kombinacja, całkiem nowy) + U1: w domu ginie jeden napęd ramienia (zastyga w środku zakresu)."""
    ok, _ = E.swiaty(s); r = np.random.default_rng([s, 3100]); j = int(r.choice(np.flatnonzero(np.asarray(sw.perm) != 5))); g = np.ones(6); g[j] = 0.0
    return ok + [("U1", dict(K=None, N=dict(g=g, b=np.zeros(6))))], j


PROG_W, KROK_KL, _MOD = float(os.environ.get("E31_PROG", 0.5)), 6, {}


def rampa(c, cn, i, n=27):
    """Płynny ruch: komenda dochodzi do celu w pierwszych n z 36 klatek (reszta na uspokojenie). Budżet i czas ruchu bez zmian."""
    return c + (cn - c) * min(1.0, i / n)


class Pomiar:
    """Położenie punktu z obrazu. Prawda tylko na starcie celu (wskazanie punktu do śledzenia), tak samo dla każdej metody."""

    def __init__(s, nm):
        s.nm, s.samo = nm.rstrip("+"), nm.endswith("+"); s.k = 1 if s.nm in ("dis", "hyb") else 36 if s.nm == "ideal" else KROK_KL; s.D, s.net = B.dis(True), "tapir512" if s.nm == "hyb" else s.nm
        if s.nm not in ("dis", "ideal"):
            import modele31 as modele
            s.m = _MOD.setdefault(s.net, None) or modele.MODELE[s.net](); _MOD[s.net] = s.m

    def start(s, rgb, u):
        s.u, s.g = u.copy(), B.szary(rgb)
        if s.nm not in ("dis", "ideal"):
            s.m.start(rgb.copy(), np.array([u], float) if s.net.startswith("tapir") else __import__("porownaj31").sasiedzi(B.szary(rgb), u))  # TAPIR śledzi punkty niezależnie (sprawdzone: 41 i 1 punkt dają to samo), reszta potrzebuje sąsiadów

    def ruch(s, G):
        if s.nm in ("dis", "hyb"):
            for x in G:
                x = B.szary(x); s.u = V.sledz(s.D, s.g, x, s.u)[0]; s.g = x
            if s.nm == "dis":
                return s.u.copy(), 1.0
            p, w = s.m.krok([G[i] for i in range(KROK_KL - 1, len(G), KROK_KL)]); w = float(w[-1, 0]); s.u = p[-1, 0].copy() if w >= PROG_W else s.u; return s.u.copy(), w
        if s.nm.startswith("tapir"):
            p, w = s.m.krok(list(G)); return p[-1, 0], float(w[-1, 0])
        for x in G:
            p, w = s.m.krok(x)
        if hasattr(s.m, "koniec_ruchu"):
            p, w = s.m.koniec_ruchu()
        return p[0], float(w[0])


def okres(sw, ucz, oi, n_max=E.OKR, pom=None):
    n, gi, cele = 0, 0, []
    while n < n_max:
        c0, g, nowe = E.cel(sw, oi + ZIARNO, gi); o = sw.reset(c0); u, _ = sw.punkt(); e, c, ut, zm = o["enkodery"].astype(float), c0.copy(), u.copy(), True; ucz.nowy_cel(u, g); d0 = float(np.linalg.norm(g - u)); kroki = []; pewne, wroc, skala = (c.copy(), u.copy()), False, 1.0
        if pom:
            pom.start(o["rgb"][0], u)
        for _ in range(E.MAXR):
            if n >= n_max or (not wroc and np.linalg.norm(u - g) <= E.STOP_PX):
                break
            cn, pred = ucz.ruch(u, e, c, g); cn = np.clip(c + np.clip((cn - c) * skala, -E.AMAX, E.AMAX), -E.DOM, E.DOM); cn = pewne[0].copy() if wroc else cn if V.dozwolona(cn, sw.k, E.DOM) else c.copy()
            pred = ucz.przewiduj(u, e, c, cn) if hasattr(ucz, "przewiduj") else pred; zw, w, t0 = zm, 1.0, 0.0
            if pom:
                G = []
                for i in range(1, E.KRW // 3 + 1):  # komenda zmienia się co 3 klatki, tak samo dla każdego pomiaru; obraz co pom.k klatek
                    for _ in range(1 if pom.k > 1 else 3):
                        o = sw.krok(rampa(c, cn, 3 * i), 3 if pom.k > 1 else 1)
                        if pom.k == 1 or 3 * i % pom.k == 0:
                            G.append(o["rgb"][0].copy())
                t0 = time.time(); u2, w = (sw.punkt()[0], 1.0) if pom.nm == "ideal" else pom.ruch(G); t0 = time.time() - t0; u2 = np.asarray(u2, float); zm = not (pom.samo and w < PROG_W); byl = wroc
                if pom.samo:
                    u2 = u2 if zm else pewne[1].copy() if byl else np.asarray(pred if pred is not None else u, float); wroc = not zm and not byl; skala = 0.5 * skala if wroc else min(1.0, 1.5 * skala) if zm and not byl else skala; pewne = (cn.copy(), u2.copy()) if zm else pewne
                ut2, vis = sw.punkt()
            else:
                o = sw.krok(cn, E.KRW); ut2, vis = sw.punkt(); u2 = ut2.copy()
            e2 = o["enkodery"].astype(float); n += 1
            if zm and zw:
                ucz.obserwuj(u, e, c, cn, u2, e2, g, pred)
            kroki.append(dict(c=c.round(4).tolist(), cn=cn.round(4).tolist(), e=e.round(4).tolist(), e2=e2.round(4).tolist(), u=ut.round(2).tolist(), u2=ut2.round(2).tolist(), pred=np.round(pred, 2).tolist(), d=float(np.linalg.norm(ut2 - g)), vis=bool(vis), **(dict(m=u2.round(2).tolist(), w=round(w, 3), zm=zm, powrot=byl, ms=round(1e3 * t0)) if pom else {}), **(ucz.zapis() if hasattr(ucz, "zapis") else {}))); u, ut, e, c = u2, ut2, e2, cn
        dk = kroki[-1]["d"] if kroki else d0
        cele.append(dict(gi=gi, nowe=int(nowe), g=np.round(g, 2).tolist(), d0=d0, d=dk, trafiony=bool(kroki) and dk <= E.TRAF_PX, ruchy=len(kroki), kroki=kroki, n_po=n)); gi += 1
    return cele


def model(s):
    for p in (f"logs/E31/dzieci/modele_s{s}.pkl", f"logs/E28/e285/pakietA/modele_s{s}.pkl", f"logs/E28/e285/modele/s{s}.pkl"):
        if (R / p).exists():
            return pickle.load(open(R / p, "rb"))
    return dict(M=dict(W5c=None), mapa=np.zeros((7, 6)))


def bieg(s, kat, war, okresy=10, od=0):
    import jednostki as J
    O = R / kat; O.mkdir(parents=True, exist_ok=True); sw, MOD = None, model(s)
    try:
        for w in war:
            f = O / f"s{s}_{w}.json"
            if f.exists():
                continue
            sw = sw or E.Sw(s, 3101); ok, j = swiaty31(s, sw); wu, _, pm = w.partition("@"); ucz = J.WAR[wu](MOD, sw.k, s); pom = Pomiar(pm) if pm else None; t = time.time(); W = []
            for oi in range(od, okresy):
                sw.ustaw(ok[oi][1])
                if oi > od and hasattr(ucz, "zmiana"):
                    ucz.zmiana(*skad(ok).get(ok[oi][0], (None, None)), ok[oi - 1][0])
                W.append(dict(nazwa=ok[oi][0], cele=okres(sw, ucz, oi, pom=pom)))
            f.with_suffix(".tmp").write_text(json.dumps(dict(robot=s, wariant=w, utracony=j, okresy=W))); f.with_suffix(".tmp").replace(f)
            print(time.strftime("%H:%M:%S"), s, w, [sum(c["trafiony"] for c in o["cele"]) for o in W], round(time.time() - t), "s", flush=True)
    finally:
        if sw:
            sw.w.zamknij()


if __name__ == "__main__":
    bieg(int(sys.argv[1]), sys.argv[2], sys.argv[3].split(","), *[int(x) for x in sys.argv[4:]])
