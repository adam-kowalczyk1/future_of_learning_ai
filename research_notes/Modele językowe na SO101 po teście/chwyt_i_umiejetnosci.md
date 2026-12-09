# Chwyt i umiejętności poniżej modelu językowego (SO-101, wolny planista LLM) — rejestr rozwiązań

Data: 2026-12-09. Status: ZAKOŃCZONE (pierwszy przebieg, ok. 30 wywołań).
Kontekst: test użytkownika 2026-12-08 (patrz `analiza_testu_uzytkownika.md`): płaska płytka ~2 cm chwytana z góry 0/5 (Opus 5.5), Fable 5.2 tylko pchał płytki (4 płytki, 32 min, 94 ruchy); rolka taśmy 1/1; tkanina 3/8 (tylko gdy ruchoma szczęka zgarnęła brzeg przyciśniętej tkaniny). Chwytak SO-101: jedna szczęka ruchoma, STS3215, moment 15%. Jedno wywołanie = jedna akcja, 6–8 s na wywołanie.

Oznaczenia: [PEŁNY] pełny tekst/tabela czytana; [ABS] tylko streszczenie; [SNIPPET] tylko fragment z wyszukiwarki. „NIE ZNALAZŁEM” = szukałem, nie znalazłem. [WNIOSEK] = moje wnioskowanie.

Słowniczek (raz):
- Chwyt nieprehensylny (non-prehensile) — ruch bez zamykania palców: pchanie, przesuwanie, obracanie o krawędź.
- Pre-grasp — ruch przygotowujący obiekt do chwytu (np. zsunięcie płytki do krawędzi stołu, by wystawała).
- IBVS (image-based visual servoing) — serwowizja: pętla, która co klatkę przesuwa ramię, aż obiekt znajdzie się w zadanym miejscu obrazu (np. w środku obrazu z kamery na nadgarstku).
- ACT, Diffusion Policy, SmolVLA, pi0/pi0.5 — wyuczone polityki (sieci), które z obrazów i stanu robota wypisują ruchy stawów kilkadziesiąt razy na sekundę; uczone z pokazów człowieka (teleoperacja ramieniem-liderem).
- HIL-SERL — uczenie ze wzmocnieniem na prawdziwym robocie z poprawkami człowieka (human-in-the-loop).

---
## Notatki robocze (surowe)

### A. Płaskie / cienkie obiekty a chwytak dwuszczękowy

A1. Bimbo i in. 2019, „Exploiting Robot Hand Compliance and Environmental Constraints for Edge Grasps”, Frontiers in Robotics and AI 6:135 (STARE) [PEŁNY tekst, liczby per obiekt tylko na wykresach]
- Ręka: Pisa/IIT SoftHand (miękka, niedoaktuowana — NIE dwuszczękowa), ramię KUKA iiwa7.
- Strategia „slide-to-edge”: przeciągnąć obiekt dłonią do krawędzi stołu, chwycić wystającą część. Dwie odmiany: (1) ciągłe przesunięcie i chwyt, (2) obrót i ponowny chwyt (pivot-and-regrasp).
- 16 obiektów × 2 strategie × 10 prób = 320 prób. Najcieńsze: karta kredytowa 0,8 mm, zielony plastik 0,5 mm, linijka 2 mm.
- Średni sukces przy wyborze lepszej strategii dla obiektu: 86%; każdy obiekt ≥ 60% przy obu strategiach. Nowe obiekty: etui z tkaniny 90% / 80%, gumowa płytka 60% / 80%. „Strategy 1 is effective for thin objects”.
- [WNIOSEK] Dla płytki ~2 cm × kilka mm: przesunięcie do krawędzi maty/stołu i chwyt z boku za wystającą część to najlepiej udokumentowany „trik” — ale tu z miękką dłonią, nie ze sztywną szczęką SO-101.

A2. Hang, Morgan, Dollar 2019, „Pre-Grasp Sliding Manipulation of Thin Objects Using Soft, Compliant, or Underactuated Hands”, RA-L (STARE) [SNIPPET] — przesuwanie od góry (top-sliding) kart, monet, linijek do krawędzi; planowanie w przestrzeni stawów; liczb sukcesu nie odczytałem (PDF na eng.yale.edu nieczytany).

A3. Zhou, Held 2022 (CoRL), „Learning to Grasp the Ungraspable with Emergent Extrinsic Dexterity”, arXiv 2211.01500 [ABS + strona projektu SNIPPET]
- Prosty chwytak dwuszczękowy, RL w symulacji: dopchnięcie płaskiego/dużego obiektu do ściany, obrócenie i chwyt z boku („occluded grasping” — chwyt, którego od góry nie da się zrobić).
- Real: 78% (główna liczba w abstrakcie); na stronie projektu jedna dostrojona polityka na pełnym zbiorze obiektów: 56%; per obiekt od 0/10 do 9/10; trudniej, gdy obiekt daleko od ściany.
- [WNIOSEK] Pokazuje, że „pchnij o ścianę/krawędź, potem chwyć” działa z tanim chwytakiem, ale to polityka RL (nie LLM) i obiekty większe niż płytka.

A4. „Picking by Tilting” arXiv 2411.16055 [PEŁNY tabele] — NIE dotyczy chwytaka dwuszczękowego (zakrzywiona pasywna dłoń, UR3; sukcesy 0/5–5/5 na pudełkach). Nieprzydatne.

A5. FlatLab, arXiv 2608.14049 (VIII.2026, ICML 2026) [ABS] — symulacyjny benchmark manipulacji płaskich obiektów; generator strategii z chmury punktów + biblioteka prymitywów (w tym przesunięcie do krawędzi). Liczb sukcesu w streszczeniu BRAK; nie czytałem pełnego tekstu.

A6. Zheng i in. 2026, „Active Surface-Driven Reconfigurable Gripper: Robust Grasping and Sequential Manipulation of Thin Objects”, arXiv 2608.26883 (VIII.2026, RSS 2026) [ABS] — specjalny chwytak (kciuk z aktywną powierzchnią + palce niedoaktuowane) do książek, papieru, tkaniny, folii, podkładek; w streszczeniu tylko „high success” — liczb BRAK w abstrakcie; nie dla SO-101 (osobny mechanizm).

A7. Paznokieć (fingernail) / cienkie końcówki [SNIPPET]
- Babin, Gosselin 2018, IJRR 37(12) „Picking, grasping, or scooping small objects lying on flat surfaces: A design approach” — metoda projektowania palców do podnoszenia małych płaskich obiektów z twardej powierzchni; liczb nie odczytałem (pełny tekst niedostępny w wynikach).
- Babin, St-Onge, Gosselin 2019 — stabilny chwyt obiektów na płaskiej twardej powierzchni, modyfikacja do dużych cienkich obiektów [SNIPPET, bez liczb].
- Miękki chwytak z wysuwanymi paznokciami (SUTD) — chwyta z płaskiej powierzchni obiekty od 200 µm grubości [SNIPPET, bez liczby sukcesu].
- DenseTact-Mini (arXiv 2309.08860) — „paznokieć” nad czujnikiem poprawia chwyt płaskich obiektów [SNIPPET].
- Zasada [WNIOSEK z powyższych]: cienka, sztywna krawędź końcówki palca dotykająca blatu wchodzi pod brzeg płytki; szczęka nie musi trafić idealnie w środek — wystarczy, że jedna szczęka „zgarnie” płytkę po blacie do drugiej. To samo zjawisko, które dało 3/8 przy tkaninie (szczęka ruchoma zgarnęła brzeg).

A8. Dodatki do SO-100/SO-101 [SNIPPET]
- Przyssawka / pompa próżniowa dla SO-100/SO-101: NIE ZNALAZŁEM (ani w dokumentacji LeRobot, ani w repo SO-ARM100; jedno wyszukiwanie).
- „Compliant Gripper” na liście dodatków społeczności w repo SO-ARM100/101 [SNIPPET]; Seeed: „SO-ARM101 Pro Flexible Gripper” (PLA + TPU, przeznaczony dla wersji Pro; zgodność ze zwykłym SO-101 niepotwierdzona) [SNIPPET].
- MakerWorld: palce typu Fin-Ray dla SO-101; autor: przy kalibracji docisnąć szczęki do końca, by żeberka się zazębiły — „pick up thin objects like paper or sheet metal” [SNIPPET; opinia autora, bez liczb].
- Liczb sukcesu dla płaskich obiektów na SO-100/101 z jakąkolwiek nakładką: NIE ZNALAZŁEM.

### B. Pętla zamknięta chwytu poniżej LLM: serwowizja i detektory chwytu

B1. GG-CNN (Morrison, Corke, Leitner 2018, arXiv 1804.05172, STARE) [SNIPPET z wyszukiwarki, liczby zgodne z pamięcią artykułu]
- Mała sieć na obrazie głębi (nie RGB), działa w pętli zamkniętej. Obiekty „adversarial”: 84% (67/80) pętla otwarta, 81% (65/80) pętla zamknięta; przedmioty domowe statycznie 92±5%. (Czasu w ms nie odczytałem w tym przebiegu.)
- Wymaga kamery GŁĘBI na nadgarstku. SO-101 użytkownika ma tylko RGB → bez dokupienia kamery RGB-D nieużywalne.

B2. Contact-GraspNet (2103.14127, 2021) [ABS]: > 90% sukcesu na nieznanych obiektach w „structured clutter”, połowa błędów poprzedniego SOTA. Wejście: chmura punktów z głębi (RGB-D). Chwyty 6-DoF dla chwytaka Franka.
B3. AnyGrasp (2212.08333, 2022) [ABS]: 93,3% przy opróżnianiu pojemników z > 300 nieznanymi obiektami („on par with human subjects under controlled conditions”). Wejście: głębia. Licencja/SDK z kluczem (z pamięci — NIEZWERYFIKOWANE w tym przebiegu).
B4. GraspBench (2611.07651, XI.2026) [ABS]: niezależna ocena całych potoków chwytu w MuJoCo (IK, planowanie, stała procedura podejście–zamknięcie–podniesienie), 4 roboty, 3 240 ocen. Sukces end-to-end: GraspGen 73,1%, EconomicGrasp 63,5%, GPG 44,3%. Wg snippetu wyszukiwarki AnyGrasp 48,0% i Contact-GraspNet 33,0% — w streszczeniu tych liczb NIE MA [SNIPPET, niezweryfikowane]. Tanich ramion (SO-100/101) w streszczeniu brak.
- [WNIOSEK] Liczby z artykułów detektorów (90–93%) spadają o kilkadziesiąt punktów, gdy liczy się cały potok z IK konkretnego ramienia. Wszystkie te detektory są dla RGB-D i obiektów 3D; płytki 2 cm × kilka mm to dla nich przypadek graniczny (w chmurze punktów płytka prawie zlewa się z blatem).
- Gotowe połączenie SO-100/101 + AnyGrasp/GraspNet/GG-CNN: NIE ZNALAZŁEM.

B5. Servoing with Vision Models (SVM), Gupta, Sathua, Gupta, arXiv 2502.13964 (2025) [ABS]
- Pętla zamknięta: modele wizyjne (detektor otwartego słownika, śledzenie punktu, „domalowanie” chwytaka, by zmniejszyć zasłanianie) dają cel 3D; serwowizja z kamery na nadgarstku (RGB-D) prowadzi chwytak.
- 71% zero-shot na nowych obiektach i miejscach (real); +42 pkt nad pętlą otwartą (czyli ok. 29% — moje odejmowanie); +50 pkt nad uczeniem z naśladowania na 1000+ pokazach (ok. 21% — moje odejmowanie).
- Ważne dla nas: autorzy wprost wskazują zasłanianie sceny przez manipulator w kamerze na nadgarstku — rozwiązują to domalowaniem chwytaka. U użytkownika: nadgarstek zasłania płytkę w kamerze z góry; kamera na nadgarstku widzi płytkę do końca, jeśli jest skierowana między szczęki.
- [WNIOSEK] To najbliższy wzór dla „wyśrodkuj w kamerze nadgarstka, potem zamknij”: wolny LLM wskazuje obiekt raz, szybka pętla (bez LLM) dociąga.
- Na NVIDIA sim-to-real SO-101: kamera chwytaka zasłonięta po chwycie, brak głębi utrudnia dopasowanie — potrzebna dodatkowa kamera zewnętrzna [SNIPPET].

### C. Wyuczone umiejętności na SO-100/SO-101 (LeRobot)

C1. SmolVLA (Shukor i in., Hugging Face, arXiv 2506.01844, VI.2025) [PEŁNY: Tab. 3, 4, 5, Rys. 5]
- Dane: każdy zbiór 50 pokazów = 10 trajektorii × 5 pozycji startowych. Liczby prób ewaluacji na prawdziwym robocie w tabelach NIE podane (sukcesy w krokach 5 pkt sugerują ~20 prób — moje wnioskowanie).
- SO-100 (Tab. 3), sukces %: Pick-Place / Stacking / Sorting / średnio
  - ACT (jedno zadanie): 70 / 50 / 25 / 48,3
  - pi0 (3,5 mld param., wiele zadań): 100 / 40 / 45 / 61,7
  - SmolVLA (0,45 mld, wiele zadań): 75 / 90 / 70 / 78,3
- SO-101 (Tab. 4), Pick-Place-Lego (różowy klocek Lego do przezroczystego pudełka, „needs more precise grasping”), jedno zadanie: ACT 70 w rozkładzie / 40 poza (nowe pozycje klocka); SmolVLA 90 / 50.
- Tab. 5 (SO-100 średnio): jedno zadanie bez pretreningu 40; wiele zadań bez pretreningu 51,7; wiele zadań z pretreningiem na danych społeczności 78,3.
- Asynchroniczne wnioskowanie (Rys. 5): sukces 73,3 vs 78,3 synchronicznie; czas Pick-Place 9,70 s vs 13,75 s (10 prób); w 60 s 19 vs 9 cykli.
- [WNIOSEK] 50 pokazów → 70–90% na podnoszeniu małego klocka w znanych pozycjach, ale tylko 40–50% przy nowych pozycjach. Klocek Lego to nie płaska płytka; liczb dla płaskich obiektów NIE ZNALAZŁEM.

C2. HIL-SERL w LeRobot (dokumentacja huggingface.co/docs/lerobot/hilserl) [PEŁNY]
- Wymaga: GPU NVIDIA, gamepad/klawiatura lub ramię-lider SO-101 (lider SO-101 ma przekładnie, które pozwalają mu śledzić ramię wykonawcze — przejęcie sterowania płynniejsze niż z SO-100), plik URDF SO-101 (z repo SO-ARM100) do kinematyki; uczenie w przestrzeni końcówki (x,y,z + chwytak), obraz przycięty do obszaru pracy i zmniejszony do 128×128.
- Pokazy: przykład konfiguracji 15 epizodów; klasyfikator nagrody (ResNet-10) na ~20 epizodach (przykład); epizod 20 s, zadania 5–10 s.
- Zalecane zadania na start: pchnięcie kostki do celu, podniesienie kostki.
- Czas: „training a policy with RL on a real robot in just a few hours” (bez konkretnej liczby); z interwencjami człowieka liczba kroków do maksymalnej nagrody „cut by a quarter” (wykres). Liczby sukcesu dla SO-100/101 w dokumentacji: BRAK.
- Odczyt prądu silników można dodać do obserwacji (`add_current_to_observation`) — „helps detect contact events”.
- Oryginał (Luo i in. 2024, arXiv 2410.21845, Franka) — z pamięci: ~100% sukcesu po 1–2,5 h na zadaniach precyzyjnych — NIEZWERYFIKOWANE w tym przebiegu.

C3. „Live Imitation” (Stanford 2026): NIE ZNALAZŁEM (wyszukiwarka; strona IPRL Stanford wymienia inne tytuły 2026: Play2Perfect, Mixture of Frames Policy, SimToolReal, CHORUS, Masquerade).

C4. „From 12 to 200 Demonstrations: How ACT, Diffusion Policy, SmolVLA and π0.5 Scale on a Low-Cost Arm”, arXiv 2610.37170 (27.10.2026) [PEŁNY: tabela główna, błędy, zalecenia] — NAJBLIŻSZE SPRZĘTOWO (SO-101, STS3215, LeRobot)
- Układ: SO-101 + ramię-lider; 2 kamery USB 640×480 30 fps (przednia stała + na nadgarstku), bez kamery z góry. Zadanie: podnieść zieloną filcową kulkę i włożyć do koszyka; 2 czerwone kulki jako rozpraszacze. 225 pokazów jednego operatora, średnio 17 s na pokaz.
- Sukces (udane/epizody), przy 12 / 25 / 50 / 100 / 200 pokazach:
  - ACT: 1/40, 11/40, 18/40, 37/40, 35/40
  - π0.5 (dostrajany cały „action expert”): 16/40, 28/40, 27/40, 30/40, 29/40
  - SmolVLA: 2/40, 4/40, 21/40, 14/40, 15/40
  - Diffusion Policy (przycięty początek pokazów): 0/20, 6/20, 25/50, 6/30, 12/30; nieprzycięty: 0/20, 1/20, 0/20, 0/30, 2/20
  - π0.5 LoRA: 1/30, 2/30, 1/30, 0/10, 0/10 (łącznie 4/110 vs 130/200 przy dostrajaniu action expert)
- Błędy: SmolVLA w 94/200 epizodów ramię w ogóle nie ruszyło; Diffusion nieprzycięty 106/110. π0.5 dochodził do kulki w 37–38/40 od 25 pokazów, ale przenosił tylko 28–31 → plateau przez CHWYT. ACT przy 12 pokazach zamykał chwytak obok kulki; przy 100–200 dochodził do kulki 59/60 i 60/60.
- Sprzęt do treningu: ACT i Diffusion na A10G; SmolVLA i π0.5 na A100. π0.5 LoRA ~6,3 s/krok na A100 80 GB → 6 000 kroków ≈ 10,5 h (wyliczenie streszczenia, nie autorów). Ewaluacja na RTX 5070 Ti 16 GB.
- Zalecenia autorów: < 50 pokazów → dostrajać wstępnie wytrenowaną politykę (action expert, nie LoRA); ≥ 100 pokazów → najpierw ACT od zera; wyciąć bezczynne klatki na początku pokazów; nie porównywać modeli na 10 epizodach.
- [WNIOSEK] Dla jednej umiejętności „podnieś X” na SO-101: ~100 pokazów (≈ 100 × 17 s ≈ 30 min samego nagrywania + resety, czyli realnie 1–2 h pracy człowieka — moje oszacowanie) daje ACT ~90%. 50 pokazów to ~45–55%. Filcowa kulka jest łatwa do chwytu — płytka będzie trudniejsza.

C5. Inne z arXiv (API, abstrakty) [ABS]
- 2612.10458 (7.12.2026) „Patch, Don't Retrain: Can LLM Agents Program the Weights of a Complex Robot Policy?” — sukces na odłożonych przypadkach 15/60 → 49/60, drgania ~4× mniejsze (szczegółów nie czytałem).
- 2611.12676 (9.11.2026) VLA na szachach (do 256 prawdziwych pokazów; 10 polityk × 25 prób) — chwyt figur szachowych na tanim ramieniu.
- 2602.21203 Squint (II/IX.2026): szybkie wizualne RL sim-to-real, 8 zadań, 15 min na jednym RTX 3090 (większość < 6 min) [ABS].
- 2608.03872 EvoHIL (VIII.2026): HIL-RL z ewoluującą nagrodą, 6 zadań, liczb w abstrakcie brak.
- Społeczność HF (karty modeli) [SNIPPET]: SmolVLA na SO-101 „grab rate” 89% (72/81); ACT 85% (17/20) odkładanie kostki; wiele kart π0/π0.5 dla SO-101 bez zmierzonego sukcesu.
- HIL-SERL na SO-101 z liczbami (godziny, sukces): NIE ZNALAZŁEM.

### D. LLM jako dyrygent umiejętności („grasp(obiekt)” zamiast komend szczęki)

D1. SO-101 Bench, arXiv 2610.36420 (27.10.2026) [PEŁNY — liczby ponownie sprawdzone 2026-12-09]
- Ablacja harnessu (GPT-6.1 Sol, 60 sparowanych epizodów, 30 łatwych + 30 trudnych, TYLKO symulacja):
  - (a) bezpośrednie wywołania narzędzi: 35% (21/60)
  - (b) PyRUA-Lean (kod + segmentacja SAM3 + lokalizacja 3D + IK): 67% (40/60)
  - (c) (b) + oddanie chwytu polityce Galaxea 0.5: 85% (51/60)
  - sama Galaxea 0.5: 53% (32/60)
  → Liczby z zadania (35% → 67% → 85%) POTWIERDZONE.
- 83,2 to INNA liczba: wynik w rankingu na wszystkich 916 epizodach (średnia z 15 komórek zadanie × podział obiektów; 95% CI 80,7–85,7; surowy sukces 83%). 85% to surowy sukces na podzbiorze 60 epizodów.
- Sim → real (45 dopasowanych układów): agent + Galaxea 84% (38/45) sim → 64% (29/45) real; sama Galaxea 67% (30/45) → 53% (24/45). Na real: agent ratuje 10 epizodów, które Galaxea psuje, psuje 5, które Galaxea robi (McNemar p = 0,30 — różnica na real NIEISTOTNA statystycznie); w sim 10 vs 2 (p = 0,04).
- Jak wywoływany chwyt: sygnatury funkcji ani formatu polecenia autorzy NIE podają; model lokalizuje i planuje odłożenie, chwyt oddaje Galaxei, okresowo sprawdza jej wynik i może przejąć/ponowić.
- Polityka chwytu: Galaxea 0.5 dostrojona na 3 629 symulowanych pokazach teleoperacji (18,5 h przy 30 fps), 48 znanych obiektów; bez prawdziwych danych z tego układu.
- [WNIOSEK] Wzór dla użytkownika: LLM decyduje „co i gdzie”, wyuczona polityka robi ostatnie centymetry chwytu. Ale zysk na prawdziwym ramieniu jest mniejszy niż w sim (64% vs 53%, nieistotne przy n = 45).

D2. Gemini Robotics 1.5 (2510.03342) — liczby w `literatura_ogolna.md` N1 [PEŁNY tam]: orkiestrator GR-ER 1.5 + VLA: łączne błędy 22% vs 44,5% z Gemini 2.5 Flash jako orkiestratorem; agent ~80% postępu vs sama VLA ~44%. (Nie powtarzam.)

D3. Hi Robot (Shi i in., Physical Intelligence, arXiv 2502.19417, ICML 2025) [ABS] — VLM wysokiego poziomu wybiera następny krok i przyjmuje uwagi użytkownika; VLA niskiego poziomu wykonuje; 3 platformy (jedno ramię, dwa ramiona, mobilna dwuręczna). Liczb (trafność instrukcji, postęp vs GPT-4o jako planista) w streszczeniu BRAK — nie czytałem pełnego tekstu.

D4. SayCan (2204.01691), Code as Policies (2209.07753) — STARE, opis w `literatura_ogolna.md` N10 [ABS]. Klasyczne „LLM wybiera z listy umiejętności”; umiejętności muszą istnieć.

D5. Servoing with Vision Models (B5 wyżej) to w praktyce też ten wzór: model wizyjny wskazuje cel raz, szybka pętla serwowizji go dociąga (71% vs ok. 29% w pętli otwartej).

### E. Czujnik „chwytak zamknięty na pustym” z serwa STS3215

E1. Rejestry STS3215 [SNIPPET: mapa pamięci Waveshare „ST Servo Memory Map” + aifitlab „FEETECH STS Servo – Memory Table Analysis”; oficjalnej karty katalogowej nie dało się odczytać]
- Present_Current: adres 69 (0x45), 2 bajty, tylko odczyt, jednostka 6,5 mA (prąd fazy silnika).
- Present_Load: adres 60 (0x3C), 0,1% (wypełnienie PWM), bit 10 = kierunek.
- Present_Position: enkoder 12-bitowy (efekt Halla) [SNIPPET, artykuł o chwytaku z Hamburga — strona tams.informatik.uni-hamburg.de NIEOSIĄGALNA z tej sieci].
- LeRobot: w HIL-SERL jest krok `MotorCurrentProcessorStep` (`add_current_to_observation`) — „helps detect contact events, object weights” [PEŁNY, dokumentacja]. Czyli odczyt prądu przez LeRobot jest wspierany.

E2. Zasada i dowody z innych chwytaków
- Robotiq (komercyjne): wykrycie obiektu z prądu/pozycji — palce stają po przekroczeniu limitu prądu i zgłaszają obiekt; instrukcja ostrzega, że przy cienkim obiekcie trzymanym samymi końcówkami detekcja może zawieść [SNIPPET].
- Proteza dłoni: kontakt = prąd > 300 mA (stały próg); skoki prądu dobre tylko do wykrycia pierwszego kontaktu, nie do monitorowania trzymania [SNIPPET].
- „Sensorless strain-bounded grasping of fruit”, arXiv 2608.23983 (VIII/XI.2026) [ABS]: tylko enkoder + „motor effort” serwa; pomidorki koktajlowe: uszkodzenia 8/10 → 1/10, wszystkie przeniesione; sim 92% w zakresie, 0,3% uszkodzeń. Model serwa nieznany.
- LIBERO-10 frontier (2610.30051, w `literatura_ogolna.md` N5): modele same zauważały „palce całkiem zamknięte = chybiony chwyt”; AgentRoboCritic: 9,5% akcji wydanych z już pustym chwytakiem.
- [WNIOSEK] Przy momencie ograniczonym do 15% serwo chwytaka i tak staje na obiekcie. Najprostszy sygnał to POZYCJA końcowa: pusty chwyt = szczęka dochodzi do pozycji „całkiem zamknięte” (z kalibracji); chwyt płytki = szczęka staje wcześniej o grubość płytki. Prąd/obciążenie jako drugi sygnał (zostaje podwyższony, gdy szczęka napiera). Ile tyknięć enkodera daje płytka kilku mm, zależy od długości szczęki — przy założonym promieniu ~8 cm, 3 mm szczeliny ≈ 2° ≈ 24 tyknięcia (12 bit = 0,088°/tyknięcie) — DO ZMIERZENIA, to tylko rachunek orientacyjny.
- Gotowy przepis „SO-101: wykryj pusty chwyt z prądu/pozycji” z liczbami: NIE ZNALAZŁEM.

---
# SYNTEZA

## 0. Najważniejsze (krótko)
1. Najmocniejszy wynik dla tanich ramion: przeniesienie chwytu z LLM do szybkiej pętli poniżej LLM. SO-101 Bench (sim): ten sam GPT-6.1 Sol 35% (bezpośrednie ruchy) → 67% (kod + segmentacja + IK) → 85% (+ wyuczona polityka chwytu); na prawdziwym SO-101 64% vs 53% samej polityki (n = 45, nieistotne) [PEŁNY]. Servoing with Vision Models: 71% vs ok. 29% w pętli otwartej [ABS].
2. Uczenie z pokazów na SO-101 działa, ale potrzeba ok. 100 pokazów na jedną umiejętność, żeby dojść do ~90% (ACT 37/40 przy 100; 18/40 przy 50; 1/40 przy 12) — na łatwym obiekcie (filcowa kulka) [PEŁNY]. π0.5 lepszy przy małej liczbie pokazów (16/40 przy 12), ale plateau ~75% przez chwyt. SmolVLA: 50 pokazów → 90% / 50% (znane / nowe pozycje klocka Lego) [PEŁNY].
3. Płaskie obiekty: najlepiej udokumentowany trik to „dosuń do krawędzi / ściany, chwyć z boku za wystającą część”: 86% z miękką dłonią (Bimbo 2019), 78% (abstrakt) / 56% (pełny zbiór obiektów) z prostym chwytakiem dwuszczękowym i RL (Zhou, Held 2022). Liczb dla SO-101 i płytek: NIE ZNALAZŁEM.
4. Detektory chwytu (GG-CNN, Contact-GraspNet, AnyGrasp) wymagają kamery GŁĘBI i są robione dla obiektów 3D; w niezależnym teście całego potoku spadają z 90–93% do 33–73% [ABS/SNIPPET]. Dla płytki na macie i kamer RGB użytkownika — słabe dopasowanie.
5. Przyssawka do SO-100/101: NIE ZNALAZŁEM gotowej. Paznokieć / cienkie końcówki / palce Fin-Ray: są projekty i artykuły, ale bez liczb sukcesu na SO-101.
6. „Live Imitation” (Stanford 2026): NIE ZNALAZŁEM. HIL-SERL na SO-101 z liczbami: NIE ZNALAZŁEM (dokumentacja mówi tylko „a few hours”).

## 1. Rejestr rozwiązań (z liczbami)

| # | Rozwiązanie | Liczby | Sprzęt / dane | Źródło, głębokość |
|---|---|---|---|---|
| R1 | Dosuń do krawędzi stołu, chwyć wystającą część (slide-to-edge) | 86% średnio (najlepsza strategia na obiekt), ≥ 60% każdy z 16 obiektów, 320 prób; karta 0,8 mm | miękka SoftHand + KUKA | Bimbo 2019 [PEŁNY] |
| R2 | Dopchnij do ściany, obróć, chwyć z boku (RL, extrinsic dexterity) | 78% (abstrakt), 56% jedna polityka na pełnym zbiorze; per obiekt 0/10–9/10 | prosty chwytak dwuszczękowy | Zhou, Held 2022 [ABS+SNIPPET] |
| R3 | Paznokieć / cienka końcówka / Fin-Ray | brak liczb sukcesu; „nails” do 200 µm grubości | druk 3D | Babin & Gosselin 2018, SUTD, MakerWorld [SNIPPET] |
| R4 | Przyssawka na SO-101 | NIE ZNALAZŁEM | pompa + zawór (DIY) | — |
| R5 | Serwowizja z kamery nadgarstka + cele z modeli wizyjnych | 71% vs ok. 29% pętla otwarta; ok. 21% dla naśladowania z 1000+ pokazów | RGB-D na nadgarstku | SVM 2502.13964 [ABS] |
| R6 | Detektory chwytu (GG-CNN / Contact-GraspNet / AnyGrasp) | 84%/81% (GG-CNN adversarial), > 90%, 93,3% w artykułach; w GraspBench całe potoki 44–73% (AnyGrasp 48%, CGN 33% wg snippetu) | kamera głębi, GPU | [SNIPPET/ABS] |
| R7 | ACT na SO-101 | 1/40, 11/40, 18/40, 37/40, 35/40 przy 12/25/50/100/200 pokazach | lider SO-101, GPU klasy A10G | 2610.37170 [PEŁNY] |
| R8 | π0.5 (action expert) na SO-101 | 16/40 (12 pok.), 28/40 (25), 27/40 (50), 30/40 (100); LoRA 4/110 | GPU A100 do treningu | 2610.37170 [PEŁNY] |
| R9 | SmolVLA na SO-100/101 | SO-100 średnio 78,3% (50 pok./zadanie); SO-101 Lego 90% / 50% OOD; w 2610.37170 tylko 21/40 przy 50, „nie ruszył” 94/200 | GPU | 2506.01844 [PEŁNY], 2610.37170 [PEŁNY] |
| R10 | HIL-SERL w LeRobot | „a few hours”; ~15 pokazów + klasyfikator nagrody; liczb dla SO-101 BRAK | GPU, gamepad lub lider, URDF | dokumentacja [PEŁNY] |
| R11 | LLM pisze kod + oddaje chwyt polityce | 35% → 67% → 85% (sim, n = 60); real 64% vs 53% (n = 45) | polityka chwytu (tu 3 629 pokazów sim) | SO-101 Bench [PEŁNY] |
| R12 | Czujnik pustego chwytu (pozycja + prąd STS3215) | progi dla SO-101 NIE ZNALAZŁEM; rejestry: prąd adres 69 × 6,5 mA, obciążenie adres 60 × 0,1% | zero kosztu | [SNIPPET] + dokumentacja LeRobot [PEŁNY] |

## 2. Opcje dla tego użytkownika — ranking (koszt vs spodziewany zysk) [WNIOSEK]

Założenia: jest SO-101 bez ramienia-lidera, 3 kamery RGB, kod z `move_xyz` + IK, zatrzymanie przy oporze, LLM 6–8 s na wywołanie. Teraz: płytka 0/5 (Opus), 4 płytki w 32 min pchaniem (Fable). Cel: płytka podniesiona i odłożona.

1. **Odczyt stanu chwytaka po każdym zamknięciu (pozycja szczęki + prąd) zwracany modelowi razem z wynikiem akcji.**
   Koszt: 0 zł, ok. 1–2 h kodu. Zysk: sam nie podniesie sukcesu chwytu, ale usuwa „ruchy z pustym chwytakiem” (9,5% akcji w AgentRoboCritic) i jest warunkiem automatycznych ponowień w opcji 2.
   Pomiar: 20 zamknięć (10 na płytce, 10 na pustym) → trafność klasyfikacji „trzyma / pusty” x/20; cel ≥ 19/20.

2. **Skryptowy prymityw `pick(piksel lub nazwa)` poniżej LLM: zgrubny dojazd z kamery z góry → wyśrodkowanie płytki między szczękami w kamerze nadgarstka (pętla 10–30 Hz, bez LLM) → zjazd do kontaktu z matą (stop po prądzie/pozycji) → zamknięcie → weryfikacja (opcja 1) → do 3 ponowień.**
   Koszt: 0 zł, 1–3 dni kodu; zero pokazów. LLM robi 1–2 wywołania na płytkę zamiast kilkunastu. Zysk wg analogii: SVM 71% vs ok. 29% pętli otwartej; SO-101 Bench 35% → 67% przy przejściu z ruchów LLM na kod z percepcją.
   Pomiar: chwyt płytki z losowych miejsc maty x/20 i minuty na płytkę (dziś ok. 8 min/płytkę u Fable); kryterium np. ≥ 16/20 i < 1 min.

3. **Cienkie, sztywne końcówki szczęk („paznokieć”, np. wkładka 0,5–1 mm) + chwyt „zgarniający”: nieruchoma szczęka stoi na macie za płytką, ruchoma jedzie po macie i dosuwa płytkę.**
   Koszt: kilka–kilkanaście zł (druk 3D, blaszka), 2–4 h. Zysk: celuje dokładnie w zjawisko, które dało tkaninę 3/8 (szczęka zgarnęła brzeg). Liczb dla SO-101: NIE ZNALAZŁEM — to hipoteza.
   Pomiar: ten sam test x/20 z opcji 2, przed i po wymianie końcówek (te same 20 pozycji).

4. **Prymityw nieprehensylny `push_to_fence` + chwyt z boku: wydrukowany niski płotek/krawędź na macie; płytkę dopchnąć, aż wystaje lub się oprze, potem chwyt z boku.**
   Koszt: 0–10 zł, 0,5–1 dzień. Zysk: najlepiej udokumentowany wzór dla płaskich obiektów (86% R1, 56–78% R2); Fable już sam odkrył pchanie — tu tylko zamieniamy je w jedną komendę.
   Pomiar: x/20 płytek podniesionych z losowych miejsc + średni czas na płytkę.

5. **Wyuczona umiejętność `grasp_tile` (ACT od zera) wołana przez LLM.**
   Koszt: ramię-lider SO-101 (użytkownik go nie ma; zestaw lidera ok. 100–130 USD — szacunek, nie sprawdzałem cen) albo teleoperacja gamepadem przez IK; GPU do treningu; ok. 100 pokazów ≈ 1–2 h pracy człowieka (moje oszacowanie z 17 s/pokaz + resety). Zysk: na łatwym obiekcie 37/40 przy 100 pokazach, 18/40 przy 50; dla płytki nieznane, a wcześniejsze opcje 2–4 często wystarczą.
   Pomiar: krzywa „pokazy do kryterium”: x/20 przy 25, 50, 100 pokazach; minuty człowieka na nagrania.

6. **Przyssawka DIY (mała pompa + zawór + przyssawka zamiast/obok szczęki) albo HIL-SERL.**
   Koszt: przyssawka ok. 50–150 zł i dzień pracy mechanicznej (szacunek); HIL-SERL: GPU, gamepad, „a few hours” na zadanie + nauka narzędzia. Zysk: przyssawka mogłaby niemal rozwiązać płaskie płytki, ale gotowego rozwiązania dla SO-101 ani liczb NIE ZNALAZŁEM; HIL-SERL bez liczb dla SO-101. Najwyższa niepewność.
   Pomiar: x/20 jak wyżej; dla HIL-SERL dodatkowo godziny do 18/20 i liczba interwencji człowieka na godzinę.

Kolejność praktyczna: 1 → 2 → 3 (ta sama procedura testowa 20 prób, porównanie przed/po) → 4 jeśli 2+3 < 16/20 → 5 tylko, jeśli skrypty utkną poniżej ~70%.

## 3. Ograniczenia
- Ok. 30 wywołań narzędzi. Wiele źródeł tylko jako [ABS] lub [SNIPPET]. Nie czytałem pełnych tekstów: Hang 2019, Babin 2018, FlatLab, 2608.26883, Hi Robot (liczby), GraspBench (tabele), Squint (wyniki real), HIL-SERL oryginał.
- Strona tams.informatik.uni-hamburg.de nieosiągalna z tej sieci (DNS). GitHub tylko przez snippety.
- Ceny (lider, przyssawka) to moje szacunki — niesprawdzone.

## Źródła
- Bimbo i in. 2019: https://pmc.ncbi.nlm.nih.gov/articles/PMC7805883 ; Hang, Morgan, Dollar 2019: https://robotpilab.github.io/publication/pre-grasp-sliding
- Zhou, Held 2022: https://arxiv.org/abs/2211.01500 ; https://sites.google.com/view/grasp-ungraspable
- FlatLab: https://arxiv.org/abs/2608.14049 ; Active-surface gripper: https://arxiv.org/abs/2608.26883 ; Picking by Tilting: https://arxiv.org/html/2411.16055v1
- Fingernail: https://www.sciencenews.org/article/robots-fingernails-grasp-thin-edges ; https://www.sutd.edu.sg/research-project-listing/a-soft-gripper-with-retractable-nails-for-advanced-grasping-and-manipulation/ ; https://researchr.org/publication/BabinG18
- SO-101 dodatki: https://makerworld.com/models/2075813 ; https://openelab.io/products/seeed-studio-so-arm101-pro-flexible-gripper ; https://github.com/TheRobotStudio/SO-ARM100
- GG-CNN: https://arxiv.org/abs/1804.05172 ; Contact-GraspNet: https://arxiv.org/abs/2103.14127 ; AnyGrasp: https://arxiv.org/abs/2212.08333 ; GraspBench: https://arxiv.org/abs/2611.07651
- SVM: https://arxiv.org/abs/2502.13964
- SmolVLA: https://arxiv.org/abs/2506.01844 ; 12→200 pokazów: https://arxiv.org/abs/2610.37170 ; Squint: https://arxiv.org/abs/2602.21203 ; Patch, Don't Retrain: https://arxiv.org/abs/2612.10458
- HIL-SERL LeRobot: https://huggingface.co/docs/lerobot/hilserl ; oryginał: https://arxiv.org/abs/2410.21845
- SO-101 Bench: https://arxiv.org/abs/2610.36420 ; Hi Robot: https://arxiv.org/abs/2502.19417 ; Gemini Robotics 1.5: https://arxiv.org/abs/2510.03342
- STS3215 rejestry: https://docs.waveshare.com/Memory_Map_Explanation/ST_Servo_Memory_Map_Explanation ; https://aifitlab-wiki.super.site/feetech-servo-motor-docs/feetech-sts-servo-memory-table-analysis
- Detekcja z prądu: https://blog.robotiq.com/knowledge/how-object-detection-works-on-robotiq-grippers ; https://arxiv.org/abs/2608.23983
