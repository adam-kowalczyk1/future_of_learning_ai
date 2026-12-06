# E4 — czy polityka „zna” swoje ciało z historii ruchu i czy da się to zmierzyć przed usterką? (Iteracja 95, 2026-12-06)

**Co sprawdzaliśmy:** polityka sterująca ramieniem dostaje historię swoich komend i odczytów — „kanał ciała”. Trzy pytania:
- Czy uczy się z niej odczytywać, jakie ma ciało, ale tylko wtedy, gdy w treningu ciało się zmieniało (losowa siła silników albo losowe opóźnienie)?
- Czy dzięki temu lepiej znosi usterkę?
- Czy „termometr” zmierzony przed usterką przewiduje, jak będzie po niej? Termometr to liniowa sonda, która odczytuje siłę silnika z wnętrza sieci.

Symulacja, ramię 2-członowe, 12 ziaren, 7 rodzajów treningu. Kryteria zapisane przed pomiarem (PREREG.md, commit c934e5e).

## Wynik

Koszt od razu po usterce, bez douczania (mniej = lepiej):

| trening polityki | słabszy silnik | dłuższe opóźnienie | zablokowany staw | ładunek |
|---|---|---|---|---|
| stałe ciało | 0,142 | 0,178 | 0,708 | 0,117 |
| losowa siła silników | **0,138** | 0,163 | **0,695** | **0,115** |
| losowe opóźnienie | 0,154 | **0,120** | 0,707 | 0,129 |
| losowa siła, bez historii odczytów | 0,141 | 0,171 | 0,700 | 0,119 |
| losowa siła, historia pomieszana w czasie | 0,139 | 0,163 | 0,696 | 0,116 |
| kontrola: losowy „kolor celu” | 0,143 | 0,180 | 0,707 | 0,118 |

Odwrócony silnik rozbija wszystkie polityki: koszt ok. 5,7 wobec 0,09 możliwego.

Termometr (ile siły silnika da się odczytać z sieci; 1 = całość): stałe ciało 0,16, losowa siła 0,09.

Koszt z góry: 0 prawdziwych prób; trening w symulatorze.

## Werdykt: ODRZUCONE

Teza miała trzy części. Pierwsza się broni, dwie pozostałe nie.
- **Zmienność w treningu pomaga po usterce z tej samej rodziny.** Przy dłuższym opóźnieniu bardzo, o 33% (0,120 wobec 0,178). Przy słabszym silniku mało, o 3%.
- **Ale nie dlatego, że polityka „czyta ciało” z historii.** Polityka z historią pomieszaną w czasie radzi sobie tak samo dobrze. Zysk daje odporność wyuczona na zmienności, a nie odczyt.
- **Termometr nie działa.** Nie przewiduje kosztu po usterce (korelacja −0,06). Polityka uczona na stałym ciele „zna” siłę silnika lepiej (0,16) niż uczona na zmiennym (0,09), czyli odwrotnie, niż zakładała teza.
- **Przy okazji:** lepszy wynik przed usterką słabo zapowiada gorszy po niej (korelacja −0,31). To słabsze echo zagadki z wcześniejszych biegów.

## Czego to nie mówi

- Sonda liniowa sprawdza tylko, czy informację da się odczytać. Nie sprawdza, czy sieć z niej korzysta. Test użycia (pchnięcie wnętrza sieci w kierunku „silniejszy silnik” i sprawdzenie reakcji) jest w kolejce.
- Jedno proste ramię. Usterki spoza rodziny, zwłaszcza odwrócony silnik, są poza zasięgiem wszystkich wariantów.
- Douczanie po jednej próbie pogarsza wynik przy zablokowanym stawie, bo model z identyfikacji nie zna takiej usterki.

## Co dalej

Jedna propozycja: jeśli chcemy „termometru”, mierzyć go zachowaniem, nie sondą. Na przykład tak: jak zmienia się polecenie, gdy podmienimy historię na historię tego samego ruchu przy innej sile silnika.

Pliki: `findings.md` (sekcja 1zf), `logs/E4/analysis_main.json`, `PREREG.md` (Iteracja 95), `plans/E4.json`, `scripts/E4.py`, `scripts/E4_analyze.py`.
