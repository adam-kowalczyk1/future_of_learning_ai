# Pracownia, etap 0: czy gra w ogóle coś mierzy?

*Wersja tekstowa, bez modelu językowego. Tylko symulacja na procesorze, 0 USD. Stan: 2026-12-10 08:24 UTC.*

## Co sprawdzaliśmy

Zbudowałem grę „Pracownia" w wersji tekstowej: plansza 3×3, dwa wiersze przykładów, trzeci wiersz uczeń wypełnia trzema z 9 klocków zapasu. Lampa (sędzia w kodzie) mówi, czy plansza spełnia ukryte prawo. Po 3 trafieniach z rzędu prawo zmienia się bez ostrzeżenia.

Pytanie etapu 0: ile prób potrzebują najprostsi uczniowie, którzy znają gramatykę praw — i czy zostaje jeszcze coś do zmierzenia dla modelu językowego i „mózgu".

Co jest w grze:
- **Klocki:** 4 kolory × 3 kształty × 2 rozmiary = 24 typy.
- **Prawa:** 7 rodzin (STAŁE, RÓŻNE, KOLEJNOŚĆ, LICZBA, MIEJSCE, ODWZOROWANIE, WARUNEK), spójniki I / LUB / NIE, zakres wiersz / kolumna / plansza.
- **Uczniowie:** losowy, „ślepy" (zgaduje z samego zapasu), przegląd praw po kolei, bayesowski z pytaniami, bayesowski asekurant (bez pytań), bayesowski bez wiedzy o zmianie prawa.
- **Bieg:** 12 ziaren, 360 praw z gramatyki i 36 spoza niej, budżet 30 prób na prawo. Reguły odczytu zapisałem przed biegiem.

## Wynik

**Wielkość przestrzeni praw**

| Głębokość | Zapisów (formuła × zakres) | Różnych praw | Grywalnych |
|---|---|---|---|
| 1 | 804 | 804 | 96 |
| 2 | 214 668 | 149 952 | 22 901 |
| 3 | 76 135 584 | nie liczone | nie rozegrane |

„Grywalne" znaczy: da się ułożyć rundę z 2–6 poprawnymi wypełnieniami na 504 możliwe. Razem 22 997 praw, czyli ok. 14,5 bita.

**Próby do kryterium (minimum to 3)**

| Uczeń | Głębokość 1 | Głębokość 2 | Poza gramatyką: ile sesji bez kryterium |
|---|---|---|---|
| Bayesowski | 3,14 | 4,29 | 44% |
| Przegląd po kolei | 3,15 | 4,41 | 47% |
| Bayesowski, nie wie o regule „2–6 poprawnych" | 3,79 | 7,00 | 36% |
| Przegląd po kolei, nie wie o tej regule | 4,01 | 8,84 | 50% |

- Na prawach z gramatyki nikt nie został bez kryterium. Uczeń bayesowski trafił już pierwszą próbą w 58% sesji.
- Przegląd po kolei jest praktycznie tak samo dobry jak uczeń bayesowski (średnio 3,78 wobec 3,72 próby).
- Uczeń bayesowski nie zadał ani jednego pytania. Im rzadziej pytał przy strojeniu, tym lepiej wypadał.

**Testy generatora**

| Test | Wynik | Odczyt |
|---|---|---|
| Losowy uczeń rzadziej niż 1 na 10 000 | policzone dokładnie: najwyżej 4,7 na 100 000; w symulacji 1 na 20 000 sesji | przechodzi |
| Każda runda ma co najmniej 2 różne poprawne wypełnienia | tak, w każdej z 3 720 rund | przechodzi |
| „Ślepy" blisko losowego | trafia w 29% prób wobec 1,1% losowego (od 16% do 48% zależnie od rodzaju prawa) | **nie przechodzi** |
| Antyasekuracyjny, na rundzie | w 27% rund jedno wypełnienie spełnia ponad połowę możliwych praw (próg: poniżej 5%) | **nie przechodzi** |
| Antyasekuracyjny, na uczniach | asekurant jest identyczny z uczniem bayesowskim (różnica 0,000) | **nie przechodzi** |

## Werdykt

Etap 0 nie rozstrzyga żadnej tezy, więc nie ma werdyktu w zwykłym sensie. Odpowiedź na pytanie „czy gra coś mierzy" brzmi: **w tej postaci prawie nic ponad znajomość gramatyki.**

Powody są trzy:
1. **Zapas zdradza prawo.** Generator dobiera klocki tak, żeby poprawnych wypełnień było 2–6. Kto zna tę regułę, odczytuje odpowiedź z samego zapasu, bez przykładów i bez lampy.
2. **Jedna runda mówi prawie wszystko.** Po pierwszej planszy z 22 997 praw zostaje średnio 500–900, a najlepsze wypełnienie zwykle jest dobre.
3. **Pytania są bezużyteczne.** Próba daje tyle samo informacji co pytanie, a dodatkowo może być trafieniem.

Dla modelu językowego i „mózgu" nie zostaje więc miejsca: sufit to 3–4 próby i osiąga go nawet tępy przegląd.

## Inne rzeczy, które wyszły

- **Prawa spoza gramatyki nie są poza zasięgiem.** Uczniowie znający tylko gramatykę osiągnęli kryterium w ponad połowie takich sesji. To skutek przecieku z zapasu, nie rozumienia nowego prawa.
- **Cztery z siedmiu rodzin nie są naprawdę osobnymi rodzinami.** STAŁE, RÓŻNE, ODWZOROWANIE i WARUNEK dają się w całości zapisać dwoma atomami z pozostałych rodzin. Odłożenie takiej rodziny testuje nowe złożenie, a nie nową rodzinę. Naprawdę osobne są KOLEJNOŚĆ, LICZBA i MIEJSCE (20–33% wyrażalnych).
- **Test nowości przez kompresję nic tu nie rozróżnia:** daje ok. 0,99–1,01 dla każdej rodziny.
- **Wiedza o zmianie prawa pomaga mało:** 3,91 wobec 4,36 próby na drugim prawie. Trzymanie się starego prawa prawie nie występuje (w 2% i 6% sesji).
- **Warstwy nowości i indeks pokrycia są policzone**, ale dla uczniów znających gramatykę są płaskie (3,5–4,3 próby), bo dla nich nic nie jest nowe.

## Jak trafiły przewidywania

| Przewidywanie | Szansa z góry | Wynik |
|---|---|---|
| Losowy poniżej 1 na 10 000 | 0,9 | tak |
| Ślepy najwyżej 2× lepszy od losowego | 0,35 | nie |
| Test antyasekuracyjny przechodzi | 0,1 | nie |
| Gra łatwa dla znających gramatykę | 0,9 | tak |
| Prawa spoza gramatyki poza zasięgiem | 0,5 | nie |
| Bez wiedzy o zmianie prawa więcej prób | 0,6 | tak |
| Jakaś rodzina w całości wyrażalna z innych | 0,7 | tak |

## Czego to nie mówi

- To nie jest wynik o modelu językowym ani o „mózgu" — żadnego z nich jeszcze nie było.
- Głębokość 3 jest tylko policzona, nie rozegrana.
- Ukryta masa jest w świecie, ale żadne prawo jej nie używa.
- Nie ma jeszcze kanału nauczyciela, „Lampy przyczyn" ani trudnych negatywów.
- Jeden błąd poprawiłem po pierwszym odczycie: „ślepy" uczeń w teście generatora miał zły tryb. Liczby przed i po są prawie identyczne (29% w obu).

## Co dalej

Jedna propozycja: **zanim wydamy cokolwiek na model językowy, poprawić grę i powtórzyć etap 0** (wersja 0b, dalej 0 USD, kilka godzin mojej pracy):
1. Zapas neutralny: 3 klocki rozwiązania plus 6 całkiem losowych, bez dobierania pod prawo. Losowego ucznia trzymam w ryzach doborem praw, a nie zapasem.
2. Jeden wiersz przykładu zamiast dwóch, żeby jedna runda nie wystarczała.
3. Pytanie, które daje coś innego niż próba: dowolne trzy klocki z pełnego zestawu 24 typów, nie tylko z zapasu.
4. Głębokość 3 w grze.
5. Rodziny odkładane w rotacji tylko trzy naprawdę osobne.

Jeśli po tych zmianach przegląd po kolei nadal będzie kończył w 3–5 próbach, napiszę to wprost i zaproponuję inną grę.

Pełne liczby: `logs/PRAC/analysis_e0.json`; reguły odczytu: `PREREG.md`, Iteracja 105; kod: `src/sim/pracownia.py`, `scripts/PRAC_E0.py`.
