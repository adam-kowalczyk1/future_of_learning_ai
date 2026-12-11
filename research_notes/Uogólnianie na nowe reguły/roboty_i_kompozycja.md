# Uogólnianie na nowe kombinacje i nowe reguły w uczeniu robotów i agentów ucieleśnionych — co zawodzi, co działa, co przenieść na tanie ramię SO-101

Data notatek: 2026-12-10. Oznaczenia poziomu dowodu:
- **[PEŁNY]** — pełny tekst (HTML z arXiv) przetworzony narzędziem do ekstrakcji; liczby z tabel lub tekstu.
- **[ABS]** — tylko streszczenie / strona arXiv lub strona konferencji.
- **[SNIPPET]** — tylko fragment z wyników wyszukiwarki; traktować ostrożnie.
- **[PAM]** — z pamięci modelu (wiedza do ok. połowy 2026), NIE sprawdzone w tej sesji; link wskazuje, gdzie to zweryfikować.

Ograniczenia sesji: budżet ok. 15 wywołań narzędzi. PDF VIMA był za duży do pobrania, a host ar5iv.labs.arxiv.org jest zablokowany w sieci sesji, więc definicje poziomów VIMA L1–L4 i liczby per poziom są tylko z pamięci [PAM]. Powiązane notatki w sąsiednim folderze „Gra z ramieniem w symulacji” (abstrakcyjne_reguly_i_generatory.md, gry_fizyczne_dla_ramienia.md, odkrywanie_regul_i_zabawa.md, wspolny_jezyk_i_mozg.md) opisują m.in. Raven/ARC, katalog benchmarków manipulacji i język pośredni planer–umiejętności. Tu nie powtarzam ich treści.

---

## 1. Benchmarki z podziałem „kompozycyjnym” i jak duże są spadki VLA (OpenVLA, π0, π0.5, SmolVLA) na nowych kombinacjach

### Takeaway
Wszystkie świeże audyty (2025–2026) mówią to samo: VLA z wynikiem 90–98% na standardowym LIBERO w dużej mierze **zapamiętują pary „scena → trajektoria”**. Gdy ten sam obiekt i to samo miejsce pojawiają się w niewidzianej parze, sukces spada do zera (SmolVLA: 44% → 0%). Gdy przesuniemy obiekt o ok. 0,2 jednostki, OpenVLA i π0 tracą wszystko. Gdy podmienimy cel w poleceniu, sukces spada prawie do zera. Wiele modeli praktycznie **ignoruje tekst polecenia**. Najlepszy znany wynik na „kompozycji zadań” (π0.5, LIBERO-Gen Task-CG) to 21,2%.

### Cited Findings
**LIBERO (oryginał) i jego warianty**
- LIBERO (Liu i in., NeurIPS 2023 D&B): 130 zadań w 4 zestawach: LIBERO-Spatial, -Object, -Goal (każdy po 10 zadań, różnią się tylko jednym czynnikiem: ułożeniem, obiektem albo celem) oraz LIBERO-100 = LIBERO-90 (do pretreningu) + LIBERO-10 (długie zadania do testu). Autorzy zauważyli, że pretrening na LIBERO-90 nie zawsze pomaga, a czasem szkodzi późniejszemu uczeniu na LIBERO-10. [PAM] — [arXiv 2306.03310](https://arxiv.org/abs/2306.03310)
- LIBERO-PRO (Zhou i in., X 2025): zaburza LIBERO w 4 osiach: obiekty, stan początkowy (pozycje), polecenie, otoczenie. Modele z wynikiem >90% na oryginale „zapadają się do 0,0%” w ustawieniu uogólnionym. [PEŁNY] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2)
- LIBERO-PRO, pozycje: OpenVLA i π0 tracą skuteczność, gdy przesunięcie obiektu przekracza ok. **0,2 jednostki**, a potem mają 0. π0.5 utrzymuje niezerowy wynik do ok. **0,4 jednostki**. Na libero-goal ze zmienionymi pozycjami: π0.5 = **0,38**, OpenVLA = **0**, π0 = **0**. Ewaluacja: 50 epizodów na zadanie. [PEŁNY] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2)
- LIBERO-PRO, test bezsensownego polecenia: zamiana „Pick up the salad dressing and place it in the basket” na „fdsgfdsgsd” albo „xxxx”. Model wykonuje „prawie tę samą trajektorię”: chwyta dressing i odkłada go bez wahania. Wynik jest podany jakościowo, bez procentu sukcesu. Liczby dla „modyfikacji zadania” (nowe kombinacje znanych elementów) są tylko na wykresie (rys. 7), nie w tekście. [PEŁNY] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2)
- Uwaga: tekst LIBERO-PRO jest niespójny co do wyniku bazowego (w różnych miejscach „>90%”, „>95%”, „>70%”). Repozytorium mówi o 5 wymiarach uogólniania, a praca o 4. [PEŁNY] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2); [GitHub LIBERO-PRO](https://github.com/Zxy-MLlab/LIBERO-PRO)
- LIBERO-Plus (Fei i in., X 2025, CVPR 2026): 7 czynników zaburzeń (kamera, stan początkowy robota, język, światło, tło, szum czujnika, układ obiektów), 10 modeli. Tabela 1 (sukces w %, oryginał → kamera / robot / język / układ):
  - OpenVLA: 76,5 → 1,1 / 4,1 / 26,8 / 31,6
  - OpenVLA-OFT: 97,1 → 59,7 / 37,2 / 81,5 / 77,1
  - π0: 94,2 → 15,8 / 6,6 / 61,0 / 70,4
  - π0-FAST: 85,5 → 66,4 / 24,8 / 63,3 / 70,3
  - UniVLA: 95,2 → 4,3 / 50,3 / 71,8 / 34,3
  - WorldVLA: 79,1 → 0,3 / 30,2 / 44,2 / 39,4

  SmolVLA nie był testowany. [PEŁNY] — [arXiv 2510.13626v3](https://arxiv.org/html/2510.13626v3)
- LIBERO-Plus, język: po usunięciu polecenia OpenVLA-OFT na zestawie Object działa prawie bez zmian. Wyraźny spadek jest tylko na zestawie Long. Gdy w poleceniu podmienić obiekt docelowy, sukces spada **prawie do zera**, najmocniej dla OpenVLA-OFT. Liczby są tylko na wykresie (rys. 3). [PEŁNY] — [arXiv 2510.13626v3](https://arxiv.org/html/2510.13626v3)
- LIBERO-Gen / „Dismantling the Illusion of VLA Competence” (Zhou i in., ICML 2026): protokół hierarchiczny: in-distribution → uogólnianie kompozycyjne (CG) → uogólnianie domenowe. Najlepszy model π0.5 ma **64,0% w Spatial-CG** i tylko **21,2% w Task-CG**. [ABS] — [PMLR v306](https://proceedings.mlr.press/v306/zhou26az.html)
- LIBERO-Pro2.0 (arXiv 2610.24587) oraz HABILIS Brain 0 (2609.25558) raportują wyniki na LIBERO-PRO. Wg wyszukiwarki π0.5 ma 53,35% makro-średniej, a ich polityka 51,09%; osie pozycji i zadania są znacznie niższe niż oś języka. [SNIPPET] — [arXiv 2609.25558](https://arxiv.org/pdf/2609.25558); [arXiv 2610.24587](https://arxiv.org/pdf/2610.24587)

**Czysty test kompozycji „obiekt × miejsce”**
- „Robust Skills, Brittle Grounding” (Emukpere, Deffayet, Renders; Naver Labs, II 2026): ManiSkill, Franka, 5 obiektów YCB, polecenie „grasp the <object>”. Każdy obiekt ma 3 z 5 regionów w treningu, a 2 są trzymane do testu. Każdy obiekt i każdy region był więc widziany, ale **nie w tej parze**. SmolVLA: pary znane = **44%** sukcesu (57% chwyta jakikolwiek obiekt, 100% dosięga); pary nowe = **0%** sukcesu (31% chwyta cokolwiek, 2% dosięga). [PEŁNY] — [arXiv 2602.24143](https://arxiv.org/html/2602.24143)
- Ta sama praca: więcej danych nie naprawia problemu. Przejście z 0,5k na 1k demonstracji podniosło SmolVLA z 37% do 42% (średni rozrzut pozycji). Przy pełnej losowości 100k demonstracji nie dało istotnej poprawy. Jeden obiekt na scenie podnosi wynik, ale wtedy znika potrzeba wyboru obiektu z polecenia. [PEŁNY] — [arXiv 2602.24143](https://arxiv.org/html/2602.24143)
- „Same Scene, Different Task” (Yang i in., IX 2026): nazywa zjawisko **„skrótem wzrokowym”**: obraz sceny zastępuje polecenie, więc polityka wykonuje tę kombinację, którą widziała w tej scenie, a nie tę, o którą proszono. Poprawka CRAFT: pary kontrfaktyczne (ta sama obserwacja, polecenie z niewidzianą kombinacją), nadzorowane demonstracjami potrzebnej umiejętności z innych scen. Testy na 3 VLA, 2 benchmarkach i prawdziwym robocie; liczb nie było w streszczeniu. [ABS] — [arXiv 2610.00524](https://arxiv.org/abs/2610.00524)
- RoboCombine (NeurIPS 2026): benchmark rekombinacji umiejętności bez trajektorii łączonych w treningu, z metrykami sukcesu w kolejności i przejść między podzadaniami. LiLo-VLA: LIBERO-Long++ i Ultra-Long, do 16 umiejętności w losowej kolejności. [SNIPPET] — [NeurIPS 2026 poster](https://neurips.cc/virtual/2026/poster/139255); [arXiv 2602.21531](https://arxiv.org/pdf/2602.21531)

**VIMA-Bench (L1–L4)**
- VIMA ma 4-poziomowy protokół „systematycznego uogólniania”. VIMA bije alternatywne architektury **do 2,9×** w najtrudniejszym ustawieniu zero-shot przy tych samych danych. Przy **10× mniej danych** jest nadal **2,7×** lepsza od najlepszego konkurenta. [ABS] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)
- Definicje poziomów: L1 = nowe ułożenia obiektów (placement), L2 = nowe kombinacje znanych obiektów i tekstur (combinatorial), L3 = nowe zadania z nowymi szablonami poleceń, L4 = 4 zadania całkowicie wyłączone z treningu. VIMA-200M ma ok. **81,5 / 81,5 / 78,7 / 48,6%** na L1/L2/L3/L4: kombinacje atrybutów (L2) prawie nic nie kosztują, a całkiem nowe zadanie (L4) obcina wynik o ok. połowę. VIMA dostaje sceny jako **tokeny obiektów** (wycinek z detektora + ramka). [PAM — niepewne, do sprawdzenia w tabeli wyników] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094), [vimalabs.github.io](https://vimalabs.github.io)

**CALVIN ABC→D (nowe otoczenie, łańcuch 5 poleceń)**
- Metryka: średnia liczba kolejno wykonanych podzadań z łańcucha 5 (0–5). Nie ma jednej wiarygodnej tablicy wyników. Przykłady: DreamVLA 4,44; OpenVLA-OFT 3,87 → 4,02 (po poprawce z innej pracy); Xiaomi-Robotics-0 (II 2026) podaje 4,54 → 4,75 i 4,67 → 4,80, ale ze snippetu nie wynika, która para to ABC→D. Społeczna reprodukcja na HF ma najwyżej 3,34. [SNIPPET] — [arXiv 2602.12684](https://arxiv.org/html/2602.12684v1); [HF starVLA checkpoints](https://huggingface.co/yiyangd/calvin-abc-d-vla-checkpoints)
- Historycznie: MCIL ok. 0,2, HULC ok. 0,67, GR-1 ok. 3,06. Postęp z ok. 0,2 do ok. 4,5+ w 4 lata wynika głównie z pretreningu i skali danych, a nie ze struktury kompozycyjnej. [PAM] — [CALVIN arXiv 2112.03227](https://arxiv.org/abs/2112.03227)

### Inferences
- Wysoki wynik na zbiorze, w którym każda para „obiekt–miejsce–cel” była w treningu, nie mówi nic o kompozycji. Rozstrzyga dopiero podział, w którym **każdy składnik był widziany, ale nie ta para** (styl 2602.24143). To najtańszy i najbardziej diagnostyczny test do gry na SO-101.
- Pojawia się hierarchia trudności: nowe wartości atrybutów lub ułożenia (L1/L2, Spatial-CG: 64–80%) < nowe kombinacje „co z czym zrobić” (Task-CG: ok. 21%, pary obiekt–miejsce: 0%) < całkiem nowe zadanie (L4).
- Typowy mechanizm porażki to „skrót wzrokowy”: polityka czyta zadanie ze sceny, nie z polecenia. W grze z ukrytymi regułami to śmiertelne, bo **ta sama scena przy różnych regułach wymaga różnych działań**. Polityka end-to-end z obrazu nauczy się jednej reguły na scenę.

### Gaps
- Brak twardych liczb SmolVLA na LIBERO-PRO / LIBERO-Plus. SmolVLA jest tylko w 2602.24143 (44% → 0%).
- Liczby LIBERO-PRO dla „modyfikacji zadania” i LIBERO-Plus dla „podmiany celu” są tylko na wykresach, których nie odczytałem.
- Nie zweryfikowałem tabeli VIMA L1–L4 ani wyników CRAFT, LIBERO-Pro2.0 i RoboCombine (tylko abstrakty i snippety).

---

## 2. Poprawki, które mają dowody: reprezentacje obiektowe, polityki modułowe i biblioteki umiejętności, planery LLM/PDDL nad umiejętnościami, modele świata jako kod, różnorodność danych

### Takeaway
Najmocniejsze dowody liczbowe ma **różnorodność danych** (Lin i in.: liczy się liczba par otoczenie–obiekt, a nie liczba demonstracji). Ale to uogólnianie na nowe obiekty i otoczenia, **nie** na nowe kombinacje reguł, a w teście kompozycji 100k demonstracji nie pomogło. Na nowe kombinacje i cele najlepiej działają **struktury symboliczne nad umiejętnościami** (BLADE, planowanie dwupoziomowe), **tokeny obiektowe** (VIMA, slot-policies) i **dane kontrfaktyczne** (CRAFT). Dowody na „model świata jako kod” są mocne w gridworldach i planowaniu zadań, ale słabe w ciągłej manipulacji.

### Cited Findings
**Różnorodność danych (Lin i in., „Data Scaling Laws in Imitation Learning for Robotic Manipulation”, X 2024)**
- Uogólnianie na nowe obiekty, otoczenia lub oba skaluje się **w przybliżeniu potęgowo** z liczbą obiektów, otoczeń lub par otoczenie–obiekt w treningu. Uogólnianie na otoczenia rośnie wolniej (jest trudniejsze) niż na obiekty. [PEŁNY] — [arXiv 2410.18647](https://arxiv.org/html/2410.18647)
- „Różnorodność otoczeń i obiektów jest dużo ważniejsza niż bezwzględna liczba demonstracji.” Przy stałej liczbie otoczeń i obiektów nie ma prawa potęgowego dla liczby demonstracji: wynik się wypłaszcza. Dla 8/16/32 par wypłaszcza się przy ok. 400/800/1600 demonstracjach. Wiele obiektów na otoczenie pomaga tylko przy małej liczbie otoczeń; od ok. 16 otoczeń przewaga znika. [PEŁNY] — [arXiv 2410.18647](https://arxiv.org/html/2410.18647)
- Przepis: ok. **50 demonstracji × 32 pary otoczenie–obiekt (ok. 1600 demonstracji)**. Na nowych otoczeniach i obiektach daje to sukces: Pour Water 85,0%, Mouse Arrangement 92,5%, Fold Towels 87,5%, Unplug Charger 90,0%. Dane dla dwóch nowych zadań zebrały 4 osoby w jedno popołudnie. Ograniczenia: tylko 4 zadania jednozadaniowe, Diffusion Policy, chwytak UMI. [PEŁNY] — [arXiv 2410.18647](https://arxiv.org/html/2410.18647)
- Przeciwwaga: w teście par obiekt–miejsce zwiększenie danych do 100k demonstracji nie poprawiło SmolVLA. [PEŁNY] — [arXiv 2602.24143](https://arxiv.org/html/2602.24143)
- LIBERO-Plus: dotrenowanie OpenVLA-OFT na ponad 20 000 zaburzonych trajektorii podniosło łączny wynik z 67,9% do **79,5%**, głównie w odporności na kamerę (+37,2 pkt) i szum (+10,7). Język zyskał tylko +4,8 pkt. Różnorodność wizualna nie leczy więc ignorowania polecenia. [PEŁNY] — [arXiv 2510.13626v3](https://arxiv.org/html/2510.13626v3)

**Reprezentacje obiektowe**
- VIMA: sceny i polecenia multimodalne są zamieniane na **tokeny obiektów** (wycinek obrazu + ramka). To jeden z elementów, któremu autorzy przypisują przewagę 2,9× w zero-shot. Dokładnej ablacji „tokeny obiektów vs łatki obrazu” nie sprawdziłem. [ABS + PAM] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)
- Chapin i in. (2025–2026, jedna grupa, więc nie niezależne potwierdzenia): porównanie 7 enkoderów wizualnych (obiektowe, globalne, gęste). Enkodery obiektowe (sloty) lepiej uogólniają przy dystraktorach i zmianach domeny, bez dostrajania do zadania. W 2026 polityki slotowe biją polityki z reprezentacji gęstych i globalnych w ustawieniach uogólniania. [ABS/SNIPPET] — [arXiv 2505.11563](https://arxiv.org/abs/2505.11563v1); [arXiv 2601.21416](https://arxiv.org/abs/2601.21416v1)
- FOCI Policy (2026): reprezentacja interakcji między obiektami (przewiduje względny ruch obiektów istotnych dla zadania). Uogólnia na nowe egzemplarze w kategorii i na inne ramię. [SNIPPET] — [arXiv 2609.08743](https://arxiv.org/pdf/2609.08743)
- Autorzy 2602.24143 jako kierunki naprawy wskazują: reprezentacje obiektowe warunkowane poleceniem, mechanizmy trzymające polecenie „aktywne” w trakcie wykonania, sygnał karzący wybór złego celu. Same tego nie testują. [PEŁNY] — [arXiv 2602.24143](https://arxiv.org/html/2602.24143)

**Symbole i planery nad nauczonymi umiejętnościami**
- BLADE (Liu i in., CoRL 2024; Stanford/MIT): demonstracje opisane językiem są cięte na odcinki kontaktowe. LLM proponuje symboliczne definicje akcji (warunki wstępne i efekty). Z demonstracji uczone są klasyfikatory predykatów i polityki niskiego poziomu. W teście planowanie dwupoziomowe. Uogólnia na nowe stany początkowe, zaburzenia od człowieka, nowe cele, ograniczenia geometryczne i częściową obserwowalność. Na CALVIN zadania wymagają 3–7 akcji. Przewaga nad hierarchicznymi politykami latentnymi i planerami LLM/VLM jest największa przy ograniczeniach geometrycznych i częściowej obserwowalności. Dokładnych liczb nie odczytałem. [ABS/SNIPPET] — [PMLR v270](https://proceedings.mlr.press/v270/liu25d.html); [arXiv 2505.21981](https://arxiv.org/pdf/2505.21981); [blade-bot.github.io](https://blade-bot.github.io)
- SayCan, Code as Policies i LLM+P to klasyczne przykłady „LLM nad biblioteką umiejętności”. Ich uogólnianie na nowe polecenia bierze się z tego, że kompozycja dzieje się w języku lub symbolach, a umiejętności są stałe. Ograniczeniem jest zamknięty zestaw umiejętności i predykatów. [PAM] — szczegóły w notatce [wspolny_jezyk_i_mozg.md](../Gra%20z%20ramieniem%20w%20symulacji/wspolny_jezyk_i_mozg.md)
- CRAFT (pary kontrfaktyczne + nadzór z demonstracji tej samej umiejętności w innej scenie) poprawia sukces na niewidzianych kombinacjach bez utraty sukcesu na znanych, także na prawdziwym robocie. Liczb brak w streszczeniu. [ABS] — [arXiv 2610.00524](https://arxiv.org/abs/2610.00524)

**Modele świata jako kod**
- WorldCoder (Tang, Key, Ellis; 2024, NeurIPS 2024): LLM pisze program w Pythonie modelujący przejścia świata, a agent planuje na nim. Jest bardziej oszczędny w próbkach niż głęboki RL i obliczeniowo tańszy niż agenci typu ReAct. Przenosi wiedzę między środowiskami przez **edycję kodu**. „Optymizm” jest logicznym ograniczeniem między programem a planerem: zakłada, że cel jest osiągalny, co napędza eksplorację. Domeny: gridworldy i planowanie zadań. [ABS] — [arXiv 2402.12275](https://arxiv.org/abs/2402.12275)
- WorldCoder testowano na Sokobanie, MiniGrid i AlfWorld. W Sokobanie model świata powstawał z rzędu setek kroków interakcji, a głęboki RL potrzebował rzędów wielkości więcej. [PAM — do sprawdzenia w pełnym tekście] — [arXiv 2402.12275](https://arxiv.org/abs/2402.12275)
- TheoryCoder (TMLR 2025): ogólne abstrakcje (np. „move to”) są uziemiane w konkretnym środowisku przez nauczony niskopoziomowy model przejść w Pythonie. Planer dwupoziomowy i poprawianie modelu przy błędach predykcji. Cel: szybkie uogólnianie na nowe domeny. [SNIPPET] — [arXiv 2503.20124](https://export.arxiv.org/pdf/2503.20124)
- Code World Models / GIF-MCTS (NeurIPS 2024): benchmark 18 środowisk RL. Model świata jako kod zamiast bezpośredniego przewidywania przyszłości przez LLM (to drugie jest „kosztowne, wolne i zawodne”). Lehrach i in. (2025) kompilują reguły gier opisane językiem do implementacji OpenSpiel i planują MCTS. [SNIPPET] — [arXiv 2405.15383](https://arxiv.org/pdf/2405.15383); [arXiv 2606.09032](https://arxiv.org/pdf/2606.09032)

### Inferences
- Dane różnorodne naprawiają **percepcję** (nowe obiekty, światło, kamera), ale nie **wiązanie polecenia lub reguły z działaniem**. Do kompozycji reguł potrzebna jest struktura: obiekty jako jednostki, jawne predykaty lub kod, planer.
- Wspólny wzór działających metod: **niskopoziomowe umiejętności są kompozycyjnie „neutralne”** (chwyć X, połóż na Y). Cała kombinatoryka dzieje się w warstwie symbolicznej (planer, program, LLM). Wtedy nowa kombinacja to nowy plan, a nie nowa trajektoria do nauczenia.
- Modele świata jako kod są najbardziej naturalnym „mózgiem” do gry z ukrytymi regułami: reguła = funkcja w programie. Ale dowody pochodzą głównie z gridworldów. W sim SO-101 warto zostawić fizykę symulatorowi, a kodem modelować tylko warstwę reguł (zdarzenia dyskretne).

### Gaps
- Brak jednej pracy porównującej „ta sama gra z regułami: polityka z pikseli vs obiekty vs program” w manipulacji ciągłej.
- Brak liczb z BLADE, CRAFT i FOCI (tylko abstrakty). Wyniki VIMA dla tokenów obiektów vs łatek obrazu są tylko [PAM].
- Nie znalazłem świeżych (2025–2026) „Neural Module Networks dla robotów” z twardymi liczbami kompozycji. Ten wątek wydaje się wyparty przez podejście „LLM + biblioteka umiejętności”.

---

## 3. Odkrywanie reguł: hipotezy symboliczne (programy) vs neuronowe — co uogólnia na nowe złożenia reguł w ucieleśnionych ustawieniach

### Takeaway
W ustawieniach ucieleśnionych nie ma bezpośredniego, liczbowego starcia „hipoteza jako program vs sieć” na nowych złożeniach reguł. Pośrednie dowody są jednak spójne. Sieci uczone end-to-end zapamiętują kombinacje i ignorują opis zadania (sekcja 1). Agenci z modelem świata jako programem (WorldCoder, TheoryCoder) uczą się z setek, a nie milionów kroków i przenoszą wiedzę przez edycję kodu. Hipoteza symboliczna składa się „za darmo”: reguła A ∧ reguła B to dwie funkcje.

### Cited Findings
- WorldCoder: hipoteza o świecie = program. Edycja programu przenosi wiedzę między środowiskami. „Optymizm” jest ograniczeniem logicznym, które zmusza do szukania programu, w którym cel jest osiągalny, i do eksploracji, gdy nie jest. [ABS] — [arXiv 2402.12275](https://arxiv.org/abs/2402.12275)
- TheoryCoder: abstrakcje ogólne plus nauczony kod niskiego poziomu. Model jest poprawiany po błędach predykcji. To pętla „hipoteza → test → rewizja”. [SNIPPET] — [arXiv 2503.20124](https://export.arxiv.org/pdf/2503.20124)
- VLA traktują polecenie jak szum: bezsensowny tekst daje tę samą trajektorię (LIBERO-PRO), podmiana celu daje ok. 0% (LIBERO-Plus), a obraz zastępuje polecenie („skrót wzrokowy”, CRAFT). Gdyby „reguła” była podana tekstem w grze, polityka VLA bardzo prawdopodobnie by ją zignorowała. [PEŁNY/ABS] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2); [arXiv 2510.13626v3](https://arxiv.org/html/2510.13626v3); [arXiv 2610.00524](https://arxiv.org/abs/2610.00524)
- PGM/RAVEN w abstrakcyjnych regułach: model WReN ma 62,6% na podziale neutralnym i tylko 12–19% na podziałach z nowymi kombinacjami lub wartościami. To przykład tego samego zjawiska poza robotyką. [PEŁNY, z sąsiedniej notatki] — [abstrakcyjne_reguly_i_generatory.md](../Gra%20z%20ramieniem%20w%20symulacji/abstrakcyjne_reguly_i_generatory.md)
- Indukcja hipotez przez LLM: hipotezy w języku naturalnym → program w Pythonie → weryfikacja na przykładach (Wang i in. 2023, „Hypothesis Search”) oraz aktywne eksperymenty z rewizją reguł (Piriyakulkij, Ellis i in. 2024). Hipoteza zapisana jako program, sprawdzana na danych, wyraźnie bije bezpośrednią predykcję LLM. [PAM] — [arXiv 2309.05660](https://arxiv.org/abs/2309.05660); [arXiv 2402.06025](https://arxiv.org/abs/2402.06025)

### Inferences
- Do gry „odkryj ukrytą regułę” najlepiej pasuje architektura z jawną przestrzenią hipotez: zbiór kandydatów-programów (lub predykatów) nad listą obiektów, aktualizowany po każdym eksperymencie. Wybór następnego ruchu robota maksymalizuje rozróżnienie hipotez. Polityka neuronowa ma tylko wykonywać „chwyć X, połóż w Y”.
- Hipoteza programowa daje kompozycję strukturalnie: jeśli trening zawierał reguły „kolor = czerwony → strefa A” i „kształt = kostka → wibracja”, to złożenie „czerwona kostka” jest wyprowadzalne. Sieć musiałaby tę parę zobaczyć (sekcja 1: 0% na nowych parach).

### Gaps
- Nie znalazłem pracy, która na ramieniu (sim lub real) mierzy uogólnianie na **nowe złożenia ukrytych reguł** z porównaniem symboliczne vs neuronowe. To luka, którą gra na SO-101 może wypełnić.
- Brak liczb dla WorldCoder i TheoryCoder (tylko abstrakty i snippety).

---

## 4. Rekomendacje praktyczne dla małej symulacji SO-101: jaka reprezentacja dla „mózgu” i jak dzielić reguły train/test

### Takeaway
Daj „mózgowi” **listę obiektów z atrybutami** (id, kolor, kształt, rozmiar, pozycja, strefa, zdarzenia), a piksele traktuj jako osobny, późniejszy eksperyment. Pierwszą warstwę uogólniania testuj podziałem „**każdy składnik reguły widziany, ale nie ich złożenie**”. Porównaj 3 mózgi: (a) polityka neuronowa end-to-end, (b) sieć na tokenach obiektów, (c) hipotezy-programy plus planer nad stałymi umiejętnościami. Raportuj wynik osobno dla każdej warstwy podziału.

### Cited Findings (podstawy rekomendacji)
- Test „składnik widziany, para nie” najostrzej odróżnia zapamiętywanie od kompozycji (SmolVLA 44% → 0%). [PEŁNY] — [arXiv 2602.24143](https://arxiv.org/html/2602.24143)
- Hierarchia podziałów z LIBERO-Gen (in-distribution → kompozycja przestrzenna → kompozycja zadań → domena) daje schodkowy obraz. π0.5: 64,0% vs 21,2%. [ABS] — [PMLR v306](https://proceedings.mlr.press/v306/zhou26az.html)
- Tokeny obiektowe (VIMA) i sloty (Chapin i in.) lepiej uogólniają niż reprezentacje globalne. [ABS/SNIPPET] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094); [arXiv 2601.21416](https://arxiv.org/abs/2601.21416v1)
- Pierwsza praca o skalowaniu danych sugeruje mierzenie wpływu **liczby różnych konfiguracji** (par otoczenie–obiekt), a nie liczby epizodów. Przy stałej różnorodności wynik wypłaszcza się po kilkuset epizodach. [PEŁNY] — [arXiv 2410.18647](https://arxiv.org/html/2410.18647)
- Testy kontrfaktyczne ujawniają ignorowanie reguły lub polecenia: polecenie puste, bezsensowne, z podmienionym celem. [PEŁNY] — [arXiv 2510.03827](https://arxiv.org/html/2510.03827v2); [arXiv 2510.13626v3](https://arxiv.org/html/2510.13626v3)

### Inferences (konkretny plan — moje wnioski, nie wyniki z literatury)
1. **Reprezentacja stanu dla mózgu:** lista obiektów `[{id, kolor, kształt, rozmiar, masa?, xyz, strefa, ostatnie_zdarzenie}]` plus log zdarzeń gry (np. „obiekt 3 w strefie B → dźwięk/punkt”). Niski poziom (IK lub skrypt chwytu SO-101) jako stałe umiejętności `pick(id)`, `place(id, strefa)`, `push(id, kierunek)`, `shake(id)`. Piksele dopiero w drugim etapie, przez detektor zamieniający obraz na tę samą listę. Wtedy porównanie „lista vs piksele” mierzy koszt percepcji, a nie zmienia problemu.
2. **Gramatyka reguł:** reguła = warunek na atrybutach (kolor ∈ …, kształt ∈ …, relacja „na/obok/w strefie”) → efekt (punkt, dźwięk, zablokowanie). Złożenia: AND/OR/sekwencja („najpierw X potem Y”), negacja.
3. **Podziały train/test (warstwami, każda raportowana osobno):**
   - **T0 (in-distribution):** te same reguły, nowe losowe pozycje.
   - **T1 (nowe wartości):** reguła z niewidzianą wartością atrybutu (np. kolor fioletowy), jeśli atrybut jest ciągły lub porządkowy.
   - **T2 (nowe pary, kluczowy test):** każdy atrybut i każdy efekt widziany w treningu, ale nie ta para (np. „czerwony → strefa B”, gdy w treningu czerwony szedł tylko do A, a do B tylko niebieski). Styl 2602.24143.
   - **T3 (nowe złożenia):** trening na regułach pojedynczych (A, B), test na A∧B, A-potem-B, ¬A. Styl Task-CG i VIMA L2/L3.
   - **T4 (nowa reguła):** typ reguły nieobecny w treningu (np. reguła liczności „dokładnie 2 obiekty w strefie”). Styl VIMA L4. Spodziewać się ok. połowy wyniku lub gorzej.
4. **Kontrole „czy mózg w ogóle używa reguły”:** ta sama scena z dwiema różnymi regułami musi dawać różne działania. Raportować sukces przy podmienionej regule (test skrótu wzrokowego) i przy pustej informacji o regule.
5. **Metryki:** sukces, liczba prób (eksperymentów) do odkrycia reguły, trafność hipotezy (czy zapisana reguła = prawdziwa) i odsetek prób „informatywnych”. Budżet danych opisywać jako liczbę **różnych konfiguracji** × epizody na konfigurację.
6. **Co przetestować najpierw (najtańsze, największa oczekiwana różnica):** mózg (c) „hipotezy-programy nad listą obiektów + stałe umiejętności” vs mózg (b) „transformer na tokenach obiektów uczony imitacyjnie lub RL” na podziale T2/T3. Literatura sugeruje, że (b) spadnie mocno na T2/T3, a (c) prawie wcale. Ewentualny brak różnicy byłby ciekawym wynikiem.

### Gaps
- Nie ma publikowanych liczb dla takiej gry na SO-101. Cały plan to ekstrapolacja z LIBERO, ManiSkill, VIMA i gridworldów.
- Nie wiadomo, jak duży jest koszt przejścia z listy obiektów na piksele w MuJoCo SO-101. Do zmierzenia (por. notatki w folderze „Odporność robota na zmianę kamery”).
