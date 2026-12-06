# Odporność polityk robota (z obrazu 2D) na zmianę punktu widzenia kamery: co zmierzono i które uczone poprawki działają

Stan na grudzień 2026. Notatki dla autora raportu: tylko literatura, bez uruchamiania kodu projektu.

**Oznaczenia głębokości źródła.** [PEŁNY] oznacza, że pełny tekst HTML z arXiv przeszedł przez narzędzie do wyciągania treści, a liczby pochodzą z tabel tego tekstu. Rysunków nie oglądałem. Przy kilku długich pracach narzędzie przeczytało tylko pierwsze ok. 100 tys. znaków i zaznaczam to przy danej pracy. [ABS] oznacza sam abstrakt, a [SNIPPET] sam fragment z wyszukiwarki, często z serwisu wtórnego. „NIE ZNALAZŁEM” oznacza, że szukałem i nie znalazłem, albo nie zdążyłem sprawdzić (piszę wtedy, który to przypadek). Prace sprzed 2025 r. oznaczam jako **starsze**.

**Słowniczek (każde pojęcie wyjaśnione raz):**
- **VLA** (vision-language-action): duży model, który dostaje obraz i polecenie tekstowe, a zwraca ruch robota. Przykłady: OpenVLA, OpenVLA-OFT, π0, π0.5, π0-FAST.
- **Kamera trzecioosobowa** (agentview, third-person): kamera stała, patrzy na scenę z boku. **Kamera na nadgarstku** (wrist, eye-in-hand): kamera przykręcona do chwytaka, porusza się razem z nim.
- **Propriocepcja**: odczyt własnego ciała robota (kąty stawów, pozycja chwytaka).
- **Action chunking**: model przewiduje naraz całą krótką sekwencję ruchów zamiast jednego kroku.
- **Ekstrynsyki** (extrinsics): położenie i obrót kamery w świecie. **Intrynsyki** (intrinsics): ogniskowa i środek obrazu. **Kalibracja** to pomiar jednych i drugich.
- **NVS** (novel view synthesis): sieć, która z jednego zdjęcia „dorysowuje”, jak scena wyglądałaby z innego miejsca.
- **Promienie Plückera / ray map**: dla każdego piksela podajemy sieci kierunek promienia z kamery w układzie świata. W ten sposób kodujemy, gdzie stoi kamera.
- **3DGS** (Gaussian splatting): rekonstrukcja sceny 3D z wielu zdjęć, z której można renderować nowe widoki.
- **Kanonikalizacja widoku**: w czasie testu przerabiamy obraz z nowej kamery na obraz „jak z kamery treningowej”, a polityki nie zmieniamy.

---

## 1. Benchmarki odporności na zmianę kamery: liczby per model i wielkość przesunięcia

### Takeaway
Polityki uczone na jednym stałym widoku tracą przy ruchu kamery od kilku do ponad 90 punktów procentowych. Najgorzej wypadają modele bez kamery na nadgarstku: OpenVLA spada z 76.5% na 1.1%, WorldVLA z 79.1% na 0.3%. Najlepsze VLA z kamerą na nadgarstku (OpenVLA-OFT, π0.5, π0-FAST) zatrzymują się w kilku niezależnych pomiarach na ok. 45–70% przy średnim lub dużym przesunięciu. Spadek rośnie z odległością przesunięcia w sposób stopniowy, jak dawka i efekt (GS-VLA: π0.5 ma 85.2% przy 5 cm i 35.7% przy 200 cm).

### Cited Findings

**LIBERO-Plus (arXiv 2510.13626, X 2025) [PEŁNY, przeczytane ok. 100 tys. z 109 tys. znaków; Aneks H nieprzeczytany]**
- Definicja zaburzenia kamery (Aneks A.4) ma trzy pod-wymiary. C1 to odległość: kamera przesuwa się wzdłuż osi optycznej o 1.01× do 2.00× pierwotnej odległości. C2 to pozycja na sferze wokół sceny: zmiana azymutu Δθ i elewacji Δφ w stożkach 15°–75°. C3 to orientacja: pozycja bez zmian, odchylenia yaw/pitch/roll od 2° do 10°. Zmiany pola widzenia (FOV) praca nie definiuje — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Tabela 1 (sekcja 2.3) podaje sukces w %, najpierw oryginał, potem zaburzenie kamery:
  - OpenVLA: 76.5 → **1.1**
  - OpenVLA-OFT: 97.1 → **59.7**
  - OpenVLA-OFT_w, czyli bez kamery na nadgarstku (tylko widok trzecioosobowy): 95.3 → **16.8**
  - OpenVLA-OFT_m, czyli wersja trenowana na mieszance czterech zestawów LIBERO: 97.6 → **57.9**
  - π0: 94.2 → **15.8**
  - π0-FAST: 85.5 → **66.4**
  - NORA: 87.9 → **4.0**
  - WorldVLA: 79.1 → **0.3**
  - UniVLA: 95.2 → **4.3**
  - RIPT-VLA: 97.5 → **58.3**

  Źródło: [LIBERO-Plus, Tab. 1](https://arxiv.org/html/2510.13626)
- Dla porównania, w tej samej Tabeli 1 OpenVLA-OFT ma pod innymi zaburzeniami: robot (stan początkowy) 37.2, język 81.5, światło 85.8, tło 92.4, szum 76.7, układ sceny 77.1. Kamera i stan początkowy robota to dwa najtrudniejsze wymiary („Finding 2”) — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Wyników osobno dla C1/C2/C3 ani dla poziomów L1–L5 w liczbach w tekście nie ma. Są tylko na rysunkach 5 i 8 — [LIBERO-Plus](https://arxiv.org/html/2510.13626)

**Inne pomiary tych samych modeli pod zmianą kamery (2025–2026)**
- GeoAware-VLA (arXiv 2509.14117v3, IX 2025) [PEŁNY], Tabela I, oryginał / nowe widoki: OpenVLA-OFT ma średnio 96.3 / **50.2**. Rozkład na zestawy: Spatial 98.0/90.0, Object 98.0/**15.7**, Goal 98.0/81.7, Long 91.0/**13.7**. Tabela II dla przesunięć Small/Medium/Large: OFT 59.3/47/44.5. Wielkości przesunięć nie są podane liczbowo — [GeoAware-VLA](https://arxiv.org/html/2509.14117v3)
- „VLA Models Are More Generalizable Than You Think” / Libero-V (arXiv 2512.02902, CVPR 2026) [PEŁNY, ok. 100 tys. z 128 tys. znaków]: π0.5 bez dostrajania ma pod zmianą kamery **48.5%**, a pod światłem 96.2, teksturą 96.0 i szumem 93.5 (Tab. 3). Widoki wzięto z Adapt3R (Wilcox i in.), czyli są to te same widoki co w GeoAware — [Libero-V](https://arxiv.org/html/2512.02902)
- AnyCamVLA (arXiv 2603.05868, III 2026) [PEŁNY], Tabela I, kamera trzecioosobowa, wszystkie zestawy LIBERO, Small/Medium/Large/średnia: OpenVLA-OFT 85.2/54.9/46.2/**62.1**; π0.5 92.4/72.2/45.0/**69.9**. Największe przesunięcie to „do 15 cm translacji i 60° obrotu” — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- DART / Domain Arithmetic (arXiv 2607.00666, VII 2026) [PEŁNY, ok. 100 tys. z 193 tys. znaków], zero-shot Small/Medium/Large/średnia: π0.5 88.3/63.9/**11.3**/54.5 (Tab. 1); π0-FAST 84.6/73.6/**62.0**/73.4 (Tab. 3). Magnitudy nie są podane liczbowo — [DART](https://arxiv.org/html/2607.00666)
- GS-VLA (arXiv 2608.19066, VIII 2026) [PEŁNY], krzywa dawka–efekt dla π0.5 na libero_spatial przy samej translacji kamery: 5 cm → 85.2, 15 cm → 82.7, 30 cm → 80.6, 50 cm → 73.5, 100 cm → 42.6, 200 cm → 35.7 (Tab. 2). Przy 100 cm (Tab. 10):
  - π0.5: spatial 42.6, object 64.0, goal 66.3, libero_10 **9.3**
  - OpenVLA-OFT: spatial 87.2, object **19.8**, goal 80.4, libero_10 **8.8**
  - XVLA: spatial **1.4**, goal 5.4

  Najgorszy zestaw spada z 92.4% na 9.3% — [GS-VLA](https://arxiv.org/html/2608.19066)
- VersaCamVLA (arXiv 2610.12451, X 2026) [PEŁNY], RoboTwin 2.0 z 4 widokami: π0.5 ma 48.88 przy widzianej pozycji kamery i 32.88 przy niewidzianej (Tab. 3). W przedziale azymutu 60–90° spada do 30.06 (Tab. 12). Na prawdziwym robocie: 41.67 → 13.33 — [VersaCamVLA](https://arxiv.org/html/2610.12451)
- WARP-VLA (arXiv 2610.11508, X 2026) [PEŁNY] mierzy przesunięcie **kamery na nadgarstku** (mocowania), nie kamery trzecioosobowej. Poziomy: Small 2 cm/3°, Medium 4 cm/6°, Large 6 cm/9°, każdy w 14 konfiguracjach. Na LIBERO π0.5 ma kanonicznie 95.2, a potem 90.5/**20.9**/**6.1**; GR00T N1.7 ma 92.1, potem 86.1/26.1/11.8 — [WARP-VLA](https://arxiv.org/html/2610.11508)

**THE COLOSSEUM (arXiv 2402.08191, 2024 — starsze) [PEŁNY, ok. 100 tys. z 123 tys. znaków]**
- Zaburza 3 kamery (przednią i dwie „naramienne”) zmianą pozycji i orientacji w zakresach [−0.1, 0.1] i [−0.05, 0.05]. Tekst nie mówi jednoznacznie, który zakres dotyczy pozycji, a który kątów. Jednostki są prawdopodobnie m i rad, ale to moja interpretacja — [COLOSSEUM](https://arxiv.org/html/2402.08191)
- Wśród modeli 2D (R3M-MLP, MVP-MLP) poza zmianą kamery najbardziej szkodzą kolor i tekstura obiektów oraz światło. Modele 3D (PerAct, RVT) są według autorów „odporne na Camera_Pose”, bo przerabiają wejście na woksele lub re-renderowane widoki. Liczby są tylko na rys. 1 i 5, w tekście ich nie ma. Wszystkie zaburzenia naraz dają spadek „≥75%” dla wszystkich modeli — [COLOSSEUM](https://arxiv.org/html/2402.08191)

**LIBERO-PRO (arXiv 2510.03827) [SNIPPET]**: według źródeł, które widziałem, zaburza obiekty, stany początkowe, polecenia i otoczenie. **Osi kamery nie znalazłem** — [LIBERO-PRO](https://arxiv.org/html/2510.03827v2)

**RL-ViGen (NeurIPS 2023, starsze) [SNIPPET]**: benchmark RL z osią „camera views” (np. Adroit). Liczb dla DrQ-v2 i SVEA pod zmianą kamery nie odczytałem. Abstrakt mówi, że żaden algorytm nie wygrywa wszędzie — [RL-ViGen](https://arxiv.org/abs/2307.10224v3)

### Inferences
- Niezależne pomiary są zgodne co do rzędu wielkości. Silne VLA z kamerą na nadgarstku (OFT, π0.5) mają pod średnią i dużą zmianą widoku trzecioosobowego ok. 45–70%: OFT 59.7 w LIBERO-Plus, 50.2 w GeoAware, 62.1 w AnyCamVLA; π0.5 48.5 w Libero-V, 54.5 w DART, 69.9 w AnyCamVLA. Modele bez kamery na nadgarstku lub z innym przepisem treningu spadają do 0–16%.
- Odporność OFT bardzo zależy od zestawu zadań, i to w dwóch niezależnych pracach. W GeoAware OFT ma Spatial 90 i Goal 82, ale Object 16 i Long 14. W GS-VLA przy 100 cm ma spatial 87 i goal 80, ale object 20 i libero_10 9. Średnia „59.7%” ukrywa więc dwa reżimy: na części zadań prawie pełną odporność, na części zapaść.
- π0-FAST jest bardziej odporny niż π0 i π0.5 w dwóch pracach: 66.4 vs 15.8 w LIBERO-Plus oraz 73.4 vs 54.5 w DART, gdzie przy dużym przesunięciu jest 62.0 vs 11.3. Modele różnią się m.in. głowicą akcji: dyskretne tokeny FAST kontra „flow matching”. Żadnej ablacji, która to wyjaśnia, nie znalazłem, więc to tylko hipoteza.

### Gaps
- GemBench: osi kamery w tym benchmarku nie sprawdzałem. **NIE ZNALAZŁEM** wyników kamery dla GemBench.
- Liczby LIBERO-Plus osobno dla C1/C2/C3 i dla poziomów L1–L5 są tylko na rysunkach. **NIE ZNALAZŁEM** ich w tekście.
- Liczb THE COLOSSEUM dla Camera_Pose (rys. 5) nie mam w tekście.
- GeoAware, Libero-V i DART nie podają magnitud „Small/Medium/Large” w cm i stopniach. Odsyłają do Adapt3R, którego nie czytałem.

---

## 2. Dlaczego OpenVLA-OFT traci mniej niż OpenVLA (nadgarstek, propriocepcja, chunking, liczba kamer)

### Takeaway
Najmocniejszy dowód wskazuje na kamerę na nadgarstku. Ta sama architektura OFT bez niej spada pod zmianą kamery do 16.8% zamiast 59.7%, a w drugim zestawie testowym do 10.4% zamiast 56.4%. Sama kamera na nadgarstku nie wystarcza jednak: π0 ma ją i ma 15.8%. Ablacji propriocepcji, action chunkingu i liczby kamer pod zmianą widoku dla OFT **nie znalazłem**.

### Cited Findings
- OpenVLA-OFT_w to według Aneksu B.2 „wariant OpenVLA-OFT, który usuwa wejście z kamery na nadgarstku i zostawia tylko widok trzecioosobowy”. Trenowano go od OpenVLA z oficjalnymi hiperparametrami OFT na czterech zestawach LIBERO przez 150K kroków — [LIBERO-Plus, Aneks B.2](https://arxiv.org/html/2510.13626)
- Kamera: OFT ma 59.7, a OFT_w 16.8 (Tab. 1). W drugim zestawie testowym (Tab. 2) 56.4 vs 10.4. Na oryginale różnica prawie nie istnieje: 97.1 vs 95.3. Autorzy („Finding 4”) piszą, że modele z kamerą pierwszoosobową na nadgarstku mają „lepszą generalizację, szczególnie na zmiany punktu widzenia kamery” — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Kontrola pomieszania czynników: OFT_m, trenowany na mieszance zestawów i z nadgarstkiem, ma 57.9. Sama zmiana przepisu treningu (mieszanie zestawów) nie tłumaczy więc spadku OFT_w. OFT_w różni się jednak od OFT także przepisem (150K kroków na 4 zestawach), więc nie jest to czysta ablacja jednej zmiennej — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Sekcja 3 (rys. 2): gdy wyczernimy tylko widok trzecioosobowy, a nadgarstek zostawimy („3rd-black”), dokładności wynoszą 43.6, 43.0 i 67.3. Tekst nie mówi, którego modelu dotyczy która liczba. Gdy wyczernimy oba widoki, wynik „spada prawie do zera dla wszystkich modeli” — [LIBERO-Plus, sekcja 3](https://arxiv.org/html/2510.13626)
- Proprioception: w LIBERO-Plus nie ma ablacji usuwającej propriocepcję. Stan proprioceptywny jest wymieniony jako wejście π0 (B.3). OFT „przewiduje wszystkie akcje jednym przebiegiem” (B.2), a WorldVLA ma „równoległe przewidywanie chunków akcji” (B.5), mimo to ma pod kamerą 0.3% — [LIBERO-Plus, Aneks B](https://arxiv.org/html/2510.13626)
- Zależność od nadgarstka działa w obie strony. Według AnyCamVLA π0.5 „silnie zależy od cech z nadgarstka”: na LIBERO-Long pod zaburzeniem kamery na nadgarstku ma średnio 28.6%, a pod zaburzeniem kamery trzecioosobowej 49.0%. Autorzy piszą też, że przesunięcie kamery na nadgarstku o 3 cm „może zmniejszyć sukces o połowę” (bez tabeli). GeoAwareVLA ma pod zaburzeniem nadgarstka tylko 5.2%, przy 86.1% pod zaburzeniem widoku trzecioosobowego — [AnyCamVLA, Tab. I–II](https://arxiv.org/html/2603.05868)
- WARP-VLA potwierdza to niezależnie: π0.5 przy przesunięciu mocowania kamery na nadgarstku o 6 cm/9° ma **6.1%** (Tab. LIBERO) — [WARP-VLA](https://arxiv.org/html/2610.11508)
- Liczba kamer (VersaCamVLA, RoboTwin, Tab. 4): π0.5 ma 35.88% przy 3 widokach i 48.88% przy 4. VersaCamVLA ma 52.56 / 53.44 / 53.13 / 55.63 przy 3–6 widokach. Nie jest jasne, czy ta tabela mierzy warunek ze zmianą pozycji kamery — [VersaCamVLA](https://arxiv.org/html/2610.12451)
- Hsu i in. 2022 (ICLR 2022, **starsze**) [ABS]: kamera na dłoni „konsekwentnie poprawia efektywność uczenia i generalizację poza rozkład” w wielu algorytmach i przesunięciach rozkładu, ale tylko wtedy, gdy widzi dość informacji. Gdy potrzebny jest widok trzecioosobowy, ten widok „szkodzi generalizacji poza rozkład”. Lekiem jest wąskie gardło informacyjne (VIB) na strumieniu trzecioosobowym, które daje lepszą generalizację na każdym z 6 zadań Meta-World. Z abstraktu nie wynika, czy badano akurat przesunięcie kamery — [Hsu i in. 2022](https://arxiv.org/abs/2203.12677)
- VISTA (2024, **starsze**) [PEŁNY]: polityka tylko z nadgarstkiem osiąga 58% na Threading. Polityka z jednym widokiem trzecioosobowym ma pod zmienionymi widokami 9.3–10.0%. Dodanie nadgarstka „lekko” poprawia każdą metodę augmentacji — [VISTA](https://arxiv.org/html/2409.03685)

### Inferences
- Najprostsze wyjaśnienie zachowania OFT jest takie: część zadań (Spatial, Goal) da się dokończyć głównie z widoku nadgarstka, który przy ruchu kamery trzecioosobowej się nie zmienia, a część (Object, Long) wymaga widoku globalnego i tam OFT się załamuje (por. sekcja 1). Średnie „60%” to mieszanina tych dwóch reżimów. To moja interpretacja i nikt jej bezpośrednio nie zmierzył.
- Nadgarstek jest warunkiem koniecznym, ale nie wystarczającym. π0 ma nadgarstek i propriocepcję, a pod kamerą ma 15.8%. Coś jeszcze w przepisie OFT, π0-FAST i RIPT-VLA (który jest dostrojonym OFT) pomaga, czego π0, UniVLA i NORA nie mają. Kandydaci bez dowodu to głowica akcji, długość treningu i rozdzielczość.
- Odporność kupiona nadgarstkiem przenosi kruchość na mocowanie nadgarstka. Przesunięcie o 3–6 cm daje π0.5 6–21%.

### Gaps
- **NIE ZNALAZŁEM** ablacji OFT pod zmianą kamery z wyłączoną propriocepcją, wyłączonym action chunkingiem ani ze zmienną liczbą kamer.
- **NIE ZNALAZŁEM** w pracy OpenVLA-OFT (Kim i in. 2025) testu pod zmianą kamery. Pracy nie czytałem w tym wątku.
- **NIE ZNALAZŁEM** liczb z Hsu i in. 2022: PDF przekracza limit narzędzia, a ar5iv jest zablokowany w sieci sesji.
- Nie wiem, czy UniVLA i NORA w LIBERO-Plus używają kamery na nadgarstku. Praca tego nie tabelaryzuje.

---

## 3. Augmentacja widoków, synteza nowych widoków i trening wielowidokowy: liczby przed i po

### Takeaway
Każda metoda, która w treningu pokazuje polityce wiele punktów widzenia, daje duży zysk zero-shot, czyli bez żadnych prób po zmianie. Wśród nich są: prawdziwe re-renderowanie w symulatorze, NVS z dyfuzji (ZeroNVS), 3DGS i nagrania z wielu kamer. Na przykład OFT_m ma 55.6, a po treningu na zróżnicowanych danych LIBERO-Plus 92.8. Robot z RoVi-Aug przy 25 cm/35° ma 50% zamiast 0%. RoboSplat przy nowych widokach ma 80.6% zamiast 6.1%. Im wierniejsze widoki, tym lepiej: „wyrocznia z symulatora” wyraźnie bije ZeroNVS.

### Cited Findings

**Trening na danych z wieloma widokami (re-render w symulatorze)**
- LIBERO-Plus, sekcja 6.2, Tab. 2: model dostrojony od OFT na >20 000 udanych trajektorii z wszystkimi typami zaburzeń ma pod kamerą **92.8**, przy 55.6 dla OFT_m. Daje to +37.2 pp. Koszt (Aneks D.4) to 100 000 kroków na 8×A100. Uwaga: według Aneksu D.2 kąty kamer w treningu różnią się od testowych o 5° we współrzędnych sferycznych, więc test leży blisko rozkładu treningowego. Tekst twierdzi też, że model „bije kolejny najlepszy o 37.2 pp”, co nie zgadza się z tabelą: π0-FAST ma 65.1, więc różnica to 27.7 — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- G3VLA (arXiv 2606.24472, VI 2026) [PEŁNY]: 500 demonstracji LIBERO-Goal re-renderowanych z **16** widoków treningowych (yaw, pitch, promień). Sam bazowy π0 na 8 odłożonych widokach (OOD) ma już **80.6%**, a na widokach treningowych 86.1 (Tab. IV). Odłożone widoki są duże, np. yaw ±110°, promień 0.70 i 1.50 — [G3VLA](https://arxiv.org/html/2606.24472)
- AnyCamVLA, Tab. I: π0.5* dostrojony z augmentacją widoków ma 87.6/87.9/86.2 (średnio **87.2**) przy Small/Medium/Large, a π0.5 bez niej 69.9. W Tab. II (zaburzenie nadgarstka, LIBERO-Long) π0.5* ma 83.1 vs 28.6 — [AnyCamVLA](https://arxiv.org/html/2603.05868)

**NVS z jednego zdjęcia: VISTA (Tian i in., 2024 — starsze) [PEŁNY]**
- Metoda: każdą klatkę demonstracji zastępujemy widokiem z losowej pozy kamery, wygenerowanym przez ZeroNVS (model dyfuzji startujący ze Stable Diffusion). Etykiety akcji zostają bez zmian. Działa przy jednej stałej kamerze w danych — [VISTA](https://arxiv.org/html/2409.03685)
- Tab. 1 (widoki z perturbacją σt = 0.03 m, σr = 0.075 rad), kolejno single view → depth+reproj → ZeroNVS → wyrocznia z symulatora:
  - Lift: 72.7 → 93.3 → **95.3** → 100.0
  - Threading: 9.3 → 12.0 → **23.3** → 53.3
  - Nut Assembly: 16.7 → 29.3 → **36.0** → 51.3

  PixelNeRF obniżał wyniki (Lift 44.7) — [VISTA](https://arxiv.org/html/2409.03685)
- Tab. 2 (łuk ćwierćokręgu: do 90° azymutu, r = 0.7106 m), kolejno single → ZeroNVS → ZeroNVS dostrojony na MimicGen → wyrocznia:
  - Threading: 10.0 → 17.3 → **32.0** → 60.7
  - Hammer: 18.0 → 27.3 → **52.0** → 100
  - Coffee: 10.0 → 15.3 → 32.7 → 84.0
  - Stack: 49.3 → 52.7 → 61.3 → 86.0
  - PickPlace: 31.3 → 32.0 → 40.7 → 90.0
  - Nut: 10.7 → 18.7 → 26.0 → 56.0

  Przy dużym łuku depth+reproj nie pomaga albo szkodzi (Stack 36.0 < 49.3) — [VISTA](https://arxiv.org/html/2409.03685)
- Porównanie z MV-MAE (aneks D.2): Threading 2.0 vs 32.0, Stack 6.0 vs 62.0, Can 4.7 vs 40.7 — [VISTA](https://arxiv.org/html/2409.03685)
- Prawdziwy robot (Franka, „filiżanka na spodek”, 150 demo, Tab. 3; R = sięgnięcie, C = ukończenie):
  - oryginalne dane + nadgarstek: R 14/40, C 4/40
  - ZeroNVS + nadgarstek: R 39/50, C 14/50
  - ZeroNVS (dostrojony na DROID) + nadgarstek: R 44/50, C **20/50**
  - tylko nadgarstek: R 16/20, C 5/20

  Polityka na oryginalnych danych przy kamerach 2–4 ma 0/10 ukończeń — [VISTA](https://arxiv.org/html/2409.03685)

**RoVi-Aug (Chen i in., 2024 — starsze) [PEŁNY]**
- Augmentacja widoku przez ZeroNVS. Próbkowanie: x i z w ±0.25 m, y w ±0.1 m, kąty Eulera w ±0.1 rad. Nie wymaga znanych macierzy kamery — [RoVi-Aug](https://arxiv.org/html/2409.03403)
- Tab. 3 (Place Tiger, Franka), kolejno ten sam kąt / 10 cm 20° / 25 cm 35° / 35 cm 45°:
  - bez augmentacji: 100 / **0** / **0** / **0**
  - Vi-Aug 25 cm: 90 / **80** / **50** / **30**
  - Vi-Aug 40 cm: 80 / 80 / 50 / 40

  Źródło: [RoVi-Aug, Tab. 3](https://arxiv.org/html/2409.03403)
- Tab. 4 (inny robot i inny kąt; dla każdego zadania para wyników 10 cm 20° / 25 cm 35°): RoVi-Aug ma Open Drawer 80/50, Place Tiger 70/30, Sweep Cloth 80/40, Transport Tiger 40/30. Mirage ma odpowiednio 50/30, 30/20, 80/30, 20/0 — [RoVi-Aug](https://arxiv.org/html/2409.03403)
- Mirage, według RoVi-Aug, wymaga precyzyjnych modeli robota, macierzy kamer i reprojekcji głębi — [RoVi-Aug](https://arxiv.org/html/2409.03403)

**3DGS z jednej demonstracji: RoboSplat (RSS 2025) [PEŁNY]**
- Tab. II (prawdziwy robot, 30 prób na ustawienie; średnia z „nowy widok / kamera w ruchu”):
  - 200 zebranych demo: **6.1%**
  - Pose-Only (1800 wygenerowanych, bez augmentacji kamery): 9.5
  - VISTA (3200 z 200 prawdziwych): 40.6
  - RoboSplat (3200 wygenerowanych z jednej demonstracji i skanu wielowidokowego): **80.6**

  Pojedyncze zadania RoboSplat: Pick Object 90.0/86.7, Close Drawer 100/96.7, Pick-Place-Close 53.3/56.7 — [RoboSplat](https://arxiv.org/html/2504.13175v1)
- Zakres augmentacji (Tab. III): punkt celowania ±0.1 m, promień ±0.2 m, θ i φ ±π/6 — [RoboSplat](https://arxiv.org/html/2504.13175v1)

**Trening wielowidokowy i reprezentacje**
- MV-MWM (Seo i in., ICML 2023 — starsze) [SNIPPET, liczby niezweryfikowane, z serwisu wtórnego alphaxiv]: podano 49.4% dla MV-MWM vs 31.8% dla bazowego przy randomizacji widoku oraz 74.7% vs 11.3% na prawdziwym robocie bez kalibracji kamery. Pewne jest tylko to, że według streszczenia jednowidokowy MWM „degraduje znacząco” przy silniejszej randomizacji — [MV-MWM](https://arxiv.org/abs/2302.02408), [streszczenie alphaxiv](https://alphaxiv.org/abs/2302.02408v2)
- Maniwhere (arXiv 2407.15815, PMLR t. 270; rok konferencji w źródłach niespójny) [SNIPPET]: RL z celem wielowidokowym, modułem STN (spatial transformer, czyli sieć, która uczy się geometrycznie wyrównać mapę cech do widoku treningowego) i randomizacją domeny z curriculum. Deklaruje „+68.6% średnio” względem MV-MWM w generalizacji wielowidokowej i transfer sim→real zero-shot — [Maniwhere](https://arxiv.org/abs/2407.15815)
- GeoAware-VLA [PEŁNY]: podmiana enkodera na zamrożony VGGT (geometryczny model wizji 3D uczony na wielu widokach) z trenowalną projekcją, uczony na 2 kamerach (górna + nadgarstek). Tab. I, średnia z nowych widoków: BAKU 37.9 → **82.6**, VQ-BeT 41.4 → **77.9**. Dla porównania OpenVLA-OFT ma 50.2. Na zestawie Long BAKU ma 3.7 → 47.3, VQ-BeT 3.0 → 72.7. Ablacja warstw VGGT (Tab. III, Long, nowe widoki): 4 równo rozłożone warstwy dają 72.7, ostatnie 4 warstwy 34.3 — [GeoAware-VLA](https://arxiv.org/html/2509.14117v3)
- VILA (arXiv 2601.02994, I 2026) [ABS]: wyrównuje „ukryte akcje” między widokami. Deklaruje generalizację na niewidziane widoki w symulacji i w realu. Liczb nie widziałem — [VILA](https://arxiv.org/abs/2601.02994)

### Inferences
- Hierarchia jakości widoków jest spójna. Prawdziwy render (symulator lub skan 3DGS) jest lepszy od NVS z dyfuzji dostrojonej do domeny robotów, a ta od ogólnego ZeroNVS. Na końcu są depth+reprojekcja i PixelNeRF, które przy dużych zmianach nie pomagają. W VISTA luka do wyroczni wynosi 2–3× na trudnych zadaniach.
- Gęste pokrycie widoków w treningu działa nawet bez jawnej geometrii. W G3VLA π0 po 16 widokach ma 80.6% na dużych, odłożonych zmianach. Głównym czynnikiem wydaje się różnorodność widoków w danych, a nie architektura.
- „Od 1–3% do ≥30%” udaje się wielokrotnie:
  - RoVi-Aug: 0 → 50–80% przy 10–25 cm,
  - VISTA na realnym robocie: 0/10 → kilkanaście–kilkadziesiąt % ukończeń,
  - RoboSplat: 6.1 → 80.6,
  - GS-VLA dla XVLA: 1.4 → 81.0 (sekcja 5).

### Gaps
- **NIE ZNALAZŁEM** liczb dla Time-Contrastive Networks (Sermanet i in.) pod zmianą kamery w politykach. Nie szukałem dokładnie.
- **NIE ZNALAZŁEM** prac „Shadow” (Lepert i in.) z liczbami pod zmianą kamery. Nie sprawdzałem.
- **NIE ZNALAZŁEM** liczb dla prostej augmentacji 2D w obrazie (losowe kadrowanie, homografia, perspektywa) pod zmianą kamery w VLA. KYC mówi tylko, że kadrowanie „konsekwentnie poprawia” (rys. 8, bez liczb), a AnyCamVLA pokazuje, że kanonikalizacja homografią szkodzi w 3D (sekcja 5).

---

## 4. Kamera na nadgarstku (eye-in-hand) jako źródło odporności i jej słabość

### Takeaway
Kamera na nadgarstku to najtańsza „poprawka” w literaturze. Nie zmienia się, gdy rusza się kamera zewnętrzna, i sama potrafi utrzymać sporą część sukcesu. Przykłady: OFT 59.7 vs OFT_w 16.8; VISTA tylko z nadgarstkiem 58% na Threading wobec 9–10% z jednego widoku. Polityki uczą się jednak na niej mocno polegać, więc przesunięcie samego mocowania o 3–6 cm daje π0.5 6–21%.

### Cited Findings
- OFT vs OFT_w pod kamerą: 59.7 vs 16.8 w Tab. 1 i 56.4 vs 10.4 w Tab. 2 — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Wyczernienie widoku trzecioosobowego przy zachowanym nadgarstku daje 43.6 / 43.0 / 67.3 (modele nienazwane). Wyczernienie obu widoków daje prawie 0 — [LIBERO-Plus, sekcja 3](https://arxiv.org/html/2510.13626)
- VISTA: tylko nadgarstek daje 58% na Threading. Wyrocznia z nadgarstkiem przy oryginalnym widoku daje 73%. Na realnym robocie tylko nadgarstek: R 16/20, C 5/20; oryginał z nadgarstkiem pod nowymi widokami: C 4/40 — [VISTA](https://arxiv.org/html/2409.03685)
- Hsu i in. 2022 [ABS]: widok z dłoni poprawia uczenie i generalizację poza rozkład, a widok trzecioosobowy jej szkodzi. VIB na strumieniu trzecioosobowym poprawia generalizację na 6/6 zadań Meta-World — [Hsu i in. 2022](https://arxiv.org/abs/2203.12677)
- Słabość, π0.5 pod zaburzeniem mocowania nadgarstka (LIBERO, poziomy 2 cm 3° / 4 cm 6° / 6 cm 9°): 90.5 / 20.9 / 6.1; na LIBERO-Plus 72.2 / 11.2 / 2.9. Adapter WARP-VLA (15 „ekspertów” mapujących cechy zaburzonego nadgarstka na cechy kanoniczne, bez parametrów kamery w czasie testu) podnosi to do 95.5 / 80.5 / 58.8 i 76.5 / 57.3 / 35.8. Koszt: 2000 demo × 10 zaburzonych konfiguracji nadgarstka, ok. 30 h na 8 GPU. Na realnym xArm6 zaburzone mocowanie daje 48.7% vs 36.7% dla π0.5 — [WARP-VLA](https://arxiv.org/html/2610.11508)
- AnyCamVLA, Tab. II (zaburzenie nadgarstka, Long): π0.5 28.6, GeoAwareVLA 5.2, π0.5 z augmentacją 83.1, AnyCamVLA z π0.5 88.6 — [AnyCamVLA](https://arxiv.org/html/2603.05868)
- VersaCamVLA, ablacja WAPS (losowe dołączanie widoku nadgarstka z p = 0.5 w treningu): przy niewidzianej pozie 48.79 bez, 52.63 z — [VersaCamVLA, Tab. 7](https://arxiv.org/html/2610.12451)

### Inferences
- Nadgarstek daje odporność „za darmo” tylko w tych fazach zadania, które da się wykonać z widoku lokalnego. Globalne decyzje, np. który obiekt i gdzie odłożyć, nadal zależą od kamery zewnętrznej. To zgadza się z zapaścią OFT na LIBERO-Object i Long (sekcja 1).
- W projektach bez nadgarstka analogiem byłby „wycinek obrazu wokół chwytaka w układzie chwytaka” (sekcja 8).

### Gaps
- **NIE ZNALAZŁEM** czystej ablacji „ta sama polityka ± nadgarstek, ten sam przepis treningu” pod zmianą kamery w VLA 2025–2026. OFT_w różni się też przepisem treningu.

---

## 5. Pozycja kamery jako wejście (Plücker, ray maps, PRoPE) i kanonikalizacja w czasie testu

### Takeaway
Podanie polityce, gdzie jest kamera (promienie Plückera lub mapy promieni), pomaga wtedy, gdy w treningu było wiele losowych kamer. Według KYC daje +1 do +35 pp, np. SmolVLA Lift 19.6 → 54.4, a według G3VLA +6.4 pp na OOD. Najwyższe liczby dają jednak metody kanonikalizacji, które z obrazu nowej kamery syntetyzują obraz z kamery treningowej i nie ruszają polityki. AnyCamVLA ma średnio 94.5% vs 69.9% dla π0.5. GS-VLA przy 100 cm podnosi π0.5 z 42.6 do 86.8, a XVLA z 1.4 do 81.0. Obie wymagają kalibracji, a GS-VLA także głębi.

### Cited Findings

**Kondycjonowanie na kamerze**
- KYC — „Do You Know Where Your Camera Is?” (arXiv 2510.02268, ICRA 2026) [PEŁNY]. Mapy promieni Plückera na piksel są łączone z cechami obrazu. Trening odbywa się na losowych kamerach: azymut w zakresie 180°, elewacja 30°–60°, n = 3–4 kamery na epizod — [KYC](https://arxiv.org/html/2510.02268v1)
- Tab. I KYC, sukces w %, bez → z kondycjonowaniem:
  - ACT: Lift 33.6 → **60.6**, Can 26.7 → 30.9, Square 10.8 → 18.7, Push 29.9 → 37.5, Lift Upright 22.9 → 34.6, Roll Ball 28.7 → 29.7
  - Diffusion Policy: Lift 29.1 → 51.1, Can 23.1 → 39.3, Square 2.0 → 2.4, Push 20.0 → 30.3, Lift Upright 9.5 → 20.7, Roll Ball 19.9 → 23.7
  - SmolVLA: Lift 19.6 → **54.4**, Can 56.0 → 70.0, Square 22.0 → 26.4, Push 39.0 → 43.8, Lift Upright 23.6 → 33.4, Roll Ball 27.6 → 30.4

  Każda wartość pochodzi z 1500 prób (SmolVLA: 500) — [KYC](https://arxiv.org/html/2510.02268v1)
- KYC, wyniki jakościowe (liczby tylko na rysunkach):
  - bez kondycjonowania trzeba „kilka razy więcej kamer” w danych, żeby dorównać wersji z kondycjonowaniem (rys. 11);
  - największy zysk jest w ustawieniu z losowym tłem i pozycją stołu, bo tło „przecieka” informację o pozie kamery (rys. 6);
  - liniowa projekcja ekstrynsyk zamiast map promieni nie daje korzyści (rys. 9);
  - najlepszą przestrzenią akcji jest delta pozy chwytaka (rys. 7).

  Źródła: [KYC](https://arxiv.org/html/2510.02268v1), [strona projektu](https://ripl.github.io/know_your_camera/)
- G3VLA [PEŁNY] wprowadza promienie z K⁻¹ do embeddingów łatek oraz PRoPE (kodowanie pozycji w uwadze, liczone z intrynsyk i ekstrynsyk). Wyniki: OOD 80.6 → **87.0**, ID 86.1 → 89.1. Na najtrudniejszym widoku (−110°, −6°, r = 1.50): 68.3 → 78.3. Ablacja (Tab. VII, π0 LIBERO): poprawne K i T dają 87.0, losowe K i T w teście 79.2, czyli gorzej niż model bez dodatków (84.6) — [G3VLA](https://arxiv.org/html/2606.24472)
- VersaCamVLA [PEŁNY]: promienie Plückera i enkoder sceny inicjalizowany z LVSM, trening na 6 kamerach środowiska i 1–2 kamerach na nadgarstku. RoboTwin przy niewidzianej pozie: 52.63 vs 32.88 dla π0.5. Na realnym robocie przy niewidzianej pozie: 58.33 vs 13.33. Szum kalibracji 50 mm/5° obniża wynik tylko z 52.56 do 50.38 — [VersaCamVLA](https://arxiv.org/html/2610.12451)

**Kanonikalizacja w czasie testu (polityka zamrożona)**
- AnyCamVLA [PEŁNY] używa LVSM (sieć NVS bez optymalizacji per scena, 171M parametrów), która przerabia obraz z nowej kamery na widok treningowy. Tab. I, kolejno Small/Medium/Large/średnia:
  - OFT + AnyCamVLA: 95.2 / 83.8 / 77.8 / **85.6**, przy 62.1 dla samego OFT
  - π0.5 + AnyCamVLA: 96.4 / 94.8 / 92.5 / **94.5**, przy 69.9 dla samego π0.5

  Źródło: [AnyCamVLA](https://arxiv.org/html/2603.05868)
- AnyCamVLA, Tab. III (LIBERO-Long), alternatywne sposoby adaptacji, Small/Medium/Large/średnia:
  - brak adaptacji: 85.6 / 46.8 / 14.6 / 49.0
  - homografia: 74.6 / 9.6 / 10.8 / **31.7**, czyli gorzej niż bez adaptacji
  - reprojekcja z głębią: 85.2 / 84.6 / 73.4 / 81.1
  - LVSM bez dostrojenia: 33.2
  - LVSM dostrojony: 91.0 / 88.6 / 86.2 / **88.6**

  Źródło: [AnyCamVLA](https://arxiv.org/html/2603.05868)
- GS-VLA [PEŁNY] używa małej sieci (4M parametrów według Tab. 7; tekst gdzie indziej podaje 44M, praca jest niespójna), która z jednego RGB i głębi buduje gaussiany i renderuje widok kanoniczny. Wyniki:
  - przy 100 cm: XVLA 81.0 (+79.6 pp), OFT na object 81.6 (+61.8), RynnVLA-002 78.6 (+52.8), π0.5 86.8 (+44.2) (Tab. 1a)
  - π0.5 na libero_10: 9.3 → **72.1** (Tab. 1b)
  - przy 5 cm zysk jest tylko +2.8 (85.2 → 88.0), przy 200 cm +42.8 (35.7 → 78.5) (Tab. 1c)
  - translacja z obrotem (Tab. 3): 100 cm i 10° daje 50.0 → 81.8; 100 cm i 20° daje 45.5 → 66.5
  - zamknięte wzory na przekształcenie z głębią (Fwd-warp) dają tylko 19.7–56.5

  Źródło: [GS-VLA](https://arxiv.org/html/2608.19066)

### Inferences
- Kondycjonowanie na kamerze to nie jest samodzielna poprawka. Pomaga dopiero przy treningu na wielu kamerach i oszczędza część potrzebnej różnorodności („kilka razy mniej kamer”). Przy jednej kamerze treningowej nie ma czego się nauczyć o zmienności kamery.
- Kanonikalizacja jest najlepsza w liczbach, ale przenosi problem na zewnętrzny moduł. Taki moduł potrzebuje kalibracji (a GS-VLA także głębi), a przy dużych przesunięciach i jednym widoku źródłowym jakość rekonstrukcji spada (ograniczenia AnyCamVLA).
- Homografia jest zła w scenach 3D (31.7 < 49.0). Jest jednak dokładna dla sceny płaskiej, co ma znaczenie dla symulatora `arm.py` (sekcja 8).

### Gaps
- **NIE ZNALAZŁEM** porównania AnyCamVLA z GS-VLA na tym samym zestawie przesunięć. GS-VLA porównuje się z AnyCamVLA tylko liczbą parametrów (ok. 42× mniej).

---

## 6. Szybka adaptacja po zmianie kamery: ile danych lub prób po zmianie

### Takeaway
Według Libero-V zmiana widoku psuje głównie część „widzenie przestrzeni”, czyli enkoder wizualny, a „fizyka” (VLM i ekspert akcji) zostaje sprawna. Wystarczy więc dostroić bardzo mało parametrów na **jednej demonstracji na zadanie**. Przy π0.5 afiniczna modulacja tokenów (FTM, ok. 4 tys. parametrów) podnosi wynik z 48.5% do 87.1%, a FLA (4.7M parametrów) do 90.8%. Pełne dostrajanie na jednym przykładzie szkodzi (DART: 54.5 → 31.5).

### Cited Findings
- Libero-V, Tab. 3: π0.5 zero-shot ma pod kamerą 48.5. Po one-shot LoRA (ok. 467M parametrów) ma 90.3, po FTM (F̂ = (1+γ)⊙F + β, γ i β w ℝ^2048, ok. 4K parametrów) **87.1**, po FLA (LoRA tylko w enkoderze SigLIP, 4.7M) **90.8**. Trening: 1 demonstracja na zadanie, 2000 kroków, batch 32, jedno A100 80GB. Prompt learning (0.131M) daje 75.1% średnio na wszystkich osiach (Tab. 4) — [Libero-V](https://arxiv.org/html/2512.02902)
- Libero-V, Tab. 2, Small/Medium/Large:
  - FLA: 94.6 / 90.0 / 87.9
  - π0.5 LoRA: 94.8 / 90.5 / 85.6
  - OFT-m dostrojony na danych LIBERO-Plus: 88.1 / 65.5 / 42.1
  - GeoAware: 88.0 / 74.5 / 71.2

  Praca jest wewnętrznie niespójna: π0 LoRA ma 87% w Tab. 4 i 83.6 w Tab. 3 — [Libero-V](https://arxiv.org/html/2512.02902)
- Diagnoza Libero-V, którą autorzy przedstawiają jako hipotezę wspartą wynikami: zmiana widoku rozregulowuje „Spatial Modeling” (enkoder), a „Physical Modeling” zostaje nienaruszone. Dowodem są t-SNE, gdzie osadzenia z nowego widoku leżą osobno, oraz skuteczność FTM — [Libero-V](https://arxiv.org/html/2512.02902)
- DART (π0.5, LIBERO, jedna demonstracja jednego zadania w każdej z 5 scen), średnia: zero-shot 54.5, one-shot pełne FT **31.5**, RETAIN 69.6, FLA 74.3, DART 79.1. Przy dużym przesunięciu: 11.3 → 64.4. Prawdziwy robot UR10e: 43.3 → **81.7** (FLA 55.0). Dla π0-FAST zysk jest mniejszy: 73.4 → 79.4 — [DART](https://arxiv.org/html/2607.00666)
- Inne koszty adaptacji spotkane w literaturze:
  - RoVi-Aug przy przenoszeniu na innego robota: „Ro-Aug + 10-Shot” ma 80–100% (Tab. 2)
  - WARP-VLA: bazowe polityki na prawdziwym robocie dostrajano na 50 demo na zadanie

  Źródła: [RoVi-Aug](https://arxiv.org/html/2409.03403), [WARP-VLA](https://arxiv.org/html/2610.11508)

### Inferences
- Dla miary projektu („ile prób po zmianie do kryterium”) to najważniejszy wynik. Po zmianie kamery wystarcza rząd jednej demonstracji na zadanie, pod warunkiem że uczymy tylko wąskie, wczesne „gardło” wizualne, np. afiniczną modulację cech. Uczenie wszystkiego naraz na tak małych danych pogarsza wynik.
- To pasuje do architektury „zamrożona polityka + mały adapter wejścia”: polityka zostaje, a do nowej kamery dopasowujemy tylko przekształcenie wejścia.

### Gaps
- **NIE ZNALAZŁEM** krzywych „sukces vs liczba prób/demo po zmianie kamery” (np. 0, 1, 2, 5, 10 demo). Prace raportują pojedynczy punkt (one-shot) albo zero-shot.
- **NIE ZNALAZŁEM** adaptacji po zmianie kamery uczonej z nagrody (RL, prób bez demonstracji) w VLA.

---

## 7. Koszt każdej poprawki: dodatkowe demo, GPU, kalibracja, głębia

### Takeaway
Najtańsze w danych są kamera na nadgarstku (sprzęt, zero danych) i adaptacja FTM/FLA (1 demo na zadanie, minuty–godziny GPU). Najtańsze w kalibracji są augmentacja ZeroNVS (RoVi-Aug, VISTA) i adaptery bez parametrów kamery (WARP, FTM). Najwyższe liczby zero-shot dają metody wymagające kalibracji (AnyCamVLA, GS-VLA, KYC, G3VLA, VersaCamVLA) albo dużego re-renderu danych (LIBERO-Plus: >20k trajektorii).

### Cited Findings

| Poprawka | Dodatkowe dane | Obliczenia | Kalibracja | Głębia | Źródło |
|---|---|---|---|---|---|
| Re-trening na zróżnicowanych danych (LIBERO-Plus) | >20 000 udanych trajektorii z zaburzeniami | 100k kroków, 8×A100 | nie (symulator) | nie | [LIBERO-Plus](https://arxiv.org/html/2510.13626) |
| 16 widoków w danych (G3VLA) | 500 demo re-renderowanych z 16 widoków | +56.7M parametrów w treningu; 1.36 h na 4×H200; +3% opóźnienia | tak, K i T (losowe K, T w teście → 79.2 vs 87.0) | nie | [G3VLA](https://arxiv.org/html/2606.24472) |
| VISTA (ZeroNVS) | 0 nowych demo; 1 obraz syntetyczny na klatkę | 8.7 s na obraz 256² (RTX 3090); 10–20 h na 10 GPU + 15 h treningu; dostrojenie ZeroNVS 16–50 h na 4×L40S | nie | nie | [VISTA](https://arxiv.org/html/2409.03685) |
| RoVi-Aug (część widokowa) | 0 nowych demo | ok. 4.2 h na 200 trajektorii | nie („nie zakłada znanych macierzy kamery”) | nie | [RoVi-Aug](https://arxiv.org/html/2409.03403) |
| RoboSplat (3DGS) | 1 demo + skan wielowidokowy sceny | 0.64 s na wygenerowane demo (RTX 4090, 8 procesów) | COLMAP + optymalizacja ekstrynsyk przez renderowanie różniczkowalne | Depth Anything jako przeor | [RoboSplat](https://arxiv.org/html/2504.13175v1) |
| KYC (promienie Plückera) | dane z 3–4 losowych kamer na epizod | brak liczb | tak (AprilTags, hand-eye, SfM/SLAM) | nie | [KYC](https://arxiv.org/html/2510.02268v1) |
| VersaCamVLA | wiele kamer w treningu (do 6 + nadgarstki) | 30k iteracji, 8×H100 | tak, ale odporne (50 mm/5° → −2.2 pp) | nie | [VersaCamVLA](https://arxiv.org/html/2610.12451) |
| GeoAware-VLA (zamrożony VGGT) | 0 | 150k kroków, 1×A100 | nie | nie (geometria ukryta w VGGT) | [GeoAware](https://arxiv.org/html/2509.14117v3) |
| AnyCamVLA (NVS w teście) | 0 | LVSM 171M; 36.55 ms na 2 widoki 256² (RTX 4090); dodatkowa pamięć GPU | tak, K i T obu kamer | nie | [AnyCamVLA](https://arxiv.org/html/2603.05868) |
| GS-VLA (3DGS w teście) | 0 (moduł trenowany raz) | ok. 4M parametrów; 13 ms na klatkę; 5 h na 1×A5000 | tak, toleruje ok. 3 cm/3°; przy 5 cm/5° spada z 79.9 do 70.3 | tak: metryczna; zero-shot DepthAnything daje 44.5%, po dostrojeniu 71.7% | [GS-VLA](https://arxiv.org/html/2608.19066) |
| FTM / FLA (Libero-V) | 1 demo na zadanie po zmianie | 2000 kroków, 1×A100; 4K lub 4.7M parametrów | nie | nie | [Libero-V](https://arxiv.org/html/2512.02902) |
| DART | 1 demo docelowe + 1 źródłowe na zadanie | 2 × 1000 kroków | nie | nie | [DART](https://arxiv.org/html/2607.00666) |
| WARP-VLA (nadgarstek) | 2000 demo × 10 konfiguracji nadgarstka (re-render) | ok. 30 h na 8 GPU | nie w teście | nie | [WARP-VLA](https://arxiv.org/html/2610.11508) |
| Kamera na nadgarstku | 0 (sprzęt) | 0 | nie | nie | [LIBERO-Plus](https://arxiv.org/html/2510.13626) |

### Inferences
- Bez kalibracji i bez nowych demo najlepiej wypadają GeoAware (zamrożony VGGT, 37.9 → 82.6) i augmentacja NVS (RoVi-Aug 0 → 50–80%). Z kalibracją, ale bez nowych demo, prowadzi AnyCamVLA (94.5).

### Gaps
- **NIE ZNALAZŁEM** kosztów GPU dla KYC ani opóźnień VersaCamVLA. Są w aneksie, którego narzędzie nie przeczytało.

---

## 8. Co można tanio sprawdzić w prostej symulacji z kamerą 32×32–64×64 (arm.py, so100.py)

### Takeaway
Większość idei da się przetestować tanio. W `src/sim/arm.py` ramię porusza się w jednej pionowej płaszczyźnie (człony 0.12 m i 0.14 m), więc **każda zmiana kamery to dokładnie homografia** obrazu płaszczyzny. Dzięki temu „idealne NVS” i „kanonikalizacja” kosztują tam jedną macierz 3×3, a test oddziela pytanie „czy polityka umie skorzystać z wielu widoków” od pytania „jak dobrze generujemy widoki”. `so100.py` (MuJoCo, scena 3D z paralaksą) służy do sprawdzenia, kiedy homografia przestaje wystarczać, jak w AnyCamVLA, gdzie homografia dała 31.7 < 49.0.

### Cited Findings (przewidywania z literatury, które test może potwierdzić lub obalić)
- Różnorodność widoków w treningu daje duży zysk zero-shot: G3VLA 80.6% OOD po 16 widokach, RoVi-Aug 0 → 50–80% — [G3VLA](https://arxiv.org/html/2606.24472), [RoVi-Aug](https://arxiv.org/html/2409.03403)
- Kondycjonowanie na pozie kamery pomaga tylko przy treningu na wielu kamerach i oszczędza „kilka razy” kamer w danych — [KYC](https://arxiv.org/html/2510.02268v1)
- Lokalny widok niezależny od kamery zewnętrznej (nadgarstek) zachowuje odporność: 59.7 vs 16.8 — [LIBERO-Plus](https://arxiv.org/html/2510.13626)
- Po zmianie wystarcza dostroić wąskie afiniczne gardło wizualne na 1 demo na zadanie (48.5 → 87.1), a pełne FT na 1 demo szkodzi (54.5 → 31.5) — [Libero-V](https://arxiv.org/html/2512.02902), [DART](https://arxiv.org/html/2607.00666)
- Spadek rośnie z wielkością przesunięcia stopniowo (GS-VLA: 85 → 74 → 43 → 36 przy 5/50/100/200 cm) — [GS-VLA](https://arxiv.org/html/2608.19066)
- Uczony STN wyrównujący cechy do widoku treningowego (Maniwhere) [SNIPPET] — [Maniwhere](https://arxiv.org/abs/2407.15815)

### Inferences (proponowany tani eksperyment; to moje propozycje, nie wyniki)
**Ustawienie (arm.py).**
- Syntetyczna kamera to rasteryzator rzutu perspektywicznego płaszczyzny ramienia na obraz 32×32 lub 64×64: dwa grube odcinki (człony) i kropka (cel).
- Pozycja celu jest **tylko w obrazie**, bez współrzędnych w wektorze stanu. Bez tego zmiana kamery niczego nie psuje, bo polityka czyta cel z propriocepcji.
- Ekspert to IK + PD i daje demonstracje do BC (klonowania zachowania). Alternatywnie RL.
- Zmiana kamery: obrót wokół osi optycznej, przesunięcie, oddalenie (1.0–2.0×, jak C1 w LIBERO-Plus) oraz pochylenie (perspektywa).
- Wielkości warto skalibrować w pikselach przesunięcia obrazu celu. Przy 32×32 kilka stopni to często mniej niż 1 piksel.

**Miara.** Liczba prób lub epizodów po zmianie, potrzebna do kryterium (np. ≥80% sięgnięć z błędem < 1 cm), plus wynik zero-shot w próbie 0. Porównujemy z uczniem bez poprawki przy tym samym budżecie, a koszt poprawki płacimy z góry. Zgodnie z protokołem skilla `pomiar-adaptacji-robota` w projekcie.

**Ramiona porównania, każde tanie:**
1. *Bazowy CNN, jeden widok.* Oczekiwanie: zapaść przy średnich zmianach (por. OpenVLA 1.1%).
2. *+ losowa homografia w treningu* (analog VISTA lub RoVi-Aug z wyrocznią, bo dla płaszczyzny homografia to prawdziwy nowy widok). Zero nowych demo, sam koszt obliczeń. Oczekiwanie: duży zysk zero-shot w obrębie zakresu augmentacji i spadek poza nim (RoVi-Aug: 80/50/30 przy 10/25/35 cm).
3. *+ k kamer w danych* (k = 1, 2, 4, 16; analog G3VLA). Daje krzywą „różnorodność widoków → odporność”.
4. *+ mapa współrzędnych płaszczyzny lub promieni na piksel jako dodatkowe kanały* (analog KYC/Plücker; wymaga „kalibracji”, czyli znajomości H). Test KYC: pomaga przy k > 1 i zmniejsza potrzebne k. Przy k = 1 nie powinna pomagać.
5. *+ „kamera na nadgarstku”*: wycinek 16×16 wokół końcówki ramienia, obrócony do układu członu 2. Z definicji jest niezależny od kamery zewnętrznej, ale cel jest w nim widoczny tylko z bliska. Ten test sprawdza wyjaśnienie „OFT trzyma się dzięki nadgarstkowi” i przewidywanie, że zawodzi, gdy potrzebny jest widok globalny.
6. *+ propriocepcja jako wejście* (kąty stawów). Odpowiada na lukę z sekcji 2, bo ablacji propriocepcji pod zmianą kamery w literaturze nie znalazłem.
7. *Adaptacja po zmianie z K próbami*, w trzech wariantach: (a) dostrajamy tylko γ, β pierwszej warstwy konwolucyjnej (analog FTM, kilkadziesiąt parametrów), (b) dostrajamy tylko STN lub homografię 3×3 (8 parametrów, analog Maniwhere/kanonikalizacji), (c) pełne FT. Liczymy próby do kryterium. Przewidywanie z Libero-V i DART: (a) i (b) dochodzą w kilku próbach, (c) wolniej lub z regresem.
8. *Kanonikalizacja przy znanej H* (analog AnyCamVLA/GS-VLA). W płaszczyźnie powinna przywrócić prawie 100%. To górna granica i kontrola, że rasteryzator jest poprawny.

**so100.py (MuJoCo 3D).** Te same ramiona 1, 2, 4 i 7. Ramię 2 w dwóch wersjach: (i) homografia (zła dla 3D, przewidywanie z AnyCamVLA, Tab. III), (ii) prawdziwy re-render z nowej kamery (analog „Simulator oracle” z VISTA). Luka między nimi mierzy, ile kosztuje niedoskonałe NVS (w VISTA Threading 23.3 vs 53.3). Uwaga praktyczna: MuJoCo potrafi renderować poza ekranem (Renderer), ale bez ekranu wymaga backendu EGL lub OSMesa. Projekt obrazów jeszcze nie renderuje, więc to pierwsze ryzyko do sprawdzenia.

**Ryzyka interpretacji.**
- W 32×32 polityka może „zapamiętać piksele” celu. Trzeba losować pozycje celu w szerokim zakresie.
- Tło stałe względem kamery przecieka informację o pozie kamery (KYC). Warto dodać losowe tło lub teksturę, żeby test był uczciwy.

### Gaps
- **NIE ZNALAZŁEM** w literaturze eksperymentu z tak małymi obrazami (32×32–64×64) i miarą „prób do kryterium po zmianie kamery”. Najbliższe są one-shot z Libero-V i DART oraz benchmark RL-ViGen z osią kamery (liczb nie odczytałem).
- Nie sprawdzałem, czy środowisko projektu ma backend renderowania MuJoCo (EGL lub OSMesa). Kodu nie uruchamiałem, zgodnie z ograniczeniami.
