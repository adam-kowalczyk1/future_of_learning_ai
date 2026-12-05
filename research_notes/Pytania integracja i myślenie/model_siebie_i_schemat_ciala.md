# Model samego siebie (self-model) i schemat ciała (body schema): co robot i zwierzę wie o własnym ciele i jak szybko dochodzi do siebie po uszkodzeniu — wątek B4 (stan na 2026-12-05)

Notatka robocza do kart tez T27 (najpierw swobodne poznanie ciała bez zadania → potem mniej prób po uszkodzeniu, zużyciu, z narzędziem, także dla nieprzewidzianych uszkodzeń i zadań), T28 (liczba prób = to, czego robot jeszcze nie wie, jeśli wiedza ogólna jest oddzielona od zadaniowej) i T29 (ten sam wynik 100% różnie się przenosi zależnie od drogi). Tylko literatura; nic nie uruchamiałem. Nie powtarzam Z7 (Cully i in. 2015) z `Tani trening robotów mapa i tezy/bio_zwierzeta_wrodzona_struktura.md` — tylko się do niego odwołuję.

**Oznaczenia głębokości czytania:** **[PT]** = pełny tekst czytany wybiórczo filtrem słów kluczowych (abstrakt + akapity z wynikami/ograniczeniami); **[A]** = tylko abstrakt; **[S]** = tylko fragment z wyszukiwarki lub wtórne streszczenie; **[W]** = liczba podana przez inną pracę (wtórnie), nie sprawdzona w oryginale; **[P]** = z pamięci, NIEZWERYFIKOWANE.

**Dostęp:** arXiv (HTML i PDF→`pdftotext`) i Europe PMC REST działały; strony Science / static.ias.edu / gwern.net / par.nsf.gov nie odpowiadały (pełny tekst Bongard 2006 i Kwiatkowski 2019 niedostępny — liczby z tych prac są wtórne).

---

## Źródła (karta skrócona; numeracja M1…)

**M1. Bongard J., Zykov V., Lipson H., „Resilient machines through continuous self-modeling”, 2006, Science 314(5802):1118–1121, DOI 10.1126/science.1133687, PMID 17110570.** URL: https://doi.org/10.1126/science.1133687 **[A — Europe PMC; liczby [W] z M2]**
- Abstrakt: czteronożny robot „pośrednio wnioskuje własną strukturę” z relacji akcja–czucie, potem używa modelu siebie do wygenerowania chodu; po usunięciu części nogi adaptuje modele siebie i generuje inne chody — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Resilient%20machines%20through%20continuous%20self-modeling%22&format=json&resultType=core).
- Wg opisu w M2 (wtórnie): cykl (1) wybór akcji, która maksymalizuje niezgodność przewidywań populacji konkurujących modeli; akcja wykonywana na robocie, orientację korpusu mierzy **zewnętrzna kamera**; (2) algorytm ewolucyjny dopasowuje populację modeli do wszystkich dotychczasowych pomiarów; pętla aż do **15 akcji**; (3) najlepszy model → ewolucja chodu **wewnątrz modelu** → najlepszy chód wykonany na robocie. Populację modeli inicjuje się modelem nieuszkodzonej morfologii — [M2, arXiv 1302.0386](https://arxiv.org/abs/1302.0386) **[W]**.
- Ograniczenia wg M2: „w wynikach Bongard i in. (2006) tylko połowa przebiegów dała poprawny model siebie”; ta sama grupa w symulacji potrzebowała **600–1500 testów**, by konsekwentnie zidentyfikować model (Bongard & Lipson 2005); pomiar zewnętrzny zamiast wewnętrznych czujników; akcje „nieukierunkowane na zadanie” — robot może tracić czas na części modelu nieistotne dla zadania; drogie obliczeniowo (pełna ewolucja chodu w symulacji); luka rzeczywistość–model — [M2](https://arxiv.org/abs/1302.0386) **[W]**.

**M2. Koos S., Cully A., Mouret J.-B., „Fast Damage Recovery in Robotics with the T-Resilience Algorithm”, 2013, Int. J. Robotics Research 32(14), arXiv 1302.0386.** URL: https://arxiv.org/abs/1302.0386 **[PT]**
- Idea: robot ma ręcznie zaprojektowany model siebie nieuszkodzonego i NIE aktualizuje go po uszkodzeniu; zamiast tego uczy się „przenośności” (transferability) — które zachowania działają tak samo w modelu i w rzeczywistości — i optymalizuje jednocześnie wynik w modelu i przenośność. Nie identyfikuje uszkodzenia („intuicja” uszkodzenia bez jawnej reprezentacji).
- Liczby: heksapod 18 DOF; usunięta noga, złamane nogi, awarie silników (przypadki A–F); **25 testów na robocie, ok. 19–20 min** na przebieg (1000 generacji × 100 osobników w symulacji); pomiar wyłącznie czujnikami pokładowymi (RGB-D + SLAM); 5 powtórzeń; łącznie ok. 4000 kontrolerów ocenionych na prawdziwym robocie w całym porównaniu.
- Porównanie: T-Resilience vs local search, policy gradient (Kohl & Stone) i proces modelowania siebie „inspirowany Bongardem”: mediana wyniku T-Resilience 2,0–2,9× lepsza od local search/policy search; **wariant modelowania siebie trwał ok. 250 min na przebieg**, a w tabeli ilorazów median wyników (T-Resilience / metoda) dla modelu-siebie: przypadek A — 6,3 przy równym czasie i 19,0 przy równej liczbie testów; B — „+++” przy równym czasie i 3,2 przy równej liczbie testów; C i D — „+++” w obu; mediana globalna „+++” (moja interpretacja „+++”: iloraz nieokreślony/bardzo duży, bo model-siebie dawał wynik bliski zeru lub ujemny; różnice median dla modelu-siebie +30 do +74 cm na korzyść T-Resilience); w przypadkach E i F model-siebie i policy search w ogóle nie były testowane, bo w próbach wstępnych nie były konkurencyjne.
- Ważny szczegół dla T29: inicjowanie algorytmów parametrami kontrolera sprzed uszkodzenia **nie pomagało** — uszkodzony robot potrzebował jakościowo innego chodu; po uszkodzeniu robot przechodził co najwyżej 35% dystansu nieuszkodzonego (0,26 m vs 0,78 m).
- Ograniczenia: zakłada, że uszkodzenie nie zmienia radykalnie ciała (model nieuszkodzonego nadal „w miarę trafny”); jedno zadanie (chód naprzód).

**M3. Kwiatkowski R., Lipson H., „Task-agnostic self-modeling machines”, 2019, Science Robotics 4(26):eaau9354, DOI 10.1126/scirobotics.aau9354, PMID 33137761.** URL: https://doi.org/10.1126/scirobotics.aau9354 **[A (jednozdaniowy) + S]**
- Abstrakt: robot zbudował model siebie bez wiedzy o fizyce i kształcie, użył go do zadań i do wykrycia własnego uszkodzenia — [Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22Task-agnostic%20self-modeling%20machines%22&format=json&resultType=core).
- Liczby wyłącznie z omówień prasowych **[S]**: ramię 4 DOF; najpierw ruchy losowe, ok. **1000 trajektorii po 100 punktów**; model siebie uczony głęboko; pick-and-place w pętli otwartej **44%** sukcesu, w pętli zamkniętej (z ponowną kalibracją do rzeczywistej pozycji) **100%**; uszkodzenie emulowane wydrukowaną zdeformowaną częścią — robot wykrył zmianę i przeuczył model — [Columbia Engineering, „A Step Closer to Self-Aware Machines”](https://www.engineering.columbia.edu/about/news/step-closer-self-aware-machines). Nie znalazłem liczby prób/danych potrzebnych po uszkodzeniu.

**M4. Chen B., Kwiatkowski R., Vondrick C., Lipson H., „Full-Body Visual Self-Modeling of Robot Morphologies”, 2022, Science Robotics 7(68):eabn1944, arXiv 2111.06389.** URL: https://arxiv.org/abs/2111.06389 **[PT]**
- Model: implicit neural representation — zapytanie „czy punkt (x,y,z) będzie zajęty przy kątach stawów q?”; uczony na **losowych ruchach bez zadania** (task-agnostic random motor movements); różniczkowalny → planowanie gradientowe.
- Dane: **7888 punktów danych na prawdziwym ramieniu** (każdy ok. **8 s** zbierania → ok. 17,5 h samego zbierania, moje przeliczenie) + 10 000 w PyBullet; 5 kamer głębi do chmury punktów; podział 90/5/5.
- Dokładność: „ok. 1% przestrzeni roboczej”; zadania nieuczone podczas eksploracji: dotknąć sfery dowolną częścią ciała / końcówką / z omijaniem przeszkody — **92 z 95** trajektorii bez kolizji (96,84%), 7,43 s na trajektorię; dotrenowanie tylko dwóch warstw MLP do przewidywania końcówki na bazie podsieci kinematycznej dało „prawie dziesięciokrotnie wyższą dokładność” niż model końcówki uczony od zera (wsparcie dla T28: oddzielona wiedza o ciele + mała część zadaniowa).
- Uszkodzenie: wykrycie przez porównanie bieżącego błędu przewidywania z błędem pierwotnym; identyfikacja przez rozwiązanie problemu odwrotnego, ale **tylko w obrębie dwóch z góry założonych klas** (zepsuty silnik, zmieniona topologia); odzysk: dalsze uczenie na nowych losowych ruchach — **50 przykładów** do zbieżności, 100 epok ≈ **8,13 min** GPU (RTX 2080Ti).
- Ograniczenia: tylko kinematyka i geometria (brak dynamiki, momentów, luzu); 5 skalibrowanych kamer głębi; uszkodzenia spoza dwóch klas nie testowane.

**M5. Hu Y., Lin J., Lipson H., „Teaching Robots to Build Simulations of Themselves”, Nature Machine Intelligence 2025 (DOI 10.1038/s42256-025-01006-w), arXiv 2311.12151 (Research Square 10.21203/rs.3.rs-3909574/v1).** URL: https://arxiv.org/abs/2311.12151 **[PT — PDF preprintu, wybiórczo]**
- Free Form Kinematic Self-Model (FFKSM), uczony NeRF-podobnie z **jednej kamery RGB** (obrazy 100×100, segmentacja kolorem), bez priorów kinematycznych; motor babbling po siatce akcji co 9°.
- Dane: **12 000 punktów** (10 000 trening+walidacja 8:2, 2000 test) na ramieniu 4 DOF; model 333 KB (vs 1,1 MB w M4).
- Uszkodzenie: wydrukowany wygięty człon; rozjazd obrazu przewidywanego i rzeczywistego = detekcja; odzysk przez dotrenowanie na danych po uszkodzeniu (wykres dla czterech ilości danych — konkretnych liczb nie wyłuskałem).
- Ograniczenia (autorzy): ocena ilościowa tylko w 2D (MSE w pikselach²), brak pomiaru 3D; tylko kinematyka.

**M6. Chatzilygeroudis K., Vassiliades V., Mouret J.-B., „Reset-free Trial-and-Error Learning for Robot Damage Recovery” (RTE), 2018, Robotics and Autonomous Systems, arXiv 1610.04213.** URL: https://arxiv.org/abs/1610.04213 **[PT]**
- Metoda: (1) repertuar akcji z MAP-Elites w symulacji **nieuszkodzonego** robota (dla robota kołowego: 100 000 ewaluacji → 331 akcji); (2) proces gaussowski (GP) uczy się poprawek przewidywanego skutku każdej akcji na uszkodzonym robocie; (3) MCTS planuje kolejną akcję z uwzględnieniem niepewności; bez resetów, robot dalej wykonuje zadanie (sekwencja celów w arenie z przeszkodami).
- Symulacja heksapoda: 3 uszkodzenia (skrócona środkowa noga, skrócona tylna, skrócona tylna + usunięta środkowa), 2 środowiska (płaskie, nierówne), 50 powtórzeń; RTE istotnie lepszy od samego planowania; **repertuar uczony na płaskim terenie działał też na nierównym** — autorzy: „zdolność kompensowania nieprzewidzianych sytuacji (uszkodzenie i niemodelowany teren)”; GP-TEXPLORE (model-based RL bez repertuaru) nie rozwiązał zadania.
- Prawdziwy heksapod: **jedno** uszkodzenie (usunięta prawa środkowa noga), 2 środowiska, 5 powtórzeń; zewnętrzny motion capture (Optitrack); epizody (akcje 3 s) na cel: RTE **13,0 [12; 14]** vs MCTS bez uczenia 28,0 [24; 31] (środowisko 1) i **18,0 [14; 19]** vs 25,0 [24; 43] (środowisko 2); 1,39–2,33× mniej epizodów.
- Przytacza IT&E (Z7): heksapod 18 DOF „uczy się chodzić po kilku uszkodzeniach w kilkanaście epizodów i dwie minuty interakcji+obliczeń”.
- Ograniczenia: koszt repertuaru w symulacji (100 tys. ewaluacji dla prostego robota; dla heksapoda nie wyłuskałem); jedno uszkodzenie na prawdziwym robocie; zewnętrzne śledzenie.

**M7. Kaushik R., Desreumaux P., Mouret J.-B., „Adaptive Prior Selection for Repertoire-based Online Adaptation in Robotics” (APROL), 2020, Frontiers in Robotics and AI 6:151, arXiv 1907.07029.** URL: https://arxiv.org/abs/1907.07029 **[A]**
- Zamiast jednego repertuaru — wiele repertuarów dla wielu przewidzianych sytuacji (brak nogi, różne podłoża…), algorytm wybiera najbardziej użyteczny prior online i planuje; symulacja: pchanie nieznanych przedmiotów ramieniem + heksapod z uszkodzeniem; „mniej czasu interakcji niż RTE”; demonstracja na prawdziwym uszkodzonym heksapodzie (bez liczb w abstrakcie).
- Uwaga dla T27: koszt z góry rośnie liczbowo z liczbą przewidzianych sytuacji — to dokładne przeciwieństwo „eksploracji bez zadania”: przewidywanie uszkodzeń jest wpisane w prior.

**M8. Nagabandi A., Clavera I., Liu S., Fearing R., Abbeel P., Levine S., Finn C., „Learning to Adapt in Dynamic, Real-World Environments Through Meta-Reinforcement Learning” (GrBAL/ReBAL), ICLR 2019, arXiv 1803.11347.** URL: https://arxiv.org/abs/1803.11347 **[PT]**
- Meta-uczony model dynamiki (MAML/rekurencyjny), aktualizowany co krok na podstawie ostatnich M kroków; MPC na modelu. Każdy krok czasu traktowany jako potencjalnie nowe „zadanie”.
- Koszt z góry (symulacja): meta-trening odpowiada **1,5–3 h** doświadczenia; model-free (TRPO, MAML-RL) trenowane do zbieżności ≈ **2 dni** — „1000× mniej danych” przy wyniku równym lub lepszym (poza ant crippled, gdzie suboptymalny).
- Ant crippled leg: w meta-treningu losowo okaleczana noga, test na nodze „spoza rozkładu treningowego”.
- Prawdziwy millirobot (VelociRoACH): meta-trening na **ok. 30 min danych z każdego z 3 podłoży** (dywan, styrodur, sztuczna trawa) zebranych **polityką losową** (+ polityka bezpieczeństwa) — czyli model ciała uczony bez zadania; test: brak nogi, nowe podłoża i nachylenia, błędna kalibracja pozy, ciągnięcie ładunku — sytuacje, które „(1) wymagają adaptacji online i/lub (2) nie były widziane w treningu”; na podłożach treningowych GrBAL ≈ zwykły model (koszt śledzenia toru np. dywan/prosto 3,26 vs 3,26), przewaga dopiero poza rozkładem (liczby dla brakującej nogi tylko na wykresie, nie wyłuskałem).
- Dodatek B (ramię 7 DOF, symulacja): „widzieć więcej w treningu pomaga” — model uczony bez zaburzeń siłowych radził sobie najgorzej, z najszerszym zakresem najlepiej; przypadek „poza rozkładem” wypadał porównywalnie dla średnich zakresów.
- Dla T27: to najbliższy znany precedens „model dynamiki z losowej eksploracji → adaptacja do nieprzewidzianego uszkodzenia (brak nogi) w czasie rzeczywistym”; ale miarą jest koszt śledzenia toru, nie liczba prób do 80% wyniku, i adaptacja jest ciągła (kroki, nie epizody).

**M9. Kumar A., Fu Z., Pathak D., Malik J., „RMA: Rapid Motor Adaptation for Legged Robots”, RSS 2021, arXiv 2107.04034.** URL: https://arxiv.org/abs/2107.04034 **[PT]**
- Polityka bazowa + moduł adaptacji, który z historii stanów i akcji szacuje wektor „extrinsics” (masa, tarcie, siła silników, teren…), 10 Hz; adaptacja „w ułamkach sekundy”, **zero prób na prawdziwym robocie** (brak dostrajania w realu).
- Koszt z góry: **~24 h na zwykłym komputerze z 1 GPU, 1,2 mld kroków symulacji** + 3 h na moduł adaptacji; randomizacja masy, tarcia, siły silników z kursem trudności.
- Wyniki (A1): piasek, błoto, trawa, kamienie bez porażki; schodzenie po schodach 70%, kupa cementu/kamyków 80%; zejście ze stopnia 15 cm 80%; „nigdy nie widział niestabilnego podłoża ani schodów w treningu”.
- Ograniczenia: działa tylko dla zmian, które da się wyrazić w przestrzeni randomizowanych parametrów (to jest „przewidywanie uszkodzeń” przez projektanta symulacji); ślepy robot, upadki na schodach.

**M10. Allard M., Smith S. C., Chatzilygeroudis K., Lim B., Cully A., „Online Damage Recovery for Physical Robots with Hierarchical Quality-Diversity” (HTE/HBR), 2022/2023, ACM TELO, arXiv 2210.09918.** URL: https://arxiv.org/abs/2210.09918 **[A]**
- Hierarchiczny repertuar (prymitywy → umiejętności złożone); heksapod, labirynt: w najtrudniejszych scenariuszach **20% mniej akcji w symulacji i 43% mniej na prawdziwym robocie** niż najlepsze linie bazowe, **78% mniej całkowitych porażek**.

**M11. Kaushik R., Anne T., Mouret J.-B., „Fast Online Adaptation in Robotics through Meta-Learning Embeddings of Simulated Priors” (FAMLE), IROS 2020, arXiv 2003.04663.** URL: https://arxiv.org/abs/2003.04663 **[A]**
- Wynik negatywny dla meta-uczenia jednego punktu startowego: gdy sytuacje treningowe (od awarii silnika po kamienisty teren) mają bardzo różną dynamikę, **pojedyncza inicjalizacja MAML nadal wymaga dużo obserwacji** z prawdziwego systemu; FAMLE meta-uczy kilku punktów startowych + osadzeń i wybiera właściwy — „nowe uszkodzenia w istotnie mniej krokach” niż MBRL, MBRL+MAML i PPO (symulacja i prawdziwe roboty; liczb w abstrakcie brak).

### Neuronauka i psychologia schematu ciała

**N1. Iriki A., Tanaka M., Iwamura Y., „Coding of modified body schema during tool use by macaque postcentral neurones”, 1996, NeuroReport 7(14):2325–2330, DOI 10.1097/00001756-199610020-00010.** URL: https://doi.org/10.1097/00001756-199610020-00010 **[A]** (cytowań w Europe PMC: 673)
- Makaki uczone przyciągać odległe przedmioty grabkami; w tylnej części zakrętu zaśrodkowego „duża liczba” neuronów dwumodalnych (dotyk ręki + wzrok); **podczas używania narzędzia** ich wzrokowe pola recepcyjne rozszerzały się na całą długość grabek lub na poszerzoną dostępną przestrzeń. Autorzy ostrożnie: „mogą reprezentować” neuronalny korelat zmodyfikowanego schematu ręki. W abstrakcie brak liczby neuronów, liczby zwierząt i czasu narastania/zanikania efektu (wg wtórnych opisów [P]: rozszerzenie po kilku minutach aktywnego używania, zanik po ok. 3 min biernego trzymania — NIEZWERYFIKOWANE). Ważne: małpy trenowano tygodniami, zanim w ogóle używały grabek [P].

**N2. Holmes N. P., „Does tool use extend peripersonal space? A review and re-analysis”, 2012, Experimental Brain Research 218:273–282, DOI 10.1007/s00221-012-3042-7.** URL: https://doi.org/10.1007/s00221-012-3042-7 **[A]**
- Ponowna analiza 6 opublikowanych + 1 nieopublikowanego eksperymentu z crossmodal congruency task: potwierdza, że używanie narzędzia **nie przedłuża dosłownie** przestrzeni okołociała (raczej przesuwa uwagę na koniec narzędzia); efekty małe, moc statystyczna niska; autor kwestionuje, czy to zadanie w ogóle nadaje się do testu hipotezy.

**N3. Cardinali L., Frassinetti F., Brozzoli C., Urquizar C., Roy A. C., Farnè A., „Tool-use induces morphological updating of the body schema”, 2009, Current Biology 19(12):R478–R479, DOI 10.1016/j.cub.2009.05.009.** **[tytuł i metadane z Europe PMC; treść P]**
- Z pamięci (NIEZWERYFIKOWANE): po ok. kilkunastu minutach używania mechanicznego chwytaka ok. 40 cm kinematyka późniejszego chwytania gołą ręką zmienia się tak, jakby ramię było dłuższe (dłuższy czas i niższe szczyty prędkości transportu), a odległości między dotknięciami na ramieniu oceniane są jako większe. To jest pomiar „schematu ciała” przez skutek w kinematyce, a nie przez raport — bliższy temu, co robot może zmierzyć.

**N4. Blakemore S.-J., Wolpert D. M., Frith C. D., „Central cancellation of self-produced tickle sensation”, 1998, Nature Neuroscience 1:635–640, DOI 10.1038/2870.** **[A]**
- Bodziec dotykowy wytworzony samemu jest odczuwany jako mniej łaskoczący; fMRI: więcej aktywności w korze somatosensorycznej przy bodźcu zewnętrznym; móżdżek mniej aktywny, gdy ruch wytwarza przewidywalny dotyk → interpretacja: móżdżek przewiduje sensoryczne skutki ruchu i ten sygnał wygasza odpowiedź na bodziec własny (model porównawczy / forward model + efference copy).

**N5. Zaadnoordijk L., Besold T. R., Hunnius S., „A match does not make a sense: on the sufficiency of the comparator model for explaining the sense of agency”, 2019, Neuroscience of Consciousness niz006, PMC6511607.** URL: https://doi.org/10.1093/nc/niz006 **[A]**
- Teza: samo **dopasowanie** przewidywania i obserwacji (jak testuje się je w praktyce eksperymentalnej) daje tylko kategoryzację „równe / nierówne”, nie reprezentację „to ja byłem przyczyną”; przenoszenie modelu porównawczego z dorosłych na niemowlęta i roboty ma „unieważniający błąd teoretyczny”. Bezpośrednio dotyczy robotów, które „wykrywają siebie” po zgodności przewidywania.

**N6. Zaadnoordijk L., Otworowska M., Kwisthout J., Hunnius S., „Can infants' sense of agency be found in their behavior? Insights from babybot simulations of the mobile-paradigm”, 2018, Cognition 181:58–64, DOI 10.1016/j.cognition.2018.07.006.** **[A]**
- Paradygmat mobilu (wstążka od kończyny niemowlęcia porusza zawieszką; Rovee-Collier i in., >50 lat): wzrost częstości ruchu „nagradzanej” kończyny interpretowano jako poczucie sprawstwa. Symulowany „babybot” **bez żadnej reprezentacji przyczyna–skutek** odtwarza ten wzrost częstości specyficzny dla kończyny → samo zachowanie nie dowodzi modelu siebie. Wynik negatywny metodologiczny ważny dla każdej robotycznej „samorozpoznawalności przez kontyngencję”.

**N7. Zaadnoordijk L., Meyer M., Zaharieva M., Kemalasari F., van Pelt S., Hunnius S., „From movement to action: An EEG study into the emerging sense of agency in early infancy”, 2020, Developmental Cognitive Neuroscience 42:100760, PMC7013163.** **[A]**
- Niemowlęta 3–4,5 mies. eksplorują zależność ruch → efekt audiowizualny, potem zależność się urywa; tylko **część** grupy wykazała mismatch negativity w EEG i to ta podgrupa miała silniejszy, specyficzny dla kończyny „extinction burst” — czyli przewidywanie skutku własnego ruchu (model przyczynowy) jest wykrywalne, ale nie u wszystkich niemowląt w tym wieku.

**N8. Sen U., Gredebäck G., „Making the World Behave: A New Embodied Account on Mobile Paradigm”, 2021, Frontiers in Systems Neuroscience 15:643526, PMC7956955.** **[A]**
- Przegląd: niemowlęta <6 mies. pamiętają środowisko uczenia tygodniami, gdy okresowo przypomniane; integrują informację rozłożoną w czasie tylko w oknie kilku dni (szerokość okna zależy od wieku); krytyka: literatura zaniedbywała ucieleśnienie (ruch traktowano jak zastępnik odpowiedzi werbalnej).

**N9. Lush P., Botan V., Scott R. B., Seth A. K., Ward J., Dienes Z., „Trait phenomenological control predicts experience of mirror synaesthesia and the rubber hand illusion”, 2020, Nature Communications 11:4853, PMC7519080.** **[A]**
- Próby 156, 404 i 353 osób: istotne związki między hipnotyzowalnością (SWASH) a miarami złudzenia gumowej ręki (RHI) i synestezji lustrzanej, porównywalne do związków z pojedynczymi pozycjami skali hipnozy; wniosek: kontrola fenomenologii pod oczekiwania z wymagań zadania może tłumaczyć zmiany doświadczenia w eksperymentach.

**N10. Slater M., Ehrsson H. H., „Multisensory Integration Dominates Hypnotisability and Expectations in the Rubber Hand Illusion”, 2022, Frontiers in Human Neuroscience 16:834492, PMC9244625.** **[A]**
- Re-analiza danych N9 (353 os.): na **każdym** poziomie SWASH stymulacja synchroniczna daje silniejsze złudzenie i większy dryf proprioceptywny niż asynchroniczna; hipnotyzowalność „umiarkowanie” podnosi raporty, ale różnica synchr.–asynchr. jest zawsze obecna.

**N11. Lush P., Dienes Z., „Mesmer’s error: Beliefs reverse the rubber hand illusion (a Registered Report)”, 2026, preprint PsyArXiv DOI 10.31234/osf.io/harqd_v9.** **[A]**
- 25 osób z najwyższych 15% kontroli fenomenologicznej; klasyczny efekt (synchr. > asynchr.) zreplikowany; po sugestii wyobrażeniowej odwracającej efekt — **odwrócone** zarówno raporty własności ręki, jak i **dryf proprioceptywny** (miara uchodząca za „obiektywną”); autorzy: synchronia wielozmysłowa nie jest konieczna do klasycznych efektów, „falsyfikuje” teorię integracji wielozmysłowej. Ograniczenie: tylko osoby wysoce sugestywne (top 15%), N = 25, preprint — nie mówi, co dzieje się u typowej osoby.

**N12. Schone H. R., Maimon-Mor R. O., Kollamkulam M., Szymanska M. A., Gerrand C., Woollard A., …, Makin T. R. (i in.), „Stable cortical body maps before and after arm amputation”, 2025, Nature Neuroscience, DOI 10.1038/s41593-025-02037-7, PMC12477700 (preprint bioRxiv 2023).** **[A]** (cytowań: 40)
- Podłużne fMRI **3 dorosłych** przed i do 5 lat po amputacji ręki: reprezentacje ręki (ruch fantomowy po amputacji) i ust w pierwotnej korze czuciowo-ruchowej **stabilne**; „amputacja nie wywołuje reorganizacji korowej na dużą skalę”; preprint pisał wprost, że to „obala dekady badań zwierzęcych i ludzkich”. Ograniczenie: N = 3.
- Dla T27: mapa ciała w korze NIE jest szybko przebudowywana po utracie kończyny — mózg trzyma stary model (fantom), a adaptacja zachowania dzieje się gdzie indziej/inaczej. Analogia: robot może zachować model nieuszkodzonego ciała i uczyć się poprawki (jak M2 T-Resilience, M6 RTE), zamiast przebudowywać model.

**N13. Kohda M., Hotta T., Takeyama T., Awata S., Tanaka H., Asai J., Jordan A. L., „If a fish can pass the mark test, what are the implications for consciousness and self-awareness testing in animals?”, 2019, PLoS Biology 17(2):e3000021, PMC6366756.** **[A]**
- Wargacz czyściciel (Labroides dimidiatus) przechodzi fazy testu lustra: reakcje społeczne, powtarzane nietypowe zachowania przed lustrem (testowanie kontyngencji), obserwacja odbicia; z kolorowym znakiem próbuje go zetrzeć, ocierając ciało w obecności lustra. Spór: albo ryba ma samorozpoznanie, albo test lustra nie mierzy samoświadomości. Dla robotyki: „przejście testu lustra” może wynikać z wykrycia kontyngencji ruch–obraz bez bogatego modelu siebie (por. N6).

### Robotyczne wdrożenia schematu ciała, samorozpoznania i złudzeń

**R1. Hinz N.-A., Lanillos P., Mueller H., Cheng G., „Drifting perceptual patterns suggest prediction errors fusion rather than hypothesis selection: replicating the rubber-hand illusion on a robot”, ICDL-EpiRob 2018, arXiv 1806.06809.** URL: https://arxiv.org/abs/1806.06809 **[A]**
- Ramię robota z percepcją predictive processing; porównanie dryfu estymacji końcówki robota z dryfem ręki u ludzi w RHI: „podobne wzorce dryfu”; interpretacja: dryf to fuzja błędów predykcji, nie wybór hipotezy. Liczby uczestników/odległości tylko w pełnym tekście (nie czytałem).
- Uwaga krytyczna (moja): odtworzenie „dryfu” przez model, który z konstrukcji uśrednia źródła, nie rozstrzyga sporu N9–N11 — model robota nie ma sugestii ani oczekiwań, więc pokazuje tylko, że fuzja WYSTARCZA, nie że jest przyczyną u ludzi.

**R2. Lanillos P., Cheng G., „Adaptive robot body learning and estimation through predictive coding”, IROS 2018, arXiv 1805.03104.** URL: https://arxiv.org/abs/1805.03104 **[A]**
- Body learning = model forward (sensory | zmienne ciała) przez regresję GP; estymacja ciała = minimalizacja energii swobodnej z błędów predykcji wzroku, dotyku i propriocepcji; test na prawdziwym ramieniu wielosensorowym; system „dostosowuje się do najbardziej prawdopodobnego rozwiązania” przy silnych zaburzeniach. Brak liczb w abstrakcie.

**R3. Lanillos P., Pages J., Cheng G., „Robot self/other distinction: active inference meets neural networks learning in a mirror”, ECAI 2020, arXiv 2004.05473.** URL: https://arxiv.org/abs/2004.05473 **[A]**
- Humanoid (niezależny od wyglądu — „non-appearance”) rozpoznaje siebie w lustrze pytając „czy to ja generuję te wrażenia?”: sieci uczą relacji akcja → efekt wzrokowy i czuciowy; błąd predykcji akumuluje dowód „to moje ciało”; działa w różnych perspektywach, odróżnia robota od innego robota i od człowieka. To jest robotyczna wersja kontyngencji Watsona (i podlega krytyce N5/N6: zgodność predykcji ≠ model sprawstwa).

### Eksploracja bez zadania, modele świata i niepewność

**E1. Laskin M., Yarats D., Liu H., Lee K., Zhan A., Lu K., Cang C., Pinto L., Abbeel P., „URLB: Unsupervised Reinforcement Learning Benchmark”, NeurIPS 2021 Datasets & Benchmarks, arXiv 2110.15191.** URL: https://arxiv.org/abs/2110.15191 **[PT]**
- Protokół: pre-training bez nagrody (checkpointy 100k, 500k, 1M, 2M kroków) → fine-tuning **100k kroków** z nagrodą; 12 zadań w 3 domenach (Walker, Quadruped, Jaco Arm 6 DOF); 8 metod (knowledge-based: ICM, Disagreement, RND; data-based: APT, ProtoRL; competence-based: DIAYN, SMM, APS).
- Wyniki: „baseline’y robią postęp, ale **nie rozwiązują** URLB”; z pikseli większość metod traci **20–50%** względem stanów (najbardziej Quadruped i Jaco); metody competence-based (odkrywanie umiejętności, np. DIAYN) **gorsze** od knowledge-/data-based; **„dłuższy pre-training nie zawsze pomaga”** — w kilku przypadkach wynik po fine-tuningu spada z długością eksploracji.
- Dla T27/T28: to bezpośredni wynik negatywny do prostej wersji „więcej swobodnej eksploracji → szybsze zadania”.

**E2. Rajeswar S., Mazzaglia P., Verbelen T., Piché A., Dhoedt B., Courville A., Lacoste A., „Mastering the Unsupervised Reinforcement Learning Benchmark from Pixels”, ICML 2023 (oral), arXiv 2209.12016.** URL: https://arxiv.org/abs/2209.12016 **[A]**
- Model-based pre-training bez nagrody (model świata typu Dreamer) + fine-tuning świadomy zadania + planer hybrydowy Dyna-MPC: **93,59%** znormalizowanego wyniku na URLB, „z ogromną przewagą” nad baseline’ami; odporność na zaburzenia w Real-World RL benchmark (symulacja).
- Wniosek dla T28: przewaga pojawia się, gdy wiedza bez zadania jest przechowywana jako **model** (dynamiki), a nie jako polityka — zgodne z rozdzieleniem „wiedza ogólna / część zadaniowa”.

**E3. Sekar R., Rybkin O., Daniilidis K., Abbeel P., Hafner D., Pathak D., „Planning to Explore via Self-Supervised World Models” (Plan2Explore), ICML 2020, arXiv 2005.05960.** URL: https://arxiv.org/abs/2005.05960 **[A]**
- Eksploracja planowana pod **oczekiwaną przyszłą** nowość (niezgodność zespołu modeli), nie retrospektywną; potem adaptacja do wielu zadań nieznanych w czasie eksploracji „zero- lub few-shot”; z obrazów (DM Control) — „prawie dorównuje wyroczni z dostępem do nagród”. Tylko symulacja.

**E4. Shyam P., Jaśkowski W., Gomez F., „Model-Based Active Exploration” (MAX), ICML 2019, arXiv 1810.12162.** URL: https://arxiv.org/abs/1810.12162 **[A]**
- Zespół modeli forward; nowość = niezgodność przyszłości przewidywanych przez członków zespołu (ujęcie bayesowskie); w środowiskach dyskretnych „co najmniej rząd wielkości” wydajniej niż silne baseline’y; w ciągłych buduje **modele niezależne od zadania** do dowolnego zadania później. To współczesny odpowiednik wyboru akcji z M1 (niezgodność konkurujących modeli siebie).

**E5. Chua K., Calandra R., McAllister R., Levine S., „Deep Reinforcement Learning in a Handful of Trials using Probabilistic Dynamics Models” (PETS), NeurIPS 2018, arXiv 1805.12114.** URL: https://arxiv.org/abs/1805.12114 **[A]**
- Probabilistyczne zespoły (aleatoryczna + epistemiczna niepewność) + trajectory sampling; asymptotycznie jak model-free przy **8× mniej próbek niż SAC i 125× mniej niż PPO** (half-cheetah). Niepewność epistemiczna jako sygnał „tu model siebie nie wie” — podstawa do wyboru ruchów-pytań.

**E6. Wu P., Escontrela A., Hafner D., Goldberg K., Abbeel P., „DayDreamer: World Models for Physical Robot Learning”, CoRL 2022, arXiv 2206.14176.** URL: https://arxiv.org/abs/2206.14176 **[A]**
- Dreamer bezpośrednio na 4 prawdziwych robotach, bez symulatora: czworonóg uczy się przewrócić z pleców, wstać i iść **od zera w 1 h** bez resetów; po pchnięciach **adaptuje się w ok. 10 min**. Model świata uczony razem z zadaniem (nie bez zadania), ale pokazuje skalę czasu dla adaptacji modelu na prawdziwym sprzęcie.

### Uzupełnienia: nowsze modele siebie, diagnoza uszkodzeń, narzędzie w modelu ciała, wykrywanie „to nie jest moje ciało”

**M12. Hu Y., Chen B., Lipson H., „Egocentric Visual Self-Modeling for Autonomous Robot Dynamics Prediction and Adaptation”, arXiv 2207.03386 (v3 03.2024), wersja czasopismowa npj Robotics 2025 (DOI 10.1038/s44182-025-00031-6 wg wyszukiwarki [S]).** URL: https://arxiv.org/abs/2207.03386 **[PT — HTML v3, wybiórczo]**
- Model **dynamiki** (nie tylko kinematyki) niezależny od zadania, z jednej kamery pierwszoosobowej + komend silników, bez wiedzy o morfologii; czworonóg 12 DoF; pre-training w symulacji z domain randomization → zero-shot sim-to-real; enkoder wzrokowy przenoszony na 3 inne roboty (symulacja) z mniejszą ilością danych.
- Uszkodzenie: moduł nogi ze złamanym członem końcowym; detekcja z rozjazdu przewidywań; **ponowne uczenie modelu siebie: ok. 30 min motor babbling w realu = 7000 kroków danych** (etykiety z odometrii wizyjnej); testy po 10 epizodów × 56 kroków na zadanie.
- Dla T27: koszt odzysku po uszkodzeniu (30 min babblingu) jest rzędu „godziny”, nie „kilku prób” — model siebie trzeba przeuczyć, nie tylko wybrać hipotezę.

**M13. „Robust Embodied Self-Identification of Morphology in Damaged Multi-Legged Robots”, arXiv 2506.19984 (2025).** URL: https://arxiv.org/abs/2506.19984 **[PT — wybiórczo; autorów nie zanotowałem]**
- Tylko **tani IMU**; uszkodzenie wykrywane, gdy fluktuacja orientacji korpusu względem modelu przekracza 5° przez 2 s (okno co 0,1 s); identyfikacja przez algorytm genetyczny nad wariantami morfologii w szybkim symulatorze, przy chodzie **nominalnym** (celowo bez losowego pobudzania, by nie pogłębiać uszkodzeń — przeciwieństwo ruchów-pytań z M1).
- Heksapod 24 DoF: identyfikacja uszkodzonych nóg **< 10 min**, średnio ok. 10 min, **trafność 89%**; lepiej dla uszkodzeń dwóch nóg niż jednej; liczby brakujących członów często błędne, bo w eksperymencie człony blokowano pod kątem zamiast odcinać (niezgodność rodziny hipotez z rzeczywistym uszkodzeniem).

**M14. Song X., Yang Y., Choromanski K., Caluwaerts K., Gao W., Finn C., Tan J., „Rapidly Adaptable Legged Robots via Evolutionary Meta-Learning”, IROS 2020, arXiv 2003.01239.** URL: https://arxiv.org/abs/2003.01239 **[A]**
- Meta-uczenie ES + Batch Hill-Climbing (odporne na szum); czworonóg adaptuje politykę do zmian dynamiki na podstawie **< 3 min prawdziwych danych**; lepsze od metod gradientowych (MAML) przy dużym szumie.

**R4. Stoytchev A., „Self-detection in robots: a method based on detecting temporal contingencies”, 2011, Robotica 29(1):1–21, DOI 10.1017/S0263574710000755; oraz Stoytchev, EpiRob 2007 (wideo-sterowanie i rozszerzanie schematu ciała).** **[S]**
- Robot z motor babbling uczy się własnego **opóźnienia eferentno-aferentnego**, a potem oznacza bodźce wzrokowe jako „ja/nie-ja” wg tego opóźnienia; eksperymenty aż do rozpoznania siebie na monitorze TV; rozróżnienie self-detection (kontyngencja czasowa) vs self-recognition (późniejsze). W 2007: kontyngencja komenda → obraz na ekranie użyta do rozszerzenia schematu ciała (por. N1) — [Robotica](https://doi.org/10.1017/S0263574710000755).
- Dla SO-101: opóźnienie magistrali serw jest dokładnie tą wielkością — robot może je zmierzyć i użyć do samo-detekcji; ale zmienne opóźnienie magistrali może psuć kryterium (luka).

**R5. Sturm J., Plagemann C., Burgard W., „Body schema learning for robotic manipulators from visual self-perception”, 2009, J. Physiology–Paris 103:220–231; Hersch M., Sauser E., Billard A., „Online learning of the body schema”, 2008, Int. J. Humanoid Robotics 5(2); Hart J., Scassellati B., Humanoids 2011.** **[S — tylko omówienie wyszukiwarki]**
- Sturm i in.: sieć bayesowska kinematyki uczona z samoobserwacji wzrokowej; **lokalizuje niezgodność w funkcji kinematycznej i przeucza tylko dotknięte części** (np. przy wymianie narzędzia) — [TUM PDF](https://cvai.cit.tum.de/_media/spezial/bib/sturm09jp.pdf).
- Hersch i in.: schemat ciała jako hierarchia transformacji układów odniesienia adaptowana online; humanoid 24 DOF w symulacji + prawdziwy humanoid adaptujący się do **narzędzia** — [EPFL](https://infoscience.epfl.ch/record/117918/files/IJHR_0502_P161.pdf?version=1); Hart & Scassellati: adaptacja do narzędzia po **52 próbkach** (liczba wyłącznie z omówienia wyszukiwarki, NIEZWERYFIKOWANA) — [Yale PDF](https://scazlab.yale.edu/sites/default/files/files/hart-humanoids-11.pdf).

**R6. Martinez-Cantin R., Lopes M., Montesano L., „Body Schema Acquisition through Active Learning”, ICRA 2010, arXiv 2402.06067.** URL: https://arxiv.org/abs/2402.06067 **[A]**
- Kinematyka szeregowego robota estymowana RLS online; **aktywny wybór konfiguracji** wg niepewności a posteriori estymatora minimalizuje ilość danych; test w symulacji i na prawdziwym humanoidzie (liczb w abstrakcie brak). Bezpośredni precedens „ruchów-pytań” dla ramienia.

**R7. Kawaharazuka K., Okada K., Inaba M., „GeMuCo: Generalized Multisensory Correlational Model for Body Schema Learning”, IEEE Robotics & Automation Magazine (przyjęte), arXiv 2409.06427.** URL: https://arxiv.org/abs/2409.06427 **[A]**
- Robot sam uczy się schematu ciała jako korelacji czujniki–aktuatory (łącznie ze strukturą wejść/wyjść sieci), aktualizuje go online (parametric bias), używa do estymacji stanu, sterowania, wykrywania anomalii i symulacji; demonstracje m.in. **używanie narzędzia przy zmianach chwytu** na prawdziwym robocie.

**U1. Munn H., Tidd B., Bohm P., Gallagher M., Howard D., „RAPT: Model-Predictive Out-of-Distribution Detection and Failure Diagnosis for Sim-to-Real Humanoid Deployment”, arXiv 2602.01515 (2026).** URL: https://arxiv.org/abs/2602.01515 **[A]**
- Lekki rekurencyjny model probabilistyczny „nominalnego wykonania” uczony w symulacji, 50 Hz, skalibrowane odchylenia per wymiar (kiedy i gdzie wykonanie odchodzi od normy); symulacja: +37% TPR przy 0,5% FPR na epizod względem najlepszego baseline’u; **sprzęt: 89% TPR w 78 próbach**, mniej fałszywych alarmów; diagnoza przyczyny (z LLM) 75%. Omówienie wyszukiwarki [S]: autorzy zauważają, że niezgodność zespołów jest czuła głównie na nieznane stany i może przegapić zmianę środowiska, gdy polityka jest „pewnie błędna”; inne prace (SODA-MPC) — że miary niezgodności zespołu nie są skalibrowane statystycznie.

**N14. Vallar G., „Body schema and body image as internal representations of the body, and their disorders. An historical review”, 2025, Journal of Neuropsychology, PMC11923729.** **[A]**
- Head & Holmes (1911, Brain 34:102): dwa schematy — **nieświadomy, plastyczny schemat posturalny** (postawa, równowaga, położenie części ciała) i świadomy schemat powierzchniowy (lokalizacja bodźców); Bonnier 1905, Pick 1922, Schilder 1935 (body image jako konstrukt wieloaspektowy). Terminologia była niespójna od początku. Rozróżnienie Gallaghera (body schema = system zdolności sensomotorycznych działających bez świadomości; body image = percepcje, postawy i przekonania o własnym ciele) — **[P]**, nie sprawdzałem źródła.

**N15. Flor H., Elbert T., Knecht S., Wienbruch C., Pantev C., Birbaumer N., Larbig W., Taub E., „Phantom-limb pain as a perceptual correlate of cortical reorganization following arm amputation”, 1995, Nature 375:482–484.** **[A]**
- MEG: „bardzo silny” związek **r = 0,93** między stopniem reorganizacji korowej a nasileniem bólu fantomowego (ale nie niebolesnych zjawisk fantomowych); liczba badanych nie w ściętym abstrakcie ([P]: 13 osób).

**N16. Makin T. R., Scholz J., Filippini N., Henderson Slater D., Tracey I., Johansen-Berg H., „Phantom pain is associated with preserved structure and function in the former hand area”, 2013, Nature Communications 4:1570, PMC3615341.** **[A]**
- Odwrotnie niż model „maladaptacyjnej reorganizacji” (N15): przewlekły ból fantomowy wiąże się z **zachowaną** strukturą i organizacją dawnej okolicy ręki oraz z osłabioną łącznością międzyregionalną. Uzupełnienie N12 (pełny tekst Europe PMC, wybiórczo **[PT]**): pomiary przed amputacją (2×) i po: 3 mies., 6 mies., 1,5/5 lat; dekoder SVM wyuczony na palcach przed amputacją dekoduje ruchy palców **fantomowych** po amputacji powyżej szansy; autorzy przyznają, że remapping obserwowano u **dzieci**.

---

## Tabela: metoda → koszt z góry → prawdziwe próby po uszkodzeniu → nieprzewidziane uszkodzenia/zadania → tani sprzęt

| Metoda (źródło) | Koszt z góry (symulacja, dane) | Prawdziwe próby / dane po uszkodzeniu | Czy działa dla uszkodzeń i zadań nieprzewidzianych | Tani sprzęt? |
|---|---|---|---|---|
| Ciągłe modelowanie siebie, akcje maks. niezgodność modeli (Bongard 2006, M1) | Brak treningu z góry poza startowym modelem nieuszkodzonym; ewolucja populacji modeli + ewolucja chodu w modelu (wg M2: reimplementacja ok. 250 min/przebieg) | ok. **15** akcji do modelu + wykonanie chodu [W]; ok. **połowa** przebiegów daje poprawny model [W]; w symulacji 600–1500 testów do pewnej identyfikacji (Bongard & Lipson 2005) [W] | Uszkodzenie musi leżeć w parametryzowanej rodzinie morfologii; zadanie (chód) dowolne w ramach modelu, bo planuje się w modelu | Własny czworonóg; orientacja mierzona zewnętrznie wg M2 [W] (mój zapis z pamięci mówi o czujnikach przechyłu — sprzeczność do sprawdzenia) |
| T-Resilience (M2) | Ręczny model siebie (symulator); po uszkodzeniu 1000 gen. × 100 w symulacji | **25** testów, ok. **20 min** (6,3 min czasu eksperymentu) | Nie diagnozuje, więc nie musi przewidzieć rodzaju uszkodzenia; jedno zadanie (chód) | Heksapod 18 DOF + RGB-D na pokładzie |
| IT&E, mapa MAP-Elites + BO (Cully 2015, Z7) | ok. **40 mln** ewaluacji, ok. 2 tyg. (13 000 chodów) | **8 [3; 16]** prób, 66 s | Uszkodzenia nieprzewidziane — tak, o ile jakieś zachowanie z mapy je omija; nowe zadanie — nie (mapa jednego zadania) | Heksapod; ramię |
| RTE (M6) | MAP-Elites repertuar w symulacji nieuszkodzonego robota (robot kołowy: 100 tys. ewaluacji → 331 akcji) | Prawdziwy heksapod bez nogi: **13 [12; 14]** i **18 [14; 19]** epizodów (3 s) na cel vs 28 i 25 bez uczenia | Teren nierówny nieobecny w symulacji — działało (symulacja); zadania: tylko „dojdź do punktu” z repertuaru | Heksapod, motion capture |
| APROL (M7) | **Wiele** repertuarów dla przewidzianych sytuacji (koszt × liczba sytuacji) | „Mniej czasu interakcji niż RTE” (symulacja); demonstracja na prawdziwym heksapodzie | Z definicji wybiera z przewidzianych priorów | Heksapod |
| Hierarchical Trial & Error (M10) | Hierarchiczny repertuar QD w symulacji | **−43%** akcji na prawdziwym robocie, −78% całkowitych porażek vs najlepsze baseline’y | Jak IT&E, ale bogatsze zachowania (labirynt) | Heksapod |
| GrBAL meta-model dynamiki (M8) | **1,5–3 h** doświadczenia (symulacja); real: **3 × 30 min** losowej polityki na 3 podłożach | Adaptacja co krok z ostatnich M kroków — brak „prób” w sensie epizodów | **Tak, częściowo**: brak nogi, nachylenia, ładunek, błędna kalibracja — nie było ich w meta-treningu; miara: koszt śledzenia toru | Millirobot VelociRoACH (tani) |
| ES-MAML + Batch Hill-Climbing (M14) | Meta-trening ES w symulacji | **< 3 min** prawdziwych danych | Zmiany dynamiki z rodziny meta-treningu | Czworonóg (Minitaur [P]) |
| FAMLE (M11) | Kilka meta-inicjalizacji + osadzenia, symulowane priory | „Istotnie mniej kroków” niż MBRL/MAML/PPO (liczby nieznane) | Wybór najbliższego priora; uszkodzenia „nowe” w obrębie rodzin | Prawdziwe roboty (szczegóły nieczytane) |
| RMA (M9) | **1,2 mld** kroków symulacji, ok. **24 h** + 3 h na 1 GPU | **0** prób (adaptacja w ułamku sekundy) | Teren nieobecny w treningu — tak (70–100% sukcesu); uszkodzenia — tylko jeśli wyrażalne w randomizowanych parametrach (masa, tarcie, siła silnika) | A1 (nie hobby-serwa) |
| Pełnociałowy wizualny model siebie (Chen 2022, M4) | **7888** prawdziwych próbek (ok. 8 s każda ≈ 17,5 h), 5 kamer głębi, losowe ruchy bez zadania | **50** nowych próbek + 8,13 min GPU | Detekcja: dowolna zmiana kształtu; identyfikacja: tylko 2 klasy z góry; **nowe zadania: tak** (3 zadania planowania, 92/95 bez kolizji) | Ramię ze sklepu hobby/badawczego [P]; 5 kamer głębi |
| FFKSM z jednej kamery (Hu 2025, M5) | **12 000** próbek, 1 kamera RGB, babbling po siatce 9° | Dotrenowanie na danych po uszkodzeniu (ilości tylko na wykresie) | Wygięty człon wykryty i odzyskany; nowe zadania planowania — tak (kinematyczne) | Ramię 4 DOF, 1 kamera RGB |
| Egocentryczny model dynamiki (M12) | Pre-training w symulacji + domain randomization | **ok. 30 min** babblingu = 7000 kroków | Złamany człon nogi — tak, po przeuczeniu; zadania lokomocji z modelu | Czworonóg 12 DoF, 1 kamera |
| Identyfikacja morfologii z IMU (M13) | Szybki symulator + GA nad wariantami nóg | **< 10 min** chodu nominalnego, trafność **89%** | Tylko w rodzinie „utrata nogi/członu”; błędy, gdy realne uszkodzenie ≠ hipoteza | **Tani IMU** |
| Kwiatkowski & Lipson 2019 (M3) | ok. **1000** trajektorii × 100 punktów losowych ruchów [S] | Przeuczenie po wydrukowanej zdeformowanej części (liczby nieznane) | Nowe zadania z modelu: pick-and-place 44% (otwarta pętla) / 100% (zamknięta) [S] | Ramię 4 DOF |
| DayDreamer (E6) | Brak (uczenie od zera w realu, z zadaniem) | Adaptacja do pchnięć **ok. 10 min** | Model uczony z zadaniem; brak testu nowego zadania | A1, ramiona UR5/XArm [P] |

**Wniosek z tabeli:** nikt nie zmierzył tego, co postuluje T27, w jednym eksperymencie: (a) model ciała z eksploracji **bez zadania**, (b) uszkodzenie **spoza** rodziny przewidzianej przez projektanta, (c) **nowe** zadanie po uszkodzeniu, (d) liczba **prawdziwych prób** do kryterium, (e) tani sprzęt. Najbliżej są: GrBAL (a + częściowo b, ale miara ciągła, bez (c)), Chen 2022 (a + c, ale uszkodzenia z 2 klas i dane ≈ 17,5 h), Bongard 2006 (a w sensie „bez zadania przy budowie modelu”, ale tylko połowa przebiegów udana).

---

## Synteza według pytań kluczowych

### P1. Robotyczne modele siebie (Bongard 2006 → Kwiatkowski 2019 → Chen 2022 → Hu 2025)

**Takeaway.** Linia Lipsona przeszła od kilku sparametryzowanych hipotez morfologii wybieranych ~15 akcjami (2006) do sieci neuronowych uczonych na 10³–10⁴ losowych ruchach bez zadania (2019–2025). Te modele przenoszą się na zadania nieobecne w eksploracji (planowanie, omijanie przeszkód), ale opisują prawie wyłącznie **kinematykę/geometrię**. Odzysk po uszkodzeniu oznacza przeuczenie na dziesiątkach–tysiącach nowych próbek, a nie kilka prób.

**Cited findings.**
- Wybór akcji maksymalizujących niezgodność konkurujących modeli, 15 akcji, połowa przebiegów udana, symulacyjnie 600–1500 testów do pewnej identyfikacji — [M2 o M1](https://arxiv.org/abs/1302.0386) [W].
- 7888 realnych próbek (~8 s każda), ~1% przestrzeni roboczej, 92/95 trajektorii bez kolizji w zadaniach, których nie było w eksploracji; po uszkodzeniu 50 próbek + 8 min GPU; identyfikacja tylko w 2 klasach — [M4](https://arxiv.org/abs/2111.06389).
- 12 000 próbek z jednej kamery RGB, model 333 KB, wygięty człon wykryty i odzyskany przez dotrenowanie — [M5](https://arxiv.org/abs/2311.12151).
- Model dynamiki z kamery pierwszoosobowej, odzysk po złamanym członie = ok. 30 min babblingu / 7000 kroków — [M12](https://arxiv.org/abs/2207.03386).
- Pick-and-place 44% / 100% (otwarta/zamknięta pętla), ok. 1000 trajektorii — [Columbia, M3](https://www.engineering.columbia.edu/about/news/step-closer-self-aware-machines) [S].

**Inferences.**
- Kinematykę SO-101 znamy z CAD, więc „samokinematyka” z wideo niewiele by mu dała (zgodne z PLAN.md, punkt 3). Wartość modelu siebie leży w tym, czego CAD nie ma: luz, tarcie, opóźnienie magistrali, osłabienie serwa, ładunek. Dla tych wielkości nie znalazłem żadnej pracy z rodziny „self-model”, która mierzyłaby odzysk w próbach.
- Przejście od dyskretnych hipotez (2006) do sieci (2019+) zamieniło **kilka ruchów-pytań** na **tysiące losowych ruchów**. Nikt z tej linii nie łączy obu: sieci jako modelu i aktywnego wyboru ruchów z niezgodności zespołu. Chen 2022 wymienia to tylko jako przyszłą pracę („exploration policy … may lower the total number of training data”).

**Gaps.** Brak pełnego tekstu M1 i M3 (Science/Science Robotics niedostępne), więc liczby 15 akcji, ~50% i 44/100% są wtórne. Nie wiem, ile danych potrzebował M3 po uszkodzeniu ani ile M5 (tylko wykres).

### P2. Adaptacja do uszkodzeń w kilku próbach — koszty i nieprzewidziane uszkodzenia

**Takeaway.** Najmniej prawdziwych prób (0–25) wymagają metody, które dużo zapłaciły z góry: miliony–miliardy kroków symulacji (IT&E, RMA) albo repertuary/priory dla przewidzianych sytuacji (RTE, APROL, FAMLE). Gdy uszkodzenie wychodzi poza to, co wpisano w symulator lub randomizację, dowody są skąpe. Mamy kilka pozytywnych przykładów (GrBAL: brak nogi; RTE: nieznany teren w symulacji), ale też jawne porażki pojedynczego priora (FAMLE) i brak testów „poza rodziną”.

**Cited findings.**
- IT&E 8 [3; 16] prób po 40 mln ewaluacji — [Z7](https://arxiv.org/abs/1407.3501) (z wcześniejszej notatki).
- T-Resilience 25 testów / 20 min, bez diagnozy; parametry sprzed uszkodzenia jako start nie pomagały — [M2](https://arxiv.org/abs/1302.0386).
- RTE 13–18 epizodów na cel na prawdziwym heksapodzie bez nogi — [M6](https://arxiv.org/abs/1610.04213).
- GrBAL: meta-trening na 3×30 min losowej polityki, adaptacja online do braku nogi i ładunku, których nie było w treningu — [M8](https://arxiv.org/abs/1803.11347).
- RMA: 0 prób w realu, 1,2 mld kroków symulacji — [M9](https://arxiv.org/abs/2107.04034).
- FAMLE: jedna meta-inicjalizacja przy różnorodnych sytuacjach nadal wymaga wielu obserwacji — [M11](https://arxiv.org/abs/2003.04663).
- ES-MAML: < 3 min prawdziwych danych — [M14](https://arxiv.org/abs/2003.01239).

**Inferences.**
- Liczba prób po uszkodzeniu jest w tych pracach prawie odwrotnie proporcjonalna do tego, ile projektant przewidział z góry. To jest zgodne z T28 w wersji „liczba prób = czego robot nie wie”, ale trudne do odróżnienia od trywialnej wersji „im więcej przewidziano, tym mniej trzeba się uczyć”.
- „Nieprzewidziane” u autorów zwykle znaczy „nie było **tej** instancji” (inna noga, inny teren), a nie „nie było tego **typu** zmiany”. Jedyny typ jawnie spoza meta-treningu na prawdziwym sprzęcie to GrBAL (trening na podłożach → test z brakiem nogi i ładunkiem).

**Gaps.** Nie znalazłem pracy, która porównuje na tym samym robocie i tym samym uszkodzeniu: model siebie z eksploracji bez zadania kontra repertuar zadaniowy kontra meta-uczenie, przy liczeniu kosztu z góry w tej samej walucie. Nie znalazłem też żadnej pracy na ramieniu z hobby-serwami (SO-100/101) mierzącej odzysk po emulowanym uszkodzeniu.

### P3. Schemat ciała w neuronauce i psychologii (i jego robotyczne odpowiedniki)

**Takeaway.** Klasyczne filary są dziś podważane. Rozszerzanie schematu przez narzędzie jest efektem małym i zależnym od miary. Złudzenie gumowej ręki w dużej części wyjaśnia sugestia lub oczekiwania. Wzrost ruchów niemowlęcia w paradygmacie mobilu odtwarza agent bez modelu przyczyny. Mapa korowa po amputacji jest stabilna, a nie szybko przebudowywana. Robotyczne implementacje (RHI na robocie, lustro, kontyngencja) pokazują, że mechanizmy predykcyjne **wystarczają** do podobnych zachowań, ale nie rozstrzygają sporów u ludzi.

**Cited findings.**
- Neurony dwumodalne, pola recepcyjne obejmują grabki podczas używania — [N1](https://doi.org/10.1097/00001756-199610020-00010); re-analiza: brak dosłownego przedłużenia przestrzeni okołociała, małe efekty, niska moc — [N2](https://doi.org/10.1007/s00221-012-3042-7).
- RHI a hipnotyzowalność (N = 156, 404, 353) — [N9](https://doi.org/10.1038/s41467-020-18591-6); kontra: synchr. > asynchr. na każdym poziomie SWASH — [N10](https://doi.org/10.3389/fnhum.2022.834492); sugestia odwraca także dryf proprioceptywny (N = 25, top 15%) — [N11](https://doi.org/10.31234/osf.io/harqd_v9).
- Wygaszanie bodźca własnego (móżdżek przewiduje skutki ruchu) — [N4](https://doi.org/10.1038/2870); krytyka: dopasowanie ≠ poczucie sprawstwa — [N5](https://doi.org/10.1093/nc/niz006).
- Babybot bez reprezentacji przyczyny odtwarza wzrost ruchu specyficzny dla kończyny — [N6](https://doi.org/10.1016/j.cognition.2018.07.006); tylko część niemowląt 3–4,5 mies. ma MMN po urwaniu kontyngencji — [N7](https://doi.org/10.1016/j.dcn.2020.100760).
- Mapa ciała stabilna do 5 lat po amputacji (N = 3) — [N12](https://doi.org/10.1038/s41593-025-02037-7); r = 0,93 reorganizacja–ból — [N15](https://doi.org/10.1038/375482a0); ból fantomowy z zachowaną reprezentacją — [N16](https://doi.org/10.1038/ncomms2571).
- Robot: dryf jak w RHI — [R1](https://arxiv.org/abs/1806.06809); samorozpoznanie w lustrze bez wyglądu — [R3](https://arxiv.org/abs/2004.05473); opóźnienie eferentno-aferentne jako kryterium „ja” — [R4](https://doi.org/10.1017/S0263574710000755) [S]; narzędzie w modelu ciała — [R5](https://cvai.cit.tum.de/_media/spezial/bib/sturm09jp.pdf) [S], [R7](https://arxiv.org/abs/2409.06427).

**Inferences.**
- U człowieka „model ciała” po amputacji nie przebudowuje się szybko (N12). Mózg zachowuje stary model i kompensuje zachowaniem. Robotycznie to bliżej T-Resilience/RTE (stary model + poprawka) niż Bongarda (przebudowa modelu). Nie jest to jednak dowód, że ta strategia jest lepsza — mózg może po prostu nie umieć przebudować mapy u dorosłych.
- Neuronaukowe dowody na „szybkie włączenie narzędzia” mierzą zwykle raporty lub uwagę, a nie liczbę prób do opanowania zadania z narzędziem. Nie dają więc liczbowej przesłanki dla T27 w wersji „narzędzie”.

**Gaps.** Nie czytałem Iriki 1996 ani Cardinali 2009 w pełnym tekście (czas narastania i zaniku efektu, liczba neuronów i zwierząt — [P]). Nie sprawdziłem Rochat & Morgan 1995 ani Watsona (1972, 1994). Nie sprawdziłem też danych międzykulturowych o teście lustra (Broesch i in. 2011 — z pamięci: bardzo niski odsetek „zdających” dzieci w Kenii; NIEZWERYFIKOWANE). Nie mam też liczb o czasie przemapowania u dzieci.

### P4. Świadomość granic własnego modelu (niepewność, OOD, co sprawdzić dalej)

**Takeaway.** Narzędzia istnieją od dawna: zespoły modeli, niepewność epistemiczna, aktywne uczenie kinematyki według niepewności a posteriori i monitory OOD. Mają jednak znane słabości. Niezgodność zespołu jest nieskalibrowana i czuła głównie na nieznane stany, a nie na zmianę ciała, gdy model jest „pewnie błędny”. Rzadko też używa się ich do **wyboru ruchu diagnostycznego po uszkodzeniu** na prawdziwym ramieniu.

**Cited findings.** PETS 8×/125× mniej próbek niż SAC/PPO — [E5](https://arxiv.org/abs/1805.12114); MAX: niezgodność zespołu jako nowość, ≥10× wydajniej w środowiskach dyskretnych — [E4](https://arxiv.org/abs/1810.12162); aktywny wybór konfiguracji do nauki schematu ciała (RLS) — [R6](https://arxiv.org/abs/2402.06067); RAPT 89% TPR w 78 próbach sprzętowych — [U1](https://arxiv.org/abs/2602.01515); IMU-detekcja uszkodzenia (5° przez 2 s) — [M13](https://arxiv.org/abs/2506.19984).

**Inferences.** Detekcja „ciało się zmieniło” z rozjazdu przewidywania jest tania i działa w wielu pracach (M4, M5, M12, M13, U1). Trudniejsza jest **lokalizacja** zmiany (M4: tylko 2 klasy; M13: 89%, gorzej dla pojedynczej nogi; R5: lokalizacja w łańcuchu kinematycznym). Najtrudniejsza jest decyzja, który ruch wykonać, żeby się dowiedzieć — tu poza M1 i R6 (oba stare, oba z małą liczbą parametrów) nie znalazłem nic na prawdziwym sprzęcie.

**Gaps.** Nie znalazłem pracy, która porównuje na prawdziwym robocie „ruchy-pytania z niezgodności zespołu” z „losowymi ruchami” pod względem liczby ruchów do identyfikacji uszkodzenia.

### P5. Co czyni wiedzę o sobie przenośną (oddzielenie modelu ciała od polityki; eksploracja bez zadania)

**Takeaway.** Przewaga eksploracji bez zadania pojawia się w symulacji, gdy wiedza jest trzymana jako model (Plan2Explore; 93,59% na URLB z modelem świata). Gdy wiedza siedzi w polityce lub umiejętnościach (competence-based: DIAYN itd.), przewaga jest słaba lub żadna. Dłuższa eksploracja nie zawsze pomaga. Na prawdziwych robotach nie znalazłem testu „eksploracja bez zadania → mniej prób na nowe zadanie” z kontrolą od zera.

**Cited findings.** URLB: baseline’y nie rozwiązują benchmarku, −20–50% z pikseli, „dłuższy pre-training nie zawsze pomaga”, competence-based najsłabsze — [E1](https://arxiv.org/abs/2110.15191); model-based pre-training + Dyna-MPC 93,59% — [E2](https://arxiv.org/abs/2209.12016); Plan2Explore zero/few-shot bliski wyroczni — [E3](https://arxiv.org/abs/2005.05960); podsieć kinematyczna modelu siebie + 2 warstwy → ~10× dokładniej niż model końcówki od zera — [M4](https://arxiv.org/abs/2111.06389); Dreamer na realnym czworonogu 1 h od zera, 10 min adaptacji — [E6](https://arxiv.org/abs/2206.14176).

**Inferences.** Dla T28 rozdział „model ciała vs część zadaniowa” ma wsparcie w symulacji (E2, M4). Dla T29 („jak doszedł do 100%”) są dwa pośrednie przykłady. W M2 kontroler idealny dla zdrowego robota był złym startem po uszkodzeniu. W E1 dłuższe uczenie bez zadania czasem pogarszało przeniesienie. Do tego dochodzi własny wynik projektu: r = −0,85 między wynikiem w zakresie treningu a odpornością poza nim.

**Gaps.** Koszt z góry rzadko jest liczony w tej samej walucie co zysk. URLB liczy kroki pre-trainingu oddzielnie i nie podaje punktu „break-even”. Nie wiem, czy którakolwiek praca podała łączny koszt (eksploracja + fine-tuning) kontra uczenie od zera dla tego samego zadania na prawdziwym robocie.

---

## Słowa kluczowe i nazwy zjawisk

- **Robotyka — model siebie:** self-model, self-modeling, continuous self-modeling, task-agnostic self-model, full-body visual self-model, implicit neural representation (space occupancy query), Free Form Kinematic Self-Model (FFKSM), egocentric visual self-model, motor babbling, kinematic vs dynamic self-model, damage detection / identification / recovery, embodied self-identification of morphology.
- **Robotyka — adaptacja do uszkodzeń:** Intelligent Trial and Error (IT&E), MAP-Elites, behaviour-performance map, quality-diversity (QD), repertoire-based learning, transferability (T-Resilience), Reset-free Trial-and-Error (RTE), APROL (adaptive prior selection), Hierarchical Trial and Error, GrBAL/ReBAL (meta-learned dynamics prior), FAMLE, ES-MAML / Batch Hill-Climbing, Rapid Motor Adaptation (RMA), extrinsics, domain randomization, reality gap.
- **Niepewność i eksploracja:** epistemic vs aleatoric uncertainty, probabilistic ensembles (PETS), exploration via disagreement, Model-Based Active eXploration (MAX), Plan2Explore, active learning of body schema, out-of-distribution (OOD) detection, anomaly detection by prediction failure, calibrated monitors (conformal), unsupervised RL (knowledge-based / data-based / competence-based), URLB, Dreamer / DayDreamer, Dyna-MPC.
- **Neuronauka/psychologia:** body schema vs body image (Head & Holmes 1911: postural schema vs superficial schema; Gallagher [P]), forward model, efference copy, comparator model, sensory attenuation (self-tickle), sense of agency vs sense of ownership, rubber hand illusion (RHI), proprioceptive drift, demand characteristics, phenomenological control, hypnotisability (SWASH), peripersonal space, crossmodal congruency task, tool incorporation, mirror self-recognition (MSR), mark test, contingency detection (Watson), mobile paradigm (conjugate reinforcement), extinction burst, mismatch negativity (MMN), phantom limb, cortical reorganization / remapping, maladaptive plasticity model.
- **Robotyczne odpowiedniki:** robot rubber-hand illusion, predictive coding / active inference body estimation, non-appearance self-recognition, efferent-afferent delay (self-detection vs self-recognition), body schema learning from visual self-perception, online body schema adaptation to tools, parametric bias (GeMuCo).

## Wyniki negatywne i spory

1. **Bongard 2006 nie jest tak niezawodny, jak bywa cytowany.** Według M2 (wtórnie) tylko około połowy przebiegów dawała poprawny model siebie. Ta sama grupa w symulacji potrzebowała 600–1500 testów do konsekwentnej identyfikacji. W reimplementacji M2 proces modelowania siebie trwał ok. 250 min na przebieg i przegrał z T-Resilience — [M2](https://arxiv.org/abs/1302.0386).
2. **Parametry sprzed uszkodzenia nie pomagają jako start** (heksapod potrzebował jakościowo innego chodu) — [M2](https://arxiv.org/abs/1302.0386). Przeciwnik naiwnej wersji „wiedza zdrowego robota przenosi się na uszkodzonego”.
3. **Pojedyncza meta-inicjalizacja zawodzi przy różnorodnych sytuacjach** — [FAMLE, M11](https://arxiv.org/abs/2003.04663).
4. **Eksploracja bez nagrody nie rozwiązuje URLB.** Dłuższy pre-training czasem szkodzi, a odkrywanie umiejętności (competence-based) przegrywa z prostą ciekawością i entropią — [E1](https://arxiv.org/abs/2110.15191). Spór: z modelem świata i planowaniem 93,59% — [E2](https://arxiv.org/abs/2209.12016). Rozstrzygnięcie zależy od tego, czy wiedza siedzi w modelu, czy w polityce. Oba wyniki pochodzą tylko z symulacji.
5. **Narzędzie nie przedłuża dosłownie przestrzeni okołociała**; efekty są małe, moc niska — [N2](https://doi.org/10.1007/s00221-012-3042-7) wobec [N1](https://doi.org/10.1097/00001756-199610020-00010).
6. **Złudzenie gumowej ręki a sugestia** — [N9](https://doi.org/10.1038/s41467-020-18591-6), [N11](https://doi.org/10.31234/osf.io/harqd_v9) kontra [N10](https://doi.org/10.3389/fnhum.2022.834492). Spór nierozstrzygnięty. N11 to preprint na 25 wysoce sugestywnych osobach. N10 to re-analiza cudzych danych.
7. **Paradygmat mobilu nie dowodzi poczucia sprawstwa**, bo babybot bez modelu przyczyny daje to samo zachowanie — [N6](https://doi.org/10.1016/j.cognition.2018.07.006). Model porównawczy w obecnej praktyce eksperymentalnej jest niewystarczający — [N5](https://doi.org/10.1093/nc/niz006).
8. **Mapa ciała po amputacji: reorganizacja czy stabilność?** Flor 1995: r = 0,93 reorganizacja–ból — [N15](https://doi.org/10.1038/375482a0). Kontra: Makin 2013 (zachowana reprezentacja przy bólu) — [N16](https://doi.org/10.1038/ncomms2571) — i Schone 2025 (stabilna mapa, N = 3, podłużnie) — [N12](https://doi.org/10.1038/s41593-025-02037-7).
9. **Test lustra:** wargacz „zdaje” test — [N13](https://doi.org/10.1371/journal.pbio.3000021). Albo więc ryby mają samorozpoznanie, albo test nie mierzy tego, co miał mierzyć.
10. **Identyfikacja uszkodzenia zawodzi, gdy realne uszkodzenie nie pasuje do rodziny hipotez.** W M13 człony zablokowano pod kątem zamiast je usunąć, i liczba brakujących członów była błędnie szacowana — [M13](https://arxiv.org/abs/2506.19984).
11. **Monitory OOD oparte na niezgodności zespołu są nieskalibrowane** i mogą przegapić zmianę, gdy model jest „pewnie błędny” — omówienie w [U1](https://arxiv.org/abs/2602.01515) [S].

## Niespójności i sprzeczności

**Między pracami**
- Ile prawdziwych testów potrzebuje modelowanie siebie Bongarda? Około 15 akcji według opisu M1, ale M2 argumentuje, że „wymagałoby znacznie więcej testów”, a w symulacji było to 600–1500. Obie liczby pochodzą z tej samej grupy (Bongard & Lipson) w różnych warunkach — [M2](https://arxiv.org/abs/1302.0386).
- Pomiar orientacji w M1: M2 pisze o zewnętrznej kamerze. Mój zapis z pamięci mówi o czujnikach przechyłu na robocie [P]. Nierozstrzygnięte bez pełnego tekstu.
- Strategia po uszkodzeniu: przebudowa modelu siebie (M1, M4, M5, M12) kontra zachowanie starego modelu i nauka poprawki lub przenośności (M2, M6). Neuronauka (N12, N16) wspiera raczej „stary model zostaje”. Robotyczne prace nie porównują jednak tych strategii bezpośrednio.
- Eksploracja bez zadania: E1 (nie pomaga monotonicznie) kontra E2/E3 (pomaga znacznie). Różnica to model vs polityka i inne protokoły fine-tuningu.

**Między nagłówkiem a danymi**
- Chen 2022 piszą „detect, identify and recover”. Identyfikacja działa jednak tylko w 2 klasach przyjętych z góry, a „recover” oznacza przeuczenie na 50 próbkach + 8 min GPU, a nie próby zadaniowe — [M4](https://arxiv.org/abs/2111.06389).
- Hu 2025 obiecuje „eliminating the need for extensive real-world data collection”, a zbiera 12 000 punktów danych na prawdziwym ramieniu — [M5](https://arxiv.org/abs/2311.12151).
- RMA w abstrakcie wymienia „wear and tear” wśród sytuacji, do których adaptuje. W przefiltrowanym tekście znalazłem testy terenów, stopni i ładunku, ale nie testu zużycia — [M9](https://arxiv.org/abs/2107.04034) (możliwe, że przeoczyłem; weryfikować).
- Nagabandi 2019 w abstrakcie piszą o adaptacji do braku nogi. W tabeli prawdziwego robota liczby są tylko dla podłoży treningowych, a tam GrBAL ≈ zwykły model. Przewaga po utracie nogi jest pokazana tylko na wykresie — [M8](https://arxiv.org/abs/1803.11347).
- Kwiatkowski 2019 „task-agnostic”: w otwartej pętli 44% sukcesu. 100% osiągnięto dopiero w zamkniętej pętli z korektą z obserwacji [S]. Sam model siebie nie wystarczał.

**Robotyka vs neuronauka („self-model” / „body schema”)**
- M2 definiuje self-model za Metzingerem jako model „dostępny introspekcji”. Wszystkie robotyczne modele siebie są jednak zwykłymi modelami forward bez żadnej introspekcji. To samo słowo, inny obiekt.
- „Body schema” w robotyce (R5, R6, R7) to zwykle łańcuch kinematyczny lub korelacja czujnik–aktuator. W neuronauce (Head & Holmes, N14) to nieświadoma reprezentacja posturalna, a jej związek z kinematyką jest hipotezą, nie definicją.
- Robotyczne „RHI” (R1) mierzy dryf estymaty końcówki. Ludzkie RHI to własność (ownership) i dryf, a właśnie ich mechanizm jest sporny (N9–N11). Robot nie ma sugestii, więc replikacja nie rozstrzyga sporu.
- Robotyczne samorozpoznanie (R3, R4) to wykrywanie zgodności predykcji lub kontyngencji czasowej. Neuronauka rozwojowa (N5, N6) twierdzi, że takie zachowanie nie dowodzi poczucia sprawstwa. Roboty „zdające test lustra” podlegają tej samej krytyce co wargacz (N13).
- Prasa (Columbia) mówi o „self-aware machines”. Prace mierzą błąd przewidywania geometrii.

## Luki i kandydaci na tezy

Do wszystkich kandydatów: zapytania użyte w tej rundzie (dokładne brzmienie).
- **WebSearch:** „Bongard Zykov Lipson 2006 resilient machines continuous self-modeling number of actions”; „Hu Chen Lipson teaching robots to build simulations of themselves 2025”; „Kwiatkowski Lipson 2019 task-agnostic self-modeling machines Science Robotics arXiv”; „robot self-model 2024 2025 arXiv egocentric visual self-modeling legged robot damage adaptation”; „robot self-detection temporal contingency Stoytchev OR "body schema in robotics: a review" Hoffmann”; „robot body schema tool use extension learning kinematic model incorporate tool real robot”; „out-of-distribution detection learned dynamics model robot epistemic uncertainty ensemble disagreement failure detection”.
- **Europe PMC:** `TITLE:"rubber hand illusion" AND (suggestion OR "demand characteristics" OR "phenomenological control")`; `TITLE:"stable cortical body maps" OR (TITLE:"phantom" AND TITLE:"amputation" AND makin)`; `(TITLE:"mobile paradigm" OR TITLE:"sense of agency") AND (infant OR infants) AND (Zaadnoordijk OR Hunnius OR Rochat)`; `TITLE:"Does tool use extend peripersonal space"`; `TITLE:"Body schema and body image" AND (Vignemont OR pros)`; zapytania tytułowe dla M1, M3, M5, N1, N3, N4, N9, N10, N13, N15, N16.
- **arXiv /abs i /html:** 1302.0386, 2111.06389, 2311.12151, 1610.04213, 1907.07029, 1803.11347, 2107.04034, 2210.09918, 2003.04663, 2003.01239, 1806.06809, 2004.05473, 1805.03104, 2005.05960, 2110.15191, 2209.12016, 1810.12162, 1805.12114, 2206.14176, 2207.03386, 2506.19984, 2402.06067, 2409.06427, 2602.01515.

**L1 → kandydat T27a: „Model ciała z eksploracji bez zadania skraca odzysk po uszkodzeniu spoza przewidzianej rodziny.”**
- **Rozumowanie.** Wszystkie metody z małą liczbą prób (IT&E, RTE, APROL, RMA, FAMLE) płacą z góry przewidywaniem: repertuarem jednego zadania albo randomizacją przewidzianych parametrów. GrBAL jako jedyny pokazał adaptację do typu zmiany spoza treningu (brak nogi po treningu na podłożach) z modelu dynamiki zebranego polityką losową. Nikt nie liczył prób do kryterium dla uszkodzenia spoza rodziny i jednocześnie dla nowego zadania.
- **Tani test falsyfikujący (symulacja SO-101).** Trzy ramiona przy tym samym budżecie 2000 ruchów przed uszkodzeniem: model dynamiki z losowej eksploracji, polityka zadaniowa, start od zera. Uszkodzenie spoza rodziny eksploracji: ładunek + ograniczenie momentu serwa 2 o 40%. Mierzymy próby do 80% wyniku w zadaniu nowym (sięganie do nieuczonych celów). **Obalenie:** model z eksploracji nie potrzebuje istotnie mniej prób niż start od zera.

**L2 → kandydat T27b: „Ruchy-pytania z niezgodności zespołu modeli lokalizują uszkodzenie w mniejszej liczbie ruchów niż ruchy losowe.”**
- **Rozumowanie.** M1 (15 akcji) i R6 (aktywny RLS) to jedyne testy na prawdziwym sprzęcie i oba są stare. Sieciowe modele siebie (M4, M5, M12) wracają do losowych ruchów (50 próbek – 30 min). MAX i Plan2Explore pokazują przewagę niezgodności tylko w symulacji i tylko dla eksploracji, nie dla diagnozy.
- **Tani test.** Zespół 5 sieci dynamiki SO-101 (symulacja). Uszkodzenie = osłabienie losowego jednego z 6 serw. Liczymy ruchy do poprawnej lokalizacji (top-1) przy wyborze ruchu wg maksymalnej niezgodności zespołu i przy wyborze losowym. **Obalenie:** wybór aktywny nie skraca liczby ruchów o ≥30% (mediana z 20 uszkodzeń).

**L3 → kandydat T27c: „Stary model + poprawka bije przebudowę modelu przy uszkodzeniach umiarkowanych, przegrywa przy radykalnych.”**
- **Rozumowanie.** M2 i M6 (oraz mózg po amputacji: N12, N16) trzymają stary model. M1, M4, M5 i M12 przebudowują model. M2 zakłada, że uszkodzenie nie zmienia ciała radykalnie. Granica nie jest zmierzona.
- **Tani test.** Na tym samym SO-101 w symulacji porównać rezydualny GP na starym modelu z pełnym przeuczeniem modelu, dla serii coraz silniejszych uszkodzeń (moment −10% … −90%, zablokowany staw). Miara: próby do 80%. **Obalenie:** brak przecięcia krzywych, czyli jedna strategia wygrywa wszędzie.

**L4 → kandydat T27d (narzędzie i zużycie): „Ten sam model ciała odróżnia trzymane narzędzie, osłabione serwo i zewnętrzne pchnięcie po wzorcu błędu predykcji.”**
- **Rozumowanie.** Detekcja zmiany z rozjazdu przewidywania jest tania i powszechna (M4, M5, M12, M13, U1). Rozróżnienie przyczyny prawie nie było testowane (M4: 2 klasy; U1: 75% z LLM). Neuronaukowe „włączenie narzędzia” nie daje tu liczb (N1–N3). Na SO-101 nie ma czujnika momentu, więc trzeba wnioskować z pozycji, prądu (jeśli dostępny) i opóźnienia.
- **Tani test.** Symulacja z szumem i luzem jak w hobby-serwach. Trzy zmiany: ładunek 100 g na końcówce, −40% momentu serwa 3, impuls zewnętrzny. Klasyfikator na wektorze błędów predykcji z ≤10 ruchów. **Obalenie:** trafność < 80% dla 3 klas.

**L5 → kandydat T28a: „Przewaga eksploracji bez zadania ma optimum długości, nie rośnie monotonicznie.”**
- **Rozumowanie.** URLB: „dłuższy pre-training nie zawsze pomaga” [E1]; własny wynik projektu r = −0,85. T27 w mocnej wersji („więcej poznawania ciała → zawsze mniej prób”) jest prawdopodobnie fałszywa. Kształt krzywej jest nieznany dla modeli ciała.
- **Tani test.** Checkpointy modelu ciała po 250, 1000, 4000 i 16 000 ruchach eksploracji; dla każdego liczba prób do kryterium na 3 nowych zadaniach i jednym uszkodzeniu. **Obalenie T28a:** krzywa monotonicznie malejąca w każdym zadaniu.

**L6 → kandydat T29a: „Kontroler 100% dla zdrowego ciała bywa gorszym startem po uszkodzeniu niż model ciała bez kontrolera.”**
- **Rozumowanie.** M2: start z parametrów sprzed uszkodzenia nie pomagał. M4: podsieć kinematyczna modelu siebie + 2 warstwy dała ~10× lepszą dokładność niż uczenie końcówki od zera. Nikt nie porównał dwóch dróg do tego samego 100% przed uszkodzeniem.
- **Tani test.** Dwóch uczniów osiąga 100% w sięganiu do 8 celów: (a) tabela komend dopasowana powtórzeniami, (b) model dynamiki + planowanie. Po uszkodzeniu (−40% momentu serwa 2) liczymy próby do 80% na tych samych i na 8 nowych celach. **Obalenie:** różnica w liczbie prób < 20%.

**L7 → luka metodologiczna: „koszt z góry w tej samej walucie”.**
- **Rozumowanie.** Prace podają koszt z góry w ewaluacjach symulacji (40 mln, 1,2 mld), godzinach GPU albo godzinach realnych danych (17,5 h w M4, 1,5 h w M8). Zysk podają w próbach realnych. Bez wspólnej waluty (np. „próby realne + symulacja przeliczona na czas na jednym komputerze”) T27 nie da się porównać z mapą Cully’ego.
- **Tani test (analityczny, bez uruchamiania).** Z tabeli powyżej policzyć „próg opłacalności”: po ilu uszkodzeniach lub zadaniach koszt z góry zwraca się w zaoszczędzonych próbach. **Obalenie przydatności T27:** dla żadnej metody próg < 10 zdarzeń przy cenach dla jednego komputera konsumenckiego.

**L8 → luka neuronaukowa do rozstrzygnięcia przed użyciem analogii.** Analogie „robot jak niemowlę z mobilem” i „robot jak RHI” są metodologicznie słabe (N5, N6, N9–N11). Analogia „robot jak dorosły po amputacji” wspiera raczej zachowanie starego modelu (N12) niż jego szybką przebudowę. Karta T27 nie powinna więc opierać się na neuronauce jako dowodzie, a co najwyżej jako źródle hipotez.
- **Tani test:** brak eksperymentalnego. Przed kartą tezy sprawdzić w pełnym tekście Iriki 1996, Cardinali 2009, Rochat & Morgan 1995 i Watsona. Pytanie kontrolne: czy podają czas lub liczbę prób do „włączenia” narzędzia lub wykrycia siebie? Jeśli nie, analogia odpada.

---

### Stan czytania (podsumowanie)
- **Pełny tekst (wybiórczo, filtrem):** M2, M4, M5, M6, M8, M9, M12, M13, E1, N12 — 10 prac.
- **Abstrakt:** M1, M3 (jednozdaniowy), M7, M10, M11, M14, R1, R2, R3, R6, R7, U1, E2, E3, E4, E5, E6, N1, N2, N4–N11, N13–N16.
- **Tylko wyszukiwarka / wtórnie:** liczby M1 (przez M2), liczby M3 (prasa Columbia), R4, R5, Hart & Scassellati (52 próbki), npj Robotics dla M12.
- **Z pamięci, niezweryfikowane [P]:** treść N3 (Cardinali 2009), czas narastania efektu w N1, definicja Gallaghera, Broesch i in. 2011, liczba badanych w N15, Minitaur w M14, sprzęt w DayDreamer, typ ramienia w M4.
