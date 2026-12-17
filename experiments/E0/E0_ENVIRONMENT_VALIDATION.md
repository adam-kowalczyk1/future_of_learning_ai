# E0: sprawdzenie środowiska

Wszystko **ZMIERZONE** (`validate_env.py`, `raw/env_validation.csv`, `tests/test_e0.py`), chyba że napisano inaczej. Robot fizyczny nie był użyty.

| Akcja u | b = 4: oczekiwane / MuJoCo | b = 1: oczekiwane / MuJoCo |
|---|---|---|
| 0,25 | 10 / 10,000000 mm | 40 / 40,000000 mm |
| 0,50 | 20 / 20,000000 mm | 80 / 80,000000 mm |
| 1,00 | 40 / 40,000000 mm | 160 / 159,999999 mm |

Wartości z polecenia są poprawne. WYPROWADZONE MATEMATYCZNIE: po zatrzymaniu droga to impuls siły podzielony przez tłumienie, niezależnie od masy.

| Sprawdzenie | Wynik |
|---|---|
| Największa różnica wobec wzoru | 0,00000005 mm |
| Prędkość na końcu etapu | poniżej 0,00000001 m/s |
| Zegar na końcu etapu | zawsze 2,0 s |
| Trzy powtórzenia tej samej próby | identyczne co do bitu |
| Pełny stan po resecie (18 liczb), po próbach w różnych światach | identyczny co do bitu |
| Kolejność światów | bez wpływu |
| Największe wychylenie | 165 mm, granica 200 mm, ogranicznik 250 mm |
| Dotknięcia ogranicznika | 0 |

**Co widzi model:** siłę sondy, jej zmierzony skutek, nieistotną liczbę i cel. Tłumienie, numer pary, ziarno, zegar i stan symulatora nie trafiają do tej struktury. Pilnuje tego test.

**Ograniczenie:** środowisko jest idealnie powtarzalne i liniowe. Szum (1 mm) dotyczy tylko pomiaru.
