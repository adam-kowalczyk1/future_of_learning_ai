"""E35: jak szybko rysik się zsuwa zależnie od tego, jak bardzo już się zsunął (mm/s; ujemne = podciąganie). python czy_podciaga.py WAR CHWYT_MM SIEC.pt  (z katalogu repo; ziarno robocze 502)"""
import sys, numpy as np, torch, nauczyciel_palce as N
war, ch, pl = sys.argv[1], float(sys.argv[2]), sys.argv[3]; N.CEL_A = ch / 1000; n = 96; p = torch.load(pl, map_location="cpu", weights_only=False); ak = N.Aktor(len(N.STER[war])); ak.load_state_dict(p["akt"]); torch.set_num_threads(1)
for zs in (0, .04):
    sw = N.Swiat(n, 502, war, bank=n, lot=0., watki=1); sw.W, sw.pop, sw.zs = p["mala"], p["pop"], zs; sw.reset(np.arange(n)); z = np.ones(n, bool); A = []
    for t in range(500):
        with torch.no_grad(): a = ak(torch.as_tensor(sw.obs()), False)[0].numpy()
        _, up, i = sw.krok(a); z &= ~up; A.append(np.where(z, i["a"] * 1000, np.nan))
    A = np.array(A); v = (A[75:] - A[:-75]) / 1.5; x = A[:-75]; m = np.isfinite(v); m[:50] = False  # średnio w oknach 1,5 s, bez pierwszej sekundy
    print(pl, "start zsunięty do 40 mm" if zs else "zwykły start", f"trzyma 10 s {z.mean():.2f} | prędkość zsuwania (odsetek podciągań):", ", ".join(f"{b}–{b + 10} mm: {np.median(v[k]):+.1f} ({(v[k] < 0).mean():.0%})" for b in range(15, 75, 10) if (k := m & (x >= b) & (x < b + 10)).sum() > 50))
