"""Rysunki W5c z zapisanych plików (bez liczenia modeli):
1. wynik_T0_T3.svg — średni błąd każdego robota (kropki), mediana po robotach (kreska) i jej 95% przedział (bootstrap), T0 i T3;
2. egzamin_T3.png — prawdziwe obrazy egzaminu T3 (to, co widzi uczeń przy e0): start punktu, prawda po ruchu, przewidywanie W5c i MLP (W1);
   roboty: najlepszy, środkowy i najgorszy wg średniego błędu W5c na T3 (wybór regułą, nie ręcznie).
  python rysunki_w5c.py"""
import json
import pickle
from pathlib import Path

import cv2
import numpy as np

R = Path(__file__).resolve().parents[2]; K = R / "logs/E28/w5c"; N = 1000
KOL = dict(W0="#9c9c9c", W1="#f47230", W5c="#257de0", W5c_pomieszane="#ee7fac")  # paleta raportów E27
NAZWA = dict(W0="W0: punkt stoi", W1="W1: MLP", W5c="W5c: łańcuch", W5c_pomieszane="W5c, enkodery przetasowane")


def boot(d, n=10000):
    r = np.random.default_rng(0); d = np.asarray(d); m = np.median(d[r.integers(len(d), size=(n, len(d)))], 1); return np.percentile(m, [2.5, 97.5])


def svg(O):
    W_, H_, L, P = 760, 260, 190, 260; xmax = 10 * np.ceil(max(o["wyniki"][u][t]["srednia"] for o in O for u in KOL for t in ("T0", "T3")) / 10)
    x = lambda v, i: L + i * (P + 30) + v / xmax * P; out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" font-family="Helvetica,Arial,sans-serif" font-size="12">',
                                                               f'<rect width="{W_}" height="{H_}" fill="#fff"/>']
    for i, t in enumerate(("T0", "T3")):
        out.append(f'<text x="{x(0, i)}" y="18" fill="#191919" font-weight="bold">{t}: {"stany jak w dzieciństwie" if t == "T0" else "stany spoza dzieciństwa"}</text>')
        for v in range(0, int(xmax) + 1, 20):
            out.append(f'<line x1="{x(v, i):.1f}" x2="{x(v, i):.1f}" y1="30" y2="{H_ - 40}" stroke="#e6e6e6"/><text x="{x(v, i):.1f}" y="{H_ - 24}" fill="#666" text-anchor="middle">{v}</text>')
        out.append(f'<text x="{x(xmax / 2, i):.1f}" y="{H_ - 6}" fill="#666" text-anchor="middle">średni błąd robota (px)</text>')
        for j, u in enumerate(KOL):
            y = 55 + j * 45; d = [o["wyniki"][u][t]["srednia"] for o in O]; lo, hi = boot(d); m = np.median(d)
            if i == 0:
                out.append(f'<text x="{L - 12}" y="{y + 4}" fill="#191919" text-anchor="end">{NAZWA[u]}</text>')
            out.append(f'<line x1="{x(lo, i):.1f}" x2="{x(hi, i):.1f}" y1="{y}" y2="{y}" stroke="{KOL[u]}" stroke-width="6" stroke-opacity="0.35" stroke-linecap="round"/>')
            out += [f'<circle cx="{x(v, i):.1f}" cy="{y}" r="4" fill="{KOL[u]}" fill-opacity="0.75" stroke="#fff" stroke-width="1"/>' for v in d]
            out.append(f'<line x1="{x(m, i):.1f}" x2="{x(m, i):.1f}" y1="{y - 11}" y2="{y + 11}" stroke="#191919" stroke-width="2"/><text x="{x(m, i):.1f}" y="{y - 14}" fill="#191919" text-anchor="middle" font-size="11">{f"{m:.1f}".replace(".", ",")}</text>')
    (K / "wynik_T0_T3.svg").write_text("\n".join(out + ["</svg>"]))


def egzamin(O):
    hx = lambda h: tuple(int(h[k:k + 2], 16) for k in (1, 3, 5)); kaf = []
    por = sorted(O, key=lambda o: o["wyniki"]["W5c"]["T3"]["srednia"]); wyb = [por[0], por[len(por) // 2], por[-1]]
    for o in wyb:
        s = o["seed"]; T = pickle.load(open(K / f"egzamin_s{s}.pkl", "rb"))["T3"]; P = np.load(K / f"s{s}_n{N}_przewidywania.npz")
        for st in range(3):
            x = T["I0"][st].copy()
            for j in np.flatnonzero(T["stan"] == st):
                a = tuple(int(c) for c in T["u0"][j])
                for q, c in ((P[f"W1_T3"][j], KOL["W1"]), (P[f"W5c_T3"][j], KOL["W5c"]), (T["u1"][j], "#00b894")):
                    b = tuple(int(v) for v in np.clip(q, -1e4, 1e4)); cv2.line(x, a, b, hx(c), 3, cv2.LINE_AA); cv2.circle(x, b, 6, hx(c), -1, cv2.LINE_AA)
                cv2.circle(x, a, 7, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(x, a, 7, (25, 25, 25), 2, cv2.LINE_AA)
            cv2.putText(x, f"robot {s}, T3, stan {st}", (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (25, 25, 25), 2, cv2.LINE_AA); kaf.append(x)
    siatka = np.concatenate([np.concatenate(kaf[i:i + 3], 1) for i in range(0, 9, 3)], 0); leg = np.full((60, siatka.shape[1], 3), 255, np.uint8); xx = 20
    for t, c in (("start punktu (widziany obraz)", "#ffffff"), ("prawda po ruchu", "#00b894"), ("W5c: lancuch", KOL["W5c"]), ("W1: MLP", KOL["W1"])):
        cv2.circle(leg, (xx, 30), 10, hx(c), -1, cv2.LINE_AA); cv2.circle(leg, (xx, 30), 10, (25, 25, 25), 1, cv2.LINE_AA)
        cv2.putText(leg, t, (xx + 18, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (25, 25, 25), 2, cv2.LINE_AA); xx += 40 + 18 * len(t)
    cv2.imwrite(str(K / "egzamin_T3.png"), cv2.cvtColor(cv2.resize(np.concatenate([siatka, leg], 0), None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR))
    return [o["seed"] for o in wyb]


if __name__ == "__main__":
    O = [json.load(open(f)) for s in range(212, 224) if (f := K / f"s{s}_n{N}.json").exists()]
    svg(O); print("roboty na obrazie egzaminu (najlepszy, środkowy, najgorszy W5c T3):", egzamin(O))
