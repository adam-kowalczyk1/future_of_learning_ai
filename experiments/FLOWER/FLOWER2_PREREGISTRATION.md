# FLOWER-2: co dokładnie działa w mechanizmie F

Zapisane 17 grudnia 2026 po zobaczeniu wyników trybu S (F: sukces w 54% światów, reszta 0%), przed pierwszym wynikiem na nowych ziarnach. Wszystko tu jest osobnym, drugim eksperymentem. Nie zmienia kryteriów K1–K7.

**Dlaczego:** F łączy kilka rzeczy naraz: model świata, niepewność (5 modeli), zamiar i własny rekord do pobicia. Nie wiadomo, która jest konieczna. Poza tym ramię D w pierwszym biegu miało błąd i w praktyce losowało.

**Nowe ziarna 100–123, tryb S, 400 prób.** Wszystkie reguły: ten sam model, ci sami kandydaci.

| Reguła | Zamiar | Niepewność | Odniesienie do własnego rekordu |
|---|---|---|---|
| F0 oczekiwana poprawa | tak | tak | tak |
| F1 oczekiwana poprawa z uśrednionego rysunku | tak | nie | tak |
| D prosto do celu (poprawione) | tak | nie | nie |
| FT losowy jeden model, jego najlepsza próba | tak | tak | nie |
| FO najśmielszy model | tak | tak | nie |
| BG ciekawość skierowana na zamiar (niezgoda co do błędu celu) | tak | tak, sama | nie |
| B2 ciekawość ogólna | nie | tak, sama | nie |
| Z poprawianie najlepszych prób; G CMA-ES; A los | – | – | – |

Dodatkowo F0 bez pustych kartek (próby bez śladu w ogóle nie trafiają do pamięci ani modelu) i F0 z pamięcią 5 ostatnich prób.

**Kryteria (błąd po 400 próbach, pary po ziarnie, przedziały 95%, poprawka Holma na cztery):**

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| M1 | Niepewność jest konieczna | F0 lepsze od F1 i od D (przedziały < 0) | F1 albo D nie gorsze od F0 o więcej niż 0,05 (cały przedział) | 0,6 |
| M2 | Odniesienie do rekordu jest konieczne | F0 lepsze od FT i FO o ≥ 0,05 (całe przedziały) | FT albo FO nie gorsze o więcej niż 0,05 (cały przedział) | 0,15 |
| M3 | Wystarczy skierować ciekawość na zamiar | BG lepsze od B2 i nie gorsze od F0 o więcej niż 0,05 (przedziały) | BG nie lepsze od B2 | 0,25 |
| M4 | Puste kartki, czyli całkowite porażki, też uczą | F0 bez pustych gorsze od F0 (przedział > 0) | przedział obejmuje 0 | 0,7 |

**Powtórzenie głównego wyniku:** F0 lepsze od Z, G, B2 i A na nowych ziarnach (szansa 0,95).
**Czy inni dojdą później:** 1500 prób, ziarna 100–111, reguły A, B2, D, G, Z, F0. Tylko opis.
**Poprawka D:** poprawione D na ziarnach 0–23 we wszystkich trybach, porównane z F z głównego biegu. Opisowo.
