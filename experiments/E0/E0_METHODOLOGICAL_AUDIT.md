# E0: audyt metodologiczny

Napisany po kalibracji i pilotażu (ziarna 1000–1003), **przed** zamrożeniem protokołu i przed właściwym testem.

**Brak materiałów:** dokumenty `00`–`06` i `E0_pilot_ODE.zip` nie dotarły z poleceniem. Nie ma ich w repozytorium ani na tym komputerze. Protokół opiera się wyłącznie na treści polecenia. Zgodności z tamtymi dokumentami nie sprawdziłem (NIEZWERYFIKOWANE).

## Odpowiedzi na osiem pytań

1. **Czy to mierzy wykorzystanie doświadczenia?** Tak, w wąskim sensie: czy liczba z poprzedniej próby zmienia następny wybór. Nie mierzy samodzielnego zapisywania ani uczenia się uczenia.
2. **Czy da się to rozwiązać bez pamięci?** Nie. W każdej parze poprawne są dwie różne akcje, więc polityka deterministyczna bez historii ma najwyżej 50% przypadków i 0% par, a losująca najwyżej 25% par. (WYPROWADZONE MATEMATYCZNIE)
3. **Czy tłumienie może przeciekać?** Mogłoby przez położenie, prędkość i stan po sondzie. Dlatego przed decyzją jest pełny reset, a kod sprawdza, że stan symulatora w obu gałęziach jest identyczny co do bitu. Zegar, szum, pozycja startowa i kolejność są w parze te same.
4. **Czy podmiana wyniku sondy jest poprawną interwencją?** Tak, dla zapisu: zmienia się jedno pole wejścia, a nowa wartość pochodzi z prawdziwej próby w drugiej gałęzi. Nie jest to interwencja w świat.
5. **Czy tasowanie tworzy nienaturalne dane?** Nie. Permutacja w obrębie ziarna zachowuje rozkład wartości. Około połowa zapisów po tasowaniu nadal pasuje do świata, więc największa możliwa przewaga to około 50 p.p.
6. **Czy statystyka wystarczy?** Tylko częściowo, patrz problemy 1 i 2.
7. **Czy są prostsze rozwiązania?** Tak. Jeden próg (50 mm) rozwiązuje zadanie w całości.
8. **Zapamiętywanie czy użycie podanej informacji?** Wyłącznie użycie informacji podanej na wejście.

## Znalezione problemy i decyzje

| # | Problem | Decyzja przed zamrożeniem |
|---|---|---|
| 1 | Bez losowości wszystkie pary są kopiami jednej pary | Losowa pozycja startowa (±5 mm) i szum pomiaru 1 mm, wspólne dla obu gałęzi |
| 2 | 256 par nie jest niezależnych. Przy samych sukcesach bootstrap daje przedział zerowej szerokości | Jednostką jest ziarno. Dodatkowo podaję dokładną dolną granicę dla odsetka ziaren: przy 8 na 8 to 0,69 |
| 3 | Placebo nic nie sprawdza, jeśli model nie dostaje niczego nieistotnego | Model ma wejście z losową, nieistotną liczbą. W pilotażu M0 zmieniał po placebo 44% decyzji, więc ten test da się oblać |
| 4 | Kryterium bezpieczeństwa spełnia się samo: najgorsza akcja daje 165 mm przy granicy 200 mm | Zostaje, bo jest w poleceniu, ale nie jest dowodem |
| 5 | Próg 15 p.p. jest łagodny wobec możliwych 50 p.p. | Bez zmian, opisane |
| 6 | M0 przewiduje średnią i bywa gorszy od stałej akcji | Uczciwą granicą „bez historii” jest C1, a nie M0 |
| 7 | W M1 porównanie przewidywania z celem jest zaprogramowane | Dodałem M1-Q: uczy się z samego „trafiłem / nie trafiłem”, bez porównywania z celem |
| 8 | Pary testowe to te same dwa światy co w nauce. Nowe są tylko szum i pozycje | Osobne testy eksploracyjne: nowe tłumienie, nowy cel, nowa siła sondy |
| 9 | Zaliczenie E0 przez próg oznacza, że GO nie dowodzi inteligencji | GO znaczy tylko: procedura działa i wolno iść dalej |

## Wcześniejsze eksperymenty

E14 nie wykazał, że modele uczące się bez demonstracji korzystają z pojedynczego wyniku próby (`findings.md`, 1zz-e i 1zz-f). Tamten test miał małą moc, bo próby trafiały w 0–20%. E0 usuwa tę wadę: kontrola dodatnia trafia w 100%.

## Pilotaż ODE

Pliku nie miałem, więc przeliczyłem zadanie od nowa (`ode.py`, 256 par, szum 1 mm): estymator 100%, brak pamięci 50%, poprawna zmiana po podmianie 100%, zmiana po ponownym pomiarze 0%, tasowanie około 50%. Liczby z polecenia są więc wiarygodne, ale wynikają wprost z konstrukcji zadania.
