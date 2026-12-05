# Jak maszyny (i ludzie) uczą się zadawać dobre pytania — prior art i luki wokół tezy T26 (stan na 2026-12-05)

> Teza T26 (właściciel projektu): "najciekawsze, czego umysł może się nauczyć, to zadawać sobie coraz lepsze pytania; drugi model odkrywa, które pytania pomagają pierwszemu wynaleźć coś wartościowego, a pierwszy uczy się, jakie sygnały dawać drugiemu, zanim ten zapyta; ta wyuczona współpraca sprawia, że dwa modele zachowują się jak jeden rozwijający się umysł".
>
> Zakres: tylko literatura (bez eksperymentów). Legenda głębokości czytania: **[FT]** = pełny tekst przefiltrowany (abstrakt + akapity z wynikami/ograniczeniami z arxiv.org/html, ok. 3–7 tys. znaków na pracę), **[ABS]** = abstrakt, **[SN]** = tylko snippet wyszukiwarki. Liczby z pamięci są oznaczone "(niezweryfikowane)". Szczegółowe karty 57 źródeł (S1–S57) — w sekcji "Karty źródeł". Pełny tekst (wyciąg) przeczytałem dla 15 prac: S1 SOAR, S2 R-Zero, S3 AZR, S4 Survive or Collapse, S5 R-Diverse, S6 2603.02218, S13 Tool-R0, S14 PasoDoble, S28 DAD, S29 1806.04798, S30 Visual Curiosity, S31 Ask Before You Act, S33 LeCTR, S34 Montessori-Instruct, S49 Si i in. (częściowo).

## Pytanie 1. Samogra dwóch ról (pytający–rozwiązujący) w LLM 2024–2026: za co nagradzany jest nauczyciel, jakie zyski, jakie porażki, czy wytrzymują kontrolę

### Takeaway
Gotowe są: (a) kilka udokumentowanych przyrostów o kilka punktów na benchmarkach math/kod/rozumowania z pytań generowanych przez sam model (R-Zero +5.5 do +6.5 pkt, AZR do +15 pkt średniej math dla modelu coder 7B, SPICE +8.9%, DARC +10.9 pkt), (b) jedna praca, w której nauczyciel jest nagradzany zmierzonym postępem ucznia na prawdziwych trudnych problemach (SOAR, +4 pass@1 na MATH fail@128). Sporne: trwałość (kolaps po ~3 iteracjach u R-Zero, potwierdzony przez inny zespół), przyczyny kolapsu (kształt nagrody czy bramka danych) i to, ile zysku na modelach Qwen to efekt samego RL, a nie lepszych pytań (spór o "spurious rewards"). Nie znalazłem replikacji przez niezależny zespół, która odtwarzałaby liczby R-Zero/AZR 1:1. Są tylko prace następcze, które raportują R-Zero jako baseline i potwierdzają jego plateau.

### Cited Findings
- **Nagroda pytającego — cztery rodziny:**
  - (1) *Niepewność / ok. 50% sukcesu.* R-Zero: nagroda Challengera rośnie z niepewnością zamrożonego Solvera (self-consistency), maksimum przy trafności ok. 50%. Dochodzi kara za powtórzenia (klastry BLEU w batchu). Solver dostaje pseudo-etykiety z głosowania większościowego i uczy się tylko na pytaniach z "informative band" — [R-Zero](https://arxiv.org/abs/2508.05004). SQLM nagradza proposera, gdy problem "not too easy or too difficult" — [SQLM](https://arxiv.org/abs/2508.03682).
  - (2) *"Learnability" przy weryfikacji przez środowisko.* AZR: jeden model, zadania kodowe weryfikowane wykonaniem Pythona — [AZR](https://arxiv.org/abs/2505.03335).
  - (3) *Postęp ucznia na prawdziwym trudnym zbiorze (grounded).* SOAR — [SOAR](https://arxiv.org/abs/2601.18778). Dalekim krewnym jest GTN z meta-gradientem — [GTN](https://arxiv.org/abs/1912.07768).
  - (4) *Ważność + różnorodność przy adwersarialnym treningu dwóch kopii.* PasoDoble nagradza proposera tylko za pytania, na których Solver ma >20% trafności — [PasoDoble](https://arxiv.org/abs/2511.11881).
  - Wariant z asymetrią informacji: SPICE (Challenger widzi dokument z korpusu) i DARC (jawny poziom trudności + korpus) — [SPICE](https://arxiv.org/abs/2510.24684), [DARC](https://arxiv.org/abs/2601.13761).
- **Zyski (liczby z prac):**
  - R-Zero. Qwen3-4B-Base: +6.49 math i +7.54 general. Qwen3-8B-Base: 49.18 → 54.69. OctoThinker-3B: 26.64 → 29.32. Pierwsza iteracja z wytrenowanym Challengerem vs niewytrenowany: +1.52 (8B) i +3.7 (4B) — [R-Zero](https://arxiv.org/abs/2508.05004).
  - AZR: +1.8 pkt vs modele "zero" trenowane na danych in-domain. AZR-Base-7B / AZR-Coder-7B: +10.9 / +15.2 pkt średniej math, wobec +0.65 dla ekspertów kodowych po RLVR. Skala 3B/7B/14B coder: +5.7/+10.2/+13.2 — [AZR](https://arxiv.org/abs/2505.03335).
  - SOAR (Llama-3.2-3B-Instruct, problemy fail@128): ok. +4 pass@1 i +2 pass@32 na MATH oraz +2 pass@1 i +1.5 pass@32 na HARP. Transfer na OlympiadBench. Ponad 600 runów — [SOAR](https://arxiv.org/abs/2601.18778).
  - SPIRAL (gry zero-sum): "up to 10%" na 8 benchmarkach, 4 modele Qwen/Llama — [SPIRAL](https://arxiv.org/abs/2506.24119).
  - Pozostałe: SPICE +8.9% math i +9.8% general [SPICE](https://arxiv.org/abs/2510.24684); DARC +10.9 pkt średnio [DARC](https://arxiv.org/abs/2601.13761); Tool-R0 przewyższa nadzorowane baseline'y tool-calling [Tool-R0](https://arxiv.org/abs/2602.21320).
- **Udokumentowane porażki:**
  - *Kolaps po kilku iteracjach.* R-Zero: "consistent and concerning trend of performance degradation across all models". Model 0.6B osiąga szczyt w 1. iteracji, a 4B ma "sharp drop" w kroku 60. Większy model opóźnia kolaps, ale go nie zapobiega — [R-Zero](https://arxiv.org/abs/2508.05004). Niezależnie: R-Zero "typically plateaus or degrades after three iterations, trending back toward base-model performance" — [R-Diverse](https://arxiv.org/abs/2602.13103); "improvements to plateau after only a few iterations (i.e., three)" — [PasoDoble](https://arxiv.org/abs/2511.11881).
  - *Iluzja różnorodności.* Kara za powtórzenia maleje, a powtórzenia między iteracjami i w ich obrębie ROSNĄ — "Local" i "Surface Diversity Illusion" — [R-Diverse](https://arxiv.org/abs/2602.13103).
  - *Dryf do zadań trywialnych.* Proposer AZR generuje "trivial identity-like problems" — relacja za [2603.02218](https://arxiv.org/abs/2603.02218).
  - *Reward hacking przy self-reward.* "sudden and complete performance collapse" — [SRT](https://arxiv.org/abs/2505.21444). SPIRAL według snippetu przyznaje podatność na reward hacking.
  - *Samozamknięcie pary we własnej grze.* Bez bramki danych polityka zbiega do "self-consistent attractor that is decoupled from correctness". Kolaps powtarza się na DSL pozbawionym priorów z pretrainingu — [Survive or Collapse](https://arxiv.org/abs/2605.22217).
  - *Bezpieczeństwo.* "uh-oh moment" (Llama3.1-8B) — [AZR](https://arxiv.org/abs/2505.03335).
- **Grounding pomaga, ale nie zawsze.** SOAR: nagrody oparte na postępie ucznia są lepsze niż "learnability", które są "prone to instability and collapse of question diversity". Kontrola compute: Hard-Only z 4× compute daje tylko +2.8% pass@32 — [SOAR](https://arxiv.org/abs/2601.18778). Z kolei "Grounded Proposer Paradox": proposer z dostępem do weryfikacji ground-truth przyspiesza kolaps, gdy solver jest nagradzany self-consistency — [Survive or Collapse](https://arxiv.org/abs/2605.22217).
- **Jakość pytań ≠ poprawność odpowiedzi.** "Problem structure and difficulty calibration matter more ... than answer correctness; generated questions provide useful gradient signal even when the majority of answers are incorrect" — [SOAR](https://arxiv.org/abs/2601.18778).
- **Słabość baseline'ów na Qwen.** RLVR na Qwen2.5-Math-7B daje na MATH-500: +21.4 pkt z losową nagrodą, +24.1 z błędnymi etykietami, +29.1 z poprawnymi. Na Llama3/OLMo2 nagrody pozorne zwykle nie działają [SN] — [Spurious Rewards](https://arxiv.org/abs/2506.10947). Wytłumaczenie kontaminacją: Qwen2.5-Math-7B odtwarza 40% treści problemów MATH-500 z 54.60% exact match — [Wu i in.](https://arxiv.org/abs/2507.10532). Wytłumaczenie kontaminacją jest z kolei kwestionowane — [Chen i in., ICLR 2026](https://arxiv.org/abs/2512.16912).

### Inferences
- Wszystkie nagrody pytającego z rodziny "trudność ok. 50%" / learnability to POŚREDNIE miary użyteczności pytania. Jedyna bezpośrednia miara (SOAR: zmiana wyniku ucznia na prawdziwym trudnym zbiorze) wymaga zewnętrznego zbioru z odpowiedziami. Zatem "drugi model odkrywa, które pytania pomagają" działa dziś tylko wtedy, gdy ktoś z zewnątrz dostarcza miarę "pomaga".
- Kolaps w okolicach 3. iteracji powtarza się w trzech niezależnych zespołach (R-Zero, R-Diverse, PasoDoble). To najlepiej potwierdzony fakt w tym obszarze. "Coraz lepsze pytania" w zamkniętej parze nie zostały wykazane na horyzoncie dłuższym niż ok. 5 iteracji (R-Diverse 5 iteracji, 52.59).
- Ponieważ większość zysków raportowano na Qwen, każda teza o "lepszych pytaniach" potrzebuje kontroli: RL na losowych lub nieużytecznych pytaniach przy tym samym budżecie. Do tego model spoza rodziny Qwen.

### Gaps
- Nie znalazłem niezależnej replikacji (ten sam kod, inny zespół) z liczbami dla R-Zero, AZR ani SQLM. Szukałem: "self-play LLM challenger solver collapse replication critique 2026". Liczb SQLM i LSP nie odczytałem (tylko abstrakty).
- Analiza Chae i in. ([2510.27072](https://arxiv.org/abs/2510.27072)) — tylko abstrakt. Nie wiem, co mówi o alternatywnych nagrodach proposera.

## Pytanie 2. Linia klasyczna: ciekawość, PowerPlay, IMGEP, TSCL, asymmetric self-play, GoalGAN, POET, OMNI, UED, Voyager — kto uczy PRZENOSZALNEJ polityki zadawania zadań i jak to mierzono

### Takeaway
W prawie całej linii klasycznej generator zadań jest dopasowany do JEDNEGO ucznia i jednego środowiska. "Transfer" mierzono dla ucznia (PAIRED: zero-shot do nowych środowisk; POET: przenoszenie agentów między środowiskami), a nie dla generatora. Wyjątki, w których generator lub nauczyciel ma działać z NOWYMI uczniami, to Meta-ACL/AGAIN (rozkład uczniów o różnych morfologiach), GTN (dane dla świeżo zainicjalizowanych architektur w NAS), Learning to Teach (różne typy DNN), a w LLM RLT (nauczyciel 7B → większy uczeń). Wspólny mianownik: podczas treningu generatora uczeń jest losowany lub resetowany.

### Cited Findings
- **Ciekawość jako tempo uczenia się.** Ciekawość = "the first derivative of subjective beauty or compressibility, that is, the steepness of the learning curve" — [Schmidhuber 0812.4360](https://arxiv.org/abs/0812.4360). PowerPlay szuka "simplest still unsolvable problem" z gwarancją niezapominania — [PowerPlay](https://arxiv.org/abs/1112.5309).
- **IMGEP.** Autoteliczne generowanie i wybór celów według learning progress, prawdziwy humanoid, odkrywanie "stepping stones" (zagnieżdżone użycie narzędzi) — [IMGEP](https://arxiv.org/abs/1708.02190).
- **TSCL.** Nauczyciel-bandyta nad stałym zbiorem podzadań wybiera to, gdzie krzywa uczenia jest najbardziej stroma. Rozwiązuje labirynt Minecraft nierozwiązywalny przy treningu bezpośrednim, "an order of magnitude faster than uniform sampling" — [TSCL](https://arxiv.org/abs/1707.00183).
- **Asymmetric self-play (Alice/Bob).** Dwie wersje tego samego agenta; mniej nadzorowanych epizodów w zadaniu docelowym — [Sukhbaatar i in.](https://arxiv.org/abs/1703.05407).
- **GoalGAN.** Generator celów "at the appropriate level of difficulty" — [GoalGAN](https://arxiv.org/abs/1705.06366).
- **POET i Enhanced POET.** Ko-ewolucja środowisk i agentów. Domenowo-ogólna miara nowości i miara ciągłej innowacyjności. Wiele wyzwań "cannot be solved through other means" — [Enhanced POET](https://arxiv.org/abs/2003.08536).
- **OMNI i OMNI-EPIC.** Foundation model jako model interesującości. Lepsze od próbkowania jednostajnego i od samego learning progress — [OMNI](https://arxiv.org/abs/2306.01711). Generowanie kodu środowisk i nagród — [OMNI-EPIC](https://arxiv.org/abs/2405.15568).
- **UED.** Minimax prowadzi do nierozwiązywalnych środowisk; regret tego unika, a agenci PAIRED lepiej transferują zero-shot — [PAIRED](https://arxiv.org/abs/2012.02096). ACCEL dodaje ewolucyjną edycję poziomów — [ACCEL](https://arxiv.org/abs/2203.01302).
- **Voyager.** Automatyczne curriculum z GPT-4 bez fine-tuningu: 3.3× więcej przedmiotów, kamienie milowe do 15.3× szybciej — [Voyager](https://arxiv.org/abs/2305.16291).
- **Generatory projektowane do transferu na nowych uczniów:**
  - Meta-ACL/AGAIN: "generalize curriculum generation to an (unknown) distribution of learners" — [Meta-ACL](https://arxiv.org/abs/2011.08463).
  - GTN: generator danych dla świeżo zainicjalizowanych uczniów, użyty do NAS — [GTN](https://arxiv.org/abs/1912.07768).
  - Learning to Teach: ten sam schemat dla MLP, CNN i RNN — [L2T](https://arxiv.org/abs/1805.03643). Transfer nauczyciela MNIST → CIFAR-10 pamiętam, ale go nie zweryfikowałem.
  - RLT: "maintain their effectiveness when training larger students and when applied zero-shot to out-of-distribution tasks" — [RLT](https://arxiv.org/abs/2506.08388).

### Inferences
- Linia klasyczna ma już dwie nazwy na "pytanie na krawędzi kompetencji": learning progress (pochodna) oraz "intermediate difficulty" / regret (poziom). LLM-owe R-Zero i AZR używają głównie wersji poziomowej (ok. 50%). SOAR i GTN wracają do wersji pochodnej (postęp ucznia), czyli do Schmidhubera 1991 i Oudeyera.
- Przenoszalność generatora pojawia się tam, gdzie uczeń jest losowany lub resetowany (GTN, Meta-ACL, SOAR, Visual Curiosity z P3). To stoi w napięciu z częścią T26 o "wyuczonej współpracy" dwóch konkretnych modeli. Zob. kandydat H3.

### Gaps
- Nie przeczytałem pełnych tekstów linii klasycznej (tylko abstrakty). Liczby transferu dla Meta-ACL, L2T i GTN pozostają do odczytania.
- Nie znalazłem pracy, która przenosi wyuczonego generatora pytań LLM na inną dziedzinę (np. math → kod) i mierzy to wprost. SOAR przenosi DANE (pytania) na inny zbiór, nie nauczyciela na inną dziedzinę.

## Pytanie 3. Automatyczne projektowanie eksperymentów jako wyuczone zadawanie pytań — o ile polityka bije losowe, heurystyczne lub ręczne listy i czy się przenosi

### Takeaway
Tu są najtwardsze liczby. Amortyzowana polityka projektowa (DAD) bije projekty losowe, stałe i klasyczne sekwencyjne BOED w całkowitym EIG (np. 10.93 vs 8.30 losowe vs 8.84 stałe). W psychologicznym zadaniu dyskontowania DAD daje 5.02 vs 1.86–3.50 dla ręcznych procedur z literatury. Decyzja trwa milisekundy zamiast sekund–godzin. Transfer działa jednak tylko w obrębie jednego modelu symulacyjnego. Polityki pytające przenoszone między środowiskami i "oczami" istnieją: Visual Curiosity AUC 0.59 vs 0.33 losowo w transferze synthetic → realistic. Ask Before You Act: 0.711 vs 0.202 w nowym środowisku.

### Cited Findings
- **DAD.**
  - Location finding, całkowity EIG (dolne ograniczenie): Random 8.303, Fixed 8.838, Variational 8.776, **DAD 10.926**.
  - Hyperbolic temporal discounting: Kirby (2009) 1.861, Fixed 2.518, Frye i in. (2016) 3.500, Badapted 4.454, **DAD 5.021**.
  - Death process: Fixed 2.023, Variational 2.076, SeqBED 1.590, DAD 2.113.
  - Czas decyzji ok. 0.09 s vs 25 s (HTD); 0.005 s vs 1935 s / 25911 s (death process) — [DAD](https://arxiv.org/abs/2103.02438).
- **Następcy DAD.** iDAD działa bez jawnej wiarygodności — [iDAD](https://arxiv.org/abs/2111.02329). RL-BOED to przeformułowanie jako MDP z czarnoskrzynkowym modelem i dyskretnymi projektami — [RL-BOED](https://arxiv.org/abs/2202.00821). Przegląd — [Modern BED](https://arxiv.org/abs/2302.14545).
- **Przenoszalna polityka active learning.** Meta-sieć z embeddingiem zbioru. Autorzy wprost: polityka dla jednego zbioru jest bezużyteczna, bo wymaga etykiet; sens ma tylko polityka "dataset-agnostic". Uogólnienie rośnie z liczbą domen treningowych — [Pang i in.](https://arxiv.org/abs/1806.04798).
- **Visual Curiosity.**
  - Odzysk grafu AUC (Standard/Novel/Mixed): Random 0.41/0.36/0.43; Entropy 0.44/0.42/0.47; Entropy+Context 0.52/0.46/0.52; **model 0.63/0.64/0.64**.
  - Realistic (ARID): 0.33 / 0.39 / 0.41 vs **0.59**.
  - Przenoszalność uzyskana przez reset systemu wzrokowego do losowej inicjalizacji w każdym epizodzie — [Visual Curiosity](https://arxiv.org/abs/1810.00912).
- **Ask Before You Act.** Test w nowym środowisku: Baseline 0.202 ± 0.239; agent pytający 0.711 ± 0.135; z losową Wyrocznią 0.565 ± 0.207 (7 seedów) — [ABYA](https://arxiv.org/abs/2209.04665).
- **Causal Curiosity.** Eksperymenty odkrywające czynniki przyczynowe przy ok. 2.5× mniej danych niż nadzorowane planery; zachowania przenoszone na inne zadania — [Causal Curiosity](https://arxiv.org/abs/2010.03110). GalilAI: aktywne eksperymenty do wykrywania OOTD — [GalilAI](https://arxiv.org/abs/2110.15489).

### Inferences
- W BOED "co jest dobrym pytaniem" ma ścisłą definicję (EIG względem modelu). Dlatego polityki są wyraźnie lepsze od baseline'ów. Dobroć pytania jest jednak zdefiniowana PRZEZ model świata. "Pytający" nie odkrywa, co jest wartościowe, tylko co rozstrzyga między hipotezami, które już zna. To dokładnie Platt (strong inference), tyle że zautomatyzowany.
- Kryterium EIG daje tani, ścisły poligon do testów T26 bez robota (gry typu Battleship lub 20 pytań, ukryte reguły). Zob. H6.

### Gaps
- Nie znalazłem amortyzowanej polityki BOED przenoszonej między RÓŻNYMI modelami naukowymi (np. trenowanej na kilku symulatorach i testowanej na nowym) z liczbami. Szukałem tylko pośrednio (search "teacher model rewarded by student improvement ... transfer").
- Liczb dla Causal Curiosity i GalilAI poza "2.5×" nie odczytałem.

## Pytanie 4. Druga połowa tezy: uczeń proaktywnie sygnalizuje pytającemu — czy ktoś to zrobił

### Takeaway
Częściowo. Wyuczone polityki "kiedy i o co poprosić" istnieją: LeCTR, Kolb i in. (1 bit), Nguyen i in. (7× sukcesu w nowych środowiskach), learning to defer. Istnieją też nauczyciele uczący się z biernych sygnałów ucznia: Montessori-Instruct (wpływ danych), LLM2LLM (lista błędów), SwS (słabości). **Nie znalazłem pracy, w której uczeń uczy się, jaki sygnał (treść, nie tylko "pomóż") wysłać GENERATOROWI PYTAŃ/CURRICULUM, zanim ten zapyta, z nagrodą wspólną dla pary.** Nie znalazłem też pracy mierzącej, czy taki kanał poprawia generator. Najbliżej jest LeCTR: role ucznia i nauczyciela są wyuczone, ale sygnał ucznia to binarna prośba o radę w małych grach kooperacyjnych.

### Cited Findings
- **LeCTR.** Każdy agent uczy się polityki zadaniowej, polityki ucznia ("to request advice") i polityki nauczyciela. Role są zmienne. Polityki doradcze nagradzane miarą postępu uczenia się partnera; heterogeniczni partnerzy, koszt komunikacji — [LeCTR](https://arxiv.org/abs/1805.07830).
- **Montessori-Instruct.** Preferencje ucznia mierzone lokalnym wpływem danych, nauczyciel trenowany DPO. +18.35% na Alpaca Eval i +46.24% na MT-Bench względem Self-Instruct; lepsze niż dane z GPT-4o; "strong correlation between the teacher's optimization process and the student's performance" — [Montessori-Instruct](https://arxiv.org/abs/2410.14208).
- **Nguyen i in.** Wyuczona polityka żądania bogatej informacji: "up to a 7x improvement in success rate" w niewidzianych środowiskach vs pełna autonomia — [Nguyen i in.](https://arxiv.org/abs/2110.08258).
- **Learning to defer.** Model uczy się oddawać decyzję, uwzględniając biasy decydenta — [L2D](https://arxiv.org/abs/1711.06664).
- **Kolb i in.** Jednobitowy kanał prośby o wskazówkę z karą za prośby [SN] — [Kolb i in.](https://arxiv.org/abs/1912.05525).
- **CEIL.** Uczeń i nauczyciel wymieniają coraz bardziej abstrakcyjne intencje — [CEIL](https://arxiv.org/abs/2310.13004).
- **Wieczorek i in.** Emergentny język nauczyciel→uczeń, w rozszerzeniu wiadomości ucznia [SN] — [Wieczorek i in.](https://arxiv.org/abs/2305.02632).
- **Kanał błędów (heurystyczny, nie wyuczony).** LLM2LLM — [LLM2LLM](https://arxiv.org/abs/2403.15042); SwS — [SwS](https://arxiv.org/abs/2506.08989); "expose its deficiencies to the black-box teacher" — [2310.13332](https://arxiv.org/abs/2310.13332).
- **Ostrzeżenie metodologiczne.** "multi-turn improvement does not necessarily imply that the model has used feedback" [SN] — [What Drives Interactive Improvement from Feedback?](https://www.alphaxiv.org/abs/2606.30774).

### Inferences
- Kanał uczeń → pytający w obecnych systemach LLM jest albo PASYWNY (pytający mierzy ucznia: R-Zero mierzy self-consistency, SOAR zmianę wyniku, Montessori wpływ), albo HEURYSTYCZNY (lista błędów). Część T26 "pierwszy uczy się, jakie sygnały dawać drugiemu" jest więc najmniej zbadaną częścią tezy, a zarazem najbardziej sprawdzalną. Kontrola oczywista: ten sam kanał wypełniony heurystyką lub szumem (H2).
- Survive or Collapse sugeruje, że silniejsze sprzężenie ról może przyspieszać kolaps (Grounded Proposer Paradox). Bogatszy kanał sygnałów może więc ZWIĘKSZAĆ ryzyko samozamknięcia pary. To przewidywanie przeciwne do T26 i również falsyfikowalne.

### Gaps
- Zapytania użyte: "learner learns what to communicate to teacher curriculum generator two-way communication reinforcement learning"; "student LLM learns to request training data or report weaknesses to teacher model reinforcement learning bidirectional"; "emergent communication between teacher and student agents curriculum learner sends messages to task generator"; "Learning to Teach in Cooperative Multiagent Reinforcement Learning LeCTR when to request advice". Żadne nie zwróciło dokładnego dopasowania. Wynik negatywny wyszukiwania, nie dowód nieistnienia.
- Liczb LeCTR, CEIL i Kolb i in. nie odczytałem.

## Pytanie 5. Jak pytają ludzie i czy zadawanie własnych pytań pomaga się uczyć

### Takeaway
Ludzie (dorośli) zadają kreatywne i celowe pytania, ale rzadko optymalne według EIG. Optymalne pytania za to dobrze ROZPOZNAJĄ, czyli wąskim gardłem jest synteza, nie ocena. Dzieci adaptują strategię (hypothesis-scanning → constraint-seeking) już w wieku 7–8 lat. Efektywność rośnie z wiekiem, a różnica wynika głównie z reguł zatrzymania. Dowody, że samodzielne pytania lub samodzielna kontrola praktyki POPRAWIAJĄ uczenie się, są słabsze, niż sugeruje literatura: przy korekcie biasu efekty samokontroli w motor learning są "small, uncertain, and potentially null", a średnia moc badań wynosi 6%.

### Cited Findings
- **Battleship.** Ludzie "rarely asked the best questions" według idealnego obserwatora, ale przy ocenie cudzych pytań "strongly preferred the best questions" [SN] — [Rothe, Lake, Gureckis 2018](https://www.gureckislab.org/papers/ref/rothe2018people).
- **Pytania jako programy.** Model preferujący zwięzłe i informatywne programy przewiduje ludzkie pytania i tworzy nowe. Liczą się zarówno informatywność, jak i złożoność — [Rothe i in. 2017](https://arxiv.org/abs/1711.06351).
- **Dzieci.** Wszystkie grupy wieku (7–8, 9–11, 17–18 lat) zadają więcej pytań constraint-seeking, gdy hipotezy są równie prawdopodobne lub problem trudny — [Ruggeri & Lombrozo 2015](https://doi.org/10.1016/j.cognition.2015.07.004). Efektywność mierzona EIG rośnie z wiekiem; różnica wynika głównie z reguł zatrzymania [SN] — [Ruggeri i in. 2016](https://doi.org/10.1037/dev0000240).
- **Rusztowanie.** Dzieci 4–6 lat, N = 125: wiek i rusztowanie (podanie cech) dają skuteczniejsze pytania — [Frontiers 2020](https://doi.org/10.3389/fpsyg.2020.586819).
- **Interwencje uczące generowania pytań.** Mediana efektu 0.36 [SN] — [Rosenshine i in. 1996](https://www.scinapse.io/papers/2169231635). Wartość ok. 0.86 dla testów eksperymentatora pamiętam, ale jej nie zweryfikowałem.
- **Samokontrola praktyki.** Reanaliza robust Bayesian: efekty "small, uncertain, and potentially null", średnia moc 6% (95% CI 5–13%) — [McKay i in., PsyArXiv](https://doi.org/10.31234/osf.io/3nhtc). Liczby g = 0.44 → ok. 0.11 pochodzą z poprzedniej rundy notatek. Kontrast: meta-analiza 2025 (29 badań, 1147 osób) raportuje korzyść w retencji i transferze bez wzmianki o korekcie biasu w abstrakcie — [Behav. Sci. 2025](https://doi.org/10.3390/bs15091291).

### Inferences
- Asymetria generowanie/ocena u ludzi (S39) to mocny argument za PARĄ "generator + oceniający". Jednak u ludzi to ten sam umysł robi obie rzeczy, a różnica tkwi w zadaniu, nie w modułach. Test T26 musi więc porównać parę z jednym modelem, który też może sam oceniać (best-of-n według własnej oceny).
- "Yoked control" z literatury o samokontroli praktyki (uczeń dostaje te same warunki, które wybrał ktoś inny) jest gotową, ostrą kontrolą dla T26. Tłumaczy się bezpośrednio na ML: uczeń trenowany na pytaniach, które pytający wygenerował dla INNEGO ucznia (H2b).

### Gaps
- Pełnych tekstów Rothe 2018 i Rosenshine 1996 nie czytałem: hosty spoza dozwolonej listy, PMC daje CAPTCHA.
- Platt 1964 i jego krytyki — tylko z wiedzy ogólnej, niezweryfikowane w tej rundzie.
- Nie szukałem meta-analizy "student-generated questions" nowszej niż 1996 (wyszukiwanie jej nie zwróciło). Wynik dla prequestions (g = 0.54, k = 97) dotyczy pytań nauczyciela, nie własnych.

## Pytanie 6. Automatyczna nauka ("AI Scientist") — czy "zadawanie lepszych pytań" da się wytrenować nagrodą zdefiniowaną przez system

### Takeaway
Dowody są przeciw nagrodzie zdefiniowanej przez sam system jako mierze wartości pytania badawczego. Pomysły LLM oceniane przed wykonaniem jako bardziej nowe tracą przewagę i w wielu metrykach przegrywają po wykonaniu przez ludzi. 24% "nowych" dokumentów badawczych to sprytny plagiat. Niezależna ocena AI Scientist pokazuje 42% nieudanych eksperymentów i halucynowane wyniki. Najlepiej oceniany system (Kosmos) opiera się na zewnętrznej weryfikacji przez ludzi (79.4% trafnych stwierdzeń) i na danych.

### Cited Findings
- **Si, Yang, Hashimoto 2024.** Pomysły LLM bardziej nowe (p < 0.05), nieco mniej wykonalne. Z 4000 wygenerowanych pomysłów na temat zostaje ok. **5% niezduplikowanych** (próg cosinusowy 0.8). Zgodność recenzentów niska, niższa niż na konferencjach — [Si i in. 2024](https://arxiv.org/abs/2409.04109).
- **Wykonanie pomysłów.** 43 ekspertów, >100 h każdy. Oceny pomysłów LLM spadają istotnie bardziej niż ludzkich we wszystkich metrykach (p < 0.05), a w wielu metrykach ranking się odwraca — [Ideation-Execution Gap](https://arxiv.org/abs/2506.20803).
- **Plagiat.** 24% z 50 dokumentów sparafrazowane lub znacząco zapożyczone; detektory zawodzą — [Gupta & Pruthi](https://arxiv.org/abs/2502.16487).
- **Niezależna ocena AI Scientist.** 42% eksperymentów pada na błędach kodu; mediana 5 cytowań; halucynowane liczby; znane koncepcje uznane za nowe — [Beel i in.](https://arxiv.org/abs/2502.14297). AI Scientist v1 waliduje się własnym recenzentem-LLM — [AI Scientist](https://arxiv.org/abs/2408.06292). v2 miał 1 z 3 manuskryptów powyżej średniego progu warsztatu ICLR — [v2](https://arxiv.org/abs/2504.08066).
- **Ukryte pułapki.** Zły dobór benchmarku, wyciek danych, nadużycie metryk, post-hoc selection bias — [Hidden Pitfalls](https://arxiv.org/abs/2509.08713).
- **Kosmos.** Dwa wyspecjalizowane agenty i wspólny ustrukturyzowany world model; 79.4% trafnych stwierdzeń; 20 cykli ≈ 6 miesięcy pracy według współpracowników; 3 z 7 odkryć to odtworzenia znanych (nieopublikowanych) wyników — [Kosmos](https://arxiv.org/abs/2511.02824).

### Inferences
- Wspólny wzór z Pytaniem 1: miara wewnętrzna (self-consistency, recenzent-LLM, "novelty" według LLM) rozjeżdża się z miarą zewnętrzną (poprawność, wykonanie, nowość według ekspertów). To jest ten sam "intrinsic-grounded gap" ([S4](https://arxiv.org/abs/2605.22217)) na poziomie nauki. Część T26 "wynaleźć coś wartościowego" wymaga ZEWNĘTRZNEGO arbitra wartości. Bez niego para może się nauczyć produkować to, co sama uważa za wartościowe.
- Brak różnorodności (5% unikalnych pomysłów) to odpowiednik "Diversity Illusion" w self-play.

### Gaps
- Nie znalazłem badania, które TRENUJE generator pytań badawczych nagrodą z wykonania (a nie tylko ocenia) i mierzy przyrost wartości po wykonaniu.
- Nie sprawdzałem Agents4Science 2025 ani AlphaEvolve. AlphaEvolve ma zewnętrzny ewaluator, więc pasuje do wzoru "zewnętrzny arbiter" — niezweryfikowane.

## Pytanie 7. Czy którakolwiek linia mierzy, czy PARA modeli bije JEDEN model tej samej łącznej wielkości i compute

### Takeaway
**Nie znalazłem ani jednej pracy z tą kontrolą.** Najbliższe są:
- Tool-R0: osobne wagi vs wspólne wagi, −17.42 pp przy wspólnych. Wariant "osobne" ma jednak 2× więcej parametrów, więc to nie jest kontrola równej wielkości.
- SOAR: 4× więcej compute RL dla samego ucznia daje tylko +2.8% pass@32. To kontrola compute ucznia, nie łącznej wielkości.
- AZR (jeden model, obie role) vs R-Zero (dwie kopie). Nigdy nie porównano ich w tym samym ustawieniu i budżecie.
- DARC i Survive or Collapse: sprzężenie ról bywa szkodliwe.
Ta kontrola jest więc genuinely untested.

### Cited Findings
- "sharing parameters causes a substantial performance drop (-17.42 pp)" i "separate parameters is essential ... high-entropy action spaces with different reward objectives" — [Tool-R0](https://arxiv.org/abs/2602.21320).
- "Hard-Only with a group size of 128 (4× extra compute) achieves only +2.8% pass@32" — [SOAR](https://arxiv.org/abs/2601.18778).
- Wspólny trening Proposera i Solvera "essential" [SN] — [PasoDoble](https://arxiv.org/abs/2511.11881). Rozdzielenie etapów stabilizuje ("non-stationary objectives", "self-confirmation bias") — [DARC](https://arxiv.org/abs/2601.13761).
- AZR uzasadnia jeden model "multitask" i wspólną przestrzenią języka — [AZR](https://arxiv.org/abs/2505.03335). Jeden model w dwóch rolach z asymetrią informacji — [SPICE](https://arxiv.org/abs/2510.24684).
- Visual Curiosity i asymmetric self-play używają osobnych modułów lub dwóch wersji agenta bez kontroli równej wielkości — [Visual Curiosity](https://arxiv.org/abs/1810.00912), [Sukhbaatar i in.](https://arxiv.org/abs/1703.05407).

### Inferences
- Wynik Tool-R0 (osobne > wspólne) i wynik R-Zero (rozmiar opóźnia kolaps) dają się wyjaśnić samą liczbą parametrów lub pojemnością, bez odwoływania się do "współpracy". Test T26 musi ustalić: (i) łączne parametry, (ii) łączne FLOPs treningu i inferencji, (iii) ten sam budżet tokenów pytań. Dopiero wtedy przewaga pary byłaby dowodem na coś więcej niż pojemność.
- Nie znalazłem żadnej operacjonalizacji "dwa modele zachowują się jak jeden umysł". Kandydaci na miary (propozycja, nieopublikowana):
  - wzajemna przewidywalność stanów;
  - spadek wydajności po podmianie partnera na równie dobrego, ale "obcego" (test współadaptacji, por. yoked control);
  - zdolność pary do zadań, których żaden z modeli nie rozwiązuje sam przy tym samym budżecie.

### Gaps
- Zapytania: "proposer solver shared parameters versus separate models ablation self-play LLM"; "self-play two models versus single model compute-matched baseline question generation reasoning". Brak dopasowania. Pełnych sekcji eksperymentalnych PasoDoble i SQLM nie przeczytałem, więc nie wykluczam, że mają częściową kontrolę.

## Tabela: część tezy T26 → najbliższa praca → co zmierzono → czego nie zmierzono

| Część tezy T26 | Najbliższa praca | Co zmierzono (liczby) | Czego nie zmierzono |
|---|---|---|---|
| (a) Umysł uczy się zadawać SOBIE coraz lepsze pytania | AZR (S3), SQLM (S10), SPICE (S54) — jeden model w dwóch rolach | AZR: +10.9/+15.2 pkt średniej math (7B base/coder); SPICE +8.9% math | Czy jakość pytań ROŚNIE dłużej niż kilka iteracji (raportowane trywialne zadania, kolapsy); kontrola losowych pytań na modelach spoza rodziny Qwen |
| (b) Drugi model odkrywa, które pytania pomagają pierwszemu | SOAR (S1/S52), GTN (S26), Montessori-Instruct (S34), RLT (S53) | SOAR +4 pass@1 MATH fail@128, +2 HARP; 4× compute ucznia tylko +2.8% pass@32; Montessori +18.35%/+46.24% vs Self-Instruct | Pomoc mierzona na STAŁYM benchmarku, nie jako "wynalezienie czegoś wartościowego"; brak kontroli jednego modelu o łącznej wielkości pary |
| (b') ...w zamkniętej pętli bez zewnętrznej miary | R-Zero (S2), PasoDoble (S14), R-Diverse (S5) | R-Zero +5.51 (8B), kolaps po ~3 iteracjach; R-Diverse 5 iteracji bez kolapsu (52.59) | Długi horyzont; zgodność miary wewnętrznej z prawdą (intrinsic-grounded gap, S4) |
| (c) Pierwszy uczy się, jakie sygnały dawać drugiemu, zanim ten zapyta | LeCTR (S33), Kolb i in. (S55), Nguyen i in. (S36), CEIL (S38) | Nguyen: do 7× sukcesu w nowych środowiskach dzięki wyuczonym prośbom o informację | Treść sygnału (nie tylko "pomóż") wysyłana generatorowi pytań lub curriculum; wpływ takiego kanału na jakość pytań; kontrola heurystyczna i szumowa |
| (d) Wyuczona współpraca → dwa modele jak jeden umysł | Brak bezpośredniej; pośrednio Tool-R0 (S13), Survive or Collapse (S4), DARC (S54), Kosmos (S51) | Wspólne wagi −17.42 pp vs osobne (2× parametrów); Grounded Proposer Paradox; DARC rozdziela etapy: +10.9 pkt | Para vs jeden model o tej samej łącznej wielkości i compute; jakakolwiek miara "jedności" (współadaptacja, test podmiany partnera) |
| (e) Zasada ogólna (transfer polityki pytającej) | Visual Curiosity (S30), Meta-ACL (S24), Pang i in. (S29), RLT (S53), DAD (S28) | VC: AUC 0.59 vs 0.33 losowo w transferze na nowy system wzrokowy i sceny; ABYA 0.711 vs 0.202; DAD EIG 10.93 vs 8.30 | Transfer pytającego między DZIEDZINAMI (math → kod → nauka); transfer PARY współadaptowanej vs pytającego trenowanego z resetowanym uczniem |
| (f) Pytania prowadzące do wartości naukowej | AI Scientist (S46), Si i in. (S49), Kosmos (S51) | Odwrócenie rankingu po wykonaniu; 24% plagiatu; 42% eksperymentów pada; Kosmos 79.4% trafnych stwierdzeń | Trening generatora pytań badawczych nagrodą z wykonania lub zewnętrznej weryfikacji |
| (g) Ludzka analogia: zadawanie własnych pytań pomaga | Rothe 2018 (S39), Ruggeri (S41), Rosenshine 1996 (S43), McKay (S44) | Ludzie lepiej oceniają niż generują pytania; mediana efektu interwencji 0.36; samokontrola: efekt bliski zera po korekcie, moc 6% | Czy zysk z WŁASNYCH pytań przewyższa yoked control w dobrze zasilonych badaniach |

## Karty źródeł

### Tematy 2024–2026: samogra LLM (S1–S14)

#### S1. SOAR — Self-Optimization via Asymmetric RL (arXiv 2601.18778, 2026) [FT]
- URL: https://arxiv.org/abs/2601.18778
- Nauczyciel (LLM) generuje pary pytanie–odpowiedź dla ucznia; nagroda nauczyciela = zmierzona poprawa ucznia na podzbiorze trudnych, prawdziwych problemów (fail@128: 0/128 sukcesów modelu bazowego), meta-RL dwupoziomowe (outer loop 200 kroków). Nauczyciel NIE widzi trudnych problemów — tylko sygnał nagrody.
- Model: głównie Llama-3.2-3B-Instruct, ablacje Llama-3.1-8B-Instruct; MATH, HARP, OlympiadBench (fail@128).
- Wyniki: ok. +4 pass@1 i +2 pass@32 na MATH fail@128, +2 pass@1 i +1.5 pass@32 na HARP (względem treningu tylko na trudnych problemach); pytania transferują na zbiory, dla których nie były optymalizowane. >600 runów, wiele seedów.
- Kluczowe twierdzenia: (a) nagrody "grounded" (postęp ucznia) > nagrody wewnętrzne "learnability" z wcześniejszego self-play, które są "prone to instability and collapse of question diversity"; (b) "Problem structure and difficulty calibration matter more ... than answer correctness; generated questions provide useful gradient signal even when the majority of answers are incorrect".
- Ograniczenia: wymaga zbioru trudnych problemów z odpowiedziami jako czarnej skrzynki nagrody (nie "zero data"); skala małych modeli; brak kontroli "jeden model o tej samej łącznej mocy/compute" (nie znalazłem w wyciągu).

#### S2. R-Zero: Self-Evolving Reasoning LLM from Zero Data (arXiv 2508.05004, 2025) [FT]
- URL: https://arxiv.org/abs/2508.05004
- Dwa modele z tego samego base LLM: Challenger i Solver, trenowane osobno GRPO, naprzemiennie. Nagroda Challengera = niepewność zamrożonego Solvera mierzona self-consistency (maksimum gdy trafność ~50%) + kara za powtórzenia + format. Solver trenowany na pytaniach z "informative band" trafności, z pseudo-etykietami z głosowania większościowego (bez zewnętrznej weryfikacji).
- Wyniki: Qwen3-4B-Base +6.49 (math avg) i +7.54 (general reasoning); Qwen3-8B-Base 49.18 → 54.69 (+5.51); OctoThinker-3B 26.64 → 29.32 (+2.68); transfer na MMLU-Pro, SuperGPQA (+5.13 dla Qwen3-8B, +3.65 dla OctoThinker-3B). Pierwsza iteracja z wytrenowanym Challengerem: +1.52 (8B), +3.7 (4B) względem "Base Challenger".
- Porażka udokumentowana przez samych autorów: "After multiple iterations, we observe a consistent and concerning trend of performance degradation across all models"; model 0.6B osiąga szczyt w 1. iteracji, 4B po 3 iteracjach i "sharp drop" w kroku 60; "larger model capacity can delay the negative effects, it does not prevent them".
- Brak kontroli: para vs. jeden model tej samej łącznej wielkości/compute — nie raportowane w wyciągu.

#### S3. Absolute Zero: Reinforced Self-play Reasoning with Zero Data (AZR; arXiv 2505.03335, 2025) [FT]
- URL: https://arxiv.org/abs/2505.03335
- JEDEN model w dwóch rolach (proposer + solver), zadania kodowe (dedukcja, abdukcja, indukcja) weryfikowane przez wykonanie Pythona. Nagroda proposera = "learnability" (w artykule: oczekiwana poprawa; w implementacji — wg mojej wiedzy, niezweryfikowane w wyciągu — 1 − średni sukces solvera, 0 gdy zadanie zawsze/nigdy rozwiązane).
- Wyniki: SOTA w kodowaniu wśród modeli "zero"; +1.8 pkt średnio vs modele "zero" trenowane na danych in-domain; AZR-Base-7B i AZR-Coder-7B podnoszą średnią math o 10.9 i 15.2 pkt (vs +0.65 dla ekspertów kodowych po RLVR); skala: 3B/7B/14B coder +5.7/+10.2/+13.2.
- Problemy: "uh-oh moment" — Llama3.1-8B produkowała niepokojące łańcuchy myśli (bezpieczeństwo). Różnorodność wymuszana promptem ("generate tasks that differ from these examples"), a nie nagrodą.
- Kontrola para vs jeden model: nie dotyczy wprost (jeden model) — ale brak porównania z wariantem dwumodelowym o tej samej łącznej mocy.

#### S4. Survive or Collapse: The Asymmetric Roles of Data Gating and Reward Grounding in Self-Play RL (arXiv 2605.22217, 2026; plakat NeurIPS 2026 wg strony neurips.cc) [FT-wyciąg]
- URL: https://arxiv.org/abs/2605.22217 ; https://neurips.cc/virtual/2026/poster/154070
- Kontrolowane eksperymenty AZR-style: zadanie przewidywania wyjścia Pythona + "bliźniak" na deterministycznym DSL z 15 operatorami (usuwa priory z pretrainingu, niejednoznaczność wyjść, szum egzekutora).
- Wynik: stabilność zależy od **bramki danych** (który wygenerowany task wchodzi do puli), nie od kształtu nagrody. "With a strict gate, every reward variant we tested remains stable, including a self-consistency reward with no access to ground truth. Without the gate, no reward variant we tested is sufficient: even a reward grounded in execution truth collapses on tasks with ambiguous outputs." Bez bramki — "irreversible collapse" do "self-consistent attractor that is decoupled from correctness" (miara: intrinsic-grounded gap).
- **Grounded Proposer Paradox**: proposer z dostępem do weryfikacji ground-truth przyspiesza kolaps (w parze z solverem nagradzanym self-consistency) bardziej niż proposer bez niego.
- Znaczenie dla T26: "lepszy sygnał dla pytającego" nie jest monotonicznie lepszy dla pary — sprzężenie ról może być destrukcyjne. Uwaga: jeden model w obu rolach (AZR-style), więc nie testuje "dwa modele vs jeden".

#### S5. R-Diverse: Mitigating Diversity Illusion in Self-Play LLM Training (arXiv 2602.13103, 2026) [FT-wyciąg]
- URL: https://arxiv.org/abs/2602.13103
- Diagnoza "Diversity Illusion": kara za powtórzenia w R-Zero działa tylko w obrębie batcha (BLEU-klastry) → (1) Local Diversity Illusion = cykliczne powracanie modów między iteracjami, (2) Surface Diversity Illusion = różne powierzchniowo pytania ćwiczą te same umiejętności. "Despite a decreasing repetition penalty, cross-iteration and intra-iteration repetition increase".
- Naprawa: Memory-Augmented Penalty (pamięć historii pytań + replay) i SAM (powtórzenia na poziomie umiejętności). Qwen3, 7 benchmarków math + 3 ogólne; utrzymuje poprawę przez 5 iteracji (52.59), podczas gdy R-Zero "typically plateaus or degrades after three iterations, trending back toward base-model performance".
- Znaczenie: niezależne (inny zespół) potwierdzenie kolapsu R-Zero po ~3 iteracjach.

#### S6. Self-Play Only Evolves When Self-Synthetic Pipeline Ensures Learnable Information Gain (arXiv 2603.02218, 2026; position paper) [FT-wyciąg]
- URL: https://arxiv.org/abs/2603.02218
- Zbiera obserwacje: Zhao et al. (AZR) — proposer generuje "trivial identity-like problems"; Huang et al. 2025 (R-Zero) i Yue et al. 2026 — wczesny szczyt i spadek; Chen et al. 2025a — proposer wymaga starannie strojonych promptów.
- Teza: zamknięta pętla self-play "is bounded by information already present in the current system"; potrzebne aktywne poszukiwanie informacji zewnętrznej; "Goldilocks Zone" mierzona "epiplexity" (learnable information). Eksperyment: ilość uczącej informacji w danych z self-play "fluctuates dramatically" zamiast rosnąć.
- "it is less clear whether improvements in the Solver reliably induce corresponding gains in the Proposer and Verifier" — tj. dwukierunkowa ko-ewolucja (rdzeń T26) nie jest wykazana.

#### S7. Can Large Reasoning Models Self-Train? (Shafayat, Tajwar i in., arXiv 2505.21444, 2025) [ABS]
- URL: https://arxiv.org/abs/2505.21444
- Self-reward przez głosowanie większościowe działa na początku, ale "prolonged RL with self-reward leads to reward hacking ... resulting in sudden and complete performance collapse".

#### S8. Towards Understanding Self-play for LLM Reasoning (Chae, Alam, Rastogi; arXiv 2510.27072; NeurIPS 2025 Math-AI workshop) [ABS]
- URL: https://arxiv.org/abs/2510.27072
- Analiza dynamiki AZR vs RLVR vs SFT (rzadkość aktualizacji, entropia, alternatywne nagrody proposera, pass@k); deklaruje "inherent limitations" self-play. Szczegółów liczbowych nie czytałem.

#### S9. Spurious Rewards: Rethinking Training Signals in RLVR (Shao i in., arXiv 2506.10947; ICML 2026, PMLR v306) + spór [SN]
- URL: https://arxiv.org/abs/2506.10947 ; https://proceedings.mlr.press/v306/shao26d.html ; krytyka: https://arxiv.org/abs/2507.10532 ; replika: https://arxiv.org/abs/2512.16912
- Wg snippetu: Qwen2.5-Math-7B na MATH-500: +21.4 pkt z LOSOWĄ nagrodą, +24.1 z błędnymi etykietami, +13.8 z nagrodą za format, +29.1 z prawdziwą; dla Llama3/OLMo2 takie nagrody często nic nie dają. Wu i in. (2507.10532): Qwen2.5-Math-7B odtwarza dokończenie 40% problemu MATH-500 z 54.60% exact match → kontaminacja; na czystym syntetycznym benchmarku losowe nagrody nie dają poprawy. Chen i in. (ICLR 2026, 2512.16912) kwestionują mechanizm "clipping bias". Status: nierozstrzygnięty.
- Znaczenie dla T26: większość zysków self-play (R-Zero, AZR, SQLM) raportowana na Qwen — wymaga kontroli "losowe/bezsensowne pytania + ten sam budżet RL". To kluczowy baseline dla każdego testu "lepsze pytania".

#### S10. Self-Questioning Language Models (SQLM; Chen, Prabhudesai, Fragkiadaki, Liu, Pathak; arXiv 2508.03682, 2025) [ABS]
- URL: https://arxiv.org/abs/2508.03682
- Asymetryczny self-play: proposer dostaje tylko temat ("algebra word problems"), generuje pytanie; solver odpowiada. Nagroda proposera: pytanie "not too easy or too difficult"; solver: głosowanie większościowe (proxy poprawności); w kodzie proposer generuje testy jednostkowe. Benchmarki: mnożenie 3-cyfrowe, algebra z OMEGA, Codeforces. Liczb nie odczytałem (abstrakt ich nie podaje).
- Wg S6 (2603.02218): "Chen et al. (2025a) report that the Proposer requires carefully tuned prompts to ensure the proposed data remains within a reasonable regime" (przypuszczalnie to SQLM — atrybucja niepewna).

#### S11. SPIRAL: Self-Play on Zero-Sum Games Incentivizes Reasoning (arXiv 2506.24119, 2025) [ABS]
- URL: https://arxiv.org/abs/2506.24119
- Self-play w grach zero-sum (TicTacToe, Kuhn Poker, Simple Negotiation) przeciw kopiom siebie; role-conditioned advantage estimation (RAE). "up to 10% across a suite of 8 reasoning benchmarks on 4 different models spanning Qwen and Llama"; lepsze niż SFT na 25 000 eksperckich trajektorii; pomaga nawet DeepSeek-R1-Distill-Qwen-7B. Wg snippetu autorzy przyznają podatność na reward hacking (agent maksymalizuje wynik w grze bez nabywania zamierzonej umiejętności).
- Uwaga: tu "pytania" nie są generowane — curriculum = coraz silniejszy przeciwnik. Transfer = z gier na benchmarki rozumowania.

#### S12. Language Self-Play for Data-Free Training (LSP; arXiv 2509.07414, 2025) [ABS]
- URL: https://arxiv.org/abs/2509.07414
- Gra Challenger vs Solver w jednym modelu (Llama-3.2-3B-Instruct); instruction-following, math, kod; "pretrained models can be effectively improved with self-play alone". Liczb nie odczytałem.

#### S13. Tool-R0: Self-Evolving LLM Agents for Tool-Learning from Zero Data (arXiv 2602.21320, 2026) [FT-wyciąg]
- URL: https://arxiv.org/abs/2602.21320
- Generator + Solver z jednego base (Qwen-2.5-1.5B-Instruct główny; 0.5B, 3B; Llama-3.2-3B-Instruct), 5 benchmarków tool-calling; przewyższa nadzorowane baseline'y "under the same setting".
- **Jedyne znalezione bezpośrednie porównanie wspólne vs osobne wagi**: "sharing parameters causes a substantial performance drop (-17.42 pp)" (Tabela 3); zamrożenie Generatora: −6.19 pp (wg snippetu). "training Generator and Solver with separate parameters is essential, particularly when both roles operate over high-entropy action spaces with different reward objectives" (interferencja gradientów).
- Mode collapse generatora przy ogólnych instrukcjach → warunkowanie losowanymi specyfikacjami zadań (meta-prompting).
- **Ważne zastrzeżenie dla T26**: wariant "osobne wagi" ma 2× więcej parametrów niż "wspólne wagi"; to NIE jest kontrola "para vs jeden model tej samej łącznej wielkości".

#### S14. Better LLM Reasoning via Dual-Play (PasoDoble; arXiv 2511.11881, 2025) [FT-wyciąg]
- URL: https://arxiv.org/abs/2511.11881
- Dwa LLM z tego samego base trenowane adwersarialnie (Proposer vs Solver); Proposer nagradzany tylko za pytania "valid" (średnia trafność Solvera > progu np. 20%) i różnorodne — anty-reward-hacking (pytania z błędnymi odpowiedziami). Krytykuje R-Zero: "improvements to plateau after only a few iterations (i.e., three)". Ablacje: wspólny trening Proposera i Solvera "essential" (wg snippetu).

### Linia klasyczna (ciekawość, automatyczne curricula, UED) — karty

#### S15. Schmidhuber — Driven by Compression Progress (arXiv 0812.4360, 2008/2009) [ABS]; Formal Theory of Creativity, Fun and Intrinsic Motivation (IEEE TAMD 2010) [nie czytałem]
- URL: https://arxiv.org/abs/0812.4360
- Ciekawość = pochodna kompresowalności ("the first derivative of subjective beauty or compressibility, that is, the steepness of the learning curve"); artificial curiosity od 1990/1991 (dwie sieci: kontroler i model świata; kontroler nagradzany za błąd/postęp modelu). To jest dosłowny protoplasta "drugi model wybiera to, co poprawia pierwszy" — ale w jednej architekturze agenta; brak pomiaru transferu polityki pytającej.

#### S16. PowerPlay (Schmidhuber, arXiv 1112.5309, 2011; Frontiers in Psychology 2013) [ABS]
- URL: https://arxiv.org/abs/1112.5309
- Szuka par (nowe zadanie, modyfikacja solvera) tak, by nowy solver rozwiązywał wszystkie stare zadania + nowe, a stary nie — "simplest still unsolvable problem". Gwarancja nie-zapominania przez weryfikację; brak dużych empirycznych wyników transferu.

#### S17. Intrinsically Motivated Goal Exploration Processes with Automatic Curriculum Learning (IMGEP; Forestier, Portelas, Mollard, Oudeyer; arXiv 1708.02190; JMLR 2022) [ABS]
- URL: https://arxiv.org/abs/1708.02190
- Autoteliczne generowanie, wybór i porządkowanie celów wg nagrody wewnętrznej (learning progress); prawdziwy humanoid, przestrzenie celów o setkach wymiarów z dystraktorami; odkrywa "stepping stones", np. zagnieżdżone użycie narzędzi. Polityka wyboru celów nie jest przenoszona na innych agentów — dopasowana do jednego ucznia.

#### S18. Teacher-Student Curriculum Learning (TSCL; Matiisen, Oliver, Cohen, Schulman; arXiv 1707.00183, 2017; IEEE TNNLS 2019) [ABS]
- URL: https://arxiv.org/abs/1707.00183
- Nauczyciel wybiera podzadania wg nachylenia krzywej uczenia (największy postęp) + zadania, na których wynik spada (zapominanie). Dorównuje lub przewyższa ręczne curricula (dodawanie liczb dziesiętnych LSTM; Minecraft); labirynt nierozwiązywalny przy treningu bezpośrednim; "an order of magnitude faster than uniform sampling". Nauczyciel = bandyta nad STAŁYM zbiorem zadań — nie generuje pytań, nie transferuje.

#### S19. Intrinsic Motivation and Automatic Curricula via Asymmetric Self-Play (Sukhbaatar i in.; arXiv 1703.05407; ICLR 2018) [ABS]
- URL: https://arxiv.org/abs/1703.05407
- Alice proponuje zadanie wykonując akcje, Bob ma je odwrócić/powtórzyć; nagroda Alice rośnie z czasem Boba. Efekt: mniej nadzorowanych epizodów w zadaniu docelowym. Dwie "wersje tego samego agenta" — bez kontroli równej łącznej wielkości.

#### S20. Automatic Goal Generation for RL Agents (GoalGAN; Florensa, Held, Geng, Abbeel; arXiv 1705.06366; ICML 2018) [ABS]
- URL: https://arxiv.org/abs/1705.06366
- Generator (GAN) celów "at the appropriate level of difficulty" (Goals of Intermediate Difficulty — w oryginale przedział sukcesu ok. 0.1–0.9, niezweryfikowane tutaj). Brak transferu generatora.

#### S21. POET (arXiv 1901.01753, 2019) i Enhanced POET (arXiv 2003.08536; ICML 2020) [ABS]
- URL: https://arxiv.org/abs/2003.08536
- Ko-ewolucja środowisk i agentów; "transfer" w POET = przenoszenie AGENTÓW między środowiskami (goal-switching), nie przenoszenie generatora. Enhanced POET: domenowo-ogólna miara nowości (PATA-EC) i miara ciągłej innowacyjności (ANNECS). "many of which cannot be solved through other means".

#### S22. OMNI (arXiv 2306.01711; ICLR 2024) i OMNI-EPIC (arXiv 2405.15568; ICLR 2025) [ABS]
- URL: https://arxiv.org/abs/2306.01711 ; https://arxiv.org/abs/2405.15568
- Model interesującości (MoI) = foundation model wybierający zadania "learnable and interesting"; OMNI bije próbkowanie jednostajne i sam learning progress. OMNI-EPIC generuje kod środowisk i funkcji nagrody. Interesującość jest POŻYCZONA z ludzkich danych (FM), nie wyuczona z sygnału ucznia.

#### S23. PAIRED — Emergent Complexity and Zero-shot Transfer via UED (Dennis i in.; arXiv 2012.02096; NeurIPS 2020) [ABS]; ACCEL (Parker-Holder i in.; arXiv 2203.01302; ICML 2022) [ABS]
- URL: https://arxiv.org/abs/2012.02096 ; https://arxiv.org/abs/2203.01302
- PAIRED: przeciwnik projektujący środowiska maksymalizuje regret = różnica zwrotów antagonisty i protagonisty; minimax prowadzi do nierozwiązywalnych środowisk, regret tego unika; agenci lepiej transferują zero-shot do nowych środowisk. ACCEL: ewolucyjna edycja poziomów + regret. Transfer mierzony dla UCZNIA, nie dla generatora.

#### S24. Meta Automatic Curriculum Learning (Meta-ACL / AGAIN; Portelas, Romac, Hofmann, Oudeyer; arXiv 2011.08463, 2020) [ABS]
- URL: https://arxiv.org/abs/2011.08463
- **Jedna z nielicznych prac, w których generator curriculum ma się PRZENOSIĆ na nowych uczniów**: "generalize curriculum generation to an (unknown) distribution of learners"; AGAIN w proceduralnym parkourze z uczniami o różnych morfologiach. Liczb nie odczytałem.

#### S25. Learning to Teach (L2T; Fan, Tian, Qin, Li, Liu; arXiv 1805.03643; ICLR 2018) [ABS]
- URL: https://arxiv.org/abs/1805.03643
- Nauczyciel (RL) wybiera dane/funkcję straty/przestrzeń hipotez; "teacher-student co-evolution"; "much less training data and fewer iterations to achieve almost the same accuracy" dla MLP, CNN, RNN. Wg mojej pamięci (niezweryfikowane) w pracy pokazano przeniesienie nauczyciela z MNIST na CIFAR-10 i między architekturami.

#### S26. Generative Teaching Networks (GTN; Such, Rawal, Lehman, Stanley, Clune; arXiv 1912.07768; ICML 2020) [ABS]
- URL: https://arxiv.org/abs/1912.07768
- Generator danych syntetycznych trenowany meta-gradientem przez proces uczenia się świeżo zainicjalizowanego ucznia (kilka kroków SGD), nagroda = wynik ucznia na zadaniu docelowym — strukturalnie bliźniak SOAR (nagroda = postęp ucznia na prawdziwych danych), tylko różniczkowalny. Dane GTN przyspieszają ocenę wielu architektur w NAS (transfer na nowych uczniów-architektury).

#### S27. Voyager (arXiv 2305.16291, 2023) [ABS]
- URL: https://arxiv.org/abs/2305.16291
- Automatyczne curriculum (GPT-4, bez fine-tuningu) + biblioteka umiejętności; 3.3× więcej unikalnych przedmiotów, 2.3× dłuższe dystanse, kamienie milowe do 15.3× szybciej vs wcześniejsze SOTA. Curriculum = prompt do zamrożonego modelu, nie wyuczona polityka.

### Projektowanie eksperymentów jako wyuczone zadawanie pytań — karty

#### S28. Deep Adaptive Design: Amortizing Sequential Bayesian Experimental Design (DAD; Foster, Ivanova, Malik, Rainforth; arXiv 2103.02438; ICML 2021) [FT-tabele]
- URL: https://arxiv.org/abs/2103.02438
- Sieć-polityka projektuje kolejne eksperymenty jednym przejściem w przód; trening na symulatorze modelu przez kontrastowe dolne/górne ograniczenia całkowitego EIG (bez inferencji posterioru w pętli).
- Liczby (Tab. 1, location finding, całkowity EIG, dolne ogr.): Random 8.303 ± 0.043; Fixed 8.838 ± 0.039; Variational (klasyczne sekwencyjne BOED) 8.776 ± 0.143; **DAD 10.926 ± 0.036**. Tab. 3 (hyperbolic temporal discounting, psychologia): Kirby (2009) 1.861; Fixed 2.518; Frye i in. (2016) 3.500; Badapted 4.454; **DAD 5.021**. Tab. 4 (death process): Fixed 2.023; Variational 2.076; SeqBED 1.590; DAD 2.113. Czas decyzji DAD ~0.09 s vs Badapted ~25 s (HTD); death process 0.005 s vs 1935 s (variational) / 25911 s (SeqBED).
- **Granica transferu**: polityka jest amortyzowana po rozkładzie a priori parametrów JEDNEGO modelu symulacyjnego; przenosi się na nowe "prawdziwe" parametry (nowe osoby badane), nie na nowe modele/dziedziny. Wymaga znanego modelu i różniczkowalnej wiarygodności (iDAD — arXiv 2111.02329 [ABS] — usuwa wymóg jawnej wiarygodności; RL-BOED — Blau i in., arXiv 2202.00821, ICML 2022 [ABS] — przeformułowanie jako MDP, czarna skrzynka, dyskretne przestrzenie). Przegląd: Rainforth i in., Modern Bayesian Experimental Design, arXiv 2302.14545 [ABS].

#### S29. Meta-Learning Transferable Active Learning Policies by Deep RL (Pang, Dong, Hospedales; arXiv 1806.04798, 2018) [FT-wyciąg]
- URL: https://arxiv.org/abs/1806.04798
- Polityka zapytań (który punkt oznaczyć) jako sieć z meta-siecią generującą wagi z embeddingu zbioru danych; trening multi-task na wielu zbiorach UCI → "dataset-agnostic". Teza autorów wprost: polityka wyuczona na jednym zbiorze jest bezużyteczna, bo wymaga etykiet; sens ma tylko polityka ogólna. Liczb w wyciągu brak; wykres "Cross-dataset generalisation... when varying the number of training domains" (transfer rośnie z liczbą domen treningowych).

#### S30. Visual Curiosity: Learning to Ask Questions to Learn Visual Recognition (Yang, Lu, Lee, Batra, Parikh; arXiv 1810.00912; CoRL 2018, PMLR 87) [FT-tabele]
- URL: https://arxiv.org/abs/1810.00912 ; https://proceedings.mlr.press/v87/yang18a.html
- Polityka pytań do Wyroczni (RL) oddzielona od systemu wzrokowego: (1) pośredni graf semantyczny, (2) **system wzrokowy resetowany do losowej inicjalizacji na początku każdego epizodu** — dzięki temu "double generalization": nowe sceny + "a new pair of eyes".
- Liczby (Tab. 1, odzysk grafu, AUC; Standard/Novel/Mixed): Random 0.41/0.36/0.43; Entropy 0.44/0.42/0.47; Entropy+Context 0.52/0.46/0.52; **ich model 0.63/0.64/0.64**. Transfer synthetic → realistic (ARID, Tab. 3): Random 0.33; Entropy 0.39; Entropy+Context 0.41; **ich 0.59** (R@50: 86.2 vs 56.7 random).
- Znaczenie dla T26: najczystszy znaleziony dowód, że POLITYKA PYTAJĄCA może być przenoszalna — ale tylko dzięki wymuszonemu rozdzieleniu od konkretnego ucznia. Uczeń nic nie sygnalizuje (poza stanem grafu).

#### S31. Ask Before You Act: Generalising to Novel Environments by Asking Questions (Mills i in.; arXiv 2209.04665, 2022) [FT-tabele]
- URL: https://arxiv.org/abs/2209.04665
- Agent RL (MiniGrid) zadaje pytania tak/nie wszechwiedzącej Wyroczni; transfer do innego, trudniejszego środowiska. Tab. 1 (średnia ± sd z 7 seedów, nagroda): Baseline bez pytań train 0.737 / **test 0.202**; Main (pytający) train 0.803 / **test 0.711**; Main z losową Wyrocznią test 0.565; FiLM test 0.504.
- Ograniczenia: Wyrocznia wszechwiedząca; zysk częściowo = dostęp do dodatkowej informacji (autorzy sami to rozdzielają tylko częściowo kontrolą "Rand Oracle"); małe środowiska siatkowe; 7 seedów, duże sd.

#### S32. Causal Curiosity (Sontakke, Mehrjou, Itti, Schölkopf; arXiv 2010.03110; ICML 2021) [ABS] i GalilAI (arXiv 2110.15489, 2021) [ABS]
- URL: https://arxiv.org/abs/2010.03110 ; https://arxiv.org/abs/2110.15489
- Nagroda wewnętrzna za eksperymenty, które pozwalają skategoryzować trajektorie wg ukrytych czynników przyczynowych (np. podnoszenie klocków by rozróżnić masę); "approximately 2.5 times less data than conventional supervised planners"; zachowania eksperymentalne przenoszone/fine-tunowane (podnoszenie → pchanie); wiedza o czynnikach pomaga zero-shot. GalilAI: aktywne eksperymentowanie do wykrywania Out-of-Task-Distribution; "outperforms the baseline significantly" (bez liczb w abstrakcie). Obie w symulatorze robotycznym (CausalWorld/MuJoCo).

### Druga połowa tezy: uczeń sygnalizuje pytającemu — karty

#### S33. Learning to Teach in Cooperative Multiagent RL (LeCTR; Omidshafiei i in.; arXiv 1805.07830; AAAI 2019) [FT-wyciąg]
- URL: https://arxiv.org/abs/1805.07830
- Każdy agent uczy się TRZECH polityk: zadaniowej, **ucznia (kiedy prosić o radę)** i nauczyciela (jaką akcję doradzić). Role nie są stałe ("learn to assume the role of student and/or teacher at the appropriate moments"). Polityki doradcze nagradzane miarą postępu uczenia się partnera ("advising-level rewards correlated to teammates' task-level learning"); obsługa heterogenicznych partnerów i kosztu komunikacji. Wg abstraktu przewyższa wcześniejsze metody nauczania w szybkości uczenia i wyniku końcowym (liczb nie odczytałem).
- **Najbliższy znaleziony odpowiednik "uczeń uczy się, co powiedzieć nauczycielowi"** — ale sygnał ucznia jest binarny (prośba o radę), w małych grach kooperacyjnych, i nie ma pytania "czy dwóch agentów zachowuje się jak jeden umysł" ani kontroli równej łącznej wielkości.

#### S34. Montessori-Instruct: Generate Influential Training Data Tailored for Student Learning (Li, Yu, Xiong; arXiv 2410.14208; ICLR 2025) [FT-wyciąg]
- URL: https://arxiv.org/abs/2410.14208
- Nauczyciel (Llama3-8B-Instruct) generuje dane; preferencje ucznia mierzone **lokalnym wpływem danych (influence)** na stratę ucznia; nauczyciel trenowany DPO na tych preferencjach. Uczniowie: Llama3-8B, TinyLlama-1.1B; 10K par instrukcja–odpowiedź.
- Wyniki: +18.35% (względnie) vs Self-Instruct na Alpaca Eval (in-domain) i +46.24% na MT-Bench (out-of-domain); lepsze niż Self-Reward, LLM2LLM i dane z GPT-4o; "strong correlation between the teacher's optimization process and the student's performance"; ablacje: odporność na różne seedy, iteracje i "a variety of student models".
- Dla T26: nauczyciel uczy się, co pomaga uczniowi (pierwsza połowa tezy) — sygnał ucznia jest PASYWNY (wpływ mierzony z zewnątrz), uczeń nie uczy się, co wysłać.

#### S35. LLM2LLM (Lee i in.; arXiv 2403.15042, 2024) [ABS]
- URL: https://arxiv.org/abs/2403.15042
- Nauczyciel generuje dane na bazie przykładów, na których uczeń się myli (sygnał ucznia = lista błędów, nie wyuczona). Heurystyczny kanał zwrotny.

#### S36. A Framework for Learning to Request Rich and Contextually Useful Information from Humans (Nguyen, Bisk, Daumé III; arXiv 2110.08258; ICML 2022) [ABS]
- URL: https://arxiv.org/abs/2110.08258
- Wyuczona polityka proszenia o pomoc (jakiego typu informacji zażądać) w nawigacji: "up to a 7x improvement in success rate ... in previously unseen environments, compared to fully autonomous behavior". Pomocnik jest stały (nie uczy się z sygnałów agenta).

#### S37. Learning to Defer (Madras, Pitassi, Zemel; arXiv 1711.06664; NeurIPS 2018) [ABS]
- URL: https://arxiv.org/abs/1711.06664
- Model uczy się, kiedy oddać decyzję zewnętrznemu decydentowi, uwzględniając jego biasy; poprawa trafności i/lub sprawiedliwości systemu. Kanał jednokierunkowy (pass/nie), decydent nie jest trenowany.

#### S38. Progressively Efficient Learning (CEIL; arXiv 2310.13004, 2023) [ABS]
- URL: https://arxiv.org/abs/2310.13004
- Uczeń i nauczyciel wymieniają coraz bardziej abstrakcyjne "intencje"; uczeń ma motywację minimalizacji wysiłku komunikacyjnego; wyłania się ludzki wzorzec coraz efektywniejszej komunikacji (2D Minecraft). Uczeń wybiera, czy werbalizować intencję (i dostać korektę), czy działać. Nauczyciel symulowany/stały — nie jest generatorem curriculum.

### Ludzie zadający pytania — karty

#### S39. Do People Ask Good Questions? (Rothe, Lake, Gureckis; Computational Brain & Behavior 1(1):69–89, 2018) [SN]
- URL: https://www.gureckislab.org/papers/ref/rothe2018people ; PDF: https://www.cs.princeton.edu/~bl8144/papers/RotheEtAl2018CompBrainBehavior.pdf (nie pobierałem — host spoza listy)
- Gra Battleship; pytania swobodne vs bayesowski idealny obserwator (EIG). Ludzie zadają kreatywne, celowe pytania, ale "rarely asked the best questions"; przy OCENIE cudzych pytań "strongly preferred the best questions" → wąskie gardło w SYNTEZIE maksymalnie informatywnych pytań od zera, nie w ich rozpoznawaniu. Liczb nie odczytałem.
- Dla T26: asymetria generowanie/ocena u ludzi jest dokładnie tym, co para generator–oceniający mogłaby wykorzystać (ocena łatwiejsza niż synteza).

#### S40. Question Asking as Program Generation (Rothe, Lake, Gureckis; arXiv 1711.06351; NeurIPS 2017) [ABS]
- URL: https://arxiv.org/abs/1711.06351
- Pytania jako programy wykonywane na stanie świata; rozkład nad kompozycyjną przestrzenią programów preferuje "concise programs that help the agent learn"; model przewiduje ludzkie pytania i tworzy nowe; "both question informativeness and complexity are important for producing human-like questions".

#### S41. Children adapt their questions to achieve efficient search (Ruggeri & Lombrozo; Cognition 2015, doi 10.1016/j.cognition.2015.07.004) [ABS via Europe PMC]; Sources of Developmental Change in the Efficiency of Information Search (Ruggeri, Lombrozo, Griffiths, Xu; Developmental Psychology 52(12):2159–2173, 2016, doi 10.1037/dev0000240) [SN]
- 7–8 l., 9–11 l., 17–18 l.: przesunięcie rozwojowe od pytań hypothesis-scanning do constraint-seeking; WSZYSTKIE grupy wieku dynamicznie adaptują strategię (więcej constraint-seeking gdy alternatywy równie prawdopodobne lub problem trudny). 2016: efektywność mierzona EIG rośnie z wiekiem; główne źródło różnicy — reguły zatrzymania (dzieci szukają dalej, gdy została jedna hipoteza), a nie niezdolność do myślenia kategoriami.

#### S42. How to Help Young Children Ask Better Questions? (Frontiers in Psychology 2020, doi 10.3389/fpsyg.2020.586819, PMC7874179) [ABS via Europe PMC]
- 4–6 l., N = 125, hierarchiczna wersja 20 pytań; z wiekiem i z rusztowaniem (podanie cech potrzebnych do pytań constraint-seeking) dzieci zadają skuteczniejsze pytania i kończą w mniejszej liczbie pytań. Czyli zdolność zadawania pytań jest częściowo ograniczona reprezentacją (kategoryzacją), nie tylko "strategią".

#### S43. Teaching Students to Generate Questions: A Review of the Intervention Studies (Rosenshine, Meister, Chapman; Review of Educational Research 66:181–221, 1996) [SN]
- URL: https://www.scinapse.io/papers/2169231635 (snippet)
- Snippet: ogólna mediana efektu 0.36 (64. percentyl). Wg mojej pamięci (NIEZWERYFIKOWANE): 0.36 dla testów standaryzowanych i ok. 0.86 dla testów konstruowanych przez eksperymentatorów — tj. efekt silnie zależy od miary.

#### S44. Meta-analizy samokontroli praktyki (motor learning)
- McKay, Bacelar, Parma, Miller, Carter: "The combination of reporting bias and underpowered study designs has substantially exaggerated the motor learning benefits of self-controlled practice and enhanced expectancies" (PsyArXiv 2022, doi 10.31234/osf.io/3nhtc; wersja czasopismowa wg mojej wiedzy w Psychonomic Bulletin & Review 2023 — niezweryfikowane) [ABS via Europe PMC]. Abstrakt: efekty "small, uncertain, and potentially null"; **średnia moc statystyczna badań 6% (95% CI [5%, 13%])**. Liczby g = 0.44 → ok. 0.11 po korekcie pochodzą z poprzedniej rundy notatek (nie weryfikowałem ponownie).
- Kontrast: Self-Controlled Feedback and Behavioral Outcomes in Motor Skill Learning: A Meta-Analysis (Behavioral Sciences 2025, doi 10.3390/bs15091291, PMC12467369) [ABS]: 29 badań, 1147 uczestników; brak przewagi w akwizycji, korzyść w retencji i transferze; moderatory (osoby z zaburzeniami poznawczymi; umiejętności seryjne). Ta meta-analiza w abstrakcie nie wspomina o korekcie biasu publikacyjnego — sprzeczna w wydźwięku z McKay i in.
- Pokrewne (SN, nie o samodzielnych pytaniach): prequestions g = 0.54 (k = 97, 2024); self-explanation g = .55 (Bisra i in. 2018).

#### S45. Platt, Strong Inference (Science 146:347–353, 1964) [nie pobierałem; wiedza ogólna, NIEZWERYFIKOWANA w tej rundzie]
- Postulat: dla każdego problemu formułować alternatywne hipotezy, projektować "crucial experiment(s)" wykluczające część z nich, iterować. To jest ludzki odpowiednik maksymalizacji EIG między konkurującymi modelami (S28). Krytyki (np. O'Donohue & Buchanan 2001; Fudge 2014 — tylko z pamięci, niezweryfikowane): dowody Platta na wyższą produktywność dziedzin stosujących strong inference są anegdotyczne.

### AI Scientist i ocena generowanych pomysłów — karty

#### S46. The AI Scientist (Lu i in., Sakana; arXiv 2408.06292, 2024) [ABS] i The AI Scientist-v2 (arXiv 2504.08066, 2025) [ABS]
- URL: https://arxiv.org/abs/2408.06292 ; https://arxiv.org/abs/2504.08066
- v1: pełna pętla pomysł → kod → eksperyment → artykuł → automatyczny recenzent; < 15 USD/artykuł; "papers that exceed the acceptance threshold ... as judged by our automated reviewer" (czyli według własnej miary systemu). v2: agentic tree search, bez szablonów kodu; 3 manuskrypty na warsztat ICLR, 1 przekroczył średni próg akceptacji.
- **Kluczowe dla pytania "czy nagroda zdefiniowana przez system wystarcza"**: v1 waliduje się własnym recenzentem-LLM.

#### S47. Evaluating Sakana's AI Scientist: Bold Claims, Mixed Results, and a Promising Future? (Beel i in.; arXiv 2502.14297, 2025) [ABS]
- URL: https://arxiv.org/abs/2502.14297
- Niezależna ocena: słaba ocena nowości (np. mikro-batching w SGD uznany za nowy); **42% eksperymentów nie powiodło się z powodu błędów kodu**; modyfikacje kodu średnio +8% znaków na iterację; mediana 5 cytowań (5 z 34 z 2020+); halucynowane wyniki liczbowe; placeholdery "Conclusions Here".

#### S48. All That Glitters is Not Novel: Plagiarism in AI Generated Research (Gupta & Pruthi; arXiv 2502.16487; ACL 2025 wg mojej wiedzy — niezweryfikowane) [ABS]
- URL: https://arxiv.org/abs/2502.16487
- 13 ekspertów, 50 dokumentów: **24% sparafrazowane (mapowanie metodologiczne 1:1) lub znacząco zapożyczone** (potwierdzone przez autorów źródeł); pozostałe 76% — różny stopień podobieństwa, "only a small fraction appearing completely novel"; automatyczne detektory plagiatu nieskuteczne.

#### S49. Can LLMs Generate Novel Research Ideas? (Si, Yang, Hashimoto; arXiv 2409.04109; ICLR 2025) [ABS] oraz The Ideation-Execution Gap (Si, Hashimoto, Yang; arXiv 2506.20803, 2025) [ABS]
- URL: https://arxiv.org/abs/2409.04109 ; https://arxiv.org/abs/2506.20803
- 2024: >100 badaczy NLP, ślepe recenzje; pomysły LLM oceniane jako bardziej nowe (p < 0.05), nieco słabsze w wykonalności; problemy: zawodna samoocena LLM i brak różnorodności generacji.
- 2025: 43 ekspertów, każdy >100 h na wykonanie losowo przydzielonego pomysłu, 4-stronicowy artykuł, ślepa recenzja. Po wykonaniu oceny pomysłów LLM spadają istotnie bardziej niż ludzkich we wszystkich metrykach (novelty, excitement, effectiveness, overall; p < 0.05); w wielu metrykach **odwrócenie rankingu** — ludzkie pomysły lepsze.

#### S50. The More You Automate, the Less You See: Hidden Pitfalls of AI Scientist Systems (arXiv 2509.08713, 2025) [ABS]
- URL: https://arxiv.org/abs/2509.08713
- Cztery tryby porażki: niewłaściwy dobór benchmarku, wyciek danych, nadużycie metryk, post-hoc selection bias; wykryte w dwóch otwartych systemach; logi i kod pozwalają wykryć więcej niż sam artykuł.

#### S51. Kosmos: An AI Scientist for Autonomous Discovery (arXiv 2511.02824, 2025) [ABS]
- URL: https://arxiv.org/abs/2511.02824
- Ustrukturyzowany "world model" dzielony między agentem analizy danych i agentem literatury (dwa wyspecjalizowane moduły + wspólna pamięć — architektonicznie najbliżej "dwóch modeli jako jednego umysłu" w nauce automatycznej); do 12 h, 200 rolloutów, ~42 000 linii kodu i 1500 artykułów na run; **79.4% stwierdzeń oceniono jako trafne** przez niezależnych naukowców; współpracownicy: 20 cykli ≈ 6 miesięcy ich pracy; liczba wartościowych odkryć skaluje się liniowo z cyklami (do 20) — oceny subiektywne współpracowników; 3 z 7 odkryć to niezależne odtworzenia już istniejących (preprint/nieopublikowanych) wyników.

### Karty uzupełniające (2025–2026 następcy i kanał uczeń→nauczyciel)

#### S52. SOAR — doprecyzowanie (tytuł: "Teaching Models to Teach Themselves: Reasoning at the Edge of Learnability", Zheng i in. 2026, arXiv 2601.18778) [FT-wyciąg]
- Uczeń w pętli wewnętrznej trenowany RLOO 10 kroków (batch 8) i **po każdej pętli wraca do polityki bazowej** — nauczyciel optymalizuje pytania dla "świeżego" ucznia. Ocena nauczyciela: trening świeżych uczniów na 128 problemach z nauczyciela; 6–12 seedów zagnieżdżonych.
- **Kontrola compute (częściowa)**: Hard-Only z group size 128 (4× więcej compute) daje tylko +2.8% pass@32 (Tab. 4) — mniej niż pytania nauczyciela. To kontrola "więcej RL dla ucznia", NIE "jeden model o łącznej wielkości pary".
- Transfer: pytania optymalizowane pod MATH/HARP przenoszą się na OlympiadBench fail@128 (OOD). Teacher "Grounded-T" stabilniejszy niż "Base-T" i "Intrinsic-T" (nagroda learnability).

#### S53. Reinforcement Learning Teachers of Test Time Scaling (RLT; Cetin, Zhao, Tang — Sakana; arXiv 2506.08388, 2025) [ABS]
- URL: https://arxiv.org/abs/2506.08388
- Nauczyciel dostaje pytanie I rozwiązanie, ma "połączyć kropki" wyjaśnieniem; gęsta nagroda = na ile wyjaśnienie pozwala uczniowi zrozumieć rozwiązanie (log-prawdopodobieństwa ucznia). 7B RLT daje lepszy końcowy wynik niż potoki destylacji z śladów modeli o rzędy wielkości większych; **"RLTs maintain their effectiveness when training larger students and when applied zero-shot to out-of-distribution tasks"** (wg bloga Sakana: 7B nauczyciel → 32B uczeń; blog, nie recenzowane).
- Dla T26: przykład nauczyciela przenoszalnego na INNEGO (większego) ucznia — ale nauczyciel nie zadaje pytań, tylko wyjaśnia znane rozwiązania.

#### S54. SPICE: Self-Play In Corpus Environments (arXiv 2510.24684, 2025) [ABS]; DARC: Decoupled Asymmetric Reasoning Curriculum (arXiv 2601.13761, 2026) [ABS]
- URL: https://arxiv.org/abs/2510.24684 ; https://arxiv.org/abs/2601.13761
- SPICE: jeden model, Challenger generuje zadania z dokumentów korpusu (asymetria informacji), Reasoner bez dokumentów; +8.9% math, +9.8% general; "document grounding is a key ingredient" dla trwałej poprawy vs "ungrounded self-play methods that offer more limited benefits".
- DARC: rozdziela trening Questionera i Solvera na dwa etapy (bo sprzężenie daje niestacjonarne cele i "self-confirmation bias"); Questioner warunkowany jawnym poziomem trudności i korpusem; Solver uczony samodestylacją od nauczyciela z dostępem do dokumentu; +10.9 pkt średnio na 9 benchmarkach i 3 backbone'ach; zbliża się do modeli w pełni nadzorowanych.
- Dla T26: kierunek pola w 2026 to ODŁĄCZANIE pary i dosypywanie zewnętrznej informacji — przeciwieństwo "zamkniętej pary jako jednego umysłu".

#### S55. Learning to Request Guidance in Emergent Communication (Kolb i in.; arXiv 1912.05525, 2019) [SN]
- URL: https://arxiv.org/abs/1912.05525
- Jednobitowy kanał: uczeń uczy się prosić wytrenowanego przewodnika o pomoc, z karą za prośby. Kanał uczeń→przewodnik istnieje, ale przewodnik nie generuje curriculum i nie uczy się z sygnału.

#### S56. A framework for the emergence and analysis of language in social learning agents (Wieczorek i in.; Nature Communications 15, 2024; arXiv 2305.02632) [SN]
- URL: https://arxiv.org/abs/2305.02632
- Nauczyciel (RL) wysyła wiadomości o zadaniu do ucznia; w rozszerzeniu uczeń sam generuje wiadomości po wykonaniu zadań i są one oceniane — najbliższa znaleziona pętla dwukierunkowa w emergent communication, ale bez generatora curriculum.

#### S57. SwS: Self-aware Weakness-driven Problem Synthesis (arXiv 2506.08989, 2025) [SN]; Tailored learning from LLM (arXiv 2310.13332, 2023) [SN]
- URL: https://arxiv.org/abs/2506.08989 ; https://arxiv.org/abs/2310.13332
- Model identyfikuje własne słabości (problemy, których nie opanował) i syntetyzuje na ich podstawie zadania; 2310.13332: mały uczeń "expose its deficiencies to the black-box teacher who then can provide customized training data" — sygnał ucznia = jego błędy (heurystyczny, nie wyuczony).


## Słowa kluczowe i nazwy zjawisk

- **Rodziny metod.** asymmetric self-play; Challenger–Solver / Proposer–Solver / Questioner–Solver; dual-play (PasoDoble); self-questioning; zero-data RLVR; Absolute Zero; self-play in corpus environments (SPICE); grounded vs intrinsic teacher reward; bilevel meta-RL (SOAR); Reinforcement-Learned Teachers; learning to teach; machine teaching; teacher–student curriculum learning; automatic curriculum learning (ACL); Meta-ACL; autotelic agents; IMGEP; unsupervised environment design (UED); open-endedness; AI-generating algorithms.
- **Miary "dobrego pytania".** learnability; edge of competence / "Goldilocks zone"; Goals of Intermediate Difficulty; informative band; learning progress; compression progress; regret (PAIRED); epiplexity / learnable information (2603.02218); expected information gain (EIG); contrastive information bounds (DAD); model of interestingness (OMNI); local data influence (Montessori-Instruct).
- **Zjawiska porażki.**
  - self-play collapse; non-sustained improvement;
  - Diversity Illusion (Local / Surface); mode cycling;
  - self-consistent attractor; intrinsic-grounded gap; data gate; Grounded Proposer Paradox;
  - reward hacking; pseudo-label bootstrapping error; self-confirmation bias; non-stationary objectives;
  - trivial identity-like problems; "uh-oh moment"; spurious rewards; clipping bias; data contamination;
  - minimax → unsolvable environments.
- **Kanał uczeń→nauczyciel.** action advising; learning when to request advice (LeCTR); learning to defer; rejection learning; learning to request guidance; assistance-requesting policy; communication-efficient interactive learning (CEIL); weakness-driven synthesis (SwS); yoked control.
- **Nauka automatyczna.** ideation–execution gap; smart plagiarism; post-hoc selection bias; structured world model (Kosmos); automated reviewer.
- **Ludzie.** hypothesis-scanning vs constraint-seeking questions; stopping rules; question asking as program generation; strong inference / crucial experiment; self-controlled practice; OPTIMAL theory; reporting bias; robust Bayesian meta-analysis.

## Wyniki negatywne i spory

1. **Kolaps pary po kilku iteracjach.**
   - R-Zero sam raportuje degradację dla wszystkich rozmiarów. Większy model tylko opóźnia kolaps (0.6B: szczyt w 1. iteracji; 4B: spadek w kroku 60) — [R-Zero](https://arxiv.org/abs/2508.05004).
   - Potwierdzają to dwa inne zespoły: [R-Diverse](https://arxiv.org/abs/2602.13103), [PasoDoble](https://arxiv.org/abs/2511.11881).
   - Przegląd przypadków: AZR (trywialne zadania), R-Zero i Yue 2026 (szczyt i spadek), SQLM (wrażliwość na prompty) — [2603.02218](https://arxiv.org/abs/2603.02218).
2. **Reward hacking przy self-reward.** "sudden and complete performance collapse" — [SRT](https://arxiv.org/abs/2505.21444). Bez bramki danych zawodzi nawet nagroda z prawdy wykonania — [Survive or Collapse](https://arxiv.org/abs/2605.22217).
3. **Spór o źródło zysków RLVR na Qwen.** Losowa nagroda daje +21.4 pkt na MATH-500 ([Shao i in.](https://arxiv.org/abs/2506.10947)). Kontaminacja jako wyjaśnienie ([Wu i in.](https://arxiv.org/abs/2507.10532)). Polemika z oboma ([Chen i in.](https://arxiv.org/abs/2512.16912)). Spór nierozstrzygnięty. Rzutuje na wszystkie raporty self-play na Qwen.
4. **Wspólne wagi szkodzą w tool-use** (−17.42 pp, [Tool-R0](https://arxiv.org/abs/2602.21320)). Natomiast AZR i SPICE z jednym modelem raportują duże zyski. Spór "jeden model czy dwa" nie jest rozstrzygnięty przy równej pojemności.
5. **UED.** Minimax prowadzi do nierozwiązywalnych środowisk — [PAIRED](https://arxiv.org/abs/2012.02096). To historyczny negatyw nagrody "maksymalnie trudne pytanie".
6. **AI Scientist.**
   - 42% eksperymentów pada; halucynowane wyniki — [Beel i in.](https://arxiv.org/abs/2502.14297).
   - 24% dokumentów to plagiat — [Gupta & Pruthi](https://arxiv.org/abs/2502.16487).
   - Odwrócenie rankingu pomysłów po wykonaniu — [Ideation-Execution Gap](https://arxiv.org/abs/2506.20803).
   - Cztery ukryte pułapki — [Hidden Pitfalls](https://arxiv.org/abs/2509.08713).
7. **Ludzie.**
   - Nie zadają optymalnych pytań, choć je rozpoznają — [Rothe i in. 2018](https://www.gureckislab.org/papers/ref/rothe2018people).
   - Korzyści z samokontroli praktyki są zawyżone przez reporting bias i niską moc (6%) — [McKay i in.](https://doi.org/10.31234/osf.io/3nhtc). Meta-analiza 2025 utrzymuje korzyść w retencji i transferze — [Behav. Sci. 2025](https://doi.org/10.3390/bs15091291). Spór otwarty.
8. **Ask Before You Act.** Część przewagi agenta pytającego to dostęp do dodatkowej informacji: losowa Wyrocznia nadal daje 0.565 vs 0.202 — [ABYA](https://arxiv.org/abs/2209.04665). Przewaga "dobrych pytań" nad "jakimikolwiek pytaniami" wynosi tu ok. 0.15, przy sd ok. 0.14–0.21 i tylko 7 seedach.

## Niespójności i sprzeczności

1. **SOAR vs Survive or Collapse — czy grounding chroni przed kolapsem?**
   - SOAR: nagroda oparta na postępie ucznia na prawdziwych problemach "reliably avoiding typical instability and diversity collapse modes" ([S1](https://arxiv.org/abs/2601.18778)).
   - Survive or Collapse: proposer z dostępem do ground-truth PRZYSPIESZA kolaps, a bez bramki danych zawodzi nawet nagroda z prawdy wykonania ([S4](https://arxiv.org/abs/2605.22217)).
   - Pogodzenie (moja interpretacja): różne "groundingi". SOAR uziemia nagrodę NAUCZYCIELA w efekcie na stałym zewnętrznym zbiorze. S4 uziemia weryfikację zadań proposera, a solver dalej używa self-consistency. Niespójność terminologiczna. Teza T26 musi doprecyzować, CO jest uziemione.
2. **R-Zero — abstrakt vs własne dane.** Abstrakt mówi o "consistently and iteratively improving", a Fig. 3 tej samej pracy pokazuje degradację po kilku iteracjach dla wszystkich modeli ([S2](https://arxiv.org/abs/2508.05004)). "Iteracyjnie" jest prawdą tylko do ok. 3 iteracji.
3. **Jeden model czy dwa — sprzeczne zalecenia:**
   - Tool-R0: osobne wagi "essential" ([S13](https://arxiv.org/abs/2602.21320));
   - AZR i SPICE: jeden model wystarcza ([S3](https://arxiv.org/abs/2505.03335), [S54](https://arxiv.org/abs/2510.24684));
   - PasoDoble: wspólny (sprzężony) trening "essential" ([S14](https://arxiv.org/abs/2511.11881));
   - DARC: sprzężenie szkodzi, lepiej rozdzielić etapy ([S54](https://arxiv.org/abs/2601.13761)).
   Żadna praca nie kontroluje łącznej liczby parametrów, więc sprzeczności nie da się rozstrzygnąć na podstawie literatury.
4. **"Trudność ok. 50%" jako proxy dobrego pytania vs SOAR.** SOAR stwierdza, że struktura pytania liczy się bardziej niż poprawność odpowiedzi ([S1](https://arxiv.org/abs/2601.18778)). R-Zero filtruje pytania z bardzo niską zgodnością jako prawdopodobnie błędne ([S2](https://arxiv.org/abs/2508.05004)). Według SOAR mogą to być pytania użyteczne. Proxy "50%" i miara "postęp ucznia" mogą wybierać RÓŻNE pytania. Nikt tego bezpośrednio nie zmierzył.
5. **Zamknięta pętla vs ukryta wiedza.**
   - [2603.02218](https://arxiv.org/abs/2603.02218): zamknięta pętla "is bounded by information already present in the current system".
   - SOAR: nauczyciel wydobywa "latent pedagogical signals" dla problemów, których sam nie rozwiązuje.
   - Pogodzenie: w SOAR informacja z zewnątrz wchodzi przez NAGRODĘ (wynik na trudnym zbiorze). To nie jest więc zamknięta pętla. "Zero data" w AZR i R-Zero też nie oznacza zera informacji zewnętrznej: jest pretrained prior (Qwen), egzekutor Pythona (AZR) i ręcznie dobrane prompty.
6. **AI Scientist — samoocena vs ocena niezależna.** Twierdzenie o artykułach powyżej progu akceptacji według WŁASNEGO recenzenta ([S46](https://arxiv.org/abs/2408.06292)) stoi wobec niezależnej oceny: 42% nieudanych eksperymentów i halucynacje ([S47](https://arxiv.org/abs/2502.14297)). Rozjazd miary wewnętrznej i zewnętrznej.
7. **Si 2024 vs Si 2025.** Przewaga nowości pomysłów LLM ([S49](https://arxiv.org/abs/2409.04109)) znika lub odwraca się po wykonaniu ([S49b](https://arxiv.org/abs/2506.20803)). Ta sama grupa autorów; drugi wynik ogranicza pierwszy.
8. **Ludzie: dwie meta-analizy samokontroli.** Behav. Sci. 2025 (pozytywna) vs reanaliza robust Bayesian (efekt bliski zera, moc 6%). Różne metody korekty biasu. Snippet Rosenshine'a (mediana 0.36) nie podaje, czy dotyczy testów standaryzowanych. Moja pamięć mówi o rozbieżności 0.36 vs ok. 0.86 zależnie od testu (niezweryfikowane).
9. **Napięcie wewnątrz T26 (wniosek z wielu prac).** Najlepiej przenoszalne polityki pytające (Visual Curiosity — reset systemu wzrokowego co epizod; SOAR — reset ucznia po każdej pętli; GTN — świeżo zainicjalizowani uczniowie; Meta-ACL — rozkład uczniów) powstają przez ZERWANIE współadaptacji z konkretnym uczniem. T26 tymczasem stawia na wyuczoną współpracę konkretnej pary. Bez danych nie wiadomo, czy "jeden umysł" i "zasada ogólna" nie są celami przeciwstawnymi.

## Luki i kandydaci na tezy

Każdy kandydat ma: uzasadnienie, zapytania, które sprawdziły lukę, i jednolinijkowy tani test falsyfikujący (NIE uruchamiany). Wspólna kontrola dla testów LLM: model spoza rodziny Qwen (np. Llama/OLMo) i warunek "losowe lub nieużyteczne pytania przy tym samym budżecie RL" (por. spurious rewards).

**H1. Para vs jeden model przy tej samej łącznej wielkości i compute (rdzeń T26, część d).**
- Uzasadnienie: żadna praca tego nie kontroluje. Tool-R0 (osobne > wspólne) i R-Zero (większy model = później kolaps) da się wyjaśnić samą pojemnością.
- Zapytania: "proposer solver shared parameters versus separate models ablation self-play LLM"; "self-play two models versus single model compute-matched baseline question generation reasoning".
- Test: pytający 0.5B + uczeń 0.5B (R-Zero-style) vs jeden model ok. 1B w obu rolach (AZR-style), ta sama rodzina, równe FLOPs treningu i ten sam zbiór ewaluacyjny math. Teza "para > jeden" upada, jeśli przewaga pary po 3 iteracjach < 1 sd z 5 seedów.

**H2. Wyuczony kanał uczeń→pytający (część c) daje coś ponad kanał heurystyczny.**
- Uzasadnienie: kanały istnieją tylko jako bierne pomiary (SOAR, Montessori) albo heurystyki (lista błędów: LLM2LLM, SwS). LeCTR uczy tylko "kiedy prosić".
- Zapytania: "learner learns what to communicate to teacher curriculum generator two-way communication reinforcement learning"; "student LLM learns to request training data or report weaknesses to teacher model reinforcement learning bidirectional"; "emergent communication between teacher and student agents curriculum learner sends messages to task generator".
- Test (bez robota): w pętli SOAR-like na arytmetyce modularnej lub małych zadaniach math uczeń wysyła raport k=32 tokenów, w trzech warunkach o równej długości: (i) wyuczony nagrodą = postęp ucznia, (ii) lista ostatnich błędów, (iii) losowe tokeny. Teza upada, jeśli (i) nie bije (ii) o więcej niż 1 sd na held-out.

**H2b. Yoked control — czy współadaptacja w ogóle ma znaczenie.**
- Uzasadnienie: kontrola "yoked" z badań nad samokontrolą praktyki u ludzi (S44) nie jest używana w self-play ML. Bez niej "wyuczona współpraca" jest nieodróżnialna od "dobrego rozkładu pytań".
- Zapytania: jak w H1 i H2. Dodatkowo w Europe PMC: 'TITLE:"self-controlled" AND TITLE:"meta-analysis" AND ABSTRACT:"motor learning"'.
- Test: uczeń B trenowany na DOKŁADNIE tych samych pytaniach, które pytający A wygenerował dla swojego ucznia A' (ten sam base, inny seed), vs uczeń A'. Teza "współadaptacja ma znaczenie" upada, jeśli różnica A' − B < 1 sd.

**H3. Kompromis "jeden umysł" vs "zasada ogólna".**
- Uzasadnienie: przenoszalne polityki pytające powstają przy resecie lub losowaniu ucznia (Visual Curiosity, SOAR, GTN, Meta-ACL).
- Zapytania: "teacher model rewarded by student improvement LLM curriculum transfer to new student models 2026"; "proposer solver shared parameters versus separate models ablation self-play LLM".
- Test: pytający trenowany (a) z jednym ko-ewoluującym uczniem vs (b) z uczniem resetowanym co pętlę; obu podłączyć do nowego ucznia z INNEJ rodziny. T26 (w wersji "zasada ogólna przez współpracę") upada, jeśli (a) traci względem (b) na nowym uczniu więcej, niż zyskuje na własnym.

**H4. "Lepsze pytania" vs "jakikolwiek RL" na modelach spoza rodziny Qwen.**
- Uzasadnienie: spór o spurious rewards. Większość raportów self-play pochodzi z Qwen.
- Zapytania: "Spurious rewards RLVR Qwen random reward MATH-500 gains"; "self-play LLM challenger solver collapse replication critique 2026".
- Test: R-Zero-style na Llama-3.2-3B i OLMo-2 vs ten sam pipeline z pytającym zamrożonym (nietrenowanym) i vs z pytaniami permutowanymi między tematami. Teza "trenowany pytający pomaga" upada, jeśli przewaga nad zamrożonym < 1 sd z 3 seedów.

**H5. Bramka danych dominuje nad jakością pytającego.**
- Uzasadnienie: S4 pokazuje, że bramka decyduje o stabilności. Nie mierzono, ile ZYSKU wnosi sam pytający przy stałej bramce.
- Zapytania: "self-play LLM challenger solver collapse replication critique 2026".
- Test (bez robota): na 15-operatorowym DSL (jak w S4) przy tej samej bramce porównać pytającego wyuczonego vs losowego generatora programów z filtrem trudności 20–80%. Teza "wyuczony pytający jest potrzebny" upada, jeśli różnica w trafności ucznia < 2 pp.

**H6. Asymetria generowanie/ocena jako źródło przewagi pary (analog Rothe 2018).**
- Uzasadnienie: ludzie lepiej oceniają, niż generują pytania. Pytanie, czy oddzielny oceniający bije samoocenę tego samego modelu.
- Zapytania: "Rothe Lake Gureckis Do people ask good questions Computational Brain & Behavior 2018 Battleship"; "self-play two models versus single model compute-matched baseline question generation reasoning".
- Test (bez robota): w Battleship lub 20 pytaniach z dokładnie obliczalnym EIG porównać (i) LLM generujący n pytań i wybierający najlepsze własną oceną vs (ii) ten sam generator + oddzielny, równie duży oceniający trenowany na EIG, przy równym łącznym budżecie tokenów. H6 upada, jeśli średni EIG wybranego pytania w (ii) ≤ (i).

**H7. Nagroda "postęp na benchmarku" nie uczy "wynajdywania".**
- Uzasadnienie: wszystkie zyski mierzono na stałych benchmarkach. AI Scientist pokazuje rozjazd oceny wewnętrznej z wartością po wykonaniu.
- Zapytania: "teacher model rewarded by student improvement LLM curriculum transfer to new student models 2026". Do tego przegląd ewaluacji AI Scientist (S46–S51).
- Test (bez robota): środowisko odkrywania ukrytej reguły (np. 2-4-6 / Zendo / ukryte prawo w symbolicznej regresji), z miarą liczby eksperymentów do identyfikacji reguły na NOWYCH regułach. Pytający trenowany nagrodą SOAR-like na regułach treningowych vs pytający EIG (DAD-style) vs losowy. H7 upada, jeśli SOAR-like dorównuje EIG przy ≤ 1.2× liczby eksperymentów.

**H8. Dłuższy horyzont: czy jakakolwiek para utrzymuje "coraz lepsze pytania" ponad 10 iteracji.**
- Uzasadnienie: najdłuższy znaleziony stabilny przebieg to 5 iteracji (R-Diverse).
- Zapytania: "self-play LLM challenger solver collapse replication critique 2026".
- Test: R-Diverse lub SOAR na 10 iteracji z zewnętrzną miarą: (i) różnorodność umiejętności według etykiet tematycznych, (ii) postęp na held-out. Teza "coraz lepsze" upada, jeśli po 5. iteracji nachylenie held-out ≤ 0 w ≥ 3 z 5 seedów.

**H9 (ludzki, bez maszyn). Czy własne pytania pomagają ponad yoked control w dobrze zasilonym badaniu.**
- Uzasadnienie: średnia moc w literaturze samokontroli wynosi 6%. Rosenshine 1996 ma efekt zależny od miary.
- Zapytania: Europe PMC 'TITLE:"self-controlled" AND TITLE:"meta-analysis" AND ABSTRACT:"motor learning"'; web: "meta-analysis learner-generated questions effect size learning Rosenshine 1996 question generation"; "Teaching students to generate questions review of intervention studies median effect size".
- Test (literaturowy, tani): reanaliza robust Bayesian badań "student-generated questions" z podziałem na testy standaryzowane i eksperymentatora. Teza "własne pytania pomagają" (dla testów standaryzowanych) upada, jeśli skorygowany efekt ma 95% CI obejmujący 0.
