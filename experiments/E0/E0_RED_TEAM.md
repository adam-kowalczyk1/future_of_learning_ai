# E0: próby obalenia wyniku

`redteam.py` powstał przed właściwym testem, `redteam2.py` po nim. Wszystko tu jest eksploracyjne i nie zmienia werdyktu. Liczby: **ZMIERZONE**, 8 ziaren.

## Przecieki i błędy: nie znalazłem

| Próba | Wynik |
|---|---|
| Odczytać tłumienie z numerów, pozycji startowej i nieistotnej liczby | 50%, czyli przypadek |
| Odczytać je z pełnego stanu symulatora przed decyzją | 50% |
| To samo **bez resetu** (sprawdzenie, czy test wykrywa przeciek) | 100%, wykrywa |
| Zegar w chwili decyzji | zawsze 0 |
| Inna kolejność prób | 0 zmienionych decyzji |
| Inne generatory losowe (Philox, MT19937) | 100% trafień |
| Kopie zapisów z nauki w teście | 0 |
| Nauka z potasowanymi zapisami | 5% par zamiast 100% |
| Odwrócona nagroda w danych M1 | wagi identyczne, więc M1 jej nie używa |
| Budżet | te same dane, sieć i liczba kroków dla M0, M1, M1-Q |
| 2000 różnych tasowań | przewaga 43–59 p.p. |
| Przeliczenie z surowego CSV bez kodu analizy | zgodne |

## Co naprawdę osłabia wynik

**1. Banalna reguła robi dokładnie to samo.** Decyzje M1 i progu 50 mm są identyczne w 100% przypadków.

**2. Test prawie powtarza naukę.** Mediana odległości zapisu testowego od najbliższego zapisu z nauki to 0,08 mm. Nowy jest tylko szum.

**3. Poza znanymi światami model zawodzi:**

| Sytuacja, której nie było w nauce | Wzór C2 | Próg C3 | M1 | M1-Q |
|---|---|---|---|---|
| tłumienie 2 (dobra jest akcja 0,50) | 100% | 0% | **12%** | 0% |
| inny cel | 100% | 0% | 96% | 0% |
| sonda 0,25 zamiast 0,50 | 100% | 50% | 86% | 55% |
| sonda 1,00 zamiast 0,50 | 100% | 100% | **40%** | 78% |

M1 nie odkrył prawa „droga jest proporcjonalna do siły”. Nauczył się dwóch znanych przypadków. Nowy cel obsługuje dzięki zaprogramowanemu porównaniu z celem.

**4. Różnorodność pomaga, a sama liczba prób nie:**

| Ta sama sieć, 256 epizodów | tłumienie 2 |
|---|---|
| tylko dwa światy | 18% |
| wiele światów między 1 a 4 i różne sondy | 100% |

Tłumienie 2 leży wewnątrz zakresu drugiego ucznia, więc to interpolacja, a nie wyjście poza doświadczenie.

**5. Duży szum.** Przy szumie 20 mm próg (92%) i M1-Q (91%) wygrywają z M1 (80%) i wzorem (67%). Dla wzoru to spodziewane, bo nie wie, że są tylko dwa światy.
