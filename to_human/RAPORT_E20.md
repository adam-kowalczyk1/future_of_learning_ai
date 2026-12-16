# Raport E20: nowe czynności w nieznanych światach (16.12.2026)

Pełny bieg: 24 ziarna, wszystkie warianty, kryteria zapisane przed pomiarem (PREREG, Iteracja 120 i dopisek 2). Wykresy i odtwarzane przebiegi symulacji: `to_human/RAPORT_E20.html`. Dane: `logs/E20/`. Tylko symulacja, Mac, 0 USD. Przedziały 95%, jeśli nie napisano inaczej.

## Odpowiedź
**POTWIERDZONE, ale na samej granicy progu.** Robot, który sam rozpoznaje warunki po kilku pchnięciach, wykonał nowe czynności w nieznanych światach w **60%** pierwszych prób. Ten sam robot bez tej umiejętności: **55%**. Zysk wynosi +0,051 [+0,021; +0,084] (przedział 98,3%), a próg wynosił +0,05. Przy czterech udanych próbach mniej (na 2592) wynik byłby poniżej progu.

**To nie jest dowód, że robot sam odkrywa nową fizykę.** Trzy powody:
1. **Zysk jest tam, gdzie nowy świat przypomina znany.** Pomaga przy masie ×3, nachyleniu 16° i krótszym klocku na stole 14°. Przy nachyleniu 7°, większym tarciu i kombinacji zmian nie widać go wcale.
2. **Prostsza metoda nie jest gorsza.** Zwykła średnia z błędów przewidywania daje 62%, a nasz sposób odczytywania zmiennej 60%. W samym przewidywaniu prosta metoda jest wyraźnie lepsza.
3. **Jedna zmienna nie wystarcza** w pięciu z sześciu nowych światów.

## Testy zapisane przed biegiem (przedziały 98,3%)
| przewaga robota ze zmienną nad… | 1000 pchnięć (decyduje) | 4000 pchnięć (drugorzędny) |
|---|---|---|
| robotem bez zmiennej (próg +0,05) | +0,051 [+0,021; +0,084] | +0,086 [+0,055; +0,116] |
| adaptacją wag | +0,059 [+0,029; +0,090] | +0,079 [+0,054; +0,105] |
| losową wartością zmiennej | +0,067 [+0,041; +0,092] | +0,123 [+0,095; +0,151] |
| **werdykt** | **POTWIERDZONE** | reguła spełniona |

Przed biegiem dawałem głównemu wynikowi tylko 8% szans. Myliłem się.

## Wszystkie roboty: sukces pierwszej próby w nowych światach
| robot | 1000 pchnięć | 4000 pchnięć |
|---|---|---|
| prawdziwa dynamika (górna granica) | 0,86 | – |
| uczony od zera w danym świecie na 1000 pchnięciach | 0,75 | – |
| najlepsza możliwa wartość jednej zmiennej | 0,65 | 0,71 |
| prosta statystyka | 0,62 | 0,69 |
| **odkryta zmienna** | **0,60** | **0,68** |
| ta sama sieć, ignoruje obserwacje | 0,57 | 0,61 |
| bez zmiennej | 0,55 | 0,59 |
| adaptacja wag | 0,54 | 0,60 |
| losowa wartość zmiennej | 0,54 | 0,55 |

---

## Twoje pytania

### 1. Sześć nieznanych światów
| świat | ze zmienną | bez | zysk przy 1000 | zysk przy 4000 | uczony w tym świecie |
|---|---|---|---|---|---|
| *znany 14° (kontrola)* | 0,62 | 0,55 | +0,07 [+0,03; +0,12] | +0,22 [+0,18; +0,26] | 0,75 |
| masa ×3 | 0,67 | 0,53 | **+0,14** [+0,10; +0,19] | **+0,25** [+0,19; +0,30] | 0,77 |
| nachylenie 16° | 0,22 | 0,14 | **+0,08** [+0,03; +0,13] | **+0,09** [+0,03; +0,14] | 0,59 |
| krótszy klocek | 0,71 | 0,64 | **+0,07** [+0,03; +0,12] | **+0,11** [+0,06; +0,16] | 0,78 |
| tarcie 0,6 | 0,63 | 0,60 | +0,03 [−0,03; +0,11] | +0,00 [−0,06; +0,06] | 0,77 |
| nachylenie 7° | 0,68 | 0,69 | −0,01 [−0,06; +0,04] | +0,00 [−0,05; +0,05] | 0,76 |
| kombinacja | 0,71 | 0,72 | −0,01 [−0,08; +0,05] | **+0,07** [+0,02; +0,13] | 0,81 |

- **Masa ×3 prawie nie zmienia pchnięć**, co zapisałem jeszcze przed pilotem. To w praktyce znany stół 14°. Po usunięciu tego świata zostaje +0,033 [−0,001; +0,070] przy 1000 i +0,055 [+0,024; +0,085] przy 4000 (przedziały 98,3%, obliczenie po obejrzeniu wyników).
- **Nachylenie 16° jest najtrudniejsze.** Klocek jest tam bliski samodzielnego zsuwania. Robot z dzieciństwa osiąga 0,22, a uczony na miejscu 0,59.

### 2. Pierwsza próba bez zmiany wag
60% przy 1000 pchnięciach dzieciństwa i 68% przy 4000. Wagi są zamrożone, zmienia się tylko jedna liczba.

### 3. Porównanie z prostą statystyką i adaptacją wag
- **Adaptacja wag nie pomogła:** −0,01 [−0,03; +0,01] wobec braku adaptacji. Sprawdziłem cztery szybkości uczenia i żadna inna nie była lepsza o więcej niż 1,3% błędu. Inna liczba kroków uczenia mogłaby dać inny wynik.
- **Prosta statystyka jest co najmniej tak dobra:** +0,02 [−0,01; +0,05] w zadaniach. W przewidywaniu ma błąd mniejszy o 11% po 5 pchnięciach i o 15% po 20.
- **Znalazłem słabość naszej metody:** kolejne pchnięcia jej nie poprawiają (błąd po 20 i po 5 jest taki sam). W światach 7° i tarcie 0,6 jej błąd jest o 19% większy niż u robota bez zmiennej.

### 4. Osobno dla czynności
| czynność | ze zmienną | bez | prosta statystyka | zysk przy 1000 | zysk przy 4000 |
|---|---|---|---|---|---|
| obrót | 0,81 | 0,78 | 0,83 | +0,02 [−0,01; +0,05] | +0,04 [+0,00; +0,07] |
| wąskie przejście | 0,45 | 0,39 | 0,45 | +0,07 [+0,03; +0,11] | +0,11 [+0,06; +0,15] |
| ominięcie przeszkody | 0,55 | 0,49 | 0,59 | +0,06 [+0,01; +0,11] | +0,12 [+0,08; +0,16] |

Zmienna pomaga tam, gdzie jednego błędu nie da się naprawić. Tak samo było w E19. Pełna tabela 7 światów × 3 czynności jest w wersji HTML.

### 5. Ile dają ruchy diagnostyczne: 0, 1, 2 czy 5?
| pchnięcia diagnostyczne | 0 | 1 | 2 | 5 |
|---|---|---|---|---|
| sukces | 0,59 | 0,58 | 0,61 | 0,60 |

**Różnic nie widać.** Pięć pchnięć wobec zera daje +0,013 [−0,008; +0,035]. Robot rozpoznaje świat także z pchnięć wykonywanych w samym zadaniu. Przy równej liczbie interakcji, czyli bez diagnostyki, zmienna nadal pomaga: +0,038 [+0,014; +0,064].

### 6. Czy jedna zmienna wystarcza na kilka zmian naraz?
**Nie.** Mierzyłem, jaką część błędu usuwanego przez naukę od zera w danym świecie usuwa ustawienie jednej zmiennej na najlepszą wartość. Próg „wystarcza” wynosił 0,7.

| świat | odzyskana część | odczyt |
|---|---|---|
| kombinacja czterech zmian | 0,54 [0,48; 0,60] | nie wystarcza |
| krótszy klocek | 0,55 [0,50; 0,59] | nie wystarcza |
| nachylenie 16° | 0,53 [0,51; 0,55] | nie wystarcza |
| nachylenie 7° | 0,30 [0,19; 0,41] | nie wystarcza |
| tarcie 0,6 | 0,30 [0,19; 0,39] | nie wystarcza |
| masa ×3 | 0,71 [0,67; 0,74] | nierozstrzygnięte |

**Ten wynik nie dowodzi, że druga zmienna pomoże.** Robot poznał w dzieciństwie tylko dwa światy, więc nie miał z czego ułożyć drugiej zmiennej. Brakująca część może też wynikać z samego zakresu doświadczeń. Rozdzielenie tych przyczyn to zadanie E21.

### 7. Czy więcej doświadczenia poprawia generalizację?
| zysk z 4000 zamiast 1000 pchnięć | nowe światy | znany świat |
|---|---|---|
| ze zmienną | +0,074 [+0,048; +0,098] | +0,153 [+0,102; +0,204] |
| bez zmiennej | +0,039 [+0,020; +0,057] | +0,007 [−0,028; +0,044] |

**Poprawia, ale robot ze zmienną zyskuje dwa razy więcej w świecie znanym.** Miejsce nauki liczy się bardziej niż jej ilość: 1000 pchnięć w docelowym świecie daje 0,75, a 4000 pchnięć w dwóch innych światach 0,68.

## Koszty osobno
| robot | dzieciństwo | diagnostyka na zadanie | pchnięcia w zadaniu | wejście w strefę zakazaną |
|---|---|---|---|---|
| bez zmiennej | 1000 | 0 | 3,8 | 44% |
| ze zmienną, bez diagnostyki | 1000 | 0 | 3,9 | 41% |
| **ze zmienną** | 1000 | 5 | 3,8 | 39% |
| ze zmienną | 4000 | 5 | 3,7 | 32% |
| uczony od zera | 1000 **w każdym nowym świecie** | 0 | 4,1 | 25% |

Obliczenia trwały 2 h 11 min na pięciu procesach.

---

## Ograniczenia
- **Wynik główny jest kruchy względem progu.** Zysk jest wyraźnie większy od zera (19 z 24 ziaren, p ≈ 0,001), ale po usunięciu pojedynczego ziarna spada poniżej +0,05 w 8 z 24 przypadków. Powtórzenie biegu dałoby średnią ponad progiem mniej więcej co drugi raz. Trzy niezależne biegi (E19, E19-R, E20) dały jednak prawie to samo: +0,055, +0,050 i +0,051.
- **Test przy 4000 jest drugorzędny.** Nie ma poprawki na drugi budżet.
- **Najlepszą wartość zmiennej wybrałem na tych samych 200 pchnięciach, na których liczę błąd.** To zawyża odzyskaną część, więc odczyt „nie wystarcza” jest ostrożny.
- **Robot zna wymiary klocka** i dostaje jego położenie z szumem, bez kamery. Strefy zakazane nie są bryłami.
- **Nowe czynności to nowe cele tej samej umiejętności**, czyli pchania jednego klocka.

## Wniosek
Pomysł „zamrożony model i jedna liczba opisująca świat” działa i przy 1000 doświadczeń daje około 5 punktów procentowych. Nasz sposób odczytywania tej liczby nie jest jednak lepszy od prostej średniej. Najwięcej brakuje w światach innych niż te z dzieciństwa.

**Dalej:** w E21 prosta statystyka musi być punktem odniesienia, a dzieciństwo musi zawierać wiele różnych światów. Inaczej robot nie ma z czego odkryć drugiej zmiennej.
