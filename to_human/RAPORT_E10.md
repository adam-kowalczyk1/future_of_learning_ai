# E10 — pętla „ćwicz, sprawdź, doucz, przyjmij tylko, jeśli nie gorzej” (Iteracja 102, 2026-12-10)

**Co sprawdzaliśmy:** ramię SO-ARM100 (w symulacji) umie już trochę pchać klocek do zadanego miejsca i obrotu. Czy robi się coraz lepsze, gdy w kółko powtarza: ćwicz 300 pchnięć → sprawdź wynik → doucz się na wszystkim, co zebrało → przyjmij nową wersję tylko, jeśli nie jest gorsza? I czy zysk jest też w rundzie 2 i 3, czy pętla szybko staje?

Porównaliśmy:
- **A** — pełna pętla: każdą rundę ćwiczy najnowsza przyjęta wersja (badany);
- **D** — to samo, ale ćwiczy zawsze wersja początkowa;
- **LOS** — zamiast ćwiczeń do celów 300 losowych pchnięć na rundę;
- **B** — uczy się tylko z prób udanych;
- **C** — jak B, ale sędzia myli się i uznaje też część „prawie udanych” prób;
- **NEG** — skutki nowych pchnięć pomieszane (kontrola: nie powinno pomagać);
- **reguła ręczna** — bez uczenia;
- **uczeń po 10 000 pchnięć** — górny punkt odniesienia.

Dwa klocki: kwadrat i prostokąt. 12 ziaren. Start: uczeń z E9 po 250 pchnięciach. Trzy rundy po 300 pchnięć. Egzamin na 50 stałych celach; trafienie = błąd najwyżej 5 mm i 5°. Kryteria zapisane przed pomiarem (PREREG.md, Iteracja 102).

## Wynik

Odsetek trafień po kolejnych rundach (średnia z 12 ziaren):

| Uczeń | Kwadrat: start | runda 1 | runda 2 | runda 3 | Prostokąt: start | runda 1 | runda 2 | runda 3 |
|---|---|---|---|---|---|---|---|---|
| **A (pełna pętla)** | 0,50 | 0,74 | 0,78 | 0,79 | 0,57 | 0,70 | 0,74 | 0,75 |
| D (ćwiczy wersja początkowa) | 0,50 | 0,74 | 0,76 | 0,78 | 0,57 | 0,70 | 0,74 | 0,75 |
| LOS (losowe pchnięcia) | 0,50 | 0,69 | 0,73 | 0,73 | 0,57 | 0,65 | 0,67 | 0,70 |
| B (tylko próby udane) | 0,50 | 0,69 | 0,74 | 0,77 | 0,57 | 0,63 | 0,68 | 0,72 |
| C (omylny sędzia) | 0,50 | 0,70 | 0,75 | 0,79 | 0,57 | 0,67 | 0,71 | 0,75 |
| NEG (pomieszane skutki) | 0,50 | 0,50 | 0,50 | 0,50 | 0,57 | 0,57 | 0,57 | 0,57 |

Reguła ręczna: 0,60 (kwadrat) i 0,35 (prostokąt). Uczeń po 10 000 pchnięć: 0,85 i 0,84.

Koszt z góry każdego ucznia w pętli: 250 pchnięć na start + 900 pchnięć w trzech rundach.

## Werdykt: NIEROZSTRZYGNIĘTE

Pętla wyraźnie pomaga w rundzie 1, mniej w rundzie 2, a w rundzie 3 prawie staje. Ale nie jest lepsza od prostszej wersji D — a to było warunkiem potwierdzenia.

Ile drogi do ucznia po 10 000 pchnięć pętla pokonuje w kolejnych rundach:

| | runda 1 | runda 2 | runda 3 |
|---|---|---|---|
| Kwadrat | 70% | 12% | 2% |
| Prostokąt | 48% | 17% | 5% |

- Runda 1 spełnia kryterium (co najmniej 30%) na obu klockach.
- Runda 2 spełnia kryterium (co najmniej 15%) tylko na prostokącie.
- Runda 3 jest poniżej progu „pętla stoi” (5%) na obu.
- Po trzech rundach do ucznia po 10 000 pchnięć brakuje 6 punktów procentowych (kwadrat) i 8 (prostokąt).

## Co z tego wynika

1. **Nie ma znaczenia, kto zbiera ćwiczenia.** Pełna pętla (A) i wersja, w której ćwiczy cały czas uczeń początkowy (D), kończą prawie tak samo: 0,79 wobec 0,78 i 0,75 wobec 0,75. Różnica mieści się w rozrzucie między ziarnami.
2. **Ma znaczenie, co się ćwiczy.** Ćwiczenie do celów jest lepsze od losowych pchnięć o 5–6 punktów procentowych na obu klockach. To różnica pewna.
3. **Porażki są przydatne, ale mniej, niż zakładał próg.** Uczenie tylko z prób udanych (B) daje o 2 punkty mniej na kwadracie i o 4 na prostokącie. Próg wynosił 10 punktów. Na prostokącie różnica jest pewna, na kwadracie nie.
4. **Omylny sędzia nie szkodzi.** Uczeń C, któremu sędzia zalicza też część „prawie udanych” prób, nie jest gorszy od B; na prostokącie wypadł o 4 punkty wyżej, ale tej różnicy nie uznaję za pewną. Te dodatkowe próby to po prostu więcej danych.
5. **Bramka „przyjmij tylko, jeśli nie gorzej” to bezpiecznik, nie silnik.** Przy pomieszanych danych odrzuciła prawie wszystkie nowe wersje i robot został na poziomie startu; bez niej spadłby do 0,15 (kwadrat) i 0,11 (prostokąt). Przy zwykłych danych nie poprawiła wyniku w żadnym z 12 ziaren i kosztowała 0,3 punktu procentowego na kwadracie i 1,3 na prostokącie.

Na prostokącie alarm „robot ćwiczy coraz węższy wycinek stołu” zatrzymał pętlę A w 1 z 12 ziaren (w rundzie 3). Na kwadracie nie było żadnego alarmu. Robot nie pogorszył się na łatwych celach w żadnej rundzie.

## Jak trafiły przewidywania

Z 16 przewidywań zapisanych przed pomiarem 9 się sprawdziło, 7 nie.
- **Nie przewidziałem:** że pętla będzie pewnie lepsza od losowej zabawy (dawałem 20%) i że omylny sędzia nie będzie nic kosztował (dawałem 25%, że będzie kosztował co najmniej 5 punktów).
- **Przewidziałem:** że pętla stanie po najwyżej dwóch rundach (70%) i że nie pobije wersji D (dawałem 15%, że pobije).
- Werdykt „odrzucone” oceniałem na 45%, „potwierdzone” na 5%; wyszło „nierozstrzygnięte”.
- Jedno przewidywanie (o rundzie 1) oceniłem według kryterium poprawionego po pilocie; poprawka jest zapisana w prerejestracji.

## Czego to nie mówi

- To symulacja. Na prawdziwym ramieniu „wynik z kotwicy” trzeba najpierw umieć zmierzyć kamerą.
- Trzy rundy po 300 pchnięć i jedna wielkość rundy. Nie wiem, czy większe rundy albo inne douczanie przesunęłyby miejsce, w którym pętla staje.
- Punkt odniesienia „po 10 000 pchnięć” to uczeń tej samej budowy, a nie granica zadania.
- Uczeń to model skutków pchnięcia z przeszukiwaniem. „Tylko próby udane” jest tu wyborem danych, a nie innym sposobem uczenia; przy robocie uczonym naśladowaniem wynik może być inny.
- Bramka i alarmy nie działały w wariantach D i LOS, więc ich wyniki są bez tego zabezpieczenia.

## Co dalej

Jedna propozycja: w architekturze SO-101 przyjąć prostszą wersję pętli — ćwiczenie do celów, douczanie na wszystkich próbach (także nieudanych), bramka jako bezpiecznik — bez wymogu, żeby każdą rundę zbierała najnowsza wersja. Dalszych rund pętli nie liczę, chyba że powiesz „tak”; następny w kolejce jest R4 (bieg trwa) i R4b.

Pełne liczby: `findings.md`, sekcja 1zo; pliki `logs/E10/analysis_main.json` i `logs/E10/dodatkowe_main.json`.
