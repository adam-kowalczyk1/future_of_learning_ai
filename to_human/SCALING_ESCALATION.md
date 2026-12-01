# Eskalacja na większe GPU — stan na 2026-12-01 20:45

**Obecnie nic nie wymaga eskalacji.** Wszystkie dotychczasowe biegi mieszczą się na M1 Max z dużym zapasem (największy: tablice 4×2^18, ok. 2–3 GiB; limit pracy 24 GiB).

## Kandydat, który może tego wymagać później
**Haszowane osadzenia n-gramów w większej skali** (Iteracja 6, utrzymane w audycie Iteracji 11 na oknach bez powtórzeń). Lokalnie pokazane na modelu ~0,5 M parametrów i korpusie 24 MB. Zanim powstanie pakiet w `deploy/`, lokalnie trzeba jeszcze sprawdzić:
1. czy zysk utrzymuje się na standardowym korpusie (np. enwik8) — wymaga Twojej zgody na pobranie 100 MB;
2. czy utrzymuje się przy dłuższym treningu i większym modelu (d = 256–384), co M1 Max jeszcze uniesie.

Dopiero jeśli (1) i (2) wyjdą pozytywnie, a krzywa w funkcji danych nie nasyci się lokalnie, przygotuję `deploy/` ze skryptem, wymaganiami, komendą startową i kosztem w USD oraz GPU-godzinach.

## Decyzja dla Ciebie (nie blokuje pętli)
- Zgoda na pobranie enwik8 (100 MB, mattmahoney.net) jako drugiego, standardowego korpusu: tak / nie.
