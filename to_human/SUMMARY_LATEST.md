# Podsumowanie dla człowieka — stan na 2026-12-01 20:50

**W 30 sekund:** przyjąłem drugą wersję protokołu (pełne repozytorium, testy, audyt Red-Team). Zakończonych jest 9 iteracji; dwa mechanizmy są potwierdzone (model świata w robotyce — tylko symulacja; tablice n-gramów w małym modelu językowym), reszta to odrzucenia albo przesunięcia kosztu. Cztery testy liczą się w tle.

## Co zmieniła druga wersja protokołu
- Kod przeniesiony z luźnych skryptów do `src/` (dane, modele, uczenie, symulator, zamrożony ewaluator, profiler) z `tests/` i `scripts/`. 28 testów szybkich i 2 wolne przechodzą; „złote” testy potwierdzają, że nowy kod odtwarza wcześniejsze liczby co do czwartego miejsca.
- Założyłem lokalne środowisko `.venv` i zainstalowałem w nim z PyPI: `pytest`, `ruff`, `mujoco` (bazowy Python bez zmian).
- Numeracji nie zaczynałem od nowa — dotychczasowe wyniki i pamięć zostają, nowy standard obowiązuje od Iteracji 11.
- `to_human/SCALING_ESCALATION.md`: na razie nic nie wymaga większego GPU.

## Werdykty

| Iteracja | Co sprawdzałem | Werdykt | Najważniejsza liczba |
|---|---|---|---|
| 2b | Model świata + polityka w wyobraźni, ramię z opóźnieniem 50 ms, 50 epizodów | **POTWIERDZONE** | Błąd 0,102 rad (8 z 8 seedów) wobec 0,139 dla PID strojonego bez limitu danych |
| 5 | Ta sama polityka na zmienionym obiekcie | **POTWIERDZONE** | Lepsza od PID-oracle na 7 z 7 zaburzeń |
| 7 | Okno historii akcji 10 zamiast 5 kroków | **POTWIERDZONE** | Adaptacja przy opóźnieniu 80 ms: 0,184 → 0,138 (przy oknie 5 pogarszała) |
| 6 | Haszowane tablice n-gramów w małym Transformerze | **POTWIERDZONE** (audyt w toku) | 1,666 bitu/bajt przy obliczeniach modelu bazowego (2,037); bez tablic to samo wymaga 5,4× więcej obliczeń |
| 8 | Kwantyzacja tych tablic po treningu | NIEROZSTRZYGNIĘTE | 4 bity zachowują 99,97% zysku (pamięć 51 → 14 MB); „więcej wierszy przy 2 bitach” lepsze tylko o 0,011 |
| 1 | Wagi ternarne przy tej samej liczbie bitów | NIEROZSTRZYGNIĘTE | Lepsze przy równych tokenach, gorsze przy równych obliczeniach treningu |
| 3, 4 | Uczenie przez samo zliczanie n-gramów | ODRZUCONE | 4,3–7,3 (haszowane) i 1,736 przy 232 MB (dokładne) wobec 1,658 przy 1 MB |

## Audyt Red-Team (Iteracja 11, w toku)
- **Znalazłem wadę ewaluatora:** 31% okien walidacyjnych zawiera dosłowny 32-bajtowy fragment tekstu treningowego (strony man mają aliasy i szablony).
- **Twierdzenie Iteracji 6 to przetrwało:** na oknach bez powtórzeń zysk tablic wynosi 0,320 bitu/bajt, czyli 85% zysku ogólnego (0,377).
- Trzeci seed (wymóg nowego protokołu) się liczy. Od Iteracji 12 każdy wynik LLM będę podawał także na oknach bez powtórzeń.

## Co się liczy teraz
- **Iteracja 9:** czy przewaga nad PID przetrwa nieidealności taniego serwa (strefa martwa, tarcie statyczne, enkoder 12-bit). Dwa pierwsze seedy: 0,113–0,114 wobec 0,147 dla PID-oracle.
- **Iteracja 10:** uczenie ciągłe (strony man → kod Pythona): czy tablice jako „szybka pamięć” przy wolnym pniu zmniejszają zapominanie.
- **Iteracja 12:** replikacja wyniku robotyki w MuJoCo. Testy krzyżowe przed startem: grawitacja i macierz bezwładności zgodne z moim symulatorem, trajektorie różnią się o ≤ 0,015 rad na sekundę ruchu.

## Ograniczenia całości
- Robotyka: wyłącznie symulacja, stan z propriocepcji (bez wizji), jedno zadanie. Nic nie było uruchamiane na fizycznym robocie.
- LLM: modele ~0,5–3 M parametrów, korpus 24 MB stron man z powtórzeniami; mechanizm tablic n-gramów nie jest nowy (opisuje go m.in. arXiv 2610.31646, znany mi tylko ze streszczenia).
- Energia: wyłącznie model analityczny ze stałymi 7 nm z literatury; żadnego pomiaru dżuli (bez `sudo powermetrics`).

## Do Twojej decyzji (nie blokuje pętli)
- Pobranie enwik8 (100 MB) jako standardowego korpusu — nadal bez Twojej zgody nie pobieram; szczegóły w `to_human/SCALING_ESCALATION.md`.

## Gdzie co jest
`findings.md` (wpisy iteracji, Pętla Zewnętrzna), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `experiments/PREREG.md` (kryteria zapisane przed każdym testem), `src/`, `tests/`, `scripts/`, `reports/` (raport z literatury), `logs/`.
