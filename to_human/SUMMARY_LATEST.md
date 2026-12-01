# Podsumowanie dla człowieka — stan na 2026-12-01 20:10

**W 30 sekund:** po ok. 70 minutach pracy zakończonych jest 6 iteracji i pierwsza Pętla Zewnętrzna. Jedna rzecz jest potwierdzona (robotyka, tylko w symulacji), po stronie LLM nie ma jeszcze żadnego czystego zysku — każda próba tylko przesuwała koszt między osiami. Dwie kolejne iteracje liczą się w tle.

## Werdykty

| Iteracja | Co sprawdzałem | Werdykt | Najważniejsza liczba |
|---|---|---|---|
| 2 + 2b | Mały model świata + polityka trenowana w wyobraźni, ramię z opóźnieniem 50 ms, 50 epizodów | **POTWIERDZONE** (2b) | Błąd 0,102 rad w 8 z 8 seedów; PID strojony bez limitu danych: 0,139; PID z tym samym budżetem: 0,18–0,31 |
| 5 | Ta sama polityka na zmienionym obiekcie, bez ponownego uczenia | **POTWIERDZONE** | Lepsza od PID-oracle na 7 z 7 zaburzeń; najgorsza degradacja 1,77× (opóźnienie 80 ms) |
| 1 | Wagi ternarne przy tej samej liczbie bitów co FP16 | NIEROZSTRZYGNIĘTE | Przy równych tokenach lepsze (1,773 vs 2,037 bitu/bajt), przy równych obliczeniach treningu gorsze (1,773 vs 1,658) |
| 3 | Uczenie przez zliczanie, tablice haszowane bez weryfikacji | ODRZUCONE | 4,27–7,31 bitu/bajt |
| 4 | Uczenie przez zliczanie, dokładne liczniki | ODRZUCONE | 1,736 przy 232 MB; przy 1 MB aż 5,31; najlepszy Transformer 1,658 przy 1 MB |

## Co z tego wynika
- **Robotyka:** w symulacji 30 sekund ruchu (10 epizodów) wystarcza, żeby nauczona polityka pobiła każdy PID, jaki da się nastroić na tym obiekcie. Koszt: ok. 470× więcej arytmetyki na krok niż PID, co w liczbach bezwzględnych jest pomijalne (model analityczny: ~9,5 nJ na krok). Słabość: dotrenowanie na 10 epizodach nie pomaga, a przy opóźnieniu dłuższym niż okno historii akcji szkodzi.
- **LLM:** na tym korpusie i w tej skali najlepszy jest zwykły wąski model FP16 trenowany dłużej. Wagi ternarne oszczędzają tokeny, ale kosztują 2,2× więcej obliczeń treningu do tej samej straty; ich zysk energii przy wnioskowaniu to ~1,07× przy batchu 1 (model analityczny, nie pomiar), bo dominuje pobieranie wag z pamięci. Zliczanie bez gradientu wymienia ~4 rzędy mniej operacji na ~2 rzędy więcej pamięci.
- **Wzorzec:** zysk dało wstrzyknięcie struktury zadania (model dynamiki, historia akcji), nie zmiana arytmetyki.

## Odstępstwo, o którym powinieneś wiedzieć
W Iteracji 2 moje własne kryterium (lepiej niż PID-50 o więcej niż dwa rozstępy) nie zostało spełnione o 0,0001 rad, co wg litery dawało ODRZUCONE. Zapisałem NIEROZSTRZYGNIĘTE, bo kryterium było wadliwe (margines szumu z chwiejności słabszej kontroli), i zrobiłem replikację 2b na pięciu świeżych seedach z kryterium zapisanym przed startem. Dopiero ona dała POTWIERDZONE.

## Co się liczy teraz
- **Iteracja 6 (LLM):** haszowane osadzenia n-gramów uczone gradientem — czy tani odczyt z tablicy zastępuje szerokość sieci przy tych samych obliczeniach. Jest kontrola z przesuniętymi indeksami.
- **Iteracja 7 (robotyka):** okno historii akcji 10 zamiast 5 kroków — czy adaptacja przy opóźnieniu 80 ms zaczyna działać.

## Ograniczenia całości
- Robotyka: własny symulator w PyTorch, stan z propriocepcji (bez wizji), jedno zadanie, bez luzów i strefy martwej serw. Nic nie było uruchamiane na fizycznym robocie.
- LLM: korpus stron man (24 MB, silnie powtarzalny), modele ~0,5–3 M parametrów, 1–2 seedy.
- Energia: wyłącznie model analityczny ze stałymi 7 nm z literatury; żadnego pomiaru dżuli.
- Literatura: liczby z raportu czytały wątki pomocnicze; sam ich w źródłach nie sprawdzałem.

## Do Twojej decyzji (nie blokuje pętli)
- enwik8 (100 MB) dałby porównywalność z literaturą; nie pobrałem go bez Twojej zgody.
- MuJoCo nie ma w tym Pythonie i go nie instalowałem.

## Gdzie co jest
`findings.md` (wpisy iteracji i Pętla Zewnętrzna), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `experiments/PREREG.md` (kryteria zapisane przed każdym testem), `reports/Oszczędny trening modeli od zera.md` (raport z literatury), `logs/`.
