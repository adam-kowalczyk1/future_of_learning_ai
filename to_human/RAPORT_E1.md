# E1 — czy robot, który najpierw „poznał swoje ciało”, szybciej wraca do formy po usterce? (Iteracja 92, 2026-12-06 03:35 UTC)

**Co sprawdzaliśmy:** robot najpierw przez 50 krótkich epizodów rusza się swobodnie, bez żadnego zadania („gaworzenie”), i buduje z tego model własnego ciała. Potem psuje mu się napęd (słabszy silnik w jednym stawie, zablokowany staw albo „martwa strefa” silnika) i dostaje nowe zadanie, którego wcześniej nie robił: śledzić ruchomy cel. Liczyliśmy, ile prawdziwych prób potrzebuje do kryterium — wobec robota bez tej wiedzy, wobec klasycznej metody (identyfikacja parametrów najmniejszymi kwadratami + regulator) i wobec kontroli z modelem zbudowanym z pomieszanych danych.

Symulacja, ramię 2-członowe, 12 ziaren × 3 usterki. Kryteria zapisane przed pomiarem (PREREG.md, commit 7aa0405).

## Wynik

Ile ziaren osiągnęło kryterium w 20 próbach (z 12) i mediana prób:

| uczeń | słabszy silnik | zablokowany staw | martwa strefa | razem (z 36) |
|---|---|---|---|---|
| **model ciała z gaworzenia** | 12 (mediana 4 próby) | 5 | 12 (od razu, 0 prób) | **29** |
| to samo + próby tam, gdzie modele się nie zgadzają | 6 | 4 | 12 | 22 |
| model ciała tylko do wstępnego treningu polityki | 3 | 1 | 1 | 5 |
| klasyka (identyfikacja + regulator) | 0 | 2 | 0 | 2 |
| od zera (ten sam łączny koszt obliczeń) | 0 | 1 | 0 | 1 |
| kontrola: model z pomieszanych danych | 0 | 0 | 0 | 0 |

Koszt z góry modelu ciała: 50 prawdziwych epizodów swobodnego ruchu (2,5 min robota), bez żadnego zadania.

## Werdykt: POTWIERDZONE

Model ciała potrzebuje średnio o 13,8 próby mniej niż robot od zera (p = 0,00005) i o 12 mniej niż klasyka przy usterkach spoza jej wzoru (p = 0,00015). Kontrola z pomieszanymi danymi wypada jak robot od zera — przewaga nie pochodzi z samej ilości obliczeń.

Co z tego wynika:
- **Największy zysk jest jeszcze przed pierwszą próbą.** Robot z modelem ciała planuje nowe zadanie „w głowie” i od razu ma błąd 0,14, a robot od zera 1,69. Douczanie po usterce poprawia już niewiele (0,141 → 0,124).
- **Wiedza o ciele musi siedzieć w modelu, z którego robot korzysta przy decyzjach.** Ten sam model użyty tylko do wstępnego wyuczenia ruchów gubi się przy pierwszym douczaniu (5 z 36 wobec 29 z 36).
- **Wybieranie prób tam, gdzie modele się kłócą, nie pomogło** (22 z 36 wobec 29) — przewidywałem odwrotnie (z niską pewnością).
- **Klasyka przegrała nawet przy słabszym silniku** — przewidywałem odwrotnie. Jej wzór nie ma osobnego wzmocnienia każdego stawu, więc ta usterka też jest dla niej „spoza wzoru”.

## Czego to nie mówi

- To symulacja prostego ramienia; SO-ARM100 nie był w tym biegu. Robot wiedział, kiedy nastąpiła usterka.
- Klasyka dostała wzór bez budowy tych usterek. Nie liczyłem klasyki z poprawnym wzorem (osobne wzmocnienie stawu, martwa strefa) — bez niej nie wiadomo, ile przewagi to „uczenie”, a ile „zły wzór klasyki”. W koszcie różnica jest mała (pole pod krzywą kosztu o 0,05 niższe), a liczba prób ją wyolbrzymia, bo próg leży blisko końcowych wyników obu.
- Zablokowany staw jest trudny dla wszystkich (najlepiej 5 z 12).

## Co dalej

Jedna propozycja: dołożyć klasykę z poprawną budową każdej usterki (L4+) — to rozstrzygnie, czy model ciała z gaworzenia ma przewagę także nad dobrze zbudowaną klasyką, czy tylko nad źle zbudowaną.

Pliki: `findings.md` (sekcja 1za), `logs/E1/analysis_main.json`, `PREREG.md` (Iteracja 92), `plans/E1.json`, `scripts/E1.py`, `scripts/E1_analyze.py`.
