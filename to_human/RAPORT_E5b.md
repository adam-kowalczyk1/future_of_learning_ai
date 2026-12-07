# E5b — jak łączyć wolny „mózg” robota z szybkim wykonawcą: osobno czy razem? (Iteracja 97, 2026-12-07)

**Co sprawdzaliśmy:** robot ma wolnego planistę (wysyła plan co 100 ms albo co 1 s) i szybkiego wykonawcę przy silniku (liczy co 10 ms). Porównaliśmy trzy sposoby ich łączenia:
- **OSOBNO** — wykonawca uczony sam, na czytelnych poleceniach (gdzie być, jak sztywno trzymać), potem planista;
- **RAZEM, pełny gradient** — oba uczone razem, łączy je wektor liczb, który same sobie wymyślają (Twój wybór — traktowany jako hipoteza do obalenia);
- **RAZEM, odcięty gradient** — uczone razem, ale planista uczy się tylko przewidywać ruch celu.

Do tego trzy porównania: jeden model tej samej wielkości i z tym samym budżetem obliczeń, wykonawca bez planisty i klasyczny regulator przy silniku. Wszyscy znają cel tylko z chwili planowania.

Dwa ciała: ramię 2-członowe (C1) i SO-ARM100 w MuJoCo (C2). Ruchomy cel. Po treningu zmiana opóźnienia z 5 na 8 kroków. 12 ziaren. Kryteria zapisane przed pomiarem (PREREG.md, commit d205711).

## Wynik

Błąd śledzenia ruchomego celu (mniej = lepiej, mediana z 12 ziaren):

| | OSOBNO | razem, pełny | razem, odcięty | wykonawca sam | jeden model | klasyka |
|---|---|---|---|---|---|---|
| C1, plan co 100 ms | **0,093** | 0,097 | 0,100 | 0,096 | 0,144 | 0,093 |
| C1, plan co 1 s | 0,428 | 0,415 | **0,401** | 0,419 | 0,440 | 0,485 |
| C2, plan co 100 ms | **0,110** | 0,112 | 0,111 | 0,116 | 0,130 | 0,114 |
| C2, plan co 1 s | 0,304 | 0,294 | **0,269** | 0,295 | 0,297 | 0,398 |

Koszt z góry: 0 prawdziwych prób na C1. Na C2 60 prawdziwych epizodów ruchu na ziarno, na nich uczony jest model świata. Trening 2400–4800 kroków w symulatorze lub w modelu świata. Cały bieg: 9,7 h na laptopie.

## Werdykt: ODRZUCONE

Trening razem z pełnym gradientem nie był lepszy o zapisany próg (10%) ani od treningu osobno, ani od treningu z odciętym gradientem, w żadnej z czterech komórek.

**(a) Różnice między sposobami łączenia — małe:**
- Przy planie co 100 ms wygrywa OSOBNO, o 1–7%.
- Przy planie co 1 s wygrywa „razem, odcięty gradient”, o 3–12%.
- Wszystkie te różnice są pewne (p ≤ 0,003), ale tylko jedna przekracza 10%.

**(b) Pary wobec klasyki przy silniku:**
- Przy planie co 100 ms: na C1 klasyka jest tak dobra jak najlepsza para, a od dwóch pozostałych lepsza o 4–7%. Na C2 pary są lepsze od klasyki o 2–4%.
- Przy planie co 1 s **wszystkie pary biją klasykę o 12–33%** (p = 1/4096). Gdy plan przychodzi rzadko, uczona część dokłada przewidywanie, dokąd pójdzie cel. Klasyka tylko przedłuża ruch po linii prostej.

**(c) Kara za zamianę partnera** (planista z jednego ziarna, wykonawca z innego):
- **razem, pełny gradient:** błąd rośnie **3–12 razy** (najgorzej ×20). Para wymyśla własny, prywatny język.
- **osobno:** ×1,00–1,05.
- **razem, odcięty gradient:** ×1,00.

Odcięcie gradientu zachowuje wymienność części, a wynik jest co najmniej tak dobry.

**Inne:**
- Jeden model przy planie co 100 ms jest wyraźnie gorszy od par (13–36%).
- Wykonawca bez planisty traci tylko 3–6%. Przy częstym planie planista dodaje niewiele ponad sam cel.

## Czego to nie mówi

- Kontrola negatywna nie wyszła: na celu nieruchomym sposoby łączenia też się różnią, o 8–24%. Różnice nie biorą się więc tylko z planu rozpisanego w czasie.
- SO-ARM100 był uczony przez model świata, a ocena odbywała się w prawdziwym MuJoCo. To symulacja, bez obrazu z kamery; sieci są małe.
- Próby po zmianie opóźnienia nie różnicują sposobów łączenia: pary i klasyka spełniają kryterium od razu.
- Długość uczenia dobrałem przy planie co 100 ms i zastosowałem też przy planie co 1 s.

## Co dalej

Jedna propozycja: przy rzadkim planie (1 s) uczona para bije klasykę o 12–33%, a najlepszy był trening z odciętym gradientem. To jest kierunek dla wolnego modelu VLA przy szybkim serwie. Następny krok to bogatszy plan: kilka punktów zamiast jednego celu, a na końcu obraz z kamery.

Pliki: `findings.md` (sekcja 1zi), `logs/E5b/analysis_main.json`, `PREREG.md` (Iteracja 97), `plans/E5b.json`, `scripts/E5b.py`, `scripts/E5b_analyze.py`; film: `to_human/podglad/E5b_C2_M10_s0.mp4`.
