# Roboty, które „myślą” przed akcją i „pytają” — rozumowanie w VLA, wyobraźnia (modele świata), compute w czasie testu, prośba o pomoc i akcje sondujące (stan na 2026-12-05)

Notatka robocza (wątek C3) — robotyczny odpowiednik dwóch idei właściciela: „myślenie” (obliczenia wewnętrzne zamiast prawdziwych prób) oraz „uczenie się zadawania lepszych pytań” (T26; T24 — wybór akcji sondującej, która rozróżnia wyjaśnienia własnego błędu). Buduje na notatkach `myslenie_zamiast_prob.md` i `pytania_i_projektowanie_eksperymentow.md` (tam: wyobrażone rollouty pomagają tylko krótkie; replay często dorównuje modelowi; głębokie modele świata źle adaptują się do lokalnych zmian; myślenie usuwa tylko wiedzę już obecną w danych, ale nieprzepracowaną). Tylko literatura; nic nie uruchamiałem.

**Oznaczenia głębokości czytania:** **[PT]** = pełny tekst (arxiv.org/html) czytany wybiórczo filtrem słów kluczowych (abstrakt + akapity z wynikami/ablacjami/ograniczeniami, ok. 5–8 tys. znaków); **[A]** = tylko abstrakt; **[S]** = tylko fragment z wyszukiwarki (często streszczenie generowane przez wyszukiwarkę — traktować ostrożnie); **[P]** = z pamięci, NIEZWERYFIKOWANE. Liczby firmowe oznaczam „(raport firmy)”.

*(Plik w budowie — karty źródeł dopisywane partiami.)*

---

## Karty źródeł (robocze)

### K1. ECoT — Robotic Control via Embodied Chain-of-Thought Reasoning (Zawalski, Chen, Pertsch, Mees, Finn, Levine; 2024; CoRL 2024; arXiv 2407.08693) [PT]
URL: https://arxiv.org/abs/2407.08693
- Co robi przed akcją: OpenVLA (Llama-2 7B) trenowana, by przed każdą akcją wygenerować łańcuch TASK → PLAN → SUBTASK → MOVE (np. „move left”) → GRIPPER (pozycja chwytaka w pikselach) → OBJECTS (bounding boxy). Dane rozumowania wygenerowane automatycznie (Prismatic-7B opis sceny, Grounding DINO boxy, OWLv2+SAM chwytak, prymitywy ruchu z propriocepcji, Gemini 1.0 składa łańcuch) dla całego Bridge v2 (>2,5 M przejść, 7 dni).
- Liczby: +28 p.p. bezwzględnie vs OpenVLA w zadaniach generalizacji (nowe obiekty, sceny, widoki, instrukcje), bez dodatkowych danych robota. Tabela 1: przewaga nad Octo/OpenVLA/RT-2-X/**Naïve CoT** = 45/22/19/18 p.p. (widok w rozkładzie) i 48/34/16/16 p.p. (widok spoza rozkładu). **Ablacja „Naïve CoT”** (tylko językowe podzadania, bez ugruntowania w boxach/chwytaku) jest wyraźnie gorsza — to ugruntowane kroki wizualno-ruchowe dają zysk.
- Korekta przez człowieka: jedna językowa interwencja na epizod (ChatGPT przepisuje łańcuch) podnosi sukces na najtrudniejszych zadaniach z 32% o +48 p.p.; OpenVLA i RT-2-X z tą samą interwencją (wpisaną do instrukcji) korzystają „nie w tym samym stopniu”.
- Koszt: tokenów na krok 7 (OpenVLA) → ok. 350 (ECoT). Przyspieszenia: zamrażanie wysokopoziomowej części łańcucha na 5 kroków (używane w wynikach głównych) lub wykonanie asynchroniczne (największe przyspieszenie, ale 2× compute). Wariant z zamrożonymi boxami gorszy od pełnego ECoT, lecz lepszy od baseline'ów (106 prób na politykę).
- Wierność: autorzy sami piszą, że inspekcja łańcucha „nie jest kuloodporna” — model może przewidzieć plan i potem od niego odejść; „w praktyce” łańcuchy „często silnie korelują” z akcjami (brak miary ilościowej).
- Ograniczenia: tylko Bridge/WidowX; mała liczba prób na zadanie; kolejność kroków rozumowania nieeksplorowana; fine-tuning zabija konwersacyjność VLM (naprawialne ko-treningiem 3:1).

### K2. ECoT-Lite — Training Strategies for Efficient Embodied Reasoning (Chen, Zawalski i in.; 2025; CoRL 2025, PMLR v305; arXiv 2505.08243) [PT]
URL: https://arxiv.org/abs/2505.08243 ; https://proceedings.mlr.press/v305/chen25a.html
- **Najważniejsza ablacja dla pytania „treść czy compute”.** Trzy hipotezy: (H1) rozumowanie poprawia reprezentacje; (H2) rozumowanie jako rusztowanie/kurrikulum; (H3) więcej tokenów = więcej obliczeń = większa ekspresywność.
- Wyniki (LIBERO-90, MiniVLA): ECoT 90,8% i reasoning dropout 89,4% vs poprzedni SOTA 88,6%; reasoning pre-training +5,4 p.p.; co-training +1,9 p.p.; scaffolding +2,9 p.p.; **„thinking tokens” (niesemantyczne tokeny zwiększające compute) −3,8 p.p. względem baseline** → autorzy: główną korzyścią „nie jest zwiększona ekspresywność polityki, lecz faktyczne uczenie się produkowania semantycznie sensownych kroków”.
- Kiedy generowanie rozumowania w czasie testu ma znaczenie: na wąskim LIBERO-90 dropout działa tak samo z generowaniem i bez (rozumowanie „zinternalizowane”); na zróżnicowanym Bridge włączenie generowania w teście poprawia wynik. Na Bridge pełny ECoT nadal najlepszy, ale ECoT-Lite ok. 3× szybsze; pre-training lepszy od dropout.
- Koszt: ECoT ok. 1–1,2 Hz (H100, TensorRT-LLM FP8) lub 0,3–0,5 Hz (RTX 4090), vs zwykła VLA 3–4 Hz; abstrakt/wyszukiwarka: ECoT-Lite +10–19% nad konwencjonalnymi VLA przy prędkości standardowej VLA [S dla zakresu 10–19%].
- Ograniczenia: zadania „semantyczne” (nie logiczne/symboliczne); jedna rodzina architektur; ocena real tylko Bridge.

### K3. CoT-VLA — Visual Chain-of-Thought Reasoning for Vision-Language-Action Models (Zhao, Lu, Kim, … Finn, … Lin; NVIDIA/Stanford/MIT; 2025; CVPR 2025; arXiv 2503.22020) [PT]
URL: https://arxiv.org/abs/2503.22020
- Co robi przed akcją: generuje **obraz podcelu** (256 tokenów obrazu, n klatek naprzód) — „myślenie wizualne” — potem chunk akcji. Krok wyobraźni trenowany też na wideo bez akcji (EPIC-KITCHENS, Something-Something), krok akcji tylko na demonstracjach. Baza VILA-U 7B.
- Liczby (abstrakt): +17% vs SOTA VLA w zadaniach realnych i +6% w symulacji (LIBERO). **Ale** w Bridge-V2 (10 prób/kategorię): Visual 65% vs OpenVLA 75%; Motion 60% vs 45%; Semantic 50% vs 40%; Language 70% vs 75% — czyli wizualne CoT bywa gorsze na generalizacji wizualnej i językowej.
- Ablacja: LIBERO-Spatial/Goal — VLA → +action chunking → +hybrid attention → +CoT; każdy krok dodaje (dokładne liczby w Fig. 6, nie wyciągnąłem). Brak ablacji „ten sam compute bez treści obrazu”. Sekcja 4.4: lepsze rozumowanie wizualne (np. przez pretrening na wideo) pomaga w zadaniach OOD (Franka, 2 nowe długie zadania).
- Koszt: 256 tokenów obrazu przed akcjami → znaczne spowolnienie (wartość liczbowa była w formule HTML i nie wyciągnęła się; z pamięci ok. 7× przy chunk = 10 — **[P] niezweryfikowane**). Autoregresyjne obrazy niższej jakości niż dyfuzyjne (SUSIE generuje ładniejsze cele, ale ma niższy sukces).
- Ograniczenia: małe liczby prób; brak kontroli compute.

### K4. RoboMonkey — Scaling Test-Time Sampling and Verification for Vision-Language-Action Models (Kwok, Agia, … Pavone, Mirhoseini i in.; Stanford; 2025; CoRL 2025, PMLR v305; arXiv 2506.17811) [PT]
URL: https://arxiv.org/abs/2506.17811
- Co robi przed akcją: próbkuje kilka akcji z VLA, dokłada perturbację gaussowską + głosowanie większościowe (rozkład propozycji), wybiera akcję **weryfikatorem VLM 7B** trenowanym na 20 M syntetycznych porównań preferencji (z Bridge V2).
- „Prawo skalowania w teście”: przy weryfikatorze-wyroczni błąd akcji (RMSE) maleje z liczbą próbek wg przybliżonego prawa potęgowego (CogACT, Octo, OpenVLA, SpatialVLA); nawet losowe próbkowanie + wyrocznia bije pojedynczą próbę OpenVLA.
- Liczby: SIMPLER (w rozkładzie) 47,5% średnio, +9 p.p. vs OpenVLA (bakłażan +19, klocki +10); realny WidowX OOD (4 zestawy × 10 prób, 120 rolloutów łącznie z baseline'ami) +25 p.p.; LIBERO-Long: fine-tuning VLA + weryfikatora +7 p.p. vs sam fine-tuning VLA. **V-GPS + OpenVLA w SIMPLER gorsze niż samo OpenVLA.**
- Koszt: 16 kandydatów w ok. 650 ms (≈1,5 Hz) na H100, 28 GB GPU; „41,3% niższa latencja niż naiwne próbkowanie” [S/projekt].
- Ograniczenia: wybór akcji per krok (lokalne poprawki precyzji), nie planowanie; weryfikator uczony na danych z tej samej dystrybucji (Bridge); małe N prób realnych. Następca MG-Select (arXiv 2510.05681) bez zewnętrznego weryfikatora — „konkurencyjny” z RoboMonkey przy niższej latencji [S].

### K5. Gemini Robotics 1.5 (Gemini Robotics Team, Google DeepMind; 2025; tech report arXiv 2510.03342) [PT, wybiórczo] — raport firmy
URL: https://arxiv.org/abs/2510.03342 ; blog: https://deepmind.google/discover/blog/gemini-robotics-15-brings-ai-agents-into-the-physical-world/
- Co robi przed akcją: „Thinking VLA” (GR 1.5, Thinking on) przeplata strumień myśli w języku naturalnym z ruchem; myśli schodzą do poziomu „move gripper to the left so that it is closer to the clothes”. Nad nim orkiestrator GR-ER 1.5 (planowanie, narzędzia, np. wyszukiwanie w sieci). Plus Motion Transfer (MT): uczenie z danych wielu ciał (ALOHA, Bi-arm Franka, humanoid Apollo), transfer umiejętności zero-shot między robotami.
- Liczby: benchmark 230 zadań; miara „progress score”. Fig. 6: włączenie myślenia daje „sizable improvement” w progress score na zadaniach wieloetapowych (np. sortowanie ubrań po kolorach) — **liczby tylko na wykresie, w tekście ich brak** (nie odczytałem). Wyjaśnienie autorów: myślenie rozkłada trudne tłumaczenie „długa instrukcja → akcja” na dwa łatwiejsze kroki (instrukcja → krótka komenda językowa → akcja); to ten sam mechanizm co w ECoT (MOVE).
- Ablacja „treść vs compute”: brak (porównanie tylko Thinking on/off na tym samym modelu). Brak oceny niezależnej — model dostępny „select partners”.
- Ograniczenia: raport firmy; brak latencji myślenia w wyciągu; ewaluacje wewnętrzne.

### K6. Do Vision-Language-Action Models Mean What They Say? On the Role of Faithfulness in Embodied Reasoning (2026; arXiv 2607.04681) [PT, wybiórczo]
URL: https://arxiv.org/abs/2607.04681
- Rozróżnienie: **funkcjonalne** rozumowanie (poprawia wynik) vs **wierne** (odzwierciedla rzeczywisty proces wyboru akcji). Rozumowanie może być funkcjonalne, nie będąc wiernym. Typowa „wierność” w VLA = zgodność rozumowania z akcją (reasoning–action alignment) — według autorów warunek konieczny, ale niewystarczający (pośrednie kroki mogą maskować związki przyczynowe; rozumowanie nieugruntowane, wewnętrznie niespójne).
- Metoda: krytyk **Pinocchio** ocenia ugruntowanie w obserwacji i spójność kroków; używany jako gęsta nagroda w RL post-trainingu.
- Liczby: **domena jazdy autonomicznej** (nie manipulacja): wierność +4% i +18% vs SOTA alignment i post-training na błędzie trajektorii; na syntetycznym teście OOD responsywność na rzadkie scenariusze kontrfaktyczne 1,6× wyższa niż SOTA.
- Ograniczenia: driving; miara wierności behawioralna (surogat), nie mechanistyczna.

### K7. Do What You Say: Steering Vision-Language-Action Models via Runtime Reasoning-Action Alignment Verification (2025; arXiv 2510.16281) [PT, wybiórczo]
URL: https://arxiv.org/abs/2510.16281
- Nazywa zjawisko: **„Embodied Chain-of-Thought Faithfulness Gap”** — nawet przy poprawnym planie tekstowym akcje VLA prowadzą do innego wyniku (np. chwyta serek zamiast zupy); szczególnie częste OOD (nowe instrukcje, obiekty, tła). Zbieżne z obserwacją ECoT, że „zdolności rozumowania modeli są silniejsze niż generowanie akcji warunkowane językiem”.
- Metoda (bez treningu): próbkuje kilka sekwencji akcji, **symuluje ich skutki**, VLM wybiera tę, której skutek najlepiej pasuje do własnego planu modelu.
- Liczby: ID +8% sukcesu; OOD do +20%; zadania kompozycji zachowań do +15% vs wcześniejsze metody; przewaga rośnie z rozmiarem danych fine-tuningu („silniejsza polityka daje lepszych kandydatów”). Rozszerzony LIBERO (symulacja).
- Ograniczenia: wymaga symulatora/modelu do przewidywania skutków; tylko symulacja w wyciągu.

### K8. DreamGen: Unlocking Generalization in Robot Learning through Video World Models (Jang i in., NVIDIA GEAR/UT Austin; 2025; CoRL 2025, PMLR v305; arXiv 2505.12705) [PT, wybiórczo]
URL: https://arxiv.org/abs/2505.12705 ; https://research.nvidia.com/labs/gear/dreamgen
- Co robi: „śni” dane — wideo-model świata (głównie WAN2.1, LoRA) dostrojony na teleoperacjach generuje wideo z klatki startowej + instrukcji; pseudo-akcje z latent action model lub IDM → „neural trajectories”; polityka (GR00T N1 itd.) trenowana na nich.
- Liczby: RoboCasa — dane syntetyczne do 333× demonstracji, zysk **log-liniowy** z liczbą trajektorii; realnie z 10–13 trajektorii/zadanie: GR1 37% → 46,4% (4 zadania), Franka 23% → 37% (3), SO-100 21% → 45,5% (2). Generalizacja „zero-to-one”: GR00T N1 trenowany tylko na pick&place — nowe zachowania w znanym otoczeniu 11,2% → 43,2% (14 zadań), nowe środowiska 0% → 28,5% (13 zadań). DreamGen Bench: wyższe wyniki modelu wideo ↔ lepsza polityka (8 modeli).
- Koszt: wygenerowanie 240k próbek RoboCasa = **54 h na 1500 GPU L40** (ok. 81 000 GPU-h). Ręcznie dawane klatki startowe.
- Porażki: proste zadania; automatyczny ewaluator fizyki „może halucynować”; zysk zależny od tego, czy model wideo przestrzega fizyki (physics following).
- Związek z wcześniejszym ustaleniem: to wyobraźnia jako **generator danych offline**, nie planowanie w pętli — zgodne z „myślenie usuwa wiedzę już obecną w danych (tu: w pretreningu wideo z internetu), ale nieprzepracowaną”.

### K9. KnowNo — Robots That Ask For Help: Uncertainty Alignment for Large Language Model Planners (Ren, Dixit, … Majumdar; Princeton/Google DeepMind; 2023; CoRL 2023; arXiv 2307.01928) [PT, wybiórczo]
URL: https://arxiv.org/abs/2307.01928
- Co robi: LLM-planer generuje wielokrotny wybór kolejnych kroków z pewnościami; **conformal prediction** wyznacza zbiór predykcji; jeśli >1 opcja → robot pyta człowieka. Gwarancja: przy poziomie 1−ε zadanie wykonane poprawnie w ≥1−ε scenariuszy (przy założeniach), minimalizując średni rozmiar zbioru (= mniej pytań).
- Liczby: na sprzęcie redukcja human help o 14% (krok) i 8% (próba) vs baseline; w symulacji przy rosnącej dwuznaczności redukcja pomocy vs Simple Set do 24% przy niektórych poziomach sukcesu; Prompt Set w ustawieniu Spatial tylko 35% sukcesu.
- Ograniczenia (autorzy): gwarancja zakłada, że scena jest w pełni ugruntowana w tekście i że niskopoziomowe akcje się udają; niepewność percepcji i polityki niskiego poziomu NIE jest kalibrowana; człowiek musi rzetelnie pomagać; wymiana i.i.d. (exchangeability) — przy przesunięciu rozkładu gwarancja nie obowiązuje. Robot pyta „który z kandydatów?”, nie wybiera pytania maksymalizującego informację (autorzy wskazują aktywne uczenie preferencji jako przyszły kierunek).

### K10. V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning (Assran i in., Meta FAIR/Mila; 2025; arXiv 2506.09985) [PT, wybiórczo] — raport firmy
URL: https://arxiv.org/abs/2506.09985
- Co robi przed akcją: **MPC w przestrzeni reprezentacji** — V-JEPA 2-AC (300M, block-causal) przewiduje reprezentację następnej klatki warunkowo na akcji; plan metodą CEM do obrazu-celu, wykonanie pierwszej akcji, ponowne planowanie co krok. Post-trening na <62 h nieoznakowanego wideo DROID (23k trajektorii, sukcesy i porażki), zero danych z laboratoriów testowych, zero nagrody.
- Liczby (Tabela 3, 10 prób/umiejętność, 2 laboratoria, Franka): Reach 100% (Octo też 100%); Grasp kubek/pudło 65%/25% vs Octo 15%/0%; Reach-with-object 75%/75% vs 15%/70%; Pick&Place 80%/65% vs 15%/10%. Cosmos (7B, dyfuzja wideo) jako model świata: 80% na reach, słabiej na interakcjach.
- Koszt: V-JEPA 2-AC **16 s planowania na akcję** (RTX 4090, 80 próbek × 10 iteracji CEM); Cosmos **4 min na akcję** (pełne pick&place > 1 h).
- Porażki (autorzy): wrażliwość na pozycję kamery (ręcznie szukano działającej pozycji; model musi sam wywnioskować osie akcji z obrazu); **długi horyzont** — błąd autoregresji rośnie z długością rolloutu, a przestrzeń szukania rośnie wykładniczo → potrzebne obrazy podcelów; tylko cele obrazowe. Zgodne z ustaleniem „krótkie wyobrażenia pomagają, długie nie”.
- Następca: „What Drives Success in Physical Planning with Joint-Embedding Predictive World Models?” (arXiv 2512.24497) — JEPA-WM bije DINO-WM i V-JEPA-2-AC [S].

### K11. Ctrl-World: A Controllable Generative World Model for Robot Manipulation (Guo i in.; 2025, ICLR 2026 wg wyszukiwarki; arXiv 2510.10125) [A]
URL: https://arxiv.org/abs/2510.10125
- Wielowidokowy model świata warunkowany akcjami (DROID: 95k trajektorii, 564 scen), spójny >20 s; pamięć z pozycją. „Dokładnie rangowanie polityk bez realnych rolloutów” (rangowanie, nie dopasowanie procentów sukcesu [S]). Syntetyzowanie udanych trajektorii w wyobraźni + SFT: **+44,7%** sukcesu polityki.
- Powiązane [S]: WorldEval (arXiv 2505.19017, Policy2Vec; „silna korelacja” z realnym wynikiem, rangowanie checkpointów, detektor niebezpiecznych akcji) [A]; WEAVER (arXiv 2606.13672): modele pretrenowane **niedoszacowują** wyników polityk, po fine-tuningu Pearson ρ = 0,87 [S]; Physical Canvas (arXiv 2610.28613): dodanie nadzoru stanu podnosi średnią korelację z 0,602 do 0,885 [S].

### K12. SAFE: Multitask Failure Detection for Vision-Language-Action Models (2025; NeurIPS 2025; arXiv 2506.09937) [A]
URL: https://arxiv.org/abs/2506.09937
- Wewnętrzne cechy VLA (OpenVLA, π0, π0-FAST) zawierają „wystarczającą, ogólną między zadaniami wiedzę o sukcesie/porażce”; SAFE uczy skalar „prawdopodobieństwo porażki”, testowany na niewidzianych zadaniach; najlepszy kompromis trafność–czas wykrycia z conformal prediction. Cel: robot może się zatrzymać, cofnąć lub poprosić o pomoc. Liczby nie wyciągnięte.

### K13. INSIGHT: INference-time Sequence Introspection for Generating Help Triggers in VLA Models (2025; arXiv 2510.01389) [A]
URL: https://arxiv.org/abs/2510.01389
- π0-FAST; per-tokenowa entropia, log-prob, aleatoryczna/epistemiczna niepewność (Dirichlet) → mały transformer → „wyzwalacz prośby o pomoc”. **Dynamika czasowa niepewności tokenów przewiduje potrzebę pomocy znacznie lepiej niż statyczne wyniki na poziomie sekwencji.** Silne etykiety lepsze; słabe „konkurencyjne”, gdy trening i ewaluacja są zgodne (czyli gorzej przy przesunięciu). Liczby nie wyciągnięte.

### K14. UPS — When to Act, Ask, or Learn: Uncertainty-Aware Policy Steering (2026; RSS 2026; arXiv 2602.22474) [A]
URL: https://arxiv.org/abs/2602.22474
- VLM-weryfikator wybiera spośród próbek polityki (diffusion policy); conformal prediction kalibruje złożenie VLM + polityka; trzy strategie: wykonaj (pewne), **zapytaj o doprecyzowanie zadania** (niepewność semantyczna), **poproś o interwencję** (polityka niezdolna). Interwencje → residual learning (ciągłe uczenie). Twierdzenie: rozróżnia przypadki pewne/dwuznaczne/niewykonalne i minimalizuje kosztowne interwencje vs nieskalibrowane baseline'y. Liczb w abstrakcie brak. Krytyka wcześniejszych: VLM-weryfikatory są **nadmiernie pewne siebie**.

### K15. Ask-to-Act — Grounding Multimodal LLMs to Embodied Agents that Ask for Help with Reinforcement Learning (2025; arXiv 2504.00907) [A]
URL: https://arxiv.org/abs/2504.00907
- Jedyna znaleziona praca, w której **polityka uczy się (online RL), KTÓRE pytanie zadać** (i kiedy): MLLM jako VLA w symulowanym domu, przy niedookreślonej instrukcji („przynieś kubek”) ma zadawać „minimalne, ale istotne” pytania; nagrody generowane przez LLM oceniają akcje i pytania. Wynik: +10,4 do +16,5 p.p. nad baseline'ami (GPT-4o zero-shot, SFT), „dobrze generalizuje” na nowe sceny/zadania. Akcje wysokopoziomowe (wyrocznia), nie niskopoziomowe sterowanie; korzyść mierzona sukcesem, nie liczbą prób.

### K16. ASID: Active Exploration for System Identification in Robotic Manipulation (Memmel i in., UW; 2024; ICLR 2024; arXiv 2404.12308) [PT, wybiórczo]
URL: https://arxiv.org/abs/2404.12308
- **Najbliższy robotyczny odpowiednik T24 w wersji „fizycznej”:** polityka eksploracji trenowana w symulacji maksymalizuje **informację Fishera** o nieznanych parametrach (masa, bezwładność, tarcie); 1 epizod w realu → identyfikacja parametrów symulatora → polityka zadania trenowana w poprawionym symulatorze → często transfer zero-shot.
- Liczby: „typowo wystarczy jeden epizod danych z realu”. Tabela 1 (symulacja): **losowa eksploracja zawodzi tam, gdzie potrzebna jest ukierunkowana** (uderzenie kuli, bezwładność pręta); domain randomization nie rozwiązuje ustawienia pręta jednym ruchem; wyuczony estymator (Kumar 2019, ASID+estimator) nie generalizuje na niewidziane trajektorie — gorszy od optymalizacyjnej SysID. Zadania: sphere striking, laptop articulation, rod balancing, shuffleboard.
- Kluczowy wgląd: polityka zadania z symulacji nie przenosi się, ale **polityka eksploracji z symulacji przenosi się** (by poznać masę, wystarczy dowolny kontakt).
- Ograniczenia: wymaga parametrycznego symulatora i znanej listy parametrów; Fisher mierzy informację o parametrach, nie o „wyjaśnieniach błędu”.
- Następca SPI-Active (legged, arXiv 2505.14266): +42–63% vs baseline'y w lokomocji [S].

### K17. Poke and Strike: Learning Task-Informed Exploration Policies (2025; CoRL 2025; arXiv 2509.00178) [PT, wybiórczo]
URL: https://arxiv.org/abs/2509.00178
- Polityka eksploracji (RL) nagradzana **wrażliwością uprzywilejowanej polityki zadania na błąd w szacowanym parametrze** → bada tylko te właściwości, które mają znaczenie dla zadania (task-informed, nie „wszystkie parametry”). Ensemble estymatora daje niepewność; **przejście od eksploracji do zadania, gdy niepewność spadnie poniżej progu** wyznaczonego z sukcesu zadania w symulacji.
- Liczby: uderzanie krążka (KUKA iiwa): **90% sukcesu przy średnim czasie eksploracji < 1,2 s**; baseline'y najwyżej 40% albo wymagają nieefektywnego odpytywania symulatora i ponownego treningu w teście.
- Ograniczenia (autorzy): zakłada nieskorelowany wpływ błędów parametrów; stały kształt obiektu; złożona dynamika (odkształcenia, lepkość) poza zasięgiem.

### K18. Act, Sense, Act / CoMe-VLA (2026; arXiv 2602.04600) [A] + przegląd aktywnej percepcji w VLA [S]
URL: https://arxiv.org/abs/2602.04600
- Aktywna percepcja jako zależna od historii pętla akcja–percepcja napędzana **akcjami poszukującymi informacji** i rozgałęzieniem decyzji; VLA uczony na dużych danych egocentrycznych ludzi (koordynacja ręka–oko), humanoid na kołach; tylko twierdzenia jakościowe w abstrakcie („silna odporność”). Wg wyszukiwarki krytykuje wcześniejsze prace, że traktują ruch głowy/oka jako dodatkowy wymiar akcji optymalizowany pod natychmiastowe wykonanie zadania [S].
- Inne [S]: EyeVLA (arXiv 2511.15279; PTZ kamera wybiera najbardziej informatywny widok), ActiveVLA (arXiv 2601.08325; wybór punktu widzenia przez syntezę widoków 3D, zyski na 3 benchmarkach symulacyjnych), SaPaVe (arXiv 2603.12193; najpierw ruch kamery na 200k parach, potem łącznie z manipulacją, fine-tuning π0 i GR00T-N1), ActiveScale (arXiv 2609.18514; tokeny historii kamery w π0.5). Żadna z nich (wg abstraktów/snippetów) nie mierzy korzyści jako „mniej realnych prób”.

### K19. π0.5: a Vision-Language-Action Model with Open-World Generalization (Physical Intelligence; 2025; arXiv 2504.16054; CoRL 2025 [P]) [PT, wybiórczo] — raport firmy
URL: https://arxiv.org/abs/2504.16054
- Co robi przed akcją: ten sam model najpierw przewiduje **podzadanie w języku** („high-level inference”, np. „pick up the pillow”), potem akcje (flow-matching action expert). Ko-trening: dane wielu robotów, web data (WD), werbalne instrukcje od ludzi-„nadzorców” (VI), adnotacje podzadań.
- **Ablacja wysokiego poziomu (Fig. 13, zadania w nieznanych domach):** pełny model (jawne podzadania w teście) najlepszy i **lepszy nawet od wyroczni „human HL”** (człowiek podaje podzadania); **drugi najlepszy jest „implicit HL”** — brak generowania podzadań w teście, ale dane podzadań w treningu; „no HL” (bez danych i bez inferencji) słabszy; bez VI i bez WD „znacząco gorsze”; **GPT-4 zero-shot jako planer — najgorszy** (adaptacja VLM do danych robota jest kluczowa). Dokładnych liczb nie wyciągnąłem (wykres).
- Wniosek dla „treść vs compute”: większość zysku daje *uczenie się* treści rozumowania (dane podzadań), a jej jawne generowanie w teście dokłada resztę — ten sam wzór co ECoT-Lite (K2) i ERVLA (K20).
- Ograniczenia: ewaluacja własna firmy; brak latencji wyższego poziomu w wyciągu.

### K20. ERVLA — Revisiting Embodied Chain-of-Thought for Generalizable Robot Manipulation (2026; arXiv 2606.03784; slajdy NeurIPS 2026 spotlight wg wyszukiwarki) [PT, wybiórczo]
URL: https://arxiv.org/abs/2606.03784
- Najbardziej systematyczne badanie pól ECoT (VLABench, StarVLA, FAST). **Treść ma znaczenie i może szkodzić:** same wysokopoziomowe opisy (cel, plan) lub same boxy „niewystarczające”; Movement+Reasoning +5,2 pkt; Subtask+Movement+Point trajectory +7,4; pełne ECoT największy zysk — „skuteczny CoT musi łączyć rozumienie semantyczne z wykonywalnym ruchem”. **„CoT contamination”:** przy pretreningu na Bridge z etykietami z detektorów pola Gripper i Bounding box **obniżają** wynik o −5,6 i −6,1 pkt; reasoning dropout zmniejsza szkodę do −0,8 i −1,0.
- Wynik: LIBERO-Plus 86,9% (trening tylko na LIBERO; 100% na wariacjach tła i oświetlenia w torze Spatial), VLABench 53,2% — **bez obowiązkowego CoT w teście**. Jawny CoT w teście opisany jako „wolny i kruchy” (opóźnienie, akcja zależy od wcześniejszego rozumowania → kumulacja błędów).
- Ograniczenia (autorzy): wartość pretreningu rozumowania ograniczona jakością „podłoża” rozumowania; gęste pola ugruntowania podatne na błędy detektora, kalibracji, okluzje.
- Wg snippetu slajdów: baseline bez CoT 25,2% na VLABench; wariant z dropout ok. 24% vs ok. 19–20% bez dropout (dotyczy badania terenowego, nie modelu końcowego) [S].

### K21. INT-ACT — From Intention to Execution: Probing the Generalization Boundaries of VLA Models (2025; arXiv 2506.09930) [A] — ewaluacja niezależna
URL: https://arxiv.org/abs/2506.09930
- 50 zadań symulacyjnych w 10 podkategoriach (język, wizja, obiekty), kilka SOTA VLA. **„Dobre intencje” nie przekładają się na precyzyjne wykonanie:** OOD polityki często mają spójne intencje (percepcja, plan wysokiego poziomu), ale zawodzą w akcji; fine-tuning na akcjach **eroduje** ogólne zdolności rozumowania VLM. Zbieżne z „faithfulness gap” (K7).

### K22. Position: Vision-Language-Action Models Cannot Be Verified to Perform Physical Reasoning (2026; arXiv 2606.30686) [A]
URL: https://arxiv.org/abs/2606.30686
- Teza: odsetek sukcesu nie rozróżnia „mapowania semantycznego” od „fizycznej decyzji o akcji”; wzrosty na benchmarkach są zgodne z wieloma wyjaśnieniami (dopasowanie semantyczne, nakładanie się rozkładów, prawdziwa generalizacja fizyczna); „narrative drift” — kolejne systemy dziedziczą interpretację bez izolowania mechanizmu. Propozycja: ewaluacje z kontrolowaną zmiennością osobno dla generalizacji semantycznej i fizycznej.

### K23. VPP — Video Prediction Policy: A Generalist Robot Policy with Predictive Visual Representations (Hu, Guo i in.; 2024/2025; ICML 2025 spotlight; arXiv 2412.14803) [A]
URL: https://arxiv.org/abs/2412.14803
- Wyobraźnia „ukryta”: reprezentacje wewnątrz video diffusion model (przewidujące przyszłość) jako enkoder; polityka = niejawny model odwrotnej dynamiki warunkowany na przewidywanej przyszłości (bez generowania pełnego wideo). Dostrojenie na danych robota + wideo ludzi.
- Liczby (v2/ICML): +18,6% względnie na CALVIN ABC-D (średnia długość 3,35 → 4,33 wg snippetu), +31,6% sukcesu w realnych zadaniach zręcznościowych. **Wersja v1 podawała +28,1% i +28,8%** — liczby zmieniały się między wersjami [S].
- Pokrewne [P, niezweryfikowane]: UniPi (Du i in. 2023, arXiv 2302.00111) — polityka jako generacja wideo + IDM; GR-1/GR-2 (ByteDance, arXiv 2312.13139, 2410.06158) — pretrening na przewidywaniu wideo, potem akcje; Genie Envisioner (arXiv 2508.05635). Nie czytałem — tylko nazwy.

### K24. Physics-IQ — Do generative video models understand physical principles? (Motamed i in., Google DeepMind; 2025; WACV 2026; arXiv 2501.09038) [S]
URL: https://arxiv.org/abs/2501.09038
- 396 wideo × 8 s, 66 scenariuszy fizycznych; modele (Sora, Runway, Pika, Lumiere, SVD, VideoPoet) przewidują 5 s kontynuacji. **Rozumienie fizyki „poważnie ograniczone” i niezwiązane z realizmem wizualnym.** Audyt „Physics-IQ Verified” (arXiv 2606.18943): poprawia 57,6% próbek, ranking zmienia się umiarkowanie (Kendall τ = 0,46) [S].
- Znaczenie: modele wideo używane jako „wyobraźnia” robotów (DreamGen, Ctrl-World, Cosmos) dziedziczą tę słabość; DreamGen sam przyznaje, że jego automatyczny sędzia fizyki „halucynuje”.

