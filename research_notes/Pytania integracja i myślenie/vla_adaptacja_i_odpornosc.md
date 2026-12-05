# VLA i generalistyczne polityki robotów: adaptacja do nowego zadania, nowego ciała, uszkodzeń i zmienionej dynamiki — ile prób, jaki koszt z góry, które reprezentacje i drogi treningu przenoszą (wątek C4, stan na 2026-12-05)

Status: UKOŃCZONE 2026-12-05 (zapisywane przyrostowo). Tylko literatura; nic nie uruchamiano (żadnych symulacji, treningu ani kodu projektu).
Notatka mapuje tezy właściciela T27–T30 na stronę VLA. Nie powtarzam szczegółowo źródeł z wcześniejszych notatek (PEA arXiv 2611.28308, LIBERO-RIG arXiv 2610.18843, RoboStress arXiv 2609.37334 — zob. `Tani trening robotów mapa i tezy/otwarte_problemy_i_wyniki_negatywne.md`; RL4VLA/Liu 2025 arXiv 2505.19789 i π0 arXiv 2410.24164 — zob. `kilka_prob_i_przenoszenie.md` S35–S36; 2410.12124 — zob. `przestrzen_bez_wspolrzednych.md`), tylko się do nich odwołuję.

**Oznaczenia głębokości czytania:** **[PEŁNY]** = pełny tekst HTML z arXiv przefiltrowany po słowach kluczowych (abstrakt + akapity z wynikami/ablacjami/ograniczeniami; nie każdy akapit); **[PEŁNY-fragm.]** = pełny tekst, ale filtr zwrócił tylko część wyników; **[ABSTRAKT]** = tylko abstrakt/strona abs; **[SNIPPET]** = tylko tekst wyszukiwarki (streszczenie wyszukiwarki, nie źródło); **[WTÓRNE]** = liczba podana przez inną pracę o tej pracy; **[PAMIĘĆ — NIEZWERYFIKOWANE]** = z pamięci modelu.

---

## Rejestr źródeł (numeracja V1…; dopisywany na bieżąco)

### A. Adaptacja do nowego zadania: pokazy, obliczenia, wydajność próbkowa

#### V1. „How Many Demonstrations Does a VLA Need? On the Sample Efficiency of VLA Finetuning", 2026 (XI), arXiv:2611.09964 — [PEŁNY]
- URL: https://arxiv.org/abs/2611.09964
- Sześć VLA (π0, π0.5, GR00T N1, N1.5, N1.6, N1.7) × cztery zestawy LIBERO; zmieniane: liczba pokazów i liczba kroków optymalizacji. 120 przebiegów fine-tuningu, ~1400 ewaluacji checkpointów, >550 tys. epizodów symulowanych.
- Kluczowe liczby: na LIBERO-Spatial pięć z sześciu modeli osiąga 97–99% przy pełnym zbiorze (432 pokazy na cały 10-zadaniowy zestaw), ale tylko **31–94% przy 50 pokazach** (na cały zestaw, nie na zadanie). **π0.5 potrzebuje 2–5× mniej pokazów niż π0**; na Spatial π0.5 z 25 pokazami = 75,0% vs π0 z 50 pokazami = 63,0%. **GR00T N1.5 adaptuje się wydajniej niż N1.6 i N1.7** (mocniejsze zero-shot) na trzech z czterech zestawów. Cytat: „Models with stronger reported zero-shot performance, trained on more data with more parameters can match their predecessors at full data and still require up to twice the data or compute to get there."
- Obliczenia: wspólny efektywny batch 48; pełne przebiegi od 1,6 tys. kroków (≈1,5 epoki) do 16,9 tys. kroków (LIBERO-Long, 8 epok).
- Ograniczenia: tylko symulacja (LIBERO, nasycony benchmark — zob. wcześniejsze notatki), jedno ziarno na przebieg (seed 42 / 43), część budżetów GR00T „in progress"; tylko behavior cloning jako procedura adaptacji; brak OpenVLA-OFT.
- Znaczenie: **T28/T29** — „wynik przy pełnych danych" ukrywa różnice w koszcie adaptacji; mocniejszy model bazowy (zero-shot) bywa *gorszym* punktem startu do nauki nowego zadania. To dokładnie wzór T29 przeniesiony na poziom modeli bazowych.

#### V2. „RL-Only Bootstrapping of OpenVLA-OFT for a Novel Cable-Driven Robot Embodiment", 2026, arXiv:2608.01013 — [PEŁNY]
- URL: https://arxiv.org/abs/2608.01013
- OpenVLA-OFT dostosowany bez żadnych pokazów do robota linowego (CDPR) z prostym chwytakiem i nieznanym interfejsem sterowania; RL w symulacji z gęstą nagrodą geometryczną: PPO, potem GRPO.
- Liczby: na czterech poleceniach kierunkowych średni sukces **34,25% (PPO) → 53,50% (PPO→GRPO)**; „move forward" zostaje na 62%. Budżet: **PPO ~175 h + GRPO ~170 h na 2× A40 = ~345 h GPU, zero pokazów** dla nowego ciała.
- Liczby wtórne o kosztach bazowych [WTÓRNE]: OpenVLA 7B pretrenowany na 970 tys. pokazów z OXE na **64 A100 przez 15 dni**; dla nowych stanowisk Franka adaptacja **10–150 pokazów na zadanie**, LoRA na **1,4% parametrów**; oficjalny przepis OpenVLA-OFT: **8 A100/H100, 50–150 tys. kroków**, filtrowane udane pokazy.
- Ograniczenia: tylko symulacja, proste polecenia („move left"), metryka zaniża sukces w zadaniu „move to <object>".
- Znaczenie: **T28** — nowe ciało bez pokazów kosztuje setki godzin GPU i osiąga ~50%; to, „czego robot nie wie" o nowym ciele, jest duże nawet dla 7B modelu pretrenowanego na 970 tys. pokazów.

### B. Uszkodzenia, zużycie, zmiana aktuacji (następcy PEA / LIBERO-RIG / RoboStress)

#### V3. „Uncovering Vulnerability of Vision-Language-Action Models under Joint-Level Physical Faults" (J-PARC), 2026 (VI), arXiv:2606.10501 — [PEŁNY]
- URL: https://arxiv.org/abs/2606.10501
- Usterki na poziomie stawu Franka Panda w LIBERO: zablokowany staw, ograniczony zakres ruchu, zwiększone tarcie. Wnioski: degradacja **zależy od stawu**; „feasible faults such as increased joint friction can still substantially reduce success rates" — spadek nie wynika tylko z fizycznej niewykonalności; **błąd się kumuluje w pętli zamkniętej**: po kilku krokach z zablokowanym stawem nawet powrót do sprawnego ciała nie wystarcza do odzysku („even fault-free execution may be insufficient for recovery"). Stany wywołane usterką stawu różnią się od stanów wywołanych szumem akcji (więc trening z szumem akcji ich nie pokrywa).
- Metoda J-PARC: rezydualny kalibrator dla zamrożonego VLA, wnioskuje ukryty „reżim usterki" z ostatniej dynamiki stawów. Trenowany **tylko na zablokowanych stawach** (pary: przebieg bez usterki i z usterką z tego samego stanu początkowego). Wyniki: zablokowany staw — OpenVLA-OFT **42,3% → 46,8%**, π0.5 **48,4% → 55,2%**; poprawa także przy **tarciu niewidzianym w treningu**; brak szkody bez usterki. Osadzenia enkodera grupują się wg uszkodzonego stawu. Prawdziwy robot: przy zablokowanym stawie 4 lub 5 polityka bazowa przegrywa we wszystkich próbach, J-PARC wygrywa „in most trials" (liczb nie wyciągnąłem).
- Ograniczenia: zysk w symulacji mały (+4,5 do +6,8 pp); adaptacja online jako future work [SNIPPET]; dane kalibracyjne wymagają par przebiegów z celowo wprowadzoną usterką.
- Znaczenie: **T27** — wiedza o „który staw zawiódł" da się wyczytać z krótkiej historii ruchu (klastry wg stawu), ale zysk w zadaniu jest mały; uszkodzenie spoza rodziny treningowej (tarcie) częściowo pokryte.

#### V4. „Self-Adaptive VLA for Robust Robot Deployment", 2026 (IX), arXiv:2609.30092 — [PEŁNY]
- URL: https://arxiv.org/abs/2609.30092
- Post-training: zbiera się przebiegi polityki pod **celowo wstrzykniętymi przesunięciami sprzętu** (actuation bias, joint encoder offset), pokazy eksperckie przelicza się na „wstępnie skompensowane"; lekki enkoder kontekstu (obraz + propriocepcja + akcje z nieudanych prób) → token kontekstu → AdaLN w blokach DiT. Tokeny z kilku prób można sumować.
- Liczby: cztery zadania precyzyjne (Piper/Piper-X 6-DoF, Marvin 7-DoF + ręka Wuji 20-DoF): pod przesunięciem sprzętu polityka bazowa spada z ~100% do ~0%; Self-Adaptive VLA odzyskuje **46–49% wyniku po jednej próbie** i **80–84% po złożeniu do 6 prób**, bez kosztu obliczeń przy inferencji. Ablacja: propriocepcja w kontekście kluczowa szczególnie dla actuation bias. Token kontekstu żyje w przestrzeni, której główne osie to stopnie swobody przesunięcia.
- Koszt z góry: zbieranie przebiegów pod wstrzykniętymi przesunięciami + ponowny post-training z kontekstem (godzin nie wyciągnąłem).
- Ograniczenia (autorzy): „primarily limited to deployment-time shifts that can be modeled directly within the robot's configuration space (e.g., joint encoder offsets and actuation bias)"; błędy kalibracji kamery — future work.
- Znaczenie: **T27/T28 wprost** — liczba prawdziwych prób do odzysku (1 → ~47%, 6 → ~82%) zmierzona dla VLA; ale tylko dla rodziny uszkodzeń przewidzianej w post-treningu.

#### V5. „Right Goal, Wrong Body: Re-grounding Frozen VLAs under Actuation Shift" (ReGround), 2026 (XI), arXiv:2611.20244 — [PEŁNY-fragm.]
- URL: https://arxiv.org/abs/2611.20244
- Metoda czysto inferencyjna: zamrożony VLA; model ciała treningowego czyta „zamierzony ruch" z chunku akcji; model ciała wdrożonego uczony z **bezzadaniowego motor babbling** (proces Ornsteina–Uhlenbecka w pudełku roboczym) + identyfikacja opóźnienia i liniowej mapy akcji; MPC z obszarem zaufania śledzi zamierzoną trajektorię; monitor CUSUM włącza poprawkę dopiero po wykryciu zmiany („ReGround is the identity on an unshifted body"). „needs no rewards, demonstrations, or retraining".
- Liczby: π0.5, osiem zadań LIBERO, pięć ustawień zmiany (obrót układu akcji, wzmocnienia regulatora, opóźnienie): **0,90–0,98 sukcesu**, w tym **0,16 → 0,90 przy opóźnieniu 400 ms**; mniej niebezpiecznych epizodów niż kalibracja liniowa (dla obu VLA).
- Ograniczenia: tylko symulacja w wyciągniętym fragmencie; ile kroków babblingu — nie wyciągnąłem (**luka**); zmiany modelowane jako globalne (opóźnienie, mapa liniowa, model forward), bez lokalnych uszkodzeń stawów.
- Znaczenie: **najbliższy odpowiednik T27 w świecie VLA** — model ciała z eksploracji bez zadania + zachowanie celu polityki („right goal, wrong body") = oddzielenie wiedzy o ciele od wiedzy o zadaniu.

#### V6. „CAPABLE: Capability-Aware Policy Adaptation via Behavioral Latent Encoding", 2026 (X), arXiv:2610.11971 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2610.11971
- Zamrożony VLA + rezydualna polityka RL warunkowana samonadzorowaną „zdolnością" każdego stawu (ile komendy staw realnie wykonuje i jak to wpływa na końcówkę), wnioskowaną online z historii komenda–odpowiedź i kinematyki (Jacobian), bez etykiet usterki i identyfikatora stawu.
- Liczby: 28 zadań LIBERO; na **aktuatorze wyłączonym z treningu usterek** sukces **24,8% → 59,3%**, +17,4 pp nad bazą z globalną historią o tej samej liczbie parametrów; leave-one-actuator-out na 6 stawach; transfer do niewidzianych rodzin usterek „characterized" (bez liczb w abstrakcie); odzysk na fizycznej Franka Panda.
- Ograniczenia: wymaga treningu rezydualnego RL na rodzinach usterek (koszt nieznany z abstraktu); wynik po adaptacji wciąż < 60%.
- Znaczenie: **T27/T30** — reprezentacja „względna do ciała" (zdolność stawu × Jacobian) przenosi się na staw niewidziany w treningu; to argument, że *forma* wiedzy o ciele decyduje o transferze między uszkodzeniami.

#### V7. „Health-Conditioned Vision-Language-Action Models for Malfunction-Aware Robot Control", 2026 (V), arXiv:2605.16056, warsztat ICRA 2026 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2605.16056
- Wektor „zdrowia" stawów (zakres kątów i zdolność momentu; 0 = zablokowany) podawany przez Health Projector do VLA-Adapter; trening na **128 teleoperowanych epizodach** z uszkodzonym robotem w LIBERO-Spatial. Model domyślny (VLA-Adapter Libero-Spatial-Pro) nie radzi sobie z uszkodzonymi stawami; model z wektorem zdrowia — tak (liczb w abstrakcie brak).
- Ograniczenia: wektor zdrowia jest **podany z zewnątrz** (uprzywilejowana informacja), nie wnioskowany; tylko symulacja; praca warsztatowa.
- Znaczenie: **T27** — jawny „schemat ciała" jako wejście działa, ale ktoś musi go zmierzyć; pytanie T27 przenosi się na to, ile prób kosztuje *oszacowanie* takiego wektora.

### C. Droga treningu: SFT vs RL vs korekty (T29)

#### V8. „SimpleVLA-RL: Scaling VLA Training via Reinforcement Learning", 2025 (IX), arXiv:2509.09674, ICLR 2026 [SNIPPET dla venue] — [PEŁNY]
- URL: https://arxiv.org/abs/2509.09674
- OpenVLA-OFT, SFT → RL (GRPO-podobny, binarna nagroda, veRL). LIBERO: SFT na 500 pokazach na zestaw, RL na 500 scenach symulacji; średnio **91% → 99%**, LIBERO-Long **86,5% → 98,5%**. RoboTwin 1.0: 39,8% → 70,4%; RoboTwin 2.0 (12 zadań dwuramiennych, SFT na 1000 pokazach/zadanie): **38,3% → 68,8%**.
- **Jeden pokaz na zadanie:** LIBERO-Long **17,1% (SFT) → 91,7% (RL)**.
- **T29 wprost (Fig. 5):** 9 zadań zestawu treningowych, 1 zadanie odłożone; „During training, both SFT and RL achieve over 90% success rates on training tasks. However, their performance on unseen tasks diverges significantly." SFT: na LIBERO-Goal trzy niewidziane zadania **spadają do 0% od początku treningu**; na Spatial SFT −10 pp na niewidzianym zadaniu 1 i 0% na pozostałych; RL: Spatial niewidziane zadanie 1 **43,3% → 71,8%**, +7,1 i +13,3 pp na pozostałych; Object +36,5 pp i +16,4 pp; Goal +5–15 pp.
- **Próg kompetencji:** przy 0 trajektorii SFT model ma 0% i „RL is unable to improve performance, which remains at 0%" — „a minimal level of task competence is essential for effective RL".
- Zjawisko „pushcut": polityka po RL odkrywa ruchy nieobecne w pokazach (np. pchanie zamiast chwytania).
- Ograniczenia: wymaga symulatora z binarną nagrodą i setek scen; „niewidziane zadania" są w obrębie tej samej sceny/zestawu LIBERO (bliski transfer); real-world tylko po sim-to-real na kilku zadaniach (np. Stack Bowls 32% → 70%); jedno porównanie SFT vs RL na zadanie, bez przedziałów ufności w wyciągniętych fragmentach.
- Znaczenie: **najczystszy dowód T29 dla VLA** — ta sama (>90%) skuteczność treningowa, różne przeniesienie. Ale także **ograniczenie T28**: RL nie startuje od zera wiedzy o zadaniu (próg kompetencji).

#### V9. „Interactive Post-Training for Vision-Language-Action Models" (RIPT-VLA), 2025 (V), arXiv:2505.17016 — [PEŁNY]
- URL: https://arxiv.org/abs/2505.17016
- Trzeci etap po pretreningu i SFT: RL z rzadką binarną nagrodą, bez krytyka (leave-one-out PPO z dynamicznym próbkowaniem; odrzuca grupy z zerową przewagą).
- Liczby: QueST +10,9 pp średnio na 4 zestawach LIBERO (abstrakt mówi „+21,2%"); OpenVLA-OFT 96,7% → **97,5%** (błąd 3,3% → 2,5%); LIBERO-90 94,3%, MetaWorld45 92,2%. **Jeden pokaz:** SFT **~4% → 97% w 15 iteracjach RL**; autorzy twierdzą transfer między zadaniami i scenariuszami (sekcje 5.4–5.5; liczb nie wyciągnąłem).
- Koszt z góry: model wstępnie wytrenowany (QueST na LIBERO-90 / OpenVLA-OFT) + SFT; „typically D_sft contains around 50 high-quality human demonstrations per task".
- Ograniczenia: wszystko w symulacji; RL wymaga niezerowego sukcesu startowego (ten sam próg co V8); liczba rolloutów na iterację nie wyciągnięta.
- Znaczenie: **T28** — „1 pokaz" jest prawdziwy tylko dla zadań leżących blisko pretreningu (LIBERO-90 → LIBERO); liczba prób RL (rolloutów) nie jest zerowa i nie jest zgłaszana w nagłówku.

#### V10. „π*0.6: a VLA That Learns From Experience" (RECAP), Physical Intelligence, 2025 (XI), arXiv:2511.14759, RSS 2026 (roboticsproceedings rss22/p087) — [PEŁNY]
- URL: https://arxiv.org/abs/2511.14759 ; https://www.roboticsproceedings.org/rss22/p087.html
- RECAP = offline RL z warunkowaniem na binarną przewagę (advantage conditioning), funkcja wartości (VLM 670M z Gemma 3), dane: pokazy + autonomiczne przebiegi + interwencje człowieka (human-gated DAgger). Pretrening π*0.6 offline RL na danych wielozadaniowych i wielorobotowych, potem pętla: SFT → zbieranie → trening wartości → trening polityki.
- Liczby: przepustowość (udane zadania/godz.) **ponad 2×** na różnorodnym praniu i espresso; odsetek porażek spada **~2×**; po dwóch iteracjach pranie +50% przepustowości; sukces >90% na wszystkich zadaniach poza różnorodnym praniem; składanie pudeł ~90% w limicie 600 s. Zadania 5–15 min.
- Ograniczenia: **brak pomiaru transferu OOD** (nowe zadania, nowe ciało, zmiana dynamiki) — ewaluacja w obrębie trenowanego zadania; ilości danych z doświadczenia różne dla zadań; koszt ludzki (interwencje, etykiety sukcesu) nie podsumowany jedną liczbą w wyciągniętym tekście.
- Znaczenie: **T29** — RL z doświadczenia poprawia niezawodność i szybkość w zadaniu, ale nie mówi nic o przenoszeniu; to nie jest dowód „RL przenosi lepiej", tylko „RL usuwa własne błędy". **T28** — „praktyka" to iteracje po setkach epizodów, nie kilka prób.

#### V11. „RobustVLA: Robustness-Aware Reinforcement Post-Training for Vision-Language-Action Models", 2025 (XI), arXiv:2511.01331 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2511.01331
- Online RL post-training z dwiema regularyzacjami: Jacobian (wrażliwość na szum obserwacji) i gładkość (perturbacje akcji). Twierdzenie autorów (abstrakt + snippet): standardowe RL post-training „mainly emphasize reward maximization and overlook robustness" i przeucza się do dynamiki środowiska treningowego.
- Ograniczenia: liczb w abstrakcie brak; „action perturbations" to szum akcji, nie zmiana ciała. RoboStress (2609.37334) raportuje, że RobustVLA jako baseline wypada gorzej niż adaptacja online (zob. wcześniejsza notatka).
- Znaczenie: **T29 (spór)** — samo RL nie gwarantuje odporności na dynamikę; trzeba ją jawnie wymusić.

### D. Uczenie ciągłe i zapominanie

#### V12. „Pretrained Vision-Language-Action Models are Surprisingly Resistant to Forgetting in Continual Learning", 2026 (III), arXiv:2603.03818 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2603.03818
- Pretrenowane VLA zapominają **znacznie mniej** niż małe polityki BC trenowane od zera; prosty Experience Replay czasem daje **zero zapominania przy małym buforze**; „seemingly forgotten" umiejętności wracają po krótkim fine-tuningu (wiedza zostaje mimo spadku wyniku).
- Znaczenie: **T28/T29** — spadek wyniku ≠ utrata wiedzy; liczba prób do odzysku umiejętności jest mała, bo „to, czego robot nie wie", jest małe (wiedza ukryta zostaje).

#### V13. „Simple Recipe Works: Vision-Language-Action Models are Natural Continual Learners with Reinforcement Learning", 2026 (III), arXiv:2603.11653, RLC 2026 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2603.11653
- Sekwencyjny fine-tuning z LoRA + on-policy RL na dużym pretrenowanym VLA: „little to no forgetting", zachowane zero-shot generalization, często lepiej niż wyrafinowane metody CRL. Odporność wynika z synergii trzech czynników (duży pretrenowany model, PEFT, on-policy RL); usunięcie któregokolwiek zwiększa zapominanie [SNIPPET].
- Znaczenie: **T29** — droga (on-policy RL vs SFT) zmienia też zapominanie, nie tylko transfer.

#### V14. „Can Vision-Language-Action Models Learn from Real-World Data Continually without Forgetting?", 2026 (V), arXiv:2605.26820 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2605.26820
- Prawdziwy benchmark: 10 sekwencyjnych zadań (jedno- i dwuramienne). **Naiwny sekwencyjny fine-tuning → silne katastrofalne zapominanie**; dobrze skonfigurowany ER łagodzi je i bije wspólny trening wielozadaniowy przy równym budżecie obliczeń; liczą się częstotliwość replay, rozmiar bufora i **normalizacja akcji** [SNIPPET].
- Znaczenie: **sprzeczność z V12–V13** (zob. sekcja „Niespójności"): w realu, z danymi heterogenicznymi (SFT), zapominanie jest silne; w symulacji / z RL — słabe.

### E. Nowe zadanie: przepisy fine-tuningu, PEFT, uczenie w kontekście

#### V15. Kim, Finn, Liang 2025 — „Fine-Tuning Vision-Language-Action Models: Optimizing Speed and Success" (OpenVLA-OFT), arXiv:2502.19645, RSS 2025 [PAMIĘĆ — NIEZWERYFIKOWANE dla venue] — [PEŁNY]
- URL: https://arxiv.org/abs/2502.19645
- Przepis OFT: dekodowanie równoległe + action chunking + ciągłe akcje + regresja L1 (+FiLM w wariancie „OFT+"). Bazą jest OpenVLA 7B (1 mln epizodów OXE). Fine-tuning przez LoRA „due to our relatively small training datasets (500 demonstrations versus 1M demonstrations for pretraining)".
- Liczby: LIBERO średnio **76,5% (OpenVLA FT) → 97,1%**, π0 = 94,2%; przepustowość akcji **26×–43×**. Koszt: **50–150 tys. kroków (nie-dyfuzyjne), 100–250 tys. (dyfuzyjne), batch 64–128 na 8× A100/H100**; LIBERO = 500 pokazów na 10 zadań (filtrowane z nieudanych i zerowych akcji). ALOHA (real, 25 Hz): OFT+ lepszy od π0 i RDT-1B (domyślne przepisy) oraz DP/ACT od zera o **do 15 pp**. Usunięcie pretrenowanych reprezentacji OpenVLA: **−5,2 pp** na LIBERO (czyli pretrening daje mało na LIBERO).
- PEFT: „both LoRA and full fine-tuning of autoregressive VLAs often yield unsatisfactory performance in bimanual manipulation tasks"; wcześniejsza analiza LoRA (OpenVLA) dotyczyła tylko jednoramiennych robotów **<10 Hz** — granica stosowalności LoRA to wysoka częstotliwość i dwa ramiona, a problem leżał w dekodowaniu, nie w samym LoRA.
- Ograniczenia: tylko imitacja offline; liczby pokazów dla ALOHA nie wyciągnąłem (**luka**; [PAMIĘĆ — NIEZWERYFIKOWANE]: rzędu 20–300 pokazów na zadanie).
- Znaczenie: **T28/T29** — wybór przepisu (dekodowanie, reprezentacja akcji) zmienia wynik o ~20 pp przy tych samych danych; „ile prób trzeba" zależy od przepisu tak samo jak od wiedzy.

#### V16. Sridhar, Dutta, Jayaraman, Lee 2025 — „RICL: Adding In-Context Adaptability to Pre-Trained Vision-Language-Action Models", CoRL 2025 (PMLR v305), arXiv:2508.02062 — [PEŁNY]
- URL: https://arxiv.org/abs/2508.02062 ; https://proceedings.mlr.press/v305/sridhar25a.html
- „VLAs pre-trained with imitation learning objectives do not naturally acquire ICL abilities". Post-trening π0-FAST-DROID na **400 pokazach „priming"** (20 zadań pick-and-place × 20 pokazów, Franka DROID), potem nowe zadanie = 10–20 pokazów w buforze wyszukiwania (RAG + ICL), **bez aktualizacji wag**.
- Liczby (10 rolloutów na zadanie, nowe obiekty/ruchy/sceny): π0-FAST-DROID pełny sukces **2,5%** (checkpointy do 21,25%) → RICL **31,25%** (do 83,75%). π0-FAST-DROID **fine-tunowany** na tych samych 20 pokazach: **31,67%** — czyli ICL ≈ fine-tuning; RICL + fine-tuning: **61,67%**. Z losowymi pokazami w buforze: 80% na 3 znanych zadaniach (bez utraty zdolności).
- Ograniczenia: 10 rolloutów na zadanie (duży błąd statystyczny), jedno ciało (Franka DROID), nowe zadania pick-and-place-podobne; follow-up [V17] pokazuje, że losowe wyszukiwanie też daje niezerowy wynik.
- Znaczenie: **T28** — „bez aktualizacji wag" nadal znaczy 10–20 pokazów na zadanie + 400 pokazów kosztu z góry; zysk ICL ≈ zysk z fine-tuningu na tych samych danych.

#### V17. „When Does Retrieval Help? A Study of In-Context Adaptation in Vision-Language-Action Models", 2026 (X), arXiv:2610.05492, warsztat NeurIPS 2026 PTA — [ABSTRAKT]
- URL: https://arxiv.org/abs/2610.05492
- W ramach RICL: cztery metody wyszukiwania (obraz, obraz + stan, cechy VLA, losowe). „no retrieval method consistently dominates", **„random retrieval achieves a non-trivial success rate"**; metryki jakości wyszukiwania nie przewidują sukcesu; pokazy z pokrewnych zadań niosą przenośną informację.
- Znaczenie: **spór o mechanizm ICL w VLA** — część zysku może pochodzić z „primingu" (zmiany wag w post-treningu), a nie z treści kontekstu.

#### V18. „Exploring the Limits of Vision-Language-Action Manipulations in Cross-task Generalization" (AGNOSTOS, X-ICM), 2025 (V), arXiv:2505.15660 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2505.15660
- Benchmark 23 niewidzianych zadań (dwa poziomy trudności): obecne VLA „struggle to generalize effectively to these unseen tasks" mimo różnorodnego treningu; X-ICM (LLM + pokazy z widzianych zadań, wybór pokazów wg podobieństwa dynamiki) poprawia zero-shot.
- Znaczenie: **T28** — dla naprawdę nowych zadań (nie tylko nowych obiektów) VLA bez danych zadaniowych zawodzą; zgodne z wnioskiem „meta-RL łamie się na naprawdę nowych zadaniach".

#### V19. „On-the-Fly VLA Adaptation via Test-Time Reinforcement Learning" (TT-VLA), 2026 (I), arXiv:2601.06748 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2601.06748
- RL w czasie testu z gęstą nagrodą z postępu zadania; zachowuje priory SFT/RL; „enhances overall adaptability, stability, and task success in dynamic, previously unseen scenarios" (bez liczb w abstrakcie).
- Znaczenie: kandydat na „adaptację w kilku próbach bez fazy treningu" — ale bez liczb, a nagroda postępu wymaga zewnętrznego estymatora.

### F. Nowe ciało, przestrzeń akcji, reprezentacja przestrzeni (T30)

#### V20. „Rethinking Visual-Language-Action Model Scaling: Alignment, Mixture, and Regularization", 2026 (II), arXiv:2602.09722 — [PEŁNY]
- URL: https://arxiv.org/abs/2602.09722
- Kontrolowane ablacje (VLM + flow matching, Mixture-of-Transformers) na dużym heterogenicznym korpusie (OXE, AgiBot, SO-100, humanoidy, symulacja); prawdziwe roboty oceniane protokołem **Grouped Blind Ensemble** (operator nie wie, który model testuje; ocena oddzielona od wykonania).
- Przestrzeń akcji: cztery parametryzacje — World-Relative, World-Delta (krok-do-kroku), EEF-Relative (względem pozy końcówki na początku chunku), EEF-Delta. **Od zera na LIBERO lepsze są akcje w układzie świata** („fixed camera extrinsics and bounded workspace make absolute positions easy to exploit"); **po pretreningu heterogenicznym układ świata daje transfer ujemny (−0,9; −0,5 pp), układ EEF dodatni (+2,6; +2,4 pp)**; EEF-Relative najlepszy: **75,1% (LIBERO 5-shot, czyli 5 pokazów na zadanie), +8,2 pp**; na RoboCasa (50 pokazów/zadanie) EEF-Relative skaluje się najpewniej: **45,1% → 50,0%**.
- Mieszanie danych: „naively pooling heterogeneous robot datasets often induces negative transfer rather than gains". Regularyzacja: sensory dropout i wieloetapowy fine-tuning „do not consistently improve performance at scale".
- Ograniczenia: zyski kilkupunktowe; LIBERO nasycony; konkretne liczby transferu ujemnego z mieszania nie wyciągnięte.
- Znaczenie: **T30 dla VLA wprost** — reprezentacja względna do chwytaka wygrywa *dopiero przy transferze między ciałami/zbiorami*; przy jednym ciele i stałej kamerze bezwzględna jest lepsza (skrót). **T29** — ten sam zbiór, inny interfejs akcji → znak transferu z pretreningu się odwraca.

#### V21. „EquiVLA: A General Framework for Rotationally Equivariant Vision-Language-Action Models", 2026 (VI), arXiv:2606.19784 — [PEŁNY]
- URL: https://arxiv.org/abs/2606.19784
- Równoważność SO(2) w całym potoku VLA (GR00T N1.5): frame averaging na poziomie tokenów ViT (bez zmiany wag VLM) + w pełni równoważna głowica flow-matching DiT; akcje absolutne transformują się jak wektory, względne — jako niezmiennicze skalary + składnik częstotliwości 2.
- Liczby: LIBERO **92,6% vs 78,1%** (baza, sterowanie względne); CALVIN ABC→D średnia długość sekwencji **4,03 vs 3,45**; 5 zadań na Mobile ALOHA **54% → 72%**.
- Ograniczenia: tylko obroty płaskie (SO(2), dyskretne C_u), błąd dyskretyzacji dla obrotów spoza siatki; nie dotyczy skali ani translacji 3D; brak pomiaru „ile pokazów mniej" w wyciągniętych fragmentach.
- Znaczenie: **T30** — „obrót za darmo" da się wbudować w VLA i daje +14,5 pp na LIBERO; ale za darmo tylko dla grupy, którą się wbudowało.

#### V22. „BridgeVLA: Input-Output Alignment for Efficient 3D Manipulation Learning with Vision-Language Models", NeurIPS 2025, arXiv:2506.07961 — [PEŁNY]
- URL: https://arxiv.org/abs/2506.07961
- Chmura punktów z kalibrowanych kamer RGB-D → trzy rzuty ortograficzne 2D → VLM przewiduje mapy ciepła (pozycja końcówki w następnej klatce kluczowej); rotacja/chwytak z MLP. Pretrening VLM na przewidywaniu map ciepła (detekcja).
- Liczby: COLOSSEUM (uogólnienie) **56,7% → 64,0%**; real: **96,8% na 10+ zadaniach z 3 trajektoriami na zadanie**, „while other VLA methods such as π0 fail completely" (abstrakt podaje **95,4%** — niespójność wewnątrz pracy). Ustawienia uogólnienia real: Distractor, Lighting, Background, **Height**, Combination, Category; bez pretreningu na mapach ciepła BridgeVLA nie bije RVT-2 w ustawieniach językowych.
- Koszt z góry / ograniczenia: wymaga kalibrowanych kamer RGB-D i klatek kluczowych (motion planner między nimi), więc „3 pokazy" dotyczą polityki klatek kluczowych, a nie ciągłego sterowania; nie testuje nowego ciała ani dynamiki.
- Znaczenie: **T30** — wyrównanie wejścia i wyjścia w tej samej przestrzeni obrazu/3D daje rząd wielkości mniej pokazów niż VLA 2D (π0 przy 3 pokazach = 0%).

#### V23. SpatialVLA, 2025 (I), arXiv:2501.15830 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2501.15830
- Ego3D Position Encoding (3D w obserwacjach, układ egocentryczny kamery) + Adaptive Action Grids (dyskretyzacja ruchu przestrzennego dopasowana do rozkładu akcji); pretrening na **1,1 mln prawdziwych epizodów**; zero-shot na wielu zadaniach; nowe ustawienia (sim i real) przez ponowną dyskretyzację siatek akcji („spatial embedding adaptation").
- Ograniczenia: liczb w abstrakcie brak; ciało nowe tylko przez fine-tuning.
- Znaczenie: **T30** — egocentryczne 3D + przenośne „słownictwo ruchu" jako przepis na nowe stanowiska, ale koszt z góry = 1,1 mln epizodów.

#### V24. „One View, One Action" (OVOA-VLA), 2026 (XI), arXiv:2611.26161 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2611.26161
- VLA wielokamerowe uczą się zwykle akcji tylko w układzie bazy robota i muszą niejawnie wiązać każdy widok z tym układem; OVOA uczy akcji **w układzie każdej kamery** (ekspert bazowy + eksperci widokowi, spójność grafów). Cel: uogólnienie przy zmianie punktu widzenia kamery i stanu początkowego robota; wyniki tylko w symulacji (liczb w abstrakcie nie wyciągnąłem).
- Znaczenie: **T30** — kolejny głos, że „gdzie" zapisane względem obserwatora/efektora przenosi się lepiej niż w układzie bazy.

#### V25. „Toward Embodiment Equivariant Vision-Language-Action Policy", 2025 (IX), arXiv:2509.14630 — [ABSTRAKT]; GEAR-VLA, 2026 (VI), arXiv:2606.08530 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2509.14630 ; https://arxiv.org/abs/2606.08530
- 2509.14630: „configuration generalization problem, which requires costly adaptation"; polityka równoważna względem transformacji konfiguracji ciała (dekoder akcji wymuszający równoważność + sieć geometryczna) → lepszy pretrening i wydajny fine-tuning na nowych ciałach (bez liczb w abstrakcie). Według snippetu wyszukiwarki: przewidywanie absolutnych póz końcówki w układzie bazy ogranicza uogólnienie zero-shot między konwencjami współrzędnych robotów.
- GEAR-VLA: „embodiment canonicalization, where embodiment-aware states and embodiment-invariant actions confine robot differences to the low-level interface"; akcje jako transformacje względem bieżącej pozy końcówki (nie krok-do-kroku) [SNIPPET].
- Znaczenie: **T27/T30** — trend 2026: ciało „zamknąć" w interfejsie niskiego poziomu, a w polityce trzymać akcje niezmiennicze względem ciała.

#### V26. „Think Proprioceptively: State-Grounded Visual Token Selection for VLA Policies" (ThinkProprio), 2026 (II), arXiv:2602.06575 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2602.06575
- **„proprioception added as a passive conditioning signal leaves performance essentially unchanged"**; wartość pojawia się dopiero, gdy stan w postaci tokenów słownika VLM razem z instrukcją wybiera łaty obrazu (zostaje ~12% tokenów wizualnych).
- Znaczenie: **„czy VLA zna swoje ciało?"** — w typowych VLA propriocepcja jest prawie nieużywana; to zgodne z wcześniejszą pracą „Do You Need Proprioceptive States in Visuomotor Policies?" (zob. `przestrzen_bez_wspolrzednych.md`, P11) i z obserwacją LIBERO-RIG, że NORA i MolmoAct w ogóle nie podają stanu.

### G. Koszt z góry modeli bazowych i PEFT (krótkie karty)

#### V27. Octo (Octo Model Team), 2024, arXiv:2405.12213, RSS 2024 [PAMIĘĆ — NIEZWERYFIKOWANE dla venue] — [PEŁNY-fragm.]
- URL: https://arxiv.org/abs/2405.12213
- Pretrening: **800 tys. trajektorii OXE**; wariant ViT-B: **300 tys. kroków, batch 2048, TPU v4-128, 14 h**. Fine-tuning na 9 platformach z nowymi obserwacjami i przestrzeniami akcji: **~100 pokazów w domenie, < 5 h na jednym A5000 (24 GB)**, te same hiperparametry dla wszystkich ustawień.
- Znaczenie: **T28** — „nowe ciało/czujnik w kilka godzin" = ~100 pokazów, nie kilka prób.

#### V28. GR00T N1 (NVIDIA), 2025 (III), arXiv:2503.14734 — [PEŁNY-fragm.]
- URL: https://arxiv.org/abs/2503.14734
- Architektura dwusystemowa (VLM „System 2" + DiT „System 1"), głowice/enkodery specyficzne dla ciała; dane: prawdziwe trajektorie + wideo ludzi + dane syntetyczne. **GR00T-N1-2B: ~50 000 godzin H100 na pretrening**; generowanie ~827 h wideo syntetycznego: **~105 tys. godzin L40** (3600 GPU, ~1,5 dnia). Post-trening: **30, 100 i 300 pokazów na zadanie** (RoboCasa 24 zadania, DexMG 9, GR-1 24); reżim niskich danych = 10% zbioru.
- Znaczenie: koszt z góry rzędu 10^5 GPU-h jest ukryty za „30 pokazami".

#### V29. SmolVLA (Hugging Face), 2025 (VI), arXiv:2506.01844 — [PEŁNY-fragm.]
- URL: https://arxiv.org/abs/2506.01844
- ~0,45 mld parametrów [PAMIĘĆ — NIEZWERYFIKOWANE], trenowany na **< 30 tys. epizodów** z publicznych zbiorów społeczności (tanie ramiona, m.in. SO-100), „designed to be trained on a single GPU"; wynik porównywalny z VLA 10× większymi (wg autorów); asynchroniczna inferencja.
- Znaczenie: najbliższy projektowi (tanie ramiona) punkt odniesienia kosztu z góry; liczby pokazów na nowe zadanie nie wyciągnąłem (**luka**).

#### V30. CrossFormer, 2024 (VIII), arXiv:2408.11812 — [ABSTRAKT]; X-VLA, 2025 (X), arXiv:2510.10274 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2408.11812 ; https://arxiv.org/abs/2510.10274
- CrossFormer: 900 tys. trajektorii, 20 ciał (ramiona, roboty kołowe, quadkoptery, czworonogi), bez ręcznego wyrównania przestrzeni obserwacji/akcji; „matches the performance of specialist policies" (czyli brak wyraźnego transferu dodatniego — zgodnie z wcześniejszą notatką). X-VLA: osobne uczone „soft prompts" na źródło danych (ciało), 0,9 mld parametrów, SOTA na 6 symulacjach i 3 robotach; deklaruje „quick adaptation across embodiments" (bez liczb w abstrakcie). Z LIBERO-RIG (wcześniejsza notatka): X-VLA z absolutnymi pozami jest prawie niewrażliwy na błąd wzmocnienia/kalibracji.
- Znaczenie: ciało jako *osobny wektor kontekstu* (soft prompt) to architektoniczny odpowiednik „modelu siebie", ale uczony tylko dla ciał z danych.

#### V31. „Adaptive Capacity Allocation for Vision Language Action Fine-tuning" (LoRA-SP), 2026 (III), arXiv:2603.07404, ICRA 2026 — [ABSTRAKT]
- URL: https://arxiv.org/abs/2603.07404
- „robotics transfer exhibits a higher and task-varying intrinsic rank than language fine-tuning": LLM wystarcza r ∈ {4, 8}, VLA wymaga **r ≈ 128 lub prawie pełnego rzędu**, gorzej w wielozadaniowym. Wg snippetu: przy przeniesieniu π0 (3,5B) na **niewidziane ramię AgileX PiPER** potrzebny rząd do 128, by dorównać pełnemu fine-tuningowi; widziane ramię (Franka) — mniejszy rząd.
- Znaczenie: **T28 w wersji „ile parametrów trzeba zmienić"** — nowe ciało = więcej „niewiedzy" niż nowe zadanie językowe; rząd adaptera jako miara tego, czego model nie wie.

#### V32. Dalsze głosy o PEFT i transferze między ciałami — [SNIPPET]
- „How Do VLAs Effectively Inherit from VLMs?" arXiv:2511.06619: dostrajanie samej głowicy akcji nie dopasowuje się dobrze nawet w dystrybucji. — https://arxiv.org/abs/2511.06619
- „On the Efficiency of LoRA Fine-Tuning for VLA Models in Industrial Robotic Manipulation" arXiv:2607.10172: brak istotnego statystycznie spadku z LoRA; zamrożony VLM + strojenie tylko eksperta akcji — istotnie gorzej. — https://arxiv.org/abs/2607.10172
- „Rethinking VLM Representation for VLA Initialization" arXiv:2605.25802: LoRA daje lepszą inicjalizację VLA niż pełny fine-tuning (pełny nadpisuje użyteczne reprezentacje VLM). — https://arxiv.org/abs/2605.25802
- VLAFlow arXiv:2607.01586: pretrening „tylko akcje" z pełnymi parametrami na danych heterogenicznych daje transfer ujemny; LoRA tylko na eksperta akcji zostaje wyraźnie poniżej pełnego FT na LIBERO, LoRA po stronie VLM zamyka większość luki (~100 mln parametrów trenowanych). — https://arxiv.org/abs/2607.01586
- LAP arXiv:2602.10556: „cross-embodiment transfer cannot be achieved by action space unification alone"; proponuje akcje jako język naturalny. — https://arxiv.org/abs/2602.10556
- „How Many Demonstrations…" nie jest jedyny: PrimitiveVLA arXiv:2605.28634 podaje (snippet) fine-tuning OpenVLA-OFT ~100 h na 8× L40S i π0.5 ~20 h na 8× A100 (inny sprzęt — nieporównywalne). — https://arxiv.org/abs/2605.28634

### H. Źródła z wcześniejszych notatek, na które się powołuję (nie czytane ponownie)
- **PEA** arXiv:2611.28308 — sonda 30 kroków (jedna oś naraz) + identyfikacja LS wzmocnienia, opóźnienia, dryfu + kompensacja; zamrożone VLA: 42,8% → 76,3% (typy widziane), 61,0% → 89,7% (nowa dynamika); real PiPER + π0.5 + ładunek 200 g: 4/10 → 8/10 (p = 0,17). DR „even underperforms the released model" na niewidzianych zmianach.
- **LIBERO-RIG** arXiv:2610.18843 — 11 osi stanowiska, 9 modeli: 0,932 → 0,767 → 0,509; częstotliwość sterowania ¼ kosztuje 0,78; opóźnienie 400 ms: OpenVLA-OFT 97% → 1%; X-VLA (absolutne pozy) 0,968 przy błędzie wzmocnienia vs delta — błędy się kumulują; trening na perturbacjach wizualnych nie pomaga na ukryte usterki (≤0,02).
- **RoboStress** arXiv:2609.37334 — tarcie, luz, podatność, dryf termiczny; adaptacja online z residuum komenda–wykonanie: >30 pp na dwóch ramionach Piper o różnej historii zużycia; DR w przestrzeni akcji i RobustVLA gorsze.
- **Liu i in. 2025 (RL4VLA)** arXiv:2505.19789 — SFT plateau ~16 tys. trajektorii; PPO ≈ SFT w dystrybucji, +42,6% na nowych obiektach/stołach (względnie czy pp — niejasne); zysk w „Execution" i „Semantics", równo w „Vision".
- **π0** arXiv:2410.24164 — ~10 000 h pokazów z 7 konfiguracji + OXE; nowa umiejętność: 5 h (proste) do 100+ h danych (trudne).
- **arXiv:2410.12124** — reprezentacja względna vs bezwzględna na prawdziwym robocie: 0% vs 83,1% na nowych pozycjach.

---

## P1. Adaptacja VLA do nowego zadania: pokazy, GPU-godziny, PEFT, uczenie w kontekście, zapominanie

### Takeaway
„Few-shot" w VLA znaczy dziś 25–100 pokazów na zadanie (albo 1 pokaz + setki–tysiące rolloutów RL w symulatorze), na modelu, który kosztował 10^4–10^5 GPU-godzin i 10^5–10^6 epizodów z góry; wynik przy pełnych danych ukrywa 2–5-krotne różnice w koszcie adaptacji, a mocniejszy model zero-shot bywa gorszym punktem startu. Uczenie w kontekście bez aktualizacji wag działa (RICL ≈ fine-tuning na tych samych 20 pokazach), ale wymaga post-treningu „priming" i jego mechanizm jest sporny.

### Cited Findings
- 5/6 VLA osiąga 97–99% na LIBERO-Spatial przy pełnym zbiorze, ale 31–94% przy 50 pokazach (na 10 zadań); π0.5 jest 2–5× wydajniejszy w pokazach niż π0; GR00T N1.5 adaptuje się lepiej niż mocniejsze zero-shot N1.6/N1.7; „stronger reported zero-shot performance … still require up to twice the data or compute" — [V1, arXiv:2611.09964](https://arxiv.org/abs/2611.09964)
- OpenVLA-OFT: 500 pokazów na 10 zadań, 50–150 tys. kroków na 8× A100/H100, LIBERO 76,5% → 97,1%; usunięcie pretreningu OpenVLA kosztuje tylko 5,2 pp — [V15, arXiv:2502.19645](https://arxiv.org/abs/2502.19645)
- Octo: ~100 pokazów, < 5 h na jednym A5000; pretrening 800 tys. trajektorii — [V27, arXiv:2405.12213](https://arxiv.org/abs/2405.12213)
- GR00T N1-2B: ~50 000 h H100 pretreningu + ~105 tys. h L40 na generowanie wideo; post-trening 30/100/300 pokazów na zadanie — [V28, arXiv:2503.14734](https://arxiv.org/abs/2503.14734)
- OpenVLA: 64 A100 × 15 dni (≈ 23 tys. A100-h — mój przelicznik), 970 tys. pokazów; adaptacja 10–150 pokazów na zadanie, LoRA 1,4% parametrów [WTÓRNE] — [V2, arXiv:2608.01013](https://arxiv.org/abs/2608.01013)
- SmolVLA: < 30 tys. epizodów społeczności, trening na jednym GPU — [V29, arXiv:2506.01844](https://arxiv.org/abs/2506.01844)
- PEFT: LoRA w VLA wymaga rzędu ~128 (LLM: 4–8), szczególnie dla niewidzianego ramienia — [V31, arXiv:2603.07404](https://arxiv.org/abs/2603.07404); samo strojenie głowicy akcji nie wystarcza — [arXiv:2511.06619](https://arxiv.org/abs/2511.06619), [arXiv:2607.10172](https://arxiv.org/abs/2607.10172) [SNIPPET]; dla dwuręcznych robotów 25–50 Hz zarówno LoRA, jak i pełny FT autoregresyjnych VLA zawodziły (przyczyna: dekodowanie) — [V15](https://arxiv.org/abs/2502.19645)
- ICL bez wag: RICL-π0-FAST-DROID 2,5% → 31,25% pełnego sukcesu na nowych zadaniach z 20 pokazami w buforze; vanilla fine-tuning na tych samych 20 pokazach = 31,67%; RICL + FT = 61,67%; koszt z góry = 400 pokazów priming — [V16, arXiv:2508.02062](https://arxiv.org/abs/2508.02062); losowe wyszukiwanie daje niezerowy wynik, metryki jakości wyszukiwania nie przewidują sukcesu — [V17, arXiv:2610.05492](https://arxiv.org/abs/2610.05492)
- Prawdziwie nowe zadania (AGNOSTOS, 23 zadania): obecne VLA „struggle to generalize" — [V18, arXiv:2505.15660](https://arxiv.org/abs/2505.15660)
- Zapominanie: pretrenowane VLA „remarkably resistant to forgetting", ER z małym buforem czasem daje zero zapominania, „zapomniane" umiejętności wracają po krótkim FT — [V12, arXiv:2603.03818](https://arxiv.org/abs/2603.03818); sekwencyjny FT z LoRA + on-policy RL: „little to no forgetting" — [V13, arXiv:2603.11653](https://arxiv.org/abs/2603.11653); ale w realu (10 zadań, SFT): „naive sequential fine-tuning leads to severe catastrophic forgetting" — [V14, arXiv:2605.26820](https://arxiv.org/abs/2605.26820)

### Inferences
- Dla T28 właściwa jednostka to nie „liczba pokazów", tylko **pokazy + kroki optymalizacji + rolloutów RL + koszt z góry**; V1 jako jedyne mierzy dwie pierwsze osie naraz. Rząd LoRA potrzebny do dorównania pełnemu FT (V31) jest kandydatem na niezależną od zadania miarę „ile model nie wie" — wyższy dla nowego ciała niż dla nowego zadania.
- „Wiedza ukryta mimo spadku wyniku" (V12) jest wprost zgodna z T28: odzysk zapomnianej umiejętności jest tani, bo brakuje mało informacji. Sprzeczność z V14 wskazuje, że to zależy od drogi (RL/LoRA vs SFT na heterogenicznych danych realnych) — czyli od T29.

### Gaps
- Brak jednej tabeli GPU-h fine-tuningu dla π0/π0.5/OFT/GR00T/SmolVLA na tym samym sprzęcie; liczby w różnych walutach (TPU-h, H100-h, A40-h).
- Liczby pokazów dla OFT na ALOHA i dla SmolVLA na nowym zadaniu nie wyciągnięte.
- Nikt nie mierzy „prób do kryterium" (krzywa uczenia na prawdziwym robocie) — tylko sukces przy ustalonym budżecie pokazów.

## P2. Nowe ciało (cross-embodiment), wiedza VLA o własnym ciele, uszkodzenia, zużycie, ładunek, opóźnienie

### Takeaway
Między ciałami przenosi się przede wszystkim percepcja i semantyka; akcje przenoszą się tylko przy wyrównanym, względnym do chwytaka interfejsie, a naiwne mieszanie danych z różnych ciał często szkodzi. Sam VLA prawie nie korzysta z propriocepcji i nie ma jawnego modelu ciała — w pracach 2026 „wiedza o ciele" żyje w dokładanych modułach (sonda/identyfikacja, model z babblingu, enkoder kontekstu, wektor zdrowia, rezydualna polityka), a odzysk po zmianie aktuacji kosztuje od 0 zadaniowych prób (ReGround, PEA: krótka sonda) do 1–6 nieudanych prób (Self-Adaptive VLA), zawsze po zapłaceniu z góry za rodzinę przewidzianych zmian.

### Cited Findings
- EEF-relative „critical for robust cross-embodiment transfer"; „naively pooling heterogeneous robot datasets often induces negative transfer"; od zera na LIBERO lepszy układ świata, po pretreningu układ świata −0,9/−0,5 pp, EEF +2,6/+2,4 pp, EEF-Relative 75,1% (+8,2 pp) przy 5 pokazach na zadanie — [V20, arXiv:2602.09722](https://arxiv.org/abs/2602.09722)
- Nowe ciało (robot linowy) bez pokazów: RL w symulacji ~345 h A40, 34,25% → 53,50% na poleceniach kierunkowych — [V2, arXiv:2608.01013](https://arxiv.org/abs/2608.01013)
- Nowe ciało wymaga wyższego rzędu adaptera niż widziane (PiPER vs Franka) — [V31, arXiv:2603.07404](https://arxiv.org/abs/2603.07404)
- Octo: nowe obserwacje i przestrzenie akcji z ~100 pokazami — [V27](https://arxiv.org/abs/2405.12213); CrossFormer: jedna sieć dla 20 ciał „matches specialist policies" (dorównuje, nie przewyższa) — [V30](https://arxiv.org/abs/2408.11812); soft prompt na ciało (X-VLA) — [V30](https://arxiv.org/abs/2510.10274); kanonikalizacja ciała, akcje niezmiennicze, różnice w interfejsie niskiego poziomu (GEAR-VLA) — [V25](https://arxiv.org/abs/2606.08530); polityka równoważna względem konfiguracji ciała — [V25](https://arxiv.org/abs/2509.14630)
- „Czy VLA zna swoje ciało?": propriocepcja jako pasywny sygnał „leaves performance essentially unchanged" — [V26, arXiv:2602.06575](https://arxiv.org/abs/2602.06575); NORA i MolmoAct nie podają stanu w ogóle (LIBERO-RIG, wcześniejsza notatka); nie znalazłem pracy sondującej (probing) stany ukryte VLA pod kątem parametrów ciała (zapytanie 10 poniżej) — **luka**.
- Usterki stawów: degradacja zależna od stawu; tarcie (wykonalne) też obniża sukces; błąd kumuluje się w pętli tak, że powrót do zdrowego ciała nie odzyskuje zadania; J-PARC 42,3 → 46,8% (OFT), 48,4 → 55,2% (π0.5), uogólnia na niewidziane tarcie — [V3, arXiv:2606.10501](https://arxiv.org/abs/2606.10501)
- CAPABLE: niewidziany aktuator 24,8% → 59,3% (+17,4 pp nad globalną historią o tej samej liczbie parametrów), leave-one-actuator-out na 6 stawach, fizyczna Franka — [V6, arXiv:2610.11971](https://arxiv.org/abs/2610.11971)
- Wektor zdrowia podany z zewnątrz + 128 epizodów teleoperacji z uszkodzonym robotem: model działa tam, gdzie bazowy nie — [V7, arXiv:2605.16056](https://arxiv.org/abs/2605.16056)
- Self-Adaptive VLA: przesunięcie sprzętu (bias aktuacji, offset enkodera) ~100% → ~0%; po **1 próbie 46–49%**, po **6 próbach 80–84%** wyniku bazowego; ograniczone do zmian modelowalnych w przestrzeni konfiguracji — [V4, arXiv:2609.30092](https://arxiv.org/abs/2609.30092)
- ReGround: babbling bez zadania + śledzenie zamierzonego ruchu + CUSUM; π0.5 0,90–0,98 sukcesu w 5 ustawieniach, 0,16 → 0,90 przy 400 ms; „needs no rewards, demonstrations, or retraining" — [V5, arXiv:2611.20244](https://arxiv.org/abs/2611.20244)
- PEA, LIBERO-RIG, RoboStress — liczby w sekcji H (wcześniejsza notatka).

### Inferences
- **T27 w wersji VLA ma już trzy wcielenia, różniące się tym, skąd bierze się „wiedza o ciele":** (1) z eksploracji bez zadania (ReGround: babbling; PEA: sonda osiowa) — zero prób zadaniowych, ale tylko dla zmian, które mieszczą się w założonym modelu (opóźnienie, mapa liniowa, wzmocnienie); (2) z przewidzianej rodziny uszkodzeń w post-treningu (Self-Adaptive VLA, J-PARC, CAPABLE, wektor zdrowia) — 1–6 prób, ale zysk spada dla rodzin spoza treningu (J-PARC: mały; CAPABLE: < 60%); (3) z adaptacji online na residuum (RoboStress) — >30 pp. Nikt nie porównał tych trzech przy równym budżecie prób i równym koszcie z góry, na uszkodzeniu spoza rodziny.
- Kumulacja błędu w pętli (V3) oznacza, że „ile prób" zależy też od tego, **kiedy** wykryto zmianę: po kilku krokach z usterką stan wychodzi poza dystrybucję i odzysk wymaga więcej niż kompensacji. To argument za monitorami zmiany (CUSUM w V5).
- Ślad „schematu ciała" pojawia się w osadzeniach dokładanych enkoderów (klastry wg stawu w V3; osie tokenu kontekstu = stopnie swobody zmiany w V4) — to empiryczne wsparcie T28: reprezentacja „tego, czego nie wiem" ma tyle wymiarów, ile niewiadomych parametrów zmiany.

### Gaps
- Brak prac o **ładunku** dla VLA poza PEA (200 g, 1 zadanie, p = 0,17) — brak krzywej „masa ładunku → próby".
- Brak prac o zużyciu narastającym w trakcie epizodu (PEA i J-PARC wprost to wyłączają).
- Brak sondowania stanów ukrytych samego VLA pod kątem ciała.
- Liczba kroków babblingu w ReGround nie wyciągnięta.

## P3. Droga treningu a przenoszenie przy równym wyniku (SFT vs RL vs korekty)

### Takeaway
Przy równej (>90%) skuteczności na zadaniach treningowych RL po SFT przenosi się na niewidziane zadania i obiekty, a samo SFT potrafi zepchnąć je do 0% (SimpleVLA-RL; Liu 2025) — to najczystsze potwierdzenie T29 po stronie VLA. Ale: (a) przewaga dotyczy semantyki i wykonania (stany początkowe, zakłócenia), nie widzenia; (b) nikt nie zmierzył, czy RL daje odporność na zmianę dynamiki/aktuacji (tarcie, masa, opóźnienie) — RobustVLA twierdzi wręcz, że standardowe RL przeucza się do dynamiki treningowej; (c) RL wymaga progu kompetencji (0 pokazów → 0% zostaje 0%).

### Cited Findings
- „both SFT and RL achieve over 90% success rates on training tasks. However, their performance on unseen tasks diverges significantly"; SFT na LIBERO-Goal: 3 niewidziane zadania → 0% od początku; RL: Spatial 43,3 → 71,8%, Object +36,5 / +16,4 pp, Goal +5–15 pp; 1 pokaz: LIBERO-Long 17,1 → 91,7%; 0 pokazów → RL bez efektu — [V8, arXiv:2509.09674](https://arxiv.org/abs/2509.09674)
- RIPT-VLA: 1 pokaz, 4% → 97% w 15 iteracjach; OFT 96,7 → 97,5% — [V9, arXiv:2505.17016](https://arxiv.org/abs/2505.17016)
- Liu 2025: PPO ≈ SFT w dystrybucji, lepszy na OOD w Execution i Semantics, równo w Vision — (wcześniejsza notatka S35, [arXiv:2505.19789](https://arxiv.org/abs/2505.19789))
- π*0.6 / RECAP: pokazy + autonomiczne przebiegi + interwencje (human-gated DAgger) + offline RL z warunkowaniem przewagą; przepustowość ×2+, porażki ÷2, >90% sukcesu na większości zadań; **brak ewaluacji OOD** — [V10, arXiv:2511.14759](https://arxiv.org/abs/2511.14759)
- RobustVLA: RL post-training „overlook[s] robustness"; regularyzacja Jacobianu (obserwacje) i gładkości (akcje) — [V11, arXiv:2511.01331](https://arxiv.org/abs/2511.01331); wg snippetu wyszukiwarki autorzy zostawiają „dynamic shift and external disturbances" jako future work [SNIPPET].
- LIBERO-RIG: trening na perturbacjach wizualnych nie pomaga na usterki niewidoczne w obrazie (≤0,02); PEA: DR nie usuwa problemu, bo obserwacje nie niosą informacji o aktuacji — (wcześniejsza notatka)
- Zapominanie zależy od drogi: on-policy RL + LoRA → mało zapominania (V13); SFT na realnych heterogenicznych danych → silne (V14).

### Inferences
- **Odpowiedź na pytanie „czy RL czyni VLA odporniejszym na dynamikę, czy tylko na widzenie?":** w przeczytanej literaturze — ani to, ani to wprost. RL poprawia semantykę i wykonanie (Liu 2025, V8), widzenie równo (Liu 2025); zmiany dynamiki niewidoczne w obserwacjach są dla polityki bez historii niewykrywalne (PEA, LIBERO-RIG), więc żadna droga treningu nie pomoże bez kanału informacji o dynamice (historia propriocepcji/akcji, sonda). Hipoteza robocza: RL pomaga na dynamikę tylko wtedy, gdy polityka *widzi* skutki dynamiki (historia), i tylko w zakresie randomizowanym podczas RL.
- Mechanizm T29 w VLA: SFT na wąskich danych „przepisuje" wiedzę z pretreningu (niewidziane zadania → 0%), RL zmienia mało parametrów w kierunkach zgodnych z pretreningiem (zbieżne z V13: synergia pretrening + PEFT + on-policy RL). To pasuje do wcześniejszych wyników Chu 2025 („SFT memorizes, RL generalizes").

### Gaps
- Brak pracy z porównaniem SFT vs RL vs DAgger przy **równym wyniku i równej liczbie prób** na zmianach aktuacji (wzmocnienie, opóźnienie, tarcie, ładunek).
- „Niewidziane zadania" w V8 to zadania z tej samej sceny LIBERO — bliski transfer; brak testu dalekiego.

## P4. Reprezentacja przestrzeni w VLA (T30)

### Takeaway
Dowody 2025–2026 zgodnie wskazują, że akcje wyrażone względem chwytaka (EEF-relative, chunk-relative), akcje w układzie kamery, wejście 3D wyrównane z wyjściem (mapy ciepła) i wbudowana równoważność SO(2) poprawiają transfer na nowe położenia, obroty, kamery i ciała — ale „za darmo" tylko dla tej transformacji, którą wbudowano, a przy jednym ciele i stałej kamerze bezwzględne współrzędne są skrótem, który wygrywa. Przy ukrytych błędach aktuacji (wzmocnienie) układ absolutny jest odporniejszy niż delta — więc żadna reprezentacja nie wygrywa na wszystkich rodzajach zmian.

### Cited Findings
- EEF-Relative najlepszy po pretreningu heterogenicznym; od zera układ świata lepszy — [V20](https://arxiv.org/abs/2602.09722)
- EquiVLA (GR00T N1.5 + SO(2)): LIBERO 92,6% vs 78,1%; CALVIN 4,03 vs 3,45; real 54 → 72% — [V21, arXiv:2606.19784](https://arxiv.org/abs/2606.19784)
- BridgeVLA (3D → rzuty 2D → mapy ciepła): 96,8% (lub 95,4%) z 3 trajektoriami na zadanie, π0 przy 3 trajektoriach „fail completely"; COLOSSEUM 56,7 → 64,0%; ustawienie Height wśród testów — [V22, arXiv:2506.07961](https://arxiv.org/abs/2506.07961)
- SpatialVLA: Ego3D + Adaptive Action Grids, 1,1 mln epizodów — [V23](https://arxiv.org/abs/2501.15830); OVOA: akcje w układzie każdej kamery na zmianę punktu widzenia — [V24](https://arxiv.org/abs/2611.26161)
- Relatywne vs absolutne na realnym robocie: 0% vs 83,1% (arXiv:2410.12124, wcześniejsza notatka); delta-based > absolutne we współczesnych przepisach („Demystifying Action Space Design", arXiv:2602.23408, wcześniejsza notatka P10 + snippet)
- Odwrotny kierunek: X-VLA (absolutne pozy) prawie niewrażliwy na błąd wzmocnienia/kalibracji, delta kumuluje błędy; absolutny płaci na zmianie częstotliwości sterowania (0,557) — LIBERO-RIG (wcześniejsza notatka)
- Snippet: percepcja z kamery na nadgarstku + względne akcje dają niezmienniczość SE(3) bez pełnej architektury równoważnej (praca o diffusion policy, par.nsf.gov/servlets/purl/10652226) [SNIPPET].

### Inferences
- **Udoskonalona T30:** „Reprezentacja względna do chwytaka i celu daje transfer na nowe położenia/rotacje/ciała, a reprezentacja absolutna na błędy aktuacji wzmocnienia; przecięcie zależy od tego, czy zmiana dotyczy *geometrii zadania*, czy *mapy komenda → ruch*." To wynika z zestawienia V20 i LIBERO-RIG, ale żadna praca nie zmierzyła tego krzyżowo w jednym układzie (interfejs w LIBERO-RIG jest splątany z modelem).
- Skala (rozmiar obiektu) jest najsłabiej pokryta: EquiVLA tylko SO(2), BridgeVLA testuje wysokość, nie rozmiar; wcześniejsza notatka (EquiBot SIM(3)) to nie VLA.

### Gaps
- Brak VLA z równoważnością SIM(3)/skali; brak pomiaru „ile pokazów mniej" dla EquiVLA przy niewidzianych kątach.
- Brak kontrolowanej ablacji interfejsu akcji × rodzaju zmiany (geometria vs aktuacja) na tym samym modelu.

## P5. Uczciwy koszt z góry dla każdego „szybkiego" wyniku

### Takeaway
Każdy wynik „kilku prób" w VLA opiera się na trzech warstwach kosztu z góry: (1) VLM pretrenowany na danych internetowych, (2) pretrening robotyczny 10^5–10^6 epizodów i 10^4–10^5 GPU-h, (3) post-trening przygotowujący do szybkiej adaptacji (400 pokazów priming w RICL, przebiegi z wstrzykniętymi usterkami w Self-Adaptive VLA/J-PARC/CAPABLE, 128 epizodów z uszkodzonym robotem w V7, modele ciała z babblingu w ReGround, symulator z nagrodą w V8/V9). Warstwa (3) jest zwykle nieraportowana w GPU-h.

### Cited Findings
- Pretrening: OpenVLA ≈ 23 tys. A100-h (64 × 15 dni; przelicznik mój), 970 tys. pokazów — [V2](https://arxiv.org/abs/2608.01013); GR00T N1-2B ≈ 50 tys. H100-h + 105 tys. L40-h na dane syntetyczne — [V28](https://arxiv.org/abs/2503.14734); Octo ViT-B 14 h TPU v4-128, 800 tys. trajektorii — [V27](https://arxiv.org/abs/2405.12213); π0 ~10 tys. h pokazów (wcześniejsza notatka); SpatialVLA 1,1 mln epizodów — [V23](https://arxiv.org/abs/2501.15830); SmolVLA < 30 tys. epizodów, 1 GPU — [V29](https://arxiv.org/abs/2506.01844)
- Post-trening adaptacyjny: RICL 400 pokazów — [V16](https://arxiv.org/abs/2508.02062); V7 128 epizodów — [V7](https://arxiv.org/abs/2605.16056); V2 345 h A40 — [V2](https://arxiv.org/abs/2608.01013); OFT 50–150 tys. kroków × 8 GPU — [V15](https://arxiv.org/abs/2502.19645)

### Inferences
- Próg opłacalności (break-even) z wcześniejszej notatki L7 da się dla VLA policzyć tylko dla warstwy (3), bo warstwy (1)–(2) są wspólne dla wszystkich zadań i ciał; dla projektu na tanich ramionach właściwym porównaniem jest SmolVLA-klasa (1 GPU) albo mała polityka od zera.

### Gaps
- Brak GPU-h dla post-treningów adaptacyjnych (V3, V4, V6) i dla RL w V8/V9 (liczba rolloutów).

## Tabela: rodzaj zmiany → metoda → ile prób lub pokazów → koszt z góry → znaczenie dla T27–T30

| Rodzaj zmiany | Metoda (źródło) | Ile prób / pokazów po zmianie | Koszt z góry | Znaczenie dla T27–T30 |
|---|---|---|---|---|
| Nowe zadanie | BC fine-tuning π0 / π0.5 / GR00T N1–N1.7 (V1) | 25–50 pokazów na zestaw 10 zadań → 31–94%; ~400 → 97–99% | π0: ~10 tys. h pokazów; GR00T N1: ~50 tys. H100-h | T28: π0.5 2–5× mniej pokazów niż π0; T29: mocniejszy zero-shot (N1.6/N1.7) adaptuje się gorzej |
| Nowe zadanie | OpenVLA-OFT (V15) | ~50 pokazów/zadanie; 50–150 tys. kroków na 8 GPU | OpenVLA ≈ 23 tys. A100-h, ~1 mln epizodów | T29: przepis (dekodowanie, akcje) +20 pp przy tych samych danych |
| Nowe zadanie / nowe czujniki | Octo FT (V27) | ~100 pokazów, < 5 h na A5000 | 800 tys. trajektorii, 14 h TPU v4-128 | T28: „kilka godzin" ≠ „kilka prób" |
| Nowe zadanie (bez wag) | RICL ICL (V16) | 10–20 pokazów w buforze; 31,25% (≈ FT 31,67%) | π0-FAST-DROID + 400 pokazów priming | T28: ICL nie tańszy w pokazach niż FT; spór o mechanizm (V17) |
| Nowe zadanie | SimpleVLA-RL (V8) | 1 pokaz + RL na setkach scen sym.: 17,1 → 91,7% | OpenVLA-OFT + symulator z nagrodą binarną | T29: RL przenosi na niewidziane zadania, SFT → 0%; T28: próg kompetencji |
| Nowe zadanie | RIPT-VLA (V9) | 1 pokaz + 15 iteracji RL: 4 → 97% | QueST/OFT pretrenowane (LIBERO-90) + symulator | T28: „1 pokaz" ukrywa rollouty RL |
| To samo zadanie, niezawodność | π*0.6 RECAP (V10) | iteracje setek epizodów + interwencje; przepustowość ×2 | π0.6 + offline RL pretrening, funkcja wartości 670M | T29: brak pomiaru OOD — nie dowodzi transferu |
| Nowe ciało | RL-only OFT na robocie linowym (V2) | 0 pokazów, ~345 h A40 RL w sym.: 53,5% | OpenVLA 7B | T28: nowe ciało = duża niewiedza |
| Nowe ciało | LoRA na niewidzianym ramieniu (V31) | rząd ~128 do dorównania pełnemu FT | π0 3,5B | T28: rząd adaptera jako miara niewiedzy |
| Nowe ciało | EEF-Relative + pretrening heterogeniczny (V20) | 5 pokazów/zadanie: 75,1% (+8,2 pp) | korpus wielu ciał | T30: względne wygrywa przy transferze, bezwzględne od zera |
| Uszkodzenie (zablokowany staw, tarcie) | J-PARC (V3) | kalibrator bez prób zadaniowych w użyciu; +4,5–6,8 pp | pary przebiegów pod usterką, trening rezyduum | T27: mały zysk; uogólnia na niewidziane tarcie |
| Uszkodzenie (staw niewidziany) | CAPABLE (V6) | online z historii komenda–odpowiedź: 24,8 → 59,3% | rezydualny RL na rodzinach usterek | T27/T30: reprezentacja „zdolność × Jacobian" przenosi się na nowy staw |
| Uszkodzenie (degradacja stawów) | Wektor zdrowia (V7) | wektor podany z zewnątrz | 128 epizodów teleop. z uszkodzonym robotem | T27: jawny schemat ciała działa, ale ktoś go mierzy |
| Zużycie / kalibracja (bias aktuacji, offset enkodera) | Self-Adaptive VLA (V4) | 1 nieudana próba → 46–49%; 6 → 80–84% wyniku | przebiegi pod wstrzykniętymi przesunięciami + post-trening | T27/T28 wprost; tylko zmiany w przestrzeni konfiguracji |
| Zużycie (tarcie, luz, dryf) | RoboStress (wcześn.) | online z residuum: >30 pp na 2 Piper | benchmark + adaptacja online | T27: zużycie realne, ale bez liczby prób |
| Zmiana dynamiki (opóźnienie, wzmocnienie, układ akcji) | ReGround (V5) | 0 prób zadaniowych; babbling bez zadania; 0,16 → 0,90 przy 400 ms | model ciała treningowego + babbling na wdrożonym | T27 najbliżej: model ciała z eksploracji + zachowany cel |
| Zmiana dynamiki (wzmocnienie, opóźnienie, dryf, ładunek) | PEA (wcześn.) | sonda 30 kroków: 42,8 → 76,3%; real 4/10 → 8/10 | brak treningu polityki | T27/T28: identyfikacja osiowa tania; zawodzi bez modelu opóźnienia |
| Nowe położenie | Względne vs bezwzględne (2410.12124, wcześn.) | 0% vs 83,1% | — | T30 wprost |
| Nowy obrót | EquiVLA (V21) | ten sam zbiór; LIBERO 78,1 → 92,6%; real 54 → 72% | GR00T N1.5 + warstwy sterowalne | T30: „za darmo" tylko dla SO(2) |
| Nowe położenie / wysokość / mało pokazów | BridgeVLA (V22) | 3 trajektorie/zadanie → 96,8% (95,4%) | kalibrowane RGB-D, pretrening map ciepła | T30: wyrównanie wejścia i wyjścia w 3D |
| Nowa kamera / stan początkowy | OVOA-VLA (V24) | — (sym.) | eksperci widokowi | T30: akcje w układzie obserwatora |

## Słowa kluczowe i nazwy zjawisk
- **Adaptacja do zadania:** adaptation efficiency, sample efficiency of VLA fine-tuning, demonstration budget, nested budgets, OFT (Optimized Fine-Tuning), parallel decoding, action chunking, L1 regression, FiLM, intrinsic rank, LoRA-SP (Select-Prune), action-expert-only tuning, VLM-side LoRA, knowledge insulation, priming (RICL), retrieval-augmented in-context learning (RAG + ICL), REGENT, cross-task in-context manipulation (X-ICM), test-time RL (TT-VLA).
- **Droga treningu:** SFT vs RL post-training, pushcut, competence threshold („minimal level of task competence"), leave-one-out PPO, dynamic sampling, GRPO, advantage conditioning, RECAP, human-gated DAgger, throughput (successes/hour), Jacobian regularization, smoothness regularization, sequential fine-tuning, experience replay, knowledge retention / rapid recovery of forgotten skills.
- **Ciało i usterki:** actuation shift, execution mismatch, closed-loop error accumulation, joint-level physical faults (joint lock, range limit, friction), fault regime inference, capability inference, command–response history, Jacobian grounding, health vector / Health Projector, malfunction-aware VLA, hardware shift (actuation bias, joint encoder offset), context token + AdaLN, context ensembling, re-grounding, intended motion read-out, motor babbling (Ornstein–Uhlenbeck), trust-region MPC, CUSUM shift monitor, probe-and-compensate (PEA), embodiment canonicalization, embodiment equivariance, soft prompts per embodiment.
- **Przestrzeń:** EEF-Relative / EEF-Delta / World-Relative / World-Delta, chunk-relative actions, camera-frame actions (OVOA), Ego3D position encoding, Adaptive Action Grids, input–output alignment, heatmap actions, orthographic projections, SO(2) equivariance, token-level frame averaging, steerable layers, COLOSSEUM, GemBench.
- **Metodologia:** Grouped Blind Ensemble (podwójnie ślepa ewaluacja na prawdziwym robocie), negative transfer from naive pooling, zero-shot vs adaptability gap.

## Wyniki negatywne i spory
- **Mocniejszy model bazowy ≠ tańsza adaptacja:** GR00T N1.6/N1.7 (lepsze zero-shot) wymagają więcej pokazów niż N1.5; modele nowsze „still require up to twice the data or compute" (V1). Spór z narracją „skala rozwiązuje adaptację".
- **SFT niszczy niewidziane zadania:** przy >90% na treningowych niewidziane spadają do 0% (V8). **RL nie startuje od zera:** 0 pokazów → 0% zostaje 0% (V8).
- **Naiwne łączenie danych z wielu ciał → transfer ujemny** (V20; VLAFlow snippet); CrossFormer tylko dorównuje specjalistom (V30).
- **Propriocepcja pasywnie nic nie daje** (V26); VLA nie „wiedzą" o ciele w sposób mierzalny w wyniku.
- **Mała skuteczność modułów usterkowych:** J-PARC +4,5–6,8 pp (V3); CAPABLE < 60% (V6); Self-Adaptive VLA tylko dla zmian w przestrzeni konfiguracji (V4).
- **Randomizacja domeny nie pomaga na niewidoczne zmiany aktuacji**, a bywa gorsza od modelu wydanego (PEA); trening na perturbacjach wizualnych nie chroni przed ukrytymi usterkami (LIBERO-RIG).
- **Spór o ICL w VLA:** RICL ≈ fine-tuning na tych samych danych; losowe wyszukiwanie daje niezerowy sukces (V16, V17) — możliwe, że zysk pochodzi z post-treningu „priming", nie z treści kontekstu.
- **Spór o zapominanie:** V12/V13 (mało zapominania) vs V14 (silne w realu przy naiwnym SFT).
- **Spór o PEFT:** LoRA = pełny FT na Franka (OpenVLA, wtórnie) vs rząd ~128 na nowym ramieniu (V31) vs LoRA lepszy od pełnego FT jako inicjalizacja (2605.25802, snippet); sama głowica akcji — za mało (2511.06619, 2607.10172, snippety).
- **RL a odporność na dynamikę:** RobustVLA twierdzi, że standardowe RL post-training przeucza się do dynamiki treningowej (V11); π*0.6 nie mierzy OOD (V10).

## Niespójności i sprzeczności
- **BridgeVLA:** abstrakt 95,4% vs wstęp 96,8% „on 10+ tasks with only 3 trajectories per task" — ta sama praca, dwie liczby (V22).
- **RIPT-VLA:** „+21,2%" dla QueST (abstrakt/wkład) vs „+10,9% absolute SR on average" (wyniki) — prawdopodobnie względne vs bezwzględne, nie wyjaśnione w wyciągniętym tekście (V9).
- **Względne vs bezwzględne:** V20 (od zera lepszy układ świata; po pretreningu EEF) i 2410.12124 (względne 83,1% vs 0%) vs LIBERO-RIG (absolutne odporne na błąd wzmocnienia, delta kumuluje błąd). Nie są sprzeczne, jeśli rozróżni się zmianę geometrii zadania od zmiany mapy komenda→ruch — ale żadna praca tego nie rozdziela w jednym układzie.
- **Zapominanie:** symulacja/RL/LoRA — mało (V12, V13); real/SFT/heterogeniczne dane — dużo (V14). Różnią się trzy czynniki naraz, więc nie wiadomo, który decyduje.
- **Koszt GPU fine-tuningu OFT:** 8× A100/H100, 50–150 tys. kroków (V15) vs ~100 h na 8× L40S (PrimitiveVLA, snippet) vs 2× A40 przez ~345 h dla RL (V2) — różny sprzęt i cele; liczby nieporównywalne.
- **Liu 2025 „+42,6%":** względne czy pp — niewyjaśnione (wcześniejsza notatka).
- **LoRA dla dwuręcznych 25–50 Hz:** OFT pisze, że LoRA i pełny FT autoregresyjnych VLA zawodziły — ale przyczyną było dekodowanie, nie PEFT; łatwo błędnie zacytować jako „LoRA zawodzi".
- **„Zero pokazów, zero treningu" w ReGround** vs konieczność modelu ciała treningowego dopasowanego na nominalnym babblingu — koszt z góry przesunięty, nie zerowy.

## Luki i kandydaci na tezy

**Zapytania użyte w tej rundzie (WebSearch, dokładne brzmienie):** (q1) „VLA fine-tuning number of demonstrations new embodiment GPU hours OpenVLA-OFT π0 GR00T comparison”; (q2) „vision-language-action continual learning catastrophic forgetting fine-tuning 2025 arXiv”; (q3) „in-context adaptation VLA without weight updates RICL demonstrations retrieval π0-FAST”; (q4) „VLA robustness dynamics perturbation joint failure payload RL fine-tuning vs SFT arXiv 2026”; (q5) „SimpleVLA-RL RIPT-VLA one demonstration RL LIBERO generalization unseen tasks”; (q6) „π*0.6 RECAP reinforcement learning from experience corrections VLA Physical Intelligence”; (q7) „VLA damaged robot joint locked kinematic change test-time adaptation embodiment mismatch”; (q8) „spatial VLA 3D point cloud generalization novel object positions camera viewpoint SpatialVLA BridgeVLA”; (q9) „cross-embodiment VLA transfer what transfers between robots action space heterogeneity negative transfer study 2026”; (q10) „does VLA use proprioception embodiment awareness probing internal representation robot body state”; (q11) „VLA action representation end-effector frame relative delta chunk generalization new positions rotation equivariant VLA”; (q12) „LoRA vs full fine-tuning VLA new embodiment fails rank action head parameter-efficient study”; (q13) „RL post-trained VLA robustness to friction mass dynamics shift compared with SFT policy evaluation”.
**arXiv /html (pełny tekst, filtr):** 2611.09964, 2606.10501, 2609.30092, 2611.20244, 2608.01013, 2509.09674, 2505.17016, 2511.14759, 2602.09722, 2606.19784, 2502.19645, 2508.02062, 2506.07961, 2405.12213, 2503.14734, 2506.01844. **arXiv /abs:** 2511.01331, 2605.26820, 2603.11653, 2603.03818, 2610.11971, 2605.16056, 2501.15830, 2611.26161, 2606.08530, 2509.14630, 2602.06575, 2610.05492, 2601.06748, 2505.15660, 2603.07404, 2408.11812, 2510.10274.

Wspólny format testów (wg protokołu projektu `pomiar-adaptacji-robota`; NIE uruchamiane): miara = prawdziwe próby (epizody w symulatorze z usterką) do kryterium, utrzymane przez 3 kolejne próby, przy budżecie po zmianie np. 50 prób (brak kryterium = wynik cenzurowany); dwa ciała: ramię 2-członowe z momentem (`src/sim/arm.py`) i SO-ARM100 z serwami pozycyjnymi (`src/sim/so100.py`); ramiona kontrolne: uczeń bez mechanizmu przy tym samym budżecie, identyfikacja LS + kompensacja (`src/learning/sysid6.py`), kontrola negatywna bez zmiany; koszt z góry raportowany osobno. Duże VLA nie są potrzebne — testy dotyczą zasady, na małych politykach.

**K1 → T27-VLA: „Model ciała z bezzadaniowego babblingu + śledzenie zamierzonego ruchu zamrożonej polityki odzyskuje zadanie także przy lokalnych usterkach stawów, nie tylko przy globalnych zmianach (opóźnienie, wzmocnienie)."**
- Rozumowanie: ReGround (V5) i PEA zakładają zmiany globalne; J-PARC i CAPABLE (lokalne usterki) potrzebują danych z usterkami i dają mało (+4,5 pp) lub < 60%. Nikt nie sprawdził, czy babbling-model + MPC radzi sobie z zablokowanym stawem/tarciem bez danych usterkowych. Zapytania: q4, q7.
- Test (jedna linia): zamrożona polityka sięgania/podnoszenia na `arm.py` i `so100.py`; zmiany: opóźnienie 3 kroki, −40% wzmocnienia stawu 2, zablokowany staw 2, tarcie ×3; ramiona: babbling-model+MPC (≤200 kroków babblingu), LS-sysid+kompensacja, fine-tuning polityki na próbach; **obalenie:** na usterkach lokalnych babbling-model nie osiąga kryterium w ≤ 0,5× prób fine-tuningu albo nie bije LS-sysid w żadnym z dwóch ciał.

**K2 → T28: „Liczba prób do odzysku rośnie z liczbą niewiadomych parametrów zmiany (wymiarem zmiany), a nie z wielkością spadku wyniku."**
- Rozumowanie: Self-Adaptive VLA — osie tokenu kontekstu = stopnie swobody zmiany, 1 próba → ~47%, 6 → ~82% (V4); PEA identyfikuje 3 parametry w 30 krokach, ale psuje się, gdy model zmiany jest niepełny; LoRA-SP — nowe ciało wymaga wyższego rzędu (V31). Nikt nie rozdzielił „ile parametrów nieznanych" od „jak duży spadek". Zapytania: q1, q7, q12.
- Test: na obu ciałach zmiany o k = 1, 2, 4, 6 nieznanych parametrach (wzmocnienia/offsety poszczególnych stawów), dobrane tak, by spadek sukcesu zero-shot był taki sam (np. do 20%); uczeń z kontekstem z prób (sumowanie tokenów); **obalenie:** nachylenie „próby do kryterium vs k" nieistotne (permutacyjny p > 0,05) w obu ciałach albo korelacja prób ze spadkiem wyniku silniejsza niż z k.

**K3 → T29: „Przy równej skuteczności treningowej polityka po RL odzyskuje sprawność po zmianie aktuacji w mniejszej liczbie prób niż polityka po samej imitacji — ale tylko jeśli widzi historię propriocepcji."**
- Rozumowanie: V8 i Liu 2025 pokazują przewagę RL dla semantyki/wykonania; nikt nie mierzył dynamiki (q4, q13); PEA/LIBERO-RIG: bez kanału informacji o aktuacji żadna droga nie pomoże. Teza łączy obie obserwacje i jest falsyfikowalna w obu kierunkach.
- Test: ta sama mała polityka doprowadzona do ≥90% (a) BC, (b) BC+PPO, każda w wariancie z historią 8 kroków propriocepcji/akcji i bez; zmiany: −30% wzmocnienia, +3 kroki opóźnienia, ładunek +50% masy członu końcowego; **obalenie:** różnica prób do kryterium BC+PPO vs BC < 10% w wariancie z historią w obu ciałach (albo przewaga RL równa w wariancie bez historii — wtedy mechanizm „widzenia dynamiki" jest zbędny).

**K4 → T29/T28: „Lepszy wynik zero-shot punktu startowego nie przewiduje mniejszej liczby prób adaptacji."**
- Rozumowanie: V1 (N1.5 vs N1.6/N1.7; π0.5 vs π0) i własny wynik projektu (r = −0,85 między wynikiem „na egzaminie" a odpornością). Zapytanie: q1.
- Test: 12 checkpointów tej samej polityki (różne długości/zakresy pretreningu) na obu ciałach; dla nowego zadania (nowe cele poza zakresem) mierzymy sukces zero-shot i próby do kryterium; **obalenie:** Spearman ρ(zero-shot, próby) < −0,7 z CI wykluczającym 0 w obu ciałach (wtedy zero-shot jednak przewiduje koszt adaptacji).

**K5 → T30 (precyzacja): „Akcje względne do chwytaka wygrywają przy zmianie geometrii (położenie, obrót, montaż bazy), akcje absolutne przy błędzie wzmocnienia; żadna nie wygrywa wszędzie."**
- Rozumowanie: V20 + 2410.12124 vs LIBERO-RIG; interfejs w LIBERO-RIG splątany z modelem — brak kontrolowanego pomiaru. Zapytania: q9, q11.
- Test: ta sama polityka z trzema interfejsami (EEF-relative chunk, absolutny cel, world-delta), trenowana na tych samych pokazach w obu ciałach; zmiany: cele poza zakresem położeń, obrót sceny 45°, przesunięcie bazy 5 cm, −30% wzmocnienia, połowa częstotliwości sterowania; **obalenie:** jeden interfejs ma najmniej prób do kryterium na wszystkich pięciu zmianach w obu ciałach.

**K6 → T30 (granica „za darmo"): „Wbudowana równoważność daje transfer tylko dla wbudowanej grupy: polityka SO(2)-równoważna nie potrzebuje prób na nowe obroty, ale potrzebuje tyle samo prób co zwykła na nowe skale."**
- Rozumowanie: EquiVLA (V21) tylko SO(2); BridgeVLA testuje wysokość, nie rozmiar; brak VLA z SIM(3). Zapytanie: q11.
- Test: polityka zwykła vs SO(2)-równoważna o tej samej liczbie parametrów, trening na wąskim zakresie kątów i jednym rozmiarze obiektu/celu; testy: obrót 90°, skala ×1,5; **obalenie:** równoważna potrzebuje istotnie mniej prób także na zmianę skali (wtedy przewaga nie wynika z grupy, tylko np. z lepszej regularyzacji) albo nie potrzebuje mniej na obrót.

**K7 → T27/T28: „Adaptacja z kontekstu (bez aktualizacji wag) działa tylko w rodzinie zmian przewidzianej w post-treningu; poza nią potrzebuje tylu prób co fine-tuning."**
- Rozumowanie: Self-Adaptive VLA wprost ograniczony do zmian w przestrzeni konfiguracji (V4); J-PARC częściowo uogólnia z blokady na tarcie (V3); CAPABLE — na niewidziany staw (V6); RICL — losowe wyszukiwanie też działa (V17). Zapytania: q3, q7.
- Test: uczeń kontekstowy trenowany na rodzinie A (bias aktuacji, offset enkodera), testowany na A i na B (opóźnienie, tarcie, luz), w obu ciałach; ramię porównawcze: fine-tuning na tych samych próbach; **obalenie:** na rodzinie B uczeń kontekstowy wciąż osiąga kryterium w ≤ 0,5× prób fine-tuningu.

**K8 → „Czy polityka zna swoje ciało?" (luka pomiarowa): „Liniowa sonda na stanach ukrytych polityki z historią propriocepcji odczytuje parametry aktuacji; bez historii — nie, i ta odczytywalność przewiduje liczbę prób odzysku."**
- Rozumowanie: brak sondowania VLA pod kątem ciała (q10); ThinkProprio: propriocepcja pasywnie nie działa (V26); klastry wg stawu pojawiają się tylko w dokładanych enkoderach (V3, V4).
- Test: dla polityk z K3 (z historią i bez) sonda liniowa R² dla wzmocnienia i opóźnienia na 1000 stanach z losowymi zmianami; **obalenie:** R² sondy nie koreluje (ρ < 0,3) z liczbą prób do odzysku w żadnym z dwóch ciał.

**K9 → luka metodologiczna „koszt z góry w jednej walucie" dla VLA.** Rozumowanie: warstwa (3) kosztu (post-trening adaptacyjny) jest prawie zawsze nieraportowana w GPU-h (P5). Test (analityczny, bez uruchamiania): z tabeli powyżej uzupełnić GPU-h warstwy (3) dla V3, V4, V6, V8, V9 z pełnych tekstów i policzyć próg opłacalności względem PEA (bez treningu); **obalenie przydatności metod uczonych:** dla żadnej próg < 10 zdarzeń (uszkodzeń/zadań).

### Stan czytania (podsumowanie)
- **Pełny tekst (filtrowany):** V1, V2, V3, V4, V5 (fragm.), V8, V9, V10, V15, V16, V20, V21, V22 — 13 prac; częściowo (wybrane zdania z liczbami): V27, V28, V29.
- **Abstrakt:** V6, V7, V11, V12, V13, V14, V17, V18, V19, V23, V24, V25 (2 prace), V26, V30 (2 prace), V31.
- **Snippet:** V32 (6 prac), venue SimpleVLA-RL (ICLR 2026).
- **Z wcześniejszych notatek (nie czytane ponownie):** PEA, LIBERO-RIG, RoboStress, Liu 2025, π0, 2410.12124, „Demystifying Action Space Design", „Do You Need Proprioceptive States".
