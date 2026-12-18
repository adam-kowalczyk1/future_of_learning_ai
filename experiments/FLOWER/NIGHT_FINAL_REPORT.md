# Noc 17/18 grudnia 2026: od ciekawości do zdobywania umiejętności

Raport końcowy. Tylko symulacja, Mac, 0 USD. Każda liczba pochodzi z plików w `logs/`. Najważniejsze przeliczyłem drugi raz osobnym skryptem. Pliki szczegółowe są na końcu.

## Najkrócej

**Agent, któremu na początku nigdy nie wychodzi, może zdobyć umiejętność, jeśli z własnych porażek uczy się, co jego ruch zmienia w świecie, i wybiera następną próbę, wyobrażając sobie jej skutek i porównując go z zamiarem.** Ciekawość tego nie robi: daje wiedzę, nie umiejętność. W prostym świecie 2D to zadziałało wyraźnie (13 z 24 światów, inne metody 0). Na robocie zadziałało słabo i tylko wtedy, gdy mógł powtarzać próbę z tym samym przedmiotem (5 z 16 żyć). To, co działa, to znana metoda klasyczna, nie nasze odkrycie.

## Co zrobiłem

| Część | Stan | Wynik |
|---|---|---|
| E26.1B: modele składające dotyki | skończone | **ODRZUCONE**; najpewniej brak doświadczenia |
| E0: ponowna weryfikacja | skończone | potwierdzone, 8192 z 8192 decyzji zgodnych ze wzorem |
| Przegląd literatury | skończony | ok. 90 prac w trzech częściach |
| Mapa zdolności projektu | skończona | 26 zdolności |
| FLOWER: 14 sposobów uczenia, 4 trudności | skończone | 5 z 7 kryteriów potwierdzonych, 2 nierozstrzygnięte |
| FLOWER-2: co naprawdę działa | skończone | niepewność i rekord do pobicia niepotrzebne |
| FLOWER-3: model lokalny | skończone | w trybie S model z 5 ostatnich prób lepszy; w trudnym H bez różnicy |
| Transfer do robota (bez nauki modelu) | skończone | R1, R2 nierozstrzygnięte, R3 odrzucone |
| E26.1C: robot uczony na własnych uniesieniach | skończone | model zaczyna widzieć uniesienia (0% → 36%); kryterium nierozstrzygnięte |

## Odpowiedzi na 11 pytań

**1. Czego dowiedzieliśmy się o uczeniu dzieci?** Opowieść „dziecko ma w głowie obraz kwiatka, widzi błąd i go poprawia” nie ma dobrego potwierdzenia. Nie znalazłem ani jednej pracy, która śledziłaby ten łańcuch u jednego dziecka. Wiadomo, że:
- małe dzieci motywuje widoczny skutek (ołówek bez śladu porzucały po 21 s, ze śladem bazgrały 72 s);
- zamiar „to ma być kwiatek” działa raczej jak nazwa niż jak wzór;
- najsłabsi rysownicy są ze swoich rysunków najbardziej zadowoleni;
- gdy trzeba wymyślić coś od zera (haczyk z drucika), cel i widoczna porażka nie wystarczają, a jeden pokaz zmienia bardzo dużo.

Dzieci nie mają jednego algorytmu uczenia. „Zero sukcesów” jest u nich prawdopodobnie pozorne: osiągają mnóstwo prostszych celów po drodze.

**2. Jakie mechanizmy warto odwzorować?** Trzy, każdy sprawdzony we FLOWER:
- uczyć się z każdej próby, także nieudanej, co ruch zmienia w świecie;
- wybierać próbę przez wyobrażenie jej skutku i porównanie go z zamiarem;
- móc powtarzać próbę w tej samej sytuacji;
- uczyć się przede wszystkim z ostatnich prób, wokół tego, co robi teraz (model lokalny był lepszy od modelu wszystkiego, co przeżył: FLOWER-3).

Nie warto odwzorowywać „ciekawości” jako drogi do umiejętności. Nie odwzorowaliśmy pokazów ani innych ludzi; w literaturze to najsilniejszy czynnik.

**3. Czego dowiedzieliśmy się o naszym robocie?**
- Nie podnosi, bo nigdy tego nie przeżył. W 2000 ruchach przy dotyku boku przedmiot jechał w górę z chwytakiem w 5% kroków, a w prawdziwych podniesieniach w 88%. Model nauczył się więc odwrotnej zależności i poprawnie przewidywał własną porażkę.
- Jego modele nie potrafią sobie wyobrazić uniesienia: najwyżej 24 mm nad stołem.
- Gdy ruchy wybiera zamiar „przedmiot wysoko” i robot może powtarzać próbę z tym samym przedmiotem, w 5 z 16 żyć zaczyna go naprawdę unosić (92–388 razy w 2000 ruchach). W pozostałych 11 ani razu.
- Częściej uczy się podrzucać przedmiot: mój zapis zamiaru nagradzał też chwilową wysokość.
- Nauczony ruch prawie nie działa na nowych przedmiotach (2%).

**E26.1C: czy wystarczyło doświadczenie?** Ten sam model, ta sama nauka, ale w danych 101 uniesień, które robot przeżył sam. Model zaczął je zauważać: 36% uniesień zamiast 0%. Błąd przy udanych podniesieniach spadł o 13,2 mm [6,6; 20,2], czyli o 18,6%; próg zapisany przed biegiem wynosił 20%. Werdykt jest więc NIEROZSTRZYGNIĘTY, ale kierunek wyraźny: **głównie brakowało doświadczenia, a nie budowy modelu.** Koszt: przy innych ruchach model pogorszył się o 12–43% i czasem widzi uniesienie, którego nie ma (11%).

**4. Dlaczego dotychczasowa ciekawość nie wystarczała?** Bo szukała tego, czego model **nie wie**, a nie tego, czego robot **nie umie**. W E26 zwiększyła liczbę zdarzeń prawie trzy razy (poruszony przedmiot w 82% ruchów zamiast 29%) i nie dała żadnej nowej umiejętności. We FLOWER ta sama ciekawość dała najlepszą wiedzę (błąd przewidywania 0,31 wobec 0,87 u zwycięzcy) i ani jednego osiągniętego zamiaru. Ciekawość może też w ogóle nie trafić w brakujące doświadczenie: modele nie mogą się nie zgadzać co do skutku, którego żaden z nich sobie nie wyobraża.

**5. Czy agent zdobywa kompetencję mimo początkowego braku sukcesów?** **Tak, we FLOWER (POTWIERDZONE).** W trybie S w pierwszych 20 próbach nikt nie miał sukcesu, a po 400 próbach zwycięska metoda miała go w 13 z 24 światów. **Nie zawsze:** w trudniejszym trybie H nikt w 400 próbach. **Na robocie słabo:** tylko w 5 z 16 żyć i tylko przy powtarzalnej sytuacji. Werdykty R1 i R2 NIEROZSTRZYGNIĘTE, R3 (przeniesienie na nowe przedmioty) ODRZUCONE.

**6. Czy wykorzystuje własne porażki przyczynowo?** **Tak (POTWIERDZONE).** Przetasowanie wyników między próbami sprowadza go do poziomu losu: 0,593 wobec 0,145 przy prawdziwych wynikach. Na robocie też: pamięć pomieszana daje tyle co ślepy. Porażki nie muszą być jednak przechowywane jako spis. Wystarcza, że nauczył się z nich model. Najbardziej uczą porażki częściowe: usunięcie prób z pustą kartką nie zaszkodziło.

**7. Czy potrafi sam znaleźć brakujące doświadczenia?** **Częściowo.** Brakujące doświadczenie pośrednie (ślad kredki, chwilowe uniesienie) wszyscy znajdowali głównie przypadkiem i w podobnym czasie. Mechanizm pomagał dopiero **po** nim: zwycięzca poprawiał wynik 23,5 razy, los 3 razy. Gdy ten pierwszy częściowy sukces jest bardzo rzadki (tryb H, robot), nic nie znajduje go niezawodnie.

**8. Czy klasyczne metody rozwiązują problem lepiej?** **To, co działa, jest metodą klasyczną:** planowaniem z modelem uczonym na bieżąco. Proste metody bez modelu (CMA-ES, poprawianie najlepszej próby) radzą sobie, gdy błąd celu widać od razu (tryb W: 83% światów, ale po ok. 210–270 próbach zamiast 30), i przegrywają, gdy trzeba najpierw spełnić warunek pośredni. Model oszczędza w trybie S mniej więcej cztery razy więcej prób. Na robocie CMA-ES dało uniesienia w 2 z 16 żyć.

**9. Co usunąć z naszej architektury?**
- Ciekawość jako jedyną regułę wybierania ruchów.
- Modele składające dotyki (bez zysku).
- Osobną pamięć porażek i „kamienie milowe” (bez zysku).
- Postęp kompetencji i własne cele w obecnej postaci (na poziomie losu).
- Zamiar opisany chwilową wysokością (prowadzi do podrzucania).

**10. Czy odkryliśmy coś rzeczywiście nowego?** **Nie w sensie metody.** Zwycięski sposób to znane planowanie z modelem zastępczym (bliski krewny: Astudillo i Frazier 2019). Rozkład „kiedy porażka uczy” (widoczność etapu, pamięć, powtarzalność) też jest w literaturze, choć rozproszony. Nowe są tylko ustalenia **o naszym projekcie**:
- dotychczasowy robot miał model świata, ale nie używał go do wybierania prób pod zamiar;
- jego ciekawość była nastawiona na wiedzę, nie na umiejętność;
- nie mógł powtarzać prób.

Do tego jedna rzecz, której nie znalazłem w krótkim przeglądzie: bezpośrednie porównanie 14 reguł wyboru prób przy tym samym modelu, budżecie i świecie z „zerowym sukcesem” na starcie, z kontrolą przetasowanych porażek. To porządek, nie przełom.

**11. Jaki następny eksperyment ma największą wartość?** **E27: robot wybiera ruchy, wyobrażając sobie ich skutek swoim modelem świata i porównując go z zamiarem „przedmiot utrzymany wysoko na końcu”.** Model uczy się na bieżąco, głównie z ostatnich prób, a robot ćwiczy w powtarzalnej sytuacji. Porównanie z dzisiejszym zamiarem bez modelu (5 z 16 żyć) i ze ślepym, 16 żyć, kryteria z góry.

To jest dokładnie to, co we FLOWER zadziałało, a czego robot nigdy nie robił. E26.1C pokazało też, że model robota korzysta z własnych uniesień, więc pętla „próba → model → lepsza próba” ma szansę się domknąć.

Kryterium porzucenia: jeśli model nie da więcej żyć z uniesieniem niż zamiar bez modelu, model świata nie jest drogą do zdobywania umiejętności przez tego robota.

Koszt: ok. 1–2 godzin na życie przy 1000 ruchów, więc 16 żyć to jedna noc na pięciu procesach.

## Najważniejsze liczby

**FLOWER, tryb S** (kredkę trzeba chwycić, 24 światy, 400 prób): najlepszy błąd rysunku (0 = taki sam, 1 = pusta kartka) i odsetek światów z sukcesem:

| Sposób wybierania prób | Błąd | Sukces |
|---|---|---|
| model + zamiar (F) | **0,145** | **54%** |
| model + zamiar, bez dodatków (F0) | 0,178 | 38% |
| ciekawość, niezgoda modeli | 0,413 | 0% |
| podcele od człowieka | 0,499 | 0% |
| poprawianie najlepszej próby | 0,521 | 0% |
| CMA-ES | 0,527 | 0% |
| los | 0,596 | 0% |
| ciekawość: błąd przewidywania / postęp modelu / postęp kompetencji | 0,595 / 0,655 / 0,659 | 0% |

**Robot** (16 żyć po 2000 ruchów, liczba żyć z co najmniej jednym utrzymanym uniesieniem):

| Reguła | Jak w E26 | Przedmiot odstawiany | Jeden przedmiot przez całe życie |
|---|---|---|---|
| ślepy | 2 | 4 | 3 |
| zmiana własnego ruchu | 3 | 2 | 1 |
| **zamiar** | 1 | 4 | **5** (92–388 uniesień) |
| zamiar, pamięć pomieszana | 2 | 1 | 2 |
| rzadkie skutki | 2 | 4 | 3 |
| CMA-ES | – | – | 2 |

W życiach ślepych i pomieszanych było to po 1–2 uniesienia, przypadkiem. W pięciu udanych życiach z zamiarem pierwsze uniesienie przyszło po 259–1647 ruchach, a w ostatnich 200 ruchach robot unosił przedmiot w 8–28% prób.

## Błędy i wyniki negatywne

- **Mój błąd w kodzie FLOWER:** metoda D losowała zamiast planować. Wykryty po pierwszym biegu, D policzone od nowa. Kryteria K1–K7 go nie używały. Zmienił wniosek: niepewność nie jest potrzebna.
- **Mój błąd w opisie zamiaru robota:** liczyła się także chwilowa wysokość, więc robot uczył się podrzucać.
- **Mój błąd w czasie:** pilotaże szły chwilowo jako szósty proces; później wstrzymywałem na ten czas jeden własny proces.
- **Wyniki negatywne:** E26.1B odrzucone; ciekawość, postęp kompetencji, własne cele, rzadkie skutki i hindsight nie dały ani jednego sukcesu w trybie S; robot nie przenosi umiejętności na nowe przedmioty.
- **Nie przeczytane źródła:** część prac zablokowała ochrona przed robotami; oznaczone w przeglądzie.

## Ile to kosztowało

Od zakończenia E26.1B (22:12) do 2:23, czyli około 4,2 godziny z ośmiu dostępnych, na 4–5 procesach. Wliczam w to FLOWER (2208 żyć głównych i przyczynowych oraz 192 przeniesienia, 216 żyć FLOWER-2, 384 FLOWER-3; 15 s na życie ucznia z modelem, 0,5 s bez modelu), robota (304 życia po ok. 1,5 min) i E26.1C (6 nauk po ok. 7 min). 0 USD.

## Pliki

[Dziennik nocy](NIGHT_RESEARCH_LOG.md) · [Literatura o dzieciach](CHILD_LEARNING_LITERATURE.md) · [Mapa zdolności](PROJECT_CAPABILITY_MAP.md) · [Prerejestracja FLOWER](FLOWER_PREREGISTRATION.md), [FLOWER-2](FLOWER2_PREREGISTRATION.md), [FLOWER-3](FLOWER3_PREREGISTRATION.md) · [Wyniki](FLOWER_RESULTS.md) · [Analiza przyczynowa](FLOWER_CAUSAL_ANALYSIS.md) · [Rysunki i krzywe](FLOWER_RYSUNKI.html) · [Teoria zamiaru](THEORY_OF_INTENTION.md) · [Porażka E26](E26_FAILURE_ANALYSIS.md) · [Następny kierunek](NEXT_RESEARCH_DIRECTION.md) · [Raport E26.1B](../../to_human/RAPORT_E26_1B.md)
