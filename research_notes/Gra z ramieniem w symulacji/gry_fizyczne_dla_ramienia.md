# Gry i benchmarki „rozumowania fizycznego” dla ramienia robota — katalog mechanik i pomiarów (materiał do własnej gry z odkrywaniem reguł na SO-101 w MuJoCo)

Data notatek: 2026-12-10. Oznaczenia poziomu dowodu:
- **[PEŁNY]** — przeczytany pełny tekst (HTML/PDF/PMC/README) albo jego główna część,
- **[ABS]** — tylko streszczenie (abstrakt) arXiv,
- **[SNIPPET]** — tylko fragment z wyszukiwarki / strony projektu,
- **[PAM]** — z pamięci modelu (wiedza do ~czerwca 2026), NIE sprawdzone w tej sesji; traktować jako hipotezę do weryfikacji.

Uwaga o nazwach: „Ravens” = benchmark z pracy o Transporter Networks (Zeng i in., 2020, symulator PyBullet) — **nie** ma nic wspólnego z testem „Matryce Ravena” (Raven's Progressive Matrices) z psychologii. VIMA-Bench jest zbudowany na tym symulatorze Ravens.

Uwaga o świeżości: większość klasycznych benchmarków jest z lat 2019–2023 (oznaczone „STARE”). Z lat 2025–2026 znalazłem: Zenkri i Brock 2026 (lockbox + LLM), benchmark VLA na SO-101 (czerwiec 2026), ERIQ (grudzień 2025), DeepPHY (sierpień 2025), MuJoCo Playground z zadaniami SO-101.

---

## 1. Benchmarki indukcji reguł / celu w manipulacji (VIMA, Ravens/CLIPort, KITE, LIBERO, CALVIN, ManiSkill, RLBench, Meta-World, Alchemy, Virtual Tools, PHYRE, CREATE, OPEn, TDW)

### Takeaway
Prawie żaden benchmark manipulacji robota nie każe **odkrywać ukrytej reguły przez działanie** — zwykle reguła jest podana (tekst, obraz, demonstracja), a mierzy się, czy policy ją wykona na nowych obiektach/zadaniach (VIMA L1–L4, LIBERO, CALVIN, Meta-World ML45). Prawdziwe „odkrywanie ukrytej struktury przez eksperymenty” jest w grach nie-robotycznych: Alchemy (ukryta chemia), Virtual Tools i PHYRE (puzzle fizyczne w kilku próbach), blicket — i tam właśnie agenci RL wypadają najgorzej. To jest luka, w którą może wejść nasza gra.

### Cited Findings

**VIMA-Bench (Jiang i in., 2022/ICML 2023) — STARE**
- „Tysiące” proceduralnie generowanych zadań stołowych; prompt przeplata tekst i obrazy (one-shot imitacja, instrukcja językowa, cel wizualny); ponad 600 tys. trajektorii eksperckich; jedyna miara: odsetek sukcesów (success rate) [ABS] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)
- 17 szablonów zadań w 6 kategoriach: proste manipulowanie (zad. 01–03), osiąganie celu wizualnego (04–05), **ugruntowanie nowego pojęcia** (06–09), imitacja z jednego filmu (10–11), **spełnianie ograniczeń wizualnych** (12–13), **rozumowanie wizualne** (14–17) [PEŁNY, częściowo] — [arXiv HTML 2210.03094v2](https://arxiv.org/html/2210.03094v2)
- Poziomy uogólnienia: **L1** – nowe ustawienie obiektów (prompt znany); **L2** – nowe kombinacje znanych obiektów i tekstur; **L3** – nowe obiekty/tekstury; **L4** – nowe zadania z nowym szablonem promptu [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2210.03094v2)
- Przestrzeń akcji: prymitywy parametryzowane pozą chwytaka (pick-and-place, wipe/zamiatanie); symulator = rozszerzony Ravens [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2210.03094v2)
- VIMA do 2,9× lepsza od alternatyw w najtrudniejszym ustawieniu zero-shot; 2,7× lepsza przy 10× mniej danych; u modeli bazowych spadek między poziomami nawet ~20%, u VIMA spadek na L4 ok. o połowę mniejszy [ABS/PEŁNY] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)
- Nazwy szablonów (z pamięci): visual_manipulation, scene_understanding, rotate, rearrange, rearrange_then_restore, novel_adj, novel_noun, novel_adj_and_noun, twist („nowy czasownik” zdefiniowany przykładami), follow_motion, follow_order, sweep_without_exceeding, sweep_without_touching, same_texture, same_shape, manipulate_old_neighbor, pick_in_order_then_restore [PAM] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)

**Ravens / Transporter Networks (Zeng i in., 2020) i CLIPort (Shridhar i in., 2021) — STARE**
- Ravens: 10 zadań w PyBullet, ramię UR5 z przyssawką: m.in. block-insertion, place-red-in-green, towers-of-hanoi, align-box-corner, stack-block-pyramid, palletizing-boxes, assembling-kits, packing-boxes, manipulating-rope, sweeping-piles; miara: sukces przy 1/10/100/1000 demonstracjach [PAM] — [arXiv 2010.14406](https://arxiv.org/abs/2010.14406)
- CLIPort dodał zadania sterowane językiem (np. put-blocks-in-bowls, packing-shapes, separating-piles) z podziałem na „widziane/niewidziane” kolory i kształty [PAM] — [arXiv 2109.12098](https://arxiv.org/abs/2109.12098)

**KITE (Sundaresan i in., CoRL 2023) — STARE**
- Polityki warunkowane punktami kluczowymi (keypoints) z instrukcji językowej; zadania: stołowe przestawianie wg instrukcji, chwyt semantyczny (za konkretną część obiektu), długi łańcuch (np. robienie kawy) [PAM] — [arXiv 2306.16605](https://arxiv.org/abs/2306.16605)

**LIBERO (Liu i in., NeurIPS 2023 D&B) — STARE**
- 130 zadań; zestawy LIBERO-Spatial, -Object, -Goal (ten sam układ, różny cel), -Long/-10, -90; projektowany pod uczenie ciągłe (lifelong) i transfer wiedzy deklaratywnej/proceduralnej [PAM] — [arXiv 2306.03310](https://arxiv.org/abs/2306.03310)

**CALVIN (Mees i in., RA-L 2022) — STARE**
- 34 zadania, 4 środowiska A–D, łańcuchy 5 kolejnych instrukcji językowych; miara: średnia długość wykonanego łańcucha (0–5); podział ABC→D testuje nowe środowisko [PAM] — [arXiv 2112.03227](https://arxiv.org/abs/2112.03227)

**RLBench (James i in., 2020), ManiSkill2/3 — STARE / aktualizowane**
- RLBench: 100 zadań w CoppeliaSim, ramię Franka, demonstracje generowane automatycznie [PAM] — [arXiv 1909.12271](https://arxiv.org/abs/1909.12271)
- ManiSkill3: symulator SAPIEN, równoległa symulacja na GPU, rodziny zadań stołowych, mobilnych i zręcznych [PAM] — [arXiv 2410.00425](https://arxiv.org/abs/2410.00425)

**Meta-World (Yu i in., 2019) — STARE**
- 50 różnych zadań manipulacji (Sawyer, MuJoCo); pojedyncze zadania (także z losową pozycją obiektu) da się nauczyć, ale uczenie wielu naraz jest „dużo trudniejsze, nawet przy 10 zadaniach treningowych” [ABS] — [arXiv 1910.10897](https://arxiv.org/abs/1910.10897)
- Podziały: ML1 (jedno zadanie, nowe cele), ML10 (10 treningowych + 5 testowych), ML45 (45 + 5 testowych), MT10/MT50 (wielozadaniowość bez testu na nowych); w oryginalnej pracy sukces meta-RL na 5 nowych zadaniach ML45 był niski (rzędu 20–40% dla MAML/RL²/PEARL) [PAM — liczby do sprawdzenia] — [arXiv 1910.10897](https://arxiv.org/abs/1910.10897)

**Alchemy (Wang i in., DeepMind, NeurIPS 2021 D&B) — STARE, ale najbliższe naszej idei**
- Gra 3D (Unity) + wersja symboliczna; **ukryta struktura przyczynowa losowana od nowa w każdym epizodzie** [PEŁNY] — [arXiv HTML 2102.02926v3](https://arxiv.org/html/2102.02926v3)
- Epizod = 10 prób; próba = 60 s (1800 klatek); 3 kamienie (rozmiar, kolor, kształt), wartości −3/−1/+1/+15; 12 mikstur w 6 barwach, w parach przeciwnych (jedna cofa działanie drugiej); punkty tylko za kamienie wrzucone do kociołka [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2102.02926v3)
- „Chemia” = sześcian: 8 wierzchołków to wyglądy kamienia, mikstury przesuwają po krawędziach; krawędzie mogą być usunięte (wąskie gardła); 167 424 możliwe chemie [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2102.02926v3)
- Wyniki (średnia ± SE, 1000 epizodów): IMPALA 140,2; V-MPO 156,2; V-MPO symboliczne 155,4; **losowa heurystyka 145,7**; **idealny obserwator 284,4**; wyrocznia (zna chemię) 288,5 [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2102.02926v3)
- Agent nie redukował niepewności co do chemii, nie korzystał z par przeciwnych mikstur — „powierzchowna, ślepa na strukturę heurystyka”; podanie mu prawdziwej chemii lub stanu przekonań idealnego obserwatora albo dodanie pomocniczych strat predykcji cech mocno podnosiło wynik [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2102.02926v3)
- Brak liczbowych wyników ludzi (tylko nieformalnie: gra ciekawa i trudna) [PEŁNY] — [arXiv HTML](https://arxiv.org/html/2102.02926v3)

**Virtual Tools (Allen, Smith, Tenenbaum, PNAS 2020) — STARE, wzorzec pomiaru ludzie vs model**
- Gra 2D: wybierz 1 z 3 narzędzi i postaw je w scenie fizycznej, by czerwony obiekt trafił do zielonego obszaru; jedna akcja na próbę, potem reset; max 2 minuty na poziom [PEŁNY] — [PMC 7703630](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- 30 poziomów (20 główne + 10 walidacyjne); 94 osoby z MTurk (każda 14 poziomów) + 50 w walidacji [PEŁNY] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- Ludzie: średnio 81% rozwiązanych (od 31% do 100% zależnie od poziomu); średnio **4,5 próby** na poziom (od 1,5 do 9,4) [PEŁNY] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- Model SSUP (próbkuj z obiektowego priora → symuluj zaszumioną fizyką → aktualizuj politykę): średnio 4,24 próby vs 4,48 u ludzi; korelacja liczby prób r=0,71, trafności r=0,86; na walidacji bez strojenia r=0,85 i 0,95 [PEŁNY] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- DQN z aktualizacją: najgorszy, najwięcej prób, sukces „ledwie powyżej przypadku” [PEŁNY] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- Miary porównania: korelacja i RMSE liczby prób i odsetka rozwiązań per poziom, krzywe skumulowanych rozwiązań, rozkład pierwszej i ostatniej akcji [PEŁNY] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)

**PHYRE (Bakhtin i in., 2019) — STARE**
- Puzzle 2D: postaw 1 kulkę (tier B, akcja 3D ciągła) lub 2 kulki (tier 2B, 6D), by dwa obiekty się zetknęły; miara **AUCCESS** (0–100, wyższa gdy potrzeba mniej prób; zwykle do 100 prób) [SNIPPET] — [arXiv 1908.05656](https://arxiv.org/abs/1908.05656)
- Uogólnienie: within-template (nowe warianty znanego szablonu) vs cross-template (całe nowe szablony); DQN offline: ~77 (B) / ~67 (2B) within, ale tylko ~37 / ~23 cross; najlepsze raportowane ~86 within i ~56 cross [SNIPPET, z przeglądu 2023] — [arXiv 2312.10728](https://arxiv.org/pdf/2312.10728)
- Nie znalazłem w tej sesji liczbowego AUCCESS ludzi [SNIPPET] — [Meta AI blog](https://ai.meta.com/research/publications/phyre-a-new-benchmark-for-physical-reasoning/)

**DeepPHY (2025) — NOWE**
- Zbiera kilka środowisk rozumowania fizycznego o różnej trudności, test dla VLM-agentów; wniosek: nawet najlepsze VLM „nie przekładają opisowej wiedzy fizycznej na precyzyjne, predykcyjne sterowanie” [ABS] — [arXiv 2508.05405](https://arxiv.org/abs/2508.05405)

**CREATE, OPEn, ThreeDWorld/Physion — STARE**
- CREATE (Jain i in., ICML 2020): 2D „łańcuch reakcji” z narzędziami; test uogólnienia na **nowe, niewidziane akcje/narzędzia** [PAM] — [arXiv 2002.01048](https://arxiv.org/abs/2002.01048)
- OPEn (Gan i in., 2021, na TDW): agent najpierw bawi się swobodnie bez zadania, potem ocena na zadaniach pochodnych — mierzy wartość eksploracji bez nagrody [PAM] — [arXiv 2110.06912](https://arxiv.org/abs/2110.06912)
- Physion (Bear i in., 2021, TDW): 8 scenariuszy (domino, podparcie, zderzenie, zawieranie, spadanie, łączenie, toczenie, okrywanie), przewidywanie kontaktu; ludzie lepsi od modeli [PAM] — [arXiv 2106.08261](https://arxiv.org/abs/2106.08261)

**ERIQ (grudzień 2025) — NOWE**
- 6 tys.+ par pytanie–odpowiedź w 4 wymiarach rozumowania ucieleśnionego, oddzielone od wykonania ruchu; silna korelacja między wynikiem w ERIQ a uogólnianiem VLA end-to-end [SNIPPET] — [arXiv 2512.24125](https://arxiv.org/abs/2512.24125)

### Inferences
- Wzorzec pomiaru do skopiowania (mechanika własna, pomiar sprawdzony): **liczba prób do rozwiązania + krzywa skumulowanych rozwiązań + porównanie do ludzi** (Virtual Tools) oraz **wynik vs losowa heurystyka vs idealny obserwator** (Alchemy). Ta druga trójka pozwala powiedzieć, ile „rozumienia” jest w wyniku — agent Alchemy był bliżej losowego niż idealnego.
- Poziomy uogólnienia VIMA (L1 ustawienie → L2 kombinacje → L3 nowe obiekty → L4 nowe zadania) i PHYRE (within vs cross-template) to gotowa drabinka trudności dla naszej gry: ta sama reguła/nowe ułożenie → nowe kombinacje cech → nowe obiekty → nowa rodzina reguł.
- W Alchemy ukryta struktura jest losowana co epizod, a w obrębie epizodu stała przez 10 prób — to dokładnie format „meta-epizodu”, który przenosi się na ramię: reguła stała przez N prób, potem losowana od nowa.
- Ograniczenie Alchemy dla nas: 60 s / próba i nawigacja 3D; dla SO-101 akcje będą wolniejsze i droższe — trzeba mało prób (3–10) i mało obiektów (3–4).

### Gaps
- Nie potwierdziłem w źródle dokładnej listy 17 zadań VIMA ani które 4 są w L4, ani liczb sukcesu per poziom (są w rysunkach/appendixie).
- Liczby Meta-World ML10/ML45 dla MAML/RL²/PEARL tylko z pamięci.
- Brak ludzkiego AUCCESS dla PHYRE i ludzkich wyników liczbowych dla Alchemy.
- Nie znalazłem benchmarku „embodied ARC” łączącego zadania typu ARC z fizyczną manipulacją ramienia (wyszukiwanie zwróciło tylko ARC bez robota i ERIQ bez ukrytych reguł) — [ARC Prize 2024](https://arxiv.org/pdf/2412.04604).

---

## 2. Zadania przyczynowe / aktywne eksperymentowanie (blicket, ukryte mechanizmy, lockbox, odkrywanie narzędzi)

### Takeaway
Najbliższy robotyczny odpowiednik „odkryj ukrytą zależność” to **Lockbox** z TU Berlin (zamki blokujące się nawzajem; robot musi odkryć kolejność). Najnowsza praca (Zenkri i Brock, 2026) pokazuje zaskakująco, że agent LLM radzi sobie lepiej z gorszą percepcją (RGB) niż z idealną symboliczną, i że sam odsetek sukcesu to za mało jako miara. Blicket istnieje jako benchmark wirtualny, ale nie znalazłem wersji z ramieniem robota.

### Cited Findings
- Lockbox (Baum i in., Humanoids 2017): mechaniczna łamigłówka z wieloma przegubami, które się wzajemnie blokują; inspirowana kakadu rozwiązującą zagadkę; porównano strategie eksploracji w symulacji i na dwóch robotach [SNIPPET] — [PDF TU Berlin](https://argmin.lis.tu-berlin.de/papers/17-baum-Humanoids.pdf)
- Kluczowa niejednoznaczność: gdy element się nie rusza, przyczyną może być sztywne mocowanie, chwilowa blokada przez inny mechanizm albo zła akcja — robot musi to rozróżnić eksperymentem [SNIPPET] — [Physical Exploration Challenge](https://www.robotics.tu-berlin.de/menue/projects/physical_exploration_challenge/parameter/de/)
- Zenkri i Brock (arXiv maj 2026, SAB 2026): Lockbox jako „sekwencyjna łamigłówka mechaniczna z ukrytymi zależnościami”; wersja z 2 przegubami przesuwnymi i 2 obrotowymi; LLM testowane przy obserwacji RGB, RGB-D i symbolicznej prawdzie [ABS/SNIPPET] — [arXiv 2605.20072](https://arxiv.org/abs/2605.20072)
- Wynik: najlepiej z surowym RGB, najgorzej z idealną obserwacją symboliczną; losowe odwracanie postrzeganego wyniku akcji (do 40% prawdopodobieństwa) dało **2,85× wyższy sukces** — bo mniej „pętli powtarzania tej samej akcji”; wniosek autorów: sam odsetek sukcesu nie wystarcza do oceny [ABS] — [arXiv 2605.20072](https://arxiv.org/abs/2605.20072)
- Kontynuacja: Li, Zenkri, Pfisterer, Brock (2024) — lockbox jako test zasady projektowej „aktywnych połączeń” między modułami systemu dla odporności na zmiany środowiska [SNIPPET] — [arXiv 2408.10192](https://arxiv.org/html/2408.10192v1)
- SMaCK: kolekcja „puzzle-box” (zagadki mechaniczne) dla robotów, nawiązuje do lockboxa [SNIPPET] — [Brown, RSS 2023 WS](https://cs.brown.edu/people/gdk/pubs/smack_rss23ws.pdf)
- Wirtualny blicket (Kosoy i in., 2022): agenci uczą się struktur przyczynowych widzianych w treningu, ale **nie uczą się „nadhipotez”** (np. „zasada jest koniunkcyjna” vs „dysjunkcyjna”), które pozwalają uogólniać; kod publiczny [SNIPPET] — [arXiv 2206.08353](https://arxiv.org/pdf/2206.08353v1.pdf), [GitHub](https://github.com/CannyLab/casual_overhypotheses)
- Ludzie aktywnie eksperymentujący dobrze radzą sobie z regułami koniunkcyjnymi (w przeciwieństwie do starszych badań pasywnych); sama możliwość interwencji nie wystarcza — potrzebne adaptacyjne strategie i stopniowe odrzucanie hipotez [SNIPPET, preprint 2026] — [arXiv 2606.06464](https://arxiv.org/pdf/2606.06464)
- „Interactive Visual Reasoning under Uncertainty” (IVRE, 2022): środowisko typu blicket z interakcją i niepewnością [SNIPPET] — [arXiv 2206.09203](https://arxiv.org/pdf/2206.09203v1)
- Odkrywanie użycia narzędzia: Virtual Tools (wybór 1 z 3 narzędzi, kilka prób) i CREATE (nowe narzędzia) — patrz pkt 1 [PEŁNY/PAM] — [PMC 7703630](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)

### Inferences
- Mechanika „blicket na stole”: kilka kostek, jedna „czujka” (strefa/podstawka); czujka „świeci” (zmiana koloru w MuJoCo, zero fizyki) wg ukrytej reguły (pojedyncza cecha, koniunkcja dwóch cech, dysjunkcja). Ramię wykonuje tylko pick-and-place — najpewniejszą umiejętność taniego ramienia. Koszt budowy w MuJoCo: bardzo niski (sprawdzenie kontaktu/pozycji + zmiana rgba).
- Mechanika „mini-lockbox”: 2–4 suwaki/przyciski, które blokują się nawzajem w ukrytej kolejności. W MuJoCo: przeguby przesuwne z limitami zmienianymi w kodzie (equality/limit włączany przez skrypt). Koszt średni; ryzyko — przesuwanie suwaka chwytakiem SO-101 jest mniej pewne niż pick-and-place (patrz pkt 5).
- Lekcja z Zenkri i Brock 2026: mierzyć nie tylko sukces, ale też **powtórzenia tej samej nieudanej akcji** (pętle) i **informatywność prób** (czy próba odrzuca hipotezy) — to tania, czytelna miara „myślenia przez działanie”.
- Lekcja z blicketu: warto mieć poziomy reguł różniące się **typem** (pojedyncza cecha → koniunkcja → dysjunkcja), bo to testuje nadhipotezy, a nie tylko konkretną regułę.

### Gaps
- Nie znalazłem pracy z blicket-detektorem wykonanym fizycznie przez ramię robota (ani realnie, ani w symulacji robota).
- Nie przeczytałem pełnych wyników Baum 2017 (liczby prób robota vs kakadu).
- Nie znalazłem standardowego benchmarku „escape room” dla ramienia.

---

## 3. Sortowanie / układanie wg ukrytej reguły (WCST), dokańczanie wzorca, budowanie na wzór

### Takeaway
Sortowanie wg cechy i układanie na wzór istnieją w benchmarkach (VIMA: same_shape/same_texture, rearrange; Ravens: stack-block-pyramid, towers-of-hanoi; benchmark SO-101 2026: „sortowanie wg koloru”), ale reguła jest tam **podana**. Wersji „Wisconsin Card Sorting z ramieniem” (reguła ukryta, zmienia się bez ostrzeżenia, sygnał tylko „dobrze/źle”) nie znalazłem jako benchmarku — są pojedyncze stare prace i testy dla LLM. To czysta luka.

### Cited Findings
- WCST na robocie (2015): system klasyfikacji obiektów z wiedzą symboliczną i podsymboliczną potrafił się przeuczyć po zmianie reguły, ale nie przewidywał zmian tak jak niektórzy ludzie [SNIPPET] — [arXiv 1510.00604](https://arxiv.org/pdf/1510.00604)
- Symulowany robot mobilny w wersji WCST dla szczurów; ewolucja kontrolerów CTRNN z przełączaniem reguł i „zakładem” (miara pewności) [SNIPPET] — [OIST, IJCNN 2010](https://www.oist.jp/sites/default/files/2024-03/cnru_IJCNN10.pdf)
- Testy WCST dla LLM: reguła zmienia się po ustalonej liczbie poprawnych dopasowań; zbiór „ruleshift” (set-shifting bez informacji zwrotnej) [SNIPPET] — [arXiv 2505.22112](https://arxiv.org/pdf/2505.22112v1.pdf), [HF ruleshift](https://huggingface.co/datasets/niloydebbarma/ruleshift-zero-feedback-set-shifting/blob/main/ruleshift.jsonl)
- Makaki uczą się nowej reguły WCST 3–4× wolniej niż ludzie [SNIPPET] — [PMC 12005354](https://pmc.ncbi.nlm.nih.gov/articles/PMC12005354)
- VIMA ma szablony z ukrytą/opisaną regułą wizualną (same_shape, same_texture, follow_order, rearrange_then_restore) i ograniczeniami („zamieć, nie przekraczając linii”) [PAM nazwy; kategorie PEŁNY] — [arXiv HTML 2210.03094v2](https://arxiv.org/html/2210.03094v2)
- Ravens: stack-block-pyramid (budowa piramidy 6 klocków), towers-of-hanoi, assembling-kits — zadania „zbuduj/ułóż na wzór” [PAM] — [arXiv 2010.14406](https://arxiv.org/abs/2010.14406)
- Na prawdziwym SO-101 „sortowanie wg koloru” (włóż różowy klocek na talerz, resztę usuń) było **najtrudniejsze**: π0.5 10%, Wall-X 0%, ACT 0%, SmolVLA 5% (20 prób, 100 demonstracji) [PEŁNY] — [arXiv 2606.08881](https://arxiv.org/html/2606.08881)
- ARC: reguła indukowana z 2–4 przykładów przekształceń siatki — wzór formatu „kilka przykładów → zastosuj” [SNIPPET] — [ARC Prize 2024](https://arxiv.org/pdf/2412.04604)

### Inferences
- „WCST z kostkami”: 3–4 tace „wzorcowe” (np. czerwony sześcian, niebieski walec, zielony mały…), ramię dostaje nową kostkę i odkłada na tacę; świeci zielone/czerwone; ukryta reguła (kolor / kształt / rozmiar) zmienia się po K poprawnych z rzędu. Klasyczne miary WCST przenoszą się wprost: liczba prób do pierwszej kategorii, **błędy perseweracyjne** (dalej wg starej reguły po zmianie), liczba ukończonych kategorii. Budowa w MuJoCo: niska (tylko pick-and-place + sprawdzenie, na której tacy leży).
- „Dokończ wzór” (pattern completion): rząd 4–5 pól, w polach kostki wg wzoru (np. kolor naprzemiennie, rozmiar rosnący), jedno pole puste; ramię wybiera kostkę z zapasu. Jedna akcja na próbę, ocena natychmiastowa. Odpowiednik ARC/Ravena (macierze!) w wersji fizycznej.
- „Zbuduj na wzór” z ukrytym celem: cel nie jest pokazany, jest tylko sygnał „cieplej/zimniej” — kosztowniejsze, bo stawianie 2–3 kostek w wieżę jest mniej pewne (pkt 5).
- Uwaga z benchmarku SO-101: nawet przy regule podanej wprost, selektywne sortowanie było prawie niewykonalne dla VLA na realnym ramieniu — w symulacji z prymitywem pick-and-place (zamiast wyuczonej polityki niskopoziomowej) można oddzielić „czy zrozumiał regułę” od „czy umie chwycić”.

### Gaps
- Brak benchmarku robotycznego z regułą zmieniającą się w trakcie (WCST) i z porównaniem do ludzi.
- Nie sprawdzałem dokładnych wyników VIMA na same_shape/same_texture.

---

## 4. Miary sukcesu i porównania z ludźmi

### Takeaway
Stosowane miary to: odsetek sukcesu (VIMA, LIBERO, SO-101), sukces na poziomach uogólnienia (VIMA L1–L4, PHYRE within/cross, Meta-World ML10/ML45 test), **liczba prób do rozwiązania i AUCCESS** (PHYRE, Virtual Tools), średnia długość łańcucha (CALVIN), wynik względem losowej heurystyki i idealnego obserwatora (Alchemy), korelacja z ludźmi per poziom (Virtual Tools). Ludzie rozwiązują puzzle fizyczne w ~4–5 próbach; agenci RL zwykle potrzebują znacznie więcej lub nie wychodzą poza heurystykę.

### Cited Findings
- AUCCESS: 0–100, wyższy gdy rozwiązanie wymaga mniej prób — nagradza efektywność prób, nie tylko końcowy sukces [SNIPPET] — [arXiv 2312.10728](https://arxiv.org/pdf/2312.10728)
- Virtual Tools: ludzie 81% rozwiązań, 4,5 próby średnio; SSUP 4,24 vs ludzie 4,48 próby; porównanie przez korelację i RMSE per poziom oraz rozkład pierwszej/ostatniej akcji [PEŁNY] — [PMC 7703630](https://pmc.ncbi.nlm.nih.gov/articles/PMC7703630)
- Alchemy: agent 156 vs losowa heurystyka 146 vs idealny obserwator 284 — metoda „dwóch szyn” (dolna = brak rozumienia, górna = optymalne wnioskowanie bayesowskie) [PEŁNY] — [arXiv HTML 2102.02926v3](https://arxiv.org/html/2102.02926v3)
- VIMA: sukces per poziom L1–L4; wynik względny (2,9×) [ABS] — [arXiv 2210.03094](https://arxiv.org/abs/2210.03094)
- Lockbox+LLM 2026: sam sukces bywa mylący; ważne pętle powtórzeń [ABS] — [arXiv 2605.20072](https://arxiv.org/abs/2605.20072)
- SO-101 benchmark 2026: poza sukcesem taksonomia porażek — niestabilny chwyt, pętla powtórzeń, rozjazd stanu, niedokładność pozycjonowania [PEŁNY] — [arXiv 2606.08881](https://arxiv.org/html/2606.08881)
- WCST u zwierząt: miara „ile prób do nauczenia nowej reguły” (makaki 3–4× wolniej niż ludzie) [SNIPPET] — [PMC 12005354](https://pmc.ncbi.nlm.nih.gov/articles/PMC12005354)
- CALVIN: średnia liczba ukończonych zadań w łańcuchu 5 instrukcji [PAM] — [arXiv 2112.03227](https://arxiv.org/abs/2112.03227)

### Inferences
- Proponowany zestaw miar dla naszej gry (wszystko liczone automatycznie w MuJoCo):
  1. **Próby do odkrycia reguły** (pierwsze K poprawnych z rzędu) + AUCCESS-podobne pole pod krzywą skumulowanego sukcesu w budżecie np. 20 prób.
  2. **Pozycja między szynami**: wynik losowej strategii (dolna) i idealnego obserwatora bayesowskiego (górna, łatwa do policzenia, bo przestrzeń reguł jest mała i wyliczalna) → wynik znormalizowany 0–1.
  3. **Błędy perseweracyjne** po zmianie reguły (WCST).
  4. **Pętle powtórzeń** (ta sama nieinformatywna akcja ≥2 razy) i **zysk informacji na próbę** (o ile bitów maleje zbiór zgodnych hipotez).
  5. **Poziomy uogólnienia** wzorem VIMA/PHYRE: nowe ułożenie → nowe kombinacje cech → nowe obiekty → nowa rodzina reguł.
  6. Osobno: **porażki wykonawcze** (upuszczona kostka) vs **porażki poznawcze** (zła decyzja), wg taksonomii z benchmarku SO-101.
- Porównanie z ludźmi jest tanie: ta sama gra w przeglądarce/teleoperacji (np. klik „połóż na tacy X”) — Virtual Tools pokazuje, że wystarczy ~50–100 osób i ~14 poziomów na osobę, by policzyć korelacje per poziom.

### Gaps
- Brak twardych danych ludzi dla Alchemy, PHYRE i dla robotycznych gier z ukrytą regułą.

---

## 5. Wykonalność dla SO-101 (co jest niezawodne, sukces tanich ramion, modele MuJoCo)

### Takeaway
SO-101 ma 6 serw (5 osi ramienia + chwytak). Model MuJoCo istnieje (m.in. w MuJoCo Playground od DeepMind, z sim-to-real na pick-cube i identyfikacją systemu; plus modele społeczności z repozytorium SO-ARM100). Na prawdziwym SO-101 wyuczone polityki VLA są dobre w prostym przenoszeniu (70–95%), ale słabe w selektywnym sortowaniu (0–10%) i pakowaniu wielu obiektów (10–55%). Dla gry z regułami trzeba więc w symulacji oprzeć ruch na pewnych prymitywach (pick-and-place pojedynczej kostki, wciśnięcie przycisku) i trzymać wątek poznawczy oddzielnie.

### Cited Findings
- SO-101: 6 siłowników — 5 ramienia + 1 chwytaka (model w Isaac Lab, jako odniesienie) [SNIPPET] — [NVIDIA Isaac Lab tutorial](https://docs.nvidia.com/learning/physical-ai/getting-started-with-isaac-lab/latest/train-a-robot-arm/02-so101-robot.html)
- MuJoCo Playground (Google DeepMind): zadanie SO101PickCube (PPO przez RSL-RL) i SO101PickCubeVision (kamera na nadgarstku), wdrożenie „zero-shot” na prawdziwe ramię follower; demo teleoperacji sim i real; rollout identyfikacji systemu (sysid); agentowe zadanie stołowe „tabletop_v0” (dla YAM, przełączalne na so101) [PEŁNY README] — [mujoco_playground README](https://raw.githubusercontent.com/google-deepmind/mujoco_playground/main/README.md)
- Społecznościowe modele/środowiska: Gymnasium-wrapper z MJCF z `SO-ARM100/Simulation/SO101/`; projekt używający MJCF z repo AlexanderKoch-Koch/trs_so_arm100; dokumentacja symulacji SO-101 w MuJoCo [SNIPPET] — [HF base-S0101-env](https://huggingface.co/Koen1995/base-S0101-env/blob/main/src/base_so101_env.py), [haller_ws docs](https://oscardvs.github.io/haller_ws/docs/sim/mujoco/)
- Nie potwierdziłem w tej sesji wpisu SO-101 w mujoco_menagerie ani pakietu gym_hil [SNIPPET — brak potwierdzenia]
- Benchmark VLA na SO-101 (czerwiec 2026), 100 demonstracji/zadanie, 20 prób: przeniesienie długopisu π0.5 95%, Wall-X 95%, ACT 75%, SmolVLA 70%; **sortowanie wg koloru 10/0/0/5%**; pakowanie wielu przekąsek 55/30/10/10%; wkładanie długopisu do kubka 65/80/50/45%; średnio 56/51/34/33% [PEŁNY] — [arXiv 2606.08881](https://arxiv.org/html/2606.08881)
- Dominujące źródło porażek: niestabilność wykonania (niestabilny chwyt i pętle powtórzeń w >90% nieudanych epizodów u większości modeli) [PEŁNY] — [arXiv 2606.08881](https://arxiv.org/html/2606.08881)
- SmolVLA (450M) raportowana jako lepsza od ACT na SO100/SO101 w zadaniach pick-place z liczeniem kostek, z zakłóceniami i z klockiem lego [SNIPPET] — [HF blog SmolVLA](https://huggingface.co/blog/smolvla), [arXiv 2506.01844](https://arxiv.org/abs/2506.01844)
- Anegdoty społeczności (nie benchmark): SmolVLA na SO-101 ~30% (3/10) przy 20 epizodach treningu; inny model 89% skutecznych chwytów kostki (72/81); „metryki offline nie przewidują sukcesu na prawdziwym ramieniu” [SNIPPET] — [blog](https://justintiensmith.github.io/vla-research/2026/04/10/are-vlas-overhyped-first-results-on-a-real-robot.html), [HF model cards](https://huggingface.co/dobri420/pick-cube-smolvla-so101)

### Inferences
- Ranking niezawodności akcji dla SO-101 (wnioskowany z powyższych liczb + geometrii 5-DoF bez obrotu wokół osi pionowej chwytaka niezależnie od pozycji): (1) wciśnięcie przycisku / dotknięcie strefy z góry — najpewniejsze, (2) pick-and-place jednej kostki ~3 cm — pewne, (3) przesuwanie (push/slide) kostki lub suwaka — średnie, (4) wieża 2 kostek — średnie, 3 kostki — ryzykowne, (5) selektywne sortowanie wielu obiektów i pakowanie — słabe (dla wyuczonych polityk). Wniosek: w grze zasada „jedna decyzja = jeden prosty ruch”.
- Koszt budowy w MuJoCo (szacunek własny): przyciski z kolorowymi „lampkami” (zmiana rgba geomu) i strefy-tace — godziny; kostki z cechami (kolor, rozmiar, kształt: box/cylinder/sphere) — godziny; suwaki/zamki blokujące się (lockbox) — 1–2 dni; logika reguł (losowanie z małej, wyliczalnej przestrzeni + idealny obserwator) — 1 dzień; wieże i precyzyjne wkładanie — dni strojenia kontaktów.
- Najtańszy start: użyć MJCF SO-101 z MuJoCo Playground (ma sysid, więc dynamika bliższa prawdzie) + skryptowane prymitywy (IK do pozycji nad obiektem, chwyt, odłożenie), a agent (LLM/VLM lub RL) wybiera tylko „co i gdzie”.

### Gaps
- Nie mam liczb sukcesu dla wciskania przycisków, przesuwania i stawiania wież na SO-101 (ani realnie, ani w sim).
- Nie zweryfikowałem dokładnych parametrów modelu MJCF (masy, limity, tarcie) ani licencji modeli społeczności.
- Brak danych, jak sysid z MuJoCo Playground wpływa na sukces zadań innych niż pick-cube.
