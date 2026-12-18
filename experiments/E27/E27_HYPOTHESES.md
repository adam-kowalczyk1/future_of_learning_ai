# E27: hipotezy i testy dla poziomów L0–L7

18 grudnia 2026. Każdy test ma warunek obalenia. „Model ciała” to przewidywanie, gdzie znajdzie się obserwowany punkt (czubek szczęki), z odczytów enkoderów lub z wysłanego polecenia.

| Poziom | Pytanie | Test | Obalenie |
|---|---|---|---|
| L0 zapamiętanie | czy odtwarza to, co już widział | błąd na własnych danych uczących | błąd > 2× szum pomiaru |
| L1 interpolacja | czy przewiduje nowe ustawienia z tego samego obszaru | T0 | średni błąd > 10 mm przy 1000 interakcji |
| L2 nowe kombinacje | czy łączy znane kąty w nieznane połączenia | T1 (dziura w danych), T2 (4–6 kanałów naraz), T5 (różne ustawienia, ten sam punkt) | błąd T1 lub T2 > 2× błąd T0 |
| L3 ekstrapolacja | czy przewiduje poza zbadanym obszarem | T3; nachylenie błędu względem odległości czubka od najbliższego znanego punktu | T3 > 2× T0 + 5 mm albo nachylenie > 10 mm na 100 mm |
| L4 adaptacja | czy po nieznanej zmianie ciała szybko wraca do dawnej trafności | E27.2: błąd po 0, 1, 5, 10, 25, 50, 100 interakcjach; kontrola bez zmiany; powrót do starego ciała | po 25 interakcjach błąd > 1,5× błąd sprzed zmiany i nie lepiej niż nauka od zera |
| L5 własne eksperymenty | czy wybiera ruchy, które szybciej uczą | E27.3: 7 reguł przy równym budżecie | żadna reguła nie lepsza od losowych płynnych ruchów |
| L6 wiedza w nowej umiejętności | czy model ciała pomaga sięgać do celu | E27.5: liczba prawdziwych prób do 10 mm | planowanie modelem nie lepsze od optymalizacji na prawdziwych próbach |
| L7 przyspieszenie | czy kolejna zmiana ciała idzie szybciej | E27.2: powrót do starego ciała i druga zmiana | powrót nie szybszy niż pierwsza adaptacja |

## Główne hipotezy do obalenia

- **H1 (Alloy).** Zwykła sieć (MLP) dobrze interpoluje, ale poza zbadanym obszarem jej błąd rośnie mniej więcej liniowo z odległością. Pilotaż wskazuje na „tak” (3 mm w środku, 75–108 mm poza).
- **H2 (struktura).** Model z poprawną klasą struktury (łańcuch przegubów obrotowych) ekstrapoluje, bo poza danymi nie ma czego zgadywać. To jest **identyfikacja parametrów** przy podanej klasie, nie odkrywanie anatomii.
- **H3 (odkrycie kolejności).** Kolejność przegubów (która część ciała jest „za” którą) da się ustalić z samych danych, bez znaczników na każdej części, przez porównanie konkurujących hipotez.
- **H4 (wie, czego nie wie).** Rozrzut zespołu modeli rośnie tam, gdzie rośnie błąd.
- **H5 (zmiana ciała).** Po zmianie geometrii model ze strukturą wraca szybciej, bo zmienia kilka parametrów, a nie całą funkcję. Pamięć krótka pomaga przy dużej zmianie, szkodzi przy jej braku.
- **H6 (aktywne eksperymenty).** Wybór ruchów rozstrzygających między hipotezami o ciele (Bongard 2006, Box–Hill 1967) daje szybszą diagnozę niż ruchy losowe. Nie jest to nowy mechanizm, tylko pomiar przy równym budżecie.
