# E27 — notatka literaturowa: struktura, ekstrapolacja, pamięć, eksperymenty

Data: 2026-12-18. Zakres: ok. 30 wywołań narzędzi (Lacuna, wyszukiwarka, dwa PDF-y).
Cel: sceptyczny przegląd. Nie dopisuję prac ani liczb, których nie widziałem.

## Legenda oznaczeń

- **[PEŁNY TEKST]** — przeczytałem tekst pracy (lub wskazane rozdziały).
- **[STRESZCZENIE]** — tylko abstrakt lub krótka karta pracy.
- **[ŹRÓDŁO WTÓRNE]** — streszczenie Lacuny, wyniki wyszukiwarki lub cytat w innej pracy. Liczby z takich źródeł trzeba sprawdzić w oryginale, zanim trafią do raportu.
- **[Z PAMIĘCI]** — w tej sesji nie otwierałem żadnego źródła. Praca na pewno istnieje, ale szczegółów nie sprawdziłem.

„Mac CPU w godzinach” oznacza moją ocenę, czy główny efekt da się odtworzyć na jednym komputerze bez GPU w kilka godzin. Nie wynika to z samych prac.

---

## 1. Granice ekstrapolacji sieci neuronowych

### Xu, Zhang, Li, Du, Kawarabayashi, Jegelka (ICLR 2021), „How Neural Networks Extrapolate: From Feedforward to Graph Neural Networks”, arXiv 2009.11848 — [PEŁNY TEKST, rozdz. 1–4; dodatków nie czytałem]
- **Wynik (twierdzenie 1).** Dwuwarstwowa sieć ReLU uczona w reżimie NTK zachowuje się poza danymi tak: wzdłuż każdego kierunku v od początku układu jej przewidywanie zbiega do funkcji liniowej, w tempie O(1/t). Autorzy podkreślają, że nie wynika to tylko ze skończonej liczby obszarów liniowych. Empirycznie linearyzacja zaczyna się *blisko* danych: R² dopasowania liniowego > 0,99, dla różnych głębokości, szerokości i szybkości uczenia.
- **Kiedy się udaje (lemat i twierdzenie 2).** Funkcję docelową **liniową** sieć ekstrapoluje dobrze, jeśli dane obejmują wszystkie kierunki. Wystarczy 2d punktów (baza ortogonalna i jej przeciwieństwo) albo rozkład, którego nośnik zawiera spójny zbiór przecinający każdy promień. Jeśli jedna współrzędna jest stała albo ograniczona do znaku, ekstrapolacja zawodzi nawet dla funkcji liniowej. Autorzy wprost porównują to z warunkiem identyfikowalności modelu liniowego (pełny rząd), tylko surowszym.
- **Inne funkcje aktywacji.** Sieć ekstrapoluje dobrze, gdy aktywacja „przypomina” funkcję docelową: tanh dla tanh, kwadrat dla kwadratu, ale tylko przy 2 warstwach.
- **Hipoteza dla GNN („linear algorithmic alignment”).** Ekstrapolacja działa, gdy nieliniowości wbudujemy w architekturę lub cechy wejściowe (np. agregacja min w najkrótszej ścieżce), tak że moduły MLP muszą nauczyć się tylko kroków liniowych. W najprostszym przypadku jest dowód (Graph NTK), resztę popierają eksperymenty.
- **Co dali ludzie.** Wybór architektury i cech, czyli właściwe nieliniowości. Autorzy sami piszą, że wymaga to wiedzy dziedzinowej albo szerokiego przeszukiwania modeli.
- **Ograniczenia.** Teoria dotyczy NTK i 2 warstw; reszta to obserwacje empiryczne. Nie obejmuje sieci uczonych poza reżimem NTK ani modeli z normalizacją, ograniczonym wyjściem itp.
- **Mac CPU w godzinach:** tak. Eksperymenty z MLP na funkcjach niskowymiarowych trwają minuty.
- **Znaczenie dla E27.** Dla przewidywania pozycji końcówki z kątów stawów (funkcja ograniczona i okresowa) czysty MLP z ReLU poza zakresem danych przechodzi w funkcję liniową, a prawdziwa funkcja nie rośnie. **Błąd powinien więc rosnąć mniej więcej liniowo z odległością od danych.** Taki kształt pasuje do opisu w poście Alloy Robotics („+55 mm na każde 100 mm”). Samego posta nie weryfikowałem. Ta zgodność to hipoteza do sprawdzenia, a nie potwierdzenie.

### Haley i Soloway (1992), „Extrapolation limitations of multilayer feedforward neural networks”, IJCNN, t. 4, s. 25–30 — [ŹRÓDŁO WTÓRNE: tylko metadane i cytat u Xu i in.]
Wczesna demonstracja, że MLP źle ekstrapolują proste wielomiany. Treści nie czytałem.

### Barnard i Wessels (1992), „Extrapolation and interpolation in neural network classifiers”, IEEE Control Systems 12(5):50–53, doi 10.1109/37.158898 — [ŹRÓDŁO WTÓRNE: streszczenie z wyszukiwarki]
Teza: dziwne zachowanie MLP w diagnostyce wynika z niedopasowania metody do zadania (zadanie wymaga ekstrapolacji), a nie z wady samej sieci.

---

## 2. Regresja symboliczna i odkrywanie równań

### Schmidt i Lipson (2009), „Distilling Free-Form Natural Laws from Experimental Data”, Science 324:81–85, doi 10.1126/science.1165893 — [PEŁNY TEKST artykułu; materiałów uzupełniających (SOM) nie czytałem]
- **Co odkryto.** Z nagrań ruchu (oscylator na torze powietrznym z 1 i 2 masami, wahadło, wahadło podwójne) wyprowadzono hamiltoniany, lagranżjany, równania ruchu i równanie okręgu (rozmaitość położeń wahadła).
- **Co dali ludzie** (artykuł mówi „bez wiedzy o fizyce”, ale lista jest długa):
  - zmienne (kąty, prędkości; prędkości i przyspieszenia obliczone numerycznie);
  - zestaw cegiełek {+, −, ×, ÷, sin, cos, stałe};
  - kryterium nietrywialności, czyli zgodność stosunków pochodnych cząstkowych par zmiennych;
  - decyzja, *jakie zmienne podać*: same położenia dają rozmaitość, z prędkościami wychodzi energia, z przyspieszeniami równanie ruchu;
  - **ręczny wybór** końcowego równania z listy ok. 10 kandydatów na froncie Pareto (dokładność kontra złożoność).
- **Dane i obliczenia.** Od kilku minut (oscylator) do 30 godzin (wahadło podwójne) na 32 rdzeniach. Zasiew terminami z prostszych układów skrócił czas z 30–40 h do 7–8 h. Na danych bez szumu potrzeba było ok. 1/10 obliczeń.
- **Kluczowa obserwacja dla E27 — zależność od zakresu danych.** Na samych danych chaotycznych (wysoka energia) algorytm „utknął” na przybliżonym zachowaniu momentu pędu. Na samych wolnych drganiach w fazie utknął na przybliżeniu małych kątów. Dopiero połączenie obu zestawów dało dokładne prawo. To bezpośredni dowód, że **nawet przy właściwym języku to nośnik danych rozstrzyga, które prawo da się zidentyfikować.**
- **Uogólnienie.** Mierzone na odłożonych danych tym samym kryterium pochodnych. Testu ekstrapolacji poza zakres stanów nie było.
- **Krytyka.** Hillar i Sommer, komentarz (arXiv 1210.7273), twierdzą, że kryterium dopasowania ma problem z płaską funkcją przystosowania [ŹRÓDŁO WTÓRNE, komentarza nie czytałem].
- **Mac CPU w godzinach:** dla oscylatora tak, dla wahadła podwójnego raczej nie (nawet z PySR; to moja ocena).

### Udrescu i Tegmark, „AI Feynman: a physics-inspired method for symbolic regression”, Science Advances 2020, doi 10.1126/sciadv.aay2631, arXiv 1905.11481 — [ŹRÓDŁO WTÓRNE: karta Lacuny]
- **Metoda.** Rekurencyjnie: analiza wymiarowa, sieć jako interpolator do wykrywania symetrii i separowalności, potem dopasowanie wielomianu i przeszukiwanie siłowe.
- **Wyniki.** 100/100 równań z Wykładów Feynmana i 90% z 20 „bonusowych”; Eureqa odpowiednio 71% i 15%. Dla prostych równań wystarczało ok. 10 punktów, dla trudnych do 10⁶ punktów, żeby nauczyć sieć.
- **Co dali ludzie.** **Jednostki fizyczne** zmiennych (analiza wymiarowa), wybór zmiennych, zestaw operatorów. Dane są bezszumowe lub lekko zaszumione (do 10⁻⁴ szumu względnego), próbkowane gęsto z równań, a nie zebrane eksperymentem.
- **Ograniczenie.** Benchmark to znane równania o niskiej złożoności. Nie jest to test odkrywania z danych zebranych przez robota.

### Cranmer, „Interpretable Machine Learning for Science with PySR and SymbolicRegression.jl”, arXiv 2305.01582 (2023) — [ŹRÓDŁO WTÓRNE: karta Lacuny]
Algorytm ewolucyjny z wieloma populacjami, upraszczaniem wyrażeń i optymalizacją stałych (BFGS). Na benchmarku EmpiricalBench odtworzył 7/9 historycznych praw; nie poradził sobie z prawem Plancka i wzorem Rydberga. Ludzie dają operatory i zmienne. **Mac CPU:** tak, dla 2–4 zmiennych w minutach (moja ocena; PySR działa na CPU).

### Brunton, Proctor, Kutz (2016), „Discovering governing equations from data by sparse identification of nonlinear dynamical systems” (SINDy), PNAS 113(15):3932–3937, doi 10.1073/pnas.1517384113 — [STRESZCZENIE]
Regresja rzadka na bibliotece funkcji kandydujących, przy założeniu, że dynamika ma mało członów. Testy: oscylatory, Lorenz, ślad wirowy. **Ludzie dają bibliotekę funkcji**, a pochodne liczy się z danych. To w praktyce zmienia pytanie „czy odkryje strukturę” w pytanie „czy struktura jest w bibliotece”. **Mac CPU:** tak, sekundy.

---

## 3. Sieci grafowe dla fizyki

### Battaglia i in. (NeurIPS 2016), „Interaction Networks for Learning about Objects, Relations and Physics”, arXiv 1612.00222 — [STRESZCZENIE]
Graf obiektów i relacji, w którym te same funkcje działają dla każdej pary. Uogólnia na inną liczbę obiektów. **Graf (kto z kim oddziałuje) podają ludzie.**

### Sanchez-Gonzalez i in. (ICML 2018), „Graph Networks as Learnable Physics Engines for Inference and Control”, arXiv 1806.01242 — [ŹRÓDŁO WTÓRNE: karta Lacuny]
- Węzły to człony, krawędzie to stawy. Model uczony na pływaku o 3–9 członach przewidywał ruch pływaka o 15 członach bez douczania. Rekurencyjny GN z krótkiego fragmentu ruchu wnioskuje ukryte parametry (identyfikacja w przestrzeni ukrytej). Sterowanie MPC przez gradient.
- **Co dali ludzie:** graf ciała (topologię).
- **Ograniczenia:** przewaga GN jest mała dla ciał bez powtarzalnych części (Cheetah); błędy narastają w długich przewidywaniach.
- **Znaczenie dla E27.** Uogólnienie „na więcej członów” to uogólnienie *kombinatoryczne* (poziom L2), a nie ekstrapolacja w przestrzeni kątów. Bierze się ze współdzielenia funkcji, czyli z założonej przez człowieka struktury.

### Sanchez-Gonzalez i in. (ICML 2020), „Learning to Simulate Complex Physics with Graph Networks”, arXiv 2002.09405 — [ŹRÓDŁO WTÓRNE]
Symulator GNS na cząstkach. Uogólnia na sceny z ok. 34× większą liczbą cząstek i dłuższe przebiegi. Uczony przy szumie dodawanym do wejść, żeby długie przewidywania były stabilne. Uogólnienie wynika z lokalności i niezmienniczości względem przesunięć, które zaprojektowali ludzie. **Mac CPU:** pełne zbiory danych nie, małe 2D być może.

### Cranmer i in. (NeurIPS 2020), „Discovering Symbolic Models from Deep Learning with Inductive Biases”, arXiv 2006.11287 — [ŹRÓDŁO WTÓRNE]
- GN z wąskim gardłem lub karą L1 na komunikatach. Komunikaty okazują się liniowymi przekształceniami sił, a regresja symboliczna na funkcji krawędzi odzyskuje prawa siły (1/r, 1/r², sprężyny).
- **Najważniejsze:** wyodrębnione wzory symboliczne uogólniają poza rozkład lepiej niż sama sieć.
- **Ludzie dają:** strukturę grafu, rozkład na „siły” i „węzły”, wymiar komunikatu oraz operatory dla regresji symbolicznej.
- **Mac CPU:** układ 4–8 cząstek w 2D tak (moja ocena).

---

## 4. Znana struktura fizyczna i modele własnego ciała (najbliższe pytaniu E27)

### Lutter, Ritter, Peters (ICLR 2019), „Deep Lagrangian Networks” (DeLaN), arXiv 1907.04490 — [ŹRÓDŁO WTÓRNE: karta Lacuny]
- Sieć ma kształt równania Eulera–Lagrange’a: osobne wyjścia na macierz bezwładności H = LLᵀ (dodatnio określona z konstrukcji) i grawitację. Model uczy się z całkowitego momentu siły, a mimo to rozdziela składnik bezwładnościowy, Coriolisa i grawitacyjny.
- Według streszczenia przy prędkościach wyższych niż w treningu błąd DeLaN pozostaje mały, a MLP rośnie. Dokładnego czynnika (karta podaje ok. 2×) **nie sprawdziłem**.
- Na prawdziwym WAM gorzej modeluje tarcie i sprężystość linek, bo struktura zakłada sztywne ciało.
- **Ludzie dają:** postać równań mechaniki.
- **Mac CPU:** tak, dla 2 stawów.

### Bongard, Zykov, Lipson (2006), „Resilient Machines Through Continuous Self-Modeling”, Science 314:1118–1121, doi 10.1126/science.1133687 — [PEŁNY TEKST]
(Uwaga: jedno źródło w wyszukiwarce podawało doi …1131412, ale ten numer należy do poprzedzającego artykułu o neandertalczykach.)
- **Robot.** Czworonóg z 8 silnikami, 8 czujnikami kąta i 2 czujnikami nachylenia. Model własny powstaje tylko z orientacji korpusu.
- **Pętla:** wykonaj akcję → wygeneruj **15 kandydujących modeli siebie** (optymalizacja stochastyczna) → wybierz akcję, przy której **modele najbardziej się różnią w przewidywaniach** (query-by-committee, Seung, Opper, Sompolinsky 1992) → powtórz. **16 akcji fizycznych.** Potem najlepszy model służy do syntezy chodu.
- **Wyniki, n = 30 na wariant, ok. 250 tys. symulacji modelu na eksperyment:**
  - poprawna topologia: 43,3% przy wyborze akcji przez spór modeli, 23,3% przy 16 losowych akcjach, 26,7% przy losowych akcjach z naprzemiennym modelowaniem;
  - błąd modelu: 7,31 ± 1,22 cm kontra 9,62 i 9,7 cm;
  - po uszkodzeniu (skrócona noga, prawdziwe skrócenie 9,7 cm) błąd szacunku długości: 2,17 ± 0,55 cm kontra 5,60 i 4,55 cm.
- **Spór modeli jako sygnał.** Rozbieżność między modelami korelowała z prawdziwym błędem (Spearman 0,425, p < 0,02). Na tej podstawie wybrano „najlepszy” z 30 eksperymentów.
- **Co dali ludzie:**
  - przestrzeń modeli, czyli dowolne płaskie drzewo z 8 kończyn w jawnej symulacji fizycznej;
  - po uszkodzeniu **topologia zostaje zamrożona**, zmieniać wolno tylko długości;
  - przestrzeń akcji (zadane kąty);
  - sygnał zmiany: „nieoczekiwane wzorce czujników albo sygnał zewnętrzny”. Mechanizmu wykrywania zmiany nie opisano dokładnie.
- **Ograniczenia.** Przy wyborze akcji przez spór modeli nadal ponad połowa eksperymentów kończy się złą topologią. Chód przeniesiony z modelu na robota był gorszy niż przewidywał model. Brak testu przewidywań dla ruchów spoza próbki.
- **Mac CPU:** wariant w MuJoCo/symulacji jest odtwarzalny w godzinach; fizycznego robota nie ma.
- **Znaczenie dla E27:** to najbliższy poprzednik pytań P1–P3. **Mechanizm „wybierz ruch, który rozstrzyga między hipotezami o własnym ciele, i ponownie modeluj po uszkodzeniu” ma już 20 lat.**

### Martinez-Cantin, Lopes, Montesano (ICRA 2010; repozytorium arXiv 2402.06067), „Body Schema Acquisition through Active Learning” — [ŹRÓDŁO WTÓRNE: karta Lacuny]
- Parametry kinematyczne ramienia o 6 i 12 stopniach swobody szacuje rekursywna metoda najmniejszych kwadratów (RLS). Następną konfigurację wybiera kryterium A-optymalne (spadek śladu kowariancji), optymalizowane globalnie metodą DIRECT.
- Na robocie Baltazar podejście aktywne zbiegło w < 80 iteracjach, pasywne RLS w ok. 600, a metody gradientowe nie zbiegły po 2000. **Liczby do sprawdzenia w oryginale.**
- Najtrudniejsze do zidentyfikowania są stawy nadgarstka, bo słabo wpływają na położenie końcówki.
- **Ludzie dają:** parametryzację łańcucha kinematycznego.
- **Mac CPU:** tak.

### Sturm, Plagemann, Burgard (2009), „Body schema learning for robotic manipulators from visual self-perception” (J. Physiology–Paris) — [ŹRÓDŁO WTÓRNE: wyniki wyszukiwarki]
Strukturę kinematyczną (sieć bayesowska) uczy się od zera, a zależności opisują procesy gaussowskie. Zmianę ciała (uszkodzenie, wymianę narzędzia) wykrywa niezgodność przewidywań z obserwacją. Według wersji rozdziałowej metoda **lokalizuje błędną część modelu i wymienia tylko ją.** To już jest „wykrycie, której zależności model nie rozumie”.

### Kwiatkowski i Lipson (2019), „Task-agnostic self-modeling machines”, Science Robotics — [ŹRÓDŁO WTÓRNE: komunikaty prasowe]
Ramię o 4 stopniach swobody, ok. 1000 losowych trajektorii po 100 punktów, sieć głęboka. Zgodność modelu z robotem ok. 4 cm. Chwytanie i odkładanie: 44% w pętli otwartej, 100% w zamkniętej. Ponowne uczenie po wymianie części na zdeformowaną. **Liczby tylko z materiałów prasowych.**

### Chen, Kwiatkowski, Vondrick, Lipson (2022), „Full-Body Visual Self-Modeling of Robot Morphologies”, Science Robotics 7(68), doi 10.1126/scirobotics.abn1944, arXiv 2111.06389 — [STRESZCZENIE]
Model zajętości przestrzeni zależny od stanu stawów, dokładność ok. 1% przestrzeni roboczej. Wykrywa, lokalizuje i kompensuje uszkodzenia. Do tego 5 kamer.

### Cully, Clune, Tarapore, Mouret (2015), „Robots that can adapt like animals”, Nature 521:503–507, arXiv 1407.3501 — [STRESZCZENIE + materiały prasowe]
Mapa zachowań i ich skuteczności, policzona wcześniej w symulacji. Po uszkodzeniu proces gaussowski i optymalizacja bayesowska znajdują działający chód w < 2 min prób. Liczba ok. 13 000 chodów pochodzi z wiadomości „Nature”, nie z samej pracy. **Ludzie dają** wymiary opisu zachowań i symulator. Adaptacja odbywa się w przestrzeni wcześniej przygotowanych zachowań, bez modelu ciała.

### Najnowsze, tylko do sprawdzenia nowości — [ŹRÓDŁO WTÓRNE: karty Lacuny]
- „Teaching Robots to Build Simulations of Themselves” (arXiv 2311.12151; Nature Machine Intelligence 2025). Model morfologii i kinematyki z obrazu w lustrze, adaptacja do zmian.
- „Learning What Matters: Adaptive Information-Theoretic Objectives for Robot Exploration” (QOED, arXiv 2605.12084, 2026):
  - z macierzy informacji Fishera wyznacza podprzestrzeń **identyfikowalnych** parametrów fizycznych;
  - pozostałe parametry traktuje jako zakłócające, przez dopełnienie Schura;
  - nagradza ruchy dające informację tylko o parametrach krytycznych;
  - pokazuje, że w modelach 26 robotów informacja skupia się w kilku parametrach;
  - **ludzie dają** jawną parametryzację fizyczną.
- „Active Embodiment Identification with Reinforcement Learning for Legged Robots” (arXiv 2605.08020, 2026). Polityka uczy się ruchów, które ujawniają masę, bezwładność i zakresy stawów.

---

## 5. Przyczynowość, identyfikowalność, obiekty, kompozycyjność

### Schölkopf i in. (2021), „Toward Causal Representation Learning”, Proc. IEEE, arXiv 2102.11107 — [ŹRÓDŁO WTÓRNE]
- Zasada niezależnych mechanizmów i hipoteza **rzadkiej zmiany mechanizmów** (Sparse Mechanism Shift): interwencja zmienia zwykle niewiele mechanizmów.
- Z samych danych obserwacyjnych odzyskanie zmiennych przyczynowych jest na ogół **niemożliwe** bez założeń indukcyjnych albo interwencji.
- Zalecają uczenie interaktywne, w którym agent sam interweniuje.
- To przegląd i program badań; własnych twierdzeń o identyfikowalności nie dowodzi.

### Locatello i in. (ICML 2019), „Challenging Common Assumptions in the Unsupervised Learning of Disentangled Representations”, arXiv 1811.12359 — [STRESZCZENIE]
Twierdzenie o niemożliwości: bez założeń indukcyjnych o modelu i danych nienadzorowane rozplątanie czynników jest nieidentyfikowalne. Do tego duże badanie empiryczne.

### Khemakhem, Kingma, Monti, Hyvärinen (AISTATS 2020), „Variational Autoencoders and Nonlinear ICA: A Unifying Framework”, arXiv 1907.04809 — [STRESZCZENIE]
Ze zmienną pomocniczą (np. kontekstem lub interwencją), od której zależy rozkład zmiennych ukrytych, model staje się identyfikowalny z dokładnością do prostych przekształceń. Klasyczny wynik o nieidentyfikowalności nieliniowego ICA bez dodatkowych założeń: Hyvärinen i Pajunen (1999), Neural Networks [Z PAMIĘCI].

### Obiekty i kompozycyjność — [Z PAMIĘCI, nie sprawdzałem w tej sesji]
- Modele świata złożone z obiektów (np. C-SWM, Kipf i in., ICLR 2020).
- Testy kompozycyjnego uogólnienia (np. SCAN, Lake i Baroni, ICML 2018).
- Wspólny wniosek: uogólnienie na nowe kombinacje działa tylko wtedy, gdy podział na części i współdzielenie funkcji wbudowano w architekturę.
- Przed cytowaniem w raporcie trzeba to sprawdzić.

---

## 6. Wzmocnienie (empowerment) i informacja jako motywacja

- **Klyubin, Polani, Nehaniv (2005), „Empowerment: a universal agent-centric measure of control”, IEEE CEC 2005, s. 128–135 — [ŹRÓDŁO WTÓRNE: wyszukiwarka i repozytorium]**
  - Empowerment to pojemność kanału od akcji do przyszłych odczytów czujników agenta. Miara nie zależy od zadania.
  - Mierzy *zasięg wpływu*, a nie *wiedzę o modelu*. Duży empowerment nie oznacza dobrego modelu ciała, a ruch maksymalizujący empowerment nie musi być ruchem rozstrzygającym między hipotezami.
- **Mohamed i Rezende (NeurIPS 2015), „Variational Information Maximisation for Intrinsically Motivated RL”, arXiv 1509.08731 — [STRESZCZENIE]**
  Wariacyjne dolne ograniczenie informacji wzajemnej pozwala liczyć empowerment w przestrzeniach ciągłych.

---

## 7. Bayesowskie planowanie eksperymentów, rozróżnianie modeli, aktywne uczenie dynamiki

### Rainforth, Foster, Ivanova, Bickford Smith (2023), „Modern Bayesian Experimental Design”, Statistical Science, arXiv 2302.14545 — [PEŁNY TEKST, rozdz. 1–3.1]
- **Oczekiwany przyrost informacji (EIG):** EIG(ξ) = E_{p(θ)p(y|θ,ξ)}[log p(y|θ,ξ) − log p(y|ξ)]. To informacja wzajemna między wynikiem y a parametrem θ (Lindley 1956).
- Wersja adaptacyjna: EIG(ξ_t | h_{t−1}) z rozkładem a posteriori w miejsce a priori.
- θ nie musi być parametrem. Może to być dowolna wielkość, w tym przyszłe przewidywania (EPIG) albo **indeks modelu**. Rozróżnianie modeli jest więc szczególnym przypadkiem.
- Estymator zagnieżdżonego Monte Carlo ma błąd średniokwadratowy O(a/N + b/M²), najwyżej O(C^{−2/3}) przy budżecie C.
- **Uczciwe zastrzeżenie autorów:** skuteczność zależy od tego, czy model zgadza się z rzeczywistością. Przy złym modelu heurystyki bywają lepsze.
- **Mac CPU:** tak, dla małych modeli.

### Lindley (1956), „On a measure of the information provided by an experiment”, Ann. Math. Statist. — [ŹRÓDŁO WTÓRNE: cytowany u Rainfortha jako źródło EIG]

### Box i Hill (1967), „Discrimination among mechanistic models”, Technometrics 9:57–71 — [ŹRÓDŁO WTÓRNE]
Pomiar wybiera się tak, żeby zmaksymalizować (górne ograniczenie) oczekiwaną zmianę entropii Shannona rozkładu a posteriori **nad modelami**. To 1967 rok: wybór eksperymentu, który rozstrzyga, który mechanizm jest prawdziwy.

### Atkinson i Fedorov (1975), Biometrika 62:57–70 i 62:289–303 — [ŹRÓDŁO WTÓRNE]
Kryterium T-optymalności: plan maksymalizuje sumę kwadratów braku dopasowania modelu konkurencyjnego. Dotyczy dwóch modeli i wielu modeli.

### Buisson-Fenet, Solowjow, Trimpe (2020), „Actively Learning Gaussian Process Dynamics”, L4DC, arXiv 1911.09946 — [ŹRÓDŁO WTÓRNE]
Sterowanie wybiera się tak, żeby zmaksymalizować informację o modelu GP, przy ograniczeniu, że układ trzeba fizycznie doprowadzić do stanu: horyzont kroczący albo „zaplanuj i wykonaj”. Testy: wahadło, dwuczłonowe ramię, podwójne wahadło na wózku, monocykl, Half-Cheetah. Metody łączne pokrywają przestrzeń lepiej niż sygnały losowe i podejście zachłanne. Konkretne liczby z karty Lacuny pomijam, bo ich nie sprawdziłem. **Mac CPU:** tak, dla małych układów.

### Rozbieżność zespołu modeli
- Seung, Opper, Sompolinsky (COLT 1992), query-by-committee [ŹRÓDŁO WTÓRNE: cytat u Bongarda].
- Pathak, Gandhi, Gupta (ICML 2019), „Self-Supervised Exploration via Disagreement” [STRESZCZENIE].
- MAX (Shyam i in. 2019) i Plan2Explore (Sekar i in. 2020) [Z PAMIĘCI].
- BALD (Houlsby i in. 2011) [ŹRÓDŁO WTÓRNE: cytowany u Rainfortha].

---

## 8. Ciągłe uczenie, zapominanie i szybka adaptacja

- **Kirkpatrick i in. (2017), EWC, PNAS [Z PAMIĘCI].** Kara kwadratowa ważona informacją Fishera chroni parametry ważne dla starych zadań. Zakłada, że stare zadanie jest *wciąż prawdziwe*. Przy zmianie ciała stary model jest *fałszywy* dla nowego ciała, więc „ochrona” starej wiedzy jest wtedy błędem.
- **van de Ven, Tuytelaars, Tolias (2022), „Three types of incremental learning”, Nature Machine Intelligence, doi 10.1038/s42256-022-00568-3 — [ŹRÓDŁO WTÓRNE]**
  - Trzy scenariusze: zadanie znane w teście, domena się zmienia, dochodzą nowe klasy.
  - Regularyzacja parametrów (EWC, SI) zawodzi w scenariuszu z nowymi klasami.
  - **Powtarzanie starych danych (replay) jest najodporniejsze.** Prosty bufor przykładów często wygrywa ze złożonymi metodami.
  - Zmiana ciała przy tym samym wyjściu to najbliżej scenariusz „domena się zmienia”.
- **Nagabandi, Clavera, Liu, Fearing, Abbeel, Levine, Finn (ICLR 2019), „Learning to Adapt in Dynamic, Real-World Environments through Meta-Reinforcement Learning” (GrBAL/ReBAL), arXiv 1803.11347 — [ŹRÓDŁO WTÓRNE]**
  - Model dynamiki uczony meta-uczeniem tak, żeby **ostatnie M kroków** wystarczyło do dopasowania go (gradientem albo przez RNN) i przewidzenia następnych K kroków.
  - Adaptacja do urwanej nogi, nachylenia i ładunku na prawdziwym sześcionogu.
  - Autorzy wskazują kompromis: za małe M to za mało informacji, za duże M obejmuje już nieaktualny kontekst.
  - **To bezpośredni odpowiednik „ostatnie 5 lepsze niż wszystkie”.**
- **Nagabandi, Finn, Levine (ICLR 2019), „Deep Online Learning via Meta-Learning: Continual Adaptation for Model-Based RL” (MOLe), arXiv 1812.07671 — [ŹRÓDŁO WTÓRNE]**
  - Mieszanina modeli-ekspertów z procesem chińskiej restauracji: nowy ekspert powstaje, gdy dane nie pasują, a stary wraca, gdy wraca warunek.
  - **Jeden model ciągle douczany na najnowszych danych przeuczał się do ostatnich zmian i zapominał stary stan.** Mieszanina utrzymywała oba stany.
  - Według karty: ok. 200% wyższa nagroda niż ciągła adaptacja przy okulałym sześcionogu (do sprawdzenia).
- **Zintgraf i in. (ICML 2019), CAVIA, arXiv 1810.03642 — [STRESZCZENIE]**
  Adaptowane są tylko parametry kontekstu (mały wektor), sieć pozostaje wspólna. Mniej przeuczenia niż w MAML.
- **Kumar, Fu, Pathak, Malik (RSS 2021), RMA, arXiv 2107.04034 — [ŹRÓDŁO WTÓRNE]**
  - W symulacji koder ściska uprzywilejowane parametry (tarcie, masa, …) do wektora z. Moduł adaptacji przewiduje z **z krótkiej historii** stanów i akcji.
  - Na prawdziwym robocie działa bez douczania. Długości historii nie sprawdziłem.
  - **Ludzie dają** listę zmiennych środowiska i ich zakresy w symulacji.
- **Dryf pojęć:**
  - Bifet i Gavaldà (SDM 2007), ADWIN: okno, które samo zmienia długość, z gwarancją fałszywych alarmów δ [ŹRÓDŁO WTÓRNE];
  - Gama, Žliobaitė, Bifet, Pechenizkiy, Bouchachia (2014), ACM Computing Surveys 46(4), przegląd [METADANE].
- **Ljung i Gunnarsson (1990), „Adaptation and tracking in system identification — a survey”, Automatica 26(1):7–21, doi 10.1016/0005-1098(90)90154-a — [METADANE]**
  Klasyczny przegląd kompromisu w śledzeniu zmiennych parametrów. Wzory w sekcji 10.2 wyprowadziłem sam (niżej). Z tą pracą ich nie porównywałem.

## 9. Wykrywanie zmiany

- **Page (1954), CUSUM, Biometrika [Z PAMIĘCI].**
  S_t = max(0, S_{t−1} + log p₁(x_t)/p₀(x_t)), alarm gdy S_t > h. Optymalny w sensie Lordena dla znanych rozkładów przed i po zmianie. Wymaga modelu „po zmianie” albo jego przybliżenia.
- **Adams i MacKay (2007), „Bayesian Online Changepoint Detection”, arXiv 0710.3742 — [ŹRÓDŁO WTÓRNE]**
  - Rozkład a posteriori długości bieżącego odcinka r_t liczony rekurencyjnie (r_t = r_{t−1}+1 albo 0) z funkcją hazardu. Po wykryciu zmiany niepewność przewidywań sama rośnie.
  - **Zakłada niezależność parametrów przed i po zmianie.** Nie wykorzystuje więc tego, że po zmianie ciała większość mechanizmów zostaje (rzadka zmiana mechanizmów).
  - Rozkład długości odcinka to zasadniczo **adaptacyjne okno pamięci**.
  - **Mac CPU:** tak.

---

## 10. Odpowiedzi na trzy pytania

### (1) Kiedy ekstrapolacja poza nośnik danych jest w ogóle możliwa — argument

**Ustawienie.**
- Mamy dane D = {(x_i, y_i)}, gdzie x_i ∈ S, a S to nośnik danych. Prawdziwa funkcja to g. Uczeń wybiera h z klasy H.
- Zbiór hipotez zgodnych z danymi (pomijamy szum): H_D = { h ∈ H : h(x) = g(x) dla x ∈ S }.
- Wartość w punkcie x* ∉ S jest **wyznaczona przez dane** wtedy i tylko wtedy, gdy wszystkie h ∈ H_D dają w x* tę samą wartość: g jest *identyfikowalna w x* w klasie H z nośnika S*.

**Wnioski.**

a) **Klasa bez ograniczeń (uniwersalne aproksymatory).** Dla każdej wartości c istnieje h ∈ H_D z h(x*) = c, więc dane nie wyznaczają niczego poza S. To, co sieć zwraca poza S, zależy wyłącznie od jej **niejawnej preferencji** (architektura, inicjalizacja, optymalizator). Dla ReLU i NTK jest to liniowość wzdłuż promieni (Xu i in.). Ekstrapolacja „wychodzi” tylko wtedy, gdy ta preferencja przypadkiem pasuje do g. Tak jest dla funkcji liniowych przy danych obejmujących wszystkie kierunki.

b) **Klasa parametryczna h_θ.** Potrzebne są trzy warunki naraz:
- **realizowalność:** g = h_{θ*} dla pewnego θ*, czyli właściwe założenie indukcyjne;
- **identyfikowalność z S:** jeśli h_θ = h_{θ*} na S, to h_θ(x*) = h_{θ*}(x*). Lokalnie odpowiada to temu, że gradient ∇_θ h(x*) leży w przestrzeni rozpiętej przez gradienty na S, tzn. w obrazie macierzy informacji Fishera I_S = Σ_{x∈S} ∇h ∇hᵀ. To warunek „dostatecznego pobudzenia” z identyfikacji systemów;
- **kontrolowane wzmocnienie błędu:** przy szumie σ² mamy Var ĥ(x*) ≈ σ² ∇h(x*)ᵀ I_S⁻¹ ∇h(x*). Ekstrapolacja jest *użyteczna*, gdy ta wielkość pozostaje mała, czyli gdy x* nie ma dużej „dźwigni” względem S.

c) **Przykład dla ramienia płaskiego o 2 członach.**
- Kinematyka prosta: p(q) = l₁[cos q₁, sin q₁] + l₂[cos(q₁+q₂), sin(q₁+q₂)]. Jest **liniowa względem (l₁, l₂)** przy cechach φ(q) = trygonometria sum kątów.
- Jeśli H = {θᵀφ(q)}, to dwie konfiguracje, w których macierz cech ma pełny rząd, wyznaczają l₁ i l₂. Przewidywanie jest wtedy poprawne w całej przestrzeni stawów.
- Błąd wynosi |φ(q*)ᵀ(θ̂−θ)| ≤ ‖φ(q*)‖·‖θ̂−θ‖, a ‖φ‖ jest ograniczone (sin i cos). **Błąd ekstrapolacji nie rośnie więc z odległością od danych w przestrzeni stawów.**
- MLP z ReLU na tym samym zadaniu daje (wg Xu) błąd rosnący mniej więcej liniowo z odległością. **To proste, przedrejestrowalne rozróżnienie: L3 „z odkrytą strukturą” daje płaski profil błędu względem odległości, L1 „interpolacja” daje rosnący.**

d) **Kto dostarcza klasę H?** Zawsze ktoś. W regresji symbolicznej to zestaw operatorów i zmienne (Schmidt i Lipson, AI Feynman, PySR, SINDy). W sieciach grafowych to graf i podział funkcji (Battaglia, Sanchez-Gonzalez, Cranmer). W DeLaN postać równań Lagrange’a. U Bongarda przestrzeń drzew z kończyn w symulatorze.
- „Odkrycie struktury” oznacza w praktyce **wybór z rodziny przygotowanej przez człowieka**, z preferencją prostoty.
- Prostota (front Pareto, kara L1, rzadkość) to *założenie a priori*, nie dowód. Schmidt i Lipson pokazali, że przy niepełnym nośniku prostsze przybliżone prawo (moment pędu, małe kąty) wygrywa z prawdziwym.

e) **Zmienne ukryte.** Bez dodatkowych założeń nieliniowe zmienne ukryte nie są identyfikowalne (Hyvärinen i Pajunen; Locatello i in.). Stają się identyfikowalne przy zmiennej pomocniczej lub interwencjach (Khemakhem i in.; Schölkopf i in.). **Robot ma tu przewagę, bo jego akcje są interwencjami.** To jednak nie zastępuje warunku realizowalności.

**Podsumowanie.** Ekstrapolacja jest możliwa ⇔ (prawdziwy mechanizm należy do rozważanej klasy) ∧ (dane z S rozróżniają wszystkie hipotezy z tej klasy, które różnią się w x*) ∧ (wariancja estymatora w x* jest mała). Pierwszy warunek dostarcza człowiek albo przeszukiwanie po przygotowanej przez człowieka rodzinie. Drugi i trzeci warunek zależą od wyboru danych, a ten może należeć do robota.

### (2) Krótkie okno a pełna pamięć po nagłej zmianie

**Dowody z literatury (jakościowe).**
- GrBAL/ReBAL adaptuje się na ostatnich M krokach. Autorzy opisują kompromis wyboru M.
- MOLe: pojedynczy model douczany na najnowszych danych przeuczał się do ostatnich zmian i zapominał stary stan. Mieszanina modeli z rozpoznawaniem stanu była lepsza **gdy stany wracają**.
- RMA: krótka historia wystarcza, *gdy* przestrzeń możliwych zmian jest niskowymiarowa i przygotowana w symulacji.
- ADWIN i Adams–MacKay: długość okna należy wyznaczać z danych, a nie ustalać z góry.
- Przegląd van de Vena: w uczeniu ciągłym powtarzanie starych danych wygrywa z regularyzacją. Dotyczy to jednak sytuacji, w których stara wiedza nadal obowiązuje.

**Wzory** (wyprowadziłem sam dla modelu y_t = θ_t x_t + e_t; Var e = σ², E x² = r; dla p parametrów σ²/r zastępuje się σ² tr(R⁻¹)). Skok o Δ następuje w chwili τ. Mamy n₁ próbek sprzed zmiany i k próbek po niej.

- **Pełna pamięć (zwykłe MNK):**
  - obciążenie = n₁Δ/(n₁+k);
  - MSE_full(k) ≈ (n₁/(n₁+k))² Δ² + σ²/((n₁+k) r).
  - Obciążenie maleje tylko jak 1/k. Żeby spadło poniżej ε, trzeba k ≈ n₁Δ/ε próbek po zmianie, czyli **im dłuższa historia, tym wolniejsza adaptacja.**
- **Okno długości W, dla k ≥ W:**
  - MSE_win = σ²/(W r), bez obciążenia;
  - dla k < W: ((W−k)/W)² Δ² + σ²/(W r).
- **Wykładnicze zapominanie λ (RLS), μ = 1−λ:**
  - MSE(k) ≈ λ^{2k} Δ² + σ²(1−λ)/((1+λ) r) ≈ λ^{2k} Δ² + μσ²/(2r);
  - efektywna długość pamięci ≈ 1/μ.
- **Wariant z dryfem (θ_t = θ_{t−1} + w_t, Var w = q), stan ustalony:**
  - MSE ≈ σ²(1−λ)/((1+λ) r) + q λ²/(1−λ²) ≈ **μσ²/(2r) + q/(2μ)**;
  - optimum μ* = √(q r)/σ, przy którym MSE* ≈ σ√(q/r);
  - pierwszy człon to wariancja (rośnie, gdy pamięć jest krótka), drugi to opóźnienie, czyli obciążenie (rośnie, gdy pamięć jest długa).
- **Kiedy okno wygrywa z pełną pamięcią** (dla n₁ ≫ k ≥ W): mniej więcej gdy **Δ² > σ²/(W r)**, czyli gdy skok jest większy od błędu standardowego okna.

**Wnioski dla FLOWER („ostatnie 5 lepsze niż wszystkie”).**
- Wynik jest *oczekiwany* w reżimie, w którym dominuje obciążenie (duży skok, mały szum).
- Nie mówi nic ogólnego o pamięci.
- **Warunek identyfikowalności:** okno W może zidentyfikować najwyżej W wolnych parametrów (w modelu liniowym potrzeba W ≥ p). Jeśli 5 próbek wystarczyło, to zmiana musiała leżeć w podprzestrzeni o wymiarze ≤ 5. Mogło też być tak, że planer korzystał tylko z informacji lokalnej, albo że uprzednia inicjalizacja (stare parametry) działała jak silny rozkład a priori. **To trzeba sprawdzić, zanim uznamy okno za mechanizm.**
- **Pełna pamięć z jawną zmienną stanu/kontekstu dominuje oba warianty**, gdy stany wracają i da się je rozpoznać (CAVIA, RMA, MOLe). Wtedy stare dane nie obciążają estymaty, bo należą do innego kontekstu.

### (3) Czy „wykryj zależność, której jeszcze nie rozumiem, i wybierz działania, żeby ją odkryć” to standard?

**Tak, w wielu wersjach od dawna:**
- EIG Lindleya (1956);
- rozróżnianie mechanistycznych modeli przez entropię nad modelami (Box i Hill 1967) i T-optymalność (Atkinson i Fedorov 1975);
- query-by-committee (1992);
- **robot wybierający ruch maksymalizujący spór między 15 modelami własnego ciała, także po uszkodzeniu (Bongard i in. 2006)**;
- aktywne uczenie schematu ciała kryterium A-optymalnym (Martinez-Cantin i in. 2010);
- lokalizacja niezgodnej części modelu ciała (Sturm i in. 2009);
- aktywne uczenie dynamiki GP (Buisson-Fenet i in. 2020);
- rozbieżność zespołu modeli w RL (Pathak i in. 2019);
- **wyznaczanie, które parametry są identyfikowalne, i kierowanie eksploracji tylko na nie (QOED, 2026)**.

**Czego nie znalazłem** (przy tym budżecie wyszukiwania; nie jest to dowód, że tego nie ma):

a) **Rozróżnianie na poziomie klasy hipotez z miarą ekstrapolacji.** Chodzi o wybór eksperymentów, które rozstrzygają między *rodzinami* modeli (np. MLP, łańcuch kinematyczny, wzór symboliczny), oceniany błędem poza nośnikiem (profil błędu względem odległości), a nie błędem w obrębie danych. Bongard rozróżniał topologie, ale w przestrzeni przygotowanej przez człowieka i bez testu L3.

b) **Uczciwy pomiar względem budżetu.** Liczba prób do kryterium L3 i L4 dla wariantów losowy / spór modeli / EIG / EIG po podprzestrzeni identyfikowalnej, przy równym budżecie fizycznych akcji i wielu ziarnach, z prerejestracją. U Bongarda przewaga aktywnego wyboru była umiarkowana (43% kontra 23–27%, n = 30, jedna konfiguracja).

c) **Połączenie z decyzją o pamięci.** Wykrywa się zmianę, wskazuje, którego mechanizmu dotyczy (hipoteza rzadkiej zmiany mechanizmów), i zapomina *tylko* ten mechanizm, z pomiarem pogorszenia starszych zdolności (por. E26.1C). Adams–MacKay zakłada pełną niezależność przed i po zmianie, a MOLe przełącza całe modele.

**Uczciwa ocena.** Sam mechanizm nie jest nowy. Ewentualny wkład E27 to **pomiar granic poziomów L0–L5** w jednym ciele i jednym budżecie, łącznie z wynikami negatywnymi. Nie twierdzimy, że wynaleziono aktywne samomodelowanie.

---

## 11. Źródła otwarte w tej sesji

- Xu i in.: https://lacuna.tiptreesystems.com/work/how-neural-networks-extrapolate-from-feedforward-to-graph (tekst LaTeX, rozdz. 1–4)
- Rainforth i in.: https://lacuna.tiptreesystems.com/work/modern-bayesian-experimental-design (rozdz. 1–3.1)
- Bongard, Zykov, Lipson (PDF, pełny tekst): https://static.ias.edu/pitp/archive/2012files/Resilient_Machines%28Science06%29.pdf
- Schmidt i Lipson (PDF, pełny tekst): https://faculty.washington.edu/morgansn/pmwiki/uploads/Site/schmidt-science2009.pdf
- Karty Lacuny: AI Feynman, PySR, DeLaN, GNS 2020, GN 2018, Cranmer 2020, Schölkopf 2021, Buisson-Fenet 2020, GrBAL/ReBAL, MOLe, RMA, van de Ven 2022, Adams–MacKay, Martinez-Cantin 2010, QOED 2026, Locatello 2019, Khemakhem 2020, Battaglia 2016, CAVIA, Mohamed–Rezende, Pathak 2019.
- Wyszukiwarka (metadane i streszczenia): SINDy (PMC/arXiv 1509.03580), Klyubin 2005 (repozytorium Herts), Haley–Soloway i Barnard–Wessels, Box–Hill i Atkinson–Fedorov, Cully 2015 (arXiv 1407.3501), Kwiatkowski–Lipson 2019 (Columbia), Chen 2022 (arXiv 2111.06389), Sturm 2009 (TUM), ADWIN i Gama 2014, Ljung–Gunnarsson 1990.
