# E1 — czy robot, który najpierw „poznał swoje ciało”, szybciej wraca do formy po usterce? (Iteracja 92, 2026-12-06 03:35 UTC)

> **Korekta po przeglądzie (2026-12-06 10:34 UTC).** Werdykt według progów z prerejestracji się nie zmienia, ale znaczy mniej, niż napisałem. (1) To przewaga **lepszego startu**, nie szybszego uczenia się po usterce: przez 20 prób model ciała poprawia swój koszt tyle samo co klasyka (o 0,016 / −0,018 / 0,001 wobec 0,016 / −0,010 / 0,003 przy trzech usterkach). (2) Trzy usterki dzielą te same 12 ziaren, więc p liczę teraz po ziarnach: przewaga we wszystkich 12 ziarnach, p = 1/4096 ≈ 0,00024 (wcześniej podałem p z 36 par, jakby były niezależne). (3) „29 wobec 2” dotyczy klasyki bez osobnego wzmocnienia stawu i bez martwej strefy we wzorze — z klasyką o poprawnej budowie jeszcze nie porównałem. (4) Znalazłem przy projektowaniu dokładki ważniejszą wadę klasyki: polecenie dociera do silnika po 50 ms, a klasyka celowała w położenie celu z chwili wysłania. Gdy celuje w położenie z chwili przyłożenia, ma na zdrowym ramieniu koszt 0,076 zamiast 0,109 (tyle co najlepsza sieć). Przy dokładnie znanej usterce (diagnostyka bez prób) ma 0,106 (słabszy silnik) i 0,081 (martwa strefa). **Rozstrzygnięte w dokładce 96a (2026-12-06 13:27 UTC, 12 ziaren): przewagi modelu ciała nad dobrą klasyką nie ma.** Klasyka, która celuje w cel z chwili przyłożenia i ma poprawną budowę usterek, osiąga kryterium od razu we wszystkich 36 przypadkach (model ciała: 29 z 36) i kończy z niższym kosztem: 0,106 / 0,616 / 0,081 wobec 0,124 / 0,647 / 0,096. Sama poprawka celu daje 30 z 36; poprawna budowa usterek dokłada zablokowany staw.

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

Model ciała potrzebuje średnio o 13,8 próby mniej niż robot od zera i o 12 mniej niż klasyka przy usterkach spoza jej wzoru — w obu porównaniach we wszystkich 12 ziarnach (p = 1/4096, liczone po ziarnach, bo trzy usterki dzielą te same ziarna). Porównanie z klasyką dotyczy klasyki z wadą (cel sprzed 50 ms); dobra klasyka wypada lepiej od modelu ciała (dokładka 96a, korekta na górze). Kontrola z pomieszanymi danymi wypada jak robot od zera — przewaga nie pochodzi z samej ilości obliczeń.

Co z tego wynika:
- **Największy zysk jest jeszcze przed pierwszą próbą.** Robot z modelem ciała planuje nowe zadanie „w głowie” i od razu ma błąd 0,14, a robot od zera 1,69. Douczanie po usterce poprawia już niewiele (0,141 → 0,124). To przewaga lepszego startu, nie szybszej nauki.
- **Wiedza o ciele musi siedzieć w modelu, z którego robot korzysta przy decyzjach.** Ten sam model użyty tylko do wstępnego wyuczenia ruchów gubi się przy pierwszym douczaniu (5 z 36 wobec 29 z 36).
- **Wybieranie prób tam, gdzie modele się kłócą, nie pomogło** (22 z 36 wobec 29) — przewidywałem odwrotnie (z niską pewnością).
- **Klasyka z tego biegu nie doszła do kryterium nawet przy słabszym silniku** — przewidywałem odwrotnie. Jej wzór nie ma osobnego wzmocnienia stawu, a co ważniejsze celowała w cel sprzed 50 ms (zob. korekta na górze); dobra klasyka osiąga kryterium od razu (dokładka 96a).

## Czego to nie mówi

- To symulacja prostego ramienia; SO-ARM100 nie był w tym biegu. Robot wiedział, kiedy nastąpiła usterka.
- Klasyka dostała wzór bez budowy tych usterek. Nie liczyłem klasyki z poprawnym wzorem (osobne wzmocnienie stawu, martwa strefa) — bez niej nie wiadomo, ile przewagi to „uczenie”, a ile „zły wzór klasyki”. W koszcie różnica jest mała (pole pod krzywą kosztu o 0,05 niższe), a liczba prób ją wyolbrzymia, bo próg leży blisko końcowych wyników obu.
- Zablokowany staw jest trudny dla wszystkich (najlepiej 5 z 12).

## Co dalej

Jedna propozycja: dołożyć klasykę z poprawną budową każdej usterki (L4+) — to rozstrzygnie, czy model ciała z gaworzenia ma przewagę także nad dobrze zbudowaną klasyką, czy tylko nad źle zbudowaną.

Pliki: `findings.md` (sekcja 1za), `logs/E1/analysis_main.json`, `PREREG.md` (Iteracja 92), `plans/E1.json`, `scripts/E1.py`, `scripts/E1_analyze.py`.
