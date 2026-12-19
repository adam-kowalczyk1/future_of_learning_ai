# E27: testy przyczynowe

19 grudnia 2026. Kryteria dopisałem do [E27_PREREGISTRATION.md](E27_PREREGISTRATION.md) (część 3) o 17:45, przed uruchomieniem testów (ruszyły o 18:01). Wcześniej progów nie było. Kod: `przyczyny.py`, wyniki: `logs/E27/przyczyny/s0..s11.json`. Mediany i liczby robotów policzyłem osobnym kodem na surowych plikach.

Model łańcucha z kolejnością przegubów znalezioną przez M5 w E27.1 oraz MLP, oba uczone na 1000 ruchach dzieciństwa. 12 robotów.

## Wyniki

| Nr | Co zrobiono | Wynik (mediana z 12 robotów) | Próg | Werdykt |
|---|---|---|---|---|
| Ka | usunięcie jednego doświadczenia najbliższego punktowi egzaminu | zmiana przewidywania: łańcuch 0,09 mm, MLP 0,81 mm | < 1 i < 2 mm | **POTWIERDZONE** |
| Kb | podmiana skutków 50 doświadczeń w jednym obszarze (+3 cm) | zmiana blisko/daleko: łańcuch 2,7×, MLP 8,1×; sięganie w tym obszarze gorsze o 0,9 mm | ≥ 3× oba modele **i** > 10 mm | **ODRZUCONE** |
| Kc | tasowanie skutków (ten sam rozkład, zerwane pary) | błąd T0 rośnie 83× (łańcuch, 2,7 → 214 mm) i 76× (MLP, 3,3 → 256 mm) | ≥ 10× | **POTWIERDZONE** |
| Kf | losowa wartość enkodera szczęki (kanał bez wpływu na czubek) | zmiana przewidywania łańcucha 0,07 mm; MLP 0,79 mm | łańcuch < 1 mm | **POTWIERDZONE** (u 2 robotów 1,8 i 2,0 mm) |
| Kh | dwa identyczne modele; ten sam eksperyment (10 prób) w dwóch światach: ciało bez zmiany i ramię −10% | decyzje różnią się średnio o 0,99 rad; każdy bliźniak lepszy w swoim świecie u 8 z 12 robotów | > 0,02 rad **i** ≥ 9 z 12 | **ODRZUCONE** (8 z 12) |
| e, g | wyzerowanie kontekstu, powrót do starego ciała | przed adaptacją 27,0 mm, po 2,85 mm; wyzerowany kontekst 27,0 mm; powrót z pamięcią starego kontekstu 2,7 mm | bez progu | **bez werdyktu**: wyniki równe z definicji |

## Co to znaczy prostymi słowami

- **Model korzysta z par „polecenie → skutek”** (Kc): gdy pary się zerwie, a skutki zostaną te same, model przestaje działać. To podstawowe sprawdzenie, że uczy się zależności, a nie rozkładu.
- **Wiedza nie siedzi w jednym doświadczeniu** (Ka) i **model łańcucha ignoruje kanał, który nie wpływa na czubek** (Kf). Łańcuch robi to wyraźniej niż MLP: około 0,1 mm wobec 0,8 mm.
- **Łańcuch jest globalny, a nie lokalny** (Kb): podmiana skutków w jednym obszarze rozlewa się na cały model (2,4 mm daleko wobec 5,8 mm blisko). MLP jest bardziej lokalny (14 mm blisko, 1,8 mm daleko). Sięganie prawie się nie pogarsza (0,9 mm), bo 50 złych punktów wśród 1000 w modelu o kilkudziesięciu parametrach niewiele zmienia. Test był źle pomyślany dla łańcucha: zakładałem lokalność, której ten model z założenia nie ma.
- **Bliźniaki** (Kh): ta sama wiedza i różne wyniki jednego eksperymentu dają różne modele. Bliźniak, który widział ramię −10%, sięga w tym świecie lepiej (16,4 wobec 19,4 mm średnio). Bliźniak bez zmiany sięga lepiej w świecie bez zmiany (15,3 wobec 19,6 mm). Jednak tylko u 8 z 12 robotów obie strony się zgadzają, a próg wynosił 9. Różnica decyzji (0,99 rad) nie znaczy wiele, bo funkcja sięgania losuje 3000 kandydatów, więc decyzje różnią się także przy identycznych modelach. Próg 0,02 rad był źle dobrany.

## Słabe strony testów

- Funkcja sięgania w testach b i h to przegląd 3000 losowych ustawień. Wykonanie decyzji przechodzi przez uprzywilejowaną funkcję `katy` (prawdziwe kąty z odczytów enkoderów). Błąd sięgania wynosi 13–15 mm nawet bez zakłóceń, więc test sięgania jest mało czuły.
- Testy e i g nic nie testują ponad E27.2: „wyzerowany kontekst” to model sprzed adaptacji, a „pamięć starego kontekstu” to model sprzed zmiany. Wykryłem to przed biegiem i zapisałem w prerejestracji.
- Próg Kh (różnica decyzji) i oczekiwanie lokalności w Kb ustaliłem bez pilotażu. Oba okazały się słabo dopasowane do modelu. Werdyktów nie zmieniam.
