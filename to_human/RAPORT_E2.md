# E2 — szybka pętla przy silniku czy w komputerze? (Iteracja 91, 2026-12-06 01:41 UTC)

> **Korekta po przeglądzie (2026-12-06 10:34 UTC).** Werdykt bez zmian, ale co do znaczenia: to wynik o **miejscu pętli** — świeży odczyt przy napędzie pozwala skorygować ruch mimo spóźnionego polecenia. Nie pokazuje szczególnej przewagi dwóch **uczących się** modeli: szybka część „pary” to ręcznie zapisane prawo bez parametrów, a dostrojona klasyka przy napędzie ma prawie ten sam przyrost kosztu (0,0078 wobec 0,0071) i tę samą liczbę prób. Liczba prób po ziarnach (dwie zmiany dzielą te same ziarna): para przy napędzie lepsza od jednego modelu i od pary w komputerze w 12 z 12 ziaren, p = 1/4096. Dodatkowo (analiza niezarejestrowana): klasyka celowała w położenie celu z chwili wysłania polecenia, nie z chwili przyłożenia. Po tej poprawce klasyka przy napędzie ma na ruchomym celu koszt 0,084 zamiast 0,113, a para 0,081 — **praktycznie remis (wynik niezarejestrowany)**. Zdanie „para wygrywa poziomem kosztu i na celu ruchomym” wynikało z tej wady.

**Co sprawdzaliśmy:** czy prosty odruch (regulator), który liczy przy silniku na świeżym odczycie, sprawia, że robot mniej traci, gdy rozkazy docierają z większym opóźnieniem — i czy tę samą przewagę daje ten sam odruch liczony w komputerze albo jeden większy model tej samej wielkości co para „planista + odruch”.

Wszystko w symulacji. Ramię 2-członowe (uczniowie uczeni, 12 ziaren) i SO-ARM100 w MuJoCo (tylko regulatory klasyczne, 12 nowych zestawów zadań). Kryteria zapisane przed pomiarem (PREREG.md, commit 787dd0d).

## Wynik

**1. Ile kosztu przybywa na każdy krok opóźnienia** (mediana z 12 ziaren; mniej = odporniej; p dokładne, 1/4096 = wszystkie 12 ziaren w tę samą stronę):

| uczeń | gdzie liczy odruch | przyrost kosztu na krok opóźnienia |
|---|---|---|
| para: planista + prawo impedancji | przy silniku | **0,0071** |
| sieć + PD (K_P 4, K_D 0,2) | przy silniku | **0,0076** |
| klasyka: PD + kompensacja grawitacji | przy silniku | 0,0078 |
| jeden model tej samej wielkości (10 877 parametrów) | — (w komputerze) | 0,0338 |
| klasyka z predyktorem stanu | w komputerze | 0,0345 |
| sama sieć | — | 0,0359 |
| sieć + PD | w komputerze | 0,0361 |
| ta sama para | w komputerze | 0,0429 |

Przy opóźnieniu 0 różnica między parą przy silniku a parą w komputerze wynosi 0,004, przy opóźnieniu 8 kroków — 0,127. Bez opóźnienia przewagi nie ma, rośnie razem z nim.

**2. Ile prawdziwych prób po zmianie opóźnienia (5 → 8 kroków) do kryterium** (budżet 10, 12 ziaren × 2 zmiany; 0 = od razu):

| uczeń | 0 prób | 1 próba | nie osiągnął |
|---|---|---|---|
| para przy silniku | 24 | 0 | 0 |
| sieć + PD przy silniku | 23 | 1 | 0 |
| klasyka przy silniku | 24 | 0 | 0 |
| jeden model tej samej wielkości | 7 | 17 | 0 |
| sama sieć | 6 | 18 | 0 |
| para w komputerze | 0 | 24 | 0 |
| sieć + PD w komputerze | 0 | 11 | 13 |

Koszt z góry: 0 prawdziwych prób; każdy uczeń 36,9 mln kroków symulatora (2400 kroków treningu), procesor laptopa.

**3. SO-ARM100** (12 nowych zestawów zadań): przyrost kosztu na krok opóźnienia — PD przy silniku 0,0037, wbudowane serwo pozycyjne 0,0036, PD w komputerze 0,0228 (12/12, p = 1/4096).

## Werdykt: POTWIERDZONE

Wszystkie cztery warunki z prerejestracji spełnione, żaden warunek odrzucenia nie zaszedł. Para z odruchem przy silniku traci na opóźnieniu 5–6 razy wolniej niż ta sama para w komputerze i niż jeden model tej samej wielkości.

Co z tego wynika:
- **Przewaga „dwóch modeli” to tu świeżość informacji, nie podział pracy.** Ta sama para przeniesiona za opóźnienie jest o 27% gorsza od jednego modelu.
- **Planista i odruch robią co innego.** Odcięcie planisty podnosi koszt o 81%, ale nie zmienia tego, jak koszt rośnie z opóźnieniem — odporność daje sam odruch przy silniku, a planista daje dokładność. Wiadomość planisty z innego przebiegu z tym samym celem działa prawie tak samo dobrze (+1%), przetasowana w czasie — gorzej (+31–37%, analiza dodatkowa, niezarejestrowana): planista wysyła plan ruchu rozpisany w czasie, nie bieżące poprawki.
- **Stary wynik „rusztowanie PD szkodzi” (biegi 83–86) dotyczył regulatora w komputerze.** Przy silniku to samo PD daje 5× mniejszy przyrost kosztu, a w najtrudniejszym miejscu (opóźnienie 8, małe tarcie) koszt 0,12 zamiast 0,35. Regulatora w komputerze przy takim opóźnieniu nie naprawia nawet douczenie sieci w dokładnym modelu (0 z 12 ziaren).

## Czego to nie mówi

- To symulacja: proste ramię 2-członowe (uczniowie) i SO-ARM100 w MuJoCo (tylko klasyka). Prawdziwe serwo ma luz, nasycenie i własny profil prędkości.
- Liczba prób po zmianie jest zgrubna: różnice wynoszą najwyżej 1 próbę, bo przy dokładnie znanej budowie modelu i znanym opóźnieniu jedna próba wystarcza do rozpoznania fizyki. Formalnie warunek przeszedł (12 z 12 ziaren, p = 1/4096 przy liczeniu po ziarnach), ale główny dowód to przyrost kosztu, nie liczba prób.
- „Para” to planista + prawo impedancji bez własnych parametrów, liczone 100 razy na sekundę — nie dwie duże sieci jak w modelach VLA.
- Dostrojony klasyczny regulator przy silniku ma ten sam przyrost kosztu co para na celu nieruchomym; para wygrywa poziomem kosztu i na celu ruchomym (to drugie dotyczy klasyki z wadą — po poprawce celu praktycznie remis, wynik niezarejestrowany). Nowością jest pomiar i rozdzielenie świeżości od podziału pracy, nie sam mechanizm (pętla w serwie jest stara).

## Co dalej

Jedna propozycja: sprawdzić, jak rzadko planista może wysyłać plan, gdy odruch jest przy silniku (co 5, 10, 25 kroków) — to wprost przekłada się na wolne modele VLA sterujące szybkim serwem. Na prawdziwym SO-101 tylko za Twoją zgodą na konkretny eksperyment.

Pliki: `findings.md` (sekcja 1z), `logs/E2/analysis_main.json`, `PREREG.md` (Iteracja 91), `plans/E2.json`, `scripts/E2.py`, `scripts/E2_so100.py`, `scripts/E2_analyze.py`.
