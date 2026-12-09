# Czy robot może się uczyć bez sędziego? Rejestr mechanizmów i ich granic

Stan wiedzy: grudzień 2026. Notatka badawcza (tylko literatura, nic nie uruchamiano). Kontekst: jedno tanie ramię SO-101, wolny planista językowy (co kilka sekund), szybka pętla percepcji (10–30 Hz). Pytanie użytkownika: „czy model może się rozwijać nawet bez sędziego?”.

**Co znaczy „sędzia”.** Sędzia to cokolwiek z zewnątrz, co ocenia próbę: detektor sukcesu, wyuczony model nagrody, człowiek dający punkty, model językowy mówiący „udało się / nie udało”. „Bez sędziego” znaczy: sygnał uczący bierze się z samych danych ruchu (co się stało po akcji), z fizyki albo z demonstracji, a nie z oceny.

**Etykiety.** [PEŁNY] = czytany pełny tekst lub właściwa tabela; [ABS] = samo streszczenie; [SNIPPET] = fragment z wyszukiwarki, niesprawdzony; [NOTATKA] = liczba przejęta z wcześniejszej notatki projektu (tam sprawdzona u źródła); [WNIOSEK] = moje rozumowanie; [PROPOZYCJA] = plan/próg wymyślony tu, nie z literatury; NIE ZNALAZŁEM = szukano, nie znaleziono.


## 0. Punkt wyjścia z projektu

- Raport `reports/Szybki model rozumienia otoczenia robota.md` stawia duże modele w roli **wolnych sędziów** (Fable 5.2 jako krytyk, V-JEPA 2-AC jako sędzia obrazu-celu, ~16 s na decyzję na RTX 4090) i zaleca, by sygnał do nauki chwytu brać **z czujników chwytaka**, bo najlepsi krytycy-modele uznają za udaną ok. 3 na 10 nieudanych akcji (Fable 5.2: 75 z 264; Opus 5.5: 77 z 264) [NOTATKA, AgentRoboCritic 2611.26613]. Ten raport pyta więc dalej: co da się zrobić, gdy nawet tego krytyka nie ma.
- Wcześniejsze notatki projektu: Doya 2000 — móżdżek = uczenie nadzorowane błędem, jądra podstawy = uczenie ze wzmocnieniem, kora = nienadzorowane; podział „rozmywa się” w nowszych pracach (Hull 2020) [NOTATKA, `bio_maszyneria_nerwowa_i_opoznienia.md`]. Tseng 2007: adaptacja sięgania zależy od móżdżku i jest napędzana „mismatch between predicted and actual sensory outcome” [NOTATKA, `biologia_zmiana_widoku.md`]. Izawa & Shadmehr 2011: przy dobrej informacji czuciowej zmienia się mapa percepcyjna i jest generalizacja; przy samej nagrodzie zmienia się tylko polityka, z wąską generalizacją [NOTATKA, `bio_uczenie_ruchu_u_doroslych.md`].

## 1. Przeetykietowanie po fakcie (hindsight relabeling): „to, co się stało, było celem”

**Zasada w prostych słowach.** Robot coś zrobił. Nikt nie mówi, czy dobrze. Ale każda trajektoria jest *udaną* demonstracją dojścia do stanu, w którym się skończyła. Wystarczy więc po fakcie wpisać „celem było to, co osiągnąłem” i uczyć się z tego jak z demonstracji. Nie trzeba sędziego, bo sukces jest prawdziwy z definicji. Trzeba za to umieć **opisać cel** (stan, obraz, położenie, zdanie) — i tu wraca pytanie o to, kto pisze opis.

### Rejestr

| Praca | Co robi bez sędziego | Liczby | Gdzie | Etykieta |
|---|---|---|---|---|
| **HER** — Andrychowicz i in. 2017 ([1707.01495](https://arxiv.org/abs/1707.01495)) | powtarza każde przejście z celami podmienionymi na stany osiągnięte później w tym samym epizodzie (strategia „future”, k = 4 dodatkowe cele) | DDPG bez HER „is unable to solve any of the tasks” (pchanie, przesuwanie, podnieś-i-połóż), z HER „solves all tasks almost perfectly”; polityka z symulacji na prawdziwym Fetchu: **2/5**, po dodaniu szumu Gaussa 1 cm do obserwacji **5/5** | symulacja + przeniesienie (pozycja pudełka z osobnej sieci CNN) | [PEŁNY] |
| **Play-LMP / Play-GCBC** — Lynch i in. 2019 ([1903.01973](https://arxiv.org/abs/1903.01973)) | „zabawa” z teleoperacji bez podziału na zadania i bez resetów; okno trajektorii → ostatnia klatka okna = cel; zwykłe uczenie nadzorowane | 18 zadań, średni sukces: BC na demonstracjach (stany) **70,3%**, Play-GCBC **77,9%**, Play-LMP **85,5%**; z pikseli: BC 66,5%, Play-GCBC **58,7%**, Play-LMP 69,4%; zabawa do **~7 h**, eksperci ~1,5 h (1800 demonstracji); zabawa pokrywa **~4×** więcej przestrzeni interakcji w tym samym czasie; polityki z zabawy odporniejsze na przesunięcia i „ponawiają aż do sukcesu” | **tylko symulacja**; zabawę wykonywał człowiek | [PEŁNY] |
| **GCSL** — Ghosh i in. 2019 ([1912.06088](https://arxiv.org/abs/1912.06088)) | iterowane: zbierz trajektorie obecną polityką → przeetykietuj na osiągnięty cel → naśladuj; bez demonstracji i bez funkcji wartości; dowód, że optymalizuje ograniczenie celu RL | wyniki w benchmarkach symulacyjnych | symulacja | [ABS] |
| **RIG** — Nair i in. 2018 ([1807.04742](https://arxiv.org/abs/1807.04742)) | robot „wyobraża” sobie cele z VAE (autoenkoder wariacyjny — sieć ściskająca obraz do kilku liczb), ćwiczy, przeetykietowuje cele; nagroda = odległość w przestrzeni VAE | prawdziwy Sawyer: sięganie z obrazu **~10 000 próbek ≈ 1 h**; pchanie krążka **~25 000 próbek** | prawdziwy robot | [PEŁNY] |
| **Skew-Fit** — Pong i in. 2019 ([1903.03698](https://arxiv.org/abs/1903.03698)) | jak RIG, ale cele losowane z „przekrzywionego” rozkładu, który faworyzuje rzadko odwiedzane stany | prawdziwe drzwi z pikseli: zwykły RIG zaczyna otwierać po **5 h**; Skew-Fit czasem po **3 h**, prawie zawsze po **5,5 h**; „95% success rate … without any” ręcznej nagrody | prawdziwy robot; **sukces do wykresu oceniał człowiek wzrokowo** (ocena, nie trening) | [PEŁNY] |
| **Actionable Models** — Chebotar i in. 2021 ([2104.07749](https://arxiv.org/abs/2104.07749)) | offline Q-learning warunkowany celem; każdy podciąg epizodu oznaczony nagrodą 1 dla swojego ostatniego stanu | dane: **>800 000 epizodów, >6 miesięcy pracy 7 robotów KUKA**, z cudzych eksperymentów RL (sukces w danych 5–55%); cel jako obraz: chwyt wskazanego obiektu **92%**, przestawienie **74%**, włożenie do pojemnika **66%** (po 50 prób) | prawdziwe roboty | [PEŁNY] |

**Granice (z tych prac i rozumowania).**
1. *Relabeling uczy „dojdź tam, gdzie już kiedyś byłem”.* Nie uczy celów, których żadna trajektoria nie osiągnęła. Jeśli robot w zabawie nigdy nie podniósł klocka, nie nauczy się „podnieś klocek”. Stąd Skew-Fit i ciekawość (sekcja 3): trzeba *dotrzeć* do nowych stanów, żeby było co przeetykietować [WNIOSEK].
2. *Cel trzeba porównać ze stanem.* W HER „cel osiągnięty” to warunek |pozycja − cel| < próg, liczony z prawdziwego stanu symulatora. Na prawdziwym robocie RIG/Skew-Fit liczą to w przestrzeni VAE — to już mała, wyuczona miara odległości, czyli **sędzia słaby i nienadzorowany**, ale bez etykiet od człowieka [WNIOSEK].
3. *Jakość danych zabawy.* Lynch: zabawę robił człowiek (intencjonalna, „nie losowa”). Z pikseli Play-GCBC (58,7%) był **gorszy** niż BC na demonstracjach (66,5%); przewagę dawała dopiero ukryta przestrzeń planów (Play-LMP 69,4%) albo podanie prawdziwych stanów (85,5%) [PEŁNY].
4. *Skala.* Actionable Models działał na >6 miesiącach pracy 7 robotów — nie na kilku godzinach jednego ramienia [PEŁNY].

### 1b. Przeetykietowanie w latach 2024–2026: obraz-cel (bez sędziego) i język (ze słabym sędzią)

| Praca | Co robi | Liczby | Czy jest sędzia? | Etykieta |
|---|---|---|---|---|
| **Act2Goal** — Zhou i in. (AgiBot), XII 2025 ([2512.23541](https://arxiv.org/html/2512.23541)) | polityka warunkowana **obrazem-celem** na modelu świata; po wdrożeniu: zbierz próby → przeetykietuj na osiągnięty obraz (HER) → dostrój adaptery LoRA (małe dodatkowe macierze, reszta zamrożona) → wyczyść bufor → powtórz | prawdziwy AgiBot Genie-01, zadanie spoza rozkładu „Plug-In”: sukces **0,30 → 0,90 „within minutes of autonomous interaction”**; pisanie na tablicy: poprawa „in 15 minutes”; **nawet same nieudane próby dały „clear improvement”**, najlepiej wszystkie próby | **brak** w pętli uczenia („without any task rewards or human annotations”); sukces w ewaluacji liczono osobno; liczby prób ewaluacyjnych NIE ZNALAZŁEM; model bazowy uczony na dużym zbiorze AgiBot World | [PEŁNY częściowo] |
| **Learning from Hindsight (LfH)** — Xu, …, Agrawal, Hong (MIT), VII/X 2026 ([2607.09042](https://arxiv.org/html/2607.09042)) | nieudana próba VLA dostaje nową instrukcję „co faktycznie zrobiłem” od VLM (Qwen3-VL-235B) i ten sam VLM ocenia, czy nowa instrukcja została wykonana (sukces / porażka / „niepewne” → 1 / 0 / 0) | prawdziwa Franka FR3: sukces **0% → 56% w 160 próbach treningowych**, zwykłe GRPO (RL z nagrodą tylko za zadane zadanie) **22%**; słabszy VLM 30B „retains most of the gain”; relabeling + ocena VLM ~**155 s na krok treningu na 8×H100** | **tak — VLM jest sędzią** (pisze opis i ocenia wykonanie); to słaby sędzia, nie brak sędziego | [PEŁNY częściowo] |
| **CoachSI** — Tao i in., XI 2026 ([2611.25529](https://arxiv.org/html/2611.25529)) | VLM tylko podpowiada następny krok słowami; udane próby przeetykietowane po fakcie na pierwotne polecenie | RoboCasa365 (symulacja), 18 długich zadań: model wyjściowy **47,4%**; + ludzkie demonstracje **49,4%**; + **własne sukcesy bez trenera 51,9%**; + próby z trenerem **59,3%**; bez relabelingu 51,7% | sukces sprawdzał symulator; VLM jest *nauczycielem* (mówi, co dalej), nie oceniającym | [PEŁNY częściowo] |
| **DIAL** — Xiao i in. 2022 ([2211.11736](https://arxiv.org/abs/2211.11736)) | CLIP dopisuje polecenia do nieopisanych demonstracji | 96,5% z 80 000 demonstracji bez opisu od ludzi | opis z modelu = słaby sędzia/etykieciarz | [ABS] |
| **NILS** — Blank i in. 2024 ([2410.17772](https://arxiv.org/abs/2410.17772)) | gotowe modele wizyjno-językowe wykrywają obiekty i zmiany, dzielą długie nagrania na zadania i je opisują | >115 tys. trajektorii z >430 h danych robotów opisane bez człowieka | j.w. | [ABS] |

**Kluczowa granica z CoachSI (dla pytania użytkownika).** Autorzy piszą wprost: „experience collected by the policy alone stays within its own distribution and reproduces what it can already do”. Liczbowo: dostrojenie na własnych sukcesach dało +4,5 pkt (47,4 → 51,9%), a podpowiedź z zewnątrz +11,9 pkt [PEŁNY częściowo]. Uwaga: „własne sukcesy” wymagały tu wiedzy, co jest sukcesem (symulator). To **nie** jest czysty brak sędziego — czysty relabeling (Act2Goal) nie odrzuca porażek, tylko zmienia im cel.

**Opis językowy po fakcie = słaby sędzia.** Gdy cel jest *zdaniem*, ktoś musi napisać zdanie. Jeśli pisze je VLM, to VLM rozstrzyga, „co się stało” — a raport projektu podaje, że najlepsze modele-krytycy uznają za udaną ok. 3 na 10 nieudanych akcji [NOTATKA]. Cel jako **obraz** (ostatnia klatka) albo **liczby** (położenie obiektu z kalibracji) nie potrzebuje autora — to jedyna wersja naprawdę bez sędziego [WNIOSEK].

## 2. Przewidywanie jako sygnał uczący (uczenie samonadzorowane)

**Zasada.** Robot robi ruch, patrzy, co się stało, i uczy się *przewidywać*. Model prosty (forward model, „model w przód”): stan + akcja → następny stan. Model odwrotny (inverse model): stan przed + stan po → jaka akcja to zrobiła. Błąd przewidywania sprawdza sama rzeczywistość — następna klatka przychodzi zawsze. Sędzia nie jest potrzebny, bo „poprawna odpowiedź” to po prostu to, co się wydarzyło.

| Praca | Co uczy się bez etykiety sukcesu | Liczby | Czego potrzeba, żeby było użyteczne | Etykieta |
|---|---|---|---|---|
| **Learning to poke by poking** — Agrawal i in. 2016 ([1606.07419](https://arxiv.org/abs/1606.07419)) | wspólny model w przód i odwrotny z obrazów; losowe szturchnięcia (losowy punkt, kierunek, długość) | **>400 h**, **>100 000 szturchnięć**, **16 obiektów**; model nie dostał żadnej informacji, gdzie są obiekty; model wspólny lepszy od odwrotnego przy dalekich celach i od „blob model” (klasyczny detektor + wektor różnicy) w ustawianiu orientacji; przy 100 tys. przykładów w symulacji 2D model w przód przestaje pomagać odwrotnemu („both models are at par”) | **obrazu-celu** i chciwego planisty (do 10 szturchnięć); dokładne liczby błędów tylko na wykresach (NIE ZNALAZŁEM w tekście) | [PEŁNY] |
| **Visual Foresight** — Ebert i in. 2018 ([1812.00568](https://arxiv.org/abs/1812.00568)) | sieć przewidująca przyszłe klatki z danych zebranych autonomicznie (setki obiektów, bez nadzoru człowieka) | pchanie na daleki dystans (20 układów): sukces **20%** (propagacja przewidywań), **45%** (śledzenie OpenCV), **66%** (sieć rejestracji obrazu); krótki dystans (15 układów): **83%** we wszystkich trzech | cel jako **wskazane piksele + miejsce docelowe**, obraz-cel albo klasyfikator — czyli zawsze jakaś miara „jak blisko celu” | [PEŁNY, Tab. 2] |
| **DINO-WM** — Zhou i in. 2024 ([2411.04983](https://arxiv.org/abs/2411.04983)) | model świata przewidujący przyszłe cechy DINOv2 (nie piksele) z zapisanych trajektorii offline | sukces planowania „zero-shot”: Maze **0,98**, Wall **0,96**, Reach **0,92**, PushT **0,90** (DreamerV3: 1,00 / 1,00 / 0,64 / 0,30); TD-MPC2 bez nagrody **0,00** wszędzie („lack of reward signal makes it difficult to learn good latent representations”); jeden krok modelu 0,014 s, **plan 53 s** (CEM 100×10, A6000) | **obrazu-celu**; odległość w cechach DINO jako koszt; **tylko symulacja** | [PEŁNY, Tab. 1, Tab. 10] |
| **V-JEPA 2-AC** — Meta 2025 ([2506.09985](https://arxiv.org/html/2506.09985)) | model świata z wideo z internetu + <62 h nagrań robota DROID, bez nagrody | podnieś-i-odłóż kubek **80%**, pudełko **65%**; **16 s na akcję** na RTX 4090; ten sam typ robota (Franka) co w danych | **obrazu-celu** (podcele podane przez człowieka) | [NOTATKA z raportu projektu, tam PEŁNY] |
| **PlayWorld** — 2026 ([2603.09030](https://arxiv.org/html/2603.09030)) | wideo-model świata uczony na autonomicznej „zabawie” (do **8 h** ciągłego zbierania bez człowieka) | przewidywanie porażek i ocena polityk „up to 40%” lepsze niż przy danych od ludzi; RL w modelu świata: **+65%** sukcesu na prawdziwym robocie | zabawę napędza **VLM, który proponuje zadania**, i VLA, która je wykonuje; RL w modelu świata wymagał **modelu nagrody (postępu) uczonego na małym zbiorze demonstracji** — czyli sędziego | [PEŁNY częściowo] |

**Co poprawia się bez etykiety sukcesu** [WNIOSEK z tabeli]: (a) dokładność przewidywania skutków własnych ruchów; (b) reprezentacja (cechy, które oddzielają to, co robot może zmienić, od reszty); (c) „wiedza, co jest możliwe” — model odwrotny zna akcję prowadzącą do *zaobserwowanej* zmiany.

**Co nadal wymaga celu albo nagrody.** Model świata sam nie wie, *czego chcieć*. W każdej pracy powyżej użyteczne zachowanie pojawia się dopiero, gdy ktoś poda **obraz-cel** albo **miejsce docelowe**, a planista minimalizuje odległość. Obraz-cel to nie sędzia, który *ocenia*, ale ktoś musi go *wybrać*. Gdy cel jest abstrakcyjny („posprzątaj”), trzeba modelu nagrody (PlayWorld) albo języka [PEŁNY + WNIOSEK]. Druga granica: koszt. DINO-WM 53 s na plan, V-JEPA 2-AC 16 s na akcję — model świata nadaje się do wolnej warstwy albo do treningu małej polityki, nie do pętli 10–30 Hz (zgodnie z raportem projektu) [NOTATKA].

## 3. Motywacja wewnętrzna: ciekawość, niezgoda modeli, eksploracja

**Zasada.** Robot sam daje sobie „nagrodę” za to, czego jeszcze nie umie przewidzieć (ciekawość = błąd przewidywania), za miejsca, gdzie kilka jego modeli się nie zgadza (disagreement), albo za zmianę w otoczeniu. To nie jest sędzia z zewnątrz: miarę liczy własny model robota. Ta nagroda **nie mówi, co jest dobre** — mówi tylko, co jest nowe.

| Praca | Sygnał | Liczby na prawdziwym robocie | Etykieta |
|---|---|---|---|
| **Disagreement** — Pathak, Gandhi, Gupta 2019 ([1906.04161](https://arxiv.org/abs/1906.04161)) | rozrzut przewidywań zespołu modeli dynamiki; polityka optymalizowana różniczkowalnie (bez RL) | Sawyer, 3 obiekty na stole, 20 obiektów treningowych / 10 testowych; uczy się wchodzić w interakcję z obiektami w **<1000 przykładach**; po 700 interakcjach na nowych obiektach: **~67%** akcji to interakcja z obiektem, polityka losowa **17%**, ciekawość z REINFORCE (błąd przewidywania) „collapses” do **1%**; interakcję wykrywano z **różnicy obrazów RGBD** | [PEŁNY] |
| **ALAN** — Mendonca, Bahl, Pathak 2023 ([2302.06604](https://arxiv.org/abs/2302.06604)) | „zmiana otoczenia” (ruch obiektów, z pominięciem ramienia) + niepewność przewidywanej zmiany | Franka w dwóch kuchniach-zabawkach: eksploracja w **<150 trajektoriach** (po 20 kroków), potem zadania z obrazu-celu zero-shot: podnieść nóż, otworzyć szafkę, lodówkę, półkę; ALAN jako jedyny z porównywanych raz podnosi nóż (LEXA nigdy); ocena 10 prób na zadanie | [PEŁNY częściowo; tabela wyników nie w całości odczytana] |
| **Plan2Explore** — Sekar i in. 2020 ([2005.05960](https://arxiv.org/abs/2005.05960)) | planowanie w modelu świata ku przyszłej niezgodzie modeli | „almost matches” wyniki agenta z dostępem do nagrody; **tylko symulacja** (DM Control) | [ABS] |
| **Skew-Fit** (sekcja 1) | cele z rzadko odwiedzanych stanów | drzwi: prawie zawsze po 5,5 h | [PEŁNY] |
| Przegląd 2023 (z notatki projektu) | — | „main challenge for intrinsic motivation is the applicability due to the high sample-complexity”; większość prac tylko w symulacji | [NOTATKA, `bio_uczenie_od_innych_zabawa_sen.md`] |

**Granice.** (1) *Problem „telewizora z szumem”*: ciekawość z błędu przewidywania przyciąga do rzeczy nieprzewidywalnych z natury (szum, migotanie światła); niezgoda zespołu modeli maleje tam, gdzie szum jest nieusuwalny, i dlatego lepiej działała na prawdziwym robocie (67% vs 1%) [PEŁNY]. (2) Ciekawość daje **dane i pokrycie**, nie umiejętność zadania: w ALAN zadania wykonywano dopiero po podaniu obrazu-celu i wyszukaniu najbliższej trajektorii [PEŁNY częściowo]. (3) Miara „czy była interakcja” w Disagreement i ALAN to różnica obrazów — prosty, geometryczny sygnał, ale już **trywialny sędzia** (sekcja 4) [WNIOSEK].

## 4. Sygnały z fizyki i geometrii: gdzie kończy się „brak sędziego”, a zaczyna „sędzia trywialny”

**Rejestr sygnałów użytych w literaturze.**

| Sygnał | Gdzie użyty | Liczby | Etykieta |
|---|---|---|---|
| czujnik siły w chwytaku po uniesieniu o 20 cm | Pinto & Gupta 2016 ([1509.06825](https://arxiv.org/abs/1509.06825)) | **50 567 prób, 700 h** robota; trafienie chwytu przy losowych próbach **8,05%**, w etapach z wyuczonym modelem **38,41%**; trafność modelu na zbiorze testowym **79,5%** (heurystyki 53,4–62,11%, kNN 69,4%, najlepszy klasyczny 73,3%); heurystyka „nie chwytaj zbyt cienkich obiektów, bo chwytak się nie domyka” | [PEŁNY] |
| chwytak nie zamknięty do końca + „drop test” + odejmowanie obrazów przed/po upuszczeniu | Levine i in. 2016 ([1603.02199](https://arxiv.org/abs/1603.02199)) | **>800 000 prób w 2 miesiące, 6–14 ramion**; sam test chwytaka „often missed thin objects”, więc dołożono dwa testy | [PEŁNY] |
| różnica obrazów RGBD „czy coś się ruszyło” | Disagreement 2019; ALAN 2023 („environment change”, z pominięciem ramienia) | 67% vs 17% interakcji (Disagreement) | [PEŁNY] |
| odległość wskazanych pikseli od miejsca docelowego | Visual Foresight 2018 | 20–66% (daleko), 83% (blisko) | [PEŁNY] |
| odległość w przestrzeni VAE / cech DINO od obrazu-celu | RIG 2018, Skew-Fit 2019, DINO-WM 2024 | sięganie ~1 h, drzwi 5,5 h, PushT 0,90 (symulacja) | [PEŁNY] |
| przewidywana „liczba kroków do celu” z własnej głowy modelu (uczonej na demonstracjach) jako nagroda i detektor sukcesu | Self-Improving Embodied FMs, Ghasemipour i in. 2025 ([2509.15155](https://arxiv.org/html/2509.15155)) | **+10% czasu robota → sukces 45% → 75%**; **~8 h, 2 stanowiska → ~63% → ~85%**; jeden operator nadzoruje całą flotę | [PEŁNY częściowo] |

**Gdzie stawiam granicę** [WNIOSEK]. Proponuję skalę od 0 do 5:

- **0 — brak sędziego.** Sygnał mówi tylko, *co się stało*: błąd przewidywania następnej klatki/stanu, relabeling na osiągnięty stan zapisany surowo (obraz, odczyt stawów, położenie z kalibracji). Nikt nie wybiera, które wyniki są „dobre”.
- **1 — miara odległości bez etykiet.** Porównanie stanu z celem przez stałą geometrię (mm z homografii maty) albo przez cechy uczone bez etykiet (VAE, DINO). To jeszcze nie ocena jakości, tylko „jak daleko” — ale już wybór metryki decyduje, co się liczy jako blisko.
- **2 — sędzia trywialny (reguła fizyczna napisana przez człowieka).** „Szczęka nie domknęła się do końca i prąd > próg”, „maska obiektu przesunęła się razem z chwytakiem”. Reguła niesie intencję projektanta (chwyt = dobry). Da się ją oszukać: Levine musiał dołożyć dwa testy, bo cienkie obiekty jej umykały.
- **3 — sędzia wyprowadzony z własnych demonstracji** (steps-to-go w Self-Improving EFMs, model postępu w PlayWorld).
- **4 — zewnętrzny model-krytyk** (VLM: LfH, opisy DIAL/NILS).
- **5 — człowiek dający punkty.**

Kryterium praktyczne: **czy polityka może podnieść mierzony wynik, nie robiąc zadania?** Na poziomie 0 nie ma czego „oszukiwać”, bo nie ma wyniku. Od poziomu 2 w górę — tak (chwyt powietrza przy złym progu prądu, VLM uznający porażkę za sukces). Dla SO-101 poziomy 0–2 są tanie i liczone kodem; raport projektu już zaleca etykiety „z chwytaka, nie z modelu językowego” — to poziom 2.

## 5. Naśladowanie bez sędziego: BC i DAgger (nauczyciel działa, nie ocenia)

| Fakt | Liczby | Etykieta |
|---|---|---|
| **Błąd narastający w BC** (behaviour cloning — uczenie nadzorowane „obraz → akcja” na demonstracjach). Ross, Gordon & Bagnell 2011 ([1011.0686](https://arxiv.org/abs/1011.0686)) | polityka myląca się z prawdopodobieństwem ε na stanach eksperta może popełnić do **T²ε** błędów w T krokach, bo sama zbacza w stany, których ekspert nie pokazał („covariate shift”); DAgger (ekspert podpisuje akcje w stanach odwiedzonych przez *ucznia*) daje gwarancję w przybliżeniu liniową w T | [PEŁNY] |
| **Nasycenie danych** — Data Scaling Laws, Lin i in. 2024/ICLR 2025 ([2410.18647](https://arxiv.org/html/2410.18647)) | >40 000 demonstracji, >15 000 prób na prawdziwym robocie; przy 8 / 16 / 32 parach środowisko–obiekt wynik przestaje rosnąć przy **400 / 800 / 1600** demonstracjach; zalecenie: **~50 demonstracji na parę**; 32 pary × 50 → **~90%** w nowych środowiskach z nowymi obiektami; „diversity … far more important than the absolute number of demonstrations” | [PEŁNY częściowo] |
| Dane „powrót i korekta” (RaC) | **5 h → 78,3%** wobec **~89 h → 75%** zwykłych danych | [NOTATKA, `imitacja_male_polityki_tanie_ramiona.md`] |
| HG-DAgger (Kelly i in. 2018, [1810.02890](https://arxiv.org/abs/1810.02890)) | człowiek przejmuje sterowanie, zamiast podpisywać akcje „w ciemno” (klasyczny DAgger psuje etykiety przez odczuwalne opóźnienie napędu); lepszy od DAgger i BC w jeździe autonomicznej | [ABS] |
| Zabawa vs demonstracje (Lynch 2019, sekcja 1) | BC na demonstracjach mniej odporny na przesunięcia niż polityka z zabawy | [PEŁNY] |
| SO-101 | brak badań DAgger/RaC na SO-100/SO-101/Koch | [NOTATKA: NIE ZNALAZŁEM] |

**Dlaczego czyste BC staje** [PEŁNY + WNIOSEK]: (1) błąd narasta kwadratowo z długością zadania; (2) więcej demonstracji *tego samego rodzaju* przestaje pomagać (nasycenie przy ~50 na parę); (3) BC kopiuje nauczyciela — z jego błędami — i nie ma mechanizmu, by go przeskoczyć. DAgger naprawia (1), ale wymaga czasu człowieka przy robocie. Czy nauczyciel w DAgger jest sędzią? Nie ocenia punktami, ale **decyzja „teraz przejmuję”** (HG-DAgger) jest ukrytą oceną „to idzie źle” [WNIOSEK].

## 6. Biologia: uczenie z błędu nie potrzebuje sędziego, uczenie z nagrody — tak

| Badanie | Wynik | Etykieta |
|---|---|---|
| **Izawa & Shadmehr 2011**, PLoS Comput Biol, PMID 21423711 | przy dobrej informacji wzrokowej adaptacja sięgania „driven almost exclusively by sensory prediction errors” (błąd przewidywania czuciowego); zmienia się *przewidywanie skutków* ruchu i uczenie **uogólnia się szeroko**; gdy informacja czuciowa słabnie, rośnie rola błędu przewidywania nagrody, który daje podobną zmianę komend, ale **bez zmiany przewidywań** i **uogólnia się tylko lokalnie** | [ABS] |
| **Morehead, Taylor, Parvin, Ivry 2017**, J Cogn Neurosci, PMID 28195523 | błąd czuciowy bez błędu zadania: kursor obrócony o stały kąt niezależnie od ruchu, polecenie „ignoruj go” — ludzie i tak się adaptują, nieświadomie; tempo i wielkość adaptacji **niezależne od kąta** w szerokim zakresie; zależne od móżdżku | [ABS] |
| **Mazzoni & Krakauer 2006**, J Neurosci, PMID 16597717 | rotacja 45°, polecenie celowania w sąsiedni cel: strategia najpierw kasuje błąd, potem **ukryta adaptacja ją nadpisuje** i błędy do prawdziwego celu rosną | [ABS] |
| **Tseng i in. 2007** | adaptacja zależy od móżdżku i od rozbieżności „przewidziane vs faktyczne” skutki komend | [NOTATKA] |
| **Schultz, Dayan, Montague 1997**, Science, PMID 9054347 | neurony dopaminowe sygnalizują błąd przewidywania nagrody | [ABS] |
| **Therrien, Wolpert, Bastian 2016**, Brain, PMID 26626368 | zdrowi uczą się podobnie z błędu i z nagrody, ale **znacznie lepiej zachowują** wyuczone przy nagrodzie; pacjenci z uszkodzeniem móżdżku: **całkowity brak retencji** przy uczeniu z błędu, pełna retencja przy nagrodzie; nagroda działa, gdy zmienność eksploracji jest duża względem szumu ruchowego | [ABS] |
| Holland i in. 2018; Shmuelof i in. 2012; Diedrichsen i in. 2010 | z samą binarną informacją tylko **2/3** osób (20 z 30) dochodzi do 25° rotacji; nagroda po adaptacji chroni przed zapominaniem; uczenie „z użycia” przyciąga ruchy do ostatnio wykonanych (bez błędu i bez nagrody) | [NOTATKA, `bio_uczenie_ruchu_u_doroslych.md`] |
| Doya 2000 / Hull 2020 | podział móżdżek = błąd, jądra podstawy = nagroda, kora = bez nadzoru jest użyteczną mapą, ale „rozmywa się” (włókna pnące niosą też sygnały typu nagrody) | [NOTATKA] |

**Co z tego wynika dla robota** [WNIOSEK]:
- Uczenie z błędu przewidywania (odpowiednik: model w przód/odwrotny, sekcja 2) jest **szybkie, uogólnia się i nie potrzebuje sędziego** — ale uczy *jak ciało i świat odpowiadają*, nie *co jest dobre*. Może nawet działać wbrew zadaniu (Mazzoni & Krakauer).
- Uczenie z nagrody (dopamina) **wybiera i utrwala** dobre ruchy, ale potrzebuje oceny „lepiej/gorzej”, jest wolniejsze i lokalne. Działa tylko, gdy celowa zmienność jest większa niż szum ruchu (Therrien) — a tanie serwa z luzem mają duży szum, którego polityka nie zna [NOTATKA].
- Uczenie „z użycia” (powtarzaj własne niedawne ruchy) to biologiczny odpowiednik GCSL / samonaśladowania — też bez sędziego, ale tylko utrwala to, co już jest.
- U człowieka *cel* daje świadoma intencja („trafić w tarczę”), a sam rachunek błędu robi móżdżek. U robota cel daje planista językowy albo użytkownik — to podanie zadania, nie ocena.

## 7. Uczciwa odpowiedź: czy model może się rozwijać bez sędziego?

**Tak, ale tylko w jednym kierunku: coraz lepiej robi to, co już umie nazwać jako stan.** Bez żadnego sędziego robot może poprawiać trzy rzeczy.

1. **Model siebie i skutków własnych ruchów** — błąd przewidywania sprawdza rzeczywistość, za darmo, przy każdym ruchu (poking: >100 tys. szturchnięć bez etykiet; DINO-WM: PushT 0,90 z celem-obrazem; biologia: móżdżek, Izawa & Shadmehr 2011) [PEŁNY/ABS].
2. **Docieranie do stanów, które już kiedyś osiągnął** — relabeling po fakcie zamienia każdą próbę w udaną demonstrację (RIG: sięganie ~1 h; Skew-Fit: drzwi 5,5 h; Actionable Models: 92/74/66% z >800 tys. epizodów; Act2Goal: 0,30 → 0,90 w minutach, i to nawet z samych nieudanych prób) [PEŁNY].
3. **Pokrycie przestrzeni** — ciekawość/niezgoda modeli prowadzą do nowych stanów (Disagreement: 67% vs 17% akcji z interakcją; ALAN: <150 trajektorii) [PEŁNY].

**Czego nie nauczy się bez sędziego.**
- *Co jest pożądane.* Model świata i polityka warunkowana celem nie wybierają celu. Ktoś musi go podać (obraz, współrzędne, zdanie). Podanie celu to jeszcze nie ocena, ale bez niego nie ma zadania.
- *Celów niewidocznych w stanie.* „Trzyma pewnie”, „nie zgniótł”, „ładnie złożone” — tego nie da się porównać z ostatnią klatką; potrzebny test (poziom 2) albo krytyk (poziom 4).
- *Wyjścia poza własny rozkład.* CoachSI: dostrojenie na własnym doświadczeniu +4,5 pkt, z podpowiedzią z zewnątrz +11,9 pkt; „experience collected by the policy alone … reproduces what it can already do” [PEŁNY częściowo].
- *Wykrycia własnych fałszywych sukcesów.* Reguły fizyczne i krytycy dają się oszukać (cienkie obiekty u Levine'a; ok. 3 na 10 porażek uznanych przez VLM za sukces [NOTATKA]).
- *Wyboru i utrwalenia „lepszego” ruchu.* U ludzi to robi nagroda (dopamina) i daje lepszą retencję (Therrien 2016) [ABS]; bez oceny zostaje tylko „powtarzaj to, co zrobiłeś” (uczenie z użycia, GCSL).

**Wniosek dla architektury SO-101** [WNIOSEK]: podział ról już jest w raporcie projektu. Wolny planista językowy podaje **cel jako liczby** („klocek nr 2 → x = 120 mm, y = 80 mm, θ = 0°”). Umiejętność „przesuń do (x, y, θ)” uczy się **bez sędziego** z własnych pchnięć przeetykietowanych po fakcie. Kod liczy odległość od celu tylko do *oceny* postępów (poziom 1), nie do treningu. Sędziowie poziomu 2–4 są potrzebni dopiero dla celów, których nie da się zapisać liczbami.

## 8. Najtańszy pierwszy eksperyment bez sędziego na SO-101 [PROPOZYCJA]

**„Pchanie z przeetykietowaniem po fakcie”** — odpowiednik „learning to poke by poking” w skali jednego ramienia.

- **Sprzęt i percepcja:** SO-101, kamera z góry, mata z 4 znacznikami ArUco (homografia → mm), jeden płaski kolorowy klocek. Położenie i kąt klocka (x, y, θ) z progowania koloru albo z maski EdgeTAM + PCA. To pomiar, nie sędzia.
- **Zabawa (dane):** losowe pchnięcie = losowy punkt styku na krawędzi maski, kierunek w zakresie ±45° od „do środka klocka”, długość 2–8 cm, ruch po prostej na wysokości ~1 cm nad matą z kalibrowanej IK. Zapis: stan przed, parametry pchnięcia, stan po. Gdy klocek jest < 3 cm od krawędzi pola, skryptowe pchnięcie do środka (też zapisywane jako dane). **Nigdzie żadnej etykiety sukcesu.**
- **Relabeling:** każde pchnięcie jest poprawnym przykładem dla przesunięcia, które *faktycznie* spowodowało. Uczymy (a) model odwrotny: (stan, żądane Δx, Δy, Δθ) → parametry pchnięcia; (b) model w przód: (stan, pchnięcie) → Δ. Małe MLP na liczbach, nie na obrazach — trening w sekundach na CPU Maca.
- **Ewaluacja (kod liczy odległość — poziom 1, tylko do oceny):** 50 losowych celów 5–15 cm od startu; pętla chciwa do 10 pchnięć; sukces = błąd położenia ≤ 15 mm i kąta ≤ 15°. Porównania: pchnięcia losowe i ręczna heurystyka „blob” (pchaj od tyłu wzdłuż wektora do celu), jak u Agrawala 2016.
- **Kamień milowy:** po **2000 pchnięć** model odwrotny + w przód osiąga **≥ 60% sukcesu** na 50 celach i bije heurystykę „blob” o **≥ 15 pkt proc.** w sukcesie z warunkiem kąta. Krzywa po 250 / 500 / 1000 / 2000 pchnięciach ma **rosnąć bez jakiejkolwiek etykiety sukcesu** — to jest bezpośrednia odpowiedź na pytanie użytkownika. Dodatkowa miara czysto bez sędziego: błąd modelu w przód w mm na odłożonych pchnięciach.
- **Koszt czasu [SZACUNEK]:** Agrawal: >100 tys. szturchnięć w >400 h, czyli ~14 s na szturchnięcie; przy 6–14 s na pchnięcie 2000 pchnięć to ok. **3,5–8 h** pracy ramienia, bez człowieka poza nadzorem bezpieczeństwa.
- **Rozszerzenie (drugi krok):** zespół 5 modeli w przód; następne pchnięcie wybierane tam, gdzie modele najbardziej się nie zgadzają (Disagreement). Test: czy przy tym samym budżecie 1000 pchnięć daje wyższy sukces niż pchnięcia losowe.
- **Prerejestracja:** progi 15 mm / 15° / 60% / 15 pkt są wymyślone tutaj — zapisać przed pomiarem. Warto najpierw przejść ten sam protokół w symulowanym bliźniaku MuJoCo (skill `pomiar-adaptacji-robota` w projekcie mierzy właśnie liczbę prób do kryterium).

**Dlaczego pchanie, a nie chwyt:** w pchaniu cel i wynik są liczbami z kamery, więc nie trzeba żadnej reguły „dobrze/źle”. Chwyt wymaga przynajmniej sędziego trywialnego (prąd i pozycja szczęki, poziom 2) — dobry drugi eksperyment, ale już nie „bez sędziego”.

## 9. Luki i NIE ZNALAZŁEM

- NIE ZNALAZŁEM pracy z relabelingiem po fakcie, autonomiczną zabawą ani ciekawością na SO-100 / SO-101 / LeRobot (zapytanie arXiv po streszczeniach: SO-101/SO-100/LeRobot/low-cost arm × hindsight/self-supervised/autonomous play/curiosity — zero trafnych wyników). Notatka projektu: z 34 prac z „SO-101” żadna nie uczy od zera na robocie [NOTATKA].
- NIE ZNALAZŁEM pomiaru, jak często opis VLM w relabelingu językowym jest błędny na prawdziwym robocie (LfH ma ablacje relabeling instrukcji vs nagrody, ale w przeczytanych fragmentach brak trafności VLM).
- Act2Goal: liczby prób ewaluacyjnych i czasu w minutach dla zadania Plug-In NIE ZNALAZŁEM w przeczytanych fragmentach.
- Learning to poke: dokładne błędy (cm, stopnie) tylko na wykresach.
- Ciekawość z błędu przewidywania (Pathak 2017) na prawdziwym robocie — nie sprawdzałem; jedyny pomiar na robocie w tej notatce to Disagreement 2019 (tam wersja REINFORCE z błędem przewidywania „collapses” do 1%).
- Biologia: tylko streszczenia (Europe PMC) i liczby z wcześniejszych notatek projektu.

## 10. Głębokość lektury

- [PEŁNY] lub [PEŁNY częściowo] (pełny tekst, czytane właściwe sekcje/tabele): HER, Play-LMP, Learning to poke, Disagreement, Skew-Fit, RIG, Actionable Models, ALAN (częściowo), Visual Foresight (Tab. 2), DINO-WM (Tab. 1, 10), PlayWorld (częściowo), Act2Goal, LfH, CoachSI, Self-Improving EFMs, Data Scaling Laws, DAgger (teoria), Pinto & Gupta, Levine 2016 (metoda etykiet).
- [ABS]: GCSL, Plan2Explore, DIAL, NILS, HG-DAgger, Izawa & Shadmehr 2011, Morehead 2017, Mazzoni & Krakauer 2006, Therrien 2016, Schultz 1997.
- [NOTATKA]: V-JEPA 2-AC, AgentRoboCritic, RaC, Holland 2018, Shmuelof 2012, Diedrichsen 2010, Doya/Hull, Tseng 2007, przegląd motywacji wewnętrznej 2023.
