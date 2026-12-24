# E32: robot, który nie chce gubić punktu z oczu

24.12.2026, 18:44–19:02. **Zakończone na bramce, bez egzaminu.** Tylko symulacja, 0 USD, ok. 20 min z planowanych 6,5 h. Plan i próg bramki zapisane przed biegami: [E32_PROJEKT.md](E32_PROJEKT.md), commit `9dcd8faa`.

## Krótko

- **Zatrzymywanie się przy utracie widoczności nie pomaga, nawet z bezbłędnym okiem.** Różnica wobec najlepszego widzenia z E31: 0,0 celu na 40 ruchów. Bramka wymagała co najmniej +0,5.
- **Egzamin na nowych robotach się nie odbył**, zgodnie z zapisaną regułą. Tezy V1–V4 nie mają werdyktów.
- **Przejazd na ślepo też nie pomaga** (−0,25 celu, sprawdzone po bramce). Robot nie wie, gdzie jest jego punkt, gdy go nie widzi.
- **Wniosek (hipoteza):** lepszy model śledzenia raczej niewiele da. Brakuje wiedzy o własnym ciele: gdzie jest punkt, gdy zasłania go ramię.

## Wyniki

6 robotów pilotażowych (236–241), okresy Z1 i Z2, ten sam uczeń. Liczby opisowe, bez przedziałów.

| Wariant | Cele na 40 ruchów (mediana) | Różnica wobec T (mediana / średnia) | Punkt niewidoczny po ruchu |
|---|---|---|---|
| I: pomiar idealny, widzi przez ramię (E31) | 6,5 | – | 18% |
| T: BootsTAPIR 512 (E31) | 4,75 | – | 22% |
| O: bezbłędne oko + stop + omijanie napędów | 4,5 | **0,0** / −0,17 | 4% |
| O0: bezbłędne oko + stop | 4,75 | +0,25 / −0,25 | 4% |
| OK: bezbłędne oko, przejazd na ślepo (po bramce) | 4,25 | −0,25 / −0,5 | 25% |

„Bezbłędne oko” zna prawdziwe położenie punktu, ale tylko wtedy, gdy punkt widać. Udział niewidocznych ruchów w O, O0 i OK pochodzi z czterech okresów, a w I i T z dwóch.

## Dlaczego nie zadziałało

1. **Stop robi to, co miał robić.** Punkt jest niewidoczny po 4% ruchów zamiast po 22%.
2. **Ale robot utyka na krawędzi zasłonięcia.** Po zatrzymaniu następny ruch też kończy się zatrzymaniem w 72% przypadków. W 40 ze 173 celów robot zatrzymał się co najmniej 4 razy; trafił 2% z nich, a poszła na nie jedna trzecia ruchów.
3. **Część celów wymaga przejścia za ramieniem.** Pomiar idealny trafił 23 wspólne cele, w których punkt był na chwilę zasłonięty. Robot ze stopem trafił 12 z nich. Bez zasłonięcia było to 34 z 39.
4. **Omijanie winnych napędów nic nie zmieniło** (O wobec O0: mediana 0,0).
5. **Na ślepo robot szybko się gubi.** Już po pierwszym takim ruchu myli się co do własnego punktu o 42 px przy ruchu o długości 82 px. Następny ruch odsłania punkt tylko w 16% przypadków. Cele z zasłonięciem trafia w 18%, a bez zasłonięcia w 69%.

## Ograniczenia

- Tylko 6 robotów i jeden rodzaj zadania. Bramka miała wyłapać wyraźną porażkę, a nie dowieść braku efektu.
- Sprawdziłem dwie wersje zatrzymywania i jeden przejazd na ślepo. Inne zachowanie, np. dalszy odwrót i świadome okrążenie, mogłoby wypaść lepiej.
- Wariantu OK nie było w planie. Dodałem go po bramce jako diagnozę; nie zmienia decyzji.
- Pierwsza wersja omijania kierunku nie działała z powodu błędu matematycznego. Wykrył to test, przed biegami. Poprawiona wersja omija napędy, które najbardziej przyczyniły się do zgubienia.
- Wariantów z siecią (S, K, L) nie uruchomiłem. Śledzenie klatka po klatce sprawdziłem na nagraniach: zgadza się z paczką co do 0,005 px.
- **Cele nie są w 100% identyczne.** Osobna kontrola znalazła 1 inny cel u robota 239 w O i O0 oraz po jednym u 236 i 239 w OK. Dobór celu zależy minimalnie od stanu symulatora po poprzednim celu. Bramki to nie zmienia: jeden cel to najwyżej 0,5 na robota, a mediana zostaje poniżej progu.

## Kontrola

- Osobny program policzył trafienia od nowa z surowych położeń. Wszystkie różnice i mediany się zgadzają.
- Każdy okres ma 40 ruchów; komplet 18 z 18 biegów.
- Dane: `logs/E32/bramka.log`, `po_bramce.log`, `utkniecia.log`, `sprawdzenie.txt`, `cele_zgodnosc.log`, `test.log`, `budzet.md`.

## Rekomendacja

**Nauczyć robota wiedzieć, gdzie jest jego punkt, gdy go nie widzi.** Robot widzi ten sam punkt w wielu pozach i zna swoje enkodery. Może z tego ustalić, w którym miejscu ciała punkt się znajduje, i liczyć jego położenie za ramieniem.

Pierwszy krok nie wymaga symulacji: na zapisanych ruchach z E31 sprawdzić, jak dokładnie da się tak przewidzieć zasłonięty punkt. Proponowany próg: mediana błędu do 10 px po kilku widocznych ruchach. Jeśli się nie uda, zostaje druga kamera.
