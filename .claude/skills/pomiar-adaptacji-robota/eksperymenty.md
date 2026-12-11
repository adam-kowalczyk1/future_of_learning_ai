# Projekty eksperymentów E1–E5

## Spis
- E1 — wiedza o własnym ciele bez zadania a powrót do sprawności po nieprzewidzianej usterce (T27, T27b/T24, T29a)
- E2 — pętla PD przed opóźnieniem i za nim (T1, T2)
- E3 — zapis przestrzeni: XY, względny, populacja „komórek miejsca” (T30, T30b)
- E4 — różne drogi do 100% a przenoszenie na zadania podobne (T29, T28)
- E5 — dwa systemy w robocie: wolny planista + szybka polityka wobec jednego modelu (T26 w wersji robotycznej)
- E5b — trzy sposoby łączenia planisty z wykonawcą: osobno / razem z pełnym sprzężeniem / razem z odciętym gradientem (wybór użytkownika: „razem”, dopisane 2026-12-06 11:25 UTC)
- E6 — obraz dwiema drogami: świeże „gdzie” w szybkiej pętli, „co” dla wolnego planisty (T32; tylko po zgodzie użytkownika; dopisane 2026-12-06 11:35 UTC)
- E7 — przestawiona kamera: odzyskać kilka liczb zamiast całej umiejętności (prośba użytkownika; tylko po zgodzie; dopisane 2026-12-06 12:22 UTC)
- E8 — uczenie na żywo z poprawkami nauczyciela: pierwsze zadanie, drugie podobne, powrót po zmianie (symulacja; dopisane 2026-12-08 21:43 UTC)
- R0–R3 — tor prawdziwego ramienia (KAŻDY etap tylko za zgodą użytkownika; dopisane 2026-12-08 21:43 UTC)
- E9 — rozwój bez sędziego: pchanie z przypisaniem z perspektywy czasu, potem ciekawość (najpierw symulacja; dopisane 2026-12-09 06:56 UTC)
- E10 — trzy rundy samodoskonalenia pchania (po E9; symulacja; dopisane 2026-12-09 07:47 UTC)
- MAPA CAŁOŚCI — `reports/Jedna architektura uczącego się SO101.md`: warstwy L0–L5 według czasu, umowy między nimi, drabina eskalacji, jeden sygnał (zespół modeli) do ciekawości, marzeń i wzrostu; kolejność E9 → E10 → E11 → E11b → E11c (dopisane 2026-12-09 18:38 UTC)
- R4 — zmiana tarcia przy pchaniu: A prosta korekta / B jeden model / C pięć modeli; audyt człowieka sędziego-czujnika; najpierw symulacja (po recenzji użytkownika; E11, E11b, E11c i EEG odłożone do wyniku R4; dopisane 2026-12-09 18:46 UTC)

Projekty są punktem wyjścia; szczegóły (progi, budżety, liczby) ustalasz w `plans/<id>.json` i w prerejestracji.

## Kolejność (konsensus dwóch niezależnych syntez, 2026-12-05 13:48 UTC)
Obie syntezy (`research_notes/Pytania integracja i myślenie/synteza_A.md`, `synteza_B.md`), pisane bez wglądu w siebie nawzajem, niezależnie postawiły **E2 na pierwszym miejscu** i niezależnie doszły do tej samej tezy (A3 = B6): przewaga układu „szybka pętla + wolny uczeń” nad jednym modelem tej samej wielkości pochodzi ze świeżości informacji — szybka część liczy przed opóźnieniem — a nie z samego podziału pracy. E2 jest więc jednocześnie bramką dla wszystkich wyników z regulatorem i pierwszym testem tezy o dwóch modelach (T26). Dalej: rdzeń E1 (z poprawkami niżej), potem E3 w postaci „geometria × napęd”, E4 z pomiarem czułości ucznia na kanał historii, E5 jako testy celowane. Obie syntezy proponują też porzucić sieci impulsowe jako osobną tezę (zostaje tylko ślad uczenia przesunięty o opóźnienie jako opcjonalne ramię E2) i porzucić „dwa modele jak jeden umysł” jako twierdzenie bez miary.

## E1 — Czy wiedza o własnym ciele, zdobyta bez zadania, skraca powrót do sprawności po nieprzewidzianej usterce i na nowym zadaniu?

**Najbliższe prace (bramka nowości):** Cully i in. 2015 (mapa zachowań, 8 prób po uszkodzeniu, ale ok. 40 mln ocen w symulacji z góry i jedno zadanie); URSA arXiv 2508.19172 (5 h danych, 8 prób po uszkodzeniu, eksploracja nagradzana chodem, to samo zadanie po uszkodzeniu); Bongard i in. 2006 (modele siebie, ruchy rozróżniające; poprawny model w ok. połowie przebiegów); Chen i in. 2022 (7888 próbek; rozpoznanie usterki spośród dwóch klas). Najbliżej w świecie VLA (notatka `vla_adaptacja_i_odpornosc.md`): ReGround — model ciała z gaworzenia bez zadania przy zamrożonym VLA, π0.5 przy opóźnieniu 400 ms z 0,16 do 0,90, a przy 250 ms 1000 przejść gaworzenia (ok. 50 s czasu robota) daje 0,98 z 0,61; prosta liniowa kalibracja naprawia obrót i wzmocnienie, ale zawodzi przy 400 ms (0,07) — tylko symulacja LIBERO (sprawdzone u źródła, `weryfikacja_kluczowych_twierdzen.md`); Self-Adaptive VLA — 46–49% odzysku po 1 nieudanej próbie i 80–84% po 6, ale tylko dla rodzajów zmian widzianych w dotrenowaniu. Brakuje: wiedza o ciele bez zadania → usterka spoza przewidzianej rodziny → NOWE zadanie → próby do kryterium wobec ucznia bez tej wiedzy.

**Ciała:** C1 — `src/sim/arm.py` (`Arm`, `ArmParams`, `tasks()`, `rollout()`; moment, opóźnienie); C2 — `src/sim/so100.py` (`So100`, `So100Params`, `explore_ctrl()`; serwa pozycyjne, opóźnienie komendy; wariant `So100Torque`).

**Zadania:** A — dojście do losowych celów w przestrzeni stawów (`tasks()`); B — nowe, nieobecne w poznawaniu ciała i w treningu L1, o innej strukturze (np. śledzenie celu przez kilka punktów pośrednich albo cele w wydzielonym, nieodwiedzanym rejonie). Odległość B od A z parametrów zadania.

**Usterki** (w symulatorze, nieznane uczniom): U1 osłabiony napęd jednego stawu (moment lub wzmocnienie serwa × 0,5); U2 zablokowany staw; U3 ciężar na końcówce; U4 opóźnienie + 3 kroki; U5 odwrócony kierunek jednego napędu; U6 usterka strukturalna, której liniowa identyfikacja nie ma w swoim wzorze: martwa strefa momentu (C1: `ArmParams(servo=True, db=…)`) albo luz w przekładni. Rodzina „przewidziana” dla L5: U1 i U3.

**Chwila usterki:** usterka pojawia się w chwili nieznanej uczniom, w trakcie pracy na zadaniu A. Mierz też, po ilu próbach L2–L4 ją wykryli; L0 uruchamiany „od zera” dostaje wiedzę o chwili usterki za darmo — zapisz to jako jego przewagę albo dodaj wariant L0 bez tej wiedzy.

**Uczniowie:**
| Uczeń | Rola | Opis |
|---|---|---|
| L0 | bez_mechanizmu | od zera po usterce |
| L1 | inny | mistrz zadania A na zdrowym ciele (do plateau), po usterce dostrajany do B |
| L2 | badany | model ciała z gaworzenia bez zadania (N epizodów losowych ruchów; wzorzec `src/learning/world_model.py`: `train_wm`, `adapt`, `ModelArm`), po usterce k losowych prób, potem planowanie lub trening w modelu na B |
| L3 | badany | jak L2, ale próby po usterce wybierane według niezgody zespołu modeli |
| L4 | klasyka | identyfikacja parametrów (`sysid.py` dla C1, `sysid6.identify6` dla C2) z prób po usterce + regulator lub kompensacja; dla C2 także „wyślij cel” |
| L5 | inny | losowanie fizyki w rodzinie „przewidzianej” (U1, U3) |
| L2-pom | kontrola_negatywna | L2 z pomieszanymi wejściami modelu, ta sama liczba parametrów |
Dodatkowo „usterka zerowa” (zdrowe ciało, tylko nowe zadanie B). L1, L2, L5 dostają ten sam budżet prawdziwych epizodów przed usterką.

**Miara:** próby po usterce do kryterium na zadaniu B (np. J ≤ 1,25 × J najlepszego ucznia na zdrowym ciele, sustain 3, budżet 50); dodatkowo: czy i po ilu próbach uczeń wykrył i nazwał usterkę (L2–L4).

**Przewidywania (wpisz prawdopodobieństwa):** P1 — na usterkach liniowych (U1, U3, U4, U5) klasyka L4 dorównuje L2 albo ją bije; przewaga L2 nad L4 i nad L0 pojawia się tylko na usterkach strukturalnych (U2, U6) — główne porównanie to L2 wobec L4, nie tylko wobec L0; P2 — L3 < L2; P3 — L5 dobre na U1 i U3, słabe poza nimi; P4 — L4 słabe na U2 i U6; P5 — L1 zaczyna po usterce gorzej niż L2. Ryzyko z góry: L2 może przegrać z L4 wszędzie (lokalne zmiany szkodzą modelom świata) — to ważny wynik.

**Rdzeń, jeśli całość za długa:** C1 i C2; U1, U2, U6; L0, L2, L3, L4; 12 ziaren.

**Do zrobienia po syntezach (zgodne w obu):** podzielić E1 na E1a — ile mówi jedna próba po usterce (cały przebieg ruchu wobec samej oceny) i gdzie siedzi wiedza o ciele (model używany przy decyzji wobec wstępnego treningu polityki; za długie gaworzenie na zdrowym ciele może spowalniać odzysk) — oraz E1b — ruchy-pytania przypisujące przyczynę własnego błędu (A1 = B8), wobec losowych i wobec stałej listy pomiarów.

*Poprawione 2026-12-05 13:46 UTC po niezależnej syntezie A (`research_notes/Pytania integracja i myślenie/synteza_A.md`): liczby ReGround, usterka strukturalna U6, nieznana chwila usterki, przewidywanie P1 względem klasyki. Dalsze zmiany E1 (uczeń przypisujący przyczynę błędu, ramię z kanałem historii i sondą) czekają na drugą syntezę.*

## E2 — Szybka pętla przed opóźnieniem czy za nim: odruch, nie „dwa modele” (T1, T2, T26; tezy A3 i B6)

**Pytanie:** czy przewaga układu „szybka pętla + wolny uczeń” nad jednym modelem tej samej wielkości wynika z tego, że szybka część liczy na świeżym stanie przed opóźnieniem aktuacji — i czy znika, gdy przenieść ją za opóźnienie.

**Najbliższe prace:** ImpedanceMimic (przy 20 ms opóźnienia obserwacji: uczona impedancja na bieżącym stanie 93,5%, stałe PD 65,6%, sam moment 3,3%; sprawdzone u źródła); wzór K_D^eff = K_D − δt·K_P (arXiv 2607.24079, przybliżenie pierwszego rzędu); Leap-VLA (97,5% → 61,4% przy planie odświeżanym co 2 s, 95,5% z wiekiem wiadomości na wejściu). Porównania pary z jednym modelem tej samej wielkości z kontrolami kanału i atrap nie znaleziono.

**Ciała:** C1 `src/sim/arm.py` (moment; dziś CAŁE sterowanie, łącznie z PD, przykładane po opóźnieniu — wariant „przed opóźnieniem” wymaga nowej ścieżki w skrypcie eksperymentu, bez zmiany domyślnych ścieżek `src/`); C2 `src/sim/so100.py` (serwo pozycyjne: pętla sprzętowa już jest przed opóźnieniem magistrali) oraz `So100Torque` (bez pętli sprzętowej).

**Siatka:** opóźnienie 0, 2, 4–6 (zakres treningu), 7–9 kroków × tarcie lepkie (w tym rząd ×0,45); zadania: sięganie do celu nieruchomego (quasi-statyczne) i do celu ruchomego (dynamiczne).

**Uczniowie:**
| Uczeń | Rola | Opis |
|---|---|---|
| sama sieć | bez_mechanizmu | polityka na opóźnionym stanie |
| PD za opóźnieniem | inny | jak w dotychczasowych biegach 83–86 (`--kp 4.0 --kd 0.2`) |
| PD przed opóźnieniem | badany | ta sama para (K_P, K_D) liczona na świeżym stanie |
| uczona impedancja przed opóźnieniem + wolny planista | badany | planista co M kroków na stanie opóźnionym, szybka część co krok na świeżym |
| jeden model tej samej wielkości | jeden_model_tej_samej_wielkosci | suma parametrów, z historią akcji; (a) przy tym samym budżecie obliczeń na sekundę, (b) co krok — górna granica raportowana osobno |
| przecięty kanał | przeciety_kanal | planista wysyła stały cel (wariant „także w treningu” i „tylko w teście” — wybór z góry) |
| atrapy | atrapy | wiadomość planisty z innego epizodu z tym samym celem |
| klasyka | klasyka | dostrojone PD + identyfikacja parametrów najmniejszymi kwadratami |
| opóźnienie zerowe | kontrola_negatywna | test interakcji: przewaga może istnieć przy 0, ale ma rosnąć z opóźnieniem |

**Krok zero, bez treningu:** liniowy model jednego stawu z opóźnieniem — granica stabilności dla obu położeń pętli; dla K_P = 4,0, K_D = 0,2, b = 0,09: τ ≈ (K_D + b)/K_P ≈ 7,3 kroku.

**Miara:** koszt J w zakresie i poza nim oraz próby do kryterium po zmianie opóźnienia (U4); główny wynik to nachylenie „próby / koszt względem opóźnienia” dla pętli przed i za opóźnieniem.

**Przewidywania (wpisz prawdopodobieństwa):** nachylenie mniejsze dla pętli przed opóźnieniem niż za nim i niż dla jednego modelu; za opóźnieniem para ≈ jeden model; przewaga pary rośnie z opóźnieniem × szybkością zmian celu, a przy celach nieruchomych i opóźnieniu zerowym ≈ 0; w C2 „para” jest za darmo dzięki pętli serwa. **Obalenie:** przewaga nie zależy od położenia szybkiej części względem opóźnienia, albo jeden model z historią akcji dorównuje przy wszystkich opóźnieniach, albo para nieświeża bije jeden model o próg z prerejestracji (wtedy liczy się podział pracy, nie świeżość).

**Ryzyko:** teza może okazać się T1 w innym języku — wartość dodana to kontrole pary; uczciwe liczenie obliczeń na sekundę pary i jednego modelu łatwo zepsuć, więc rachunek zapisz w planie.

## E3 — Zapis przestrzeni (T30, T30b)

Ten sam uczeń z wejściem: XY bezwzględne; wektor do celu względem chwytaka; populacja „komórek miejsca”. Uczy się w jednym rejonie i skali; test: nowe położenia, skale, obroty. Kontrole: populacja z pomieszanym przyporządkowaniem (te same liczby, zniszczony sens przestrzenny); zadanie wymagające dokładnego położenia bezwzględnego (tam zapis względny może przegrać). Literatura: zapis względny do celu 83,1% wobec 0% dla współrzędnych świata (arXiv 2410.12124) — E3 dodaje populację i rozdziela położenie, skalę i obrót.

## E4 — Różne drogi do 100% a przenoszenie (T29, T28)

Drogi do plateau na zadaniu A: poprawka między powtórzeniami, naśladowanie, uczenie ze wzmocnieniem, model ciała + planowanie; każda także z odmianami zadania A (tempo, rozmiar, położenie). Potem pięć zadań podobnych, ale innych, w ustalonych odległościach; miara: próby do kryterium na każdym i łączny budżet. Pułapka: ziarna różnią się przenoszeniem przy tym samym wyniku na A — porównuj drogi przy rozrzucie ziaren.

## E5 — Dwa systemy w robocie (T26)

Wolny planista (niska częstotliwość, wysyła podcel lub wektor) + szybka polityka; wobec jednego modelu tej samej łącznej wielkości i budżetu, pary z przeciętym kanałem i pary z wiadomościami-atrapami; wariant, w którym szybka polityka może odsyłać planiście sygnał (postęp, niepewność). Miara: próby do kryterium na nowym zadaniu i po zmianie dynamiki. Literatura: przy równym budżecie jeden agent zwykle dorównuje wielu (modele językowe) — przewiduj ostrożnie. Z notatki `vla_dwa_systemy.md`: nikt nie porównał robota dwusystemowego z jednym modelem tej samej wielkości z kontrolami kanału i atrap; szybka część często ignoruje wiadomość (czułość wykonawcy na plan 0,6%, po wymuszeniu 42,6%; arXiv 2609.30833); pełne sprzężenie gradientów szkodzi, odcięcie gradientu pomaga (arXiv 2505.23705); polityka trenowana synchronicznie spada z 97,5% do 61,4% przy odświeżaniu planu co 2 s, a z wiekiem wiadomości na wejściu wraca do 95,5% (arXiv 2611.01011). Kontrola obowiązkowa: wymazanie wiadomości w czasie testu.

## E5b — Trzy sposoby łączenia wolnego planisty z szybkim wykonawcą (wybór użytkownika: „dwa moduły trenowane razem”)

**Pytanie:** która z trzech rodzin z literatury (`research_notes/Pytania integracja i myślenie/vla_dwa_systemy.md`) daje najmniej prób po zmianie i najlepiej znosi rzadkiego planistę: (a) dwa moduły trenowane osobno, połączone stałym, czytelnym łączem; (b) dwa moduły trenowane razem, połączone uczonym wektorem; (c) jeden model. Użytkownik obstawia (b) — to jest hipoteza do obalenia, nie założenie.

**Co już wiadomo:** pełne sprzężenie gradientów szkodzi — odcięcie gradientu z części ruchowej do części rozumiejącej działa lepiej (Knowledge Insulation, arXiv 2505.23705), odmrożenie obu części naraz rozwala trening (OpenHelix), ściśle zgrane pary tworzą „prywatny język” i tracą przy zmianie partnera (Hanabi: 23,97 z własnym partnerem wobec 2,52 z obcym); Helix deklaruje przepływ gradientów z części szybkiej do wolnej tylko na blogu firmy. Z E2 i E5: o odporności decyduje świeża pętla przy napędzie; dobrze zrobiona klasyka przy napędzie jest prawie tak dobra jak uczona para.

**Uczniowie** (wszyscy z szybką częścią przy napędzie; RÓWNA informacja: szybka część zna cel tylko z chwili planowania — błąd wykryty w E5):
| Uczeń | Rola | Opis |
|---|---|---|
| OSOBNO | badany | wykonawca: mała sieć przy napędzie, trenowana najpierw sama na losowych poleceniach (q_ref, K_P, K_D, moment wyprzedzający); potem planista trenowany przy zamrożonym wykonawcy |
| RAZEM_pelne | badany | planista i wykonawca trenowane razem od początku, łącze = uczony wektor (np. 8 liczb), gradient płynie przez całość |
| RAZEM_odciete | badany | jak wyżej, ale gradient z wykonawcy nie płynie do planisty; planista uczy się z własnego celu pomocniczego (przewidzieć q_ref) |
| JEDEN | jeden_model_tej_samej_wielkosci | jak w E5, przy tym samym budżecie obliczeń na sekundę |
| klasyka | klasyka | PD przy napędzie z celem z chwili przyłożenia (jak L4v z dokładki E1) |
| przecięty kanał / atrapy | przeciety_kanal / atrapy | dla każdej pary, tylko w teście |
| ZAMIANA_PARTNERA | inny | planista z jednego ziarna + wykonawca z innego (dla każdej pary) — miara przenośności łącza |

**Siatka:** planista co M ∈ {10, 25, 100} kroków (100 ms, 250 ms, 1 s); C1 i `So100Torque`; cel nieruchomy i ruchomy; zmiany: opóźnienie 5 → 8, słabszy silnik.

**Miary:** koszt w zakresie; nachylenie względem opóźnienia; próby po zmianie (z czulszym kryterium niż w E2 — ustalonym przed pilotem); kara za zamianę partnera = J(ZAMIANA) / J(własny partner).

**Przewidywania (wpisz prawdopodobieństwa):** RAZEM_pelne najlepsze na ćwiczonym zadaniu przy częstym planiście, ale z największą karą za zamianę partnera; RAZEM_odciete ≈ RAZEM_pelne na ćwiczonym i z wyraźnie mniejszą karą; OSOBNO najbardziej przenośne; przewaga par nad JEDEN rośnie, gdy planista jest rzadszy; wszystkie pary ≈ klasyka na celu nieruchomym. **Obalenie wyboru użytkownika:** RAZEM_pelne nie bije OSOBNO ani RAZEM_odciete w żadnej komórce siatki o próg z prerejestracji.

## E6 — Obraz dwiema drogami: świeże „gdzie” w szybkiej pętli, „co” tylko dla wolnego planisty (T32; TYLKO PO ZGODZIE UŻYTKOWNIKA)

**Źródło:** `research_notes/Pytania integracja i myślenie/wizja_bez_tokenow.md` (tezy TW1 i TW6; weryfikacja liczb: `weryfikacja_wizja.md`). Dopisane 2026-12-06 11:35 UTC.

**Pytanie:** czy szybka pętla, która w każdym kroku dostaje świeży, mały sygnał z obrazu (różnicę cel − chwytak w pikselach), znosi opóźnienie kamery i modelu wyraźnie lepiej niż sieć tej samej wielkości licząca wszystko z pełnego obrazu za opóźnieniem — czyli czy wynik E2 przenosi się na wzrok.

**Co już wiadomo:** π0 bierze nowy obraz co 0,5–0,8 s i między nimi wykonuje kawałek ruchów bez patrzenia; 87,5–94% tokenów obrazu da się wyciąć bez dużej straty; najważniejszy jest wycinek wokół chwytaka (Oat-VLA). Udane układy (DexGraspVLA, SVM, RoboDual, FiS-VLA) dają szybkiej części własny, świeży sygnał przestrzenny, ale żadna praca nie oddziela „świeży sygnał przy napędzie” od „ta sama informacja za opóźnieniem”. Biologia: automatyczna korekta ręki reaguje na zmianę położenia celu po ok. 110–160 ms (Brenner i Smeets 1997; Day i Lyon 2000), a na zmianę koloru nie (Pisella 2000) (spór o niezależność dwóch dróg — zob. notatki).

**Kamera (do zbudowania, poza `src/eval/`):** rasteryzacja stanu do obrazu 32×32 lub 64×64 (cel, chwytak, opcjonalnie plamy-rozpraszacze, szum, jasność), z OSOBNYM opóźnieniem kamery {0, 2, 5, 10} kroków, oprócz opóźnienia napędu. Najpierw test, że obraz poprawnie odwzorowuje stan.

**Uczniowie:**
| Uczeń | Rola | Opis |
|---|---|---|
| DWIE_DROGI | badany | wolny planista widzi pełny obraz rzadko i wybiera cel; szybka pętla przy napędzie dostaje co krok różnicę cel − chwytak z najświeższej klatki |
| CAŁOŚĆ_ZA_OPÓŹNIENIEM | bez_mechanizmu | ta sama łączna sieć, pełny obraz, wszystko liczone za opóźnieniem |
| JEDEN | jeden_model_tej_samej_wielkosci | jeden model, pełny obraz co krok, ten sam budżet obliczeń na sekundę |
| IBVS | klasyka | klasyczne serwo wizualne (błąd w obrazie × dostrojone wzmocnienie), przy so100 także „wyślij cel” |
| przecięty kanał szybki / przecięty kanał wolny / atrapy | przeciety_kanal / atrapy | zero zamiast sygnału; sygnał z innego epizodu |
| cel nieruchomy | kontrola_negatywna | przewaga ma zniknąć |

**Zadanie i zmiany:** dojście do jednego z 3 celów wskazanego symbolem; zmiana = skok celu w trakcie epizodu, dryf celu, nowe opóźnienie kamery; C1 i `So100Torque`.

**Miary:** próby do kryterium po zmianie; nachylenie kosztu względem opóźnienia kamery; osobno: o ile rośnie koszt po przecięciu kanału wolnego, a o ile po przecięciu szybkiego.

**Przewidywania (wpisz p):** DWIE_DROGI traci ≥ 3× mniej przy rosnącym opóźnieniu kamery niż CAŁOŚĆ_ZA_OPÓŹNIENIEM; przecięcie kanału wolnego po wyborze celu zwiększa koszt o < 10%, przecięcie szybkiego ≥ 2×; IBVS dorównuje DWIE_DROGI przy celu nieruchomym. **ODRZUCONE**, jeśli stosunek szkód < 1,5× albo IBVS dorównuje badanemu we wszystkich komórkach.

**Kolejne tezy z tego wątku (bez projektu, do kolejki):** TW2 małe „gdzie” od zera kontra zamrożone tokeny (zmiana położenia vs zmiana wyglądu); TW3 wycinek wokół chwytaka wystarcza; TW4 różnica w obrazie przenosi się na nowe ustawienie kamery; TW5 sygnał „zmian” jak siatkówka przy tym samym budżecie bitów.

## E7 — Przestawiona kamera: odzyskać kilka liczb zamiast całej umiejętności (prośba użytkownika; TYLKO PO ZGODZIE UŻYTKOWNIKA)

**Źródło:** `reports/Odporność robota na zmianę kamery.md` (tezy TK1–TK5, tabela poprawek) i notatki w `research_notes/Odporność robota na zmianę kamery/`. Dopisane 2026-12-06 12:22 UTC. Wymaga tej samej syntetycznej kamery co E6 (rzut punktów ciała i celu kamerą otworkową na obraz 32×32 lub 64×64, z kanałem głębi); cel tylko w obrazie, nie w stanie; tło losowe; wielkość ruchu kamery w pikselach.

**Pytanie:** ile prób po nieznanym przestawieniu kamery potrzebuje robot, który po zmianie dopasowuje tylko mały wektor kamery (8 liczb homografii na `arm.py`, 6 ekstrynsyk na `so100.py`) z kilku póz własnego ciała porównanych z kinematyką prostą — wobec tej samej sieci douczanej w całości i wobec klasycznej kalibracji. W literaturze nikt nie liczy prób do kryterium po ruchu kamery (wszyscy podają skuteczność przy stałym budżecie).

**Co już wiadomo:** OpenVLA 76,5% → 1,1% po ruchu kamery (LIBERO-Plus, sprawdzone u źródła); poprawki bez prób dają 70–95% (wiele widoków, geometria w ramie robota, przerobienie obrazu do widoku z treningu); po zmianie wystarczy przestroić ok. 4 tys. parametrów (48,5% → 87,1% z jedną demonstracją), a pełne douczanie szkodzi; ruch-pytanie 30 kroków: 42,8% → 76,3% (losowy ruch: 60,5%); tolerancja kalibracji 1–3 cm i 1–3°; biologia: znana zmiana 0 prób, nieznane małe przesunięcie (pryzmaty) 10–30 prób, widok ręki i celu naraz — prawie bez błędu, ale bez trwałego przestrojenia.

**Rdzeń (TK1 + TK2), uczniowie:**
| Uczeń | Rola | Opis |
|---|---|---|
| WEKTOR_KAMERY | badany | polityka w ramie robota zamrożona; po zmianie dopasowany tylko wektor kamery z K ∈ {2, 3, 5, 10} póz sondy (pozy wliczone w próby) |
| RÓŻNICA_W_OBRAZIE | badany (2) | sterowanie na różnicy pikseli „cel − chwytak”, jakobian obrazu z n ruchów próbnych + poprawki Broydena |
| CAŁA_SIEĆ | bez_mechanizmu | ta sama sieć bez wektora kamery, po zmianie douczana w całości; wariant równego kosztu dostaje K dodatkowych prób |
| KALIBRACJA | klasyka | najmniejsze kwadraty: homografia z ≥ 4 położeń końcówki (`arm.py`), DLT/PnP (`so100.py`), potem przerobienie obrazu do widoku z treningu; na so100 także „wyślij cel” |
| IBVS_STARY_JAKOBIAN | klasyka (2) | klasyczne serwo z jakobianem sprzed zmiany |
| kamera bez ruchu; klatki sondy sparowane z kątami z innej chwili; cel jako obraz ze starej kamery | kontrola_negatywna | przewaga ma zniknąć / RÓŻNICA_W_OBRAZIE ma zawieść |
| wektor kamery z innego ustawienia | atrapy | ma szkodzić |

**Zmiany:** obrót, pochylenie, przesunięcie, zbliżenie; 4 wielkości w pikselach. **Uwaga:** na `arm.py` (płaskie ramię) każdy ruch kamery to dokładna homografia, więc wynik pozytywny jest tam górną granicą, a mocny jest dopiero wynik negatywny; na `so100.py` test musi zawierać PRZESUNIĘCIE kamery (sam obrót też daje dokładną homografię). Sprawdź, po której stronie opóźnienia działa PD w `arm.py`.

**Miary:** próby do kryterium po zmianie (np. ≥ 90% sięgnięć z błędem < 1 cm w oknie 20 epizodów — ustal przed pilotem); błąd kamery w funkcji K; wynik na starym widoku po powrocie; dla RÓŻNICA_W_OBRAZIE także celność ruchu bez obrazu po 1, 5 i 20 próbach.

**Przewidywania (wpisz p):** WEKTOR_KAMERY ≤ K + 3 prób i ≥ 3× szybciej niż CAŁA_SIEĆ; KALIBRACJA dorównuje WEKTOR_KAMERY na `arm.py` (klasyka jest pierwszym sędzią — wtedy wniosek brzmi „wystarczy klasyczna kalibracja”); RÓŻNICA_W_OBRAZIE trafia w 1. próbie po przesunięciu, ale jej ruch na ślepo się nie poprawia. **ODRZUCONE**, jeśli WEKTOR_KAMERY nie jest ≥ 3× szybszy od CAŁA_SIEĆ na obu ciałach.

**Dalsze tezy z raportu (bez projektu):** TK3 liczba widoków w treningu i kanały z położeniem piksela; TK4 wycinek wokół chwytaka (para kanałów: działa tylko w zadaniach lokalnych); TK5 pamięć dawnych kalibracji i małe kroki (powrót do znanej kamery w 1. próbie).


## E8 — Uczenie na żywo z poprawkami nauczyciela (symulacja; dopisane 2026-12-08 21:43 UTC)

**Źródło:** `research_notes/Pytania integracja i myślenie/live_imitation.md` (Live Imitation: 88–100% w 17–40 min od zera na 7 z 9 zadań — liczby autorów, niesprawdzone u źródła); HIL-SERL w notatkach z rundy 1 (`research_notes/Tani trening robotów mapa i tezy/rl_od_zera_na_prawdziwym_robocie.md`, `…/imitacja_male_polityki_tanie_ramiona.md`). PROTOCOL v9.

**Pytanie:** ile prób robota i ile przejęć sterowania przez nauczyciela potrzeba do kryterium, gdy uczeń uczy się od zera na żywo (nowe wagi przy każdym zapytaniu, uczy się tylko z kroków nauczyciela w udanych epizodach), wobec tej samej sieci uczonej offline na tej samej liczbie kroków nauczyciela — i czy DRUGIE, podobne zadanie oraz powrót po zmianie idą szybciej. Tej ostatniej części nikt nie mierzył.

**Nauczyciel w symulacji:** klasyczny regulator z celem z chwili przyłożenia (jak L4p z dokładki 96a); przejmuje sterowanie, gdy błąd ucznia przekroczy próg ustalony przed pilotem; każde przejęcie i każdy krok nauczyciela liczone w koszcie. Ograniczenie: nauczyciel symulowany jest doskonały i niezmordowany, człowiek nie — wynik to górna granica.

| Uczeń | Rola | Opis |
|---|---|---|
| NA_ŻYWO | z_nauczycielem (badany) | od losowych wag; przejęcia jak HG-DAgger; wagi aktualizowane w trakcie epizodu |
| NA_ŻYWO_PO_EPIZODZIE | bez_mechanizmu | to samo, ale wagi aktualizowane dopiero po epizodzie |
| OFFLINE | bez_mechanizmu (2) | najpierw N pokazów nauczyciela, potem uczenie offline; N = liczba kroków nauczyciela zużyta przez NA_ŻYWO (równy koszt) |
| KLASYKA | klasyka | sam nauczyciel (pokazuje sufit) |
| NA_ŻYWO z nauczycielem psującym (losowe przejęcia) | kontrola_negatywna | przewaga ma zniknąć |

**Zadania:** A — dojście do celu; B — podobne (inny obszar celu albo ruchomy cel); zmiany po nauczeniu: opóźnienie 5 → 8, słabszy silnik, a po zbudowaniu kamery (E6/E7) przestawiona kamera. Ciała: C1 i `So100Torque`.

**Miary:** próby robota do kryterium; przejęcia i kroki nauczyciela do kryterium; to samo dla zadania B (przenoszenie) i po zmianie (powrót). **ODRZUCONE**, jeśli NA_ŻYWO nie potrzebuje ≥ 2× mniej kroków nauczyciela niż OFFLINE do tego samego kryterium.

## R0–R3 — Tor prawdziwego ramienia (KAŻDY etap tylko za wyraźną zgodą użytkownika; dopisane 2026-12-08 21:43 UTC)

Zasady bez zmian: bez zgody na konkretny etap — żadnych komend do portów szeregowych ani USB. Przed R0: od użytkownika model ramienia i serw, kamera, czy jest ramię-lider, czy działa LeRobot. Bezpieczeństwo: limity kątów i prędkości, niski moment, pusty stół, człowiek przy zasilaniu, pierwszy ruch jednym stawem o kilka stopni.

| Etap | Co | Miara |
|---|---|---|
| R0 | pomiar opóźnień kamery i serw (bez ruchu albo małe wolne ruchy jednym stawem) | opóźnienie w krokach; dopasowanie parametrów symulacji |
| R1 | kamera z własnego ciała (E7, klasycznie): 4–6 póz z naklejką na chwytaku; potem przestawiona kamera | błąd trafienia; ruchy do ponownej kalibracji |
| R2 | pętla na obrazie „cel − chwytak” (E6/TK2) wobec jednego spojrzenia przed ruchem | błąd i czas dojścia |
| R3 | uczenie zadania z poprawkami człowieka (HIL-SERL z LeRobot albo Live Imitation; ramię-lider do przejęć) | minuty robota, minuty człowieka, przejęcia do kryterium — dla zadania 1, zadania podobnego 2 i po przestawieniu kamery |


## E9 — Rozwój bez sędziego: pchanie z przypisaniem z perspektywy czasu, potem ciekawość (dopisane 2026-12-09 06:56 UTC)

**Źródło:** `research_notes/Sędzia w uczeniu robota/uczenie_bez_sedziego.md` i `sedziowie_i_oplacalnosc.md`. Pytanie użytkownika: czy model może się rozwijać bez sędziego (i czy „zamiłowanie do nauki” da się mierzyć).

**Pytanie:** ile pchnięć potrzebuje robot, który NIE ma żadnej etykiety sukcesu, żeby przesuwać klocek do zadanego położenia (≤ 15 mm, ≤ 15°), jeśli każde pchnięcie traktuje jako poprawny przykład przesunięcia, które faktycznie spowodował (przypisanie z perspektywy czasu, jak HER) — i czy wybieranie pchnięć tam, gdzie zespół modeli przewidujących najbardziej się nie zgadza (ciekawość), skraca tę drogę.

**Co już wiadomo:** HER: 0 → prawie 100% w symulacji, na prawdziwym Fetch 2/5 → 5/5 po dodaniu szumu; Act2Goal: 0,30 → 0,90 „w minutach” bez nagrody, ale na dużym modelu wstępnie wytrenowanym; ciekawość z niezgodności: 67% akcji dotykało nowych obiektów wobec 17% losowych, ale daje pokrycie, nie umiejętność; uczenie na własnych sukcesach odtwarza to, co już umie (CoachSI: +4,5 p.p. wobec +11,9 z podpowiedzią z zewnątrz). Nikt nie robił tego na SO-100/101.

| Uczeń | Rola | Opis |
|---|---|---|
| PRZYPISANIE | badany | małe modele odwrotny i w przód na liczbach (x, y, kąt klocka z kalibrowanej kamery); każde pchnięcie = przykład jego skutku; żadnej etykiety sukcesu |
| PRZYPISANIE+CIEKAWOŚĆ | badany (2) | jak wyżej, ale kolejne pchnięcie wybierane tam, gdzie 5 modeli w przód najbardziej się nie zgadza |
| LOSOWE | bez_mechanizmu | losowe pchnięcia, bez uczenia |
| HEURYSTYKA | klasyka | „pchnij od tyłu w kierunku celu” + prosty model analityczny |
| ETYKIETY_POMIESZANE | kontrola_negatywna | skutki pchnięć przypisane losowo innym pchnięciom — przewaga ma zniknąć |

**Kolejność:** najpierw symulacja (SO-ARM100 w MuJoCo + klocek na stole — wymaga dodania klocka do sceny), potem prawdziwe ramię jako etap R za zgodą użytkownika (mata z ArUco, kolorowy klocek, kalibracja z R1).

**Miary:** sukces na 50 losowych celach (≤ 10 pchnięć na cel) po 250 / 500 / 1000 / 2000 pchnięć uczenia; pchnięcia do kryterium. **Przewidywanie [WNIOSEK]:** PRZYPISANIE ≥ 60% i ≥ 15 p.p. ponad HEURYSTYKĘ po 2000 pchnięć (na prawdziwym ramieniu ok. 3,5–8 h — szacunek); CIEKAWOŚĆ dochodzi do tego samego progu w mniej pchnięć. **ODRZUCONE**, jeśli krzywa bez etykiet nie rośnie albo HEURYSTYKA dorównuje.

### E9 — doprecyzowanie po przeglądzie ciekawości (2026-12-09 07:20 UTC)

Źródła: `research_notes/Ciekawość w uczeniu robota/` (algorytmy, prawdziwe roboty, biologia, `interpretacja_zasad_nagradzania.md`), raport `reports/Ciekawość w uczeniu robota.md`. Zastępuje tabelę uczniów E9 powyżej.

**Świat (symulacja):** SO-ARM100 w MuJoCo (sterowanie pozycyjne) + klocek na stole z tarciem; stan klocka (x, y, θ) z symulatora z szumem pomiaru jak z kamery (σ ≈ 1–2 mm, 1°). Pchnięcie względem klocka: kąt podejścia φ, punkt styku s, długość d; wykonanie przez IK. **Łata szumu:** jeden róg stołu z tarciem losowanym przy każdym pchnięciu (tam nie da się nic nauczyć). Klocek poza stołem / poza zasięgiem = reset i pchnięcie zmarnowane.

| Uczeń | Rola | Opis |
|---|---|---|
| L | bez_mechanizmu | losowe pchnięcia spośród osiągalnych |
| D0 | inny | niezgoda 5 modeli w przód, bez odjęcia szumu i bez bramki postępu |
| D | badany | niezgoda 5 modeli probabilistycznych (rozrzut średnich − przewidziana wariancja), 256–1024 kandydatów, 25% losowych, bramka postępu (rejon wyłączany, gdy błąd przestał spadać), odrzut pchnięć kończących się < 3 cm od krawędzi |
| LP | badany (2) | wybór rejonu wg postępu uczenia + kompetencji (dwa osobne sygnały, jak u ludzi w Ten 2021); cele (x, y, θ) losowane w wybranym rejonie, 20% równomiernie; odległość od celu użyta do wyboru celów = sędzia geometryczny poziomu 1 — zapisać w prerejestracji |
| HEUR | klasyka | „pchnij od tyłu w kierunku celu” + prosty model analityczny |
| POMIESZANE | kontrola_negatywna | skutki pchnięć przypisane losowo innym pchnięciom |
| L_abs, D_abs | inny | jak L i D, ale pchnięcie może zacząć się gdziekolwiek na stole (pokazuje, ile zysku ciekawości to samo trafianie w klocek) |

Uczenie wszystkich: tylko przypisanie z perspektywy czasu (każde pchnięcie = przykład jego skutku); model odwrotny = przeszukanie modelu w przód.

Poprawki po raporcie `reports/Ciekawość w uczeniu robota.md`: (1) L uczy się tym samym modelem co D i LP — to jest właściwa kontrola ciekawości; „LOSOWE bez uczenia” z pierwszej tabeli E9 zostaje tylko jako dolna granica; (2) w symulacji ocena co 100 pchnięć (rzadkie punkty 250/500/1000/2000 mogą ukryć różnicę rzędu 1,5×); (3) przy POMIESZANYCH niezgoda i tak maleje (modele uczą się średniej), więc kontrolą jest błąd modelu — nie może spaść poniżej błędu przewidywania samej średniej; (4) na prawdziwym ramieniu pełny układ to ok. 467 h [SZACUNEK] — tam tylko L i D (ew. LP), 1000 pchnięć, 3 ziarna, z przerwami chłodzącymi; grzanie serw może działać jak „telewizor z szumem”, więc odjęcie szumu i bramka postępu są tam obowiązkowe.

**Miary:** pchnięcia do kryterium (≥ 60% na 50 celach, ≤ 10 pchnięć na cel, ≤ 15 mm i ≤ 15°) po 250 / 500 / 1000 / 2000; błąd modelu w przód na stałym odłożonym zbiorze (osobno rzadkie skutki: |Δθ| > 30°, |Δ| > 8 cm); pokrycie stołu (komórki 2×2 cm × 8 przedziałów kąta); pchnięcia zmarnowane; **odsetek pchnięć w łacie szumu**; krzywe udziału rejonów w czasie; czas obliczeń na wybór.

**Przewidywania do prerejestracji [WNIOSEK]:** w łacie szumu po 250 pchnięciach: LP ≤ 1/K pchnięć (K = liczba rejonów), D0 wyraźnie więcej niż L, D blisko L; błąd modelu D < LP < L; pokrycie LP > D > L; pchnięcia do kryterium LP ≈ D < L, różnica najwyżej ok. 1,5× (przewaga może być mała, bo pchnięcia zaczynają się przy klocku); L_abs → D_abs duża różnica. **Główna przewidywana interakcja:** przewaga D i LP nad L rośnie z obecnością łaty szumu.


## E10 — Trzy rundy samodoskonalenia (RSI w miniaturze) (dopisane 2026-12-09 07:47 UTC)

**Źródło:** `reports/Rekurencyjne samodoskonalenie AI i robotów.md` (sekcja z propozycją dla SO-101) i notatki w `research_notes/Rekurencyjne samodoskonalenie AI i robotów/`. Uruchamiać PO E9 (runda 0 = uczeń po E9).

**Pytanie:** czy pętla „ćwicz → kotwica z czujnika → douczaj → przyjmij tylko, jeśli nie gorzej” daje zysk w rundzie 2 i 3, czy — jak prawie wszędzie w literaturze — staje po 1–2 rundach; ile kosztują błędy sędziego i uczenie tylko na sukcesach.

**Zasady z literatury (wbudowane):** dane się dokłada, nie zastępuje; kotwica = położenie klocka z symulatora (na sprzęcie z ArUco), nie model; bramka jakości na stałym zbiorze walidacyjnym + archiwum wersji z powrotem do najlepszej; w każdej rundzie mierzone pokrycie stanów (zawężanie) i regresja na łatwym rejonie; kod oceny poza zasięgiem uczonego systemu.

| Wariant | Rola | Opis |
|---|---|---|
| A | badany | pełna pętla: wszystkie próby (także porażki) z celem przepisanym na osiągnięty skutek |
| B | inny | tylko własne sukcesy |
| C | inny | jak B + 28% fałszywych sukcesów wybranych spośród porażek prawie udanych (B − C = koszt błędów sędziego) |
| D | bez_mechanizmu | te same dane, ale model zamrożony w stanie startowym |

Runda: 300 celów; ocena na 50 nietkniętych celach (na sprzęcie ok. 20). **Kryteria [PROPOZYCJA, kalibrować w pilocie]:** R1 ≥ +10 p.p. i A > D; R2 ≥ +5 p.p., pokrycie ≥ 90% pokrycia z R1, regresja ≤ 5 p.p.; R3 bez spadku (< 2 p.p. = plateau); A − C ≥ 5 p.p.; A − B ≥ 10 p.p. Alarm: własna miara rośnie, a wynik kontrolny spada, albo ruchy stają się jednakowe niezależnie od sceny.

## E11 — Gra sama ze sobą (Alicja i Bob) przy pchaniu klocka — PROPOZYCJA, po E9 i E10 (dopisane 2026-12-09 17:19 UTC)

**Źródło idei:** uwaga użytkownika o AlphaGo („grał sam ze sobą i był swoim nauczycielem”). AlphaZero: od losowej gry, tylko z regułami, w 24 h nadludzki poziom w szachach, shogi i go (arXiv 1712.01815). Odpowiednik dla manipulacji: asymetryczna gra sama ze sobą — Alicja proponuje cel, wykonując ruchy; Bob ma ten cel osiągnąć; Alicja dostaje nagrodę, gdy Bob nie umie (Sukhbaatar i in. 2017, arXiv 1703.05407; OpenAI 2021, arXiv 2101.04882: jedna polityka, cele i obiekty niewidziane w treningu, m.in. układanie klocków — symulacja).

**Dlaczego AlphaGo działało, a czego brakuje robotowi:** (1) idealny i darmowy sędzia (wynik partii) — u nas położenie klocka z czujnika (jak kotwica w E10); (2) idealny i szybki symulator (reguły gry) — u nas MuJoCo, a na prawdziwym ramieniu próba trwa 18–48 s; (3) przeciwnik, który rośnie razem z uczniem, czyli program nauki sam z siebie — u nas Alicja (albo wybór celu wg postępu uczenia, LP z E9).

**Pytanie:** czy cele proponowane przez Alicję (która uczy się trafiać tuż poza zasięgiem Boba) dają Bobowi mniej pchnięć do kryterium niż cele losowane równomiernie i niż cele wg postępu uczenia (LP z E9).

**Uczniowie:** BOB_ALICJA (badany: cele od Alicji, pchnięcia Alicji przepisane jako pokaz dla Boba); BOB_RÓWNOMIERNIE (bez_mechanizmu: cele losowane równomiernie); BOB_LP (inny: cele wg postępu uczenia z E9); HEUR (klasyka); ALICJA_LOSOWA (kontrola_negatywna: Alicja bez uczenia — przewaga ma zniknąć). Ten sam budżet pchnięć (Alicja + Bob liczeni razem). Próg 5 mm i 5° (jak E9/E10), dwa klocki (ciała), ≥ 12 ziaren.

**Przewidywanie [WNIOSEK]:** przewaga BOB_ALICJA nad równomiernymi celami tym większa, im większa część stołu jest „łatwa” (Alicja omija łatwe i nieosiągalne cele); wobec BOB_LP — remis albo mała różnica. Uwaga z RSI: zyski z samodoskonalenia zwykle kończą się po 1–2 rundach bez nowej informacji z zewnątrz.

### E11b i E11c — „dzień i noc” w grze Alicja/Bob: marzenia (model świata) i wzrost sieci — PROPOZYCJA (dopisane 2026-12-09 18:17 UTC)

Pomysły użytkownika: pętla imagine → try → fail/succeed → try again → new perspective wpleciona w grę; model świata od początku („AI dreaming”); rozwijanie nowych połączeń. Źródła: `research_notes/Pytania integracja i myślenie/sen_marzenia_wzrost_sieci.md`.

**Dzień** (prawdziwe pchnięcia): Alicja proponuje cel → Bob najpierw „wyobraża” sobie kilka pchnięć w modelu świata (imagine) → wykonuje najlepsze (try) → kotwica z czujnika ocenia (fail/succeed) → poprawka (try again) → gdy przez M prób brak postępu: zmiana sposobu (pchnij/chwyć) albo nowy cel (new perspective).
**Noc** (zero ruchów ramienia): (a) **E11b marzenia** — Bob ćwiczy w modelu świata na celach wymyślonych przez Alicję, a dane z dnia są utrwalane (odtwarzanie, destylacja do pamięci długotrwałej); (b) **E11c wzrost** — jeśli błąd modelu przestał spadać, sieć dostaje nowe neurony/połączenia (albo odblokowuje wcześniej przygotowanego małego „eksperta”, jak w SLEEP — tam to nie jest prawdziwy wzrost, tylko zapas w stałej architekturze; porównać obie wersje), a nieużywane są przycinane lub odnawiane.

**Doprecyzowanie po pełnym tekście SLEEP (Google, arXiv 2606.03979):** test rozstrzygający to **ciąg warunków** (klocek A → B → C albo opóźnienie / tarcie / kamera). Mierzymy dwie rzeczy naraz: próby do kryterium na każdym nowym warunku (nasza główna miara) i zapominanie poprzednich warunków. Marzenia tylko z filtrem: zostają sny, które poprawiają wynik na stałym zbiorze walidacyjnym (kotwica). Najuczciwsza kontrola: ta sama architektura bez snu (jak „Hope bez snu” w SLEEP).

**Spójność z Forget-Me-Not (pamięć długiego horyzontu, arXiv 2612.12774) — dopisane 2026-12-09 18:32 UTC.** To nie jest konkurencja dla SLEEP, tylko inny poziom pamięci. Trzy poziomy, jak w mózgu (teoria komplementarnych systemów uczenia: hipokamp szybko, kora wolno):
1. **Chwila** (ostatnie sekundy) — bieżące obrazy i stan.
2. **Epizod / dzień** (sekundy–minuty–godziny) — bufor wspomnień jak w Forget-Me-Not: robot sam wybiera, co zatrzymać (po uwadze albo po przydatności), każde wspomnienie ma wiek i położenie; nie zmienia wag.
3. **Długotrwała** (dni) — wagi; noc jak w SLEEP przepisuje do nich to, co bufor z poziomu 2 uznał za ważne.

Zasady, żeby się nie gryzło: (a) **kolejność** — najpierw utrwalenie w nocy, dopiero potem czyszczenie bufora (inaczej to, co wybrane, przepada); (b) **znaczniki położenia w układzie stołu (mm), nie kamery** — po przestawieniu kamery (E7) wspomnienia w pikselach przestają pasować, a w mm zostają ważne; (c) **pomiar oddziela poziomy** — układ 2×2: z/bez bufora z wyborem × z/bez nocy, ta sama sieć; inaczej nie wiadomo, który mechanizm dał zysk; (d) na SO-101 mała wersja bufora (kilkadziesiąt wpisów, np. „gdzie leżała płytka, zanim nadgarstek ją zasłonił”), nie 25 mld kroków jak u autorów Forget-Me-Not.

**Kontrole kluczowe:** BEZ_NOCY (tylko dzień); NOC_BEZ_RZECZYWISTOŚCI (sen bez danych z dnia — model ma dryfować; kontrola_negatywna); MAŁA_STAŁA i DUŻA_STAŁA sieć o rozmiarze końcowym sieci rosnącej (czy liczy się sam wzrost, czy tylko pojemność); klasyka (HEUR). **Miary:** prawdziwe pchnięcia do kryterium; zapominanie starych celów (regresja); rozmiar sieci w czasie; ile „snu” (kroków obliczeń) na jedno zaoszczędzone prawdziwe pchnięcie. **Kolejność:** E11 → E11b → E11c, każde z osobną prerejestracją, najpierw w symulacji.


## R4 — zmiana tarcia przy pchaniu: prosta korekta vs jeden model vs pięć modeli (dopisane 2026-12-09 18:46 UTC)

Źródło: recenzja architektury wklejona przez użytkownika jako jego werdykt; szczegóły w `reports/Jedna architektura uczącego się SO101.md`, sekcja „Po recenzji”. Uczniowie: A_KOREKTA (klasyka: kolejne pchnięcie korygowane o ostatni zmierzony błąd), B_JEDEN (bez_mechanizmu: jeden model polecenie → przesunięcie), C_PIĘĆ (badany: pięć modeli, wybór próby po rozbieżności), POMIESZANE (kontrola_negatywna). Zmiana: podkładka o innym tarciu (symulacja: zmiana tarcia w MuJoCo; sprzęt: inna podkładka). Dwa ciała/zadania: dwa klocki. Miary: próby do odzyskania skuteczności; błąd na identycznych celach testowych wylosowanych przed startem; minuty obsługi i resetów (na sprzęcie); wynik po powrocie na starą podkładkę; odsetek fałszywych sukcesów automatu wg audytu człowieka (losowa część prób); dla C_PIĘĆ — odsetek dużych błędów poprzedzonych zgodą modeli. Tolerancja trafienia z ZMIERZONEJ dokładności stanowiska. Dodatkowo bez nowych biegów: z dzienników E9 policzyć, jak często 5 modeli było zgodnych tuż przed dużym błędem (dzienniki nie mają przewidywań modeli — odtwarzane przez powtórzenie deterministycznego uczenia na zapisanych pchnięciach; zgodność wag sprawdzona). W przyszłych eksperymentach zapisywać przewidywania wszystkich modeli przy każdej próbie.

## R4b — Dialog z hipotezami: model sam zadaje sobie pytania i sprawdza je ruchem — PROPOZYCJA, po R4 (dopisane 2026-12-09 19:05 UTC)

**Źródło:** pomysł użytkownika („wszystko zaczyna się od dialogu; niech model zadaje sobie pytania i tworzy hipotezy”); łączy T24 (ruch-pytanie), T26 (dwa modele jako jeden umysł) i obserwację z testu na SO-101 (Fable sam wywnioskował „mata leży niżej” i zszedł niżej). Prace pokrewne (bez liczb w tej notce): Inner Monologue (2022, model językowy planuje z informacją zwrotną ze sceny), REFLECT (2023, model językowy wyjaśnia porażki robota), KnowNo / „Robots that ask for help” (2023, niepewność → pytanie), Reflexion (2023, autorefleksja agenta).

**Po co osobny eksperyment:** w R4 jest tylko jeden rodzaj zmiany (tarcie), więc diagnoza niewiele daje — prosta korekta i tak działa. Dialog z hipotezami ma sens dopiero, gdy **różne przyczyny wymagają różnych napraw**. Dlatego R4b ma ukrytą przyczynę losowaną z kilku: inne tarcie, cięższy klocek, przesunięta kamera (błąd kalibracji), dłuższe opóźnienie napędu.

**Pętla wariantu H (badany):** porażka → model językowy dostaje zapis ostatnich prób i pisze 2–4 hipotezy z przewidywaniem, co się stanie przy danym ruchu-pytaniu → wybiera ruch-pytanie, który najlepiej rozróżnia hipotezy (np. lekkie pchnięcie w znanym miejscu, dotknięcie znacznika, ruch bez klocka) → wykonuje → odrzuca hipotezy niezgodne z wynikiem → naprawa właściwa dla przyczyny (np. przeliczenie kalibracji z ciała jak w E7 vs zmiana długości pchnięcia). Druga rola (krytyk) szuka testu, który obaliłby najbardziej prawdopodobną hipotezę.

**Kontrole:** A_KOREKTA (z R4); C_PIĘĆ (z R4); H_BEZ_PYTAŃ (hipotezy, ale bez ruchu-pytania — naprawa wg najbardziej prawdopodobnej); H_JEDEN (jeden model językowy w roli autora i krytyka, ten sam budżet tokenów — sprawdza, czy „dialog” daje coś ponad zwykłe myślenie; literatura: przy równym budżecie zysk z wielu agentów bywa mały); kontrola_negatywna: hipotezy z pomieszanymi zapisami prób.

**Pytania także po sukcesie (dopisane 2026-12-09 19:05 UTC, prośba użytkownika: „nawet jeśli wydaje mu się, że zrobił dobrze, niech dalej się pyta”).** Po udanej próbie H zadaje sobie dwa pytania: (1) „czy na pewno?” — niezależne sprawdzenie innym źródłem niż to, które ocenia (druga kamera / inny kąt, dotknięcie klocka końcówką, a na sprzęcie losowa część prób oceniana przez człowieka) — łapie fałszywe sukcesy wspólnego błędu czujnika (recenzja, punkt 2); (2) „dlaczego się udało?” — hipoteza o przyczynie i mały ruch-pytanie z drobną zmianą (np. cel przesunięty o 5 mm): jeśli sukces był szczęściem, drobna zmiana go zepsuje. Żeby nie przepalić prób: pytanie po sukcesie z budżetem — zawsze, gdy sukces był zaskoczeniem (model przewidywał porażkę) albo ledwo przekroczył próg; w pozostałych przypadkach losowo, np. co 5. sukces. Dodatkowe miary: liczba złapanych fałszywych sukcesów, koszt pytań po sukcesie w prawdziwych ruchach, wynik na celach testowych z drobnie przesuniętymi celami (odporność). Kontrola: H bez pytań po sukcesie.

**Miary:** prawdziwe próby do odzyskania skuteczności (w tym ruchy-pytania); odsetek trafnie rozpoznanych przyczyn; koszt (wywołania modelu, sekundy); dla H — czy wybrane ruchy-pytania rzeczywiście rozróżniały hipotezy. **Przewidywanie [WNIOSEK]:** przy jednej przyczynie H ≈ A; przewaga H rośnie z liczbą możliwych przyczyn, zwłaszcza gdy naprawy się wykluczają (kalibracja vs tarcie). Najpierw symulacja.

**Przegląd planu lokalnego `plans/R4b.json` (gałąź `pomiary-lokalne`, commit 9fadb53, „PLAN OK”) — zalecenia sesji badawczej z 2026-12-09, czekają na decyzję użytkownika.** Plan jest staranny (sędzia z prawdziwego stanu, przyczyna niewinna, licznik zbędnych napraw, strojenie BAYES i zapytań H przy tym samym budżecie 9 punktów). Siedem uwag, od najważniejszej:
1. **Pytania po sukcesie tylko u H.** Jeśli BAYES ich nie ma, różnica H − BAYES miesza dwie rzeczy: model językowy i samo sprawdzanie sukcesów (przy błędzie kamery to drugie łapie fałszywe sukcesy niezależnie od tego, kto myśli). BAYES powinien dostać tę samą regułę (zawsze przy zaskoczeniu albo ledwo przekroczonym progu, inaczej co 5. sukces) i te same dwa sprawdzenia.
2. **Ta sama wiedza.** Jeden wspólny plik z opisem przyczyn i ich odmian (×0,5 / ×2, 5 / 10 mm, 3°, ×0,95); modele BAYES korzystają tylko z niego i z szumu oszacowanego na ziarnach 90–91; H dostaje ten sam plik i całą historię epizodu (nie tylko „ostatnie próby”), skoro BAYES uaktualnia się po każdym pchnięciu. Skrót pliku w prerejestracji.
3. **Brak pamięci między epizodami.** Każda przyczyna występuje raz na ziarno, więc uczeń pamiętający poprzednie epizody zgadnie czwartą przez eliminację. Każdy epizod: równy rozkład początkowy BAYES, świeży kontekst modelu językowego, test, że nic z poprzednich epizodów nie przechodzi.
4. **Brakuje taniego klasyka bez diagnozy dyskretnej: IDENT.** Przyczyny są parametryczne (skala, przesunięcie, skala), więc można po porażce dopasować naraz wszystkie parametry napraw (najmniejsze kwadraty z ruchów-pytań i pchnięć, z przyciąganiem do wartości nominalnych, żeby przy przyczynie niewinnej nic się nie zmieniło). To zwykła identyfikacja układu. Jeśli IDENT dorówna BAYES i H, wniosek: nie trzeba zgadywać przyczyny, wystarczy zmierzyć parametry. Do werdyktu: H ma pobić lepszego z (BAYES, IDENT).
5. **A_KOREKTA ze strojeniem tylko na tarciu.** Lekcja z E1 (klasyka dobrze zrobiona): A dostaje ten sam budżet strojenia 3 × 3 na ziarnach 90–91 przy czterech przyczynach. C_PIĘĆ może zostać z ustawieniami z R4 (koszt), z zapisanym ograniczeniem.
6. **Drugi werdykt główny: czy diagnoza w ogóle pomaga** — lepszy z (BAYES, IDENT, H) wobec lepszego z (A, C). To pytanie praktyczne („czy warto dokładać ruchy-pytania”), ważniejsze dla budowy niż „czy model językowy”.
7. **Wersja trudniejsza przygotowana z góry** (na wypadek warunku zatrzymania P4): (a) dwie przyczyny naraz (tarcie + kamera); (b) jedna przyczyna spoza listy, nieznana nikomu (np. luz w stawie nadgarstka albo pochylony stół), z dozwoloną deklaracją „żadna z listy” dla BAYES (koszyk „inna” z progiem wiarygodności) i dla H. Uzasadnienie [WNIOSEK]: przy zamkniętej liście i znanych skutkach BAYES z zyskiem informacji jest bardzo trudny do pobicia, stąd P1 = 8%; jedyne miejsce, gdzie „tworzenie hipotez” (pomysł użytkownika) może coś dać ponad BAYES, to przyczyna spoza listy i przyczyny złożone. Miary dla (b): czy uczeń zauważył, że nic nie pasuje, i ile zbędnych napraw zrobił.
Decyzje agenta przyjmowane bez zmian (zalecenie): budżet 60 prób i 4 epizody do pilota; progi 0,05 / 0,02; brak werdyktu o parze modeli (tylko H_JEDEN); dodatek z liczbą przyczyn jako najniższy priorytet, po rdzeniu.

### Analizy dodatkowe „gdzie znika przewaga” (zalecenie z 2026-12-11, z uwag użytkownika; bez nowych biegów, gdzie się da)
1. **E1 — błąd modelu ciała tam, gdzie potrzebna precyzja.** Średni błąd przewidywania ze wszystkich ruchów może ukryć brak przykładów przy drobnych korektach blisko celu. Policzyć błąd modelu z gaworzenia osobno w przedziałach: odległość od celu (np. < 1 cm, 1–3 cm, > 3 cm) i wielkość komendy (drobna korekta vs duży ruch), plus liczbę przykładów z gaworzenia w każdym przedziale. Jeśli błąd przy celu jest duży, a przykładów tam mało — to wyjaśnia porażkę z klasyką.
2. **R4 — jeden model vs pięć na tych samych obserwacjach tuż po zmianie tarcia.** Na zapisanych (albo odtworzonych, zweryfikowanych) wagach: dla identycznych stanów z pierwszych pchnięć po zmianie porównać (a) trafność przewidywań jednego i pięciu modeli, (b) wybrane komendy (różnica kąta, punktu styku, długości), (c) jeśli komendy się różnią — który wariant wcześniej zaczyna zmniejszać błąd do celu. Interpretacja: lepsze przewidywania + prawie te same komendy = przewaga ginie w wyborze ruchu; różne komendy bez szybszej poprawy = przewaga ginie w wykonaniu albo w sprzężeniu.
3. **Pracownia G⁺ — rozdzielić dwa rodzaje zera.** Dla każdej sesji G⁺: (a) czy uczeń KIEDYKOLWIEK zaproponował prawo spoza gramatyki (z dosłownych hipotez w dzienniku); (b) jeśli tak — czy było zgodne z prawdą, czy zostało sprawdzone pytaniem/próbą, czy zostało błędnie odrzucone, czy zabrakło budżetu, czy nie zostało wybrane do próby. Dla M4 i uczniów opartych na gramatyce zapisać wprost, czy w ogóle MOGĄ zaproponować prawo spoza G (jeśli nie — zero jest z konstrukcji).

## E13 — Kiedy ruch-pytanie się opłaca? (PROPOZYCJA, 2026-12-11; hipoteza z uwag użytkownika)

**Pytanie:** ruch-pytanie pomógł w R4b i w Pracowni (+0,12 pola, każde ziarno), a jednocześnie pętla z kamerą sama wyrównuje część nieznanych zmian. Hipoteza: **ruch-pytanie daje największy zysk wtedy, gdy ta sama obserwacja pasuje do dwóch przyczyn wymagających RÓŻNYCH korekt**; gdy obie przyczyny wymagają tej samej korekty — zysk ≈ 0. Wspólna zasada z R4 [WNIOSEK]: **dokładniejsza wiedza (prognoza albo diagnoza) pomaga tylko wtedy, gdy zmienia wybrany ruch** — to klasyczna wartość informacji (EVPI) z teorii decyzji.

**Literatura (bramka nowości):** interactive perception (przegląd Bohg i in. 2017), wybór ćwiczeń według postępu (Oudeyer i in. 2007, IAC), hipotezy z LLM + bayesowski dobór eksperymentów (BoxingGym, BED-LLM), wartość informacji (teoria decyzji). Wkład projektu: **warunki**, w których to pomaga, zmierzone na tanim ramieniu przy równym budżecie.

**Układ 2 × 2 w świecie R4b (`src/sim/pchanie_ukryte.py`):** pary przyczyn dobrane z rozpoznania technicznego według dwóch zmierzonych osi:
- **D — rozróżnialność bez pytania:** jak szybko zwykłe pchnięcia rozróżniają obie przyczyny (np. iloraz wiarygodności po k pchnięciach);
- **F — koszt złej naprawy:** o ile spada sukces, gdy zastosować naprawę drugiej przyczyny.
Komórki: (niska D, wysokie F) — „trzeba pytać”; (niska D, niskie F) — „wszystko jedno, ta sama korekta”; (wysoka D, wysokie F) i (wysoka D, niskie F) — „widać bez pytania”. Kandydaci [do sprawdzenia rozpoznaniem]: tarcie ×2 vs niedojazd napędu (podobny objaw, może podobna korekta „pchaj dłużej”); przesunięcie kamery vs niedojazd napędu (podobny objaw przy kilku pchnięciach, różne naprawy).

**Uczniowie (równy budżet ruchów i czasu):** BAYES z ruchami-pytaniami; ten sam BAYES bez pytań (tylko zwykłe pchnięcia); IDENT; bez diagnozy. Kontrola negatywna: pytania z przemieszanymi wynikami.

**Miary:** zysk pytania = pole(z pytaniami) − pole(bez pytań) w każdej komórce; trafność rozpoznania; liczba złych napraw; **EVPI policzone z góry** dla każdej komórki (przewidywanie zysku z teorii) i jego korelacja ze zmierzonym zyskiem.

**Przewidywania do prerejestracji:** zysk pytania największy w (niska D, wysokie F), ≈ 0 w (niska D, niskie F) i w komórkach o wysokiej D; zmierzony zysk rośnie z EVPI. Obalenie: zysk podobny we wszystkich komórkach albo brak związku z EVPI.

**Powiązanie z R4 (analiza 2 wyżej):** w R4 sprawdzić odsetek stanów, w których 1 i 5 modeli wybierają RÓŻNE pchnięcie — jeśli mały, brak zysku z lepszej prognozy ma to samo wyjaśnienie co E13: dokładność, która nie zmienia decyzji, nic nie daje.

## E11P — Alicja i Bob w Pracowni: rywalizacja, która tworzy trudność (PROPOZYCJA, 2026-12-11, decyzja użytkownika „Tak”)

**Skąd:** pomysł użytkownika „dodajmy rywalizację”. Zwykły wyścig dwóch sieci na tej samej lampie nie daje nowej informacji (por. R4: 5 modeli obok siebie — lepszy model, nie szybszy powrót). Rywalizacja ma sens, gdy jeden gracz TWORZY trudność dla drugiego (asymetryczna gra ze sobą: Sukhbaatar i in. 2017, OpenAI 2021; nauczyciel–uczeń z programem nauczania: Matiisen i in. 2017; GoalGAN). E11 (pchanie) przeniesione do Pracowni.

**Gracze:**
- **Bob** — mały mózg z etapu 3 (ten wariant, który na T0 naprawdę nauczył się gry; WARUNEK WSTĘPNY: najpierw naprawić niedouczenie M0–M3 na T0). Uczy się z partii na prawach, które daje Alicja.
- **Alicja** — generator praw w SZERSZYM języku niż gramatyka G (G + nowe prymitywy, np. symetria kolumn, relacja między sąsiednimi wierszami, liczenie po planszy). Nagroda Alicji: Bob odgaduje prawo, ale z wysiłkiem (liczba prób w zadanym paśmie, np. 8–30) albo postęp Boba na danym typie praw; 0 za prawo nieodgadnione (żeby nie wymyślała prawa niemożliwego) i 0 za zbyt łatwe. Sprawdzian „da się odgadnąć”: uczeń bayesowski znający język Alicji osiąga kryterium w budżecie.
- **Zakaz przecieku:** rodziny G⁺ i T4 użyte w teście NIE mogą należeć do języka Alicji (rotacja rodzin odkładanych jak w etapie 1; test nowości przez kompresję między regułami Alicji a regułami testowymi).

**Ramiona (ta sama liczba partii i ten sam czas obliczeń):** BOB_Z_ALICJA (badany); BOB_LOSOWE (prawa losowane z języka Alicji bez nauczyciela — bez_mechanizmu); BOB_PROGRAM (prosty program nauczania: rosnąca głębokość — klasyka); BOB_ALICJA_POMIESZANA (Alicja z przemieszaną nagrodą — kontrola_negatywna). Druga rodzina zadań: „Lampa przyczyn” z etapu 2.

**Miary:** wynik 0–1 i próby do kryterium osobno na T0, T1, T2, T3a, T3b, T4, G⁺; indeks pokrycia praw testowych przez to, co pokazała Alicja; rozkład trudności praw Alicji w czasie (czy rośnie); koszt (partie, godziny CPU). Ziarna: trening co najmniej 3 ziarna na ramię (koszt), ocena 12 ziaren sesji; zapisane jako ograniczenie, jeśli mniej niż 12 ziaren treningu.

**Przewidywania [WNIOSEK]:** BOB_Z_ALICJA > BOB_LOSOWE na T2–T4 (Alicja trafia w słabe miejsca); na G⁺ przewaga tylko wtedy, gdy język Alicji zawiera prymitywy, z których G⁺ da się złożyć — inaczej 0 (to rozróżnia „nie umie” od „nie ma z czego”); BOB_ALICJA_POMIESZANA ≈ BOB_LOSOWE.

**Później (osobno):** przeciwnik psujący świat w R4/R4b (szuka zmiany tarcia/kamery/napędu, przy której robot radzi sobie najgorzej) — trening odporności.
