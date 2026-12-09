# Uczenie rozumienia otoczenia z własnej interakcji robota i z predykcyjnych modeli świata — rejestr metod, liczby, koszt (stan na 2026-12-09)

Notatka robocza (tylko literatura; nic nie uruchamiałem; nie zmieniałem plików projektu). Kontekst: tanie ramię SO-101, kamery: telefon z góry, USB na nadgarstku, kamerka z przodu; laptop/Mac albo jedna konsumencka karta GPU; potrzebna szybka pętla ≥10–30 Hz pod wolnym planistą LLM. Projekt już wie z symulacji (E1, `model_siebie_i_schemat_ciala.md`), że „model ciała z gaworzenia” daje lepszy start niż nauka od zera, ale przegrywa z dobrze zrobioną klasyczną regulacją.

**Oznaczenia:** [PEŁNY] = czytany pełny tekst (wybiórczo: tabele, wyniki, ograniczenia); [ABS] = tylko abstrakt (z API export.arxiv.org); [SNIPPET] = fragment z wyszukiwarki lub streszczenie wtórne; [NOTATKA] = liczba przejęta z wcześniejszej notatki projektu `research_notes/Oszczędny trening modeli od zera/robotyka_modele_swiata.md`, gdzie była sprawdzona u źródła (tam [PT]). „NIE ZNALAZŁEM” = szukałem i nie znalazłem.

**Słowniczek (raz):** *samonadzór* (self-supervision) — etykiety bierze się z samego doświadczenia (np. czy chwytak się zamknął na czymś), bez człowieka; *gaworzenie* (motor babbling) — losowe ruchy bez zadania, żeby poznać ciało/świat; *model świata* (world model) — sieć przewidująca, co się stanie po akcji; *planowanie w modelu* (MPC, CEM) — próbowanie wielu akcji „w głowie” i wybór najlepszej; *reprezentacja wizualna* (PVR) — zamrożony enkoder obrazu, na którym uczy się mała polityka; *nieznane obiekty* (unseen/novel) — obiekty nieużyte w treningu.

(Zapis przyrostowy zakończony 2026-12-09.)

## 1. Klasyczne samonadzorowane uczenie z interakcji (chwyty, pchnięcia, kłucie, deskryptory)

### Takeaway
Samonadzór z prób robota działa i uogólnia na nieznane obiekty, ale tylko przy dużej skali: od ~50 tys. prób / 700 h (Pinto & Gupta: 66% chwytu nowych obiektów) przez 580 tys. prób / ok. 800 h robota (QT-Opt: 96% na nieznanych) do 800 tys. prób na 6–14 ramionach (Levine: 10–20% porażek). Wyjątki „tanie” (VPG: kilka godzin na jednym ramieniu; Dense Object Nets: ~20 min treningu na zbiór scen) zawężają zadanie — prymitywy akcji z kamerą głębi z góry albo deskryptory obiektu bez nauki ruchu. Wszystkie te wyniki są z lat 2015–2019 (starsze; sprzęt przemysłowy, kamery głębi, kalibracja).

### Cited Findings
**Chwytanie metodą prób i błędów**
- Pinto & Gupta 2015/2016 (ICRA 2016) [PEŁNY]: 50 567 prób (zbiór: 40 287 prób losowych + 7307 z etapów wieloetapowych + 2973 test), **700 h** na robocie Baxter; odsetek udanych chwytów w danych losowych tylko **8,05%** (w etapach z siecią 38,41%); CNN z 18 mln nowych parametrów (inicjalizacja z ImageNet), 18 kątów chwytu jako klasyfikacja binarna nad wycinkami — [arXiv 1509.06825](https://arxiv.org/abs/1509.06825)
- Pinto & Gupta [PEŁNY]: dokładność na odłożonym zbiorze testowym 79,5% (sieć od zera 64,6% wobec 76,9% z pretreningiem ImageNet; +1 etap „trudnych negatywów” 79,3% — „just 2K grasps improve more than from 20K random grasps”); heurystyka geometryczna max 62,1%, kNN 69,4%, liniowy SVM 73,3%; **na prawdziwym robocie odsetek chwytów nowych obiektów 66%** — [arXiv 1509.06825](https://arxiv.org/abs/1509.06825)
- Levine i in. 2016 (IJRR 2018) [PEŁNY]: **ponad 800 tys. prób w 2 miesiące, 6–14 ramion naraz**; losowe komendy dawały 10–30% sukcesu, na końcu zbierania ~70%; połowa danych z losowych chwytów. Odsetek **porażek** na obiektach testowych (z odkładaniem, N=100): losowo 69%, ręcznie zaprojektowany chwyt 35%, otwarta pętla 43%, **ich metoda 20%**; bez odkładania (pierwsze 10/20/30 prób): 10,0% / 17,5% / 17,5% — [arXiv 1603.02199](https://arxiv.org/abs/1603.02199)
- Levine i in. — skalowanie danych (bez odkładania, porażki w pierwszych 10 próbach): 12% danych → 52,5%; 25% → 30,0%; 50% → 25,0%; 100% → 10,0% (czyli ~100 tys. prób to wciąż ponad połowa porażek) — [arXiv 1603.02199](https://arxiv.org/abs/1603.02199)
- QT-Opt (Kalashnikov i in. 2018) [PEŁNY]: 580 tys. prób na 7 robotach, zebrane przez 4 miesiące, **ok. 800 robo-godzin**; Q-funkcja >1,2 mln parametrów; tylko RGB z kamery „zza ramienia”; obiekty testowe niewidziane w treningu: **96%** (580 tys. off-policy + 28 tys. on-policy), 87% (tylko 580 tys. off-policy), wobec Levine 78% (900 tys. chwytów) i 67% (Levine na 400 tys. ich danych); opróżnianie kosza (28 obiektów, 30 prób): 88% / 88% / 76% w pierwszych 10/20/30; dodatkowe 28 tys. prób on-policy działa jak „wyszukiwanie trudnych negatywów” — [arXiv 1806.10293](https://arxiv.org/abs/1806.10293)
- Gupta i in. 2018 „Robot Learning in Homes” [ABS]: tani manipulator mobilny **poniżej 3 tys. USD**; 28 tys. chwytów w kilku domach; tanie roboty dają zaszumione etykiety (błędy wykonania i kalibracji) — jawny model szumu jako zmiennej ukrytej daje +10%; model z danych domowych +43,7% wobec modelu z laboratorium na nowych obiektach w nieznanych domach — [arXiv 1807.07049](https://arxiv.org/abs/1807.07049)

**Pchanie, kłucie, przewidywanie skutków ruchu**
- Agrawal i in. 2016 „Learning to Poke by Poking” [PEŁNY]: **ponad 400 h interakcji, ponad 100 tys. pchnięć, tylko 16 różnych obiektów** (Baxter); wspólny model w przód (w przestrzeni cech) i odwrotny (jaka akcja przeprowadza obraz A w obraz B); przesuwa też obiekt o niewidzianej geometrii (czerwony kubek) do celu dalszego niż w danych treningowych; autorzy pokazują też ograniczenia (np. nie umie obejść przeszkody) — [arXiv 1606.07419](https://arxiv.org/abs/1606.07419)
- Visual Foresight (Ebert i in. 2018) [PEŁNY]: model przewidywania wideo + planowanie (visual MPC); dane **w pełni autonomiczne: 20 tys. trajektorii pchania + 15 tys. z chwytakiem** (losowe podnoszenie z „odruchem chwytnym”, ~20% trajektorii z jakimś chwytem); pchanie na dużą odległość 20 / 45 / 66% sukcesu zależnie od śledzenia celu (najlepiej sieć rejestracji obrazów), krótkie 83%; zestaw 10 trudnych zadań pchania/chwytu + 6 składania tkaniny jednym modelem: 75% vs 18,75% dla bazowego z kalibrowaną kamerą; uogólnia na niewidziane obiekty sztywne i odkształcalne — [arXiv 1812.00568](https://arxiv.org/abs/1812.00568)
- RoboNet (Dasari i in. 2019) [ABS]: 15 mln klatek z 7 platform; pretrening na RoboNet + dostrojenie na odłożonym robocie (Franka/Kuka) bije trening tylko na tym robocie, który używa 4–20× więcej danych — [arXiv 1910.11215](https://arxiv.org/abs/1910.11215)

**Pchanie + chwytanie, rzucanie (Zeng)**
- VPG (Zeng i in. 2018) [PEŁNY]: dwie sieci w pełni konwolucyjne przewidują wartość pchnięcia/chwytu dla każdego piksela mapy wysokości (kamera RGB-D zamocowana na stałe, piksel = 2 mm); nagroda tylko za udany chwyt; „less than a few hours of robot time” na jednym ramieniu (UR5); autonomiczny reset: gdy stół pusty, robot zrzuca n=30 obiektów z powrotem; w symulacji (losowe 30 obiektów) VPG: ukończenie 100%, sukces chwytu 67,7%, efektywność 60,9% wobec samego chwytania 90,9% / 55,8% / 55,8%; uogólnia na nowe obiekty — [arXiv 1803.09956](https://arxiv.org/abs/1803.09956)
- TossingBot (Zeng i in. 2019) [ABS]: chwytanie i rzucanie dowolnych obiektów, 500+ podniesień/h, 85% celności rzutu; uczenie poprawki (residuum) nad fizycznym modelem rzutu; uogólnia na nowe obiekty i miejsca celu — [arXiv 1903.11239](https://arxiv.org/abs/1903.11239)

**Samonadzorowane deskryptory/punkty kluczowe**
- Dense Object Nets (Florence, Manuelli, Tedrake 2018) [PEŁNY]: robot sam objeżdża scenę kamerą RGB-D na ramieniu, rekonstrukcja 3D daje „za darmo” pary pikseli odpowiadających sobie między ujęciami (~315 obrazów na scenę po przerzedzeniu); trening **ok. 20 minut**; 47 obiektów, 275 scen (m.in. 8 czapek, 15 butów, 15 kubków); automatyczne maski obiektu + losowanie tła są potrzebne do spójności między scenami; chwyt konkretnego punktu na zdeformowanym obiekcie i przenoszenie chwytu w klasie — ale **obiekt musi być wcześniej „obejrzany” (sceny z tym obiektem/klasą)**, a człowiek przestawiał obiekty między nagraniami — [arXiv 1806.08756](https://arxiv.org/abs/1806.08756)

### Inferences
- Rachunek „ile prób na ile uogólnienia” (moje wyliczenie z liczb wyżej): ~50 tys. prób (700 h, 1 robot) → 66% chwytu nowych obiektów; ~100 tys. (12% danych Levine) → ~50% porażek; ~580–800 tys. (≈800 h, 7–14 robotów) → 80–96%. Dla jednego SO-101 przy ~1 próbie/20–40 s (szacunek własny, nie z literatury) 10 tys. prób to ~55–110 h pracy — więc skala Pinto/QT-Opt jest dla jednej osoby nierealna.
- Wąskim gardłem nie jest obliczenie, tylko niski odsetek sukcesów na starcie (8% w danych losowych Pinto; 10–30% Levine) i potrzeba resetu sceny. Tanie wyjątki (VPG, TossingBot) zawdzięczają szybkość prymitywom akcji z góry ustalonym (chwyt pionowy w punkcie mapy wysokości) i automatycznemu resetowi.
- Dense Object Nets to najtańsza w tej grupie „percepcja z własnego ruchu” (robot porusza kamerą, nie obiektem), ale wymaga głębi i rekonstrukcji 3D; dla SO-101 z kamerą na nadgarstku bez głębi analog musiałby brać zgodność pikseli z innego źródła (np. gotowego śledzenia punktów) — to wniosek, nie wynik z literatury.

### Gaps
- Pinto & Gupta: nie wyciągnąłem z PDF liczby obiektów nowych w teście robota ani rozbicia „seen vs novel” poza 66% dla nowych.
- Levine 2016 i QT-Opt: częstotliwości pętli serwowania nie znalazłem w przejrzanych fragmentach.
- VPG: liczby prób/czasu treningu w realnym świecie (dokładne) nie wyciągnąłem; jest tylko „less than a few hours”.
- Visual Foresight: łącznego czasu robota na 35 tys. trajektorii nie znalazłem.

## 2. Nowoczesne predykcyjne modele świata (V-JEPA 2-AC, DINO-WM, Cosmos, Genie, TD-MPC2, DreamerV3; nowsze 2026)

### Takeaway
V-JEPA 2-AC naprawdę planuje pick-and-place bez danych z nowego laboratorium (65–80% dla kubka, 10 prób na komórkę), ale: (a) „nowe roboty” to **ten sam typ robota co w danych (Franka)**, tylko w 2 laboratoriach spoza DROID — to nie jest przeniesienie na inne ciało; (b) planowanie trwa **16 s na akcję na RTX 4090** (≈0,06 Hz), czyli 2–3 rzędy wielkości za wolno dla pętli 10–30 Hz; (c) ukryty koszt to enkoder z >1 mln h wideo. Modele świata nadają się dziś do warstwy wolnej (sprawdzanie planu, przewidywanie porażki, trening polityki „w wyobraźni”), nie do szybkiej pętli. Najnowsze prace (2026) idą w dwie strony: dane z autonomicznej zabawy robota (PlayWorld: 30 h, model wideo SVD, 8×H200 przez 2 dni) i tańsze planowanie (RS-JEPA: 44× mniej wywołań modelu; LeWorldModel: 15M parametrów, <1 s na plan, tylko symulacja).

### Cited Findings
**V-JEPA 2 / V-JEPA 2-AC (Meta, czerwiec 2025) — sprawdzone u źródła**
- Dane i model [PEŁNY, HTML do ~100 tys. znaków]: „approximately 62 hours of unlabeled video from the raw Droid dataset” (abstrakt: „less than 62 hours”); **23 tys. trajektorii z DROID, w tym udane i nieudane**; predyktor ~300M parametrów (24 warstwy, 16 głów, wymiar 1024); wejście: „uncalibrated low-resolution monocular RGB camera” — [arXiv 2506.09985](https://arxiv.org/html/2506.09985)
- Wdrożenie [PEŁNY]: zero-shot na **Franka Emika Panda z chwytakami RobotiQ w dwóch laboratoriach**, których nie ma w DROID (DROID to też Franka) — [arXiv 2506.09985](https://arxiv.org/html/2506.09985)
- Wyniki [PEŁNY] (10 prób na komórkę; średnia z 2 laboratoriów): V-JEPA 2-AC — sięganie 100%, chwyt kubka 65%, chwyt pudełka 25%, sięganie z obiektem 75% / 75%, **pick-and-place kubek 80%, pudełko 65%**; Octo — 100 / 15 / 0 / 15 / 70 / 15 / 10%; Cosmos (tylko laboratorium 2) — sięganie 80%, chwyt 0% / 20%, pick-and-place 0% / 0%; V-JEPA 2-AC w laboratorium 2: 100 / 60 / 20 / 60 / 70 / 80 / 50% — [arXiv 2506.09985](https://arxiv.org/html/2506.09985)
- Koszt planowania [PEŁNY]: CEM 800 próbek × 10 iteracji, horyzont 1, **16 s na akcję**; Cosmos 80 próbek × 10 iteracji, **ok. 4 min na akcję**; „a single NVIDIA RTX 4090 GPU”; akcje ograniczone do kuli L1 o promieniu 0,075 ≈ maks. **13 cm ruchu końcówki na akcję**; pick-and-place przez 3 podcele (4, 10 i 4 kroki); sięganie kończy się <4 cm od celu — [arXiv 2506.09985](https://arxiv.org/html/2506.09985)
- Ograniczenia podane przez autorów [PEŁNY]: ręczne próbowanie położeń kamery „before settling on one that worked well”; podstawa robota często niewidoczna → oś akcji źle określona → błędy modelu; ograniczony długi horyzont; cel musi być obrazem — [arXiv 2506.09985](https://arxiv.org/html/2506.09985)
- Koszt enkodera [NOTATKA]: >1 mln h wideo + ~1 mln obrazów; ViT-g ~1 mld parametrów; pełna rozdzielczość „roughly 60 GPU-years” (A100), progresywna rozdzielczość skraca 8,4×; dodanie drugiej kamery „degraded performance” — [arXiv 2506.09985](https://arxiv.org/abs/2506.09985)

**DINO-WM, JEPA-WM, LeWorldModel, RS-JEPA, Slot-JEPA**
- DINO-WM [NOTATKA]: zamrożony DINOv2 (patche), predyktor ViT ~19M; dane offline 1–18,5 tys. trajektorii na środowisko; sukces Maze/Wall/Reach/PushT 0,98/0,96/0,92/0,90; CEM **53 s na plan** (A6000); planowanie gradientowe dużo gorsze; sam token CLS 0,44 na PushT; brak realnego robota — [arXiv 2411.04983](https://arxiv.org/abs/2411.04983)
- JEPA-WM (grudzień 2025) [NOTATKA]: enkodery DINO biją V-JEPA; DROID 48,2 vs V-JEPA-2-AC 42,9; „gradient-based methods perform very poorly compared to sampling-based ones” — [arXiv 2512.24497](https://arxiv.org/abs/2512.24497)
- LeWorldModel (marzec 2026) [NOTATKA]: 15M parametrów, „trainable on a single GPU in a few hours”, planowanie <1 s (48× szybciej niż modele na enkoderach fundamentowych); tylko symulacja, przegrywa w Two-Room — [arXiv 2603.19312](https://arxiv.org/abs/2603.19312)
- RS-JEPA (29.11.2026) [ABS + fragmenty PDF]: górny poziom hierarchii modeluje, **gdzie dojdzie własny dolny planer** („model siebie”), a nie świat; ~10 tys. epizodów samodoskonalenia na zestaw (LIBERO, RoboCasa, symulacja); 50,7% na LIBERO-Long przy **~44× mniej wywołań modelu na decyzję** niż V-JEPA 2-AC przy równym sukcesie (18× w punktach pracy); zamiana modelu siebie na górny model świata „loses most of the gain”; realny robot: tanie ramię **Seeed reBot B601-RS**, kamera zewnętrzna + na nadgarstku (RealSense), cele jako obrazy, 6 zadań × 20 prób; samodoskonalenie podnosi sukces (tabeli wyników per zadanie nie odczytałem poprawnie z pdftotext); start z demonstracji teleoperowanych — [arXiv 2611.39342](https://arxiv.org/abs/2611.39342)
- Slot-JEPA (październik 2026) [ABS + fragment]: rozkład cech JEPA na „sloty” obiektów + maski; pretrening 10 epok na **8× RTX 4090 ok. 30 h**; lepsze planowanie w 6 środowiskach płaskich i 4 zadaniach ramienia (benchmark REALM-JEPA); realnego robota nie znalazłem — [arXiv 2610.28074](https://arxiv.org/abs/2610.28074)

**Modele świata z autonomicznej zabawy robota (2026)**
- PlayWorld (Princeton, marzec 2026) [PEŁNY częściowo, HTML do 100 tys. znaków]: stanowisko DROID (Franka) bez zmian sprzętu; **30 h autonomicznej zabawy** (3 zestawy obiektów) vs 6 h demonstracji ludzi i 6 h zabawy sterowanej przez ludzi; do **8 h ciągłego autonomicznego zbierania**; VLM proponuje polecenia, gotowe polityki językowe je wykonują; bezpieczeństwo: limity ruchu na stawach + VLM wykrywa obiekty dryfujące do granicy zasięgu, a polityka odkłada je z powrotem; człowiek tylko okazjonalnie nadzoruje i resetuje — [arXiv 2603.09030](https://arxiv.org/abs/2603.09030)
- PlayWorld — model i koszt [PEŁNY częściowo]: Stable Video Diffusion inicjalizowany wagami z DROID; 7 klatek historii → 5 przyszłych, 5 Hz, 3 kamery 320×192, 50 kroków odszumiania; trening **8×H200, batch 64, 2 dni**; szybkości generowania nie podano — [arXiv 2603.09030](https://arxiv.org/html/2603.09030)
- PlayWorld — wyniki [PEŁNY częściowo]: dane z zabawy dają lepsze przewidywanie kontaktu niż demonstracje (LPIPS dla „missed grasp” 0,064 vs 0,080; „slide” 0,073 vs 0,090); udział nieznanych obiektów w treningu 0% → 100% poprawia LPIPS 0,0991 → 0,0705 (owoce); korelacja przewidywanego i realnego sukcesu 18 polityk **r = 0,8766** (20 prób realnych na politykę); RL w modelu (DSRL) na polityce dyfuzyjnej z **<10 demonstracji** daje do **+65%** sukcesu w realu (dokładnych liczb przed/po nie znalazłem w przeczytanej części); ograniczenia: zbieranie nieefektywne próbkowo, halucynacje modelu — [arXiv 2603.09030](https://arxiv.org/html/2603.09030)

**Cosmos, Genie, Dreamer, TD-MPC2**
- Cosmos [ABS]: otwarta platforma „world foundation models” do dostrajania na własne zastosowania (kuracja wideo, tokenizatory, modele); jako planer w porównaniu V-JEPA 2: ~4 min/akcję i 0% pick-and-place (wyżej) — [arXiv 2501.03575](https://arxiv.org/abs/2501.03575)
- Genie [ABS]: 11 mld parametrów; uczony z wideo bez etykiet akcji — [arXiv 2402.15391](https://arxiv.org/abs/2402.15391)
- DayDreamer [NOTATKA]: model świata uczony od zera na sprzęcie, jedna karta GPU; UR5 pick-and-place z obrazu 2,5 obiektu/min po 8 h (2 Hz), XArm 3,1/min po 10 h (~0,5 Hz); A1 chodzi po ~1 h (20 Hz) — [arXiv 2206.14176](https://arxiv.org/abs/2206.14176)
- TD-MPC2 / DreamerV3 [NOTATKA]: TD-MPC2 domyślnie 5M parametrów, 3,6×10^10 FLOPs na decyzję, 27 FPS ewaluacji (wg MR.Q); DreamerV3 12M–400M, jedna A100 na agenta; w zadaniach offline DINO-WM bez nagrody TD-MPC2 0,00, DreamerV3 0,64/0,30 na Reach/PushT — [TD-MPC2](https://arxiv.org/abs/2310.16828), [DreamerV3](https://arxiv.org/abs/2301.04104), [MR.Q](https://arxiv.org/abs/2501.16142)
- DreamZero-SO101 [SNIPPET, tylko z wyszukiwarki]: otwarty „world-action model” dla SO-101 (kwiecień 2026), dostrojony z Wan2.1-I2V-14B na 715 epizodach społeczności LeRobot (teleoperacja, nie autonomiczna zabawa); strona projektu nieosiągalna z tej sesji (host vizuara-ai-lab.github.io nie rozwiązuje się) — liczby NIESPRAWDZONE — [wynik wyszukiwania](https://vizuara-ai-lab.github.io/dreamzero-so101/index.html)

### Inferences
- Częstotliwość (moje wyliczenia): V-JEPA 2-AC 1/16 s ≈ 0,06 Hz; DINO-WM ~0,02 Hz na plan; Cosmos ~0,004 Hz. Do 10–30 Hz brakuje 2–4 rzędów wielkości. Nawet RS-JEPA (44× mniej wywołań) dałoby ~0,36 s/decyzję przy tej samej sieci — wciąż za wolno na szybką pętlę, ale już w zasięgu warstwy pośredniej (1–3 Hz).
- Jedyny sprawdzony sposób, by model świata „działał szybko”, to **amortyzacja**: model świata trenuje małą politykę/aktora (DayDreamer, PlayWorld+DSRL), a w pętli chodzi tylko polityka. To pasuje do układu projektu: wolny planista + model świata jako „sędzia”/symulator, szybka pętla = mała polityka lub klasyczne sterowanie.
- 16 s/akcję i 13 cm maks. ruchu dotyczą RTX 4090; na Macu/laptopie bez takiej karty V-JEPA 2-AC (enkoder ~1 mld + predyktor 300M, 8000 wywołań na akcję) będzie wolniejsze — wniosek, nie pomiar.
- Ważne dla E1: RS-JEPA (2026) to niezależny sygnał, że „model siebie” przydaje się w **warstwie planowania** (gdzie dojdę) bardziej niż kolejny model świata — spójne z wynikiem projektu, że model ciała z gaworzenia nie bije klasyki w niskopoziomowej regulacji.
- PlayWorld pokazuje, że **autonomiczna zabawa uczy fizyki kontaktu lepiej niż demonstracje** (bo demonstracje rzadko zawierają poślizgi i chybione chwyty) — ale koszt (Franka, 30 h, 8×H200 × 2 dni) jest poza budżetem jednej osoby; ideę bezpieczeństwa (limity stawów, monitor granicy zasięgu, polityka odkładająca obiekt) da się przenieść.

### Gaps
- V-JEPA 2-AC: NIE ZNALAZŁEM żadnego opublikowanego uruchomienia na SO-100/SO-101 ani w potoku LeRobot (wyszukiwanie 2026).
- Genie 3, Cosmos Policy, V-JEPA 2.1 i inne modele wideo z 2025–2026 — nie sprawdzałem (limit wywołań); nie twierdzę, że istnieją lub nie.
- PlayWorld: dokładnych sukcesów przed/po RL i szybkości generowania nie znalazłem w przeczytanych 100 tys. znakach.
- RS-JEPA: wyniki per zadanie na B601-RS nieodczytane (tabela rozbita przez pdftotext); ceny ramienia B601-RS nie sprawdzałem.

## 3. Uczenie z dużego nieoznaczonego wideo ludzi/robotów (R3M, VIP, Voltron, MVP, VC-1, HRP, LAPA, Gen2Act) — zyski i uczciwe wyniki negatywne

### Takeaway
Wideo bez etykiet daje zamrożony enkoder albo „ukryte akcje”, ale **żadna z tych metod nie działa bez choć kilkudziesięciu demonstracji robota albo dostrojenia na danych z akcjami** — to nie jest „rozumienie otoczenia bez etykiet” w czystej postaci. Zyski na nieznanych obiektach są umiarkowane i niestabilne (LAPA na Bridge: 31,4% na nieznanych obiektach wobec 34,6% OpenVLA — przegrana), a kilka starannych prac pokazuje, że prosty enkoder od zera z augmentacją albo zwykłe ImageNet są równie dobre (Hansen 2022, Dasari 2023, Burns 2023). Najmocniejszy wynik na nowych typach obiektów (Gen2Act: 58% wobec 0–25%) opiera się na zamkniętym generatorze wideo i dużym zbiorze demonstracji Google.

### Cited Findings
**Zamrożone enkodery z wideo ludzi**
- R3M (Nair i in. 2022) [ABS+PEŁNY wybiórczo]: pretrening na Ego4D (kontrast czasowy + dopasowanie wideo–język + kara L1); w 12 zadaniach symulowanych +20% sukcesu wobec nauki od zera i +10% wobec CLIP/MoCo; Franka w zagraconym mieszkaniu z **20 demonstracjami** na zadanie — [arXiv 2203.12601](https://arxiv.org/abs/2203.12601)
- VIP (Ma i in. 2022) [ABS]: pretrening na Ego4D jako „funkcja wartości” bez akcji; zamrożona reprezentacja daje gęstą nagrodę dla zadań z celem w postaci obrazu; offline RL na prawdziwym robocie z **20 trajektoriami** — [arXiv 2210.00030](https://arxiv.org/abs/2210.00030)
- Voltron (Karamcheti i in. 2023) [ABS]: autoenkodowanie maskowane łapie niskopoziomowe cechy przestrzenne kosztem semantyki, kontrastowe — odwrotnie; Voltron (rekonstrukcja warunkowana językiem + generowanie opisu) lepszy zwłaszcza w zadaniach wymagających wyższych cech — [arXiv 2302.12766](https://arxiv.org/abs/2302.12766)
- MVP w realnym świecie (Radosavovic i in. 2022) [ABS]: MAE na obrazach z wideo, zamrożony; lepszy niż CLIP (do 75%), nadzorowany ImageNet (do 81%) i od zera (do 81%); ViT 307M na 4,5 mln obrazów — [arXiv 2210.03109](https://arxiv.org/abs/2210.03109)
- VC-1 (Majumdar i in. 2023) [ABS+PEŁNY wybiórczo]: 17 zadań CortexBench; **żaden enkoder nie dominuje wszędzie**; skalowanie danych (4000+ h wideo egocentrycznego, 4,3 mln obrazów) „does not improve performance universally (but does so on average)”; modele kosztowały **ponad 10 000 GPU-godzin**; na sprzęcie (TriFinger, Franka) VC-1 lepszy od najlepszego wcześniejszego PVR w uczeniu z kilku demonstracji — [arXiv 2303.18240](https://arxiv.org/abs/2303.18240)
- HRP (Srirama i in. 2024) [ABS]: dostrajanie istniejącego enkodera do „afordancji” (dłoń, obiekt, punkty kontaktu) wyciągniętych automatycznie z wideo ludzi; **3000+ prób na robotach**, co najmniej +15% na 5 zadaniach, 3 morfologie, 3 widoki kamery; polityki uczone z ≤50 demonstracji — [arXiv 2407.18911](https://arxiv.org/abs/2407.18911)

**Uczciwe wyniki negatywne**
- Hansen i in. 2022 (ICML 2023) [ABS+PEŁNY wybiórczo]: prosty enkoder od zera (płytka sieć konwolucyjna + losowe przesunięcia obrazu) jest „surprisingly competitive” z zamrożonymi PVR, MVP i R3M w 4 domenach (Adroit, DMControl, PixMC, prawdziwy robot) i 3 klasach algorytmów (BC, PPO, DrQ-v2), „in some cases even outperforms them”; przyczyna — luka domenowa między danymi pretreningu a zadaniami sterowania, łagodzona dostrajaniem — [arXiv 2212.05749](https://arxiv.org/abs/2212.05749)
- Dasari i in. 2023 [ABS+PEŁNY wybiórczo]: zwykłe zbiory (ImageNet, Kinetics, 100 Days of Hands) są „surprisingly competitive”; rozkład obrazów ważniejszy niż ich liczba (Soup-2M nie lepszy od Soup-1M w realu); benchmarki symulacyjne „not a reliable proxy for real world performance”; prosty dropout przy ewaluacji szkodzi w symulacji, ale konsekwentnie pomaga w realu; najlepszy wariant +30% wobec SOTA w realnych zadaniach — [arXiv 2310.09289](https://arxiv.org/abs/2310.09289)
- Burns i in. 2023 [ABS]: reprezentacje „dla manipulacji” nie uogólniają lepiej przy drobnych zmianach oświetlenia, tekstury sceny i dystraktorach; najlepszym predyktorem odporności wśród 15 modeli ViT jest **wyłaniająca się zdolność segmentacji** (lepszy niż dokładność ImageNet); na ALOHA przewiduje wynik w realu po 50 demonstracjach — [arXiv 2312.12444](https://arxiv.org/abs/2312.12444)
- Z poprzedniej notatki projektu: Diffusion Policy na realnym Push-T — ResNet-18 od zera, trenowany end-to-end 0,95 vs R3M 0,80 vs ImageNet 0,15 [NOTATKA] — [arXiv 2303.04137](https://arxiv.org/abs/2303.04137)

**Ukryte akcje z wideo (latent actions)**
- LAPA (Ye i in., ICLR 2025) [PEŁNY wybiórczo]: VQ-VAE uczy dyskretnych „ukrytych akcji” między klatkami; VLA pretrenowany do ich przewidywania; **na końcu i tak dostrajany na małym zbiorze robota z prawdziwymi akcjami** (w symulacji 1 tys. trajektorii z etykietami = 0,5%). Realny stół, 54 przebiegi na model; średnie: od zera 21,2%; Bridge: ActionVLA 32,6%, OpenVLA 30,8%, LAPA 36,8%; Open-X: OpenVLA 43,9%, LAPA 50,1% (+6,2 p.p.); LAPA tylko z wideo ludzi 34,0% — [arXiv 2410.11758](https://arxiv.org/abs/2410.11758)
- LAPA — kolumna „nieznane obiekty” (moje odczytanie Tabeli 2 z pdftotext; kolejność kolumn: znane obiekty/nowe kombinacje, nieznane obiekty, nowe polecenia, średnia): od zera 20,3; Bridge: ActionVLA 31,8, OpenVLA 34,6, **LAPA 31,4** (przegrywa); Open-X: OpenVLA 42,1, LAPA 43,9; tylko wideo ludzi 37,4. Zysk LAPA pochodzi głównie z nowych poleceń/kombinacji, nie z nowych obiektów — [arXiv 2410.11758](https://arxiv.org/abs/2410.11758)
- LAPA — koszt: pretrening LAPA (Open-X) **8×H100 przez 34 h = 272 H100-godziny**, wobec OpenVLA 21 500 A100-godzin („30–40×” taniej) — [arXiv 2410.11758](https://arxiv.org/abs/2410.11758)

**Generowanie wideo jako „wyobraźnia”**
- Gen2Act (Bharadhwaj i in. 2024) [PEŁNY wybiórczo]: VideoPoet (bez dostrajania) generuje wideo człowieka wykonującego zadanie w nowej scenie, polityka warunkowana tym wideo + śledzeniem punktów; polityka trenowana na istniejącym zbiorze demonstracji robota. Sukces (łagodne uogólnienie / standardowe / **nowy typ obiektu** / nowy typ ruchu): RT1 68/18/**0**/0; RT1-GC 75/24/5/0; Vid2Robot 83/38/25/0; Gen2Act bez śledzenia 83/58/50/5; **Gen2Act 83/67/58/30** — [arXiv 2409.16283](https://arxiv.org/abs/2409.16283)
- Genie (Bruce i in. 2024) [ABS]: 11 mld parametrów, model ukrytych akcji uczony bez etykiet z wideo internetowego; ukryte akcje pozwalają naśladować zachowania z niewidzianych filmów — [arXiv 2402.15391](https://arxiv.org/abs/2402.15391)

### Inferences
- Dla SO-101 z trzema kamerami najtańszy i najlepiej uzasadniony krok z tej grupy to **wybór gotowego zamrożonego enkodera z dobrą segmentacją (rodzina DINO) + mała głowa uczona na własnych danych**, a nie własny pretrening na wideo (VC-1: >10 tys. GPU-h; LAPA: 272 H100-h). Wynik Burnsa (segmentacja przewiduje odporność) i JEPA-WM (enkodery DINO biją V-JEPA [NOTATKA]) wskazują ten sam kierunek.
- Wyniki negatywne (Hansen, Dasari, Diffusion Policy) mówią: przy jednym robocie, jednej scenie i stałej kamerze enkoder od zera z augmentacją potrafi wygrać. Pretrening ma sens głównie dla zmienności (nowe obiekty, światło, tło) — czyli dokładnie tam, gdzie ma działać „rozumienie otoczenia”. Trzeba to zmierzyć na własnym stanowisku, nie zakładać.
- „Bez etykiet” jest tu względne: R3M/VIP/MVP/VC-1/HRP potrzebują 20–50 demonstracji na zadanie, LAPA dostrojenia na akcjach robota, Gen2Act zbioru demonstracji. Czysto z własnej interakcji (bez demonstracji) uczą się tylko metody z sekcji 1 i modele świata z sekcji 2.

### Gaps
- Gen2Act: czasu generowania jednego wideo (opóźnienie przed ruchem) nie znalazłem; VideoPoet nie jest publicznie dostępny — NIE ZNALAZŁEM otwartej repliki z liczbami.
- Voltron, MVP, VIP: liczb dla „nieznanych obiektów” na realnym robocie nie wyciągałem (tylko abstrakty).
- LAPA: liczby trajektorii robota do dostrojenia w eksperymencie realnym nie wyciągnąłem.

## 4. Tanie wersje wykonalne na jednym ramieniu klasy SO-101 (godziny gaworzenia/pchania, bezpieczne autonomiczne zbieranie, raporty 2025–2026)

### Takeaway
NIE ZNALAZŁEM żadnej pracy, w której SO-100/SO-101 uczy się percepcji lub modelu świata z **własnej autonomicznej interakcji** (gaworzenie, pchanie, próby chwytu) i raportuje wynik na nieznanych obiektach. Są natomiast twarde liczby o koszcie praktyki na SO-101 (próba 18–48 s, pętla ~16–17 Hz, 36% czasu traconego na porażki, interwencje człowieka głównie po wypchnięciu obiektu poza zasięg) i o szumie pomiaru (blok 10 prób różni się średnio o 2/10 przy tym samym modelu). Z tych liczb wynika, że skala klasycznych prac (50–800 tys. prób) to na jednym SO-101 setki–tysiące godzin — realne jest najwyżej ~1–3 tys. prób.

### Cited Findings
- „Practice Is Not Free” (listopad 2026) [ABS + PEŁNY wybiórczo]: samodzielnie złożone SO-101 (serwa Feetech), dwie kamery 720p (nadgarstek + bok); dwie polityki ACT (z demonstracji) **resetują się nawzajem** (połóż kostkę na tacy / zabierz z tacy), detektor sukcesu z obrazu, rejestr kosztu każdej próby (czas, suma ruchu stawów jako miara zużycia, interwencje człowieka) — [arXiv 2611.19979](https://arxiv.org/abs/2611.19979)
- Tamże — liczby: epizod ograniczony do **800 kroków sterowania ≈ 48 s**; przykładowa udana próba 20,9 s i 4891° ruchu stawów; powrót do pozycji domowej ~5 s między epizodami (dodany, bo bez niego system zawodził); próby 18–48 s; pierwsze dwa warunki: **51 min czasu robota**; udział czasu traconego na porażki 36% (stały limit powtórzeń) vs 27% (reguła wykonalności), różnica nieistotna; porażki nie grupowały się; większość dodatkowego czasu człowieka to **kostki strącone poza zasięg**; skupienie demonstracji w mniejszym obszarze podniosło sukces z **8/20 do 10/10** — [arXiv 2611.19979](https://arxiv.org/abs/2611.19979)
- Tamże [SNIPPET z opisu repozytorium]: każda polityka ACT trenowana ok. 2 h na wynajętym GPU — [GitHub so101-cost-aware-scheduler](https://github.com/Vedant2604/so101-cost-aware-scheduler)
- „From 12 to 200 Demonstrations” (październik 2026) [ABS]: SO-101, 1340 ocenionych epizodów; ACT od zera: 1/40 przy 12 demonstracjach → **37/40 przy 100**; π0.5 (dostrojony ekspert akcji) 16/40 przy 12, 28/40 przy 25, potem ~70%; SmolVLA i Diffusion Policy ~50% (SmolVLA w 47% epizodów w ogóle nie ruszyła); π0.5 z LoRA 4/110 vs 130/200 z dostrojeniem eksperta akcji; **ten sam model testowany dwa razy różni się średnio o 2 sukcesy na 10** — [arXiv 2610.37170](https://arxiv.org/abs/2610.37170)
- SO-101 Bench (październik 2026) [ABS]: cyfrowy bliźniak SO-101 w Isaac Lab; 138 obiektów (znane / nowe egzemplarze / nowe klasy); ranking polityk w symulacji = ranking na prawdziwym ramieniu (Spearman 1,00), ale symulacja zawyża sukces; najlepsze polityki uczone ~61%; **agent LLM piszący kod + uczona polityka chwytu 83,2%** (przewaga z „uprzęży” i wyboru LLM) — [arXiv 2610.36420](https://arxiv.org/abs/2610.36420)
- Tani robot, dużo prób (starsze, 2018) [ABS]: manipulator <3 tys. USD, 28 tys. chwytów w domach; etykiety z tanich robotów zaszumione — modelowanie szumu +10% — [arXiv 1807.07049](https://arxiv.org/abs/1807.07049)
- Automatyczny reset sceny (starsze, 2018) [PEŁNY]: VPG — gdy stół pusty, robot zrzuca 30 obiektów z powrotem i zbiera dalej bez człowieka — [arXiv 1803.09956](https://arxiv.org/abs/1803.09956)
- Bezpieczna autonomiczna zabawa (2026) [PEŁNY częściowo]: PlayWorld — limity ruchu stawów, VLM pilnuje granicy zasięgu, polityka odkłada obiekt; do 8 h bez przerwy — [arXiv 2603.09030](https://arxiv.org/html/2603.09030)
- RL od zera na laptopie (starsze, 2022) [NOTATKA]: A Walk in the Park — chód A1 w <20 tys. próbek (~20 min) na laptopie z RTX 2070, ale stan niskowymiarowy, nie obraz — [arXiv 2208.07860](https://arxiv.org/abs/2208.07860)
- Gaworzenie na modelu ciała (z notatek projektu, symulacja LIBERO): ReGround — 1000 przejść gaworzenia ≈ 50 s czasu robota przywraca π0.5 przy opóźnieniu 250 ms z 0,61 do 0,98 [NOTATKA: `.claude/skills/pomiar-adaptacji-robota/eksperymenty.md`, E1]
- Anegdota (bez recenzji, nie liczę jako dowodu) [SNIPPET]: projekt hackathonowy na SO-101 z RL chwytu adaptacyjnego — „100% po 20 próbach” — [GitHub](https://github.com/LPOUILLY28/PROJET_LeROBOT_SO101_ARM)

### Inferences
- Przeliczenie na SO-101 (moje, z 18–48 s/próbę + ~5 s powrotu): **~70–160 prób/h**. 1000 prób ≈ 6–14 h; 10 tys. ≈ 60–140 h; skala Pinto (50 tys.) ≈ 300–700 h; QT-Opt (580 tys.) ≈ 3600–8300 h. Dla jednej osoby realny budżet to 1–3 tys. prób (kilka nocy), więc **trzeba zacząć od gotowego enkodera i od dobrej heurystyki**, żeby pierwsze próby nie były w 92% porażkami jak losowe chwyty u Pinto (8,05% sukcesu).
- Pętla ACT na SO-101: 800 kroków / 48 s ≈ 16,7 Hz (wyliczenie) — mieści się w wymaganym 10–30 Hz; to punkt odniesienia dla „szybkiej warstwy”.
- Szum pomiaru (±2/10 przy tym samym modelu) oznacza, że kamień milowy oceniony na 10 próbach jest bezwartościowy; potrzeba ≥40 prób na warunek (wniosek z liczby, nie test mocy).
- Najczęstszy koszt w autonomii to nie obliczenia, tylko **obiekt poza zasięgiem** — tania rada sprzętowa: taca/kuweta z pochyłymi brzegami, z której obiekty zsuwają się z powrotem do obszaru roboczego (analog resetu VPG; to mój pomysł, niesprawdzony na SO-101).

### Gaps
- NIE ZNALAZŁEM: pracy z liczbą godzin autonomicznego gaworzenia/pchania na SO-100/SO-101 potrzebną do nauczenia percepcji lub modelu świata.
- NIE ZNALAZŁEM: danych o zużyciu/przegrzewaniu serw Feetech przy wielogodzinnej autonomii (Practice Is Not Free mierzy tylko sumę ruchu stawów jako zastępnik).
- NIE ZNALAZŁEM: V-JEPA 2-AC, DINO-WM ani Visual Foresight odtworzonych na SO-101.

## 5. Ocena końcowa: co realne dla jednej osoby z jednym SO-101 i jednym komputerem

### Takeaway
Realna kolejność: (1) najpierw stanowisko do pomiaru i bezpiecznej autonomii (reset, rejestr kosztu, detektor sukcesu), (2) potem **samonadzorowany „głowica sukcesu chwytu” na zamrożonym gotowym enkoderze** (mała wersja Pinto/Levine/VPG, etykiety z chwytaka), (3) dopiero potem mały model skutków pchnięcia w przestrzeni cech (DINO-WM/Agrawal w miniaturze) jako narzędzie **wolnej** warstwy, (4) V-JEPA 2-AC/PlayWorld tylko jako eksperyment poboczny, nigdy w pętli 10–30 Hz. Szybką pętlę niech dalej robi klasyczne sterowanie (zgodnie z E1), a uczenie z interakcji niech dostarcza to, czego klasyka nie ma: gdzie i jak chwycić **nieznany** obiekt.

### Cited Findings
**Rejestr metod (liczby z sekcji 1–4; „—” = nie podano)**

| Metoda (rok) | Czego uczy się robot | Dane z robota | Trening | Użycie / szybkość | Nieznane obiekty | Pasuje do SO-101? |
|---|---|---|---|---|---|---|
| Pinto & Gupta (2016, starsze) | sukces chwytu z wycinka obrazu, 18 kątów | 50 tys. prób, 700 h, 1 Baxter | CNN 18M nowych param. | jedna decyzja na chwyt | 66% chwytu | idea tak, skala nie |
| Levine i in. (2016, starsze) | przewidywanie sukcesu ruchu chwytaka, serwowanie | 800 tys. prób, 2 mies., 6–14 ramion | duża CNN | serwowanie ciągłe (Hz —) | 10–20% porażek | nie (skala) |
| QT-Opt (2018, starsze) | Q-funkcja chwytu z RGB | 580 tys. + 28 tys., ~800 h, 7 robotów | 1,2M param., rozproszony | pętla zamknięta (Hz —) | 96% | nie (skala) |
| Poke by poking (2016, starsze) | model w przód + odwrotny pchnięć | 100 tys. pchnięć, 400 h, 16 obiektów | — | wieloetapowe pchanie | jakościowo (kubek) | idea tak, w małej skali |
| Visual Foresight (2018, starsze) | przewidywanie wideo + MPC | 35 tys. trajektorii autonomicznie | — | MPC (wolne) | 66–83% pchanie; 75% multi | idea tak, koszt wysoki |
| VPG (2018, starsze) | Q-mapy pchnij/chwyć na mapie wysokości | „kilka godzin”, 1 UR5 | 2 sieci FCN | 1 decyzja/prymityw | uogólnia (jakościowo) | **tak** (kamera z góry ≈ telefon; brak głębi do sprawdzenia) |
| Dense Object Nets (2018, starsze) | gęste deskryptory obiektu | skan sceny ramieniem; 275 scen | ~20 min | szybkie (FCN) | w klasie obiektów | częściowo (potrzebna głębia/rekonstrukcja) |
| R3M/VIP/MVP/VC-1/HRP (2022–24) | zamrożony enkoder z wideo ludzi | 20–50 demonstracji/zadanie | VC-1 >10 tys. GPU-h (gotowe wagi) | szybkie | umiarkowane; od zera bywa równie dobre | tak, jako gotowy enkoder |
| LAPA (2024) | ukryte akcje z wideo → VLA | + dostrojenie na akcjach robota | 272 H100-h | VLA (wolne) | 31,4% vs 34,6% OpenVLA (Bridge) | nie |
| Gen2Act (2024) | wideo człowieka z generatora → polityka | duży zbiór demonstracji | VideoPoet (zamknięty) | wolne (generowanie wideo) | 58% nowe typy obiektów | nie |
| V-JEPA 2-AC (2025) | model świata w przestrzeni cech | <62 h wideo DROID | enkoder ~60/8,4 GPU-lat | **16 s/akcję (4090)** | 65–80% kubek, 25–65% pudełko (ta sama Franka) | tylko eksperyment w wolnej warstwie |
| DINO-WM (2024) | predyktor na cechach DINOv2 | 1–18,5 tys. traj. offline | predyktor 19M | 53 s/plan | tylko symulacja | jako wzór małego modelu |
| LeWorldModel (2026) | JEPA od zera | 10–20 tys. epizodów (sym.) | 1 GPU, kilka h | <1 s/plan | tylko symulacja | wzór na skalę jednej osoby |
| RS-JEPA (2026) | model własnego planera (gdzie dojdę) | ~10 tys. epizodów (sym.) + demonstracje | — | 44× mniej wywołań niż V-JEPA 2-AC | tanie ramię B601-RS, 6×20 prób | idea tak |
| PlayWorld (2026) | model wideo z autonomicznej zabawy | 30 h zabawy (Franka) | 8×H200 × 2 dni | — | lepsze przewidywanie kontaktu; RL do +65% | idea bezpieczeństwa tak, skala nie |
| DayDreamer (2022, starsze) | model świata od zera na sprzęcie | 8–10 h (pick-and-place) | 1 GPU | 0,5–2 Hz (manip.) | — | możliwe, ale wolne |

(Źródła wierszy: jak w sekcjach 1–4.)

### Inferences
**Co jest realne, w jakiej kolejności (moja ocena na podstawie liczb wyżej):**
1. **Krok 0 — stanowisko (1–2 tygodnie pracy, 0 uczenia).** Wzór: „Practice Is Not Free” — rejestr każdej próby (czas, ruch stawów, interwencje), detektor sukcesu, powrót do pozycji domowej, taca z pochyłymi brzegami (reset jak w VPG), limity stawów i strefa zakazana (jak w PlayWorld). Miara gotowości: ≥2 h autonomii z ≤2 interwencjami na godzinę.
2. **Krok 1 — samonadzorowana „mapa chwytliwości” na zamrożonym enkoderze (główny kandydat).** Kamera z góry (telefon) → zamrożony enkoder z rodziny DINO (gotowe wagi; uzasadnienie: Burns — segmentacja przewiduje odporność; JEPA-WM — DINO bije V-JEPA) → mała głowa przewidująca sukces chwytu dla (piksel, kąt), jak Pinto (18 kątów) / VPG (mapa pikselowa). Etykieta z samego robota: czy chwytak po zamknięciu nie domknął się do końca + kamera na nadgarstku widzi obiekt po podniesieniu (założenie inżynierskie: odczyt pozycji/obciążenia serwa Feetech — do sprawdzenia). Zbieranie: start od heurystyki (środek maski + oś główna, jak heurystyka Pinto 53–62%) z szumem, potem etapy z „trudnymi negatywami” (Pinto: 2 tys. prób z modelu dało więcej niż 20 tys. losowych). Szybka pętla dalej klasyczna (IK + regulator serw), sieć liczy raz na chwyt.
3. **Krok 2 — mały model skutków pchnięcia w przestrzeni cech** (Agrawal/Visual Foresight/DINO-WM w miniaturze, predyktor rzędu 10–20M jak DINO-WM/LeWM) z własnych pchnięć; użycie w wolnej warstwie: planista LLM pyta „co się stanie, jeśli pchnę tu?” albo wybiera pchnięcie odsłaniające obiekt (VPG). Tylko jeśli Krok 1 pokazał zysk.
4. **Krok 3 (opcjonalnie) — V-JEPA 2-AC zero-shot jako „sędzia” celu/obrazu** w wolnej warstwie, na pożyczonej karcie klasy 4090; oczekiwać ~16 s na decyzję i wrażliwości na położenie kamery. Nie w pętli.
5. **Czego nie robić:** QT-Opt/Levine w skali (setki–tysiące godzin), własny pretrening na wideo (VC-1 >10 tys. GPU-h, LAPA 272 H100-h), Cosmos/Genie-klasa na Macu, model świata w pętli 10–30 Hz.

**Pierwszy mierzalny kamień milowy (propozycja do prerejestracji):**
- Dane: **1000 autonomicznych prób chwytu** na ~15 obiektach treningowych (szacunek 6–14 h robota przy 70–160 próbach/h; 2–3 noce), etykiety wyłącznie z robota, interwencje logowane.
- Test: **10 nieznanych obiektów × 4 próby = 40 prób** na warunek (dwa bloki po 20 — szum ±2/10 z pracy o 12→200 demonstracjach), te same położenia dla obu warunków.
- Porównanie: głowa uczona vs ta sama heurystyka geometryczna (środek + oś główna) vs losowy chwyt w masce; ten sam budżet prób testowych.
- Kryterium sukcesu (do ustalenia z góry): głowa uczona ≥ heurystyka + 15 p.p. i ≥ 60% bezwzględnie na nieznanych obiektach; częstotliwość wykonania ≥ 15 Hz (sieć poza pętlą); ≤ 2 interwencje/h w czasie zbierania.
- Wynik negatywny też jest wynikiem: jeśli heurystyka + gotowy segmentator wygrywa (jak klasyka w E1 i jak „od zera” w Hansen/Dasari), wiadomo, że uczenie z interakcji trzeba przenieść na trudniejsze obiekty (miękkie, śliskie, w stosie), gdzie heurystyka ma luki.

**Związek z E1:** literatura powtarza wzór projektu — uczenie z własnej interakcji wygrywa tam, gdzie brakuje modelu klasycznego (właściwości nieznanych obiektów, kontakt, poślizg: QT-Opt, PlayWorld), a nie tam, gdzie klasyka jest dobra (kinematyka własnego ciała). RS-JEPA dodaje, że „model siebie” opłaca się na poziomie planowania (dokąd faktycznie dojdę), nie regulacji.

### Gaps
- Liczby 1000 prób / 40 prób testowych / +15 p.p. to moja propozycja z przeliczeń, nie wynik żadnej pracy; NIE ZNALAZŁEM badania krzywej „liczba własnych prób → sukces na nieznanych obiektach” przy zamrożonym nowoczesnym enkoderze na tanim ramieniu.
- Czy chwytak SO-101 daje wiarygodną etykietę sukcesu z pozycji/obciążenia serwa — niesprawdzone w literaturze.
- Brak głębi w kamerze z góry: VPG i Dense Object Nets używały RGB-D; wpływ braku głębi na te metody na SO-101 — NIE ZNALAZŁEM.
