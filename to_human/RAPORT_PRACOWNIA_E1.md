# Pracownia, etap 1: czy model językowy odkrywa ukryte prawo? (Iteracja 106, 2026-12-10)

**Co sprawdzaliśmy:** w grze tekstowej obowiązuje ukryte prawo (np. „w każdym wierszu trzy różne kolory"). Uczeń ma 30 ruchów, żeby trafić 3 razy z rzędu. Potem prawo zmienia się na inne. Pytania były dwa:
1. Czy model językowy gra lepiej, gdy **kod odrzuca jego hipotezy sprzeczne z historią** („eliminacja"), niż gdy gra sam („goły")?
2. Czy **słownik od nauczyciela** pomaga uczyć się kolejnego prawa?

12 ziaren, po 7 praw na ziarno, model claude-haiku-5-5. Kryteria zapisane przed pomiarem.

## Wynik

Pole od 0 do 1 (wyżej = szybciej odkryte prawo; 0 = nieodkryte w 30 ruchach):

| Uczeń | Pierwsze prawo | Drugie prawo | Nie odkrył pierwszego |
|---|---|---|---|
| Bayesowski (zna wszystkie możliwe prawa) | **0,61** | **0,61** | 7% |
| Przegląd praw po kolei | 0,41 | 0,37 | 38% |
| Model + eliminacja + słownik | 0,38 | 0,41 | 49% |
| **Model + eliminacja** | 0,33 | 0,36 | 54% |
| Model + eliminacja + wiadomości przemieszane (kontrola) | 0,30 | 0,29 | 58% |
| Model goły | 0,28 | 0,14 | 42% |

## Werdykty

- **Eliminacja: NIEROZSTRZYGNIĘTE.** Przewaga nad gołym modelem to +0,048, a próg wynosił +0,05 i pewność, której też zabrakło (p = 0,22).
- **Nauczyciel: NIEROZSTRZYGNIĘTE.** Słownik nie przyspieszył nauki drugiego prawa względem pierwszego: +0,009, czyli praktycznie zero.

Pewne jest co innego: **oba warianty modelu są daleko za uczniem bayesowskim** (o 0,28 i 0,33). Ten kosztuje 0 USD.

## Wynik w warstwach nowości (pierwsze prawo, po 12 praw)

| Uczeń | T0 | T1 | T2 | T3a | T3b | T4 | G⁺ |
|---|---|---|---|---|---|---|---|
| Bayesowski | 0,63 | 0,61 | 0,60 | 0,74 | 0,47 | 0,63 | 0 |
| Model + eliminacja + słownik | 0,17 | 0,48 | 0,32 | 0,62 | 0,25 | 0,41 | 0 |
| Model + eliminacja | 0,30 | 0,45 | 0,28 | 0,47 | 0,24 | 0,25 | 0 |
| Model + eliminacja + przemieszane | 0,20 | 0,36 | 0,31 | 0,39 | 0,20 | 0,34 | 0 |
| Model goły | 0,29 | 0,29 | 0,23 | 0,43 | 0,19 | 0,28 | 0 |

- **Prawa spoza gramatyki (G⁺): nikt ani razu.** Dwa „sukcesy" z pilota brały się z przecieku w opisie, który naprawiłem.
- Tych uczniów nikt wcześniej nie uczył, więc warstwy nie są dla nich nowością. To poziom odniesienia dla „mózgu" z etapu 3.
- **Indeks pokrycia** nie wiąże się z wynikiem u nikogo. Tego się spodziewałem, bo zacznie coś znaczyć dopiero w etapie 3.

## Dlaczego T3a wychodzi łatwiejsze niż T0

**To przypadek losowania. Warstwa T3a nie jest łatwiejsza i generator niczego nie zdradza.**

- Na **150 nowych parach praw** uczeń bayesowski ma 0,633 na T0 i 0,630 na T3a.
- Do biegu trafiła po prostu łatwiejsza dwunastka: 8 z 12 praw T3a dotyczy wierszy, a w T0 tylko 4. Dla modelu językowego prawa wierszowe są dużo łatwiejsze (0,53 wobec ok. 0,2). U ucznia bayesowskiego zakres tego nie tłumaczy, tam to zwykły rozrzut.
- Wszyscy uczniowie grają te same prawa, dlatego ten sam przypadek widać w każdym wierszu tabeli.

Wniosek: przy 12 prawach na warstwę różnic rzędu 0,1–0,2 nie wolno czytać. W etapie 3 trzeba co najmniej 50.

## Co jeszcze widać (poza zapisanymi kryteriami)

1. **Trudne jest wymyślenie prawa, nie sprawdzenie go.** Model zaproponował prawdziwe prawo tylko w 24 ze 144 przypadków, ale wtedy wygrał za każdym razem.
2. **Mój limit zaszkodził.** Pozwoliłem modelowi z eliminacją na 15 pytań do modelu językowego na prawo. W 63 ze 144 praw to nie wystarczyło i dalej strzelał na oślep; łącznie na oślep było 53% jego ruchów. Werdykt pierwszy dotyczy więc tej okrojonej wersji.
3. **Goły model gubi się po zmianie prawa:** spada z 0,28 do 0,14, a wersja z eliminacją nie spada. To największa różnica między nimi (+0,22 na drugim prawie), ale nie była zapisana wcześniej jako kryterium. Część przyczyny: kod sam czyści starą historię.

Koszt: 35,80 USD, 5 h 19 min. Szacowałem ok. 40 USD i 5 h. Przewidywania: 4 trafne, 5 nietrafnych.

## Czego to nie mówi

- Wynik dotyczy jednego małego modelu w trybie oszczędnym i jednej gry tekstowej.
- Nie sprawdziliśmy nauczyciela, który nie widzi jednej cechy, ani pozostałych kanałów z modelem.

## Co dalej

Przejść do etapu 2 (MuJoCo z idealnym chwytakiem i druga gra, „Lampa przyczyn"). Nie wydawać więcej na ten model w wersji tekstowej.
