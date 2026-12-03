# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (nowość × potencjał × koszt testu). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-03 04:00 (cel v4: priorytet nowości). Zakończone: 1–74 (72: kalibracja areny gramatycznej — modele na jednej prostej z kompresją; 73: tablice klas słów w modelu bajtowym — odrzucone przy równym czasie; 74: samo zliczanie na klasach słów 59,6% — nierozstrzygnięte, o 0,1 pkt pod progiem; 75: sieć na ciągu klas — odrzucona przy 104 s; 76: skalowanie do 600 s — nierozstrzygnięte, wszystko w paśmie 60–61%). Pętla Zewnętrzna nr 17 (07:55): zmiana sygnału uczącego. Pętla Zewnętrzna nr 16 (04:30): PIVOT areny LLM na uogólnianie gramatyczne z 10 mln słów. Tor A („pułapka gotowej podpowiedzi”) zamknięty Iteracją 70; Pętla Zewnętrzna nr 15: BROADEN.

Warunki stałe: (a) bramka nowości PRZED prerejestracją — `ZNANE` / `CZĘŚCIOWO ZNANE` / `NIE ZNALAZŁEM`, szukać też pod nazwą zjawiska ogólnego; `ZNANE` tylko jako kontrola; (b) punkt odniesienia obejmuje klasyczne kompresory (PPMd, zpaq) i dostrojoną sieć; (c) każda strona strojona z optimum wewnątrz siatki; (d) ENERGIA ≠ FLOPs; (e) czas zmierzony zegarem; (f) pierwszy test ≤ 10–20 min i zabójczy.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 77 [LLM | CZĘŚCIOWO ZNANE]** inny sygnał uczący (Pętla Zewnętrzna nr 17): dyskryminator podmienionych słów z generatorem zliczeniowym na klasach; próg 61,6% przy 104 s.

## Następne (po bramce nowości)
1. **[LLM | nowa arena]** Wszystkie pozycje 2–5 mierzyć od teraz trafnością BLiMP obok val bpb (Iteracja 71 — faza worków bajtów — odrzucona w metryce bpb; worki na granicach słów mają sens tylko, jeśli arena gramatyczna okaże się czuła).
2. **[LLM | CZĘŚCIOWO ZNANE; pomysł własny 2026-12-03]** Darmowy nauczyciel z sortowania: miękkie cele z rozkładu następnych bajtów posortowanych sąsiadów, wygaszane w trakcie treningu; zero kosztu przy wnioskowaniu (model zostaje zwykłą siecią 1 MB). Sąsiedzi: wygładzanie n-gramowe jako regularyzator sieci (NAACL 2024, z pamięci `[NOT VERIFIED]`), destylacja z kNN. Nie jest to podpowiedź w torze w przód, więc pułapka z toru A nie musi jej dotyczyć.
3. **[LLM | CZĘŚCIOWO ZNANE (CPC, JEPA, przewidywanie wielu tokenów); pomysł własny 2026-12-03]** Pary kontekstów o wspólnej długiej PRZYSZŁOŚCI (tablica sufiksów w przód), ale różnej przeszłości, jako darmowy sygnał abstrakcji: dodatkowa strata zbliżająca ich stany ukryte. Ryzyko: przy budżecie minut sieć uczy się jeszcze n-gramów i sygnał abstrakcji nic nie da.
4. **[LLM | hipoteza z bazy Alien 51d417427d9a1de7, nietestowana]** Pamięć kubełkowa adresowana haszem stanu ukrytego (zliczenia następnych bajtów w kubełkach) wobec adresowania n-gramem i posortowanych kontekstów.
5. **[LLM | CZĘŚCIOWO ZNANE]** Czytnik niezależny od alfabetu (tylko struktura dopasowań, bez parametrów związanych z tożsamością bajtu) — odpowiedź na porażkę przeniesienia z Iteracji 56. Moja ocena z 2026-12-03: bez pnia bajtowego spodziewany poziom ≈ PPMd (1,25 na kodzie; czytnik uczony na kodzie miał 1,2717), więc niski priorytet.
6. **[Optymalizacja | hipoteza z bazy Alien 54b5f1f4efd77957, nietestowana]** Trening od zera w postaci sfaktoryzowanej z równoważeniem czynników i przenoszeniem pędu; sens przy d ≥ 240. Sąsiad z X 2026: Bi-Phase Training (skalowanie diagonalne + okresowo scalane adaptery niskiego rzędu, 66% mniej parametrów trenowanych przy 1,5 mld).
7. **[LLM | cel liczbowy]** Granica jakość–czas na tej maszynie w arenie strumieniowej: pobić zpaq -m58 (1,4372 w 274 s) systemem uczonym przy równym czasie ściennym (obecnie 1,4758).
8. **[Robotyka, symulacja | CZĘŚCIOWO ZNANE; hipoteza Alien d0174228bdcefde5]** Ranking regulatorów z wyniku w symulatorze pomniejszonego o lokalną lukę dynamiki ważoną polityką, z ~1000 przejść obiektu. Bramka 2026-12-03: bliskie prace istnieją (Predicting Sim-to-Real Transfer with Probabilistic Dynamics Models, arXiv 2009.12864; Assessing Transferability From Simulation to Reality, TPAMI 2021; Off Environment Evaluation Using Convex Risk Minimization, 2021; Forecasting from Counterfactual Simulator Rollouts, arXiv 2610.03662; Policy-Aware Simulator Learning, arXiv 2605.29032). U nas identyfikacja LS odtwarza J obiektu w klasie modelu do 4 cyfr, więc test ma sens tylko na obiekcie spoza klasy (D).

## Odłożone (znane — tylko jako kontrole)
- **[Optymalizacja | bramka 2026-12-03: sprawdzone u nas]** Zegar Adama liczony wystąpieniami wiersza tablicy (hipoteza Alien bc7d93f58ca1ec8a): `LazyRowAdam` z Iteracji 37 ma już zegar i poprawkę obciążenia na wiersz — wynik 1,8257 wobec 1,8186 dla gęstego AdamW (gorzej o 0,0071). Reguła „lr rzadkich wierszy nie rośnie z wsadem” znana z treningu modeli rekomendacyjnych (z pamięci `[NOT VERIFIED]`).
- **[2026-12-03]** Tor A — kolejność podpowiedzi (Iteracje 59–70): potwierdzony w naszej skali, ale to instancja znanych okresów krytycznych (findings 2.7); pakiet eskalacyjny `deploy/prior_order/` czeka na decyzję człowieka.
- Wagi jednobitowe bez wag ukrytych (Iteracja 58): odrzucone.
- **[Robotyka | 2026-12-02 19:10: nie na temat]** Filtry bezpieczeństwa świadome luzów (Alien 2cfe8cea82133c64): propozycja dotyczy bezpiecznej eksploracji na robotach chirurgicznych, nie taniego treningu; jądro (jawny stan luzu w modelu) to klasyka sterowania.
- **[Robotyka | bramka 2026-12-02 19:00: ZNANE]** „Kiedy zapominać”: identyfikacja w kontekście przy dryfującej fizyce (hipoteza Alien ce0cb9d5da3ca648). Kierunek gęsto zajęty: Learning Digital Twins under Drift (NeurIPS 2026), Learning to Adapt: In-Context Learning Beyond Stationarity (ICLR 2026), ARCADE (arXiv 2512.14331, zmiany skokowe + bayesowskie uczenie dynamiki), zamknięta postać okna zapominania dla regresji grzbietowej (arXiv 2611.14586), meta-uczenie identyfikacji w układach zmiennych w czasie (2020). Nie wydaję na to obliczeń.
- Pamięć posortowana (Iteracje 54–57): zaparkowana — potwierdzony wynik strumieniowy (55), przeniesienie odrzucone (56), klasy dają 0,3–0,7% (57).
- Strojenie przepisu z tablicami (wsad, rozmiar tablic, głębokość, budżet): zamknięte Iteracją 53.
- Zliczenia jako osadzenie wejściowe w bazie macierzy wyjściowej: opublikowane (COUNT, X 2026).
- Uwaga adresowana haszem znaków: opublikowana (Direct access attention, XI 2026).

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” i obok klasycznego kompresora.
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Testy z założoną strukturą zawsze mają warunek na danych spoza założonej klasy.
- Pętle w powłoce: argumenty jawnie, bez zmiennych z kilkoma słowami (zsh ich nie rozdziela).
