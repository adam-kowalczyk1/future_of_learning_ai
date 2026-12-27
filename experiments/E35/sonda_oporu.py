"""E35: czy rozpędzony rysik sam gaśnie i od czego to zależy (chwyt, siła ścisku). Bez uczenia. python sonda_oporu.py"""
import nauczyciel_palce as N, numpy as np
for cel in (.021, .035):
    for sc in (.07, .05, .035, .02):  # rozstaw palców: mniejszy = słabszy ścisk
        N.CEL_A = cel; N.SR0[4], N.SR0[7] = -sc, sc; s = N.Swiat(128, 7, "A", bank=64, lot=1., watki=4); zyw = np.ones(128, bool); suma = np.zeros(128); tr = []
        for k in range(150):
            _, up, i = s.krok(np.zeros((128, 4))); zyw &= ~up; suma += i["obr"] * zyw
            if k in (24, 49, 149): tr.append(f"{(k + 1) * N.KROK:.1f} s: trzyma {zyw.mean():.2f}, nachylenie {np.median(i['nach'][zyw]) if zyw.any() else -1:.0f}°")
        print(f"chwyt {cel * 1000:.0f} mm, ścisk {sc}: obroty mediana {np.median(suma):.2f}, 90% {np.percentile(suma, 90):.2f} | " + " | ".join(tr), flush=True)
