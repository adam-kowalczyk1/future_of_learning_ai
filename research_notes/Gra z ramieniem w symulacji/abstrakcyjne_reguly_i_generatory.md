# Abstrakcyjne reguły i generatory zadań (Raven, ARC, Bongard i następcy) — materiał do projektu własnej gry z ramieniem robota

Stan wiedzy na 2026-12-10. Oznaczenia poziomu dowodu:
- [PEŁNY] — pełny tekst (HTML z arXiv) przetworzony narzędziem do ekstrakcji; liczby pochodzą z tabel lub tekstu, ale nie były czytane linijka po linijce.
- [ABS] — tylko streszczenie (abstrakt).
- [SNIPPET] — fragment z wyników wyszukiwarki (często strony wtórne); traktować ostrożnie.
- [PAM] — z pamięci modelu (wiedza do ok. połowy 2026), niesprawdzone w tej sesji; link wskazuje źródło, w którym należy to zweryfikować.

Ograniczenie sesji: strony arcprize.org i benchlm.ai były zablokowane przez sieć sesji (nie dało się ich pobrać). Oficjalne tabele wyników ARC Prize znam więc tylko z prac na arXiv i z fragmentów wyszukiwarki. Żeby je sprawdzić, trzeba dopuścić te hosty w ustawieniach sieci sesji.

## 1. Macierze Ravena w AI: PGM, RAVEN, I-RAVEN, RAVEN-FAIR, warianty generatywne; podziały uogólniania i wyniki

### Takeaway
Generatory macierzy (PGM, RAVEN) to gramatyki „relacja × obiekt × atrybut”. Sieci dobrze radzą sobie z interpolacją, ale słabo z kombinacjami albo wartościami niewidzianymi w treningu: w PGM model WReN ma 62,6% na podziale neutralnym, a tylko 12–19% na trudnych podziałach (losowo 12,5%). Pierwszy RAVEN miał wadę w zbiorze odpowiedzi, przez którą dało się trafić odpowiedź bez patrzenia na zagadkę. To główna lekcja: format wielokrotnego wyboru sam tworzy skróty.

### Cited Findings
**PGM (Procedurally Generated Matrices, DeepMind, Barrett i in. 2018; wyniki z 2018, więc stare)**
- Generator: każda macierz ma od 1 do 4 trójek [relacja, obiekt, atrybut]. Relacje: progresja, XOR, OR, AND, consistent union. Obiekty: kształt, linia. Atrybuty: rozmiar, typ, kolor, pozycja, liczba. Kolor i rozmiar mają po 10 wartości, liczba 0–9, typ kształtu 7 wartości, typ linii 6, pozycja 9 miejsc. W wariancie „z dystraktorami” atrybuty bez znaczenia zmieniają się losowo. Zbiór: 1,2 mln treningowych, 20 tys. walidacyjnych i 200 tys. testowych zadań [PEŁNY] — [Barrett i in. 2018, arXiv 1807.04225](https://arxiv.org/html/1807.04225v1)
- Wyniki na podziale neutralnym (test): WReN 62,6%, Wild-ResNet 48,0%, ResNet-50 42,0%, LSTM 35,8%, CNN+MLP 33,0%, ResNet „ślepy na kontekst” (widzi tylko odpowiedzi) 22,4%. Losowo: 12,5% (8 odpowiedzi) [PEŁNY] — [arXiv 1807.04225](https://arxiv.org/html/1807.04225v1)
- WReN w podziałach uogólniania; w nawiasie wynik z dodatkowym celem „przewiduj regułę symbolicznie” (β=10): neutralny 62,6% (76,9%); interpolacja 64,4% (67,4%); niewidziane pary atrybutów 27,2% (51,7%); niewidziane pary trójek 41,9% (56,3%); niewidziane trójki 19,0% (20,1%); niewidziany typ linii 14,4% (16,4%); niewidziane połączenie kształt–kolor 12,5% (13,0%); ekstrapolacja wartości poza zakres treningu 17,2% (15,5%) [PEŁNY] — [arXiv 1807.04225](https://arxiv.org/html/1807.04225v1)
- Wniosek autorów: sieci mogą „polegać na powierzchownych statystykach”. Model dobrze uogólnia na jedne zmiany, a słabo na inne. Uczenie z celem „podaj wyjaśnienie symboliczne” pomaga [ABS] — [arXiv 1807.04225](https://arxiv.org/abs/1807.04225)

**RAVEN (Zhang i in., CVPR 2019) i jego skrót w odpowiedziach**
- RAVEN generuje zadania stochastyczną gramatyką obrazu z atrybutami (A-SIG). Ma 70 tys. zadań w 7 układach (Center, 2×2, 3×3, Left-Right, Up-Down, Out-InCenter, Out-InGrid), 4 reguły (Constant, Progression, Arithmetic, Distribute Three) i atrybuty Number/Position, Type, Size, Color. Ludzie mieli 84,4% [PAM] — [arXiv 1903.02741](https://arxiv.org/abs/1903.02741)
- Wada: złe odpowiedzi powstawały przez zmianę jednego atrybutu dobrej odpowiedzi. Wystarczyło więc wybrać, dla każdego atrybutu, wartość najczęstszą wśród odpowiedzi. Sieci uczone tylko na odpowiedziach, bez zagadki, osiągały ponad 90% [SNIPPET] — [Benny i in., arXiv 2009.09405](https://arxiv.org/pdf/2009.09405v1.pdf); [Hu i in., I-RAVEN](https://arxiv.org/abs/2002.06838)
- I-RAVEN (Hu i in., AAAI 2021) buduje odpowiedzi algorytmem „Attribute Bisection Tree”, tak aby żadna z nich nie wyróżniała się statystycznie [ABS] — [arXiv 2002.06838](https://arxiv.org/abs/2002.06838). Po usunięciu skrótu wyniki dotychczasowych metod wyraźnie spadły [SNIPPET] — [wyniki wyszukiwania, m.in. arXiv 2206.09265](https://arxiv.org/pdf/2206.09265.pdf)
- RAVEN-FAIR (Benny, Pekar, Wolf, CVPR 2021) to druga, zrównoważona wersja zbioru. Wprowadza też protokół, w którym każdą odpowiedź ocenia się osobno, bez porównywania jej z pozostałymi [SNIPPET] — [arXiv 2009.09405](https://ar5iv.labs.arxiv.org/html/2009.09405)

**A-I-RAVEN i I-RAVEN-Mesh (Małkiński i Mańdziuk 2024): nowsze podziały „niewidziana reguła na atrybucie”**
- A-I-RAVEN: w treningu dany atrybut ma tylko regułę Constant, a w teście ma inną regułę. Podziały: A/Position, A/Color, A/Size, A/Type, pary atrybutów (A/ColorSize itp.) oraz trzy podziały z konkretną regułą (A/Color-Progression itd.). Zbiór: 42 tys. / 14 tys. / 14 tys. [PEŁNY] — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- Wyniki testowe: SCL 83,4% na I-RAVEN, ale 49,5% na A/Type; DRNet 90,9% na I-RAVEN i 44,3% na A/Type. Na parach atrybutów najlepsze modele mają 32–38%. Średnia po wszystkich podziałach A-I-RAVEN: SCL 56,3%, DRNet 54,8% [PEŁNY] — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- Najważniejszy szczegół: walidacja z rozkładu treningowego daje złudzenie sukcesu. DRNet na A/Type ma 93,9% na walidacji i 44,3% na teście (−49,6 p.p.) [PEŁNY] — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- I-RAVEN-Mesh dokłada nowy składnik, siatkę linii, i bada transfer przy małej ilości danych. Przy 1/64 danych wstępny trening na I-RAVEN daje +23 do +51 p.p., zależnie od modelu [PEŁNY] — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)

**Warianty generatywne (bez wielokrotnego wyboru) i modele językowe**
- Istnieją prace, w których model rysuje brakujący panel zamiast go wybierać: LoGe, „logic-guided generation” [SNIPPET, tylko tytuł] — [arXiv 2107.10493](https://arxiv.org/pdf/2107.10493); Pekar i in., NeurIPS 2020, „Generating correct answers for progressive matrices intelligence tests” [PAM]; RAISE, Shi i in., ICLR 2024 [PAM]. Liczb z tych prac nie zweryfikowałem.
- Webb, Holyoak i Lu (Nature Human Behaviour 2023) pokazali, że GPT-3 dorównuje ludziom lub ich przewyższa na tekstowych macierzach („Digit Matrices”) [PAM] — [arXiv 2212.09196](https://arxiv.org/abs/2212.09196). Wynik dotyczy tekstu, nie obrazu, i jest już stary.

### Inferences
- Dla naszej gry: generator z gramatyki „reguła × atrybut × obiekt” jest sprawdzonym wzorcem. Kluczowe jest jednak, żeby podziały testowe zaplanować już w generatorze: niewidziana reguła, niewidziana para (reguła, atrybut), niewidziane wartości (ekstrapolacja) i niewidziane połączenie reguł. Właśnie te podziały oddzielają uczenie reguły od zapamiętania statystyki.
- Wielokrotny wybór jest niebezpieczny. Jeśli robot ma coś zbudować albo ułożyć (odpowiedź generatywna), skrót z RAVEN znika z definicji. Pojawia się za to potrzeba, żeby sędzia sprawdzał zgodność z regułą, a nie z jednym wzorcem, bo czasem jest kilka poprawnych odpowiedzi.
- Do kontroli jakości zestawu warto zawsze uruchamiać „ślepy” model bazowy: widzi tylko odpowiedzi lub stan końcowy, bez przykładów. Jego wynik powinien być bliski losowemu.
- Walidacja musi pochodzić z rozkładu testowego (niewidzianych reguł), a nie z treningowego. Przykład A-I-RAVEN (spadek o 50 p.p.) pokazuje, że inaczej wybór modelu jest fikcją.

### Gaps
- Nie zweryfikowałem dokładnych liczb dla skrótu w RAVEN (ślepy model >90%, po naprawie około poziomu losowego) z pełnego tekstu I-RAVEN; mam tylko fragment wyszukiwarki.
- Nie znalazłem aktualnych (2025–2026) wyników dużych modeli multimodalnych na I-RAVEN czy A-I-RAVEN z obrazu; to wymaga osobnego wyszukania.

## 2. ARC / ARC-AGI-1, -2, -3 i Chollet „On the Measure of Intelligence”: jak mierzy się efektywność uczenia; wyniki modeli i ludzi

### Takeaway
Chollet definiuje inteligencję jako efektywność nabywania umiejętności: ile nowej umiejętności system uzyskuje z danych priorów i doświadczenia, przy uwzględnieniu trudności uogólnienia. ARC-AGI-3 (marzec 2026) mierzy to wprost, zliczając akcje agenta względem ludzi w interaktywnych grach bez języka. Ludzie rozwiązują 100% środowisk; modele na starcie miały poniżej 1%. W ciągu kilku miesięcy wyniki szybko wzrosły, ale głównie dzięki specjalnym „uprzężom” (harnessom) i na zbiorze publicznym, co samo w sobie jest lekcją o hakowaniu benchmarku.

### Cited Findings
**Chollet 2019 (podstawa teoretyczna; stara, ale nadal obowiązująca)**
- Mierzenie umiejętności w konkretnych zadaniach (gry planszowe, wideo) nie mierzy inteligencji. Nieograniczone priory lub dane treningowe pozwalają „kupić” wynik i ukryć prawdziwą zdolność uogólniania. Inteligencja to efektywność nabywania umiejętności; liczą się zakres, trudność uogólnienia, priory i doświadczenie. ARC ma zbudowane jawnie na priorach „możliwie bliskich wrodzonym priorom człowieka” [ABS] — [arXiv 1911.01547](https://arxiv.org/abs/1911.01547)
- Priory „Core Knowledge” w ARC to obiektowość, proste cele i intencje agentów, liczby i liczenie oraz podstawowa geometria i topologia. ARC-AGI-1 ma 400 zadań treningowych, 400 ewaluacyjnych publicznych i 100 prywatnych [PAM] — [arXiv 1911.01547](https://arxiv.org/abs/1911.01547)

**ARC-AGI-1 i -2: wyniki (2024–2025)**
- ARC Prize 2025 (Kaggle, prywatny zbiór ARC-AGI-2): 1455 zespołów, 15 154 zgłoszenia. 1. NVARC 24,03% (trening w trakcie testu i masowe dane syntetyczne, $0,20 za zadanie); 2. ARChitects 16,53% (dyfuzyjny model językowy świadomy 2D, z rekurencyjnym poprawianiem); 3. MindsAI 12,64%. Główna nagroda (85%) nadal nieodebrana [PEŁNY] — [ARC Prize 2025 Technical Report, arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- Poza konkursem: „pętla poprawek” firmy Poetiq na Gemini 3 Pro podniosła wynik na ARC-AGI-2 z 31% ($0,81 za zadanie) do 54% ($31 za zadanie) [PEŁNY] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- Ludzie: na prywatnej ewaluacji ARC-AGI-1 dwóch testerów miało 97% i 98%, a razem rozwiązali 100%. Każde zadanie ARC-AGI-2 rozwiązało co najmniej dwóch nieekspertów (każde próbowało od 2 do 10 osób) [PEŁNY] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1); szczegóły ARC-AGI-2 w [arXiv 2505.11831](https://arxiv.org/pdf/2505.11831)
- Starsze punkty odniesienia (2024): o3-preview miał 75,7% na półprywatnym zbiorze ARC-AGI-1 w trybie niskiego kosztu i 87,5% przy dużym budżecie obliczeń. Najlepszy kwalifikowany wynik w konkursie ARC Prize 2024 to 53,5% (ARChitects) [PAM] — [ARC Prize 2024 Technical Report, arXiv 2412.04604](https://arxiv.org/pdf/2412.04604)

**ARC-AGI-3 (start 25 marca 2026): projekt i metryka**
- Skład: 25 środowisk publicznych (demo), 55 półprywatnych i 55 w pełni prywatnych. Każde środowisko ma kilka poziomów; wytyczne mówią o co najmniej 6. Obserwacja to siatka 64×64 w 16 kolorach. Akcje: do 5 akcji kierunkowych lub klawiszowych, cofnięcie (Undo) i kliknięcie w komórkę [PEŁNY] — [ARC-AGI-3, arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Priory, których można użyć: obiektowość, podstawowa geometria i topologia, prosta fizyka (grawitacja, pęd, odbicia) oraz „agentowość”. Zakazane: język, liczby, litery, rozpoznawalne obrazki z realnego świata, konwencje kulturowe i podobieństwo do istniejących gier [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Test nowości: jeśli jeden program rozwiązuje dwa środowiska i jest o co najmniej 50% krótszy niż ich dwa osobne rozwiązania razem, środowiska są uznawane za zbyt podobne [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Metryka RHAE (Relative Human Action Efficiency). Punktem odniesienia jest „górna mediana” najlepszych pierwszych przejść ludzi na danym poziomie (przykład: 3. miejsce na 4–5 ukończeń). Wynik poziomu to S = min(1,15; h/a)², gdzie h to akcje człowieka, a a to akcje agenta; wynik jest więc podniesiony do kwadratu i ograniczony do 1,15× wydajności człowieka. Wynik środowiska to średnia ważona, w której poziom nr l ma wagę l, więc późniejsze poziomy ważą więcej. Agent jest przerywany po 5× liczbie akcji mediany człowieka [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Badania z ludźmi: 486 uczestników, 414 kandydujących środowisk, 2893 podejścia. Każde środowisko próbowało 10 osób z ogółu; trafiało do zbioru tylko wtedy, gdy co najmniej 2 osoby rozwiązały je niezależnie. Mediana czasu udanego podejścia: 8,1 min [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Zabezpieczenia przed hakowaniem: losowa polityka ma przechodzić poziom rzadziej niż raz na 10 000 prób, co sprawdza się graniem losowym do 1 mln kroków. Zbiór publiczny nigdy nie trafia do oficjalnego rankingu i nie obejmuje wszystkich mechanik prywatnych. Oficjalny ranking: jeden prompt systemowy, bez narzędzi i bez własnych uprzęży; wyniki z uprzężami są w osobnym, samodzielnie zgłaszanym rankingu [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Wyniki na starcie (półprywatny, oficjalnie): Claude Opus 4.6 (Max) 0,50%, Gemini 3.1 Pro Preview 0,40%, GPT 5.4 (High) 0,20%, Grok-4.20 0,10% [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2). Według stron wtórnych najlepszy agent zbudowany specjalnie pod benchmark miał wtedy 12,58% [SNIPPET] — [Medium](https://medium.com/@AdithyaGiridharan/arc-agi-3-dropped-and-frontier-ai-scored-less-than-1-90cd70e65a61)
- Według autorów trudność dla AI wynika z zarządzania kontekstem (klatki 64×64 szybko zapełniają okno), z eksploracji, z rewizji hipotez i z planowania w niepewności. Późniejsze poziomy łączą wcześniej poznane koncepcje. W podglądzie z 2025 dwie najlepsze prace stosowały przeszukiwanie przestrzeni akcji z heurystyką. Specjalnie przygotowana uprząż rozwiązała środowiska publiczne, ale autorzy przypisują to ręcznie wpisanej strategii, a nie ogólnej zdolności modelu [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)

**ARC-AGI-3: rozwój w 2026 (liczby niepewne i sprzeczne)**
- Claude Opus 5 (High): 30,2% na ARC-AGI-3 według strony wyników ARC Prize (24 lipca 2026) [SNIPPET] — [arcprize.org/results/anthropic-claude-opus-5](https://arcprize.org/results/anthropic-claude-opus-5). Wtórne źródło podaje 7,78% dla GPT-5.6 Sol w lipcu [SNIPPET] — [ai.info](https://ai.info/future/road-to-agi-what-general-intelligence-means-how-close-we-are)
- GPT-6 Astra: 62,7 według DataLearner (wrzesień 2026, bez jasnego statusu weryfikacji) [SNIPPET] — [datalearner.com](https://www.datalearner.com/en/benchmarks/arc-agi-3). Wpis na blogu ARC podobno mówi, że model zużył mniej akcji niż mediana człowieka na 96% poziomów [SNIPPET] — [arcprize.org/blog/astra](https://arcprize.org/blog/astra). LLM-Stats oznacza wyniki Astry jako niezweryfikowane [SNIPPET] — [llm-stats.com](https://llm-stats.com/benchmarks/arc-agi-3)
- BenchLM (27 listopada 2026): Claude Fable 5.2 (XHigh) 81,2% na zbiorze półprywatnym [SNIPPET, strona niedostępna w tej sesji] — [benchlm.ai](https://benchlm.ai/benchmarks/arcagi3)
- Uprzęże na zbiorze publicznym: Kepler (harness z „audytowalnymi modelami świata”, czyli hipotezami w postaci wykonywalnego kodu) osiągnął zweryfikowane przez serwer 100,00 RHAE na wszystkich 25 grach publicznych z Claude Opus 5. Na 181 ze 183 ukończonych poziomów użył nie więcej akcji niż mediana człowieka. Koszt: ok. 858 mln tokenów, około $778. Autorzy zalecają raportować pierwsze podejście, koszt i weryfikację, bo sam wynik na zbiorze publicznym jest słabą miarą [ABS] — [arXiv 2610.00834](https://arxiv.org/abs/2610.00834). Harness „Schema” deklaruje ~99% na publicznym zbiorze [SNIPPET, deklaracja autorów] — [schema-harness.github.io](https://schema-harness.github.io/)

### Inferences
- RHAE da się przenieść niemal wprost do gry z ramieniem. Liczba prób lub akcji do kryterium względem ludzkiej (lub referencyjnej) mediany, z kwadratem, limitem 1,15× i odcięciem po 5×, daje miarę efektywności uczenia, a nie samego „czy rozwiązał”. Kwadrat mocno karze rozwiązania siłowe.
- Najcenniejsze mechanizmy projektowe z ARC-AGI-3 do skopiowania jako ogólne zasady (nie treść): (a) test losowej polityki (<1/10 000) dla każdego poziomu; (b) test nowości przez długość wspólnego programu (kompresja); (c) kolejne poziomy łączą wcześniej odkryte reguły; (d) ukryty zbiór z mechanikami nieobecnymi w zbiorze publicznym; (e) osobne rankingi „goły model” i „model z uprzężą”.
- Szybki wzrost od 0,5% do 30–80% w ciągu kilku miesięcy, głównie dzięki uprzężom pisanym pod zbiór publiczny, pokazuje, że każdy stały, publiczny zestaw gier zostanie „zjedzony”. Nasz generator powinien więc umieć tworzyć nowe reguły na żądanie, a do pomiaru trzeba używać reguł nigdy wcześniej niewygenerowanych publicznie.
- Pomiar „przykłady lub próby do kryterium” wymaga ludzkiej lub prostej referencji (na przykład agenta z wyszukiwaniem po gramatyce), żeby mieć mianownik jak h w RHAE.

### Gaps
- Nie udało się pobrać oficjalnego rankingu arcprize.org (blokada sieci), więc liczby po marcu 2026 są z fragmentów i stron wtórnych. Różnią się między sobą i używają różnych skal (procent, RHAE, 0–1) oraz różnych zbiorów (publiczny, półprywatny).
- Brak potwierdzonych wyników ARC Prize 2026 (konkurs Kaggle) na grudzień 2026.
- Wyniku średniego człowieka na ARC-AGI-2 (procent) nie potwierdziłem; w pamięci mam ok. 60% średnio na zadanie [PAM], co trzeba sprawdzić w [arXiv 2505.11831](https://arxiv.org/pdf/2505.11831).

## 3. Bongard (klasyczne, LOGO, HOI), indukcja reguł typu Zendo, zadania kompozycyjne w stylu CLEVR: co wnoszą

### Takeaway
Problemy Bongarda wnoszą „uczenie pojęcia z kilku przykładów pozytywnych i negatywnych” (6+6) zamiast wyboru odpowiedzi. Zendo i Eleusis wnoszą aktywne testowanie hipotez: gracz sam buduje przykład i dostaje odpowiedź tak lub nie, co najlepiej pasuje do gry z ramieniem. CLEVR i podobne wnoszą kontrolowane podziały kompozycyjne (niewidziane połączenia atrybutów). PHYRE i Virtual Tools wnoszą miarę liczby prób w zadaniach fizycznych.

### Cited Findings
- Bongard-LOGO (Nie i in., NeurIPS 2020): problemy generowane programowo w języku akcji LOGO (rysowanie kreskami), co daje duży zbiór problemów interpretowalnych dla człowieka. Trzy wymagane cechy: percepcja zależna od kontekstu, percepcja przez analogię i nauka z kilku przykładów przy „nieskończonym słowniku”. Najlepsze metody głębokie są „znacznie gorsze od ludzi” [ABS] — [arXiv 2010.00763](https://arxiv.org/abs/2010.00763)
- Liczby z pamięci: 12 000 problemów; podziały testowe: free-form, basic shape, combinatorial abstract shape i novel abstract shape; ludzie-eksperci ok. 99%, amatorzy ok. 90%; najlepsze modele ok. 60–70% [PAM] — [arXiv 2010.00763](https://arxiv.org/abs/2010.00763)
- Bongard-HOI (Jiang i in., CVPR 2022) przenosi format Bongarda na prawdziwe zdjęcia interakcji człowiek–obiekt; są też „trudne negatywy” (ta sama para obiektów, inna czynność). Bongard-OpenWorld (2023) rozszerza to na pojęcia z otwartego słownika [PAM] — [arXiv 2205.13803](https://arxiv.org/abs/2205.13803)
- ConceptARC (Moskvichev, Odouard, Mitchell 2023) grupuje zadania ARC wokół pojedynczych pojęć przestrzennych lub semantycznych, na różnych poziomach abstrakcji, żeby sprawdzić, czy system naprawdę rozumie pojęcie. Ludzie wyraźnie wyprzedzili GPT-4 i dwa najlepsze programy z konkursu ARC 2021 [ABS] — [arXiv 2305.07141](https://arxiv.org/abs/2305.07141). Liczby z pamięci: ludzie ok. 91%, GPT-4 (tekst) ok. 33% [PAM].
- Zendo (gra Kory'ego Heatha) i starsze Eleusis (Robert Abbott, 1956) to gry, w których mistrz ma ukrytą regułę, a gracze budują układy i dostają informację, czy pasują [PAM]. W kognitywistyce Zendo służyło do badania, jak ludzie tworzą hipotezy kompozycyjne (Bramley i in., CogSci 2018) [PAM]. Dla LLM istnieją wieloturowe testy indukcji reguł, np. WILT (Wason Inductive Logic Test, 2024), w których model sam wybiera przykłady do sprawdzenia [PAM, liczb nie weryfikowałem].
- CLEVR (Johnson i in. 2017) ma podział CoGenT, w którym połączenia kolor–kształt z treningu są niedostępne w teście. CLOSURE (Bahdanau i in. 2019) pokazuje duży spadek modeli na nowych kombinacjach znanych elementów językowych. CLEVR-Hans (Stammer i in. 2021) celowo wprowadza mylące korelacje (confoundery) [PAM].
- PHYRE (Bakhtin i in. 2019) to łamigłówki fizyczne 2D z podziałem „w obrębie szablonu” i „między szablonami” oraz metryką AUCCESS, która nagradza rozwiązanie w małej liczbie prób. Virtual Tools (Allen, Smith, Tenenbaum, PNAS 2020) pokazuje, że ludzie rozwiązują nowe zadania fizyczne w kilku próbach [PAM] — [arXiv 1908.05656](https://arxiv.org/abs/1908.05656)

### Inferences
- Do gry z ramieniem najlepiej pasuje hybryda: format Zendo/Bongarda (ukryta reguła, przykłady tak/nie) z aktywnym zadawaniem pytań, w którym robot buduje układ-pytanie, a sędzia mówi „pasuje / nie pasuje”. Miarą jest liczba układów-pytań do kryterium, liczona podobnie jak AUCCESS lub RHAE.
- Podziały z CLEVR CoGenT i A-I-RAVEN (niewidziane połączenie atrybut×reguła) są tanie do zrobienia w generatorze i przekonująco rozróżniają uczenie od zapamiętywania.
- Trudne negatywy z Bongard-HOI (prawie to samo, inna reguła) to dobry sposób, żeby reguła nie dała się zgadnąć z prostej cechy.

### Gaps
- Nie zweryfikowałem dokładnych liczb Bongard-LOGO, Bongard-HOI, ConceptARC ani WILT z pełnych tekstów (tylko abstrakty lub pamięć).
- Nie znalazłem nowszych (2025–2026) wyników modeli multimodalnych na Bongardzie ani porządnego benchmarku Zendo dla modeli z ostatniego roku.

## 4. Pułapki: skróty, przeciek reguł między treningiem a testem, stronniczość wielokrotnego wyboru, reguły łatwe do zgadnięcia przez przeszukiwanie; jak zrobić odporny generator

### Takeaway
Każdy znany benchmark tego typu został „zhakowany” przynajmniej raz: przez statystykę odpowiedzi (RAVEN), przez przeciek do danych pretreningowych (ARC-AGI-1/2), przez uprzęże pisane pod zbiór publiczny (ARC-AGI-3) albo przez walidację na złym rozkładzie (A-I-RAVEN). Odporny generator potrzebuje: odpowiedzi generatywnej zamiast wyboru, testów „ślepego” i losowego agenta, ukrytych i świeżo generowanych reguł, testu nowości oraz miary efektywności, która karze przeszukiwanie siłowe.

### Cited Findings
- Skrót w odpowiedziach RAVEN: wybór najczęstszej wartości atrybutu wśród odpowiedzi; model ślepy na zagadkę >90% [SNIPPET] — [arXiv 2009.09405](https://arxiv.org/pdf/2009.09405v1.pdf). Nawet w PGM ResNet ślepy na kontekst ma 22,4% przy losowym 12,5%, więc też jest powyżej poziomu losowego [PEŁNY] — [arXiv 1807.04225](https://arxiv.org/html/1807.04225v1)
- Przeciek do pretreningu: autorzy ARC Prize piszą, że ARC-AGI-1 i -2 cierpią na nadmierne dopasowanie zależne od wiedzy („knowledge-dependent overfitting”), „przypadkowo lub celowo, nie możemy rozstrzygnąć”. Gemini 3 przy weryfikacji używał poprawnego mapowania kolorów ARC, choć prompt nie wspominał o ARC. 120 zadań półprywatnych było wystawionych na komercyjne API, więc istnieje ryzyko przecieku; 120 prywatnych jest teoretycznie czystych [PEŁNY] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- Złudzenie walidacji: DRNet ma 93,9% na walidacji i 44,3% na teście z niewidzianą regułą [PEŁNY] — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- Siłowe przeszukiwanie i zgadywanie: ARC-AGI-3 wymaga, by losowa polityka przechodziła poziom rzadziej niż raz na 10 000 prób, testuje to do 1 mln kroków i karze nieefektywność kwadratem w RHAE [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Uprzęże pod zbiór publiczny: rozwiązanie środowisk publicznych przez uprząż autorzy przypisują ręcznie wpisanej strategii [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2). Kepler wprost zaleca raportowanie pierwszego podejścia, kosztu i weryfikacji [ABS] — [arXiv 2610.00834](https://arxiv.org/abs/2610.00834)
- Zbyt podobne zadania: kryterium „wspólny program ≥50% krótszy” jako test nowości [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2)
- Generatory do zadań ARC bywają używane do masowej produkcji danych treningowych (re-ARC, Hodel 2024; BARC, Li i in. 2024). Zwycięzca 2025 (NVARC) opierał się na „ciężkim generowaniu danych syntetycznych” [PEŁNY dla NVARC] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1); re-ARC i BARC [PAM] — [re-ARC, arXiv 2404.07353](https://arxiv.org/abs/2404.07353)

### Inferences
Lista kontrolna dla naszego generatora (wniosek z powyższego, nie z jednego źródła):
1. Odpowiedź generatywna, czyli robot buduje lub ustawia, a sędzia sprawdza regułę. Brak wielokrotnego wyboru usuwa skrót z RAVEN.
2. Przy każdym nowym zestawie uruchamiać trzech „wartowników”: agenta losowego (cel: <1/10 000 sukcesów na poziom), agenta ślepego (widzi tylko stan końcowy lub dostępne klocki, bez przykładów) i agenta z wyszukiwaniem po gramatyce reguł (mówi, ile prób kosztuje siłowe przejrzenie przestrzeni reguł).
3. Rozdzielić rodziny reguł na treningowe i testowe na poziomie gramatyki (inne operatory i ich połączenia), a nie tylko na poziomie losowania instancji. Walidacja na regułach z puli testowej (albo z trzeciej, osobnej puli), nigdy z treningowej.
4. Losowe ziarno reguł testowych trzymać w tajemnicy i generować świeże reguły przy każdym pomiarze. Publiczny zestaw ma pokazywać format, a nie mechaniki.
5. Dystraktory: atrybuty bez znaczenia, które się zmieniają (jak w PGM), oraz trudne negatywy (jak w Bongard-HOI).
6. Test nowości dla nowej reguły: czy da się ją zapisać jako krótką modyfikację reguły już widzianej (miara długości opisu w gramatyce).
7. Miara efektywności: próby lub akcje do kryterium względem referencji, z karą za nadmiar (jak kwadrat w RHAE) i z twardym odcięciem.
8. Raportować koszt (czas obliczeń lub tokeny) obok wyniku, osobno dla „gołego” ucznia i dla ucznia z uprzężą.

### Gaps
- Nie znalazłem systematycznego przeglądu „jak hakowano benchmarki abstrakcyjnego rozumowania” z lat 2025–2026; powyższa lista to synteza z pojedynczych prac.

## 5. Klasyczne metody nieneuronowe (synteza programów, przeszukiwanie gramatyki reguł, DSL) i ich koszt

### Takeaway
Przeszukiwanie programów w specjalnym języku (DSL) było pierwszą skuteczną metodą na ARC i nadal jest częścią zwycięskich systemów. Dziś najsilniejsze są hybrydy: model językowy plus przeszukiwanie lub ewolucja programów, trening w trakcie testu oraz bardzo małe modele rekurencyjne. Koszt waha się od ułamka dolara do dziesiątek dolarów za zadanie.

### Cited Findings
- Konkurs ARC na Kaggle w 2020 wygrał icecuber przeszukiwaniem po DSL w C++ (głębokość 3–4 transformacji); wynik ok. 20% na zbiorze prywatnym [PAM] — [ARC Prize 2024 Technical Report](https://arxiv.org/pdf/2412.04604)
- SOAR (Pourcel, Colas, Oudeyer; 2. nagroda za pracę w 2025) to samodoskonaląca się ewolucyjna synteza programów [PEŁNY, tylko opis] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- Małe modele: TRM (Tiny Recursive Model, 7 mln parametrów) ma 45% na ARC-AGI-1 i 8% na ARC-AGI-2. CompressARC (76 tys. parametrów, bez wstępnego treningu, uczony od zera na każdym zadaniu jako problem kompresji) ma ok. 20% na ARC-AGI-1 przy ok. 20 min na zadanie na jednej karcie RTX 4070 (inne miejsce raportu podaje 20–34% na ARC-AGI-1 i 4% na ARC-AGI-2) [PEŁNY] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- Koszt: NVARC $0,20 za zadanie przy 24%; Poetiq z Gemini 3 Pro $31 za zadanie przy 54%; Gemini 3 Pro zużył 96 tokenów rozumowania na jedno zadanie ARC-AGI-1, a Gemini 3 Deep Think 138 000 [PEŁNY] — [arXiv 2601.10904](https://arxiv.org/html/2601.10904v1)
- W ARC-AGI-3 dwie najlepsze prace z podglądu 2025 stosowały przeszukiwanie przestrzeni akcji z heurystyką [PEŁNY] — [arXiv 2603.24621](https://arxiv.org/html/2603.24621v2). Kepler używa hipotez jako wykonywalnych modeli świata sprawdzanych na zapisanej historii przejść; koszt ok. $778 za 25 gier [ABS] — [arXiv 2610.00834](https://arxiv.org/abs/2610.00834)
- Starsze: Greenblatt (2024) generował tysiące programów w Pythonie z GPT-4o na zadanie i wybierał te zgodne z przykładami; ok. 42% na publicznej ewaluacji ARC-AGI-1 [PAM] — [ARC Prize 2024 Technical Report](https://arxiv.org/pdf/2412.04604)
- Dla robotów: programowanie logiki indukcyjnej (ILP, system Popper) użyto do wyprowadzania relacyjnych reguł zadań z demonstracji, np. dla wieży z klocków [SNIPPET, praca warsztatowa 2026, dokładne źródło niepewne] — [wyniki wyszukiwania, arXiv 2605.26828](https://arxiv.org/html/2605.26828)

### Inferences
- W naszej grze agent z wyszukiwaniem po gramatyce reguł powinien być obowiązkową referencją. Jeśli rozwiązuje reguły w małej liczbie prób przy znikomym koszcie, to gra mierzy głównie to, czy uczeń „zna gramatykę”, a nie efektywność uczenia. Wtedy trzeba poszerzyć przestrzeń reguł (kompozycje, parametry ciągłe, fizyka) albo mierzyć właśnie przewagę nad tą referencją.
- Wyszukiwanie po gramatyce ma koszt wykładniczy w głębokości złożenia reguł. Głębokość złożenia (1, 2, 3 operatory) to więc naturalne „pokrętło trudności”, którym da się sterować w generatorze.
- Uczciwe porównanie wymaga podawania kosztu obliczeń. CompressARC pokazuje, że nawet bez pretreningu da się mieć sensowny wynik przy około 20 min GPU na zadanie.

### Gaps
- Nie potwierdziłem dokładnych liczb icecubera ani Greenblatta z pierwotnych źródeł w tej sesji.
- Brak danych o koszcie i skuteczności samego przeszukiwania po DSL na ARC-AGI-2 i -3 z 2026.

## 6. Abstrakcyjne rozumowanie w świecie fizycznym lub ucieleśnionym (robot buduje odpowiedź, klocki 3D)

### Takeaway
Nie znalazłem żadnej pracy, w której robot rozwiązuje zadania typu Raven czy ARC, budując odpowiedź z fizycznych klocków, ani w symulacji, ani w realu. Najbliższe są: benchmarki stołowe z rozumowaniem (ale z instrukcją podaną wprost), łamigłówki fizyczne mierzące liczbę prób (PHYRE, Virtual Tools) oraz ILP do reguł z demonstracji. To luka, czyli szansa na oryginalność naszej gry.

### Cited Findings
- ManipulationNet: rzeczywiste zadania ułożenia kolorowych klocków według podanego promptu. To wykonywanie instrukcji, a nie odkrywanie reguły [SNIPPET] — [arXiv 2603.04363](https://arxiv.org/pdf/2603.04363)
- X2Real: symulacyjny benchmark z osobnym wymiarem „Reasoning”, w tym z zadaniem Wieża Hanoi do oceny planowania sekwencyjnego [SNIPPET] — [arXiv 2609.27449](https://arxiv.org/pdf/2609.27449)
- VLABench zawiera kategorie rozumowania logicznego w zadaniach sterowanych językiem [SNIPPET] — [arXiv 2412.18194](https://export.arxiv.org/pdf/2412.18194)
- Lumo-1 („Mind to Hand”, Astribot, 2025) to model VLA z rozumowaniem o pojęciach abstrakcyjnych na robocie dwuramiennym, ale bez zadań typu Raven czy ARC [SNIPPET] — [arXiv 2512.08580](https://arxiv.org/html/2512.08580v1)
- ELLMER (Nature Machine Intelligence 2025) łączy rozumowanie LLM z ramieniem Kinova w zadaniach domowych (np. robienie kawy) [SNIPPET] — [Nature MI](https://www.nature.com/articles/s42256-025-01005-x.pdf)
- PHYRE i Virtual Tools: fizyczne łamigłówki mierzące liczbę prób do sukcesu i uogólnianie na nowe szablony [PAM] — [arXiv 1908.05656](https://arxiv.org/abs/1908.05656)
- ARCANA (2026) to nowy benchmark abstrakcji i analogii, czysto wizualny, nie fizyczny [SNIPPET, tylko tytuł] — [arXiv 2610.29271](https://arxiv.org/pdf/2610.29271)

### Inferences
- Przeniesienie do ramienia zmienia naturę zadania: odpowiedź staje się generatywna i fizyczna (koniec stronniczości wielokrotnego wyboru), ale dochodzi szum wykonania. Trzeba rozdzielić błąd reguły od błędu chwytu, na przykład logując zamiar (stan docelowy wybrany przez ucznia) osobno od wyniku fizycznego, albo dając tryb „idealnego wykonania” jako kontrolę.
- „Ruchy-pytania” (robot buduje układ, żeby sprawdzić hipotezę, jak w Zendo) pasują do pomiaru efektywności. Każde pytanie ma koszt w akcjach, więc liczba prób do kryterium jest naturalną walutą, jak w RHAE.
- Fizyczne priory dopuszczone w ARC-AGI-3 (grawitacja, pęd, odbicia) można użyć jako atrybutów reguł, na przykład „reguła dotyczy tego, co się przewraca”. To jest coś, czego płaskie benchmarki nie mają.

### Gaps
- Brak znalezionej pracy z Raven lub ARC na robocie. Możliwe, że istnieją niszowe prace (np. warsztatowe) niewyłapane w dwóch wyszukiwaniach; warto osobno poszukać haseł „Bongard robot”, „ARC embodied”, „Zendo robot”.

### Ochrona prawna: co jest ogólną mechaniką, a co chronioną treścią (dotyczy całości)
- Oficjalne Raven's Progressive Matrices (Standard, Coloured, Advanced) to komercyjny test psychologiczny (obecnie wydawany przez Pearson). Jego pozycje testowe są chronione prawem autorskim i objęte zasadami bezpieczeństwa testów, więc nie wolno ich kopiować ani odtwarzać [PAM]. Wolno korzystać z ogólnej idei „macierz 3×3 z regułą w wierszach”, podobnie jak robią to PGM i RAVEN, które same generują swoje pozycje [PAM, ogólna zasada: chroni się wyrażenie, nie idee i mechaniki].
- Zadania ARC-AGI-1/2 są publiczne na GitHubie na licencji Apache 2.0 [PAM — sprawdzić w repozytorium fchollet/ARC-AGI]. Nie należy jednak używać konkretnych zadań ARC jako treści naszej gry: byłaby to kopia, a do tego są w danych pretreningowych modeli (przeciek, punkt 4). Licencji gier ARC-AGI-3 nie sprawdziłem.
- Zendo to nazwa i produkt (Looney Labs). Mechanika „ukryta reguła i budowanie przykładów” jest ogólna i starsza (Eleusis, 1956) [PAM]. Nie używać nazwy, zasad wydawniczych ani zestawów figur z gry.
- Ogólne mechaniki, z których możemy swobodnie korzystać: gramatyka reguł (relacja × atrybut × obiekt), podziały niewidzianych reguł, format przykłady tak/nie, metryka „akcje względem człowieka” z karą i odcięciem, testy losowego i ślepego agenta, test nowości przez kompresję. Każdą konkretną treść (zestawy figur, kolorów, układy, poziomy) trzeba wygenerować samodzielnie.
