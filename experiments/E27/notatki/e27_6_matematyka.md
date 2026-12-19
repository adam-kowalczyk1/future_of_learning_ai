# E27.6: kiedy warto badać to, co ważne dla bieżącej decyzji? Analiza przed pilotażem

18 grudnia 2026, ok. 19:30, przed jakimkolwiek wynikiem E27.6.

## 1. Co robi AOE, a co my

Praca *Act, Observe, Evolve* (arXiv 2612.28265, 17.12.2026; czytana częściowo, liczby z dalszych rozdziałów nieweryfikowane):
- **Model świata** to symulator fizyczny (Newton) z identyfikowanymi parametrami materiału, a nie sieć uczona od zera.
- **Strategia** to graf umiejętności z parametrami. Poprawia ją agent oparty na dużym modelu językowym, a wagi sieci zostają stałe.
- **Pętla:** wykonaj zadanie, porównaj zmierzony ruch z symulacją, popraw parametry albo strukturę modelu (ważąc błędem w chwilach istotnych dla strategii), przećwicz trudne decyzje w symulacji, wdroż.
- **Wynik:** jedna runda poprawia sukces z 69,2% do 84,6% (52 próby rzeczywiste).

**Najważniejsza różnica:** w AOE eksperymenty i poprawki proponuje zewnętrzny model językowy, a struktura symulatora jest podana. **Przedmiotem E27.6 jest uczeń, który sam wybiera eksperymenty, w swoim własnym, wyuczonym modelu.** Z AOE bierzemy jedną ideę: błąd modelu liczy się tam, gdzie wpływa na decyzję.

## 2. Wzór

Model skutków f̂ z niepewnością (zespół modeli lub rozkład a posteriori). Zamiar g, plan c* = argmin_c d(f̂(c), g).

Weźmy model liniowy w cechach: f(c) = φ(c)ᵀθ, θ ~ N(μ, Σ), szum pomiaru σ². Eksperyment w punkcie x zmniejsza wariancję przewidywania w punkcie z o

  Δ(z | x) = (φ(z)ᵀ Σ φ(x))² / (σ² + φ(x)ᵀ Σ φ(x)).

- **Wiedza ogólna (B):** maksymalizuj średnią E_z~μ[Δ(z | x)] po całym obszarze. W teorii planowania eksperymentów to optymalność I (albo A przy jednostkowych cechach).
- **Wiedza dla decyzji (D):** maksymalizuj Δ(c* | x), czyli niepewność skutku samego planu. To **optymalność c** (Elfving 1952), a nie nowy pomysł.
- **Fakt (Elfving / Cauchy–Schwarz):** Δ(c* | x) ≤ Δ(c* | c*) dla każdego x o tej samej wariancji przewidywania. **Najlepszym eksperymentem dla decyzji jest zwykle sama próba planu**, o ile wolno ją wykonać i niczego nie kosztuje więcej niż eksperyment.

## 3. Przewidywania przed pilotażem

1. **D wygra z B i C** w liczbie prób do celu, bo B i C zbierają wiedzę o miejscach, w których cel nie leży.
2. **D nie wygra z samym ponawianiem planu** (reguła D z E27.5: plan → próba → douczenie → plan), bo próba jest zarazem eksperymentem c-optymalnym. Osobny eksperyment kosztuje interakcję, a tyle samo uczy próba. **To jest główne ryzyko dla hipotezy z polecenia.**
3. Osobny eksperyment może się opłacić, gdy:
   - próba jest kosztowna albo niebezpieczna (u nas odmowa warstwy bezpieczeństwa);
   - plan leży w miejscu, gdzie model ma zły znak gradientu i próby krążą wokół złego minimum;
   - cel jest nieosiągalny i trzeba to stwierdzić.
4. **Specjalizacja:** D poprawi model blisko celów i może go pogorszyć dalej. B powinno zachować lepszy model ogólny.
5. **E (bez douczania) i F (podmienione wyniki)** nie powinny być lepsze od C (zamrożony model). Jeśli F wyjdzie dobrze, to przewaga D nie pochodzi z treści eksperymentów.

## 4. Kiedy mechanizm z założenia nie może działać

- Gdy rozrzut zespołu nie mówi nic o błędzie (zespół jest zgodny i razem się myli, na przykład daleko poza danymi): wybór eksperymentu „według niepewności” jest wtedy przypadkowy.
- Gdy bliskość przewidywania do celu jest zła, bo model myli się co do tego, gdzie cel w ogóle jest: D bada okolice złego planu.
- Gdy aktualizacja po jednym eksperymencie jest za słaba (kilkaset kroków nauki na 200 ostatnich próbach), żaden wybór eksperymentu nie pomoże.

## 5. Plan pilotażu

Roboty robocze 900–901, dzieciństwo 100 interakcji, 8 celów (4 w obszarze dzieciństwa, 4 poza nim), 24 interakcje na cel. Reguły A, Bc, C, D, Fj, G (E27.5) oraz D6, B6, C6, E6, F6 (E27.6). Koszt i działanie najpierw; potem prerejestracja na robotach 0–11.
