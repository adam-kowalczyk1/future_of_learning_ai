# E14 — poprawki przed biegiem głównym (2026-12-12)

Wszystko na Macu, 0 USD. Każdy pomiar to **1 ziarno**, więc to sprawdzenie działania, nie tendencja. Wygrane = odsetek z 30 gier.

## 1. Kontrola pozytywna T4 (sieć uczona wprost na 856 prawach z rodziny T4)
| ramię | prawa T4 z treningu | **nowe prawa T4** |
|---|---|---|
| C (naśladowanie Bayesa) | 0,28 pola | **0,21 pola** |
| A (własne eksperymenty) | 0 | 0,01 |

Rodzinę T4 da się wyuczyć: C ją opanowuje. **Nie trzeba jej zmieniać.**
Ale A uczona na T4 nie rusza z miejsca nawet na prawach, na których trenowała: we własnych grach jej pole przez wszystkie rundy było ok. 0,01. Uczenie się wyłącznie z własnych eksperymentów nie zaczyna się w tej rodzinie.

## 2. Test lampy (gotowe modele, te same gry; wygrane na znanych prawach T0)
| ramię | lampa prawdziwa | przemieszana | ukryta |
|---|---|---|---|
| A | **0,23** | 0,07 | 0,07 |
| AL | **0,20** | 0,07 | 0,03 |
| B | 0,20 | 0,13 | 0,20 |
| C | **0,83** | 0,60 | 0,67 |
| D (stara) | 0,10 | 0,10 | 0,03 |

A, AL i C w grze **korzystają z odpowiedzi świata**: bez prawdziwej lampy wygrywają wyraźnie mniej. B prawie nie. Na nowych prawach różnice są małe, przy 30 grach na warstwę nie do odróżnienia od przypadku. Zastrzeżenie: zapisów z ukrytą lampą sieć nigdy nie widziała w treningu.

## 3. Kontrola D po poprawce
Do tej pory lampy w D mieszałem dopiero PO policzeniu nagrody z prawdziwych wyników, więc część informacji o sukcesie przeciekała do treningu. Teraz najpierw mieszam lampy, a nagrodę liczę z zapisu po przemieszaniu; pilnuje tego test. Wygrane po poprawce: T0 0, T3a 0,10, pozostałe warstwy 0–0,03. Przed poprawką: T0 0,03, T3a 0,13. **Złagodzony wniosek:** D jest najsłabsza, ale to jedno ziarno, a stara wersja D nie była czystą kontrolą.

## 4. Pytania zadawane bez pożytku (diagnoza; poprawka czeka na Twoją zgodę)
| ramię | pytań na grę | gry z limitem pytań w każdej rundzie | powtórzone pytania w grze | wpływ odpowiedzi na następną próbę* |
|---|---|---|---|---|
| A | 19,9 | 72% | 22% | 0,024 |
| AL | 20,0 | 81% | 27% | 0,040 |
| B | 19,6 | 55% | 3% | 0,019 |
| C | 1,4 | 0% | 0% | **0,086** |

\* O ile zmienia się szansa na TAK, którą sieć daje swojej następnej próbie, gdy odpowiedź na pytanie odwrócić.

**Co to znaczy:** A i AL pytają, aż dojdą do limitu, często o tę samą trójkę, a odpowiedź prawie nie zmienia ich następnej próby. Przyczyna leży w regule: sieć pyta o to, czego jest najmniej pewna, a nie o to, co zmieni jej następny ruch.

**Proponowane poprawki (nic nie wdrożone):**
- **P1 (polecam):** decyzję „pytać czy próbować” podejmuje sama sieć, losując rodzaj ruchu ze swojej głowy ruchów. Uczy się jej z nagrody za cały epizod (ten sam AWR co dziś), zamiast stałej reguły „pytaj, gdy niepewna”. Do tego zakaz powtarzania tego samego pytania w grze. Koszt czasu: prawie zero.
- **P2:** sieć pyta o to, co według niej najbardziej zmieni szansę jej najlepszej próby (oczekiwana wartość odpowiedzi). Lepiej uzasadnione, ale własne gry trwałyby ok. 2 razy dłużej.

## 5–7. Statystyka, zapis stanu, CUDA — zrobione
- **Gracz odniesienia na tych samych grach.** Ten, który zna prawa z treningu i ignoruje lampę, wygrywa: T1 0,40, T2 0,17, T3a 0,30, T3b 0,13, T4 0,13. **Na tych samych grach każde ramię sieci jest od niego słabsze** (A, AL, B, D na wszystkich warstwach T1–T4; C na T1, T3b i T4), poza C na T3a (0,53) i T2 (0,17, remis). Uczeń bayesowski wygrywa 97–100%.
- **Plan (`plans/E14.json`, PLAN OK):**
  - porównanie z tym graczem osobno na T1–T4;
  - główne kryterium: przewaga A (i AL) nad B rośnie z pulą 10 → 100 → 856;
  - bootstrap sparowany po ziarnach;
  - rotacja odłożonej rodziny (KOLEJNOSC, LICZBA, MIEJSCE);
  - brak istotności = NIEROZSTRZYGNIĘTE;
  - nowe ramiona CA (start z C) i B ze stałym budżetem na świat.
- **Zapis stanu co 15 min i wznawianie:** sprawdzone na przerwie w środku własnych gier.
- **Wybór urządzenia:** cuda → mps → procesor.
- **AWS przygotowane** (osobna notatka), nic nie uruchomione.

## Co z tego wynika dla biegu głównego
Przy obecnym projekcie sieci przegrywają z graczem, który ignoruje lampę, a A nie uczy się w ogóle w trudnej rodzinie. Bieg główny za ok. 75 USD najpewniej dałby NIEROZSTRZYGNIĘTE z wynikami blisko zera. Dlatego najpierw warto poprawić pytania (P1) i sprawdzić to w jednym pilocie na Macu, za darmo, a dopiero potem wynajmować.

Pliki: `logs/E14/lampa_*.json`, `logs/E14/pytania_diagnoza.json`, `logs/E14/odn_r2_*.json`, `logs/E14/r2_*_N-4_*`, `logs/E14/r2_D_N0_s0_b240k.*` (stara D: `logs/E14/D_stare/`).
