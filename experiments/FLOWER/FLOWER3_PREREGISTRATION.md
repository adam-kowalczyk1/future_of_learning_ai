# FLOWER-3: czy wystarcza model lokalny?

Zapisane 17 grudnia 2026 ok. 23:30, po FLOWER-2, przed pierwszym wynikiem na nowych ziarnach. Hipoteza powstała **po fakcie** z dwóch obserwacji: F z pamięcią 5 ostatnich prób było nie gorsze od pełnej pamięci (bieg główny), a F0 z taką pamięcią było lepsze (FLOWER-2, p = 0,001). Ten test ma ją potwierdzić albo obalić.

**Hipoteza L:** do zdobycia kompetencji wystarcza (i jest korzystniejszy) model skutków uczony na kilku ostatnich próbach wokół obecnego działania, a nie model całej dotychczasowej wiedzy.

**Plan:** ziarna 200–223, tryby S i H, 400 prób. Planowanie prosto do celu (D) i oczekiwana poprawa (F0). Model i spis prób z ostatnich K prób, K = 5, 20, 80 albo wszystkie. Pozostałe ustawienia bez zmian (model ma pamięć wag: to, czego się nauczył wcześniej, nie znika, tylko dalsza nauka idzie na ostatnich próbach).

**Kryteria (błąd po 400 próbach, pary po ziarnie, przedziały 95%):**

| Nr | Teza | POTWIERDZONA | ODRZUCONA | Szansa |
|---|---|---|---|---|
| L1 | W trybie S okno 5 lepsze od pełnej pamięci, dla D i dla F0 | oba przedziały < 0 | oba przedziały obejmują 0 albo > 0 | 0,5 |
| L2 | To samo w trudnym trybie H | oba przedziały < 0 | oba obejmują 0 albo > 0 | 0,3 |
| L3 | Zależność od K jest monotoniczna (5 ≤ 20 ≤ 80 ≤ wszystkie) w S | średnie w tej kolejności dla obu metod | kolejność odwrotna dla obu | 0,35 |

**Co wtedy znaczyłby wynik:** potwierdzenie L oznacza, że „model świata” w sensie wiedzy ogólnej nie jest potrzebny do zdobycia umiejętności; wystarcza lokalne przewidywanie zmian wokół bieżącej próby. To jest znane w sterowaniu (modele lokalne, uczenie iteracyjne, Broyden), więc nie byłaby to nowość metody, tylko odpowiedź na nasze pytanie.
