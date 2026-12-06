# E3 — czy sposób zapisu położenia decyduje, ile prób robot potrzebuje po zmianie? (Iteracja 93, 2026-12-06)

**Co sprawdzaliśmy:** ramię sięga do celów w jednym rejonie przestrzeni. Potem coś się zmienia:
- cele w nowym rejonie,
- przesunięta podstawa robota,
- słabszy silnik w jednym stawie,
- albo nowy rejon i słabszy silnik naraz.

Porównaliśmy, ile prawdziwych prób potrzebują uczniowie, którzy różnią się tylko tym, jak „widzą” położenie celu i dłoni:
- współrzędne XY,
- wektor od dłoni do celu,
- populacja „komórek miejsca”,
- zapis dwupiętrowy (zadanie → 2 liczby → mapa ciała).

Do tego klasyka (geometria ramienia + regulator) i kontrola: kod z pomieszanymi polami.

Symulacja, ramię 2-członowe, 12 ziaren. Kryteria zapisane przed pomiarem (PREREG.md, commit 61aa776).

## Wynik

Mediana prób do kryterium (w nawiasie: ile z 12 ziaren doszło w 10 próbach; „—” = większość nie doszła):

| zapis | bez zmiany | nowy rejon | podstawa przesunięta | słabszy silnik | nowy rejon + silnik |
|---|---|---|---|---|---|
| XY | 2 (11) | — (1) | 3 (12) | — (4) | — (0) |
| wektor do celu | 0 (11) | — (4) | **0** (11) | 6 (9) | — (0) |
| komórki miejsca | 0 (12) | **7 (8)** | 3 (11) | 6,5 (9) | — (2) |
| dwupiętrowy | 0 (12) | 7,5 (7) | **0** (12) | **4** (11) | — (0) |
| klasyka | 0 (12) | **0 (12)** | **0 (12)** | — (0) | — (0) |
| kontrola: kod pomieszany | — (0) | — (0) | — (0) | — (0) | — (0) |

Bez żadnej próby w nowym rejonie błąd wynosi: komórki miejsca 0,026, XY 0,042, wektor 0,069 (najlepsza sieć uczona na tym rejonie: 0,019).

Koszt z góry: 0 prawdziwych prób; trening w symulatorze.

## Werdykt: NIEROZSTRZYGNIĘTE

Tezy o zapisie dwupiętrowym nie potwierdziłem. Przy słabszym silniku był lepszy od wektora o 1,6 próby, ale to za mało pewne (p = 0,062, a próg to 0,05). Przy nowym rejonie i słabszym silniku naraz nikt z uczonych nie doszedł do kryterium. Nie zaszło też nic, co by tezę obaliło.

Co z tego wynika:
- **Zmiana geometrii to domena klasyki.** Zna budowę ramienia i położenie podstawy, więc od razu radzi sobie z nowym rejonem i przesuniętą podstawą (12 z 12). Ta przewaga była zapisana z góry.
- **Wśród uczonych zapis ma znaczenie, ale różny przy różnych zmianach.** Wektor do celu nie zauważa przesunięcia podstawy (0 prób). Komórki miejsca najlepiej radzą sobie w nowym rejonie: o 3,5 próby mniej niż XY (p = 0,004).
- **Słabszy silnik jest trudny dla wszystkich.** Klasyka ani razu nie doszła do kryterium, bo jej model nie ma osobnej siły każdego stawu (ta sama wada co w E1).
- **Kontrola z pomieszanym kodem psuje naukę nawet bez zmiany.** Pokazuje tylko, że kod musi być ciągły.

## Czego to nie mówi

- Dokładka 96b porównała komórki miejsca z równie płynnym kodem bez lokalności (12 ziaren). Werdykt: **NIEROZSTRZYGNIĘTE**. Bez żadnej próby w nowym rejonie komórki miejsca są wyraźnie lepsze: koszt 0,026 wobec 0,042 (p = 0,011). Kod płynny startuje tam jak zwykłe XY. Po 10 próbach różnica maleje do 11% (p = 0,10). Lokalność daje więc głównie lepszy start. Pilot na 2 ziarnach sugerował remis i się mylił.
- Jedno proste ramię i cele nieruchome. Klasyka miała przewagę wiedzy o podstawie.
- Wynik „klasyka 0 z 12 przy słabszym silniku” dotyczy klasyki bez osobnej siły stawu. Z poprawną budową mogłaby wypaść tak jak w dokładce E1.

## Co dalej

Jedna propozycja: sprawdzić lepszy start komórek miejsca na drugim ciele (SO-ARM100). Tam przestrzeń robocza jest większa względem szerokości pól, więc efekt lokalności powinien być wyraźniejszy, jeśli jest prawdziwy.

Pliki: `findings.md` (sekcja 1zd), `logs/E3/analysis_main.json`, `PREREG.md` (Iteracja 93), `plans/E3.json`, `scripts/E3.py`, `scripts/E3_analyze.py`.
