# Architektury i założenia wbudowane w sieć (inductive biases) a uogólnianie abstrakcyjnego rozumowania na reguły i kombinacje reguł niewidziane w treningu (PGM, RAVEN/I-RAVEN, A-I-RAVEN, ARC)

Oznaczenia źródeł:
- [PEŁNY]: przeczytany pełny tekst albo pełna tabela z pracy (PDF przez pdftotext lub wersja HTML z arXiv);
- [ABS]: tylko abstrakt;
- [SNIPPET]: tylko fragment z wyszukiwarki;
- [PAM]: z pamięci modelu, w tej sesji niesprawdzone u źródła.

Stan wiedzy na 2026-12-10. Strona arcprize.org (analiza HRM) i ar5iv.arxiv.org były niedostępne z tej sesji, bo nie są na liście dozwolonych hostów sieci.

Punkt odniesienia, czyli porażka z pracy PGM (Barrett i in. 2018, arXiv 1807.04225). Liczby to dokładność na zbiorze testowym; zgadywanie daje 12.5%, bo jest 8 odpowiedzi do wyboru. WReN (β=0) uzyskał:

| Podział | Dokładność |
|---|---|
| Neutral | 62.6% |
| Interpolacja | 64.4% |
| Wstrzymane pary atrybutów (H.O. A.P.) | 27.2% |
| Wstrzymane pary trójek (H.O. T.P.) | 41.9% |
| Wstrzymane trójki (H.O. Triples) | 19.0% |
| Wstrzymany typ linii (H.O. line-type) | 14.4% |
| Wstrzymany kształt-kolor (H.O. shape-colour) | 12.5% |
| Ekstrapolacja | 17.2% |

Źródło: tabela 2 w przeglądzie Małkiński i Mańdziuk, [arXiv 2201.12382](https://arxiv.org/abs/2201.12382) [PEŁNY]. Te same liczby podaje tabela 4 w [Slot Abstractors, arXiv 2403.03458](https://arxiv.org/html/2403.03458) [PEŁNY].

## 1. Rodzina „wąskiego gardła relacyjnego” i modele obiektowe (ESBN, CoRelNet, Abstractor, LEN, MRNet, SCL, STSN, Slot Abstractor): ile dają na trudnych podziałach PGM?

### Takeaway
Na PGM żadna architektura z tej rodziny nie rozwiązuje trudnych podziałów: wstrzymanych trójek, wstrzymanego typu linii, wstrzymanego kształtu-koloru i ekstrapolacji. Najlepszy znany wynik ekstrapolacji to 39.3% (Slot Abstractor, 2024), przy 17.2% dla WReN i 12.5% przy zgadywaniu. Wstrzymany kształt-kolor praktycznie u wszystkich zostaje na poziomie losowym (12.5–16.9%). Duże zyski widać na podziale Neutral, a ten testuje tylko uczenie w obrębie tego samego rozkładu: MRNet ma tam 93.4%, MLRN 98.0%, STSN 98.2%. Same modele „czysto relacyjne” (ESBN, CoRelNet, Abstractor) w ogóle nie raportują wyników na PGM. Ich dowody uogólniania pochodzą z prostszych zadań z nowymi obiektami.

### Cited Findings

Tabela PGM z przeglądu (wynik testowy; „–” oznacza brak raportu). Źródło: [Małkiński i Mańdziuk, przegląd RPM, ACM Computing Surveys 2025, arXiv 2201.12382, tab. 2](https://arxiv.org/abs/2201.12382) [PEŁNY].

| Model | Neutral | Interp. | H.O.A.P. | H.O.T.P. | H.O.Triples | H.O.L-T | H.O.S-C | Extrap. |
|---|---|---|---|---|---|---|---|---|
| WReN β=0 | 62.6 | 64.4 | 27.2 | 41.9 | 19.0 | 14.4 | 12.5 | 17.2 |
| WReN β=10 (pomocnicze przewidywanie reguł) | 76.9 | 67.4 | 51.7 | 56.3 | 20.1 | 16.4 | 13.0 | 15.5 |
| MXGNet β=10 | 89.6 | 84.6 | 69.3 | 64.2 | 20.2 | 16.8 | 15.6 | 18.4 |
| SCL CE | 85.6 | 55.8 | 40.8 | 64.5 | 27.0 | 15.1 | 12.7 | 17.3 |
| SCL AUX-dense | 87.1 | 56.0 | 79.6 | 76.6 | 23.0 | 14.1 | 12.6 | 19.8 |
| SCL AUX-sparse | 87.1 | 54.1 | 63.6 | 64.0 | 30.8 | 17.0 | 12.7 | 17.5 |
| SCL MLCL | 71.1 | 70.9 | 66.0 | 71.7 | 22.1 | 16.1 | 12.8 | 21.9 |
| MRNet | 93.4 | 68.1 | 38.4 | 55.3 | 25.9 | 30.1 | 16.9 | 19.2 |
| MLRN | 98.0 | 57.8 | – | – | – | – | – | 14.9 |
| Rel-Base | 85.5 | – | – | – | – | – | – | 22.1 |
| ARNe β=10 | 88.2 | – | – | – | – | – | – | 17.8 |
| DCNet | 68.6 | 59.7 | – | – | – | – | – | 17.8 |
| LEN β=10 | 82.3 | – | – | – | – | – | – | – |
| T-LEN β=10 + TM | 88.9 | – | – | – | – | – | – | – |

Dalsze ustalenia z tego samego przeglądu [PEŁNY]:
- Średnia ze wszystkich 8 podziałów dla 9 modeli testowanych we wszystkich podziałach mieści się w przedziale od 32.4% (WReN β=0) do 47.3% (MXGNet β=10). SCL ma 39.8–46.1%, a MRNet 43.4%.
- Według autorów podziały dzielą się na trzy grupy:
  - Neutral: wynik na zbiorze walidacyjnym dobrze przewiduje wynik testowy.
  - Interpolacja, wstrzymane pary trójek i wstrzymane pary atrybutów: wyraźny spadek. Średnie testowe to 64.8%, 60.3% i 54.0%, a różnica między walidacją a testem wynosi od 16 do 24 punktów procentowych (pp).
  - Wstrzymane trójki, ekstrapolacja, wstrzymany typ linii i wstrzymany kształt-kolor: „generalisation performance practically diminishes”. Średnie testowe to 22.8%, 18.3%, 15.8% i 13.6%, przy walidacji 78–88%.
- Spośród 32 metod w tabeli tylko 9 (4 unikalne modele) przetestowano we wszystkich podziałach PGM. Autorzy piszą, że PGM „is not utilized in a way it was intended for”.
- MLRN ma prawie 100% na Neutral, ale „completely failing in the Extrapolation split” (14.9%).

Slot Abstractor (Mondal, Webb, Cohen; ICML 2024) łączy slot attention z relacyjną uwagą krzyżową w stylu Abstractora. Źródło: [arXiv 2403.03458, tab. 4](https://arxiv.org/html/2403.03458) [PEŁNY].

| Model | Neutral | Interp. | H.O.A.P. | H.O.T.P. | H.O.Triples | H.O.L-T | H.O.S-C | Extrap. |
|---|---|---|---|---|---|---|---|---|
| Slot Abstractor | 91.5 | 91.6 | 63.3 | 78.3 | 20.4 | 16.7 | 14.3 | **39.3** |
| STSN | 98.2 | 78.5 | – | – | – | – | – | 20.4 |
| ARII | 88.0 | 72.0 | 50.0 | 64.1 | 32.1 | 16.0 | 12.7 | 29.0 |
| PredRNet | 97.4 | 70.5 | 63.4 | 67.8 | 23.4 | 27.3 | 13.1 | 19.7 |

Pozostałe ustalenia z pracy o Slot Abstractorze [PEŁNY]:
- Slot attention trenowano wstępnie przez rekonstrukcję obrazu na zbiorze treningowym Neutral PGM, a potem zamrożono. To jest pretrening, który daje modelowi gotowy podział sceny na obiekty.
- Przy 20% danych treningowych STSN spada do 53.35% na Neutral, a Slot Abstractor do 71.25%. Wąskie gardło relacyjne pomaga więc w oszczędności danych.
- OCRA (Webb i in., 2023) nie dało się wytrenować na PGM, bo zabrakło pamięci.

Wyniki z prostszych zadań z nowymi obiektami: ART z wstrzymanymi kształtami oraz SVRT. Źródło: [arXiv 2403.03458, tab. 1–2](https://arxiv.org/html/2403.03458) [PEŁNY].

| Model | Same/Diff | RMTS | Distribution-of-3 | Identity rules |
|---|---|---|---|---|
| ResNet | 66.6 | 49.9 | 50.1 | 54.8 |
| OCRA | 88.0 | 85.3 | 86.4 | 92.8 |
| Slot Abstractor | 96.4 | 91.6 | 95.2 | 96.4 |

ESBN, CoRelNet i Abstractor według przeglądu „relational bottleneck” (Webb, Frankland i in., [arXiv 2309.06629 v5](https://arxiv.org/html/2309.06629v5)) [PEŁNY]:
- W zadaniu „identity rules” wstrzymano 95 ze 100 obiektów, a test zawierał tylko obiekty wstrzymane. Według przeglądu „only the ESBN generalizes well to new objects”. Przegląd nie podaje dokładnych liczb.
- ESBN uczy się wzorców relacyjnych już z 4 przykładów. Architektury z pamięcią, ale bez wąskiego gardła, potrzebują o rząd wielkości więcej danych.
- Autorzy przyznają, że ESBN i CoRelNet „are limited to relations along a single feature dimension only”, oba są „purely discriminative” oraz że „human reasoning is not purely relational”. Funkcja relacji jest zadana z góry jako iloczyn skalarny.

Pozostałe modele:
- Abstractor (Altabaa i in., ICLR 2024): „dramatic improvements… in sample efficiency” wobec Transformera w zadaniach relacyjnych seq2seq i matematycznych. Brak wyników na Raven/PGM. Źródło: [arXiv 2304.00195](https://arxiv.org/abs/2304.00195) [ABS].
- SCL (Wu i in. 2020): autorzy deklarują 26.4% względnej poprawy nad ówczesnym najlepszym wynikiem na PGM, 48.7% na Balanced-RAVEN oraz „greatly improves zero-shot generalization to previously unseen analogies”. Źródło: [arXiv 2007.04212](https://arxiv.org/abs/2007.04212) [ABS]. Liczby na trudnych podziałach (tabela wyżej) pokazują jednak, że na wstrzymanych trójkach, typie linii, kształcie-kolorze i ekstrapolacji SCL zostaje na 12.6–30.8%.
- ESBN na zadaniach z wstrzymanymi obiektami osiąga blisko 100%, podczas gdy LSTM, Transformer, NTM i Relation Network są blisko zgadywania [PAM; Webb, Sinha, Cohen, ICLR 2021, [arXiv 2012.14601](https://arxiv.org/abs/2012.14601)].

### Inferences
- Wąskie gardło relacyjne i podział sceny na obiekty pomagają, gdy nowe są obiekty lub wartości, a reguła pozostaje ta sama. Tak jest w ART, gdzie wstrzymane są kształty, i na podziale Interpolacja (Slot Abstractor: 91.6% wobec 64–85% u innych). Gdy nowa jest kombinacja reguła × atrybut albo wartości spoza zakresu, zysk jest mały: wstrzymane trójki ok. 20–32%, wstrzymany kształt-kolor poniżej 17%.
- Ekstrapolacja w PGM wymaga wartości atrybutów spoza przedziału treningowego. Jedyny duży skok z 17–29% do 39.3% dał Slot Abstractor, ale to nadal mniej niż połowa poprawnych odpowiedzi.
- Uczenie z pomocniczymi etykietami reguł (β>0, „meta-targets”) to ręcznie dana wiedza. Poprawia wstrzymane pary atrybutów (WReN: z 27.2% do 51.7%), ale nie poprawia wstrzymanych trójek ani ekstrapolacji.
- Wysoki wynik na Neutral nie przewiduje uogólniania. MLRN ma 98.0% na Neutral i 14.9% na ekstrapolacji. Kto raportuje tylko Neutral, nie mówi nic o nowych regułach.

### Gaps
- ESBN, CoRelNet i Abstractor nie mają opublikowanych wyników na PGM ani I-RAVEN, a przynajmniej nie znalazłem żadnych. Ich „uogólnianie” dotyczy nowych obiektów w zadaniach syntetycznych, nie nowych reguł.
- Dla STSN brak wyników na wstrzymanych parach i trójkach PGM. Dla LEN raportowany jest tylko Neutral.
- Nie ustaliłem dokładnych liczb ESBN z pracy źródłowej, bo przegląd podaje tylko opis jakościowy.

## 2. Podejście neuro-symboliczne (PrAE, NVSA, ALANS, Learn-VRF, ARLC i podobne): liczby na I-RAVEN i poza rozkładem oraz co jest wpisane ręcznie

### Takeaway
Modele z wektorową architekturą symboliczną (VSA), czyli NVSA, Learn-VRF i ARLC, mają 88–92.6% na I-RAVEN. Na wstrzymanych parach reguła–atrybut dochodzą do 78–100%, podczas gdy sieci czysto neuronowe mają tam 22–39%. Ta przewaga bierze się jednak w dużej mierze z tego, co dano im ręcznie:
- słowniki (codebooki) wszystkich atrybutów i ich wartości;
- zestaw 4 reguł RAVEN zaprogramowany w module rozumowania (NVSA) albo stały szablon reguły (Learn-VRF, ARLC);
- w ARLC także idealna percepcja z metadanych.

Test „nowej pary reguła–atrybut” sprawdza więc, czy model zastosuje znany, wpisany przepis do innego, znanego atrybutu. Nie sprawdza, czy model sam nauczy się nowej reguły. Na A-I-RAVEN (2024), gdzie reguły muszą przenieść się na wstrzymane atrybuty, neuro-symboliczne PrAE i ALANS nie wypadają lepiej od najlepszych sieci neuronowych.

### Cited Findings

NVSA (Hersche i in., Nature Machine Intelligence 2023). Źródło: [arXiv 2203.04571](https://arxiv.org/abs/2203.04571) [PEŁNY].
- RAVEN 87.7% i I-RAVEN 88.1% przy uczeniu end-to-end. Na I-RAVEN to o 4.2 pp więcej niż SCL i o 17.0 pp więcej niż PrAE (oba ponownie wytrenowane).
- Z etykietami atrybutów (supervised frontend) wynik rośnie do 98.5% na RAVEN i 99.0% na I-RAVEN.
- PrAE na I-RAVEN w ich replikacji: 71.1±2.1%.
- Moduł rozumowania NVSA jest 244 razy szybszy od nieograniczonego PrAE (63.2 min wobec ok. 4.3 h na 2000 testów, przy prawdziwych atrybutach na wejściu), z dokładnością 96.89% wobec 97.50%.
- Ręcznie dane elementy:
  - losowo wygenerowane, zamrożone słowniki dla typu (5), rozmiaru (6), koloru (10) i pozycji (22), co daje słownik m = 6600 kombinacji obiektu;
  - rozpoznawanie reguł jako zakodowane operacje VSA dla stałej (constant), postępu (progression), arytmetyki (arithmetic) i rozkładu trzech wartości (distribute-three);
  - każdy atrybut traktowany jest jako dyskretny i ciągły, a „it is up to the rule to use the proper representation”.
- PGM: średnio 68.3%, czyli „highly competitive” z MRNet. Wymagało to rozbicia percepcji na 4 osobne ResNet-18, po jednym na parę atrybutów, bo pojedyncza sieć uczyła się zwykle tylko jednego atrybutu, a reszta zostawała na poziomie losowym. Autorzy zaznaczają, że PGM daje aktywne reguły jako meta-etykiety. Wyników NVSA na trudnych podziałach PGM nie podano.
- Wstrzymane pary reguła–atrybut. I-RAVEN, układ L-R, zbiory odfiltrowane: 2622–3437 przykładów treningowych.
  - NVSA: 77.8–100%. Spadki dotyczą reguł ciągłych: postęp 81.7–81.8%, arytmetyka 77.8–80.9%.
  - LEN: 22.0–29.4%; CoPINet: 25.1–38.8% (liczby z pracy Wu i in.).
- Uogólnianie samej percepcji (frontendu) na nowe kombinacje wartości atrybutów: przy wiązaniu mnożącym (multiplicative binding) „cannot generalize”, a w wariancie mnożąco-dodającym (multiplicative-additive) do 72%.

ARLC (Camposampiero, Hersche, … Rahimi; NeSy 2024), następca Learn-VRF. Źródło: [arXiv 2406.19121](https://arxiv.org/html/2406.19121) [PEŁNY].
- Średnia na I-RAVEN:

| Model | I-RAVEN |
|---|---|
| ARLC: reguły zaprogramowane, potem douczane | 92.6% |
| ARLC zaprogramowany | 92.4% |
| ARLC uczony od zera | 92.4±1.5% |
| NVSA | 88.1% |
| MLP | 87.1% |
| GPT-3 | 86.5% |
| SCL | 84.3% |
| Learn-VRF (replikacja) | 79.5% |
| PrAE | 71.1% |

- Liczba parametrów: ARLC 480, Learn-VRF 20 tys., SCL 961 tys., GPT-3 175 mld.
- Poza rozkładem, czyli na niewidzianych parach reguła–atrybut w układzie Center, ARLC i Learn-VRF mają 98.6–100%.
- Ręcznie dane elementy:
  - percepcja: „the panel's attribute labels are provided directly by the I-RAVEN metadata”, czyli idealna percepcja;
  - stały szablon reguły jako formuła wiązania i odwiązania (binding/unbinding) na ważonych kombinacjach paneli (12 członów);
  - w wariancie zaprogramowanym wagi ustawione ręcznie na 4 reguły RAVEN.
- Ograniczenia według autorów: części reguł „are currently impossible to learn for the model”, a reguły pozycji i liczby „cannot be easily captured by the model”.

A-I-RAVEN (Małkiński i Mańdziuk 2024). Źródło: [arXiv 2406.11061](https://arxiv.org/html/2406.11061) [PEŁNY].
- Zbiór ma 10 podziałów. W każdym atrybut (lub para atrybutów) w treningu występuje tylko z regułą stałą, a w teście z innymi regułami. W trzech podziałach rozszerzonych trening używa postępu, arytmetyki albo rozkładu trzech wartości zamiast reguły stałej.
- Wynik testowy w %, średnia z 3 ziaren:

| Model | I-RAVEN | Pos | Color | Size | Type | C+S | C+T | S+T | C-Prog | C-Arith | C-D3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SCL | 83.4 | 76.7 | 65.1 | 65.6 | 49.5 | 40.8 | 32.0 | 33.5 | 75.6 | 60.0 | 63.9 |
| DRNet | 90.9 | 77.5 | 70.0 | 54.3 | 44.3 | 38.3 | 29.5 | 31.6 | 72.8 | 66.7 | 63.2 |
| RelBase | 89.6 | 76.6 | 67.4 | 51.1 | 44.1 | 36.6 | 29.7 | 31.1 | 73.0 | 66.2 | 65.7 |
| PredRNet | 88.8 | 73.7 | 59.4 | 47.5 | 40.2 | 31.0 | 28.0 | 27.9 | 62.3 | 56.9 | 48.5 |
| MRNet | 86.7 | 62.6 | 33.6 | 20.6 | 19.4 | 18.7 | 20.0 | 28.2 | 34.4 | 35.7 | 18.6 |
| STSN | 59.0 | 36.1 | 39.3 | 38.4 | 39.1 | 27.3 | 21.9 | 12.3 | 39.9 | 25.7 | 20.7 |
| PrAE (neuro-symboliczny) | 19.5 | 68.2 | 47.9 | 41.3 | 37.0 | 30.0 | 26.7 | 25.6 | 62.3 | 43.0 | 55.1 |
| ALANS (neuro-symboliczny) | 27.0 | 16.0 | 15.2 | 23.3 | 19.0 | 15.1 | 17.7 | 15.7 | 24.8 | 18.3 | 22.4 |
| WReN | 18.4 | 17.3 | 16.9 | 12.4 | 15.1 | 13.5 | 13.8 | 14.1 | 18.0 | 17.1 | 17.7 |

- Najtrudniejszy jest podział A/ColorType: „the best result is only 32.0%”. Wstrzymany typ kształtu daje największą różnicę między walidacją a testem.
- Wnioski autorów: „generalization regimes of A-I-RAVEN pose a bigger challenge than the base dataset” oraz „even the best-performing models are far from solving all test matrices”.

Sprzeczność dotycząca PrAE:
- A-I-RAVEN podaje dla PrAE na I-RAVEN 19.5% (własny bieg autorów).
- NVSA i ARLC podają 71.1% ([arXiv 2203.04571](https://arxiv.org/abs/2203.04571) [PEŁNY], [arXiv 2406.19121](https://arxiv.org/html/2406.19121) [PEŁNY]).
- Prawdopodobnie różnią się ustawienia treningu: ARLC zaznacza „trained only on 2x2”. Liczbę 19.5% trzeba traktować ostrożnie.

PrAE (Zhang i in., CVPR 2021, [arXiv 2103.14230](https://arxiv.org/abs/2103.14230)):
- Percepcja daje rozkłady prawdopodobieństwa atrybutów, a rozumowanie jest probabilistycznym abdukcyjnym wnioskowaniem po ręcznie zapisanych regułach RAVEN [PAM].
- Według tabel NVSA przeszukiwanie w PrAE jest ograniczone dla szybkości. Wersja nieograniczona potrzebuje ponad 53 GB pamięci [PEŁNY, z arXiv 2203.04571].

### Inferences
- „Wysoki wynik poza rozkładem” w pracach VSA (NVSA: 78–100%, ARLC i Learn-VRF: ok. 99–100%) to w dużej mierze skutek tego, że reguły i atrybuty są w modelu zapisane z góry albo dany jest ich szablon. To nie jest oszustwo w sensie przecieku testu, ale trzeba to uczciwie nazwać: model wybiera spośród ręcznie zaprojektowanych operacji. Gdyby w teście pojawiła się reguła spoza tego zestawu, na przykład nowa operacja, NVSA nie miałby jej czym wyrazić. ARLC sam przyznaje, że reguł pozycji i liczby nie umie się nauczyć.
- ARLC działa na idealnych etykietach atrybutów, więc wynik 92.6% nie dotyczy rozumowania z obrazu. Nie da się go uczciwie porównać z SCL czy DRNet, które biorą piksele.
- Na A-I-RAVEN neuro-symboliczny PrAE ma względnie mały spadek przy przejściu na wstrzymane atrybuty: A/Position 68.2%, kolor z postępem 62.3%. Mimo to nie przewyższa SCL, DRNet ani RelBase. ALANS jest tam prawie na poziomie losowym. Sam „symbolizm” bez dobrej percepcji nic nie daje.
- Wśród sieci bez ręcznych reguł najlepiej przenosi reguły na nowe atrybuty SCL, który przetwarza każdy atrybut i regułę osobnymi, współdzielonymi modułami („scattering”). To pasuje do zasady „oddziel co od relacji”.

### Gaps
- Nie znalazłem wyników NVSA, Learn-VRF ani ARLC na A-I-RAVEN ani na trudnych podziałach PGM.
- Nie znalazłem pracy z lat 2025–2026, w której model VSA uczy się zupełnie nowej reguły, czyli takiej, której nie było w szablonie. Wiem o I-RAVEN-X (Camposampiero i in. 2025, rozszerzenie zakresu wartości i niepewność percepcji) tylko z pamięci [PAM] i nie zweryfikowałem liczb.
- ALANS, czyli wersja PrAE z uczonymi operatorami algebraicznymi: znam tylko wynik z A-I-RAVEN, oryginalnych liczb nie sprawdziłem.

## 3. Małe modele rekurencyjne i działające tylko w czasie testu (TRM, HRM, CompressARC): czy uogólniają na nowe reguły, czy tylko interpolują?

### Takeaway
TRM (7 mln parametrów) ma 44.6% na ARC-AGI-1 i 7.8% na ARC-AGI-2. HRM (27 mln) ma 40.3% i 5.0%. CompressARC (76 tys. parametrów, bez żadnego pretreningu) ma ok. 20% na ARC-AGI-1 i 4% na ARC-AGI-2. Żaden z nich nie jest „zero-shot” na nowej regule w tym sensie co PGM:
- TRM i HRM dostają dla każdej zagadki osobny wyuczony wektor (embedding) i 1000 augmentacji, a na teście głosują nad augmentacjami;
- CompressARC uczy się od zera na jednej zagadce w czasie testu.

Ich „uogólnianie” to w praktyce szybkie dopasowanie do przykładów pokazowych danej zagadki, czyli trening w czasie testu albo minimalizacja długości opisu. Nie jest to przeniesienie wyuczonej reguły z treningu.

### Cited Findings
- TRM, liczby z tabeli 5. Wariant z uwagą: 7 mln parametrów, ARC-AGI-1 44.6%, ARC-AGI-2 7.8% (2 próby, publiczne zbiory ewaluacyjne). Dla porównania: HRM (27 mln) 40.3% i 5.0%; „direct pred” (27 mln) 21.0% i 0.0%; Gemini 2.5 Pro 37.0% i 4.9%; Grok-4-thinking 66.7% i 16.0%. Źródło: [arXiv 2510.04871](https://arxiv.org/html/2510.04871) [PEŁNY].
- TRM, sposób uczenia, z tej samej pracy [PEŁNY]:
  - „ARC-AGI uses 1000 data augmentations (color permutation, dihedral-group, and translations transformations) per data example”;
  - „each puzzle… at each data-augmentation is given a specific embedding”;
  - na teście wybierana jest najczęstsza odpowiedź z 1000 augmentacji;
  - dodatkowo dołączono 160 zadań ConceptARC.
- Główne źródło zysku według autorów TRM: „deep supervision seems to be the primary driver”. Głęboki nadzór podnosi wynik z 19% do 39%, a rekurencja z 35.7% do 39.0%. Autorzy dodają, że „we suspect it has to do with overfitting, but we have no theory”. Źródło: [arXiv 2510.04871](https://arxiv.org/html/2510.04871) [PEŁNY].
- TRM na zagadkach: Sudoku-Extreme 87.4% (wariant MLP) i 74.7% (wariant z uwagą), Maze-Hard 85.3%. HRM: 55.0% i 74.5%. Źródło: [arXiv 2510.04871](https://arxiv.org/html/2510.04871) [PEŁNY].
- CompressARC (Liao i Gu, CMU, grudzień 2025): 76 tys. parametrów, bez pretreningu, rozwiązuje 20% zagadek ewaluacyjnych przez minimalizację długości opisu w czasie inferencji. Nie trenuje na zbiorze treningowym ARC, a mimo to rozwiązuje 34.75% zagadek treningowych. Źródło: [arXiv 2512.06104](https://arxiv.org/abs/2512.06104) [SNIPPET/ABS].
- Raport techniczny ARC Prize 2025 [PEŁNY]:
  - CompressARC: „20-34% on ARC-AGI-1 and 4% on ARC-AGI-2”, „All material task-specific training occurs at test time”;
  - „Test-time training is responsible for the top scores in both ARC Prize 2024 (the ARChitects) and 2025 (NVARC)”;
  - autorzy twierdzą, że zjawisko przeuczenia na wiedzy „is now occurring with ARC-AGI-1 and ARC-AGI-2”, ale odnoszą to do dużych modeli językowych, nie do TRM ani HRM.

  Źródło: [ARC Prize 2025 Technical Report, arXiv 2601.10904](https://arxiv.org/html/2601.10904).
- HRM według analizy ARC Prize (sierpień 2025) [PAM, bo arcprize.org było niedostępne z tej sesji]:
  - zweryfikowane wyniki na zbiorze półprywatnym to ok. 32% na ARC-AGI-1 i ok. 2% na ARC-AGI-2;
  - hierarchiczna architektura dawała niewiele w porównaniu z Transformerem podobnej wielkości, a główny zysk szedł z zewnętrznej pętli poprawek (outer refinement loop) i augmentacji;
  - HRM trenuje na przykładach pokazowych zadań ewaluacyjnych (identyfikator zagadki ma osobny wektor), więc działa transdukcyjnie i nie da się go użyć wprost na zupełnie nowym zadaniu bez ponownego treningu.

  [Blog ARC Prize, analiza HRM](https://arcprize.org/blog/hrm-analysis), niezweryfikowane w tej sesji.

### Inferences
- TRM, HRM i CompressARC to głównie dowód, że mały model plus intensywne dopasowanie do kilku przykładów pokazowych (augmentacje, wektor per zagadka, kompresja) wystarcza na 20–45% ARC-AGI-1. Nie pokazują one, że wyuczona architektura przenosi reguły na nowe zadania bez dalszego uczenia. Na ARC-AGI-2, gdzie reguły są bardziej złożone i kompozycyjne, wszystkie spadają do 4–8%.
- Z punktu widzenia „nowych reguł” CompressARC jest czystszy: nie widział żadnego zadania treningowego, więc nie może interpolować między zadaniami. Jego założenia wbudowane w sieć to ekwiwariancja (na permutacje kolorów, obroty i odbicia) oraz zasada krótkiego opisu, a nie wiedza z danych.
- Augmentacje dihedralne i permutacje kolorów w TRM to ręcznie wpisana symetria, odpowiednik ekwiwariancji. Przy obecnych danych nie da się oddzielić, ile zysku daje rekurencja, a ile te symetrie i głosowanie. Autorzy TRM sami sugerują przeuczenie jako możliwe wyjaśnienie niektórych efektów.

### Gaps
- Nie zweryfikowałem w tej sesji analizy HRM od ARC Prize ani dokładnych zweryfikowanych wyników TRM na zbiorze półprywatnym, bo arcprize.org było zablokowane.
- Brak eksperymentu, w którym TRM lub HRM testuje się na zadaniach ARC bez wcześniejszego treningu na ich przykładach pokazowych, czyli czysty zero-shot. Nie znalazłem takiego wyniku.
- Nie znalazłem prac sprawdzających TRM, HRM lub CompressARC na PGM czy I-RAVEN z wstrzymanymi regułami.

## 4. Która zasada architektoniczna wydaje się najważniejsza i ile kosztuje?

### Takeaway
Najwięcej realnego przeniesienia na nowe kombinacje dają dwie rzeczy:
1. Rozdzielenie „co” (atrybuty i obiekty) od „relacji/reguły” z modułami współdzielonymi między atrybutami. Przykłady to SCL, Slot Abstractor i VSA.
2. Gotowe symbole i reguły (NVSA, ARLC), ale tylko w obrębie zestawu reguł wpisanego ręcznie.

Na naprawdę nowe wartości (ekstrapolacja) i nowe trójki reguł żadna zasada nie wystarcza. Najlepsze znane wyniki to 39.3% na ekstrapolacji PGM i 32.0% na A/ColorType w A-I-RAVEN.

Koszty są takie:
- ręczne słowniki atrybutów i reguł (VSA);
- idealna percepcja (ARLC);
- pretrening slotów na danych z tego samego zbioru (Slot Abstractor);
- pomocnicze etykiety reguł (β, meta-targets);
- 1000 augmentacji i wektor per zagadka (TRM).

### Cited Findings
- Rozdzielenie atrybutów i reguł (SCL) daje najlepsze wyniki wśród sieci bez ręcznych reguł na A-I-RAVEN: Size 65.6%, Type 49.5%, C+T 32.0%, C-Prog 75.6%. Źródło: [arXiv 2406.11061](https://arxiv.org/html/2406.11061) [PEŁNY].
- Sloty i wąskie gardło relacyjne (Slot Abstractor) dają najlepszy wynik na Interpolacji PGM (91.6%) i na ekstrapolacji (39.3%). Na wstrzymanych trójkach (20.4%) i kształcie-kolorze (14.3%) nie pomagają. Źródło: [arXiv 2403.03458](https://arxiv.org/html/2403.03458) [PEŁNY].
- Symbole VSA z ręcznymi regułami dają 78–100% na wstrzymanych parach reguła–atrybut (NVSA, układ L-R), ale wymagają ręcznych słowników i zestawu 4 reguł. ARLC dodatkowo wymaga etykiet atrybutów z metadanych. Źródła: [arXiv 2203.04571](https://arxiv.org/abs/2203.04571) [PEŁNY], [arXiv 2406.19121](https://arxiv.org/html/2406.19121) [PEŁNY].
- Pomocnicze etykiety reguł w PGM (β=10) podnoszą wstrzymane pary atrybutów z 27.2% do 51.7%, ale wstrzymane trójki zmieniają się tylko z 19.0% na 20.1%, a ekstrapolacja spada z 17.2% do 15.5%. Źródło: [arXiv 2201.12382, tab. 2](https://arxiv.org/abs/2201.12382) [PEŁNY].
- Wąskie gardło relacyjne poprawia oszczędność danych: Slot Abstractor ma 71.25% przy 20% danych PGM, a STSN 53.35%. ESBN uczy się z 4 przykładów. Źródła: [arXiv 2403.03458](https://arxiv.org/html/2403.03458) [PEŁNY], [arXiv 2309.06629](https://arxiv.org/html/2309.06629v5) [PEŁNY].
- Ekwiwariancja i symetrie wpisane przez augmentacje (obroty, odbicia, permutacje kolorów) są standardem w ARC-owych małych modelach (TRM: 1000 augmentacji na przykład). Źródło: [arXiv 2510.04871](https://arxiv.org/html/2510.04871) [PEŁNY].

### Inferences
- Kolejność według siły dowodów na przeniesienie na nowe kombinacje (nie na Neutral):
  1. Jawne symbole z regułami dane ręcznie. Działa, ale tylko gdy test mieści się w zaprojektowanym zestawie reguł.
  2. Rozdzielenie atrybut/reguła ze współdzielonymi modułami (SCL). Jest najlepsze bez wiedzy wpisanej ręcznie, ale na parach atrybutów spada do 30–40%.
  3. Sloty z relacyjną uwagą. Pomagają na nowe obiekty i na interpolację, częściowo na ekstrapolację.
  4. Ekwiwariancja i augmentacje. Pomagają w ARC, ale ich wpływu nie da się oddzielić od treningu w czasie testu.
- Wspólny wzór: zyski pojawiają się tam, gdzie test wymaga ponownego złożenia znanych składników (znana reguła z innym znanym atrybutem albo nowy obiekt w znanej relacji). Gdy test wymaga nowego składnika, czyli nowej wartości poza zakresem albo nowej reguły, wszystkie podejścia wracają w okolice 15–40%.
- Dla projektu: jeśli celem jest uogólnianie na naprawdę nowe reguły, lepiej mierzyć na A-I-RAVEN lub trudnych podziałach PGM niż na Neutral czy I-RAVEN. Przy każdym podejściu trzeba też jawnie wypisać, co jest dane ręcznie: atrybuty, reguły, etykiety, augmentacje.

### Gaps
- Nie ma jednego badania porównującego te zasady w kontrolowany sposób na tym samym trudnym podziale. Wyniki pochodzą z różnych prac, różnych ziaren i różnych ilości danych.
- Nie znalazłem prac z lat 2025–2026, które pobiłyby 39.3% na ekstrapolacji PGM albo 32% na A/ColorType. Mogą istnieć, ale nie trafiłem na nie w ograniczonym budżecie wyszukiwania.
- Brak danych o koszcie obliczeniowym w porównywalnej formie, poza informacją z NVSA, że jest 244 razy szybszy od PrAE.
