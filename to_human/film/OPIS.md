# Film o jednym robocie (17.12.2026)

| plik | co to jest | długość |
|---|---|---|
| `glowny.mp4` | film główny, pełna jakość | 4:53 |
| `glowny_lekki.mp4` | ten sam film, mniejszy plik | 4:53 |
| `krotki.mp4` | wersja krótka | 0:51 |
| `dziecinstwo.mp4` | całe 1000 interakcji bez cięć, 30 razy szybciej | 2:40 |
| `ODTWARZACZ.html` | dzieciństwo i film z pauzą, przewijaniem i listą zdarzeń, działa bez internetu | – |

Wszystkie filmy: 1920 × 1080, 30 klatek na sekundę.

## Co jest prawdziwe
- Jeden robot, ziarno 540, wybrane przed obejrzeniem wyników. Pokazane są wszystkie próby z wybranych z góry światów, także nieudane.
- Nagrane próby porównaliśmy z głównym biegiem E23: 18 z 18 zgodnych.
- Robot podejmuje decyzje z obrazu kamery. Prawdziwe położenie, nachylenie i siłę napędu widzi tylko widz i tak to podpisano.

## Na co uważać
- **Ruch ramienia do zdjęcia jest rekonstrukcją**, bo symulator go nie liczy. Te fragmenty mają napis na ekranie.
- **Robot w filmie nie używa oceny własnych błędów (E22) w decyzjach.** „Spodziewany błąd” jest tylko pokazany.
- **Wykres „Ile nauki naprawdę trzeba?”** zmierzono z prostą geometrią jako oczami, w znanym wyglądzie.
- W krótkim filmie dzieciństwo jest przyspieszone 300 razy, a nie 20–100, bo inaczej nie zmieściłoby się w minucie.
- Jeden robot to przykład. Statystyki pochodzą z 24 robotów.

## Jak zrobić film od nowa
```bash
.venv/bin/python scripts/DEMO_robot.py zycie --seed 540
```
Potem tak samo `etapy` i `zadania`, następnie:
```bash
.venv/bin/python scripts/FILM.py glowny
```
oraz `krotki`, `dziecinstwo` i `scripts/FILM_html.py`. Nagrywanie: `src/sim/nagrywanie.py`, obraz: `src/sim/film.py`.

Duże pliki (`glowny.mp4`, `dziecinstwo.mp4`, `ODTWARZACZ.html`) są tylko na tym Macu. W repozytorium są `krotki.mp4` i `glowny_lekki.mp4`.
