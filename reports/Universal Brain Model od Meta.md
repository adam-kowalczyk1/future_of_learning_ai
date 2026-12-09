# Universal Brain Model od Meta: jeden model na pięć rodzajów nagrań mózgu, przewagi małe, sterowanie ramieniem z EEG wciąż nie

*Raport z przeglądu wielu źródeł z niezależną weryfikacją twierdzeń (każde twierdzenie sprawdzane przez 3 weryfikatorów; 25 sprawdzonych, 22 potwierdzone, 3 odrzucone). Stan na 9 grudnia 2026 — dzień publikacji modelu. Pytanie dotyczyło posta Jeana-Rémiego Kinga (Meta FAIR) ze zrzutu ekranu użytkownika.*

## Najważniejsze

Universal Brain Model (UBM) to model opublikowany 9 grudnia 2026 przez zespół Brain & AI w Meta FAIR. Ostatnim autorem jest Jean-Rémi King. To wariant maskowanego autoenkodera: jeden wspólny enkoder transformerowy i osobne warstwy wejściowe dla EEG, MEG, iEEG, fMRI i fNIRS, z sygnałami umieszczonymi we wspólnej przestrzeni MNI. Model wstępnie wytrenowano na 113,1 tys. godzin publicznych nagrań. Cel treningu łączy rekonstrukcję zamaskowanych fragmentów (samonadzór) z przewidywaniem cech bodźców z modeli Llama-3.2-3B, w2v-BERT 2.0 i DINOv2-L. Model z wyników ma 308M parametrów enkodera, a jego trening kosztował tylko ok. 590 GPU-godzin.

Twierdzenie o „pierwszym miejscu na każdym urządzeniu NeuralBench” zgadza się z pracą. NeuralBench jest jednak benchmarkiem tego samego zespołu. Przewagi bywają niewielkie (EEG 46,9 wobec 44,2), UBM jest w pierwszej trójce tylko w 73% par zadanie–urządzenie, a autorzy sami piszą, że małe zbiory testowe nie pozwalają na wiarygodny ranking. Niezależnej oceny jeszcze nie ma.

Publicznie dostępne są tylko cztery mniejsze wersje (do 85M), na licencji CC BY-NC 4.0, trenowane krócej i na podzbiorze danych. Nie jest to więc model, którego dotyczą wyniki.

Dekodowanie po dostrojeniu działa, ale skromnie. Rozpoznanie oglądanego obrazu spośród 100 osiąga z EEG 6,6% top-1 (przypadek: 1%). Jedyny pokaz ciągłego dekodowania ruchu (siła chwytu, r = 0,65) korzysta z inwazyjnego ECoG, a nie z EEG ze skóry głowy. Dla ramienia SO-101 z konsumenckim EEG to wniosek syntezy, a nie twierdzenie źródeł: realne jest najwyżej zgrubne sterowanie kilkoma dyskretnymi komendami po własnej kalibracji, a płynne sterowanie to dziś przesada. Żadne twierdzenie o porównaniu z wszczepianymi BCI (Neuralink, BrainGate) ani o konkursie „Robotics' First Exam” nie przeszło weryfikacji, więc tych części nie da się rzetelnie opisać.

## Ustalenia

### 1. Czym jest model

Czym jest model: UBM to wariant maskowanego autoenkodera z jednym wspólnym enkoderem transformerowym dla pięciu typów nagrań (EEG, MEG, iEEG, fMRI, fNIRS). Każde urządzenie ma własny tokenizator. Wszystkie tokeny trafiają do wspólnej ramy przestrzeni (pozycje MNI) i czasu (sekundy). Dzięki temu jeden model obsługuje różne urządzenia, układy elektrod i osoby badane.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0, 3-0, 2-1 (połączone duplikaty).*

Podział na fragmenty kanał × czas:
- EEG, MEG, iEEG: 0,5 s jednego kanału w oknach 8 s; tokenizator konwolucyjny.
- fMRI, fNIRS: 2 s parceli Glassera lub pary źródło–detektor w oknach 16 s; projekcja liniowa.

Co dostaje każdy token:
- osadzenie czasu;
- cechy Fouriera pozycji 3D w przestrzeni MNI (pozycje sensorów EEG, MEG i fNIRS mapowane przez szablon fsaverage, nie przez anatomię danej osoby);
- wyuczone osadzenie urządzenia.
Liczba kanałów jest dowolna.

Trening:
- maskowane jest 75% fragmentów każdego urządzenia;
- enkoder (z 4 tokenami rejestrowymi) czyta pozostałe 25%;
- osobny 4-warstwowy dekoder przewiduje zamaskowane fragmenty: jako kody rezydualnego kwantyzatora wektorowego (4 poziomy × 512 kodów, 2048 dla iEEG; entropia krzyżowa) albo regresją MSE (fMRI i bodźce).

Wejście według README:
- EEG 200 Hz, pasmo 0,1–75 Hz;
- MEG 200 Hz;
- iEEG 500 Hz;
- fMRI 1 Hz na 91 tys. grayordinat;
- fNIRS 5 Hz.

Drobna niespójność:
- README podaje dla EEG i fNIRS układ MNI305, dla iEEG układ głowy, a dla fMRI brak pozycji.
- Praca mówi o jednej przestrzeni MNI i cytuje szablon z rodziny MNI152.
- Chodzi o format wejścia, nie o osobne układy odniesienia.

Źródła to własna praca, repozytorium i strona PyPI Meta. To opis architektury, nie twierdzenie o wydajności.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf), [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain), [https://pypi.org/project/universal-brain/0.1.0/](https://pypi.org/project/universal-brain/0.1.0/)

### 2. Dane, cel treningu i obliczenia

Dane, cel treningu i obliczenia: pretrening objął 113,1 tys. godzin publicznych nagrań z 526 badań i ok. 38,1 tys. osób. Cel łączy samonadzorowaną rekonstrukcję zamaskowanych sygnałów z przewidywaniem cech bodźców (tekst, mowa, obrazy, wideo). Duży model kosztował ok. 590 GPU-godzin.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0 (cztery twierdzenia połączone).*

Godziny według urządzeń:
- iEEG 61,1 tys.;
- EEG 42,3 tys.;
- fMRI 6,5 tys.;
- MEG 1,6 tys.;
- fNIRS 1,5 tys.

Liczba osób:
- 38,1 tys. liczone osobno w każdym badaniu, więc część osób może być policzona wielokrotnie;
- abstrakt podaje „ponad 35 000 osób”.

Cele bodźcowe:
- 5120 cech: Llama-3.2-3B (3072), w2v-BERT 2.0 (1024), DINOv2-large (1024);
- próbkowanie 20 Hz; strumień bodźca jest zawsze w pełni maskowany i regresowany;
- bodźce były obecne tylko w ok. 3% godzin (ok. 25% losowanych okien po ważeniu badań);
- etykiety behawioralne i kliniczne nie są celem pretreningu.

Obliczenia dla dużego modelu:
- 396 tys. kroków po 1024 okna, bf16;
- 73 h na 8 kartach H100.

Skalowanie:
- strata walidacyjna maleje zgodnie z prawem potęgowym względem obliczeń (R² od 0,95 dla EEG do 0,996 dla fMRI), bez oznak nasycenia przy 308M;
- dopasowanie pochodzi z biegów skalujących (5 rozmiarów po 90 tys. kroków), a nie z biegu 396 tys. kroków;
- korelacja straty z wynikiem na zadaniach: ρ = −1 dla EEG, MEG i fMRI oraz −0,9 dla iEEG i fNIRS.

Wszystkie liczby to deklaracje autorów, bez niezależnego audytu.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf), [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain), [https://pypi.org/project/universal-brain/0.1.0/](https://pypi.org/project/universal-brain/0.1.0/), [https://pypi.org/project/universal-brain/](https://pypi.org/project/universal-brain/)

### 3. Wydanie

Wydanie: kod UBM i NeuralBench jest na licencji MIT, a wagi na CC BY-NC 4.0 (wyłącznie użytek niekomercyjny). Opublikowano tylko cztery mniejsze rozmiary (do 85M parametrów enkodera), trenowane krócej i na podzbiorze danych. Model 308M, który stoi za wynikami, jest oznaczony jako „coming soon”.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0 (pięć twierdzeń połączonych).*

Rozmiary enkodera (w nawiasie łącznie z warstwami wejściowymi):

| Wersja | Enkoder | Łącznie | Warstwy × szerokość |
|---|---|---|---|
| xtiny | 1,6M | 46M | 6 × 128 |
| tiny | 5,3M | 50M | 12 × 192 |
| small | 21M | 66M | 12 × 384 |
| base | 85M | 130M | 12 × 768 |
| large (niewydany) | 308M | 354M | 24 × 1024 |

Warstwa wejściowa fMRI ma 44M parametrów przy każdym rozmiarze, stąd duże sumy dla małych modeli.

Dostępność:
- wagi facebook/universal-brain-{xtiny,tiny,small,base} v0.1 są na Hugging Face bez bramki i bez logowania (API zwraca 200; dla -large zwraca 401);
- karta modelu w pracy mówi, że wytrenowano je przepisem 90 tys. kroków na badaniach dopuszczonych do publikacji, „więc nie są to biegi z tej pracy”;
- publiczne wagi mogą więc nie odtworzyć wyników z nagłówków.

Instalacja: `pip install universal-brain` (Python ≥ 3.12). Wersje 0.1.0 i 0.1.1 trafiły na PyPI 9 grudnia 2026. Strony projektu linkują demo aidemos.atmeta.com/universal-brain.

Licencja NC nie przeszkadza w projekcie hobbystycznym, ale wyklucza użycie komercyjne.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf), [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain), [https://pypi.org/project/universal-brain/0.1.0/](https://pypi.org/project/universal-brain/0.1.0/), [https://pypi.org/project/universal-brain/](https://pypi.org/project/universal-brain/), [https://huggingface.co/facebook/universal-brain-base](https://huggingface.co/facebook/universal-brain-base)

### 4. NeuralBench i wyniki UBM (twierdzenie firmy)

NeuralBench i wyniki UBM (twierdzenie firmy): rozszerzona wersja benchmarku obejmuje 74 zadania (poznawcze, fizjologiczne, kliniczne), 132 pary zadanie–urządzenie, 99 publicznych zbiorów danych (15,2 tys. osób) i 60 modeli bazowych. UBM large ma najwyższy wynik ogólny na każdym z pięciu urządzeń. Przewagi są jednak w większości małe, a w pierwszej trójce jest tylko w 73% par.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0 (trzy twierdzenia połączone).*

Skala wyników: 0 = model Dummy, 100 = wynik idealny.

| Urządzenie | UBM | Drugi model |
|---|---|---|
| EEG | 46,9 | NeuroRVQ 44,2 |
| MEG | 38,5 | REVE 36,7 |
| iEEG | 43,5 | PopT 32,3 |
| fMRI | 52,9 | CortexMAE-F 50,5 |
| fNIRS | 36,1 | GeoNIRS 30,3 |

Wyraźna przewaga jest tylko na iEEG i fNIRS. Nawet najlepszy wynik leży mniej więcej w połowie drogi między Dummy a ideałem albo niżej.

Gdzie UBM jest pierwszy:
- 52 z 86 par w kategoriach widzenie, słuch i język, ruch, funkcje wykonawcze (60%);
- 7 z 18 par „stanów”;
- tylko 6 z 28 par cech i zadań klinicznych (21%, mediana miejsca 4).

W kategorii klinicznej zajmuje miejsca od 3. do 9. na wszystkich urządzeniach poza fNIRS. Przed nim są m.in. NeuroRVQ (EEG), cechy ręczne (MEG), BrainBERT (iEEG) i BNT (fMRI).

Inne uwagi:
- nie każdy z 60 modeli testowano na każdym urządzeniu;
- wykres w README NeuralBench nie podpisuje, który model ma najlepszy wynik; przypisanie go UBM pochodzi z pracy;
- strona PyPI 0.1.1 skróciła opis do „pierwszy na każdym urządzeniu” (to skrót, nie wycofanie).

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf), [https://pypi.org/project/universal-brain/0.1.0/](https://pypi.org/project/universal-brain/0.1.0/), [https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo](https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo)

### 5. NeuralBench nie jest niezależnym benchmarkiem. Zbudował go i utrzymuje ten sam zespół Brain & AI w Meta FAIR. Na dzień 9 grudnia 2026 nie ma niezależnej oceny UBM ani opublikowanej krytyki.

NeuralBench nie jest niezależnym benchmarkiem. Zbudował go i utrzymuje ten sam zespół Brain & AI w Meta FAIR. Na dzień 9 grudnia 2026 nie ma niezależnej oceny UBM ani opublikowanej krytyki.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0 (trzy twierdzenia połączone).*

Biała księga NeuralBench (arXiv 2605.08495, v1 z 8 maja 2026):
- 14 autorów, 13 z afiliacją Meta FAIR; ostatni autor to Jean-Rémi King;
- korespondencja na adresy @meta.com;
- kod w repozytorium facebookresearch/neuroai.

Pierwsza wersja dotyczyła głównie EEG (NeuralBench-EEG v1.0). Razem z UBM wydano rozszerzenie na pięć urządzeń, m.in. NeuralBench-EEG v2.0.

Powiązania z UBM:
- README NeuralBench prosi o cytowanie raportu UBM jako „raportu technicznego tego wydania”;
- obie prace mają tych samych pierwszych trzech autorów (Banville, d'Ascoli, Dahan).

Zalety: NeuralBench jest otwarty (MIT), ocenia także modele zewnętrzne (np. REVE) jednym protokołem i niczego nie pretrenuje. Ranking pozostaje jednak samooceną.

Wyszukiwania weryfikatorów nie znalazły niezależnej oceny UBM ani NeuralBench v2. To oczekiwane, bo wydanie pochodzi z dnia tego raportu.

Źródła: [https://arxiv.org/abs/2605.08495](https://arxiv.org/abs/2605.08495), [https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo](https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo), [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain)

### 6. Sami autorzy wskazują poważne ograniczenia ewaluacji. Małe zbiory testowe uniemożliwiają wiarygodny ranking, część danych pretreningowych pokrywa się z benchmarkiem, a niektóre zadania mają skróty, które nie wymagają danych mózgowych.

Sami autorzy wskazują poważne ograniczenia ewaluacji. Małe zbiory testowe uniemożliwiają wiarygodny ranking, część danych pretreningowych pokrywa się z benchmarkiem, a niektóre zadania mają skróty, które nie wymagają danych mózgowych.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0.*

Słowa autorów:
- modele często wypadają blisko poziomu przypadku;
- „małe zbiory testowe uniemożliwiają wiarygodny ranking”;
- potrzebne są ślepe, prywatne zbiory testowe.

Nakładanie danych pretreningowych z benchmarkiem:
- 95 ze 132 par jest całkowicie wyłączonych z pretreningu;
- w pozostałych 37 wstrzymano tylko nagrania testowe i walidacyjne;
- najbardziej dotyczy to MEG (17 z 24 zadań); dla porównania EEG 15/35, iEEG 1/27, fMRI 3/26, fNIRS 1/20.

Skróty niewymagające danych mózgowych:
- kolejność klas w nagraniach kilku zbiorów EEG z wyobrażeniem ruchu (motor imagery); to istotne dla sterowania ramieniem;
- ośrodek badawczy w klinicznych zadaniach fMRI;
- długość i częstość słów w zadaniach słownych.

Pozostałe uwagi:
- na MEG wspólny moduł odczytu zaniża wyniki części konkurentów (MEG-XL 24% wobec 70%, MEG-GPT 37% wobec 50–80%, zależnie od odczytu);
- modele bazowe autorzy trenowali sami.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf)

### 7. Co model dekoduje dziś

Co model dekoduje dziś: po dostrojeniu na konkretnych zbiorach UBM rozpoznaje oglądane obrazy, odczytuje pisany tekst i siłę chwytu lepiej niż wybrane modele bazowe, ale w liczbach bezwzględnych skromnie. Jedyne pokazy ciągłego dekodowania ruchu dotyczą nagrań inwazyjnych (ECoG/iEEG), nie EEG ze skóry głowy.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0.*

Rozpoznanie oglądanego obrazu (przewidywanie osadzenia DINOv2, wybór spośród 100 obrazów, przypadek 1%, zbiory NOD):

| Urządzenie | UBM top-1 | Najlepszy konkurent |
|---|---|---|
| EEG | 6,6% | NeuroRVQ 5,2% |
| MEG | 5,4% | Brain-OF 3,7% |
| fMRI | 15,9% | CortexMAE-F 13,8% |

Pisanie na klawiaturze z MEG:
- mediana trafności znaków 0,71 wobec 0,63 dla Brain2Qwerty v1;
- Brain2Qwerty to wcześniejszy model tego samego zespołu;
- wynik lepszy u każdego z 23 uczestników testowych.

Siła chwytu lewej lub prawej ręki z ECoG (inwazyjnie):
- korelacja Pearsona r = 0,65 wobec 0,39 dla regresji grzbietowej na mocach pasm (16 pacjentów);
- to słaby punkt odniesienia;
- test na późniejszych fragmentach nagrań tych samych pacjentów.

Wykrywanie napadów padaczkowych:
- 75% wobec 60% dla SeizureTransformer przy 1 fałszywym alarmie na godzinę (p = 0,03);
- na pacjentach spoza treningu różnice są nieistotne (p = 0,08 i 0,27).

NeuralBench-iEEG zawiera też regresję pozycji kursora i aktywności mięśni ramienia, ale to również dane inwazyjne. Nadzór cechami bodźców poprawił kategorię „ruch” tylko na 1 z 5 urządzeń.

To wyniki własne Meta, bez replikacji.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf)

### 8. Niezależny kontekst

Niezależny kontekst: dotychczasowe badania pokazują, że modele fundamentowe EEG wygrywają z małymi modelami zadaniowymi tylko marginalnie. Pierwsze miejsce w rankingu nie oznacza więc samo w sobie dużej przewagi praktycznej.

*Pewność: wysoka; głosowanie weryfikatorów: 3-0 (trzy twierdzenia połączone).*

Niezależne badanie z ICML 2025 (Lee i in., Imperial College London i inni, arXiv 2507.01196). Po dostrojeniu modele fundamentowe LaBraM i NeuroGPT poprawiają średnią trafność tylko o 0,9–1,2 pkt proc. względem klasycznych sieci:

| Model | Średnia trafność | Parametry |
|---|---|---|
| EEGNet | 0,731 | 2394 |
| EEG-Inception | 0,733 | 22 366 |
| LaBraM | 0,742 | 5,85M |
| NeuroGPT (pełny) | 0,736 | 78,5M |
| NeuroGPT (enkoder) | 0,745 | 718 tys. |

- Protokół: 10-krotna walidacja krzyżowa z rozłącznymi osobami, 5 zadań, w tym ruchowe High Gamma.
- Z zamrożonym modelem bazowym (bez dostrajania) modele fundamentowe przegrywały o 8–10%.
- Ograniczenia: tylko 2 modele i 5 zadań; autorzy są też związani ze startupem BCI Cogitat.

Biała księga NeuralBench-EEG v1 (Meta, maj 2026) sama pisze, że obecne modele fundamentowe wygrywają z modelami zadaniowymi „tylko marginalnie”. Przykład: CTNet (150 tys. parametrów) konkuruje z REVE (69,2M).

EEG-Bench i Brain4FMs (informacje drugorzędne, przytoczone przez weryfikatorów) wskazują w tym samym kierunku.

Te wyniki dotyczą modeli sprzed UBM. Nie dowodzą, że UBM nie wnosi więcej, ale ustawiają realistyczne oczekiwania; zgadza się z tym mała przewaga UBM na EEG (46,9 wobec 44,2).

Źródła: [https://arxiv.org/abs/2507.01196](https://arxiv.org/abs/2507.01196), [https://arxiv.org/abs/2605.08495](https://arxiv.org/abs/2605.08495), [https://arxiv.org/abs/2512.08959](https://arxiv.org/abs/2512.08959), [https://arxiv.org/abs/2602.11558](https://arxiv.org/abs/2602.11558)

### 9. Znaczenie dla projektu z ramieniem SO-101 i konsumenckim EEG (wniosek syntezy, nie twierdzenie źródeł)

Znaczenie dla projektu z ramieniem SO-101 i konsumenckim EEG (wniosek syntezy, nie twierdzenie źródeł): UBM nie daje dziś dowodu, że EEG pozwala płynnie i ciągle sterować ramieniem. Realne jest co najwyżej zgrubne, dyskretne sterowanie kilkoma komendami, po własnej kalibracji i dostrojeniu.

*Pewność: niska; głosowanie weryfikatorów: brak głosowania (wniosek syntezy oparty na twierdzeniach [2], [3], [4], [13], [20], [21]).*

Za:
- publiczne wagi (do 85M) są darmowe do użytku niekomercyjnego i instalują się przez pip;
- model przyjmuje EEG o dowolnej liczbie kanałów, jeśli poda się sygnał 200 Hz i pozycje 3D elektrod w MNI;
- technicznie można więc podać sygnał z zestawu konsumenckiego i dostroić małą głowicę klasyfikacyjną.

Przeciw:
1. Jedyne ciągłe dekodowanie ruchu w pracy pochodzi z inwazyjnego ECoG (r = 0,65 dla siły chwytu). Dla EEG ze skóry głowy nie pokazano dekodowania trajektorii.
2. Zadania EEG z wyobrażeniem ruchu mają w benchmarku znane skróty (kolejność klas), które zawyżają ich wyniki.
3. Najlepszy wynik na EEG to 46,9/100, a niezależne testy dają modelom fundamentowym ok. 1 pkt proc. przewagi nad EEGNet.
4. Pretrening objął badawcze systemy EEG, nie konsumenckie zestawy z suchymi elektrodami. Dopasowania do takiego sprzętu nie testowano.
5. Opublikowane wagi to nie model, którego dotyczą wyniki.

Praktyczna ścieżka (wiedza ogólna, niezweryfikowana w tym przebiegu):
- klasyfikator 2–4 stanów, np. wyobrażenie ruchu lewej/prawej ręki, SSVEP, mrugnięcia lub zaciśnięcie szczęki;
- każdy stan uruchamia wcześniej zaprogramowany ruch lub chwyt SO-101;
- precyzyjną część ruchu wykonuje autonomia robota.

Źródła: [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf), [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain), [https://arxiv.org/abs/2507.01196](https://arxiv.org/abs/2507.01196)

## Zastrzeżenia

1. **Stan wiedzy.** UBM, NeuralBench v2, pakiet PyPI i wagi ukazały się 9 grudnia 2026, czyli w dniu tego raportu. Wszystkie liczby o UBM (dane, obliczenia, wyniki, dekodowanie) to deklaracje Meta z własnej pracy, repozytorium i stron pakietu. Nie ma niezależnej replikacji ani recenzji. Wyszukiwarki prawie nic jeszcze nie indeksowały, a dwie strony z omówieniami (runtimewire.com, agihunt.info) były zablokowane dla weryfikatora. Samego dema na aidemos.atmeta.com nie badano; wiadomo tylko, że linkują do niego oficjalne strony.

2. **Benchmark tego samego zespołu.** NeuralBench pochodzi od tych samych autorów co UBM, a modele bazowe trenowali oni sami. Wyniki to znormalizowane punkty (0 = Dummy, 100 = ideał), a nie trafności. Autorzy sami przyznają, że małe zbiory testowe nie pozwalają na wiarygodny ranking.

3. **Brak danych o wszczepianych BCI.** Żadne twierdzenie porównujące nieinwazyjne dekodowanie z wszczepianymi BCI (Neuralink, BrainGate) nie przeszło weryfikacji. Raport nie podaje więc liczb o stopniach swobody, szybkości, dokładności ani czasie kalibracji. Z wiedzy ogólnej (niezweryfikowanej tutaj) wiadomo, że wszczepione macierze elektrod pozwalały na ciągłe sterowanie ramieniem w wielu stopniach swobody. Takich wyników nie należy porównywać z EEG bez źródeł.

4. **Brak danych o konkursie.** Żadne twierdzenie o „Robotics' First Exam” (organizator, zasady, zadania, nagrody, zgłoszenia) nie przeszło weryfikacji. Kwot ani liczby drużyn z pytania nie należy traktować jako potwierdzonych.

5. **Charakter wniosku o SO-101.** To wniosek syntezy, a nie wynik badań. Model nie był testowany z konsumenckimi zestawami EEG (mało kanałów, suche elektrody).

6. **Drobne niespójności w źródłach.**
- Układ współrzędnych: README podaje MNI305, praca cytuje szablon z rodziny MNI152.
- Liczba osób: 38,1 tys. liczone osobno w każdym badaniu wobec „ponad 35 tys.” w abstrakcie.
- Strona PyPI 0.1.1 usunęła zdanie o 73%; to skrót, nie wycofanie.

7. **Odrzucone twierdzenia.** Odrzucono m.in. tezę, że materiały nie podają marginesów przewagi (praca je podaje), oraz opis zakresu NeuralBench v1 jako aktualnego.

8. **Ograniczenia niezależnego badania.** Praca z ICML 2025 testowała tylko 2 modele na 5 zadaniach, a jej autorzy są powiązani ze startupem BCI. Dotyczy modeli sprzed UBM.

## Otwarte pytania

- Czy niezależne zespoły odtworzą wyniki UBM na ślepych, prywatnych zbiorach testowych? Kiedy i na jakiej licencji zostanie opublikowany model large (308M), na którym oparto wyniki?
- Jak UBM radzi sobie z konsumenckim EEG (np. 4–16 kanałów, suche elektrody)? Czy z EEG ze skóry głowy da się dekodować ciągłe ruchy ręki lub ramienia lepiej niż klasycznymi metodami (EEGNet, CSP), z jaką trafnością i po ilu minutach kalibracji?
- Jak wypada ilościowe porównanie nieinwazyjnego dekodowania z wszczepianymi BCI (BrainGate, Neuralink) w sterowaniu ramieniem robota: liczba stopni swobody, przepływność, dokładność, czas kalibracji? W tym przebiegu żadne dane na ten temat nie przeszły weryfikacji.
- Kto organizuje konkurs „Robotics' First Exam”, jakie ma zasady, zadania, nagrody (podawane ponad 1 mln USD w obliczeniach i sprzęcie, 100 drużyn) i jak się zgłosić? W tym przebiegu żadne twierdzenie o nim nie przeszło weryfikacji.

## Twierdzenia odrzucone przez weryfikatorów

- (1-2) Meta claims the model ranks first on every device of NeuralBench, which has 74 tasks and 60 models. The ranking uses the mean of each model's score relative to the best model on each task, not absolute accuracy. The README gives no numeric scores or margins, and NeuralBench is also a Meta (facebookresearch/neuroai) benchmark. — [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain)
- (0-3) The first release, NeuralBench-EEG v1.0, covers EEG only: 36 EEG decoding tasks, 14 deep learning architectures and 94 datasets. MEG and fMRI are only 'preliminary extensions', with two MEG tasks and one fMRI task. iEEG and fNIRS are not part of the benchmark. The paper notes that a separate benchmark, FALCON, exists for invasive recordings. — [https://arxiv.org/abs/2605.08495](https://arxiv.org/abs/2605.08495)
- (1-2) The package claims first place on every device of NeuralBench, which it describes as 74 tasks and 60 models. The page gives no per-device numbers or margins, and NeuralBench is distributed as a Meta-adjacent pip package ('pip install neuralbench', e.g. 'neuralbench eeg lite'). This is a self-reported claim, not an independent evaluation. — [https://pypi.org/project/universal-brain/](https://pypi.org/project/universal-brain/)

## Źródła

- [https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf](https://github.com/facebookresearch/universal-brain/blob/main/paper/universal_brain_model.pdf) — jakość: primary; wątek: Primary: what the Universal Brain Model is
- [https://github.com/facebookresearch/universal-brain](https://github.com/facebookresearch/universal-brain) — jakość: primary; wątek: Primary: what the Universal Brain Model is
- [https://pypi.org/project/universal-brain/0.1.0/](https://pypi.org/project/universal-brain/0.1.0/) — jakość: primary; wątek: Primary: what the Universal Brain Model is
- [https://runtimewire.com/article/meta-fair-releases-universal-brain-model-but-not-the-weights-it-evaluated](https://runtimewire.com/article/meta-fair-releases-universal-brain-model-but-not-the-weights-it-evaluated) — jakość: unreliable; wątek: Primary: what the Universal Brain Model is
- [https://arxiv.org/abs/2605.08495](https://arxiv.org/abs/2605.08495) — jakość: primary; wątek: Primary: what the Universal Brain Model is
- [https://agihunt.info/e/1a25a8b6073b0628ce1b814627d](https://agihunt.info/e/1a25a8b6073b0628ce1b814627d) — jakość: unreliable; wątek: Primary: what the Universal Brain Model is
- [https://pypi.org/project/universal-brain/](https://pypi.org/project/universal-brain/) — jakość: primary; wątek: Benchmark: NeuralBench and independent scrutiny
- [https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo](https://github.com/facebookresearch/neuroai/tree/main/neuralbench-repo) — jakość: primary; wątek: Benchmark: NeuralBench and independent scrutiny
- [https://arxiv.org/abs/2507.01196](https://arxiv.org/abs/2507.01196) — jakość: primary; wątek: Benchmark: NeuralBench and independent scrutiny
- [https://arxiv.org/abs/2502.17480](https://arxiv.org/abs/2502.17480) — jakość: primary; wątek: Decoding limits: non-invasive vs intracortical BCI for robot arms
- [https://pmc.ncbi.nlm.nih.gov/articles/PMC12209421/](https://pmc.ncbi.nlm.nih.gov/articles/PMC12209421/) — jakość: primary; wątek: Decoding limits: non-invasive vs intracortical BCI for robot arms
- [https://engineering.cmu.edu/news-events/news/2019/06/20-he-sci-robotics.html](https://engineering.cmu.edu/news-events/news/2019/06/20-he-sci-robotics.html) — jakość: unreliable; wątek: Decoding limits: non-invasive vs intracortical BCI for robot arms
- [https://www.upmc.com/media/news/pitt-team-publishes-new-findings-on-mind-controlled-robot](https://www.upmc.com/media/news/pitt-team-publishes-new-findings-on-mind-controlled-robot) — jakość: unreliable; wątek: Decoding limits: non-invasive vs intracortical BCI for robot arms
- [https://makezine.com/article/technology/arduino/control-a-robot-arm-with-your-brain/](https://makezine.com/article/technology/arduino/control-a-robot-arm-with-your-brain/) — jakość: unreliable; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://www.mdpi.com/2079-9292/14/24/4974/xml](https://www.mdpi.com/2079-9292/14/24/4974/xml) — jakość: unreliable; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://arxiv.org/html/2509.20656v1](https://arxiv.org/html/2509.20656v1) — jakość: primary; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://arxiv.org/html/2605.28563](https://arxiv.org/html/2605.28563) — jakość: primary; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7714925/](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7714925/) — jakość: primary; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://arxiv.org/pdf/2606.16413](https://arxiv.org/pdf/2606.16413) — jakość: primary; wątek: Practitioner: consumer EEG headset driving an SO-101 arm
- [https://roboticsfirstexam.com/](https://roboticsfirstexam.com/) — jakość: unreliable; wątek: News: Robotics' First Exam competition
- [https://agihunt.info/en/e/1a2577e84f73065cdb3515842c2](https://agihunt.info/en/e/1a2577e84f73065cdb3515842c2) — jakość: unreliable; wątek: News: Robotics' First Exam competition
- [https://aicrier.com/post/ogtytqjbrh08m64bdiig](https://aicrier.com/post/ogtytqjbrh08m64bdiig) — jakość: unreliable; wątek: News: Robotics' First Exam competition

*Statystyka przebiegu: 22 pobranych źródeł, 65 wyciągniętych twierdzeń, 25 sprawdzonych, 22 potwierdzonych, 3 odrzuconych.*
