# Podsumowanie dla człowieka — stan na 2026-12-01 21:40

**W 30 sekund:** po ok. 2 h 40 min zakończonych jest 14 iteracji i dwie Pętle Zewnętrzne. Potwierdzone są dwa mechanizmy: model świata w robotyce (pięć niezależnych sprawdzeń, w tym MuJoCo — nadal tylko symulacja) i haszowane tablice n-gramów w małym modelu językowym (dwa korpusy, w tym enwik8). Reszta to odrzucenia albo przesunięcia kosztu. Dwie iteracje liczą się w tle.

## Potwierdzone

| Mechanizm | Najważniejsza liczba | Jak sprawdzone |
|---|---|---|
| **Robotyka: mały model świata + polityka uczona w wyobraźni** (ramię 2-członowe, opóźnienie 50 ms, 50 epizodów = 150 s ruchu) | Błąd 0,102 rad wobec 0,136–0,139 dla najlepszego znanego PID i 0,17–0,34 dla PID strojonego tym samym budżetem | Świeże seedy (2b), 7 zaburzeń obiektu (5), okno historii akcji (7), nieidealności serwa (9), niezależny silnik MuJoCo (12) |
| **Robotyka: PID strojony wewnątrz modelu świata** | 50 epizodów danych daje PID tak dobry jak 55 000 epizodów strojenia (0,142 wobec 0,139) | 5 seedów (14) |
| **LLM: haszowane tablice n-gramów dodane do wejścia małego Transformera** | Przy tych samych obliczeniach i tokenach: 1,664 wobec 2,045 bitu/bajt (strony man) i 2,003 wobec 2,454 (enwik8); ok. 98% luki do modelu o 5,4× większych obliczeniach | 3 seedy na każdym korpusie, kontrola z przesuniętymi indeksami (brak zysku), audyt powtórzeń train/val (6, 11, 13) |
| **LLM: kwantyzacja tych tablic do 4 bitów** | Pamięć 51 → 14 MB bez straty jakości | Strony man i enwik8 (8, 13) |

## Odrzucone albo nierozstrzygnięte
- **Wagi ternarne przy tej samej liczbie bitów (1):** lepsze przy równych tokenach, gorsze przy równych obliczeniach treningu; zysk energii wnioskowania ~1,07× przy batchu 1 (model analityczny).
- **Uczenie przez samo zliczanie (3, 4):** przegrywa jakością albo pamięcią.
- **Tablice + wolny pień jako ochrona przed zapominaniem (10):** zapominanie +0,35 bitu/bajt, jak bez tablic.
- **„Więcej wierszy przy mniejszej liczbie bitów” (8):** zysk 0,011, poniżej progu.

## Co poprawiły audyty
- Walidacja stron man zawierała 31% okien z dosłownymi powtórzeniami treningu. Wynik LLM to przetrwał (85% zysku zostaje na oknach bez powtórzeń; na enwik8 100%), a ewaluator podaje teraz obie liczby.
- „PID-oracle” nie jest dowiedzionym optimum klasy PID — strojenie w modelu znalazło lepszy (0,136). Polityka neuronowa nadal wygrywa o 25%.
- Moje kryterium szumu w Iteracji 2 było wadliwe; rozstrzygnęła replikacja z kryterium zapisanym przed startem.

## Co się liczy teraz
- **Iteracja 15:** uczenie ciągłe przez osobną stronę tablic na domenę przy zamrożonym pniu (zapominanie zero z konstrukcji; pytanie, czy uczy się nowej domeny).
- **Iteracja 16:** czy zysk tablic utrzymuje się przy 2,5× dłuższym treningu na enwik8.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja, jedno zadanie, 2 stopnie swobody, stan z propriocepcji. Nic nie było uruchamiane na fizycznym robocie.
- LLM: model ~0,5 M parametrów, wczesna faza uczenia (17% przejścia po enwik8); mechanizm tablic jest znany z literatury (arXiv 2610.31646, znam tylko streszczenie). Liczby na enwik8 nie są porównywalne z tablicami wyników (inny podział, kontekst 128 bajtów).
- Energia: wyłącznie model analityczny; żadnego pomiaru dżuli.

## Pobrane za Twoją zgodą
enwik8 (36 MB zip, mattmahoney.net) do `data/dl_enwik8/`; z PyPI do `.venv`: pytest, ruff, mujoco.

## Gdzie co jest
`findings.md` (wpisy iteracji, dwie Pętle Zewnętrzne), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md` (kryteria zapisane przed każdym testem), `src/`, `tests/` (32 testy szybkie + 2 wolne), `scripts/`, `legacy/` (kod sprzed migracji), `reports/` (raport z literatury), `to_human/SCALING_ESCALATION.md`.
