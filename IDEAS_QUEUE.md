# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (nowość × potencjał × koszt testu). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-03 09:35 (cel v4: priorytet nowości). Zakończone: 1–83 (81: przesiewanie struktur — odrzucone; 82: PD + sieć poza zakresem — nierozstrzygnięte; 83: to samo na 12 seedach — POTWIERDZONE, +6,35%). 84: mechanizm zlokalizowany; 85: krzywa wymiany — odrzucone; 86: strata trwa przy 2400 krokach — POTWIERDZONE; 87: kolejność — nierozstrzygnięte). Pętla Zewnętrzna nr 20 (13:40): robotyka zamknięta, test skali pułapki lokalnie. Arena gramatyczna (72–80) zamknięta dla metod minutowych — wniosek w findings 1t. Pętla Zewnętrzna nr 18: po Iteracji 80 BROADEN.

Warunki stałe: (a) bramka nowości PRZED prerejestracją — `ZNANE` / `CZĘŚCIOWO ZNANE` / `NIE ZNALAZŁEM`, szukać też pod nazwą zjawiska ogólnego; `ZNANE` tylko jako kontrola; (b) punkt odniesienia obejmuje najlepszą tanią metodę klasyczną (kompresory dla bpb; n-gram klasowy 59,6% dla gramatyki); (c) każda strona strojona z optimum wewnątrz siatki; (d) ENERGIA ≠ FLOPs; (e) czas zmierzony zegarem na spokojnej maszynie; (f) pierwszy test tani i zabójczy; (g) src/eval/ nietykalne po zapisaniu sumy.

## PRIORYTET OD 2026-12-04 23:44 UTC: robotyka — tezy z przeglądu literatury (PROTOCOL.md v6)

Źródło: `reports/Tani trening robotów mapa i tezy.md` (23 tezy T1–T23 z pełnymi kartami + 16 rezerwowych; notatki z 14 wątków w `research_notes/Tani trening robotów mapa i tezy/`). **Nic z tej listy nie zostało uruchomione; wybór tez do testu należy do użytkownika.** Kolejność proponowana w raporcie:
- **Na danych już zapisanych, bez symulacji:** T21 (ujemna korelacja między seedami „lepszy w zakresie = gorszy poza nim” jako reguła wyboru seeda) — w całości; T2 (jedna zmienna b + K_D − δt·K_P wyjaśnia stratę rusztowania) — tylko w rozdzielczości zapisanych wyników na ramię testowe. Wagi polityk z Iteracji 81–87 NIE są zapisane, więc T22 i gęsta siatka T2 wymagają ponownego treningu.
- **T1 (bramka):** ta sama pętla PD przed opóźnieniem i za nim — czy znak efektu rusztowania się odwraca. W `src/sim/arm.py` całe sterowanie, łącznie z PD, jest opóźnione; w prawdziwym serwie pętla pozycyjna działa przed opóźnieniem magistrali. Dopóki T1 nie jest rozstrzygnięte, wynik 83–87 nie mówi nic o SO-ARM100.
- **T11:** uczenie między powtórzeniami (iterative learning control) na komendzie pozycji jako najtańszy punkt odniesienia klasyczny dla każdej tezy „sieć pomaga”.
- **T7:** cztery harmonogramy pomocy (od początku / późno / wygaszana / nigdy) oceniane poza zakresem fizyki.
- **T3:** miękkość (wzmocnienia) pętli serwa jako zmienna uczenia; **T5:** kilka minut „gaworzenia ruchowego” i predyktor przed polityką; **T20:** zamrożona polityka jako termometr stanu serw — przed jakąkolwiek pracą na sprzęcie.
- **T24 i T25 (tezy użytkownika, dopisane 2026-12-05 10:14 UTC; karty na końcu raportu):** T25 — robot sam odkrywa, który fragment przeszłości warto pamiętać, z par „ta sama komenda, inny skutek” (jedna oś z luzem; kontrola: okno historii, wyrocznia z bitem kierunku, świat bez luzu); T24 — po błędzie uczeń wybiera próbę rozróżniającą dwa wyjaśnienia (luz kontra ugięcie pisaka), mierzone pierwszą próbą nowej litery wobec ucznia powtarzającego i próbującego losowo. Obie CZĘŚCIOWO ZNANE po lekkim sprawdzeniu (3 zapytania, same skróty); przed prerejestracją pełniejsza bramka nowości. Użytkownik chce zacząć od T25. Nic nie uruchomione.
- **T26 (zasada ogólna użytkownika, dopisana 2026-12-05 10:17 UTC):** umiejętność zadawania pytań jako osobna, przenośna umiejętność — pytający nagradzany postępem ucznia poza ćwiczonymi ruchami, test na świecie z nieznaną przyczyną błędu; kontrole: pytania losowe, stała lista inżyniera, jeden model tej samej wielkości, uczeń milczący. Pierwsza połowa ZNANA (m.in. arXiv 1707.00183, 2601.18778), druga (uczeń sam podsuwa sygnały) — nie znaleziono w 1 zapytaniu. Cel użytkownika: zasada o szerokim zastosowaniu, nie jedno urządzenie; ramię to tylko najtańsze miejsce do obalenia. Kolejność: T25 → T24 → T26. Nic nie uruchomione.
- **Kandydat T27 (pomysł użytkownika, doprecyzowany 2026-12-05 12:35 UTC): robot poznaje własne ciało — „wie, kim jest”.** Model samego siebie (schemat ciała): czy robot, który najpierw pozna własne ciało, uczy się potem zadań taniej i sam zauważa zmianę ciała (zużycie, uszkodzenie, trzymane narzędzie). Sąsiedztwo: modele własnego ciała Lipsona (2006, 2019, 2022), schemat ciała i narzędzia w neuronauce, poczucie sprawstwa. Wątek B4 rundy B. Nic nie uruchomione.
- Kierunki odradzane przez literaturę (sekcja 5 raportu): sterowanie momentem na tanich serwach, szerokie losowanie fizyki zamiast pomiaru, sen / samodzielny wybór ćwiczeń / „variety wins” jako źródła zysku, wrodzona struktura bez kontroli z obcą strukturą.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 88 [LLM | test skali własnego wyniku] — PRZERWANA, do powtórzenia na serwerze.** Pułapka gotowej podpowiedzi przy 25 M parametrów i 30 000 kroków. Lokalnie ramię P0 doszło do 15 000 kroków i zginęło przy uśpieniu / restarcie laptopa (2026-12-03 ok. 13:20–14:17); PA i B nie zaczęte. Na maszynie z GPU: `DEVICE=cuda bash deploy/prior_order/run.sh` (3 ramiona × 3 seedy), progi z prerejestracji bez zmian. **2026-12-03 19:00 UTC: maszyna docelowa nie ma GPU (4 rdzenie CPU, 4,8 s/krok) — tu niewykonalna; czeka na sprzęt.**
- **Iteracja 90 — ZAKOŃCZONA, NIEROZSTRZYGNIĘTE:** przy 18 000 kroków (d = 96) różnica P0 − PA = 0,1016 na jednym seedzie, przestaje rosnąć po ok. 6000 kroków; drugi seed niepełny (zamrożenia kontenera).
- **Iteracja 89 — ZAKOŃCZONA, POTWIERDZONE (kontrola):** wynik 59 odtworzony na CPU x86 / torch 2.15 (P0 − PA = 0,0836 wobec 0,0808).

## Następne (po bramce nowości)
0. **[Robotyka, symulacja | kontynuacje wyniku 83–84, niski priorytet nowości]** (a) rusztowanie PD o wzmocnieniu ustawianym przez sieć — czy da się mieć zysk w zakresie bez straty poza nim; (b) powtórka na ramieniu 6-stawowym SO-ARM100 w symulacji (bliżej sprzętu); (c) inne okna włączenia rusztowania.
1. **[LLM, gramatyka | pomysł własny 2026-12-03; bramka do zrobienia]** Priorytet uwagi wyliczony ze zliczeń: dodatek do logitów uwagi równy współwystępowaniu (PMI) klasy tokenu i-tego z klasą tokenu j-tego na danej odległości — dla modelu, który ocenia token w kontekście dwustronnym (dyskryminator albo model maskowany). Celuje w mechanizm opisany w literaturze opóźnionego uogólnienia (kilka głowic zaczyna patrzeć na właściwy kontekst). Ryzyko: dyskryminator z Iteracji 77 był niestabilny; kontrola: priorytet z przetasowanymi klasami.
2. **[Robotyka, symulacja | hipotezy z bazy, bramka do zrobienia]** „Screening Robot Controller Structures by How They Fail Early” (df03531b999b55a0), „How Many Real Robot Trials Does a Simulator Save?” (d1f37860e36908ae), „Concept-Bottleneck Action Chunking for Low-Cost Robot Arms” (51e559e8767c60c5). Wyłącznie MuJoCo / logi offline.
3. **[LLM | cel liczbowy]** Arena strumieniowa: pobić zpaq -m58 (1,4372 bpb w 274 s) systemem uczonym przy równym czasie ściennym (obecnie 1,4758).
4. **[LLM | hipoteza z bazy Alien 51d417427d9a1de7, nietestowana]** Pamięć kubełkowa adresowana haszem stanu ukrytego wobec adresowania n-gramem i posortowanych kontekstów.
5. **[LLM | CZĘŚCIOWO ZNANE]** Darmowy nauczyciel z sortowania: miękkie cele z rozkładu następnych bajtów posortowanych sąsiadów, wygaszane w trakcie treningu.
6. **[Optymalizacja | hipoteza z bazy Alien 54b5f1f4efd77957, nietestowana]** Trening w postaci sfaktoryzowanej z równoważeniem czynników; sens przy d ≥ 240.
7. **[LLM, gramatyka | wymaga decyzji o budżecie]** Krzywa „trafność gramatyczna za czas” dla modeli 10–30 M parametrów przez godziny na laptopie — pomiar kontrolny, nie nowość.

## Odłożone (znane — tylko jako kontrole)
- **[2026-12-03 09:35]** Arena gramatyczna dla metod minutowych (Iteracje 72–80): zamknięta. Tablice klas w sieci bajtowej (73), sieć na ciągu klas (75), skalowanie do 600 s (76), dyskryminator podmienionych słów (77), łączenie ocen (78), punktowanie bez częstości słów (79), cechy nielokalne ze zliczeń (80) — nic nie wychodzi ponad 61%.
- **[2026-12-03]** Faza worków bajtów (71): odrzucona w metryce bpb.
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
