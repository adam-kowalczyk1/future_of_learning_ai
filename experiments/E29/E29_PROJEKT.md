# E29: czy robot nauczy się poprawiać własne błędy ruchowe?

Projekt z 21.12.2026. **Nic nie zostało uruchomione.** Kryteria poniżej to szkic. Zamrożę je w prerejestracji po pilotażu, przed pierwszym wynikiem na robotach testowych.

## Krótko

- **Pytanie:** czy robot z niedokładnym modelem ciała może sam nauczyć się poprawiać własne błędy ruchowe, a z każdą kolejną zmianą robić to szybciej?
- **Pięć wariantów, każdy z tą samą liczbą ruchów** (próbne też się liczą):
  - A: zamrożony W5c;
  - B: klasyczne serwo wizualne;
  - C: W5c + serwo;
  - D: W5c uczony po każdym ruchu;
  - E: uczony korektor, który czyta historię „chciałem – przewidywałem – zrobiłem – zobaczyłem” i z niej poprawia swoje przewidywania.
- **W samym korektorze E nie ma Jacobianu, geometrii ani reguły „ruszaj w tę stronę”.** Wersja E0 działa też bez W5c.
- **Żaden mechanizm z tego projektu nie jest nowy.** Bardzo bliskie prace wyszły w 2026 roku (część 2). Nowy może być najwyżej pomiar:
  - jeden robot, sam obraz bez kalibracji;
  - równy budżet z ruchami próbnymi;
  - kontrole przyczynowe, w tym bliźniak żyjący bez zmian.
- **Mój przewidywany wynik:** C wygra w precyzji (szansa 0,7). Uczenie się uczenia w jednym życiu jest mało prawdopodobne (0,25), bo dwie wcześniejsze próby projektu (E14, E15) go nie pokazały.
- **Koszt całości:** ok. 10 h obliczeń przy wolnym GPU, 0 USD, w trzech etapach z bramkami. Pierwszy etap: ok. 4,2 h, limit 5 h.

---

## 1. Co już wiemy z tego projektu

| wynik | wniosek dla E29 |
|---|---|
| E28.5: W5c wybiera lepiej niż serwo (88% wobec 54%), ale serwo dochodzi bliżej celu (9 px wobec 20 px) | W5c dobrze planuje pierwszy ruch, serwo dobrze koryguje. C to naturalny faworyt |
| E28.5, analiza zapisanych danych: przy sięganiu uczeń gubi swój punkt o 8,7 px (W5c) i 3,7 px (serwo). Gdy W5c sam uznał, że jest u celu, prawdziwy błąd wynosił 5,4 px | część „błędu ruchowego” to błąd **widzenia**. Trzeba to rozdzielić (część 3) |
| E28.5: po zmianie kamery W5c odgaduje jej obrót (3°), ale jego geometria nie przenosi przewidywań | sam model geometryczny nie wystarczy; potrzebna korekta z doświadczenia |
| E27: działanie z douczaniem lepsze od osobnych eksperymentów pod cel | premia za ciekawość w E domyślnie wyłączona |
| E22: robot umie ocenić **wielkość** swojego błędu, ale nie **kierunek**, zanim go zobaczy | E musi uczyć się z błędów **zaobserwowanych**, a nie zgadywać ich z góry |
| E17: uczenie wag na bieżąco traci stary świat; mniejszy krok pomaga | D będzie zapominał; w E online zmienia się tylko pamięć robocza |
| E0: sieć uczy się korzystać z historii dopiero, gdy trenowała w wielu różnych światach (18% → 100%) | E może nie zadziałać, jeśli robot przeżył za mało zmian. To główne ryzyko |
| E14, E15: brak dowodu na uczenie się uczenia | niskie oczekiwania wobec H2 |

## 2. Literatura: co już istnieje

Źródła przejrzane 21.12.2026 (Lacuna i web). Prace z 2026 roku czytałem w streszczeniach, nie w pełnym tekście: **[STRESZCZENIE]**.

### Najbliższe prace

| praca | co robi | co z tego wynika dla E29 |
|---|---|---|
| [Sadeghi i in. 2018](https://lacuna.tiptreesystems.com/work/sim2real-view-invariant-visual-servoing-by-recurrent-control) (arXiv 1712.07642) | sieć rekurencyjna sama „kalibruje się” z pierwszych ruchów i dochodzi do celu z nieznanej kamery (94% na prawdziwym ramieniu, po dostrojeniu samego widzenia na małej liczbie prawdziwych danych) | rdzeń E już istnieje. Różnica: uczona na losowych światach w symulatorze, nie na życiu jednego robota |
| [ICWM, 2026](https://lacuna.tiptreesystems.com/work/in-context-world-modeling-for-robotic-control) | robot wykonuje losowe ruchy próbne i z samej historii dostosowuje się do nowej kamery i długości ramienia, bez uczenia wag | to samo co E w dużej skali. Błędna historia szkodzi bardziej niż jej brak: dobry test przyczynowy |
| [Library of Hands, 2026](https://lacuna.tiptreesystems.com/work/library-of-hands-fix-the-hands-not) | po obrocie kamery albo zmianie wzmocnień robot rozpoznaje liniowe odwzorowanie komend, pamięta je i przywołuje, gdy wróci | **najmocniejszy konkurent dla E** przy zmianach kamery i napędów. Wejdzie do etapu 2 jako kontrola |
| [Fast Plasticity](https://lacuna.tiptreesystems.com/work/fast-plasticity-recalibrates-a-frozen-world-model), [ReKAP](https://lacuna.tiptreesystems.com/work/rekap-residual-koopman-adaptation-of-pretrained-world-models), [AFTER](https://lacuna.tiptreesystems.com/work/after-a-world-model-with-adaptive-fast-slow), [MRAS-WM](https://lacuna.tiptreesystems.com/work/mras-wm-test-time-adaptation-of-frozen-world) (wszystkie koniec 2026) | zamrożony model świata + mały, szybki korektor uczony z błędu przewidywania | ten sam pomysł co C i E. ReKAP: lepsze przewidywanie nie zawsze daje lepsze sterowanie |
| [Few-Shot Residual Adaptation, 2026](https://lacuna.tiptreesystems.com/work/few-shot-residual-adaptation-of-pretrained-latent-world) | dostrojenie zamrożonego modelu w 3 epizodach; po powrocie do starych warunków traci jakość | wzór zapominania do sprawdzenia |
| [Iterative Residual Policy, RSS 2022](https://arxiv.org/abs/2203.00663) | uczy się, jak mała zmiana ruchu zmieni wynik, i poprawia ruch krok po kroku | korekta przez „zmianę wyniku” już jest; zakłada powtarzalność |
| [DURableVS, 2022](https://lacuna.tiptreesystems.com/work/durablevs-data-efficient-unsupervised-recalibrating-visual) i [DIJE, IROS 2022](https://arxiv.org/abs/2507.00446) | serwo z modelem geometrycznym uczonym online (powrót po 2 próbkach) i gęsty Jakobian obrazu filtrem Kalmana | wzorce dla klasycznych wariantów B i C |
| [ContextWorld, 2026](https://lacuna.tiptreesystems.com/work/contextworld-benchmarking-in-context-dynamics-adaptation) | model uczony w jednym świecie prawie nie używa historii; test na parach „ta sama sytuacja, inna historia” | biorę ten test. Potwierdza też ryzyko z E0 |
| [SE-JEPA, 2026](https://lacuna.tiptreesystems.com/work/se-jepa-self-evolving-latent-world-models) | szybkie poprawki w epizodzie i powolne utrwalanie z surowych nagrań; przenoszenie szybkich wag szkodzi | „sen” w E uczy się z surowych nagrań |

### Prymitywy ruchu i uczenie się uczenia

- **[SPIRE, 2026](https://lacuna.tiptreesystems.com/work/spire-task-agnostic-embodied-continual-learning):** robot rozpoznaje sytuację i składa stare umiejętności; potrzebuje ok. 40% mniej interakcji na nowe zadanie. Przyczynowość pokazano przez wyłączanie umiejętności. Najbliższa praca do części 5 tego projektu.
- **[CABRA, NeurIPS 2026](https://lacuna.tiptreesystems.com/work/learning-options-for-compositional-motor-control):** wspólna sieć i bank adapterów; nowe ruchy składane z odkrytych kawałków.
- **[SAR, 2023](https://lacuna.tiptreesystems.com/work/sar-generalization-of-physiological-agility-and-dexterity)** (synergie mięśniowe) i **[Driscoll i in., 2024](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11239504/)** (wspólne motywy dynamiki w sieciach wielozadaniowych).
- **Mózg:**
  - [Braun i in., 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669412): różnorodne zadania o wspólnej strukturze przyspieszają naukę kolejnych;
  - [Smith i in., 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC1463025): szybki i wolny proces tłumaczą oszczędności przy ponownej nauce;
  - [Herzfeld i in., 2014](https://pmc.ncbi.nlm.nih.gov/articles/4506639/): mózg pamięta błędy i zmienia ich wagę. Tłumaczenie jest sporne.

### Co może być nowe

`[NOT VERIFIED]` Nie znalazłem pomiaru, który łączy wszystko naraz:
1. jeden robot, sam obraz bez kalibracji, bez pretreningu na innych robotach;
2. równy budżet z ruchami próbnymi wobec dobrze zestrojonego serwa;
3. krzywa: ile ruchów trzeba na n-tą zmianę, wobec bliźniaka o takim samym życiu bez zmian;
4. test kontrfaktyczny historii mierzony w trakcie życia, a nie tylko na końcu.

To najwyżej nowy **pomiar**, nie nowy mechanizm. Przed prerejestracją zrobię bramkę nowości (`co_juz_istnieje_*.md`).

## 3. Zadanie, świat i równy budżet

**Zadanie:** doprowadzić zaznaczony punkt chwytaka do celu na obrazie (sam piksel, bez XYZ). Eksperymentator zaznacza punkt na początku każdego celu.

**Zmiany świata** (robi je eksperymentator, uczeń się o nich nie dowiaduje):
- **K, kamera:** obrót wokół pola pracy o ±15–35°, odległość ×0,85–1,15.
- **N, napędy:** każdy kanał wzmocniony ×0,6–1,4 plus przesunięcie. Realizowane po stronie eksperymentatora jako c' = g ⊙ c + b, więc zamrożony symulator zostaje bez zmian.

**Reguły równego budżetu**
1. Jedna interakcja to jedna wysłana komenda. Liczą się też ruchy próbne, powroty i ruchy zablokowane.
2. Każdy okres życia ma **40 interakcji** dla każdego wariantu. Na cel przypada najwyżej 8.
3. Lista celów w okresie jest ta sama i w tej samej kolejności dla wszystkich.
4. Cel kończy się, gdy uczeń sam uzna, że jest ≤ 5 px od niego, albo po 8 ruchach.
5. Dzieciństwo (1000 interakcji w świecie początkowym) dostają wszyscy. Serwo może z niego policzyć startowy Jakobian, zamiast robić ruchy próbne.
6. Czas obliczeń ucznia (np. „sen” w E) nie jest wyrównany, tylko raportowany.

**Widzenie oddzielone od ruchu** (nauczka z E28.5):
- Wszyscy dostają ten sam moduł śledzenia: przepływ DIS plus ponowne odnajdywanie punktu dopasowaniem fragmentu obrazu z początku celu.
- Osobno raportuję błąd śledzenia i błąd sterowania.
- W pilotażu dodaję warunek diagnostyczny z idealnym śledzeniem, żeby zobaczyć, ile kosztuje samo widzenie.

## 4. Warianty A–E: matematyka

**Oznaczenia:**
- c ∈ [−1, 1]⁶: komenda; a = zmiana komendy, |a|∞ ≤ 0,4;
- u ∈ ℝ²: piksel punktu widziany przez ucznia; g: cel;
- Δu = u′ − u: zaobserwowany skutek;
- D̂(c, a): skutek przewidziany przez W5c.

Prawdziwy świat: u′ = u + D_w(c, a) + szum. D_w zależy od kamery i napędów i uczeń go nie zna.

**A. Zamrożony W5c.** a = argmin ‖u + D̂(c, a) − g‖ (CEM). Po ruchu uczeń patrzy i planuje od nowa. Model się nie zmienia, więc błąd po ruchu to D_w − D̂.

**B. Klasyczne serwo.** Jakobian obrazu J ∈ ℝ²ˣ⁶ jako stan filtru Kalmana:
- θ = vec(J), θ′ = θ + w, w ~ N(0, Q);
- Δu = (aᵀ ⊗ I₂) θ + v, v ~ N(0, R);
- a = −λ J⁺_μ (u − g), J⁺_μ to odwrotność z tłumieniem.

Start J z regresji na własnym dzieciństwie wokół bieżącej pozy; J przechodzi między celami. Opisowo: wariant B-p, który zamiast tego robi 6 ruchów próbnych w budżecie.

Dlaczego to działa mimo błędnego J: e′ = (I − λ J_w Ĵ⁺) e. Błąd maleje, gdy kierunek jest dobry z dokładnością do 90°, bo pętla co krok mierzy skutek. Zbieżność nie wymaga dokładnego modelu.

**C. W5c + serwo.** Serwo uczy się tylko tego, czego W5c nie umie:
- û_C = u + D̂(c, a) + R a, z resztą R w filtrze Kalmana na Δu − D̂(c, a);
- a z CEM na û_C.

**D. W5c aktualizowany po każdej interakcji.** Po każdym ruchu 10 kroków gradientu na:

L = (1/K) Σ_{ostatnie K} ‖Δu − D̂_θ(c, a)‖_Huber + μ · L_powtórka(dzieciństwo)

Krok to ¼ dostrojonego (wniosek z E17). Opisowo: D-6, które uczy tylko położenia kamery i wzmocnień.

**E. Uczony korektor.** Na każdy ruch wejście to czwórka, o którą chodzi w pytaniu:

xₜ = [ g − uₜ₋₁ (zamiar), ûₜ − uₜ₋₁ (przewidywanie), aₜ₋₁ (ruch), uₜ − uₜ₋₁ (skutek), uₜ, cₜ ]

- pamięć robocza: hₜ = GRU_ψ(hₜ₋₁, xₜ);
- przewidywanie: û_E(c + a) = uₜ + b(c, a) + r_ψ(a, uₜ, cₜ, hₜ), średnia z zespołu 5 głów;
- ruch: a = argmin ‖û_E − g‖ + ρ‖a‖² (CEM); premia za niepewność domyślnie zerowa;
- **w ruchu** zmienia się tylko h, bez gradientów;
- **w „śnie”** między okresami ψ uczy się z surowych nagrań własnego życia przewidywać uₜ₊₁ z historii. Nagrody ani etykiety kierunku nie dostaje.

**Czego w korektorze nie ma:** Jakobianu, kamery, łańcucha, reguły korekty. Geometria jest tylko w bazie b, czyli w W5c. Wersja **E0** ma b = 0, więc nie ma jej wcale. Jeśli E0 dorówna E, W5c jest zbędny.

Dlaczego przewidywanie, a nie sieć „błąd → poprawka”: 6 kanałów daje ten sam skutek w 2D na wiele sposobów. Średnia z dobrych poprawek może być zła ([Jordan i Rumelhart, 1992](https://bibsonomy.org/bibtex/2bb299411088463761f49a105d27e3a4e/yish)). Uczony model w przód i planowanie omijają ten problem.

**Sufity i wersje kontrolne E** (opisowo):
- **E+aug:** dodatkowo nagrania sztucznie przekształcone (losowe obroty i skale skutków, wzmocnienia komend). To wiedza człowieka o możliwych zmianach. Jeśli zawiedzie nawet to, zła jest architektura.
- **E_pop:** korektor uczony na życiach 11 innych robotów. Pokazuje, czy brakuje różnorodności doświadczeń.

**Rozważone i odrzucone:** sieć odwrotna (jak wyżej), uczenie ze wzmocnieniem (za dużo interakcji), sterowanie bez modelu.

## 5. Elementarne reprezentacje ruchu

**Pomysł:** skutek ruchu to suma kilku „atomów”. Każdy atom ma część ruchową (ile go uruchamia dana komenda) i obrazową (jak przesuwa punkty w różnych miejscach obrazu):

Δu(p) = Σᵢ₌₁ᵐ αᵢ(a, c, h) · φᵢ(p)

- αᵢ: ile atomu i uruchamia ruch a;
- φᵢ(p): przesunięcie punktu p przy atomie i, ‖φᵢ‖ = 1.

**Liczba atomów** nie jest podana. Atom dochodzi, gdy na odłożonych własnych danych obniża błąd o próg i potwierdza to na drugiej porcji (reguła CREATE z E21, najwyżej 8).

**Nierozróżnialność:** atomy są wyznaczone tylko z dokładnością do odwracalnego przekształcenia m×m. Trzeba dodać warunek rzadkości α. To założenie zaprogramowane.

**Co da się z tego przewidzieć i sprawdzić:**
- zmiana napędów powinna zmienić tylko α, a zmiana kamery tylko φ;
- cele z dwoma punktami naraz, ścieżki i „utrzymaj jeden punkt, rusz drugi” powinny się dać składać z tych samych atomów.

**Test przyspieszenia nauki umiejętności:** cztery kolejne rodzaje zadań (jeden punkt, dwa punkty, ścieżka 4 punktów, utrzymaj i rusz), kolejność w kwadracie łacińskim. Ile interakcji do kryterium na n-tym rodzaju z biblioteką atomów, bez niej i z biblioteką losową tej samej wielkości?

## 6. Etapy i bramki

**Etap 1: czy robot w ogóle umie się poprawiać?**
- Roboty 224–235 z zapisanymi modelami z E28.5 (dzieciństwo już jest, zmiany i cele świeże). Pilotaż na 198–199.
- Życie, po 40 interakcji na okres:
  1. świat początkowy;
  2. cztery zmiany K i N w kolejności z kwadratu łacińskiego;
  3. powrót do świata początkowego;
  4. powrót do pierwszej zmiany;
  5. nowe cele w nieodwiedzanym obszarze.
- Warianty: A, B, C, D, E, E0, E+aug. E_pop w drugim przejściu, gdy skończą się życia innych robotów.

**Bramka 1:** etap 2 tylko wtedy, gdy E poprawia się wobec A albo gdy E_pop to potrafi, a E nie (wtedy wąskim gardłem jest różnorodność życia, a dokładnie to sprawdza etap 2). Jeśli zawiedzie nawet E_pop, zmieniam architekturę, zamiast biec dalej.

**Etap 2: czy uczy się coraz szybciej?**
- Świeże roboty 236–247, 8 zmian w kwadracie łacińskim, potem 2 zmiany sprawdzające (jedna K, jedna N).
- Porównanie: E, **bliźniak E bez zmian** (tyle samo interakcji i snu, ale stały świat), B i Library of Hands.

**Etap 3: prymitywy.** Atomy uczone na nagraniach z etapów 1–2, bez nowej symulacji. Symulacja tylko do zadań składanych.

## 7. Miary, hipotezy i sposoby obalenia

**Miary na robota i okres**
- **Główna:** liczba celów naprawdę osiągniętych (≤ 10 px według prawdy) w 40 interakcjach. Łączy precyzję i szybkość przy równym budżecie.
- Końcowy błąd na cel i liczba ruchów do 10 px.
- Liczba doświadczeń do kryterium: 2 z 3 ostatnich celów osiągnięte.
- Wynik w pierwszych 16 interakcjach po zmianie (szybkość adaptacji).
- Błąd śledzenia osobno.

**Hipotezy** (12 robotów, pary po robocie, bootstrap mediany, 98,75%)

| hipoteza | POTWIERDZONE | jak ją obalić |
|---|---|---|
| **H1. Robot nauczył się poprawiać własne błędy** (E po zmianach) | E − A > 0 celów i E nie gorszy od B o więcej niż 15% | E nie osiąga po zmianie więcej celów niż A |
| **H2. Uczy się coraz szybciej** (etap 2) | na zmianach sprawdzających E lepszy od bliźniaka bez zmian w pierwszych 16 interakcjach | bliźniak radzi sobie tak samo: zysk to tylko praktyka, nie uczenie się uczenia |
| **H3. E naprawdę czyta historię** | w parach „ta sama sytuacja, historia z lustrzanego świata” przewiduje właściwy kierunek w ≥ 75% (przedział > 50%) | przedział obejmuje 50%: sukces E to stała poprawka, nie adaptacja |
| **H4. Nie zapomina** | po powrocie E ma ≥ 90% wyniku sprzed zmian | < 70% |
| **H5. W5c i serwo razem** | C > A i C > B | C ≤ B: W5c nie wnosi nic ponad dobry start serwa |
| **H6. Atomy rozdzielają ruch i obraz** (etap 3) | po zmianie napędów wystarcza przeuczyć α, po zmianie kamery φ (interakcja typ × część) | brak tej interakcji |
| **H7. Atomy przyspieszają nowe umiejętności** | mniej interakcji niż z biblioteką losową, a wyłączenie atomu szkodzi wybiórczo zadaniom, które go używają | biblioteka losowa równie dobra albo szkoda jednakowa wszędzie |

**Moje przewidywania:** H5 0,6; H1 0,45; H4 0,6; H3 0,35 (0,6 dla E_pop); H2 0,25; H6 i H7 po 0,3.

## 8. Testy przyczynowe

1. **Zamiana historii:** ta sama sytuacja, historia z własnego świata albo z lustrzanego. Uwaga: samo przetasowanie kolejności to zły test, bo sieć może po prostu zbierać statystykę ruchów, a wtedy kolejność i tak nie ma znaczenia.
2. **Wyłączanie części wejścia E:** bez zamiaru, bez przewidywania, bez skutku. Pokaże, z której zależności korektor korzysta.
3. **Pamięć zerowana przy każdym celu:** czy E korzysta z wcześniejszych celów.
4. **Bliźniak bez zmian** (etap 2): oddziela uczenie się uczenia od zwykłej praktyki.
5. **Kolejność zmian w kwadracie łacińskim:** późniejsza zmiana nie może być po prostu łatwiejsza.
6. **Zamrażanie α albo φ i wyłączanie pojedynczych atomów** (etap 3).
7. **Historia innego robota** (E_pop) jako sufit.

## 9. Ryzyka

| ryzyko | co zrobię |
|---|---|
| E nie nauczy się czytać historii, bo przeżył za mało zmian (E0, ContextWorld) | E+aug i E_pop pokażą, czy winna jest architektura, czy różnorodność |
| Gubienie punktu udaje błąd ruchu | wspólne śledzenie z ponownym odnajdywaniem, osobny pomiar, warunek idealny w pilotażu |
| Postęp to praktyka, a nie uczenie się uczenia | bliźniak bez zmian |
| Cele nieosiągalne po zmianie | eksperymentator sprawdza osiągalność prawdziwą geometrią przed życiami, tak samo dla wszystkich |
| D niestabilny | strojenie tylko na 198–199, zamknięta siatka |
| Atomy to artefakt rzadkości | biblioteka losowa tej samej wielkości i test wybiórczości |
| Mała moc: 12 robotów, szum celów | pary na tych samych celach; NIEROZSTRZYGNIĘTE zamiast naciągania |
| Zajęte GPU | start tylko przy wolnym GPU, punkty kontrolne co okres życia, twarde limity |

## 10. Koszt

Podstawa z logów E28.5 [VERIFIED]: ok. 1 s na interakcję ze śledzeniem przy 4 robotach naraz; dzieciństwo 26–38 min na robota (w dwóch turach 26–27, w trzeciej 38); dopasowanie wszystkich modeli jednego robota ok. 2,5–3 min.

| część | symulacja | uczenie ucznia | zegar przy wolnym GPU |
|---|---|---|---|
| Etap 1, pilotaż (198–199) | 2 krótkie życia × 8 wariantów | sen, strojenie D | 1 h |
| Etap 1, główny (224–235) | 8 żyć × 320 interakcji na robota | ok. 20 min na robota | 3,2 h |
| Etap 2, dzieciństwo 236–247 | 12 × ok. 27–38 min, 4 naraz | dopasowanie W5c | 1,8–2,3 h |
| Etap 2, życia (4 warianty × 440 interakcji) | ok. 30 min na robota | sen, ok. 15 min na robota | 2,3 h |
| Etap 3, prymitywy | ok. 25 min łącznie | atomy z nagrań | 1,3 h |
| **razem** | | | **ok. 10 h** |

- Przy GPU zajętym przez inny program do ×2–3.
- 0 USD, ≤ 5 procesów, RAM jak dotąd (ok. 1,5 GB na proces).
- **Proponuję zatwierdzać etapami. Etap 1: limit 5 h.**

## 11. Wybory projektowe do ewentualnej zmiany

1. **Roboty w etapie 1:** 224–235 (oszczędza ok. 2 h, ale to roboty z E28.5) czy świeże 236–247 od razu? Proponuję 224–235, bo świeże zostawiam na etap 2, gdzie zapada główne rozstrzygnięcie o uczeniu się uczenia.
2. **Wymiana Library of Hands na inną kontrolę** w etapie 2, jeśli jest ważniejsza dla Ciebie.

## 12. Kolejność po zatwierdzeniu

1. Bramka nowości i `plans/E29.json` z walidacją.
2. Kod i pilotaż na 198–199.
3. Prerejestracja z zamrożonymi progami, commit.
4. Etap 1, analiza, raport, bramka 1.
5. Dopiero potem Twoja decyzja o etapie 2.

## Źródła

- Sterowanie i korekta:
  - [Sadeghi 2018](https://arxiv.org/abs/1712.07642);
  - [IRP 2022](https://arxiv.org/abs/2203.00663);
  - [DURableVS 2022](https://arxiv.org/abs/2202.03697);
  - [DIJE](https://arxiv.org/abs/2507.00446);
  - [Jägersand i in. 1997](https://www.cs.rochester.edu/users/faculty/nelson/pubs/abstracts/1997_icra_servo.html), serwo bez kalibracji: przybliżony startowy Jakobian pomaga przy ≥ 6 stopniach swobody.
- Adaptacja i pamięć (2026, streszczenia):
  - [ICWM](https://arxiv.org/abs/2606.26025), [Library of Hands](https://arxiv.org/abs/2611.12678), [ReKAP](https://arxiv.org/abs/2612.00711);
  - [Fast Plasticity](https://arxiv.org/abs/2611.39073), [AFTER](https://arxiv.org/abs/2611.15215), [MRAS-WM](https://arxiv.org/abs/2612.22378);
  - [Few-Shot Residual](https://arxiv.org/abs/2611.13592), [SE-JEPA](https://arxiv.org/abs/2611.39434), [ContextWorld](https://arxiv.org/abs/2612.01530).
- Prymitywy:
  - [SPIRE](https://arxiv.org/abs/2611.14840), [CABRA](https://openreview.net/forum?id=qPRbaqMTnX), [SAR](https://arxiv.org/abs/2307.03716);
  - [Driscoll i in. 2024](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11239504/).
- Mózg:
  - [Braun i in. 2009](https://pmc.ncbi.nlm.nih.gov/articles/PMC2669412);
  - [Smith i in. 2006](https://pmc.ncbi.nlm.nih.gov/articles/PMC1463025);
  - [Herzfeld i in. 2014](https://pmc.ncbi.nlm.nih.gov/articles/4506639/);
  - [Jordan i Rumelhart 1992](https://bibsonomy.org/bibtex/2bb299411088463761f49a105d27e3a4e/yish).
