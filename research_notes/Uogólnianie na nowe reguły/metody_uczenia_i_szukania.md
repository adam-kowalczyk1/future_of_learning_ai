# Metody uczenia i szukania, które dają uogólnianie na nowe reguły i nowe połączenia reguł (stan na 2026-12-10)

Oznaczenia źródeł:
- [PEŁNY]: przeczytany pełny tekst (HTML z arXiv/PMC). Liczby wyciągał automatyczny streszczacz, więc tam, gdzie tekst sam sobie przeczy, piszę o tym wprost.
- [ABS]: tylko abstrakt.
- [SNIPPET]: tylko wynik wyszukiwarki lub streszczenie z drugiej ręki.
- [PAM]: z pamięci modelu, niesprawdzone w tej sesji.

Ograniczenia sieci: nature.com, ar5iv i arcprize.org nie były dostępne. Nature (MLC) czytałem przez PMC, ARC Prize przez kopie na arXiv.

## 1. Meta-uczenie kompozycyjności: MLC (Lake i Baroni, Nature 2023)

### Takeaway
MLC to zwykły transformer seq2seq, który przeszedł meta-uczenie na 100 tys. epizodów, każdy z nową, losowo wygenerowaną gramatyką. Na takim treningu osiąga ludzki poziom systematyczności: 82,4% przy próbkowaniu wobec 80,7% u ludzi. Na SCAN i COGS w podziałach typu „nowe połączenie znanego słowa” ma błąd poniżej 1%. Całkowicie zawodzi (100% błędu) tam, gdzie wymagana jest produktywność: dłuższe wyjścia na SCAN i nowe struktury zdań na COGS. Uogólnia więc w obrębie rozkładu „gramatyk”, którego go nauczono, a nie poza nim.

### Cited Findings
- [PEŁNY] Zadanie few-shot instruction learning, 25 osób: ludzie mieli 80,7% dokładnych odpowiedzi algebraicznych, a 72,5% na wyjściach dłuższych niż w przykładach. MLC z dekodowaniem zachłannym (najbardziej systematyczny przebieg) miał 100%. MLC z próbkowaniem miał 82,4%, a na dłuższych wyjściach 77,8% — [Lake & Baroni 2023, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] MLC powiela typy ludzkich błędów. Błędy „jeden-do-jednego” to 24,4% błędów ludzi i 56,3% błędów MLC. Błędy „ikonicznej konkatenacji” to 23,3% u ludzi i 13,8% u MLC. Trudność poszczególnych zadań w MLC koreluje z ludzką (r = 0,788, n = 10 zadań) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] Zadanie otwarte, 29 osób: modalna odpowiedź u 58,6% ludzi i w 65,0% próbek MLC. Wzorzec jeden-do-jednego: 62,1% wobec 66,0%. Ikoniczna konkatenacja: 79,3% wobec 85,0%. Wzajemna wyłączność: 93,1% wobec 99,0% — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] Błąd MLC na SCAN (średnia z 5 przebiegów): add-jump 0,22%, around-right 0,04%, opposite-right 0,06%. Zwykły seq2seq: 99,27%, 51,13% i 100%. Na COGS, w 18 typach uogólnienia leksykalnego, MLC ma 0,87% błędu, a seq2seq 6,08% — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] MLC ma 100% błędu na podziale SCAN length i na trzech nowych strukturach zdaniowych COGS. Autorzy piszą, że model nie radzi sobie z „nieprzećwiczonymi formami uogólnienia” ani z pojęciami spoza rozkładu meta-uczenia. Nie umie też wytwarzać nowych symboli — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] Koszt jest mały: około 1,4 mln parametrów, 100 000 epizodów treningowych i 50 epok. Każdy epizod to losowa gramatyka (4 reguły prymitywne, 3 reguły funkcyjne, 14 przykładów do nauki, 10 zapytań), a gramatyki walidacyjne są wyłączone z treningu. W 20% zapytań cel zastępowano odpowiedzią „heurystyczną”, którą ludzie często dają. Dzięki temu model uczy się także ludzkich skrzywień — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] Dla GPT-4 artykuł nie podaje liczb, tylko wstępną uwagę, że systematyczność jest dla niego nadal trudna — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)

### Inferences
- Działającym składnikiem MLC są dane: trening na wielu różnych regułach losowanych z jednej „metagramatyki”. Architektura jest zwyczajna. Uogólnianie na nowe reguły pojawia się wtedy, gdy „nowa reguła” to nowa próbka z tego samego generatora reguł. Gdy test wymaga innej formy kompozycji (długość, rekurencja), metoda nie pomaga.
- Ludzki poziom w MLC jest zdefiniowany na wąskim, sztucznym zadaniu z kilkoma tuzinami osób. Na SCAN i COGS MLC jest dopasowany do podziałów leksykalnych, a w strukturalnych przegrywa.

### Gaps
- Nie sprawdziłem prac z lat 2024–2026, które rozszerzają MLC na produktywność lub prawdziwy język (np. kontynuacje Lake'a). Brak źródła w tej sesji.
- Nie mam liczb porównania z GPT-4 (są w Supplementary Information 3, którego nie czytałem).

## 2. Trening w czasie testu (TTT) na ARC: Akyürek, MindsAI, ARChitects, NVARC

### Takeaway
TTT to krótkie douczenie małego modelu, osobno dla każdego zadania testowego, na jego 2–5 przykładach z augmentacjami. To najmocniej udokumentowana metoda, która podnosi wyniki na ARC. Fine-tunowany model 8B rośnie dzięki niej z 18,3% do 47,1% na publicznym zbiorze ewaluacyjnym ARC-AGI-1. Raport ARC Prize 2024 stwierdza, że żadne rozwiązanie transdukcyjne bez TTT nie przekroczyło 11%. TTT dalej jest rdzeniem zwycięzców 2025 (NVARC 24,03% na ARC-AGI-2 przy około 0,20 USD na zadanie). Na ARC-AGI-2 wyniki są jednak znacznie niższe niż na AGI-1, więc TTT nie rozwiązuje problemu naprawdę nowych reguł.

### Cited Findings
- [ABS] Akyürek i in. 2024: TTT daje „do 6× wyższą dokładność” niż fine-tunowany model bazowy. Model 8B osiąga 53,0% na publicznym zbiorze walidacyjnym ARC, a w połączeniu z syntezą programów 61,9%, czyli średni poziom człowieka. Na BIG-Bench Hard (10-shot) wynik rośnie z 50,5% do 57,8% — [arXiv 2411.07279](https://arxiv.org/abs/2411.07279)
- [PEŁNY] Ablacje na podzbiorze 80 zadań: Llama-3.2 1B ma 5 przed TTT i 29 po TTT. Streszczacz podawał „%”, ale inne miejsca tekstu sugerują, że chodzi o liczbę zadań z 80, więc jednostkę trzeba sprawdzić w oryginale. Osobny adapter LoRA na każde zadanie bije adapter wspólny (29 wobec 24). Bez straty na wyjściach przykładów wynik spada z 29 do 26. Na pełnym publicznym zbiorze ewaluacyjnym model 8B rośnie z 18,3% do 47,1%. Semi-private: 47,5%. Koszt: około 12 godzin na jednym A100 dla około 100 zadań, czyli około 7 minut GPU na zadanie. Uwaga: w tekście ablacji są liczby wewnętrznie sprzeczne (np. „38%” opisane jako spadek) — [arXiv HTML 2411.07279](https://arxiv.org/html/2411.07279)
- [PEŁNY] Na BBH zysk z TTT zależy od zadania. Boolean Expressions spada z 85,7% do 80,4%, a Dyck Languages i Hyperbaton zyskują najbardziej — [arXiv HTML 2411.07279](https://arxiv.org/html/2411.07279)
- [PEŁNY] Autorzy sami zastrzegają, że publiczne zadania ARC mogły trafić do pretreningu Llamy, i że hiperparametry stroili na tym samym podzbiorze 80 zadań — [arXiv HTML 2411.07279](https://arxiv.org/html/2411.07279)
- [PEŁNY] ARC Prize 2024 na Kaggle (prywatny zbiór, 100 zadań, jedno P100, mniej niż 12 h, około 10 USD mocy): MindsAI 55,5% (kod niejawny, bez nagrody), ARChitects 53,5% (1. miejsce), Barbadillo i alijs po 40%. Wszystkie czołowe podejścia transdukcyjne z LLM używały TTT, a żadne bez TTT nie przekroczyło 11%. Raport nie zawiera ablacji, która wydzielałaby wkład samego TTT — [ARC Prize 2024 Technical Report](https://arxiv.org/html/2412.04604v2)
- [ABS] ARChitects („Product of Experts”, 2025): 71,6% (286,5 z 400) na publicznym zbiorze ewaluacyjnym ARC-AGI-1 przy koszcie około 2 centów na zadanie (RTX 4090 po 0,36 USD/h). Metoda: augmentacje przy treningu, generowaniu i ocenie; przeszukiwanie DFS kandydatów; LLM jednocześnie generuje i ocenia kandydatów prawdopodobieństwem pod różnymi „perspektywami” (augmentacjami) — [arXiv 2505.07859](https://arxiv.org/abs/2505.07859)
- [PEŁNY] ARC Prize 2025 (ARC-AGI-2, prywatny zbiór): 1. NVARC 24,03% (rozwija TTT ARChitects z 2024 i mocno opiera się na syntetycznych danych); 2. ARChitects 16,53% (dyfuzyjny model językowy z maskowaniem, świadomy 2D, z rekurencyjnym samopoprawianiem); 3. MindsAI 12,64% (fine-tuning w czasie testu, zespoły augmentacji, tokenizer dropout); 4. Lonnie 6,67%; 5. Barbadillo 6,53%. Najlepszy wynik kosztował około 0,20 USD na zadanie. Zgłosiło się 1455 zespołów — [ARC Prize 2025 Technical Report](https://arxiv.org/html/2601.10904v1)
- [SNIPPET/README] NVARC: 103 tys. syntetycznych zagadek i około 3,2 mln augmentowanych, model Qwen3 4B w części ARChitects oraz poprawiony Tiny Recursive Model. Wkład poszczególnych części nie jest podany w README — [GitHub NVARC](https://github.com/arnuvt/NVARC)

### Inferences
- Wyjaśnienie, dlaczego TTT działa, jest moją interpretacją wspartą ablacjami. Kilka przykładów z augmentacjami (obroty, odbicia, permutacje kolorów, leave-one-out) zamienia jedno zadanie w setki mini-przykładów. Osobny adapter na zadanie pozwala modelowi „przestawić się” na regułę, której nie da się wyrazić samym kontekstem. Pomaga też głosowanie po augmentacjach, które działa jak samo-spójność. Osobny adapter bije wspólny, co wspiera tezę, że zysk bierze się z wyspecjalizowania pod konkretne zadanie.
- TTT dobrze wykorzystuje wiedzę o regułach zdobytą wcześniej (pretrening i dane syntetyczne), ale nie tworzy nowych prymitywów. Przemawia za tym spadek z ~53–56% (AGI-1) do 24% (AGI-2) przy podobnej metodzie i większych danych.
- Wszystkie liczby na publicznym zbiorze ewaluacyjnym ARC-AGI-1 mogą być zawyżone przez przeciek do pretreningu. Wyniki z prywatnego zbioru Kaggle (55,5%, 24%) są czystsze.

### Gaps
- Nie przeczytałem pełnego write-upu NVARC (nvarc_2025.pdf), więc nie znam ablacji: ile daje SDG (generowanie danych syntetycznych), ile TTT, a ile TRM.
- Nie mam niezależnej ablacji „z TTT / bez TTT” na prywatnym zbiorze ARC-AGI-2.

## 3. Synteza programów, uczenie bibliotek i przeszukiwanie przez LLM

### Takeaway
Przeszukiwanie programów daje uogólnianie tam, gdzie reguła daje się zapisać jako kod złożony z prymitywów. Ręczny DSL z 2020 roku dawał 20%, a zespół zgłoszeń z 2020 aż 49% prywatnego ARC-AGI-1. Losowanie tysięcy programów przez LLM dało 42–43% (Greenblatt). Ewolucyjne harnessy na frontier LLM dały 54% na ARC-AGI-2 (Poetiq, 31 USD na zadanie). Koszt rośnie jednak bardzo szybko: szacowano około 100 mln programów na zadanie, żeby dojść do 85% na AGI-1. Indukcja (program) i transdukcja (bezpośrednia odpowiedź) rozwiązują różne zadania, więc najlepsze są zespoły obu.

### Cited Findings
- [PEŁNY] Wyszukiwanie w DSL (icecuber i in.): zwycięzca z 2020 miał 20%, a prosty zespół wszystkich zgłoszeń z 2020 osiągnął 49% prywatnego zbioru. Najlepsze pojedyncze rozwiązanie DSL na Kaggle 2024 miało 40%. Raport wnioskuje, że około połowa ARC-AGI-1 daje się rozwiązać brutalnym przeszukiwaniem, więc te zadania słabo mierzą postęp — [ARC Prize 2024 TR](https://arxiv.org/html/2412.04604v2)
- [PEŁNY] Greenblatt: GPT-4o losuje tysiące programów w Pythonie na zadanie i debuguje najlepsze. Wynik: 43% semi-private i 42% public. Raport szacuje, że do 85% potrzeba około 100 mln programów na zadanie, czyli wielu milionów USD na 100 zadań. Dla porównania wyniki pass@1 w tym czasie: o1-preview 18%/21%, Claude 3.5 Sonnet 14%/21%, GPT-4o 5%/9%. Limit na leaderboardzie ARC-AGI-Pub wynosił 10 000 USD w API, czyli około 1000× więcej niż na Kaggle — [ARC Prize 2024 TR](https://arxiv.org/html/2412.04604v2)
- [PEŁNY] Jeremy Berman (ewolucyjne przeszukiwanie): 53,6% semi-private i 58,5% public — [ARC Prize 2024 TR](https://arxiv.org/html/2412.04604v2)
- [ABS] Hypothesis Search (Wang i in., ICLR 2024): LLM najpierw formułuje hipotezy w języku naturalnym, potem zamienia je na programy w Pythonie i sprawdza na przykładach. Na losowych 100 zadaniach ARC: 30% przy automatycznym streszczaniu hipotez, 33% gdy człowiek wybiera hipotezy, 17% przy bezpośrednim promptowaniu — [arXiv 2309.05660](https://arxiv.org/abs/2309.05660)
- [PEŁNY] Li i in. (BARC): indukcja jest lepsza przy precyzyjnych obliczeniach i składaniu kilku pojęć, a transdukcja przy „rozmytych” pojęciach percepcyjnych. Zbiory rozwiązanych zadań są stabilne między seedami, ale różne dla obu metod. Około 9% programów pasujących do przykładów treningowych to fałszywe trafienia, które głosowanie większościowe częściowo odfiltrowuje. Dokładność indukcji rośnie niemal monotonicznie z liczbą próbek (do 20 tys. na zadanie) — [arXiv HTML 2411.02272](https://arxiv.org/html/2411.02272v4)
- [PEŁNY] Raport 2024: najlepsze pojedyncze rozwiązania czysto transdukcyjne i czysto indukcyjne miały po około 40%. O czołówkę walczyły tylko zespoły łączące oba podejścia — [ARC Prize 2024 TR](https://arxiv.org/html/2412.04604v2)
- [PEŁNY] Poetiq (otwarty harness na Gemini 3 Pro) podniósł ARC-AGI-2 z 31% (0,81 USD na zadanie) do 54% (31 USD na zadanie). Na Claude Opus 4.5 dał wynik porównywalny przy około 60 USD na zadanie, bez dokładnej liczby — [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [PEŁNY] Raport 2025 nazywa wspólny motyw roku „pętlami doskonalenia” (refinement loops): ewolucyjną syntezę programów (generuj, weryfikuj, powtórz), TTT, małe modele bez pretreningu i chain-of-thought z weryfikatorem. Na jednym zadaniu Gemini 3 Pro zużył 96 tokenów rozumowania, a Deep Think 138 000 — [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [PEŁNY] SOAR (Pourcel, Colas, Oudeyer; 2. nagroda za artykuł 2025): LLM jest douczany na własnych śladach przeszukiwania i poprawia otwarte rozwiązania ARC-AGI-1 do 52%, bez ręcznego DSL ani zbioru rozwiązań. CompressARC (3. nagroda): bez pretreningu, 76 tys. parametrów, około 20% na ARC-AGI-1 eval przy około 20 minutach na zadanie na RTX 4070. Raport podaje też 20–34% i 4% na AGI-2, co jest wewnętrznie niespójne. TRM (1. nagroda): 7 mln parametrów, 45% na AGI-1 i 8% na AGI-2 — [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [ABS] DreamCoder: cykl wake-sleep na przemian dopisuje do biblioteki nowe abstrakcje symboliczne i uczy sieć, która prowadzi przeszukiwanie. Odkrywa m.in. elementy programowania funkcyjnego, algebrę wektorów i prawa Newtona oraz Coulomba. Abstrakt nie podaje liczb o transferze — [arXiv 2006.08381](https://arxiv.org/abs/2006.08381)

### Inferences
- Synteza programów uogólnia kompozycyjnie z definicji: nowa reguła to nowe złożenie istniejących prymitywów. Granicą jest zestaw prymitywów (DSL, wiedza LLM) i koszt przeszukiwania, który rośnie wykładniczo z głębokością kompozycji. Uczenie bibliotek (DreamCoder) i douczanie na własnych śladach (SOAR) to próby przesunięcia tej granicy. W tej sesji brak twardych liczb, że robią to na ARC-AGI-2.
- Koszt na zadanie rozciąga się na kilka rzędów wielkości: 0,02 USD (ARChitects na AGI-1), 0,20 USD (NVARC na AGI-2), 0,81–31 USD (Poetiq na AGI-2), a dla LLM z tysiącami programów (Greenblatt) setki do tysięcy USD na cały zbiór. Porównania wyników bez kosztu są mylące.

### Gaps
- Brak twardego kosztu USD na zadanie dla Greenblatta. Znana jest tylko skala: tysiące programów na zadanie i limit 10 tys. USD na zbiór.
- Nie znalazłem liczbowej ewaluacji DreamCoder ani bibliotek abstrakcji na ARC-AGI-2.
- Wynik Poetiq na prywatnym zbiorze jest nieznany; liczby dotyczą semi-private lub public według raportu.

## 4. Dane i curriculum: meta-cele PGM, augmentacje, syntetyczne rodziny reguł (RE-ARC, BARC, NVARC), skalowanie różnorodności reguł

### Takeaway
Pomocnicze przewidywanie reguły (meta-cele w PGM) wyraźnie pomaga przy nowych połączeniach znanych reguł: held-out attribute pairs rosną z 27,2% do 51,7%. Nie pomaga przy nowych wartościach ani nowych atrybutach: ekstrapolacja spada z 17,2% do 15,5%, held-out attribute shape-colour daje 13%. Syntetyczne rodziny reguł (BARC: 100–160 ręcznych „ziaren”, z których powstaje 200–400 tys. zadań; NVARC: 103 tys. zagadek) to obecnie główne źródło postępu na ARC. BARC raportuje jednak, że wynik nasyca się wraz z liczbą ludzkich ziaren. Różnorodność generowanych reguł jest więc ograniczona przez różnorodność ziaren.

### Cited Findings
- [PEŁNY] PGM, model WReN, dokładność testowa w procentach bez meta-celu (β=0) / z meta-celem (β=10): Neutral 62,6/76,9; Interpolation 64,4/67,4; Extrapolation 17,2/15,5; Held-out shape-colour 12,5/13,0; Held-out line-type 14,4/16,4; Held-out Triples 19,0/20,1; Held-out Triple Pairs 41,9/56,3; Held-out Attribute Pairs 27,2/51,7. Na walidacji (rozkład treningowy) te same modele mają 59–94%, więc luka uogólnienia jest ogromna — [Barrett i in. 2018, arXiv HTML](https://arxiv.org/html/1807.04225)
- [PEŁNY] Na podziale Neutral bazowe modele dają mniej: Wild-ResNet 48,0%, ResNet-50 42,0%, LSTM 35,8%, CNN+MLP 33,0%, a model ślepy na kontekst 22,4% — [arXiv HTML 1807.04225](https://arxiv.org/html/1807.04225)
- [PEŁNY] BARC: 100–160 ręcznie napisanych programów-ziaren. GPT-4 i GPT-4o-mini mutują je i opisują, co daje ARC-Potpourri (400 tys. zadań, w tym 100 tys. przykładów RE-ARC) i ARC-Heavy (200 tys.). Model to Llama-3.1-8B. Na publicznej walidacji ARC (400 zadań, 2 próby): indukcja 38,0%, transdukcja z TTT i rerankingiem 43,0%, transdukcja bez TTT 19,25%, zespół bez TTT 37,5%, zespół z TTT i rerankingiem 56,75%. Akyürek z modelami BARC osiąga 61,9% przy średniej człowieka 60,2%. Wersja okrojona (limity Kaggle) ma 36,5% na walidacji i 19% na prywatnym teście — [arXiv HTML 2411.02272](https://arxiv.org/html/2411.02272v4)
- [PEŁNY] BARC: dokładność rośnie z ilością danych syntetycznych, ale nasyca się wraz z liczbą ludzkich ziaren (bez krzywej liczbowej w tekście). Przy 100 tys. zadań z opisami od GPT-4 zespół ma 26,5%, a z opisami tylko od GPT-4o-mini 19,5%. Jakość generatora ma znaczenie. Autorzy sami piszą, że system nie poprawia się przez rozwiązywanie nowych problemów i opiera się na 160 ziarnach — [arXiv HTML 2411.02272](https://arxiv.org/html/2411.02272v4)
- [PEŁNY] Akyürek: dane wygenerowane przez LM (bez RE-ARC) w fine-tuningu raczej szkodziły, a usunięcie transformacji geometrycznych pogarszało wynik. Liczby są tylko na rysunku 13 — [arXiv HTML 2411.07279](https://arxiv.org/html/2411.07279)
- [SNIPPET/README] NVARC: 103 tys. syntetycznych zagadek i około 3,2 mln augmentowanych. Raport 2025 opisuje NVARC jako rozwiązanie „mocno oparte na generowaniu danych syntetycznych” — [GitHub NVARC](https://github.com/arnuvt/NVARC); [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [PAM] RE-ARC (Hodel 2024, arXiv 2404.07353) to ręcznie napisane generatory dla 400 zadań treningowych ARC, które tworzą dowolnie wiele nowych instancji tych samych reguł. Nie zweryfikowałem w tej sesji.

### Inferences
- Wzór powtarza się w MLC, PGM i BARC. Dane i cele pomocnicze, które wymuszają jawną reprezentację reguły, pomagają przy nowych kombinacjach elementów widzianych w treningu. Nie pomagają przy wartościach ani prymitywach spoza treningu.
- RE-ARC i augmentacje dają nowe instancje znanych reguł. BARC i NVARC dają nowe reguły, ale tylko jako mutacje ludzkich ziaren. Nasycenie względem liczby ziaren w BARC to najlepszy dostępny sygnał, że różnorodność reguł skaluje się słabiej niż liczba przykładów. Jawnej krzywej skalowania różnorodności reguł nie znalazłem.
- Curriculum głębokości kompozycji nie pojawiło się w czołowych rozwiązaniach ARC, które przeczytałem.

### Gaps
- Brak bezpośredniego badania typu „liczba różnych rodzin reguł w treningu a wynik na regułach wyłączonych” dla ARC w 2025–2026.
- Nie przeczytałem write-upu NVARC: nie wiem, jakim LLM generowano zagadki ani jaka jest ablacja SDG.
- Nie zweryfikowałem RE-ARC (abstraktu ani liczb).

## 5. Agenci z interaktywnym modelem świata (ARC-AGI-3)

### Takeaway
ARC-AGI-3 wystartował 25 marca 2026 jako zestaw interaktywnych gier. W konfiguracji standardowej frontier LLM miały na starcie poniżej 1% (np. Gemini 3.1 Pro 0,37%). Wiosną i latem 2026 pojawiły się preprinty agentów piszących model świata w Pythonie, weryfikowany powtórką zapisanych obserwacji. Agenci ci deklarują rozwiązanie większości lub całości 25 publicznych gier, a OPINE-World raportuje 78–84% efektywności akcji względem człowieka. Wszystko to jest na publicznym, łatwiejszym zbiorze, przez autorów i bez recenzji. Na zbiorach prywatnych nic nie jest zweryfikowane.

### Cited Findings
- [SNIPPET] Na starcie ARC-AGI-3 (25.03.2026): Gemini 3.1 Pro 0,37%, GPT-5.4 0,26%, Claude Opus 4.6 0,25%, Grok 4.2 0%. Ludzie rozwiązują 100% środowisk. Epoch AI (30.10.2026) ocenia benchmark jako „Flawed”, bo standardowy harness zaniża możliwości modeli. Krytykowano też karę za efektywność w punktacji — [ARC-AGI-3 paper arXiv 2603.24621](https://arxiv.org/html/2603.24621); [eWeek](https://www.eweek.com/news/ai-test-reality-check-neuron/); [Epoch AI review](https://epoch.ai/benchmarks/arc-agi-3/review)
- [PEŁNY] Raport ARC Prize 2025 zapowiada ARC-AGI-3 jako pierwszą dużą zmianę formatu: setki interaktywnych środowisk, które testują eksplorację, planowanie, pamięć i odkrywanie celu, oraz punktację efektywności akcji względem ludzi — [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [ABS] Rodionov (arXiv 2607.15439): porównanie czterech zagnieżdżonych agentów na Codex (tekstowy, wykonywalny model świata, plus upraszczanie, plus dokładna weryfikacja powtórką) z gpt-5.4 i gpt-5.5. Wykonywalny model świata nie zawsze pomaga: z gpt-5.5 wariant tekstowy bije wariant wykonywalny o elastycznym interfejsie. Upraszczanie pomaga w 3 z 4 ustawień. Weryfikacja powtórką jest zawsze pierwsza, ale kosztuje więcej. Z gpt-5.6-sol wariant z weryfikacją przechodzi wszystkie publiczne poziomy przy około 99% efektywności akcji względem człowieka. Wariant tekstowy przy „max” przechodzi wszystko z 41% mniej akcji niż ludzki baseline. Zysk ze silniejszego modelu i wysiłku często przewyższa różnice między wariantami. Autor sam zastrzega, że gpt-5.6-sol jest nowszy niż gry, a wynik oznacza tylko nasycenie zbioru publicznego — [arXiv 2607.15439](https://arxiv.org/abs/2607.15439)
- [SNIPPET] Rodionov (arXiv 2605.05138): pierwszy baseline, czyli jeden agent kodujący z modelem świata w Pythonie, sprawdzanym na przeszłych obserwacjach i upraszczanym. Wynik na 25 publicznych grach autor nazywa wstępnym. Zbiór publiczny jest łatwiejszy — [arXiv 2605.05138](https://arxiv.org/html/2605.05138)
- [ABS] OPINE-World (arXiv 2607.01531): wspólna abstrakcja hipotez (tymczasowe obiekty, niepełne wyjaśnienia przyczynowe, bayesowska przestrzeń hipotez) dla eksploracji i rewizji programu. RHAE rośnie dla Claude Opus 4.8 high z 1,5% do 78,4%, a dla GPT-5.5 high z 0,5% do 84,3%. Abstrakt nie podaje kosztu ani informacji, czy to zbiór publiczny. Według wyszukiwarki tekst mówi o 20 z 25 gier wobec 14 dla baseline'u — [arXiv 2607.01531](https://arxiv.org/abs/2607.01531)

### Inferences
- Ten sam wzór co w statycznym ARC przeniósł się do gier. Wygrywa pętla „hipoteza jako kod, potem weryfikacja na obserwacjach”, z naciskiem na dokładne odtworzenie historii i upraszczanie programu, czyli MDL. Największą dźwignią pozostaje jednak siła bazowego LLM.
- Skok z poniżej 1% do 78–99% w ciągu kilku miesięcy na publicznych 25 grach, przy modelach nowszych niż gry, jest silnym sygnałem możliwej kontaminacji lub nadmiernego dostrojenia harnessu. Raport 2025 już dla AGI-1/2 opisuje przeciek: Gemini 3 używał poprawnych kolorów ARC bez wzmianki o ARC w promptach.

### Gaps
- Nie mam zweryfikowanych wyników ARC Prize 2026 (termin zgłoszeń 2 listopada 2026) ani wyników na semi-private lub private ARC-AGI-3.
- Brak kosztów USD dla agentów z modelem świata.

## 6. Co pomaga przy naprawdę nowych regułach, a co tylko przy nowych instancjach znanych reguł

### Takeaway
Większość udokumentowanych metod (meta-uczenie, meta-cele, dane syntetyczne, augmentacje, TTT) poprawia rekombinację znanych prymitywów i nowe instancje reguł z rozkładu treningowego. Zawodzi przy ekstrapolacji, nowych atrybutach i nowych formach kompozycji. Najbliżej „naprawdę nowych reguł” są pętle szukania z weryfikacją (synteza programów, ewolucyjne harnessy, agenci z modelem świata w kodzie), ale płacą za to wykładniczym kosztem i zależą od wiedzy LLM, która może pochodzić z przecieku.

### Cited Findings
- [PEŁNY] PGM: meta-cele podnoszą wyniki przy nowych parach (27→52%, 42→56%), ale nie przy ekstrapolacji (17→15,5%) ani nowych atrybutach (12,5→13%) — [arXiv 1807.04225](https://arxiv.org/html/1807.04225)
- [PEŁNY] MLC: poniżej 1% błędu przy nowych połączeniach leksykalnych i 100% błędu przy produktywności, czyli długości i nowych strukturach — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072/)
- [PEŁNY] Raport 2025 twierdzi, że wydajność rozumowania AI jest ograniczona pokryciem wiedzy, w przeciwieństwie do ludzi. ARC-AGI-1 i 2 są według niego już przeuczane, celowo lub nie. Dowód: Gemini 3 w weryfikacji używał poprawnego mapowania kolorów ARC, mimo że harness nie wspominał o ARC. Semi-private (120 zadań) był wystawiony na API komercyjne. Każde zadanie ARC-AGI-2 rozwiązały co najmniej 2 osoby bez specjalnego przygotowania — [ARC Prize 2025 TR](https://arxiv.org/html/2601.10904v1)
- [PEŁNY] Raport 2024: 49% prywatnego ARC-AGI-1 jest rozwiązywalne brutalnym przeszukiwaniem programów z 2020 roku, a na tym samym zbiorze raportowano około 10 tys. wyników, co grozi przeuczeniem — [ARC Prize 2024 TR](https://arxiv.org/html/2412.04604v2)
- [PEŁNY] BARC wprost pisze, że nie jest jasne, czy metoda wychodzi poza ARC i zadania dające się zapisać jako kod — [arXiv 2411.02272](https://arxiv.org/html/2411.02272v4)

### Inferences
Moja synteza w tabeli:

| Metoda | Nowe instancje znanych reguł | Nowe kombinacje znanych prymitywów | Nowe prymitywy / formy kompozycji | Koszt |
|---|---|---|---|---|
| Augmentacje, RE-ARC | tak, mocno | słabo | nie | niski |
| Meta-cele (przewidywanie reguły) | tak | tak (PGM: około +15–25 pp) | nie (ekstrapolacja bez zmian) | niski |
| Meta-uczenie na wielu regułach (MLC) | tak | tak, bardzo mocno w obrębie metagramatyki | nie (length, nowe struktury: 100% błędu) | niski |
| Syntetyczne rodziny reguł (BARC, NVARC) | tak | tak | częściowo, ograniczone przez ziarna (nasycenie) | średni (generowanie przez LLM) |
| TTT per zadanie | tak | tak (×2–6 wobec braku TTT) | ograniczone (AGI-2: 24%) | ~0,02–0,20 USD/zadanie |
| Synteza programów / LLM sampling / ewolucja | tak | tak, najlepiej przy wielu pojęciach naraz | tak, o ile prymityw jest w DSL lub wiedzy LLM | 1–60 USD/zadanie; wykładniczy wzrost |
| Agenci z modelem świata w kodzie (AGI-3) | n/d | tak (deklaratywnie) | nieznane: tylko zbiór publiczny | nieznany, wysoki |

- Najbardziej uczciwe porównanie z ludźmi to ARC-AGI-2 i 3 na zbiorach prywatnych. Tam czysty Kaggle w 2025 roku osiągnął 24% (ludzie: każde zadanie rozwiązują co najmniej 2 osoby). Na AGI-3 w lipcu 2026 nie ma zweryfikowanych wyników prywatnych.
- Ostrzeżenie o przecieku: wszystkie liczby na publicznym zbiorze ewaluacyjnym ARC-AGI-1 (53%, 61,9%, 71,6%) oraz na publicznych grach AGI-3 mogą być zawyżone przez pretrening.

### Gaps
- Brak kontrolowanego eksperymentu, który mierzy osobno nowe reguły i nowe instancje na tym samym modelu ARC. ConceptARC daje tylko jakościowe obserwacje w BARC.
- Brak danych o rzeczywistym koszcie ludzkiego rozwiązania ARC-AGI-2 w USD do porównania z maszynami.
