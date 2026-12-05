# Roboty, które „myślą” przed akcją i „pytają” — rozumowanie w VLA, wyobraźnia (modele świata), compute w czasie testu, prośba o pomoc i akcje sondujące (stan na 2026-12-05)

Notatka robocza (wątek C3) — robotyczny odpowiednik dwóch idei właściciela: „myślenie” (obliczenia wewnętrzne zamiast prawdziwych prób) oraz „uczenie się zadawania lepszych pytań” (T26; T24 — wybór akcji sondującej, która rozróżnia wyjaśnienia własnego błędu). Buduje na notatkach `myslenie_zamiast_prob.md` i `pytania_i_projektowanie_eksperymentow.md` (tam: wyobrażone rollouty pomagają tylko krótkie; replay często dorównuje modelowi; głębokie modele świata źle adaptują się do lokalnych zmian; myślenie usuwa tylko wiedzę już obecną w danych, ale nieprzepracowaną). Tylko literatura; nic nie uruchamiałem.

**Oznaczenia głębokości czytania:** **[PT]** = pełny tekst (arxiv.org/html) czytany wybiórczo filtrem słów kluczowych (abstrakt + akapity z wynikami/ablacjami/ograniczeniami, ok. 5–8 tys. znaków); **[A]** = tylko abstrakt; **[S]** = tylko fragment z wyszukiwarki (często streszczenie generowane przez wyszukiwarkę — traktować ostrożnie); **[P]** = z pamięci, NIEZWERYFIKOWANE. Liczby firmowe oznaczam „(raport firmy)”.

---

**Zakres przeczytany:** pełny tekst (wybiórczo, filtrem) 14 prac: K1 ECoT, K2 ECoT-Lite, K3 CoT-VLA, K4 RoboMonkey, K5 Gemini Robotics 1.5, K6 „Mean What They Say”, K7 „Do What You Say”, K8 DreamGen, K9 KnowNo, K10 V-JEPA 2, K16 ASID, K17 Poke and Strike, K19 π0.5, K20 ERVLA. Abstrakty: K11–K15, K18, K21–K23, K25–K27. Snippety: K24, K28 i prace wymienione wewnątrz kart. Dostęp: arxiv.org/html i /abs działały; blogów firm (deepmind.google, physicalintelligence) nie pobierałem — ich treść tylko ze snippetów.

**Najkrótsze podsumowanie (5 zdań).** (1) Rozumowanie przed akcją w VLA (ECoT, CoT-VLA, π0.5, Gemini Robotics 1.5) poprawia wyniki o kilka–kilkadziesiąt punktów procentowych w ocenach autorów, najmocniej poza rozkładem i w zadaniach wieloetapowych, za cenę 3–7× wolniejszej pętli sterowania. (2) Trzy niezależne ablacje (ECoT-Lite, π0.5, ERVLA) zgadzają się, że większość zysku daje *uczenie się treści rozumowania w treningu*, a nie generowanie jej w teście; sam dodatkowy compute bez treści („thinking tokens”) szkodzi (−3,8 p.p.), a zaszumiona treść (boxy z detektora) też szkodzi (−5,6/−6,1 pkt). (3) Wyobraźnia (modele świata) działa krótko i z podcelami (V-JEPA 2: MPC na krok, 16 s/akcję; długi horyzont zawodzi) albo jako generator danych offline przy ogromnym koszcie (DreamGen: 0% → 28,5% w nowych środowiskach za ok. 81 tys. GPU-h); modele wideo słabo rozumieją fizykę. (4) Compute w teście (próbkuj-i-weryfikuj) daje +9 p.p. w rozkładzie i +25 p.p. OOD (RoboMonkey), ale wąskim gardłem jest weryfikator — wyuczone weryfikatory potrafią pogorszyć bazową politykę. (5) Roboty, które pytają: dojrzałe jest „KIEDY pytać” (conformal prediction, detektory porażek), słabsze „O CO pytać” (jedna praca z RL — Ask-to-Act), a „JAKĄ akcję sondującą wykonać” istnieje tylko dla parametrów świata (ASID: 1 epizod w realu; Poke and Strike: 90% vs ≤40%) — **nie znalazłem pracy, w której robot wybiera sondę rozróżniającą wyjaśnienia WŁASNEGO błędu (T24).**

---

## Pytanie 1. Rozumowanie przed akcją: ECoT i następcy, reasoning VLA, koszt, ablacje „treść vs compute”, wierność

### Takeaway
Rozumowanie ugruntowane w scenie i ruchu (podzadanie → komenda ruchu → pozycja chwytaka/obiektów, albo obraz podcelu) poprawia sukces OOD o +16 do +48 p.p. w ECoT i o +17% w CoT-VLA, ale główny mechanizm to **lepsze reprezentacje z nadzoru treścią rozumowania**, nie dodatkowy compute w teście: niesemantyczne „thinking tokens” obniżają wynik, a model, który rozumowania w teście nie generuje (dropout / implicit HL), odzyskuje większość zysku przy 3× szybszym działaniu. Wierność rozumowania wobec akcji jest niepełna, zwłaszcza OOD — dokładnie tam, gdzie rozumowanie miało pomagać.

### Cited Findings
- ECoT (OpenVLA + łańcuch TASK/PLAN/SUBTASK/MOVE/GRIPPER/OBJECTS): +28 p.p. bezwzględnie w zadaniach generalizacji; przewaga nad „Naïve CoT” (tylko językowe podzadania) 18 p.p. (widok znany) i 16 p.p. (widok nowy) — ugruntowane kroki są kluczowe [PT] — [ECoT, arXiv 2407.08693](https://arxiv.org/abs/2407.08693)
- ECoT: tokenów na krok 7 → ok. 350; główne wyniki z łańcuchem wysokiego poziomu zamrożonym na 5 kroków [PT] — [ECoT](https://arxiv.org/abs/2407.08693)
- ECoT: jedna językowa korekta człowieka na epizod podnosi sukces na najtrudniejszych zadaniach (bazowo 32%) o +48 p.p.; OpenVLA i RT-2-X z tą samą korektą zyskują mniej [PT] — [ECoT](https://arxiv.org/abs/2407.08693)
- ECoT, autorzy: łańcuch „nie jest kuloodpornym” wyjaśnieniem — model może przewidzieć plan i od niego odejść; „w praktyce często silnie koreluje” (bez miary) [PT] — [ECoT](https://arxiv.org/abs/2407.08693)
- ECoT-Lite (LIBERO-90): ECoT 90,8%, reasoning dropout 89,4% (bez rozumowania w teście), reasoning pre-training +5,4 p.p., scaffolding +2,9, co-training +1,9, **thinking tokens −3,8 p.p.** → „główną korzyścią nie jest ekspresywność, lecz uczenie się semantycznie sensownych kroków” [PT] — [ECoT-Lite, arXiv 2505.08243](https://arxiv.org/abs/2505.08243)
- ECoT-Lite: na wąskim LIBERO-90 generowanie rozumowania w teście jest zbędne (zinternalizowane); na zróżnicowanym Bridge włączenie go poprawia wynik; ECoT 1–1,2 Hz (H100 FP8) vs 3–4 Hz zwykłej VLA; warianty Lite ok. 3× szybsze [PT] — [ECoT-Lite](https://arxiv.org/abs/2505.08243)
- π0.5: pełny model (jawne podzadania w teście) najlepszy i lepszy od wyroczni „human HL”; drugi najlepszy „implicit HL” (dane podzadań tylko w treningu); GPT-4 zero-shot jako planer najgorszy (raport firmy) [PT] — [π0.5, arXiv 2504.16054](https://arxiv.org/abs/2504.16054)
- ERVLA: pola rozumowania mają różną wartość — Movement+Reasoning +5,2, Subtask+Movement+Point trajectory +7,4, pełne ECoT największy zysk; pola Gripper/Bounding box z detektora przy pretreningu na Bridge −5,6 i −6,1 („CoT contamination”), z reasoning dropout tylko −0,8 i −1,0; wynik końcowy bez obowiązkowego CoT w teście: LIBERO-Plus 86,9%, VLABench 53,2% [PT] — [ERVLA, arXiv 2606.03784](https://arxiv.org/abs/2606.03784)
- CoT-VLA (obraz podcelu przed akcją): +17% realnie, +6% symulacja vs SOTA VLA; ale Bridge-V2: Visual 65% vs OpenVLA 75%, Language 70% vs 75%, Motion 60% vs 45%, Semantic 50% vs 40% (10 prób/kategorię); 256 tokenów obrazu przed akcją = główne wąskie gardło (spowolnienie ok. 7× — **[P] niezweryfikowane**, liczba w formule HTML) [PT] — [CoT-VLA, arXiv 2503.22020](https://arxiv.org/abs/2503.22020)
- Gemini Robotics 1.5 „Thinking VLA”: włączenie myślenia daje „sizable improvement” progress score w zadaniach wieloetapowych (liczby tylko na wykresie); wyjaśnienie: rozkład tłumaczenia „długa instrukcja → akcja” na „instrukcja → krótka komenda językowa → akcja” (raport firmy) [PT] — [Gemini Robotics 1.5, arXiv 2510.03342](https://arxiv.org/abs/2510.03342)
- „Embodied CoT Faithfulness Gap”: akcje nie realizują własnego planu modelu, szczególnie OOD; wymuszanie zgodności (próbkuj sekwencje, symuluj skutki, VLM wybiera zgodną z planem) +8% ID i do +20% OOD, do +15% w kompozycji zachowań [PT] — [Do What You Say, arXiv 2510.16281](https://arxiv.org/abs/2510.16281)
- Rozumowanie „funkcjonalne” ≠ „wierne”; zgodność rozumowanie–akcja to warunek konieczny, nie wystarczający; RL z krytykiem wierności: +4%/+18% wierności, 1,6× większa responsywność na rzadkie scenariusze kontrfaktyczne (domena jazdy) [PT] — [arXiv 2607.04681](https://arxiv.org/abs/2607.04681)
- Ewaluacja niezależna (50 zadań symulacyjnych): VLA mają „dobre intencje” (percepcja, plan), ale OOD zawodzą w wykonaniu; fine-tuning na akcjach eroduje rozumowanie VLM [A] — [INT-ACT, arXiv 2506.09930](https://arxiv.org/abs/2506.09930)

### Inferences
- Robotyczny odpowiednik wcześniejszego ustalenia „myślenie usuwa tylko wiedzę już obecną w danych”: w ECoT treść rozumowania pochodzi z *zewnętrznych* modeli (Grounding DINO, SAM, Gemini) — to destylacja cudzej wiedzy do polityki, a nie obliczenie, które zastępuje próby. Dlatego dropout/pretrening odzyskuje większość efektu bez myślenia w teście.
- Myślenie w teście dokłada coś tylko tam, gdzie dane są zróżnicowane i zadanie ma rozgałęzienia (Bridge, zadania wieloetapowe GR 1.5, π0.5 w domach) — zgodne z LLM-owym „compute w teście pomaga na średnio trudnych, nie na łatwych i nie na niemożliwych”.
- Zysk koncentruje się w tłumaczeniu semantyka → ruch (MOVE, podzadanie), nie w precyzji chwytu; precyzję poprawia raczej próbkowanie+weryfikacja (Pytanie 3).
- Jedyny bezpośredni test „treść vs compute” (thinking tokens) jest symulacyjny, na jednej architekturze i jednym benchmarku — za mało, by uznać sprawę za zamkniętą.

### Gaps
- Brak liczb Thinking on/off Gemini Robotics 1.5 w tekście i brak niezależnej replikacji (model dostępny dla wybranych partnerów).
- Brak ablacji „ten sam compute bez treści” dla CoT-VLA, π0.5 i GR 1.5.
- Brak miary „ile prawdziwych prób/demonstracji oszczędza rozumowanie” — wszystkie prace mierzą sukces przy stałych danych.
- Wierność mierzona ilościowo głównie w jeździe autonomicznej (K6); w manipulacji tylko „Do What You Say” (pośrednio).

## Pytanie 2. Modele świata i wyobraźnia w VLA lub obok niej

### Takeaway
Wyobraźnia w robotyce działa w czterech rolach: reprezentacja przewidująca (VPP), podcel (CoT-VLA), planowanie MPC (V-JEPA 2) i generator/ewaluator danych (DreamGen, Ctrl-World, WorldEval). Działa, gdy jest krótka i często korygowana (MPC z ponownym planowaniem co krok, podcele obrazowe); długie rollouty i fizyka kontaktu zawodzą, a koszty obliczeń są ogromne (54 h × 1500 GPU; 16 s – 4 min na akcję).

### Cited Findings
- V-JEPA 2-AC (300M, <62 h wideo DROID, zero danych z lab testowych): pick&place 80%/65% (kubek/pudło) vs Octo 15%/10%; grasp 65%/25% vs 15%/0%; reach 100% obie; 10 prób/umiejętność, 2 laboratoria [PT] — [V-JEPA 2, arXiv 2506.09985](https://arxiv.org/abs/2506.09985)
- V-JEPA 2: planowanie 16 s na akcję (RTX 4090, CEM 80 próbek × 10 iteracji); Cosmos jako model świata 4 min na akcję (> 1 h na pick&place) i słabszy na interakcjach [PT] — [V-JEPA 2](https://arxiv.org/abs/2506.09985)
- V-JEPA 2, ograniczenia autorów: błąd autoregresji rośnie z długością rolloutu, przestrzeń szukania rośnie wykładniczo z horyzontem → potrzebne obrazy podcelów; wrażliwość na pozycję kamery (ręcznie dobierana) [PT] — [V-JEPA 2](https://arxiv.org/abs/2506.09985)
- DreamGen: z 10–13 realnych trajektorii/zadanie + „neural trajectories”: GR1 37% → 46,4%, Franka 23% → 37%, SO-100 21% → 45,5%; GR00T N1 trenowany tylko na pick&place: nowe zachowania 11,2% → 43,2%, nowe środowiska 0% → 28,5%; zysk log-liniowy z liczbą trajektorii syntetycznych (do 333× demonstracji) [PT] — [DreamGen, arXiv 2505.12705](https://arxiv.org/abs/2505.12705)
- DreamGen: 240k próbek RoboCasa = 54 h na 1500 GPU L40; automatyczny sędzia fizyki „może halucynować” [PT] — [DreamGen](https://arxiv.org/abs/2505.12705)
- Ctrl-World: model świata wielowidokowy (DROID 95k trajektorii) rangujący polityki bez realnych rolloutów; SFT na udanych trajektoriach „wyobrażonych” +44,7% sukcesu [A] — [Ctrl-World, arXiv 2510.10125](https://arxiv.org/abs/2510.10125)
- Modele świata jako ewaluatory: pretrenowane niedoszacowują wyników polityk, po fine-tuningu Pearson ρ = 0,87 (WEAVER) [S] — [WEAVER, arXiv 2606.13672](https://arxiv.org/pdf/2606.13672); nadzór stanu podnosi korelację 0,602 → 0,885 [S] — [Physical Canvas, arXiv 2610.28613](https://arxiv.org/pdf/2610.28613); WorldEval: „silna korelacja” z realnym wynikiem [A] — [WorldEval, arXiv 2505.19017](https://arxiv.org/abs/2505.19017)
- VPP: reprezentacje modelu dyfuzji wideo jako enkoder; +18,6% względnie CALVIN ABC-D, +31,6% sukcesu realnie (wersja ICML); v1 podawała 28,1% i 28,8% [A/S] — [VPP, arXiv 2412.14803](https://arxiv.org/abs/2412.14803)
- CoT-VLA: krok wyobraźni (obraz podcelu) uczony też na wideo bez akcji; lepsze rozumowanie wizualne pomaga w nowych długich zadaniach (Franka) [PT] — [CoT-VLA](https://arxiv.org/abs/2503.22020)
- Modele wideo (Sora, Runway, Pika, Lumiere, SVD, VideoPoet) — rozumienie fizyki „poważnie ograniczone” i niezwiązane z realizmem wizualnym [S] — [Physics-IQ, arXiv 2501.09038](https://arxiv.org/abs/2501.09038)

### Inferences
- Zgodność z wcześniejszym ustaleniem „krótkie wyobrażenia pomagają, długie nie”: wszystkie działające użycia ograniczają horyzont (V-JEPA 2: 1 akcja i ponowne planowanie; CoT-VLA: n klatek; VPP: przewidywanie w reprezentacji, bez długiego rolloutu).
- Wartość „śnienia” (DreamGen) pochodzi z priora internetowego wideo, którego robot nie miał w danych akcji — wiedza jest w danych (wideo), ale nieprzepracowana dla tego ciała. Wyobraźnia działa tu jak tłumacz między korpusem wideo a ciałem, nie jak zamiennik prób.
- Log-liniowy zysk DreamGen oznacza malejący zwrot na każdą syntetyczną trajektorię; brak kursu wymiany „ile neural trajectories = 1 realna”.
- Wymóg obrazów podcelów (V-JEPA 2) przenosi część „myślenia” na człowieka — porównanie z Octo nie jest równe pod względem informacji wejściowej.

### Gaps
- Brak testu typu LoCA (lokalna zmiana świata) dla modeli świata w VLA — nie wiadomo, czy V-JEPA 2-AC/Ctrl-World adaptują się do lokalnej zmiany szybciej niż polityka model-free.
- Brak bezpośredniego kursu wymiany prób wyobrażonych na realne dla manipulacji (DreamGen podaje krzywą, nie ekwiwalent).
- UniPi, GR-1/GR-2, Genie Envisioner nie przeczytane (tylko nazwy).

## Pytanie 3. Compute w czasie testu: próbkuj i weryfikuj, szukanie, kurs wymiany

### Takeaway
Próbkowanie wielu akcji i wybór weryfikatorem działa (+9 p.p. w rozkładzie, +25 p.p. OOD przy 16 kandydatach i ok. 1,5 Hz), a z wyrocznią błąd akcji maleje wg prawa potęgowego z liczbą próbek; ale w praktyce wąskim gardłem jest weryfikator — wyuczone krytyki bywają nadmiernie pewne, źle generalizują, a jeden z nich (V-GPS) w niezależnym porównaniu pogorszył bazową politykę. Nie ma w robotyce odpowiednika LLM-owego „X× compute w teście = Y× parametrów/danych”.

### Cited Findings
- RoboMonkey: przy weryfikatorze-wyroczni log(błąd akcji) spada wg przybliżonego prawa potęgowego z liczbą próbek (CogACT, Octo, OpenVLA, SpatialVLA); nawet losowe próbkowanie + wyrocznia bije pojedynczą próbę [PT] — [RoboMonkey, arXiv 2506.17811](https://arxiv.org/abs/2506.17811)
- RoboMonkey (weryfikator VLM 7B na 20 M syntetycznych porównań): SIMPLER 47,5% (+9 p.p.), realny WidowX OOD +25 p.p. (120 rolloutów łącznie), LIBERO-Long +7 p.p. przy fine-tuningu weryfikatora; 16 kandydatów ok. 650 ms (≈1,5 Hz) na H100, 28 GB; „mniej odpowiedni dla sterowania wysokiej częstotliwości” [PT] — [RoboMonkey](https://arxiv.org/abs/2506.17811)
- RoboMonkey: V-GPS + OpenVLA w SIMPLER gorsze niż samo OpenVLA [PT] — [RoboMonkey](https://arxiv.org/abs/2506.17811); tymczasem autorzy V-GPS raportują +82% w zadaniach realnych i poprawę 5 polityk na 12 zadaniach [A/S] — [V-GPS, arXiv 2410.13816](https://arxiv.org/abs/2410.13816)
- MG-Select: zewnętrzne weryfikatory „wymagają dodatkowego treningu i nie generalizują na niewidziane warunki”; zamiast tego KL do rozkładu tej samej VLA z zamaskowanym stanem/językiem; „konsekwentnie poprawia” bazowe modele (ICLR 2026) [A] — [MG-Select, arXiv 2510.05681](https://arxiv.org/abs/2510.05681)
- Hume: System 2 (głowica wartości Q) wybiera najlepszy z N kandydatów przy 4 Hz, System 1 odszumia przy 90 Hz; usunięcie głowicy wartości (losowy wybór) −14,95% w symulacji i −78% realnie — wg wtórnego omówienia, niezweryfikowane w oryginale [A + S wtórne] — [Hume, arXiv 2505.21432](https://arxiv.org/abs/2505.21432)
- „Do What You Say”: próbkowanie + symulacja skutków + VLM sprawdzający zgodność z własnym planem — przewaga rośnie z danymi fine-tuningu, bo „silniejsza polityka daje lepszych kandydatów” [PT] — [arXiv 2510.16281](https://arxiv.org/abs/2510.16281)
- UPS: VLM-weryfikatory są nadmiernie pewne siebie przy niepewności semantycznej i niezdolności polityki; kalibracja conformal [A] — [UPS, arXiv 2602.22474](https://arxiv.org/abs/2602.22474)

### Inferences
- Test-time compute w robotyce to głównie **lokalna korekta precyzji** (wybór lepszej akcji w danym kroku), nie głębokie szukanie; zysk ograniczony jakością kandydatów (Hume, Do What You Say) i weryfikatora.
- Weryfikator to „model świata w miniaturze” — dziedziczy te same problemy przesunięcia rozkładu; sprzeczność V-GPS (+82%) vs RoboMonkey (V-GPS < baza) jest właśnie sygnałem kruchości weryfikatora.
- Odpowiednik LLM-owej obserwacji „bez weryfikatora plateau” — nie zmierzony wprost dla robotów (krzywe z realnym weryfikatorem w funkcji N nie wyciągnięte).

### Gaps
- Brak krzywej „sukces vs N” z wyuczonym (nie wyrocznianym) weryfikatorem pod przesunięciem rozkładu.
- Brak przelicznika compute w teście ↔ dane/parametry dla VLA.

## Pytanie 4. Roboty, które pytają lub sondują: KnowNo, prośby o pomoc, niepewność VLA, aktywna percepcja, akcje sondujące

### Takeaway
„Kiedy pytać” jest dojrzałe (KnowNo: conformal prediction, −8 do −24% pomocy przy gwarantowanym sukcesie; detektory porażek z wewnętrznych cech VLA), „o co pytać” ma jedną pracę z RL (Ask-to-Act, +10,4–16,5 p.p.), a „jaką akcję sondującą wykonać” istnieje dla parametrów fizycznych świata (ASID — informacja Fishera, zwykle 1 epizod w realu; Poke and Strike — wrażliwość zadania na błąd parametru, 90% vs ≤40%). Korzyść jako „mniej realnych prób” mierzy tylko linia identyfikacji systemu; nikt nie wybiera sondy, która rozróżnia hipotezy o przyczynie *własnej* porażki.

### Cited Findings
- KnowNo: conformal prediction nad wielokrotnym wyborem LLM-planera; robot pyta, gdy zbiór predykcji ma >1 opcję; na sprzęcie −14% pomocy (krok) i −8% (próba); w symulacji przy większej dwuznaczności do −24% vs Simple Set [PT] — [KnowNo, arXiv 2307.01928](https://arxiv.org/abs/2307.01928)
- KnowNo, ograniczenia: gwarancja zakłada pełne ugruntowanie sceny w tekście i udane akcje niskiego poziomu; niepewność percepcji i polityki nieskalibrowana; człowiek musi pomagać rzetelnie [PT] — [KnowNo](https://arxiv.org/abs/2307.01928)
- SAFE: wewnętrzne cechy VLA (OpenVLA, π0, π0-FAST) niosą ogólną wiedzę o sukcesie/porażce; detektor działa na niewidzianych zadaniach; najlepszy kompromis trafność–czas z conformal prediction [A] — [SAFE, arXiv 2506.09937](https://arxiv.org/abs/2506.09937)
- INSIGHT: dynamika czasowa niepewności tokenów π0-FAST przewiduje potrzebę pomocy znacznie lepiej niż statyczne wyniki sekwencyjne [A] — [INSIGHT, arXiv 2510.01389](https://arxiv.org/abs/2510.01389)
- Ask-to-Act: MLLM jako VLA uczony online RL (nagrody od LLM) zadawać „minimalne, ale istotne” pytania przy niedookreślonych instrukcjach; +10,4–16,5 p.p. nad GPT-4o i SFT; generalizuje na nowe sceny [A] — [Ask-to-Act, arXiv 2504.00907](https://arxiv.org/abs/2504.00907)
- UPS: wybór wykonaj / doprecyzuj / poproś o interwencję; interwencje → residual learning [A] — [UPS](https://arxiv.org/abs/2602.22474)
- ASID: polityka eksploracji z symulacji maksymalizuje informację Fishera; „typowo wystarczy jeden epizod danych z realu”; losowa eksploracja zawodzi, gdy potrzebna ukierunkowana; polityka eksploracji przenosi się sim→real, choć polityka zadania nie [PT] — [ASID, arXiv 2404.12308](https://arxiv.org/abs/2404.12308)
- Poke and Strike: nagroda eksploracji = wrażliwość uprzywilejowanej polityki zadania na błąd parametru; przejście do zadania przy niepewności poniżej progu; 90% sukcesu przy eksploracji < 1,2 s vs baseline'y ≤ 40% [PT] — [Poke and Strike, arXiv 2509.00178](https://arxiv.org/abs/2509.00178)
- SPI-Active (lokomocja): maksymalizacja informacji Fishera komend eksploracji, +42–63% vs baseline'y [S] — [arXiv 2505.14266](https://arxiv.org/abs/2505.14266v1)
- Aktywna percepcja w VLA (ruch kamery/głowy, otwieranie szuflady): CoMe-VLA [A] — [arXiv 2602.04600](https://arxiv.org/abs/2602.04600); EyeVLA, ActiveVLA, SaPaVe, ActiveScale [S] — [arXiv 2511.15279](https://arxiv.org/pdf/2511.15279v1), [arXiv 2601.08325](https://arxiv.org/html/2601.08325), [arXiv 2603.12193](https://arxiv.org/html/2603.12193), [arXiv 2609.18514](https://arxiv.org/pdf/2609.18514)
- ECoT: rozumowanie w języku jest kanałem, przez który człowiek może skorygować robota (+48 p.p.) — „odpowiedź bez pytania” [PT] — [ECoT](https://arxiv.org/abs/2407.08693)

### Inferences
- Odpowiednik T24 w robotyce istnieje tylko w wąskiej wersji: „wybierz akcję, która najlepiej rozróżnia **wartości parametrów świata**” (Fisher, wrażliwość zadania). Wersja „rozróżnij **wyjaśnienia własnego błędu**” (np. usterka mojego stawu vs inna masa obiektu vs błąd percepcji) — nie znaleziona.
- Najmocniejszy wynik dla „mniej prób”: ASID (1 epizod realny) i Poke and Strike (sekundy eksploracji) — oba z gotowym symulatorem parametrycznym i znaną listą parametrów; to założenie jest dokładnie tym, czego T24 nie zakłada.
- Linia „pytaj człowieka” (KnowNo, UPS, Ask-to-Act) i linia „sonduj świat” (ASID, Poke and Strike) się nie spotykają: żadna praca nie wybiera między pytaniem człowieka a sondą fizyczną według kosztu i informacji.

### Gaps
- Brak pracy, gdzie robot wybiera akcję sondującą, by rozróżnić hipotezy o przyczynie własnej porażki, i mierzy oszczędność prawdziwych prób.
- Brak pomiaru, czy wyuczona polityka pytań (Ask-to-Act) przenosi się na nowe RODZAJE dwuznaczności (tylko nowe sceny/zadania).
- Liczby SAFE/INSIGHT/UPS niewyciągnięte (tylko abstrakty).

## Pytanie 5. Niespójności: rozumowanie a generalizacja vs ablacje compute/danych; firmy vs niezależni

### Takeaway
Twierdzenia „rozumowanie poprawia generalizację” są w większości prawdziwe w wąskim sensie (więcej sukcesu przy tych samych demonstracjach), ale mechanizmem jest dodatkowa wiedza w etykietach rozumowania i ko-trening, nie myślenie w teście; te same pola rozumowania mogą pomagać lub szkodzić zależnie od jakości etykiet; firmowe twierdzenia (Gemini Robotics 1.5, π0.5) nie mają niezależnych replikacji z liczbami, a niezależne ewaluacje pokazują lukę intencja–wykonanie. Szczegóły w sekcji „Niespójności i sprzeczności”.

### Cited Findings
- Position paper: odsetek sukcesu nie rozróżnia dopasowania semantycznego, nakładania rozkładów i prawdziwej generalizacji fizycznej; „narrative drift” [A] — [arXiv 2606.30686](https://arxiv.org/abs/2606.30686)
- Niezależny leaderboard (NVIDIA RoboLab, symulacja): π0.5 28,0%, π0-FAST 15,5%, π0 5,0%; ranking koreluje z Elo RoboArena [S] — [RoboLab](https://research.nvidia.com/labs/srl/projects/robolab/leaderboard.html); RoboArena: 7 polityk, 7 uczelni, 612 porównań parami [S] — [RoboArena, arXiv 2506.18123](https://arxiv.org/abs/2506.18123v1)
- INT-ACT: spójne intencje, chybione wykonanie OOD [A] — [arXiv 2506.09930](https://arxiv.org/abs/2506.09930)

### Inferences
- Do tez należy brać efekty z ablacji wewnątrz jednej pracy (ECoT-Lite, ERVLA, π0.5), a nie porównania między pracami i firmami.

### Gaps
- Nie znalazłem niezależnej replikacji Thinking VLA (GR 1.5) ani pełnego ECoT na innej platformie niż WidowX/Bridge.

---

## Tabela: metoda → co robi przed akcją → zysk → koszt → czy ablacje pokazują, że liczy się treść, a nie sam dodatkowy koszt

| Metoda (karta) | Co robi przed akcją (rozumowanie / wyobraźnia / pytanie / próba sondująca) | Zysk (liczby) | Koszt (opóźnienie, obliczenia) | Treść czy sam koszt? |
|---|---|---|---|---|
| ECoT (K1) | Rozumowanie: plan, podzadanie, komenda ruchu, pozycja chwytaka, boxy | +28 p.p. generalizacja vs OpenVLA; +16–18 p.p. vs Naïve CoT; +48 p.p. z 1 korektą człowieka | 7 → ~350 tokenów/krok; 1–1,2 Hz (H100 FP8) vs 3–4 Hz | Częściowo: ugruntowane pola > tylko językowe (ta sama długość? nie kontrolowano) |
| ECoT-Lite: reasoning dropout / pretraining (K2) | Rozumowanie tylko w treningu | LIBERO-90 89,4% (vs 90,8% ECoT); pretraining +5,4 p.p.; Bridge ok. +10–19% vs VLA [S] | Prędkość zwykłej VLA (~3× szybciej niż ECoT) | **Tak**: zysk bez myślenia w teście → treść jako sygnał treningowy |
| Thinking tokens (K2) | Dodatkowe niesemantyczne tokeny (czysty compute) | **−3,8 p.p.** vs baseline | Jak ECoT pod względem długości | **Tak — bezpośredni dowód**: sam compute nie pomaga (LIBERO, 1 architektura) |
| ERVLA (K20) | Rozumowanie w treningu, opcjonalne w teście | LIBERO-Plus 86,9%, VLABench 53,2%; Movement+Reasoning +5,2, pełne ECoT najwięcej | Bez obowiązkowego CoT w teście | **Tak**: różne pola różny zysk; zaszumione pola −5,6/−6,1 |
| π0.5 high-level (K19) | Podzadanie językowe przed akcją | Pełny > human HL > implicit HL > no HL > GPT-4 (liczby na wykresie) | Brak danych | **Częściowo**: implicit HL (tylko trening) drugi najlepszy |
| Gemini Robotics 1.5 Thinking (K5) | Strumień myśli przeplatany z ruchem | „Sizable improvement” w progress score (wykres) | Brak danych | Nie badano |
| CoT-VLA (K3) | Wyobraźnia: obraz podcelu | +17% real, +6% sym; ale −10 p.p. Visual, −5 Language na Bridge | 256 tokenów obrazu; spowolnienie ~7× [P] | Nie badano (ablacja tylko komponentów) |
| Do What You Say (K7) | Próbkuj sekwencje + symuluj skutki + sprawdź zgodność z planem | +8% ID, do +20% OOD, do +15% kompozycja | Wiele rolloutów symulowanych + VLM | Treść planu jako kryterium wyboru — tak, pośrednio |
| RoboMonkey (K4) | Compute w teście: N próbek + weryfikator VLM | +9 p.p. ID, +25 p.p. OOD; LIBERO-Long +7 | 16 próbek ≈ 650 ms (1,5 Hz), 28 GB H100; trening na 20 M par | Nie dotyczy (wybór, nie rozumowanie); wyrocznia → prawo potęgowe |
| V-GPS (K25) | Ranking próbek funkcją wartości offline RL | +82% real (autorzy) | Dodatkowa sieć wartości | Sporny: w SIMPLER gorszy od bazy (RoboMonkey) |
| Hume (K26) | Best-of-N wg głowicy Q (System 2, 4 Hz) + odszumianie (90 Hz) | Losowy wybór zamiast Q: −14,95% sym, −78% real [S wtórne] | Dwa systemy asynchroniczne | Tak (wartość vs losowy wybór), wg źródła wtórnego |
| MG-Select (K27) | N próbek, wybór wg KL do rozkładu z zamaskowanym kontekstem | „Konsekwentnie poprawia”, konkurencyjny z RoboMonkey [A/S] | Niższa latencja niż RoboMonkey [S] | Nie dotyczy |
| V-JEPA 2-AC MPC (K10) | Wyobraźnia: plan CEM w przestrzeni reprezentacji, co krok | Pick&place 80%/65% vs Octo 15%/10% | **16 s/akcję** (RTX 4090) | Nie dotyczy; wymaga obrazów podcelów |
| Cosmos jako model świata (K10) | Wyobraźnia: dyfuzja wideo + CEM | Reach 80%, słabo na interakcjach | **4 min/akcję** | — |
| DreamGen (K8) | Wyobraźnia offline: generuj wideo → pseudo-akcje → trening | Nowe środowiska 0% → 28,5%; nowe zachowania 11,2% → 43,2%; realnie +9 do +24 p.p. | 54 h × 1500 L40 na 240k próbek | Zysk rośnie z jakością fizyki modelu wideo (DreamGen Bench) — treść ma znaczenie |
| Ctrl-World (K11) | Wyobraźnia: rollout polityki w modelu świata (ewaluacja + dane) | +44,7% po SFT na wyobrażonych sukcesach; rangowanie polityk | Brak danych | — |
| VPP (K23) | Wyobraźnia ukryta: reprezentacje przewidujące przyszłość | +18,6% CALVIN (względnie), +31,6% real | Duży model dyfuzji wideo jako enkoder | Nie badano wprost |
| KnowNo (K9) | Pytanie: conformal prediction → zapytaj, gdy >1 opcja | −14% pomocy (krok), −8% (próba); do −24% w symulacji | Tani (kalibracja na zbiorze i.i.d.) | Nie dotyczy |
| SAFE / INSIGHT (K12, K13) | Detekcja porażki / wyzwalacz prośby o pomoc z cech/niepewności VLA | Liczby niewyciągnięte | Mały klasyfikator | — |
| Ask-to-Act (K15) | Pytanie: RL uczy, które pytanie zadać | +10,4–16,5 p.p. vs GPT-4o, SFT | Online RL w symulacji, nagrody od LLM | — |
| UPS (K14) | Pytanie lub prośba o interwencję zależnie od typu niepewności | „Minimalizuje interwencje” (bez liczb w abstrakcie) | Kalibracja conformal + residual learning | — |
| ASID (K16) | Próba sondująca: maks. informacja Fishera o parametrach | Zwykle 1 epizod realny wystarcza; losowa eksploracja zawodzi | Trening eksploracji w symulacji + SysID | Tak: ukierunkowana sonda > losowa (symulacja) |
| Poke and Strike (K17) | Próba sondująca: maks. wrażliwość zadania na błąd parametru; stop przy niskiej niepewności | 90% vs ≤40%; eksploracja < 1,2 s | RL w symulacji z polityką uprzywilejowaną | Tak: nagroda „task-informed” > baseline'y |
| Aktywna percepcja VLA (K18) | Próba sondująca percepcyjna: ruch kamery/głowy, odsłanianie | Zyski na benchmarkach (bez liczb w wyciągu) | Dodatkowe wymiary akcji / dane | Nie badano |

---

## Karty źródeł (K1–K28)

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

### K25. V-GPS — Steering Your Generalists: Improving Robotic Foundation Models via Value Guidance (Nakamoto, Mees, Kumar, Levine; 2024; CoRL 2024, PMLR v270; arXiv 2410.13816) [A + S]
URL: https://arxiv.org/abs/2410.13816
- Ranking akcji generalistycznej polityki (Octo, RT-1-X, OpenVLA i in. — 5 polityk) funkcją wartości z offline RL, bez dostępu do wag polityki; 12 zadań, kilka platform. Wg snippetu: +82% w realnych zadaniach [S]. Ograniczenia [S]: polityka musi próbkować stochastycznie; dodatkowy koszt czasu.
- **Sprzeczność:** w niezależnym porównaniu RoboMonkey (SIMPLER) V-GPS + OpenVLA < samo OpenVLA (K4).

### K26. Hume: Introducing System-2 Thinking in Visual-Language-Action Model (2025; arXiv 2505.21432) [A + S wtórne]
URL: https://arxiv.org/abs/2505.21432
- System 2: głowica wartości (state-action value) na VLA, powtarzane próbkowanie kandydatów i wybór wg Q („value-guided thinking”); System 1: lekka polityka odszumiająca wybrany kandydat w czasie rzeczywistym, asynchronicznie. Abstrakt: bije SOTA VLA w symulacji i na robotach (bez liczb). Wg wtórnego omówienia (alphaXiv): System 2 4 Hz, System 1 90 Hz; losowy wybór zamiast Q −14,95% (sym) i −78% (real) — **niezweryfikowane w oryginale**.

### K27. MG-Select — Verifier-free Test-Time Sampling for Vision-Language-Action Models (2025; ICLR 2026; arXiv 2510.05681) [A]
URL: https://arxiv.org/abs/2510.05681
- Twierdzi, że zewnętrzne weryfikatory „wymagają dodatkowego treningu i nie generalizują na niewidziane warunki”. Pewność = KL między rozkładem tokenów akcji a rozkładem referencyjnym tej samej VLA z losowo zamaskowanym stanem i językiem; trening z dropoutem warunków. „Konsekwentnie poprawia” bazowe modele w symulacji i realnie; wg wyszukiwarki konkurencyjny z RoboMonkey i szybszy [S].

### K28. Niezależne ewaluacje generalistycznych polityk: RoboArena (arXiv 2506.18123) i NVIDIA RoboLab leaderboard [S]
URL: https://arxiv.org/abs/2506.18123v1 ; https://research.nvidia.com/labs/srl/projects/robolab/leaderboard.html
- RoboArena: rozproszone porównania A/B (7 polityk, 7 uczelni, 612 porównań par, platforma DROID) [S]. RoboLab (symulacja, strona NVIDIA): π0.5 28,0%, π0-FAST 15,5%, π0 5,0%, ranking koreluje z Elo RoboArena [S]. Nie znalazłem niezależnej ewaluacji z porównaniem „rozumowanie włączone/wyłączone”.

---

## Słowa kluczowe i nazwy zjawisk

**Rozumowanie w VLA:** Embodied Chain-of-Thought (ECoT); Naïve CoT (tylko językowe podzadania); grounded reasoning (bounding boxes, gripper position, MOVE primitives); visual chain-of-thought / subgoal image generation (CoT-VLA); Thinking VLA / Embodied Thinking (Gemini Robotics 1.5); high-level inference, explicit HL vs implicit HL (π0.5); ECoT-Lite: reasoning dropout, reasoning pre-training, reasoning co-training, reasoning scaffolding, thinking tokens; CoT contamination (ERVLA); knowledge insulation; dual-system / System 2 thinking (Hume); latent reasoning / latent semantic scaffolding (arXiv 2609.04893). **Wierność:** functional vs faithful reasoning; reasoning–action alignment; Embodied Chain-of-Thought Faithfulness Gap; intention–execution gap („good intentions”); narrative drift; identifiability gap; Pinocchio critic.
**Wyobraźnia:** video world model; neural trajectories; latent action model; inverse dynamics model (IDM); DreamGen Bench („instruction following”, „physics following”); predictive visual representations (VPP); action-conditioned world model (V-JEPA 2-AC); MPC z cross-entropy method (CEM); image subgoals; error accumulation in autoregressive rollouts; world model as policy evaluator (Pearson r, MMRV, rangowanie); Policy2Vec; pose-conditioned memory retrieval; Physics-IQ; „pixel predictors” vs physical understanding.
**Compute w teście:** test-time scaling; repeated sampling + verification (generate-and-verify); exponentiated power law (action error vs number of samples); Gaussian perturbation + majority voting; synthetic action preferences; Value-Guided Policy Steering (V-GPS); policy steering; Best-of-N z głowicą Q; verifier-free selection (MG-Select); overconfident VLM verifiers.
**Pytania i sondy:** uncertainty alignment; conformal prediction (prediction set, coverage 1−ε, exchangeability); help rate; Know When You Don't Know (KnowNo); introspective planning; multitask failure detection (SAFE); help triggers (INSIGHT); clarification questions (Ask-to-Act, Ask-to-Clarify arXiv 2509.15061); act / ask / learn (UPS); human-gated vs robot-gated continual learning; active perception / next-best-view / active vision; interactive perception; active system identification (ASID); Fisher information exploration; task-informed exploration (Poke and Strike); privileged task policy sensitivity; uncertainty-based switching exploration → task.

## Wyniki negatywne i spory

1. **Sam compute nie pomaga:** „thinking tokens” −3,8 p.p. względem baseline'u (LIBERO-90) — [ECoT-Lite](https://arxiv.org/abs/2505.08243).
2. **Myślenie w teście bywa zbędne:** na wąskim LIBERO-90 reasoning dropout działa tak samo z generowaniem rozumowania i bez — [ECoT-Lite](https://arxiv.org/abs/2505.08243); π0.5 „implicit HL” drugi najlepszy — [π0.5](https://arxiv.org/abs/2504.16054).
3. **Zła treść szkodzi:** pola Gripper/Bounding box z detektora przy pretreningu −5,6 i −6,1 pkt („CoT contamination”) — [ERVLA](https://arxiv.org/abs/2606.03784).
4. **Wizualne CoT nie wszędzie lepsze:** CoT-VLA na Bridge-V2 gorsze od OpenVLA w kategoriach Visual (65 vs 75%) i Language (70 vs 75%) — [CoT-VLA](https://arxiv.org/abs/2503.22020).
5. **Duży LLM bez danych robota jako planer jest najgorszy** (GPT-4 zero-shot w π0.5) — [π0.5](https://arxiv.org/abs/2504.16054).
6. **Intencje ≠ wykonanie:** VLA OOD mają spójne plany, ale chybione akcje; fine-tuning eroduje rozumowanie VLM — [INT-ACT](https://arxiv.org/abs/2506.09930); akcje nie realizują własnego planu, zwłaszcza OOD — [Do What You Say](https://arxiv.org/abs/2510.16281).
7. **Weryfikator może zaszkodzić:** V-GPS + OpenVLA < OpenVLA w SIMPLER — [RoboMonkey](https://arxiv.org/abs/2506.17811); zewnętrzne weryfikatory nie generalizują — [MG-Select](https://arxiv.org/abs/2510.05681); VLM-weryfikatory nadmiernie pewne — [UPS](https://arxiv.org/abs/2602.22474).
8. **Długa wyobraźnia zawodzi:** V-JEPA 2 — błąd rośnie z długością rolloutu, potrzebne podcele; wrażliwość na kamerę; Cosmos 4 min/akcję i słaby na interakcjach — [V-JEPA 2](https://arxiv.org/abs/2506.09985).
9. **Modele wideo nie rozumieją fizyki** (Physics-IQ) — [arXiv 2501.09038](https://arxiv.org/abs/2501.09038); sędzia fizyki w DreamGen „halucynuje” — [DreamGen](https://arxiv.org/abs/2505.12705); pretrenowane modele świata niedoszacowują polityk — [WEAVER](https://arxiv.org/pdf/2606.13672) [S].
10. **Gwarancje pytania są warunkowe:** KnowNo nie kalibruje niepewności percepcji ani polityki niskiego poziomu i wymaga i.i.d. — [KnowNo](https://arxiv.org/abs/2307.01928).
11. **Sondy:** losowa eksploracja zawodzi tam, gdzie potrzebna ukierunkowana; wyuczony estymator parametrów nie generalizuje na niewidziane trajektorie — [ASID](https://arxiv.org/abs/2404.12308).
12. **Spór o weryfikowalność:** sukces na benchmarku nie identyfikuje źródła kompetencji — [Position, arXiv 2606.30686](https://arxiv.org/abs/2606.30686).

## Niespójności i sprzeczności

1. **Te same pola rozumowania — przeciwny znak.** ECoT: boxy i pozycja chwytaka są kluczem (ECoT bije Naïve CoT o 16–18 p.p.) — [ECoT](https://arxiv.org/abs/2407.08693); ERVLA: te same pola z detektora szkodzą (−5,6/−6,1) bez dropoutu — [ERVLA](https://arxiv.org/abs/2606.03784). Możliwe pogodzenie: ECoT oceniał na Bridge (te same etykiety co trening), ERVLA na VLABench po pretreningu na Bridge — szum etykiet przenosi się jako błąd; nierozstrzygnięte.
2. **Czy myślenie w teście jest potrzebne?** Firmy (GR 1.5 „sizable improvement”, π0.5 pełny model najlepszy) i ECoT na Bridge: tak; ECoT-Lite na LIBERO i ERVLA: większość zysku bez myślenia w teście. Pogodzenie: zależy od różnorodności danych i liczby kroków zadania (hipoteza, nie wynik).
3. **V-GPS:** +82% realnie wg autorów — [V-GPS](https://arxiv.org/abs/2410.13816) [S] vs gorszy od bazy w SIMPLER wg RoboMonkey — [RoboMonkey](https://arxiv.org/abs/2506.17811). Różne zadania, różne bazowe polityki i różny rozkład — weryfikator jest kruchy poza rozkładem uczenia.
4. **Wierność:** ECoT — łańcuchy „często silnie korelują” z akcjami (jakościowo) vs „Do What You Say” i INT-ACT — rozjazd plan–akcja częsty OOD (ilościowo +20% po wymuszeniu zgodności). Rozumowanie najbardziej rozjeżdża się z akcją dokładnie tam, gdzie miało pomagać.
5. **Liczby zmieniane między wersjami:** VPP — CALVIN 28,1% → 18,6% (względnie), realnie 28,8% → 31,6% [S] — [VPP](https://arxiv.org/abs/2412.14803).
6. **Firmy vs niezależni:** π0.5 „lepszy od wyroczni human HL” (raport firmy) vs RoboLab (symulacja, strona NVIDIA): π0.5 28,0% sukcesu [S]; Gemini Robotics 1.5 bez publicznych liczb w tekście i bez niezależnej oceny. Porównania nieporównywalne (inne zadania) — ale żadnej niezależnej replikacji „thinking on/off” nie znalazłem.
7. **„Wyobraźnia oszczędza realne próby”** vs koszt: DreamGen zmniejsza teleoperację do 1 zadania w 1 środowisku, ale kosztem ok. 81 tys. GPU-h i ręcznych klatek startowych; V-JEPA 2 „zero-shot” wymaga obrazów celu od człowieka — porównanie z Octo nierówne informacyjnie.
8. **Gwarancja KnowNo vs nieskalibrowane VLA:** KnowNo daje gwarancję pokrycia przy i.i.d.; UPS i MG-Select wskazują, że VLM/weryfikatory są nadmiernie pewne i nie generalizują — gwarancja przestaje obowiązywać w OOD, gdzie pytanie jest najbardziej potrzebne.

## Luki i kandydaci na tezy

(Testy poniżej są jednolinijkowymi propozycjami — NIC nie uruchamiałem. Miara wg protokołu projektu: prawdziwe próby (epizody w symulowanym świecie „rzeczywistym”) do kryterium po zmianie, przy tym samym budżecie, koszt z góry podany osobno; ciała: ramię 2-członowe z momentem `src/sim/arm.py` i SO-ARM100 z serwami pozycyjnymi `src/sim/so100.py`; ramiona obowiązkowe: uczeń bez mechanizmu, tania metoda klasyczna, kontrola negatywna.)

**L1. „Rozumowanie robota = destylacja cudzej wiedzy, nie obliczenie” (wątek „myślenie”).**
- Rozumowanie: ECoT-Lite (thinking tokens −3,8 p.p.; dropout ≈ ECoT), π0.5 (implicit HL drugi), ERVLA (pola z szumem szkodzą) → korzyść wnosi INFORMACJA w etykietach rozumowania, której nie ma w danych akcji; sam compute nic nie daje. Teza: rozumowanie przed akcją skraca liczbę prób do kryterium tylko wtedy, gdy jego treść niesie informację spoza danych akcji; treść potasowana między epizodami tej samej długości i tokeny-wypełniacze dają ≤ 0.
- Zapytania: „embodied chain-of-thought reasoning VLA ablation what matters training strategies efficient”; „reasoning VLA chain-of-thought does not improve generalization negative result benchmark evaluation 2026”; pobrane arXiv 2407.08693, 2505.08243, 2504.16054, 2606.03784.
- Test: w arm.py (sięganie do celu wskazanego atrybutem wśród dystraktorów) i so100 (chwyt wybranego obiektu) trenuj politykę z (a) prawdziwym podcelem/współrzędną celu jako tokenem rozumowania, (b) tym samym tokenem potasowanym między epizodami, (c) wypełniaczami tej samej długości, (d) bez — przewidywanie: próby do kryterium na nowych układach a < d ≈ c ≤ b; ODRZUCONE, jeśli c lub b ≤ 0,8 × d w obu ciałach.

**L2. „Myślenie w teście pomaga tylko przy różnorodności i rozgałęzieniach.”**
- Rozumowanie: ECoT-Lite — na wąskim LIBERO generowanie w teście zbędne, na Bridge pomaga; GR 1.5 — zysk w zadaniach wieloetapowych. Teza: przewaga jawnego rozumowania w teście nad zinternalizowanym (dropout) rośnie z liczbą różnych zadań w treningu i z liczbą punktów decyzyjnych w zadaniu, a przy jednym zadaniu = 0.
- Zapytania: jak w L1 + „Gemini Robotics 1.5 thinking VLA "think before acting" ablation embodied thinking”.
- Test: w obu ciałach trenuj z reasoning dropout na 1/4/16/64 wariantach zadań (sekwencje 1–4 podcelów), porównaj ewaluację z generowaniem podcelu i bez — przewidywanie: różnica rośnie monotonicznie z liczbą wariantów i podcelów; ODRZUCONE, jeśli przy 64 wariantach i 4 podcelach różnica < 10% prób do kryterium.

**L3. „Wyobraźnia VLA tylko krótka i źle znosi lokalne zmiany” (łączy z LoCA z poprzedniej notatki).**
- Rozumowanie: V-JEPA 2 sam przyznaje kumulację błędu i wykładniczą przestrzeń szukania; działa z planowaniem co krok i podcelami; żadna praca nie testuje lokalnej zmiany świata dla modeli świata w VLA.
- Zapytania: „V-JEPA 2 action-conditioned world model planning zero-shot robot success rate MPC”; „world model policy evaluation robot correlation real success Ctrl-World WorldEval video model evaluate VLA”; „video generation models physics understanding Physics-IQ benchmark …”.
- Test: ucz model dynamiki (latent, ensemble) + CEM-MPC w arm.py i so100, horyzont 1/3/10/30, potem lokalna zmiana (luz lub masa w jednym stawie) — przewidywanie: sukces maleje powyżej H ≈ 3–10, a po lokalnej zmianie MPC z modelem potrzebuje ≥ tyle prób co uczeń model-free z replayem; kontrola negatywna: bez zmiany przewaga MPC przy krótkim H istnieje.

**L4. „Weryfikator jest wąskim gardłem compute w teście.”**
- Rozumowanie: z wyrocznią prawo potęgowe (RoboMonkey); z wyuczonym weryfikatorem — V-GPS raz +82%, raz gorzej niż baza; MG-Select: weryfikatory nie generalizują. Teza: zysk best-of-N z wyuczonym weryfikatorem nasyca się przy małym N i odwraca się pod przesunięciem dynamiki, podczas gdy z wyrocznią rośnie dalej.
- Zapytania: „RoboMonkey scaling test-time sampling verification vision-language-action”; „V-GPS value-guided policy steering …”; „Hume system-2 value-guided thinking … MG-Select …”.
- Test: w obu ciałach best-of-N (N = 1…64) z wyrocznią vs krytykiem Q uczonym offline, ocena w rozkładzie i po zmianie tarcia/opóźnienia — przewidywanie: pod zmianą krzywa krytyka ma maksimum przy N ≤ 8 i przy N = 64 spada poniżej N = 1; ODRZUCONE, jeśli krytyk monotonicznie poprawia w obu ciałach.

**L5. „T24 w robotyce: sonda rozróżniająca wyjaśnienia własnego błędu” — największa luka.**
- Rozumowanie: ASID (Fisher) i Poke and Strike (wrażliwość zadania) wybierają sondy, ale dla **parametrów świata** przy znanej liście parametrów i gotowym symulatorze; SAFE/INSIGHT **wykrywają** porażkę, ale nie sondują; KnowNo/Ask-to-Act pytają **człowieka**. Nikt nie wybiera akcji, która rozróżnia hipotezy „usterka mojego ciała vs zmiana obiektu vs błąd percepcji” po własnej porażce i nie mierzy oszczędzonych prób. Teza: po porażce sonda wybrana wg oczekiwanego zysku informacji o hipotezach przyczyny skraca próby do kryterium o ≥ 2× vs sonda losowa i vs standardowe pobudzenie do identyfikacji wszystkich parametrów.
- Zapytania: „ASID active exploration system identification robot Fisher information exploration policy sim-to-real few real trials”; „robot learns information-gathering probing action interactive perception object property physical parameters reinforcement learning 2025”; „active perception VLA information gathering camera movement uncertainty manipulation 2025”; „VLA asks for help uncertainty clarification question robot 2025”.
- Test: w arm.py i so100 wstrzyknij jedną z K usterek (luz, opóźnienie, zmiana masy chwytanego obiektu, zmiana wzmocnienia), po pierwszej porażce agent wybiera sondę (EIG nad hipotezami) vs losową vs pełne pobudzenie + najmniejsze kwadraty (`src/learning/sysid6.py`) — przewidywanie: mediana prób do kryterium EIG ≤ 0,5 × losowa i ≤ klasyczna SysID; kontrola negatywna: bez usterki przewaga znika.

**L6. „Pytać człowieka czy sondować świat?” (T26 × KnowNo/UPS/ASID).**
- Rozumowanie: linie „pytaj człowieka” (KnowNo, UPS, Ask-to-Act: +10,4–16,5 p.p.) i „sonduj świat” (ASID, Poke and Strike) nie spotykają się; nikt nie wybiera między pytaniem (koszt człowieka) a sondą (koszt próby) wg informacji na jednostkę kosztu. Teza: polityka wybierająca kanał wg informacji/koszt osiąga kryterium przy niższym łącznym koszcie (pytania + próby) niż każda z czystych strategii i niż próg conformal stosowany tylko do pytań.
- Zapytania: jak w L5 + „independent evaluation pi0 pi0.5 VLA …” (dla kontekstu ewaluacji).
- Test: w obu ciałach cel dwuznaczny (który z 3 celów) i/lub ukryta usterka; dostępne „zapytaj: czy cel i?” (koszt c) i ruchy sondujące; porównaj politykę informacja/koszt vs zawsze-pytaj vs KnowNo-próg vs tylko-sondy przy c ∈ {0,5; 2; 8} prób — przewidywanie: polityka mieszana minimalizuje łączny koszt przy każdym c; ODRZUCONE, jeśli przy którymkolwiek c czysta strategia jest lepsza o > 10%.

**L7. „Korzyść OOD z rozumowania wymaga wierności.”**
- Rozumowanie: functional ≠ faithful (arXiv 2607.04681); rozjazd plan–akcja największy OOD (Do What You Say, INT-ACT). Teza: między ziarnami/wariantami treningu korzyść OOD z rozumowania koreluje dodatnio z wiernością mierzoną interwencją (zmiana tokenu podcelu → zmiana akcji w przewidywalnym kierunku).
- Zapytania: „faithfulness reasoning VLA actions consistent with reasoning robot chain-of-thought”.
- Test: w obu ciałach polityki z tokenem podcelu, ≥ 12 ziaren; wierność = odsetek interwencji na tokenie, po których akcja zmienia się zgodnie z nowym podcelem; korzyść OOD = próby do kryterium na nowych celach vs bez rozumowania — POTWIERDZONE, jeśli r > 0,5 w obu ciałach; ODRZUCONE, jeśli r ≤ 0 w którymkolwiek.

