# E27 — sceptyczny przegląd literatury: odkrywanie własnego ciała, zmiana ciała, wybór eksperymentów

Data: 2026-12-18. Około 35 zapytań (WebSearch, WebFetch, Lacuna). Tylko prace, które istnieją; liczby podaję tylko wtedy, gdy je przeczytałem. Przy każdej pracy oznaczenie źródła:

- **[FULL TEXT READ]** — przeczytałem pełny tekst lub kluczowe sekcje z liczbami,
- **[ABSTRACT ONLY]** — tylko abstrakt lub jego fragmenty,
- **[SECONDARY SOURCE]** — streszczenie Lacuny, komunikat prasowy albo opis w innej pracy.

Czego nie zweryfikowałem, oznaczam „(niezweryfikowane)”. Strony PMC i repozytorium Bielefeld blokowały automatyczne pobieranie; nie próbowałem tego obchodzić.

Punkty przy każdej pracy: 1 co system naprawdę wyuczył; 2 co dał człowiek; 3 co przyszło wprost z symulatora; 4 ile interakcji; 5 jak testowano uogólnianie; 6 ograniczenia; 7 co jest rozwiązane; 8 otwarte pytania; 9 czy da się to powtórzyć na jednym Macu M1 Max (CPU) w ciągu godzin.

---

## A. Samomodelowanie (linia Lipsona i Bongarda)

### A1. Bongard, Zykov, Lipson 2006, „Resilient Machines Through Continuous Self-Modeling”, Science 314:1118–1121, doi 10.1126/science.1133687 — [FULL TEXT READ]

1. **Co wyuczył:** jawny model symulacyjny ciała. Topologię (jak 8 kończyn łączy się w płaskie drzewo lub łańcuch) i długości części. Po uszkodzeniu tylko skalowanie długości przy zamrożonej topologii.
2. **Co dał człowiek:** przestrzeń hipotez (dowolne płaskie układy 8 kończyn), prymitywy części, silnik fizyki do symulowania kandydatów, wybór czujnika (do syntezy modelu użyto tylko orientacji tułowia z 2 czujników przechyłu; czujniki kątów jedynie potwierdzały osiągnięcie zadanych kątów), przestrzeń akcji (zadane kąty), 15 modeli w komitecie, 16 cykli, cel „chodź do przodu”.
3. **Z symulatora:** cała dynamika modelu, bo każdy kandydat jest symulacją fizyczną. Chód syntezowano w modelu i przenoszono na robota bez prób fizycznych.
4. **Interakcje:** 16 akcji fizycznych na eksperyment. Około 250 000 symulacji modeli (np. 262 024 ± 13 851 przed uszkodzeniem). 30 eksperymentów na wariant.
5. **Test uogólniania:** brak testu przewidywania nowych ruchów jako takiego. Miarą była poprawność topologii i błąd modelu oraz to, czy chód z modelu przesuwa robota do przodu w rzeczywistości (30 chodów z modelu i 30 losowych jako kontrola).
6. **Ograniczenia:** poprawną topologię znalazło tylko **13/30 (43,3%)** przebiegów przy aktywnym wyborze akcji, wobec 7/30 (23,3%) i 8/30 (26,7%) dla dwóch wariantów losowych. Średni błąd modelu wyniósł 7,31 ± 1,22 cm (losowe 9,62 i 9,7 cm). Do generowania chodu wybrano najlepszy z 30 przebiegów według zgodności komitetu, więc to wybór a posteriori spośród 30 prób. Po uszkodzeniu topologię zamrożono, a błąd długości uszkodzonej nogi wynosił 2,17 ± 0,55 cm (losowe 5,60 i 4,55 cm). Przeniesienie chodu z modelu na robota było niedokładne: autorzy wskazują tarcie i bifurkacje kinematyczne. Jedna platforma, jeden typ uszkodzenia.
7. **Rozwiązane:** pokazano, że wybór akcji maksymalizujących **niezgodność komitetu modeli** daje lepszy model niż akcje losowe przy tej samej liczbie akcji. Niezgodność koreluje z prawdziwym błędem modelu (Spearman 0,425, p < 0,02, n = 30), więc służy jako wewnętrzny wskaźnik niepewności.
8. **Otwarte:** skalowanie poza 8 części; topologia w 3D; czy niezgodność jest lepsza od kryteriów planowania eksperymentu (D/A-optymalnych); zmiana topologii po uszkodzeniu (tu wykluczona z założenia).
9. **M1 Max:** tak. Proste ciała w MuJoCo, około 250 tys. krótkich symulacji na przebieg — rząd godzin na CPU, tym bardziej przy uproszczeniu do kinematyki.

### A2. Kwiatkowski, Lipson 2019, „Task-agnostic self-modeling machines”, Science Robotics 4(26):eaau9354, doi 10.1126/scirobotics.aau9354 — [SECONDARY SOURCE] (ScienceDaily na podstawie komunikatu Columbii; pełnego tekstu nie czytałem)

1. **Co wyuczył:** sieć neuronowa przewidująca położenie efektora dla ramienia o 4 stopniach swobody (bezpośrednie potwierdzenie: tak opisuje tę pracę Chen 2022).
2. **Co dał człowiek:** wybór wielkości do przewidywania (położenie efektora), architekturę, zadania testowe.
3. **Z symulatora:** według komunikatu dane pochodziły z prawdziwego robota (niezweryfikowane w tekście pracy).
4. **Interakcje:** około 1000 losowych trajektorii po około 100 punktów; trening krótszy niż 35 h.
5. **Test:** zgodność z robotem „w granicach około 4 cm”. Pick-and-place: 100% w pętli zamkniętej, 44% w otwartej. Pisanie markerem bez liczb.
6. **Ograniczenia:** 4 cm to dużo. Uszkodzenie (wydrukowana zdeformowana część) „wykryte”, model przetrenowany, bez liczb w komunikacie.
7–8. Pokazano, że model bez wiedzy o kinematyce wystarcza do prostych zadań w pętli zamkniętej. Otwarte: ekstrapolacja, ilościowe wykrywanie zmian.
9. **M1 Max:** tak w symulacji (100 tys. punktów, mała sieć).

### A3. Chen, Kwiatkowski, Vondrick, Lipson 2022, „Fully body visual self-modeling of robot morphologies”, Science Robotics; arXiv 2111.06389 — [FULL TEXT READ] (wersja arXiv, bez rycin)

1. **Co wyuczył:** niejawną funkcję SDF(x, kąty stawów), czyli zajętość przestrzeni przez całe ciało zależnie od kątów. Podsieć kinematyczna nadaje się do ponownego użycia.
2. **Co dał człowiek:** 5 skalibrowanych kamer RGB-D i fuzję chmur punktów, granice sceny, architekturę z rozdzieleniem podsieci współrzędnych i kinematycznej, aktywacje sinusoidalne, listę dwóch typów uszkodzeń (zepsuty silnik albo zmiana topologii), planer RRT*.
3. **Z symulatora:** 10 000 próbek z PyBullet (WidowX 200); w świecie rzeczywistym 7 888 próbek (około 8 s na próbkę).
4. **Interakcje:** jak wyżej, ruchy losowe.
5. **Test:** losowy podział 90/5/5 z tej samej dystrybucji, a więc **interpolacja (L1)**. Porównano z najbliższym sąsiadem i losową próbką. Jest wykres błędu w funkcji odległości zadania od najbliższej próbki treningowej: model z podsiecią wstępnie wytrenowaną rośnie wolniej niż model od zera. To nadal jest wnętrze zakresu stawów. Efektor: 0,5 cm z podsiecią wstępnie wytrenowaną wobec 1,3 cm od zera. W abstrakcie „około 1% przestrzeni roboczej”.
6. **Ograniczenia:** brak testu poza zakresem zbadanych kątów i przestrzeni. Wykrywanie uszkodzenia polega na porównaniu błędu obecnego z dawnym. Identyfikacja wybiera tylko między dwoma z góry danymi typami (odwrotne szukanie kątów przez losowe przeszukiwanie). Naprawa to po prostu dotrenowanie na kilku nowych obserwacjach; autorzy piszą, że nie proponują algorytmu ciągłej adaptacji. Nie mierzono, czy stara wiedza zostaje.
7. **Rozwiązane:** model całego ciała bez CAD, użyteczny do planowania kolizji w obrębie zbadanej przestrzeni.
8. **Otwarte:** ekstrapolacja, lokalizacja zmian spoza listy typów, retencja.
9. **M1 Max:** w symulacji raczej tak przy zmniejszonej skali (SIREN na chmurach punktów, około 10 tys. póz). Oryginał używał GPU RTX 2080Ti. Czas na CPU niezweryfikowany.

### A4. Hu, Lin, Lipson 2025, „Teaching robots to build simulations of themselves”, Nature Machine Intelligence, doi 10.1038/s42256-025-01006-w; arXiv 2311.12151 — [FULL TEXT READ]

To jest zweryfikowana kontynuacja z lat 2023–2025.

1. **Co wyuczył:** zajętość i widoczność punktu 3D w zależności od kątów, uczone z binarnych sylwetek z jednej kamery RGB (renderowanie w stylu NeRF). Model ma 333 KB.
2. **Co dał człowiek — ważne dla krytyki:** koder współrzędnych dostaje współrzędne przekształcone **jawnie podaną macierzą obrotu dwóch pierwszych stawów** wokół osi odchylenia i pochylenia: X' = (R_pitch(A1) R_yaw(A0))⁻¹ X. To jest wbudowana wiedza o kinematyce dwóch pierwszych stawów, mimo że abstrakt mówi o braku „kinematic priors”. Człowiek dał też: robota zaprojektowanego tak, by te osie się przecinały i kamera na nie celowała, parametry wewnętrzne i położenie kamery, segmentację kolorem (robot pomalowany na czarno i niebiesko, jednolite tło), sztuczki treningowe (restart, gdy model przewiduje same zera; środek obrazu przez pierwsze 200 iteracji), RRT i znane przeszkody.
3. **Z symulatora:** wyniki w PyBullet oraz na prawdziwym robocie. CAD służył jako punkt odniesienia.
4. **Interakcje:** siatka co 9° po całej przestrzeni akcji. Zebrano 12 000 próbek: 10 000 do treningu i walidacji, 2 000 do testu.
5. **Test:** losowo wybrane próbki z tej samej siatki, czyli **interpolacja**. Miarą jest MSE obrazów 2D w porównaniu z najbliższym sąsiadem i losową próbką. Autorzy sami przyznają, że oceniają 3D przez obrazy 2D.
6. **Ograniczenia:** „Uszkodzenie” to wydrukowane zgięte ogniwo, a naprawa to fine-tuning na 10, 100, 1000 i 10 000 nowych próbkach; wynik pokazany tylko na wykresie. Wykrywanie polega na widocznej rozbieżności obrazów, bez progu, bez lokalizacji i bez testu retencji. Zakres stawów ±90°.
7. **Rozwiązane:** model sylwetki z jednej kamery wystarcza do odwrotnej kinematyki gradientem i do planowania RRT wewnątrz zbadanej przestrzeni.
8. **Otwarte:** wszystko, co dotyczy L3–L5.
9. **M1 Max:** mała sieć i obrazy 100×100; zapytanie o 100×100×64 punktów trwało 0,3 s na RTX 3090. Trening na CPU lub MPS jest prawdopodobnie wykonalny w godzinach przy mniejszej rozdzielczości (niezweryfikowane).

---

## B. Schemat ciała (body schema) i kalibracja z samoobserwacji

### B1. Hoffmann, Marques, Arieta, Sumioka, Lungarella, Pfeifer 2010, „Body schema in robotics: a review”, IEEE TAMD 2(4):304–324, doi 10.1109/TAMD.2010.2086454 — [ABSTRACT ONLY]

Przegląd biologii (plastyczność, transformacje układów współrzędnych, związek z modelami w przód) i robotyki (synteza, rozszerzanie i adaptacja modelu ciała). Abstrakt zaznacza, że pojęcia „body image” i „body schema” nie są jasno zdefiniowane. Punkty 2–9 nie dotyczą (przegląd). Przydatny jako mapa pojęć, nie jako dowód.

### B2. Sturm, Plagemann, Burgard 2009, „Body schema learning for robotic manipulators from visual self-perception”, J. Physiology-Paris 103:220–231 — [FULL TEXT READ] (preprint)

To najważniejsza praca dla pytań (a) i (c).

1. **Co wyuczył:** **strukturę**, czyli które sygnały akcji wpływają na którą transformację między parami części (sieć bayesowska, drzewo rozpinające wybierane przez jakość z karą za złożoność). Do tego **lokalne modele GP** każdej transformacji jako funkcje kątów. Model w przód powstaje ze złożenia transformacji, model odwrotny z jakobianu (gradient).
2. **Co dał człowiek:** **znacznik wizualny 6D na każdej części** (ARToolkit), czyli obserwację pozy każdego członu, a nie tylko efektora. Do tego próg ważności 3σ, miarę jakości modelu i założenia o zmianach (rzadkie, przyrostowe, stare modele mogą wrócić). Nie dał natomiast enkoderów: model mapuje polecenie na pozę.
3. **Z symulatora:** część eksperymentów (7 i 4 DOF) w symulacji; prawdziwe ramiona 2 DOF i 6 DOF (Schunk).
4. **Interakcje:** schemat ciała 2 DOF zbiega w około 10 obserwacjach. Po około 15 przewidywanie jest dokładniejsze niż pojedyncza obserwacja (szum znaczników σ = 44 mm). Błąd sterowania około 50 mm. Lokalny model zastępczy trenowano na 30 próbkach.
5. **Test:** zbiór testowy liczył tylko **15 próbek**. Ekstrapolacji nie testowano. Na wykresach lokalnych GP wariancja rośnie poza danymi, czyli GP z jądrem kwadratowo-wykładniczym wraca do priora.
6. **Zmiana ciała (6 DOF, 20 przebiegów):** zablokowanie stawu wykryte i zlokalizowane do jednego lokalnego modelu. Błąd wynosił około 37 mm przed blokadą i około 51 mm po wymianie modelu. Czas powrotu (w krokach): awaria 16,5 ± 1,2; naprawa 0,45 ± 0,86; ta sama awaria ponownie 0,65 ± 1,15. Zdeformowana kończyna: 20,2; 11,1; 12,1. Symulacja 4 DOF z kończyną zgiętą o 45°: model statyczny 189,35 mm, model adaptacyjny 15,24 mm, ciało nieuszkodzone 7,03 mm.
7. **Rozwiązane (przy obserwacji każdej części):** odkrycie przypisania aktuatorów do części, lokalizacja zmiany, zachowanie niezmienionych modeli i **powrót do starego modelu po naprawie** prawie bez kosztu.
8. **Otwarte:** to samo bez znaczników na każdej części, np. tylko efektor i propriocepcja. Martinez-Cantin i in. (B4) wprost zarzucają tej metodzie, że potrzebuje obserwacji wzdłuż całego ramienia. Otwarte są też ekstrapolacja, mały zbiór testowy i jedna niezależna seria.
9. **M1 Max:** tak, łatwo. GP na setkach próbek, MuJoCo zamiast kamery.

### B3. Hersch, Sauser, Billard 2008, „Online learning of the body schema”, Int. J. Humanoid Robotics 5(2):161–181, doi 10.1142/S0219843608001376 — [ABSTRACT ONLY] (fragmenty; PDF EPFL zwrócił błąd 405)

1. Online, metodą gradientową, uczy się położeń i orientacji stawów, czyli parametrów łańcucha, obserwując efektory.
2. Człowiek daje liczbę stopni swobody w każdej kończynie i strukturę łańcucha.
4–5. Według abstraktu działa w symulacji przy ponad 20 DOF i na prawdziwym robocie. Liczb nie znam.
7. Identyfikacja parametrów znanej struktury online.
9. Tak.

### B4. Martinez-Cantin, Lopes, Montesano 2010, „Body schema acquisition through active learning”, ICRA 2010, doi 10.1109/ROBOT.2010.5509406; arXiv 2402.06067 — [FULL TEXT READ] (metoda; wyników liczbowych nie doczytałem)

Autorów podaję według mojej wiedzy; narzędzie nie pokazało ich nazwisk (niezweryfikowane).

1. Parametry znanego łańcucha szeregowego estymowane rekurencyjną metodą najmniejszych kwadratów (RLS, linearyzacja jak w EKF) z kowariancją a posteriori.
2. Człowiek daje parametryczny model kinematyki, znaną kinematykę głowy i kamery oraz znacznik na efektorze.
3–4. Symulacja i humanoid Baltazar (ramię 6 DOF). Konkretnych liczb nie czytałem. Streszczenie Lacuny podaje „90% mniej” danych — niezweryfikowane.
5. Wybór następnej konfiguracji przez **A-optymalność** (oczekiwany ślad kowariancji parametrów) i optymalizację globalną DIRECT. Porównanie z metodą gradientową Herscha.
7. Pomost między kalibracją a „body schema”: aktywny wybór pozy przez planowanie eksperymentu bayesowskiego.
9. Tak.

### B5. Kalibracja kinematyczna i planowanie pomiarów

- **Hollerbach, Wampler 1996**, „The calibration index and taxonomy for robot kinematic calibration methods”, IJRR 15(6):573–, doi 10.1177/027836499601500604 — [ABSTRACT ONLY]. Ujednolica metody kalibracji (układ pomiarowy traktowany jako staw zamykający pętlę) i wprowadza indeks kalibracji, czyli nadmiar pomiarów nad stopniami swobody w każdej pozie.
- **Borm, Menq 1991**, „Determination of optimal measurement configurations for robot calibration based on observability measure”, IJRR 10(1):51–63, doi 10.1177/027836499101000106 — [ABSTRACT ONLY]. Wybiera konfiguracje pomiarowe, które maksymalizują obserwowalność parametrów błędu, i liczy je dla płaskich mechanizmów oraz robota PUMA. Według późniejszych cytowań (Nahvi i Hollerbach) indeks to średnia geometryczna wartości osobliwych jakobianu identyfikacji, a więc bliski D-optymalności ([SECONDARY SOURCE]).
- **Sun, Hollerbach 2008**, „Active robot calibration algorithm”, ICRA — [ABSTRACT ONLY]. Szybka aktualizacja indeksu obserwowalności wpleciona w wybór póz. PUMA, 27 nieznanych parametrów; „ponad 50 000 razy lepiej” niż przeszukiwanie wyczerpujące losowych planów. Praca towarzysząca tych samych autorów, „Observability index selection for robot calibration”, wiąże 5 indeksów z optymalnościami A, D, E, G itd. ([ABSTRACT ONLY]).
- Nahvi, Hollerbach ICRA 1996: indeks wzmocnienia szumu ([SECONDARY SOURCE]).

Odpowiedzi 1–9 dla całej grupy:
1. Uczy się parametrów (np. DH) **znanego** łańcucha.
2. Człowiek daje strukturę, model błędów i często zewnętrzny system pomiarowy.
4. Dziesiątki póz.
5. Uogólnianie wynika z poprawnej struktury: jeśli struktura jest poprawna, model ekstrapoluje na całą przestrzeń.
7. Dla znanej struktury identyfikowalność i optymalny wybór póz są rozwiązane od dekad.
9. Tak, w minuty.

---

## C. Eksploracja: babbling, cele, ciekawość

### C1. Rolf, Steil, Gienger 2010, „Goal babbling permits direct learning of inverse kinematics”, IEEE TAMD 2(3):216–229, doi 10.1109/TAMD.2010.2062511 — [SECONDARY SOURCE] (fragmenty abstraktu z wyszukiwarki; pełny tekst niedostępny: 404 i blokada Bielefeld)

Uczy się bezpośrednio modelu odwrotnego dla układów redundantnych przez próby osiągania celów, z bootstrapem od pozycji domowej. Według opisu losowy motor babbling nie daje poprawnego modelu odwrotnego z powodu niewypukłych rozmaitości redundancji, a goal babbling daje. Przestrzeń celów definiuje człowiek. Liczby niezweryfikowane. M1 Max: tak.

### C2. Baranes, Oudeyer 2013, „Active learning of inverse models with intrinsically motivated goal exploration in robots” (SAGG-RIAC), Robotics and Autonomous Systems, doi 10.1016/j.robot.2012.05.008; arXiv 1301.4862 — [SECONDARY SOURCE] (streszczenie Lacuny)

1. Uczy się modeli odwrotnych; cele wybiera według **postępu kompetencji** w regionach przestrzeni zadań.
2. Człowiek definiuje przestrzeń zadań (i sam przyznaje, że jej automatyczne odkrywanie pozostaje otwarte) oraz lokalne regresory.
4–5. Ramię 15 DOF w symulacji, czworonóg, „wędka”, prawdziwe ramię (liczba DOF niezweryfikowana). Ma działać nawet przy przestrzeni zadań 100 razy większej od osiągalnej, bo przestaje celować w regiony bez postępu.
7. Unikanie nieosiągalnych i opanowanych regionów; przybliżona mapa osiągalności. To dobra referencja dla „oceny granic możliwości”.
9. Tak.

### C3. Saegusa, Metta, Sandini, Sakka 2008, „Active motor babbling for sensorimotor learning”, ROBIO 2008 — [SECONDARY SOURCE] (tylko rekord bibliograficzny)

Kontynuacja na IROS 2009: aktywny babbling oparty na pewności stanu. Treści nie czytałem; nie wyciągam wniosków.

---

## D. Modele świata i szybka adaptacja (ogólne RL)

### D1. Chua, Calandra, McAllister, Levine 2018, „Deep RL in a Handful of Trials using Probabilistic Dynamics Models” (PETS), NeurIPS; arXiv 1805.12114 — [ABSTRACT ONLY] (obcięty)

1. Uczy się zespołu probabilistycznych sieci dynamiki (niepewność aleatoryczna i epistemiczna) i planuje przez MPC z próbkowaniem trajektorii.
2. Człowiek daje funkcję nagrody, stan (pozycje i prędkości z symulatora) i horyzont.
3. Środowiska MuJoCo.
4. Według mojej pamięci abstrakt mówi o 8 razy mniejszej liczbie próbek niż SAC i 125 razy mniejszej niż PPO na half-cheetah — niezweryfikowane w tej sesji.
5. Ocena dotyczy nagrody, nie przewidywania poza rozkładem.
6. Zespół mierzy niepewność **wewnątrz** rozkładu; nie daje gwarancji ekstrapolacji.
9. Tak dla małego ramienia.

### D2. Hafner, Pasukonis, Ba, Lillicrap, „Mastering Diverse Domains through World Models” (DreamerV3), arXiv 2301.04104 (2023); wersja w Nature 2025 — [ABSTRACT ONLY]

Tytuł i numer wersji w Nature niezweryfikowane w tej sesji.

1. Latentny model świata z obrazów lub stanów oraz aktor i krytyk uczeni w wyobraźni.
2. Człowiek daje nagrodę i stałe hiperparametry (główna teza: jeden zestaw dla wielu domen).
4. Wymaga zwykle **milionów** kroków środowiska i GPU.
5. Uogólnianie mierzone wynikiem w zadaniu, nie przewidywaniem ruchów nigdy niewykonanych.
6. Nie jest modelem ciała w sensie strukturalnym; nic nie mówi o L3–L5.
9. Pojedyncze małe zadanie tak, ale nie „w godzinach” na CPU dla szerszych porównań.

### D3. Nagabandi, Clavera, Liu, Fearing, Abbeel, Levine, Finn 2019, „Learning to adapt in dynamic, real-world environments through meta-RL”, ICLR; arXiv 1803.11347 — [SECONDARY SOURCE] (streszczenie Lacuny)

Skład autorów według mojej wiedzy — niezweryfikowany.

1. Model dynamiki trenowany metodą meta-uczenia (GrBAL oparty na MAML, ReBAL rekurencyjny), tak by kilka kroków gradientu lub stan RNN na ostatnich M krokach dawał lokalny model; sterowanie MPPI.
2. Człowiek daje **rozkład zaburzeń w meta-treningu** (tereny, uszkodzone nogi itd.). To on jest priorem: adaptacja do zmiany spoza tego rozkładu nie jest zagwarantowana.
3. MuJoCo: Half-Cheetah, Ant.
4. Prawdziwy mikrorobot VelociRoACH: około 30 min danych z trzech terenów do meta-treningu; według streszczenia 1,5–3 h doświadczenia.
5. Adaptacja do brakującej nogi, zboczy i ładunku.
6. Brak lokalizacji zmiany i brak modelu struktury.
9. Tak dla małych zadań.

### D4. Cully, Clune, Tarapore, Mouret 2015, „Robots that can adapt like animals” (Intelligent Trial and Error), Nature 521:503–507, doi 10.1038/nature14422; arXiv 1407.3501 — [FULL TEXT READ] (część główna i podpisy)

1. Nie uczy się modelu ciała. Uczy się, która z gotowych zachowań działa po uszkodzeniu: optymalizacja bayesowska z procesem gaussowskim na **mapie około 13 000 chodów**.
2. Człowiek daje deskryptor zachowania (6 współczynników kontaktu nóg), miarę jakości, parametryzację chodu (36 parametrów) i próg zatrzymania (90% najlepszej przewidywanej jakości).
3. **Mapa powstała w symulatorze nieuszkodzonego robota** (ODE), z „milionami” symulowanych zachowań, raz przed wdrożeniem.
4. Heksapod, 18 silników. Nieuszkodzony: 3 [2; 5] próby, 24 s. Cztery uszkodzenia: **8 [3; 16] prób, 66 s** (mediany). Ramię płaskie 8 DOF, 14 uszkodzeń: mniej niż 10 prób, mniej niż 2 min. Razem 240 + 80 eksperymentów.
5. Uszkodzenia: noga skrócona, bez zasilania, brak jednej i dwóch nóg, prowizoryczna naprawa.
6. **Nie diagnozuje** uszkodzenia i nie przewiduje skutków nowych ruchów. Szuka w zbiorze gotowych zachowań, a ich jakość zależy od symulatora.
7. Szybkie odzyskanie funkcji bez diagnozy.
8. Co, jeśli kompensacja leży poza mapą.
9. Mapa dla prostego ramienia tak; dla heksapoda w MuJoCo prawdopodobnie wiele godzin (koszt obliczeń oryginału niezweryfikowany).

---

## E. Alloy Robotics: sieć ucząca się kinematyki odwrotnej z 3000 przykładów CCD

**Nie znaleziono.** Trzy wyszukiwania („Alloy Robotics” z IK, CCD, 3000, 55 mm), w tym jedno rozszerzone, nie dały ani wpisu na blogu firmy, ani posta na LinkedIn lub X, ani wzmianki o firmie o tej nazwie w kontekście IK.

- **Status:** nie da się zweryfikować; liczby 20 mm i 55 mm na 100 mm traktujemy jako anegdotę z drugiej ręki. Nie powinny być przytaczane w E27 jako fakt.
- **Pokrewne i weryfikowalne (tylko z wyszukiwarki, [SECONDARY SOURCE]):** arXiv 2605.23583 (Dong-Won Lim, maj 2026), „How Many Training Samples Are Needed for the Inverse Kinematics Solutions by Artificial Neural Networks”. Według streszczenia wyszukiwarki punkty treningowe są blisko dokładnych rozwiązań, a błąd jest największy w połowie między punktami treningowymi. Badany zakres to około [20, 100] mm, bez testu poza nim. Nie czytałem.
- **Uwaga merytoryczna:** samo zjawisko (MLP dokładny w zbiorze treningowym, błąd rosnący z odległością od niego) zgadza się z tym, co widać u Chena 2022 (wykres błędu względem odległości od najbliższego przykładu treningowego) i z zachowaniem GP u Sturma (powrót do priora).

---

## F. Nowsze prace 2024–2026 znalezione w Lacunie — [SECONDARY SOURCE], tylko krótkie opisy, nie czytane

- arXiv 2605.08020, „Active Embodiment Identification with RL for Legged Robots” (2026): polityka ruchów eksploracyjnych maksymalizująca trafność identyfikacji masy, bezwładności i zakresów stawów. Bezpośredni konkurent dla punktu (d), ale w dynamice robotów kroczących.
- arXiv 2608.01506, „Rapid Embodiment Adaptation for Quadrupedal Locomotion” (2026): zablokowany staw lub ładunek, adaptacja poniżej 0,4 s (Unitree Go2).
- arXiv 2611.12678, „Library of Hands” (2026): zamrożony model świata jako czujnik i zapamiętywanie nowych mapowań komenda→akcja po zmianie sprzętu. Pokrewne z (c), czyli powrotem do starego ciała.
- arXiv 2612.14455, „EXSM” (2026) oraz 2612.07456 „EmbodiX” (2026): model ciała **kompilowany z URDF**, a więc dany, nie odkryty.

Wniosek: w latach 2024–2026 dominuje adaptacja dynamiki z rozkładu treningowego i samomodele dane z URDF. Odkrywanie kinematyki „od zera” plus ekstrapolacja to wąska linia (głównie Lipson). Wyszukiwanie nie było wyczerpujące.

---

## G. Mapa: co rozwiązane, co otwarte

### (a) Odkrywanie topologii kinematycznej a identyfikacja parametrów znanego łańcucha

- **Parametry znanego łańcucha:** rozwiązane (kalibracja od lat 80.–90.; B3–B5). Przy poprawnej strukturze model z kilkudziesięciu póz działa w całej przestrzeni roboczej.
- **Topologia przy obserwacji każdej części:** w praktyce rozwiązana dla łańcuchów i drzew o kilku–kilkunastu częściach. Sturm 2009 zbiega w kilkunastu próbkach przy 2 DOF; Bongard 2006 znajduje poprawną topologię w 43% przebiegów przy 16 akcjach i obserwacji tylko orientacji tułowia.
- **Otwarte:** topologia, gdy obserwowany jest tylko efektor lub sylwetka. Dochodzi identyfikowalność: Sturm pokazuje, że niektóre alternatywy (np. model zależny od a1 i model zależny od a1 i a2) są nierozróżnialne trafnością nawet przy nieskończonych danych i rozstrzyga je kara za złożoność. Otwarte jest też odkrywanie, czy staw jest obrotowy czy przesuwny, oraz jego osi bez podanej parametryzacji. Hu 2025 tę parametryzację częściowo **podaje** (jawne obroty dwóch pierwszych stawów).

### (b) Ekstrapolacja poza zbadaną przestrzeń

- **Nikt z przeczytanych nie testuje jej wprost.** Chen 2022 i Hu 2025 używają losowego podziału z tej samej siatki lub rozkładu (L1). Chen pokazuje tylko, że błąd rośnie z odległością od najbliższego przykładu, wewnątrz zakresu stawów. GP (Sturm) z definicji wraca poza danymi do priora.
- **Strukturalne modele parametryczne ekstrapolują**, ale tylko dlatego, że strukturę dał człowiek.
- **Otwarte i mierzalne:** czy model, który **sam odkrył** strukturę (np. wybór spośród hipotez łańcuchów albo parametryzacja SE(3) na staw), ekstrapoluje na kąty i obszary nigdy niewidziane. Jak szybko rośnie błąd modeli czarnej skrzynki w funkcji odległości od zbadanego obszaru.
- **Pułapka:** przy cechach sin/cos kąta „nowy kąt” może być w przestrzeni cech interpolacją. Definicję „poza zbadaną przestrzenią” trzeba podać jednocześnie w przestrzeni kątów, cech i zadania (kartezjańskiej).

### (c) Wykrycie i lokalizacja zmiany ciała, zachowanie wiedzy, powrót do starego ciała

- **Wykrycie** przez wzrost błędu przewidywania: rutynowe (wszystkie prace), ale bez ilościowych miar opóźnienia wykrycia i fałszywych alarmów w linii Lipsona.
- **Lokalizacja:** Sturm 2009 lokalizuje do jednego lokalnego modelu, ale przy znacznikach na każdej części. Chen 2022 rozróżnia tylko dwa z góry podane typy. Bongard 2006 zakłada stałą topologię i szuka zmian długości.
- **Zachowanie niezmienionej wiedzy i powrót:** pokazane tylko u Sturma (model modułowy, czas powrotu po naprawie 0,45 kroku wobec 16,5 kroku przy nowej awarii). W pracach z sieciami całościowymi (Chen, Hu) nie mierzono retencji ani powrotu. Dotrenowanie całej sieci może niszczyć starą wiedzę, ale tego nie zmierzono. Library of Hands (2026, nieczytane) idzie w kierunku pamięci mapowań.
- **Otwarte:** lokalizacja przy obserwacji tylko efektora lub propriocepcji, retencja w modelach neuronowych, rozróżnienie „zmiana ciała” od „zmiana otoczenia” lub „szum czujnika”.

### (d) Wybór eksperymentów do rozróżniania hipotez o własnym ciele

- **Dla parametrów znanego modelu:** dojrzała teoria planowania eksperymentów. Indeksy obserwowalności (Borm i Menq ~ D-optymalność; Sun i Hollerbach łączą je z A, D, E, G), A-optymalność online (Martinez-Cantin 2010).
- **Dla rozróżniania struktur:** Bongard 2006 stosuje niezgodność komitetu (odpowiednik query-by-committee; w pracy cytowany Seung, Opper, Sompolinsky 1992). Lepsza od losowych akcji przy 16 akcjach, ale sukces 43%, n = 30, jedna platforma. Klasyczna statystyka ma osobne kryteria **rozróżniania modeli** (np. Box i Hill 1967 — znane mi, niezweryfikowane w tej sesji), które w robotyce ciała są prawie nieużywane w przeczytanych pracach.
- **Ciekawość i kompetencja** (SAGG-RIAC) wybiera cele, nie testy rozróżniające hipotezy. Ma jednak użyteczną cechę: porzuca regiony bez postępu (granice osiągalności).
- **Otwarte:** porównanie w jednym środowisku, przy tym samym budżecie akcji, kryterium D/A-optymalnego (dla parametrów), niezgodności komitetu lub kryterium rozróżniania (dla struktur), postępu kompetencji i losowania, przy mierze „liczba akcji do poprawnej struktury” i „błąd poza zbadaną przestrzenią”. W przeczytanych pracach takiego porównania nie znalazłem.

---

## H. Gdzie mały projekt może dodać wiedzę, a gdzie tylko zmieni nazwy

**Prawdopodobnie nowa (skromna) wiedza:**
1. **Czyste porównanie kryteriów wyboru eksperymentu** przy rozróżnianiu struktury ciała: niezgodność, D/A-optymalność, kryterium rozróżniania modeli, losowo, w jednym ramieniu MuJoCo, przy wielu ziarnach i prerejestracji. Miara: akcje do poprawnej topologii oraz błąd ekstrapolacji. Bongard miał n = 30 na jednej platformie i 16 akcji; kalibracja zakłada znaną strukturę.
2. **Prerejestrowane krzywe ekstrapolacji** (błąd w funkcji odległości od zbadanego obszaru, w kątach i w przestrzeni kartezjańskiej) dla: MLP, GP, łańcucha z podaną topologią i łańcucha z **odkrytą** topologią. Linia Lipsona tego nie mierzy. Liczby „Alloy” można zastąpić własnym, sprawdzalnym pomiarem.
3. **Lokalizacja zmiany i powrót do starego ciała bez znaczników na każdej części** (tylko efektor plus polecenia), z pomiarem retencji. Sturm zrobił to ze znacznikami; prace neuronowe retencji nie mierzą.

**Tylko zmiana nazwy znanych metod (unikać prezentowania jako nowości):**
- „ciekawość” = niezgodność komitetu / query-by-committee (Bongard 2006) albo postęp kompetencji (SAGG-RIAC);
- „robot odkrywa swoje ciało” przy podanej strukturze łańcucha = kalibracja kinematyczna;
- „adaptacja po zmianie ciała” przez dotrenowanie = fine-tuning (Chen 2022, Hu 2025);
- „szybkie odzyskanie po uszkodzeniu” przez przeszukiwanie gotowych zachowań = Intelligent Trial and Error (Cully 2015);
- „wybór najbardziej informatywnego ruchu” dla parametrów = planowanie eksperymentu D/A-optymalne (Borm i Menq 1991; Sun i Hollerbach 2008; Martinez-Cantin 2010);
- „model świata do planowania” = PETS / MPC z modelem uczonym.

**Ryzyko dla E27:** jeśli strukturę (np. jawne obroty, liczbę stawów, typ stawu) podamy w modelu, a potem ogłosimy „ekstrapolację”, to powtórzymy błąd retoryczny Hu 2025. W raporcie trzeba wypisać, co podał człowiek.

---

## Źródła (przeczytane lub sprawdzone w tej sesji)

- Bongard i in. 2006, kopia PDF: https://static.ias.edu/pitp/archive/2012files/Resilient_Machines%28Science06%29.pdf
- Chen i in. 2022: https://arxiv.org/abs/2111.06389
- Hu, Lin, Lipson 2025: https://arxiv.org/abs/2311.12151 ; https://www.nature.com/articles/s42256-025-01006-w
- Kwiatkowski, Lipson 2019 (komunikat): https://www.sciencedaily.com/releases/2019/01/190130175621.htm
- Sturm i in. 2009 (preprint): https://cvai.cit.tum.de/_media/spezial/bib/sturm09jp.pdf
- Martinez-Cantin i in. 2010: https://arxiv.org/abs/2402.06067
- Cully i in. 2015: https://arxiv.org/abs/1407.3501
- Baranes, Oudeyer 2013: https://arxiv.org/abs/1301.4862
- Nagabandi i in. 2019: https://arxiv.org/abs/1803.11347
- PETS: https://arxiv.org/abs/1805.12114 ; DreamerV3: https://arxiv.org/abs/2301.04104
- Hollerbach, Wampler 1996 (preprint): https://www3.nd.edu/~cwample1/Preprints/IJRR96%20Calibration%20Taxonomy.pdf
- Sun, Hollerbach 2008: https://digitalcommons.usf.edu/esb_facpub/100 ; Observability index selection: https://digitalcommons.usf.edu/esb_facpub/101
- Borm, Menq 1991: doi 10.1177/027836499101000106
- Hoffmann i in. 2010: doi 10.1109/TAMD.2010.2086454 ; Hersch i in. 2008: https://infoscience.epfl.ch/record/117918
- Rolf i in. 2010: doi 10.1109/TAMD.2010.2062511
- Lim 2026 (IK, liczba próbek): https://arxiv.org/abs/2605.23583 (nieczytane)
