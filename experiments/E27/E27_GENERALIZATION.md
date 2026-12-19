# E27.1: interpolacja czy odkrywanie struktury

19 grudnia 2026. 12 robotów, egzamin zamrożony przed nauką. Średni błąd położenia czubka w mm [przedział 95% bootstrap po robotach]. Przewidywanie z odczytów enkoderów; „z polecenia” to przewidywanie skutku wysłanego polecenia (przez model napędów).

## Dzieciństwo 1000 gaworzeń

| Model | T0 w obszarze | T1 dziura | T2 4–6 kanałów | T3 poza obszarem | T3 p95 | T5 inny układ, ten sam punkt | T4 5 poleceń z rzędu | T3 z polecenia | błąd na 100 mm odległości |
|---|---|---|---|---|---|---|---|---|---|
| B0 prawdziwa kinematyka | 1,6 | 1,6 | 1,6 | 1,7 | – | – | – | – | – |
| M0 najbliżsi sąsiedzi | 66,3 | 95,1 | 65,6 | 217,5 | 443 | 179 | 63,1 | 218,9 | 119 |
| M1 MLP | **3,1** [3,0; 3,2] | 4,7 | 3,1 | 72,3 [66,0; 79,9] | 314 | 45,6 | 3,9 | 78,1 | 71 |
| M2 lokalny Jacobian | 30,7 | 45,6 | 30,8 | 181,6 | 510 | 140 | 30,9 | 179,6 | 113 |
| M3 kanały i pary | 19,9 | 40,7 | 19,6 | 147,6 | 538 | 118 | 20,3 | 148,9 | 114 |
| M4 łańcuch, kolejność **podana** | 2,7 | 2,8 | 2,7 | 5,2 [3,7; 6,9] | 10,2 | 4,7 | 3,7 | 25,9 | 0,7 |
| M5 łańcuch, kolejność **odkryta** | **2,7** [2,5; 3,0] | **2,8** | **2,7** | **4,9** [3,6; 6,3] | **9,7** | **4,4** | **3,7** | 25,7 | **0,6** |

## Zależność od liczby doświadczeń (T0 / T3)

| Gaworzeń | MLP | M5 |
|---|---|---|
| 100 | 11,1 / 118,7 | 3,4 / 8,4 |
| 300 | 4,3 / 86,2 | – |
| 1000 | 3,1 / 72,3 | 2,7 / 4,9 |
| 3000 | 2,8 / 67,4 | – |

## Kryteria

| Nr | Teza | Werdykt | Liczby |
|---|---|---|---|
| P1 | MLP interpoluje (L1) | **POTWIERDZONE** | T0 3,1 mm |
| P2 | MLP nie ekstrapoluje | **POTWIERDZONE** | T3/T0 = 23 [21; 26]; 71 mm na 100 mm [67; 77] |
| P3 | Struktura ekstrapoluje | **POTWIERDZONE** | M4: T3 − (2·T0 + 5) = −5,3 [−6,2; −4,2] |
| P4 | Kolejność da się odkryć | **POTWIERDZONE** | 12 z 12 robotów |
| P5 | Odkryta struktura ekstrapoluje lepiej od MLP | **POTWIERDZONE** | M5 − M1 na T3: −67 mm [−76; −61] |
| P6 | Nowe kombinacje (L2) | **POTWIERDZONE** | MLP: T1/T0 = 1,5 [1,2; 1,9], T2/T0 ≈ 1,0 |
| P7 | Wie, czego nie wie | **POTWIERDZONE** | AUROC rozrzutu MLP dla błędów > 20 mm: 0,97 |
| P8 | Struktura oszczędza doświadczenia | **POTWIERDZONE** | M5 po 100 (T3 8,4) lepszy niż MLP po 3000 (67,4) |

## Co to znaczy (i czego nie)

1. **MLP zapamiętuje i interpoluje (L0–L2), nie ekstrapoluje (L3).** Poza obszarem jego błąd rośnie mniej więcej liniowo z odległością, około 71 mm na 100 mm. Trzy razy więcej danych z tego samego obszaru prawie nic nie zmienia (72 → 67 mm). Zgadza się to z teorią (sieci z ReLU poza danymi zachowują się liniowo) i z opisem posta Alloy, którego nie znalazłem.
2. **Łańcuch ekstrapoluje, bo poza danymi nie ma czego zgadywać:** właściwa klasa modelu wyznacza całość z parametrów. Ekstrapolacja pochodzi tu z wiedzy człowieka o klasie, a nie z danych.
3. **MLP dobrze ocenia swoją niewiedzę** (AUROC 0,97). Wie, że poza danymi się myli, choć nie umie tam przewidywać. To pozwoliłoby mu przynajmniej odmówić albo zbadać obszar.
4. **Przewidywanie z polecenia ekstrapoluje gorzej (25,7 mm u M5)**, bo model napędów (polecenie → kąt) nie ma struktury. Najsłabszym ogniwem przy ekstrapolacji jest więc teraz model napędów, a nie geometria.
5. M0, M2 i M3 są słabe nawet w obszarze dzieciństwa. Odległość w 6 wymiarach, w tym kanał bez wpływu, czyni sąsiedztwo mało informacyjnym. Nie stroiłem ich osobno (np. wyboru k), więc ich słabość może być częściowo moją winą.
