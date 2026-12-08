# E5c — czy rzadki planista powinien wysyłać więcej punktów planu? (Iteracja 98, 2026-12-08)

**Co sprawdzaliśmy:** wolny planista wysyła plan raz na sekundę, a szybki wykonawca przy silniku śledzi go co 10 ms. Planista widzi tylko 8 ostatnich położeń celu. Pytanie brzmiało: ile punktów powinien mieć plan na tę sekundę — 1, 2, 4 czy 8?

Porównaliśmy:
- **UCZ** — uczony planista, którego plan śledzi stały wykonawca przy silniku (badany);
- **JEDEN** — jeden model tej samej wielkości, który wysyła od razu K momentów, bez pętli przy silniku;
- **KLAS** — klasyka: dopasowuje sinusoidę do 8 położeń celu, potem ten sam wykonawca;
- **BEZ_PLANU** — wykonawca jedzie do ostatniego widzianego położenia celu.

Dwa ciała: ramię 2-członowe (C1) i SO-ARM100 w MuJoCo (C2). 12 ziaren. Kryteria zapisane przed pomiarem (PREREG.md, commit d766dc7).

## Wynik

Błąd śledzenia ruchomego celu (mniej = lepiej, mediana z 12 ziaren):

| | 1 punkt | 2 punkty | 4 punkty | 8 punktów |
|---|---|---|---|---|
| C1 uczony planista | 0,256 | 0,172 | 0,139 | 0,137 |
| C1 jeden model | 0,820 | 0,781 | 0,784 | 0,767 |
| C1 klasyka | 0,440 | 0,230 | **0,095** | **0,080** |
| C2 uczony planista | 0,276 | 0,252 | 0,255 | 0,152 |
| C2 jeden model | 0,679 | 0,541 | 0,390 | 0,320 |
| C2 klasyka | 0,293 | 0,192 | **0,104** | **0,097** |

Bez planu: C1 0,462, C2 0,304.

Koszt z góry: na C1 0 prawdziwych prób. Na C2 60 prawdziwych epizodów ruchu na ziarno (na nich uczony jest model świata). Trening 2400–4800 kroków. Cały bieg: 12 h 10 min na laptopie.

## Werdykt: POTWIERDZONE

- **Więcej punktów pomaga.** Plan z 8 punktów ma o 46% (C1) i 45% (C2) mniejszy błąd niż plan z 1 punktu. Wszystkie 12 ziaren, p = 1/4096.
- **Pętla przy silniku pomaga bardziej.** Uczony planista z wykonawcą jest 1,5–5,6 razy lepszy od jednego modelu, który wysyła same momenty. Jeden model nie umie nawet trzymać ramienia w miejscu przy nieruchomym celu.
- Na C1 wystarczą 4 punkty. Na C2 duży skok jest dopiero przy 8 punktach.

**Uczony planista wobec klasyki — tu wynik jest dla nas niekorzystny:**
- Przy 1 punkcie uczony planista jest lepszy od klasyki (C1 o 42%, C2 o 6%).
- Przy 4 i 8 punktach **klasyka jest lepsza o 46–144%** we wszystkich ziarnach.
- Powód: klasyka wie, że cel porusza się po sinusoidzie. Gdy plan ma dużo punktów, ta wiedza wygrywa z małą uczoną siecią.
- W E5b uczona para biła klasykę o 12–33%, ale tamta klasyka przedłużała ruch po linii prostej. Ta przewaga nie przetrwała mocniejszej klasyki.

**Kontrola:** przy nieruchomym celu liczba punktów prawie nic nie zmienia (rozrzut 2–2,5%). Zysk bierze się więc z rozpisania ruchu w czasie.

**Po zmianie** (cel 3 razy szybszy): kryterium (najwyżej 10% gorzej od klasyki z 8 punktami) osiąga tylko uczony planista z 8 punktami, zwykle po 1 próbie. Pozostali nie osiągają go w 10 próbach. Ta liczba jest tylko opisowa.

## Czego to nie mówi

- Cel porusza się po sinusoidzie, a klasyka o tym wie. Przy ruchu innego rodzaju (zatrzymania, nagłe zmiany kierunku) klasyka mogłaby wypaść gorzej. Tego nie mierzyłem.
- Dla planisty z 2, 4 i 8 punktami na C1 najlepsze tempo uczenia leżało na górnym brzegu siatki (3e-2). Wyżej nie szedłem, bo przy E3 to szkodziło.
- SO-ARM100 był uczony przez model świata, a oceniany w MuJoCo. Sieci są małe, nie ma obrazu z kamery, a plan jest wysyłany tylko co 1 s.

## Co dalej

Jedna propozycja: E6, czyli obraz z kamery na nadgarstku. Szybka droga dostaje położenie celu w obrazie co klatkę, a cel nagle zmienia kierunek. To jest test ruchu, którego klasyka nie zna z góry. E6 jest już w strojeniu.

Pliki: `findings.md` (sekcja 1zj), `logs/E5c/analysis_main.json`, `PREREG.md` (Iteracja 98), `plans/E5c.json`, `scripts/E5c.py`, `scripts/E5c_analyze.py`.
