# Eskalacja na większe GPU — stan na 2026-12-01 20:45

**Obecnie nic nie wymaga eskalacji.** Wszystkie dotychczasowe biegi mieszczą się na M1 Max z dużym zapasem (największy: tablice 4×2^18, ok. 2–3 GiB; limit pracy 24 GiB).

## Kandydat, który może tego wymagać później
**Haszowane osadzenia n-gramów w większej skali** (Iteracja 6, utrzymane w audycie Iteracji 11 na oknach bez powtórzeń). Lokalnie pokazane na modelu ~0,5 M parametrów i korpusie 24 MB. Zanim powstanie pakiet w `deploy/`, lokalnie trzeba jeszcze sprawdzić:
1. czy zysk utrzymuje się na standardowym korpusie enwik8 — pobrany 2026-12-01 20:53 za Twoją zgodą, test w toku (Iteracja 13);
2. czy utrzymuje się przy dłuższym treningu i większym modelu (d = 256–384), co M1 Max jeszcze uniesie.

Dopiero jeśli (1) i (2) wyjdą pozytywnie, a krzywa w funkcji danych nie nasyci się lokalnie, przygotuję `deploy/` ze skryptem, wymaganiami, komendą startową i kosztem w USD oraz GPU-godzinach.

## Decyzje
- 2026-12-01 20:52: zgoda na pobieranie danych i zależności („pobieraj co chcesz”). Pobrano: enwik8 (36 MB zip, mattmahoney.net) do `data/dl_enwik8/`; wcześniej z PyPI do `.venv`: pytest, ruff, mujoco.
