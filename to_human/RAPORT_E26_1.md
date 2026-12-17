# Etap 1: jeden model świata dla ogólnych ruchów (E26)

17 grudnia 2026. Jeden robot roboczy (nr 144), tylko symulacja, jeden Mac, 0 USD. To sprawdzenie działania, a nie dowód: jeden robot nic nie mówi o innych.

## Odpowiedź

**Warunek „idziemy dalej” jest spełniony, ale pomysł nie jest jeszcze uratowany.**

- **Działa:** jeden model, bez pojęć „pchnięcie” czy „przewrócenie”, przewiduje skutki ogólnych ruchów lepiej niż reguła bez nauki. Po 0,5 s od dotknięcia błąd jest mniejszy o 13% przy przesunięciu i o 28% przy przewróceniu.
- **Nie działa:** model nie rozumie podnoszenia. Robot ani razu nie uniósł i nie utrzymał przedmiotu, a na ręcznie zadanych chwytach model myli się prawie dwa razy bardziej niż reguła.

To ostatnie jest złym znakiem przed etapem 2, bo właśnie tam chcieliśmy sprawdzać przenoszenie wiedzy na czynność, której robot nie widział.

## Co robił robot

Ten sam robot przeżył dwa osobne życia po 1000 ruchów (po około 88 minut), na tych samych 50 przedmiotach. Ruch to tor chwytaka przez 6 punktów, po 6 liczb.

| Życie | nic się nie stało | przesunięty | przewrócony | uniesiony na końcu |
|---|---|---|---|---|
| na oślep | 712 | 178 | 110 | 0 |
| z ciekawości | 181 | 348 | 471 | 0 |

**Ciekawość** to wybór ruchu, co do którego trzy modele robota najbardziej się nie zgadzają. Po pierwszych 200 ruchach na oślep robot poruszał przedmiot w 97% ruchów.

## Egzamin: nowe ruchy i nowe przedmioty

Średni błąd położenia punktów przedmiotu w milimetrach. Model uczył się w życiu z ciekawości.

| Co się stało | Prób | Model | Reguła bez nauki | Nic się nie rusza | Granica* |
|---|---|---|---|---|---|
| przesunięty, po 0,5 s | 215 | **17,8** | 20,6 | 25,8 | 3,7 |
| przesunięty, na końcu | 215 | 31,2 | 30,9 | 34,8 | 12,3 |
| przewrócony, po 0,5 s | 283 | **31,6** | 43,7 | 50,4 | 7,3 |
| przewrócony, na końcu | 283 | **86,5** | 104,5 | 110,3 | 34,5 |
| uniesiony ręcznym chwytem, na końcu | 107 | 67,0 | **35,4** | 64,3 | 13,2 |
| nic się nie stało, na końcu | 302 | 9,9 | 1,0 | **0,2** | 1,4 |

*Granica: ten sam ruch, gdy przedmiot stoi przesunięty o około 1 mm i 1°.

Różnica między modelem a regułą po 0,5 s: przesunięty −2,8 mm [−5,0; −0,7], przewrócony −12,1 mm [−14,7; −9,5].

## Co z tego wynika

1. **Nauka daje coś ponad nasz program.** Model uczony z pomieszanymi ruchami chwytaka jest dużo gorszy, więc korzysta z prawdziwych zależności.
2. **Przy zwykłym przesunięciu zysk znika do końca ruchu.** Drobne pomyłki się sumują.
3. **Do granicy jest daleko.** Po 0,5 s błąd jest wciąż 4–5 razy większy, niż musi być.
4. **Ciekawość nie poprawiła modelu na tym egzaminie.** Dała prawie 3 razy więcej zdarzeń, ale wyniki są takie same przy przewróceniu i o 1,3 mm gorsze przy przesunięciu [0; 2,8]. Model z tego życia częściej widzi ruch, którego nie ma, bo rzadko doświadczał, że nic się nie dzieje.
5. **Ciekawość sama nie odkryła chwytu.** Przedmiot oderwał się od stołu wyżej niż 15 mm w 8 z 1000 ruchów, zawsze na chwilę. Modele nie mogą się nie zgadzać co do czegoś, czego żaden z nich sobie nie wyobraża.

## Dlaczego podnoszenie się nie udaje

Tego jeszcze nie rozstrzygnęliśmy. Są dwa możliwe powody:
- **Brak doświadczenia:** robot prawie nie widział, żeby dwie szczęki trzymały przedmiot z dwóch stron.
- **Budowa modelu:** sieć dostaje wszystkie dotyki naraz i nie musi składać ich jak sił. Może więc nie umieć połączyć dwóch znanych dotyków w coś nowego.

## Błędy po drodze

- Pierwszy krok czasu był za długi i palec przeskakiwał przez przedmiot. Skróciliśmy go i zwolniliśmy ruch.
- Chwytak był opisany zbyt rzadko, więc model często nie widział dotyku. Zagęściliśmy punkty.
- Obie poprawki powstały na danych roboczych, przed zapisaniem kryteriów.

## Zastrzeżenia

- Położenia punktów przedmiotu pochodzą z symulatora, nie z kamery.
- Założyliśmy, że przedmiot jest sztywny, a robot zna ruch własnego ramienia w powietrzu. W projekcie model miał przewidywać każdy punkt osobno.
- Model przewiduje skutki, ale jeszcze niczego nie planuje. Nie sprawdzaliśmy, czy robot umie z niego skorzystać.

Kryteria: [PREREG.md](../PREREG.md), iteracja 127. Dane: `logs/E26/etap1/analiza.json`.
