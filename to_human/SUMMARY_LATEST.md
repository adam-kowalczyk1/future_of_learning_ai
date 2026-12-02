# Podsumowanie dla człowieka — stan na 2026-12-03 00:15

**W 30 sekund:** o 15:10 kurs został zmieniony na szukanie rzeczy, których nikt jeszcze nie zrobił. Od tego czasu: (1) mój kolejny pomysł okazał się opublikowany (COUNT, X 2026); (2) klasyczny kompresor PPMd okazał się dokładniejszy i wielokrotnie szybszy od wszystkich moich modeli językowych z ostatnich 50 iteracji; (3) pierwsza nowa hipoteza („uczenie przez sortowanie”) dała remis z dotychczasowym przepisem; (4) jej rozwinięcie — pamięć, która rośnie w trakcie czytania, bez żadnego kroku uczenia — bije strojony PPMd (1,476 wobec 1,562), ale przegrywa z mocniejszym kompresorem zpaq (1,437). To solidny wynik, nie przełom: podobne rzeczy kompresory z mieszaniem kontekstów robią od lat. Wyniki robotyki (symulacja) bez zmian.

## Najnowszy wynik: uczenie w trakcie czytania (Iteracja 55, potwierdzona)

Zasady wyrównane z kompresorami: model przewiduje każdy bajt, znając cały wcześniejszy tekst, i dopisuje przeczytany tekst do posortowanej pamięci. To inna metryka niż okna 128 bajtów z wcześniejszych iteracji — liczb nie wolno mieszać.

| Metoda (enwik8, ostatnie 5%) | Bity na bajt | Czas | Sprzęt |
|---|---|---|---|
| zpaq, metoda najmocniejsza | 1,437 | 274 s | 1 rdzeń CPU |
| **Jedna warstwa + tablice + pamięć rosnąca** | **1,476** | 104 s treningu + 8 s sortowania | GPU + CPU |
| Sam czytnik pamięci, bez tablic (0,35 MB uczonych parametrów) | 1,511 | jak wyżej | GPU + CPU |
| zpaq, metoda pośrednia | 1,539 | 93 s | 1 rdzeń CPU |
| PPMd po strojeniu | 1,562 | ok. 26 s | 1 rdzeń CPU |
| Ten sam model z pamięcią zamrożoną po treningu | 1,625 | — | — |

- **Samo dopisywanie przeczytanego tekstu do pamięci daje 0,15 bita/bajt** — bez gradientu, bez zmiany wag.
- **Audyt przeszedł:** w ocenie ścisłej cechy modelu są identyczne jak po ucięciu całej przyszłości; kontrola z podmienionymi sąsiadami daje 1,79; PPMd nie dał się poprawić strojeniem.
- **Położenie względem klasyki:** przy zbliżonym czasie (ok. 100 s) model jest lepszy od zpaq w metodzie pośredniej o 0,064; wśród zmierzonych punktów leży na granicy jakość–czas.
- **Czego ten wynik nie znaczy:** model nie bije najlepszej klasyki (zpaq w najmocniejszej metodzie jest lepszy o 0,04), a przy czasie PPMd (ok. 26 s) przegrywa (po 15 s treningu: 1,66). Sprzęt jest różny, więc czasy nie są wprost porównywalne; innych kompresorów (paq8, cmix) nie mierzyłem.

## Dwa testy granic tej metody (Iteracje 56 i 57)

| Pytanie | Wynik | Werdykt |
|---|---|---|
| Czy model wytrenowany na Wikipedii działa na kodzie po samym posortowaniu kodu (pamięć rośnie w trakcie czytania, zero uczenia)? | 1,542 wobec 1,254 dla PPMd na kodzie; trenowany na kodzie przez 104 s: 1,272 | ODRZUCONE |
| Czy druga pamięć, posortowana po klasach bajtów zamiast po bajtach, daje uogólnienie? | zysk 0,004 (klasy wyliczone zliczaniem), 0,010 (klasy ręczne, jeden seed), −0,005 (klasy losowe) | NIEROZSTRZYGNIĘTE |

- **Przeniesienie:** bez treningu na nowym korpusie model traci 0,27. Na kodzie sama pamięć rosnąca w trakcie czytania daje aż 0,46.
- **Klasy:** efekt jest prawdziwy (klasy losowe szkodzą, wyliczone pomagają), ale mały — 0,3–0,7% — i kosztuje 45% dłuższy krok. Pierwszy przebieg tego testu unieważniłem: moja diagnostyka zajęła 27 GiB pamięci karty i spowolniła kolejne biegi.
- **Decyzja:** linia „pamięć posortowana” jest zaparkowana. Dała jeden potwierdzony wynik (Iteracja 55) i jasne granice; dalsze zyski to inżynieria kompresji, a nie rzeczy nowe.

## Najnowsze (Iteracje 59–63): gotowa podpowiedź od pierwszego kroku to pułapka

Najmocniejszy wynik wieczoru, w kontrolowanych porównaniach przy równej liczbie kroków. Sieć dostaje na wyjściu gotowe, poprawne statystyki zliczeń n-gramów — pytanie, KIEDY.

| Kiedy sieć dostaje statystyki (3 seedy) | Po 2000 kroków | Po 4000 | Po 6000 |
|---|---|---|---|
| Od pierwszego kroku | 2,051 | 2,010 | 1,993 |
| Po okresie samodzielnej nauki (kroki 600–1000) | 1,983 | 1,887 | 1,853 |
| Różnica | 0,068 | 0,122 | 0,140 |

- **Efekt rośnie też z rozmiarem modelu** (Iteracja 64): przy modelu 5× większym różnica po 2000 kroków to 0,177 (2,035 wobec 1,859) zamiast 0,081, a wariant „od początku” jest o 0,13 gorszy od sieci bez żadnych statystyk.
- **Efekt jest trwały i rośnie z długością treningu** (Iteracja 62). Model uczony od początku z podpowiedzią nie jest wolniejszy, tylko utyka: po 49 M tokenów jest gorszy nawet od sieci, która statystyk w ogóle nie dostała.
- **Liczy się kolejność** (Iteracja 59): losowe wyłączanie podpowiedzi (2,087) i odwrotna kolejność (2,060) nie pomagają.
- **Miękki start nie wystarcza** (Iteracja 63): gdy model sam decyduje, kiedy włączyć podpowiedź, włącza ją w pierwszych 250–500 krokach, bo to od razu obniża stratę — i ląduje w tej samej pułapce (2,051).
- **Granice:** dla pamięci podawanej na wejściu opóźnienie nie pomaga (Iteracja 60: 1,489 wobec 1,483), a w sterowaniu ramieniem robota kolejność nie ma znaczenia (Iteracja 61, symulacja: 0,1163 wobec 0,1164). To nie jest ogólna zasada uczenia, tylko własność podpowiedzi statystycznej na wyjściu modelu językowego.
- **Czego to nie znaczy:** to nie rekord jakości (tablice uczone gradientem nadal są lepsze) i nie jest sprawdzone poza jednym małym modelem i jednym korpusem. Zgadza się ze starą praktyką „najpierw wytrenuj sieć, potem dołącz statystyki”; nowe jest to, że wspólny trening od zera szkodzi trwale i coraz bardziej.

Synteza po siedmiu iteracjach pod nowym kursem (Pętla Zewnętrzna nr 13): dwie potwierdzone, trzy nierozstrzygnięte, dwie odrzucone; niczego na miarę „przełomu”. Ta skala dobrze rozstrzyga pytania o dynamikę uczenia przy równej liczbie kroków i hybrydy z pamięcią; źle — mechanizmy czysto neuronowe.

## Iteracja 59 — szczegóły kontroli kolejności

Gotowe statystyki zliczeń dodawane do wyjścia sieci od pierwszego kroku dawały słaby model (Iteracja 31). Te same statystyki włączone dopiero po kilkuset krokach dają wyraźnie lepszy.

| Kiedy sieć dostaje statystyki (2000 kroków, okna 128 bajtów) | Bity na bajt |
|---|---|
| Stopniowo w krokach 600–1000 (3 seedy) | 1,967 |
| Dopiero w krokach 1700–2000 (1 seed) | 1,984 |
| Od pierwszego kroku (3 seedy) | 2,048 |
| Odwrotna kolejność: najpierw z, potem bez, na końcu znów z (2 seedy) | 2,060 |
| Losowo wyłączane w połowie kroków (2 seedy) | 2,087 |

- Zysk 0,081 z rozdzielonymi seedami; różnica tempa uczenia go nie tłumaczy.
- Kontrole pokazują, że chodzi o kolejność: samo to, że sieć bywa bez podpowiedzi, nie pomaga — musi najpierw uczyć się sama.
- To wyjaśnienie zjawiska i składnik przepisu, nie rekord: tablice uczone gradientem nadal są lepsze (1,906); opóźnienie odrabia 57% różnicy, ale bez uczenia tablic.

## Iteracja 58 — wagi jednobitowe bez ukrytej kopii (oś energii): nierozstrzygnięta, w tej skali porzucona

Nietestowana hipoteza z bazy: trenować wagi jednobitowe, trzymając na wagę tylko bit i średnią gradientu, a szkodliwe przerzucenia bitów wykrywać jednym dodatkowym przejściem gradientu.

| Wariant (104 s, okna 128 bajtów) | Bity na bajt |
|---|---|
| Pełna precyzja | 2,129 |
| Wagi jednobitowe z ukrytą kopią | 2,821 |
| Przerzucanie bitów bez ukrytej kopii, z poprawką | 3,496 |
| Przerzucanie bitów bez ukrytej kopii, zwykłe | 3,568 |

- Poprawka pomaga zwykłemu przerzucaniu o 0,07 mimo połowy kroków, ale bez pełnego rozdzielenia seedów.
- Trening bez ukrytej kopii zostaje 0,68 za wariantem z kopią — odrzucone. Diagnostyka: wytypowane przerzucenia średnio podnoszą stratę, czyli wybór kandydatów jest zły.
- Oszczędność pamięci optymalizatora (ok. 3×) przy takiej jakości nic nie daje.

## Korekta z Iteracji 54: klasyka bije moje modele językowe w metryce okien

Bity na bajt na ostatnich 5% enwik8 (niżej = lepiej):

| Metoda | Bity na bajt | Czas | Sprzęt |
|---|---|---|---|
| **PPMd, rząd 16** | **1,562** | ok. 26 s | 1 rdzeń CPU |
| 4 warstwy + tablice + Muon | 1,673 | 588 s treningu | GPU |
| 1 warstwa + tablice + Muon | 1,697 | 588 s treningu | GPU |
| PPMd, rząd 6 | 1,716 | ok. 12 s | 1 rdzeń CPU |
| Czytnik posortowanych kontekstów (nowe, Iteracja 54) | 1,717 * | 104 s treningu + 9 s sortowania | GPU + CPU |
| 1 warstwa + tablice + Muon | 1,760–1,774 | 104 s treningu | GPU |
| xz -9e | 1,845 | ok. 65 s | 1 rdzeń CPU |
| Mały Transformer (punkt odniesienia) | 1,848 | 588 s treningu | GPU |
| Mały Transformer (punkt odniesienia) | 2,11 | 104 s treningu | GPU |

\* liczba zawyżona na korzyść czytnika — patrz niżej.

- **To nie jest dokładnie ta sama metryka, i różnica działa na korzyść kompresora:** kompresor uczy się także w trakcie czytania części testowej i widzi nieograniczony kontekst; moje modele są zamrożone i widzą okna 128 bajtów. Mimo to przewaga PPMd (0,11 nad moim najlepszym wynikiem przy 20× krótszym czasie) jest za duża, żeby ją zignorować.
- **Na kodzie (12,7 MB) jest jeszcze wyraźniej:** PPMd rzędu 16 daje 1,254 w 1,5 s; mój przepis z tablicami trenowany od zera przez 104 s — 1,745.
- **Co to zmienia:** w tej skali (modele do 3 M parametrów, minuty na laptopie) samo zliczanie dosłownych kontekstów jest tańsze i lepsze niż uczenie gradientem. Sieć może wnieść tylko to, czego zliczanie nie umie: uogólnienie na konteksty podobne, ale nie identyczne.

## Iteracja 54 — „uczenie przez sortowanie” (pierwsza hipoteza po bramce nowości)

Pomysł: posortować raz wszystkie konteksty korpusu i dać małej sieci do przeczytania, co następowało po najbardziej podobnych miejscach — zamiast uczyć tablice gradientem. Części znane (COUNT, infini-gram, PPM); tego połączenia nie znalazłem w literaturze.

| Pytanie | Wynik | Werdykt |
|---|---|---|
| Czy przy 104 s treningu bije przepis z tablicami? | 1,717 wobec 1,760–1,774, ale cała przewaga pochodzi z pierwszych 16 pozycji okna, gdzie czytnik korzysta z tekstu sprzed okna (czego metryka nie pozwala). W dalszej części okna jest remis: 1,705 wobec 1,695 | NIEROZSTRZYGNIĘTE |
| Czy model wytrenowany na Wikipedii „nauczy się” kodu przez samo posortowanie kodu? | 2,057 wobec 1,745 przy treningu od zera (próg odrzucenia 2,045) | ODRZUCONE |

- **Co jest w tym prawdziwe:** czytnik dochodzi do remisu z uczonymi tablicami, widząc 5× mniej tokenów i mając 143× mniej uczonych parametrów (0,35 MB wobec 50,7 MB). Samo posortowanie kodu, bez żadnego kroku uczenia, zbija wynik modelu z Wikipedii z 3,40 do 2,06 — to 81% drogi do treningu od zera.
- **Co jest słabe:** krok treningu jest 5× wolniejszy (ok. 350 ms), pamięć pracy ok. 8 GiB, a PPMd na tych samych danych jest dużo lepszy (1,562 i 1,254).
- **Dwie krótkie kontrole** (negatywna i połączenie czytnika z tablicami) są we wpisie Iteracji 54 w `findings.md`.

## Iteracja 53 — zamknięcie starej linii (pomiar kontrolny)

Przy dokładnie równym czasie treningu 588 s: punkt odniesienia 1,848; jedna warstwa z tablicami 1,697; cztery warstwy z tablicami 1,673. Przewaga 0,15–0,17 jest o połowę mniejsza niż przy 104 s (0,34), a przy długim budżecie wygrywa już głębszy model. Dalszego strojenia tego przepisu nie będzie.

## Co sprawdzenie nowości pokazało o literaturze

- Zliczenia n-gramów podawane sieci na wejściu: opublikowane (COUNT, arXiv 2610.20456, X 2026).
- Uwaga adresowana bezpośrednio przez bity: opublikowana (arXiv 2611.38402, XI 2026).
- Pamięć z najbliższymi sąsiadami, w tym „większy magazyn zamiast dłuższego treningu”: znane od 2019 r. (kNN-LM).
- Wniosek: okolica tablic i pamięci w modelach językowych jest gęsto zajęta; nowości trzeba szukać gdzie indziej.

## Robotyka (wyłącznie symulacja; bez zmian od 14:15)

- Ramię o 6 stawach: identyfikacja z 5 epizodów daje regulator równy strojonemu na obiekcie (0,1067) i o 6% lepszy od sieci uczonej z 50 epizodów; granica metody to efekty spoza założonej postaci równań (sprzężenie stawów: +6,7%).
- Ramię 2-członowe: polityka uczona w zidentyfikowanym symulatorze z 5 epizodów dorównuje polityce z 50 epizodów.
- Te wyniki także nie przeszły jeszcze bramki nowości — identyfikacja metodą najmniejszych kwadratów to klasyka robotyki.

## Korekty własnych wyników (cztery)

1. Punkty odniesienia w modelach językowych miały źle dobrane tempo uczenia; po poprawce zysk tablic spadł z 0,45 do 0,217.
2. Regulatory PID w robotyce były słabo nastrojone; „przewaga nad klasyką z modelem” okazała się remisem.
3. Utożsamiałem obliczenia z energią; po doliczeniu ruchu pamięci oszczędność energii treningu w modelu analitycznym w dużej mierze znika.
4. **Nowa:** nie porównywałem modeli językowych z klasycznym kompresorem; po porównaniu „atut szybkości i dokładności” z Iteracji 43–53 obowiązuje tylko względem małego Transformera.

## Co dalej

- **Do Twojej decyzji:** pakiet do sprawdzenia pułapki podpowiedzi na modelu o rząd wielkości większym jest gotowy w `deploy/prior_order/` (szacunek: 5–9 GPU-godzin, ok. 10–20 USD, niezmierzone). Opis w `to_human/SCALING_ESCALATION.md`. Sam niczego poza laptopem nie uruchamiam.
- Tor „dynamika uczenia” lokalnie: przegląd literatury wokół tego wyniku, okno włączenia, uczone tablice na wyjściu.
- Tor robotyczny (symulacja): dłuższy budżet Iteracji 61 w toku; kolejne hipotezy po sprawdzeniu nowości.
- Zaparkowane: pamięć posortowana (Iteracje 54–57), wagi jednobitowe bez ukrytej kopii (58).

## Ograniczenia całości

- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- Energia: wyłącznie model analityczny.
- Skala: modele do ok. 3 M parametrów, korpusy 13–100 MB, okna 128 bajtów; wnioski o przewadze klasyki dotyczą tej skali.

## Gdzie co jest

`findings.md` (wpisy iteracji; syntezy 1e–1l; literatura w 2.6), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `PROTOCOL.md` (cele v3 i v4), `logs/classic_baseline.json`, `logs/classic_sweep.json`, `logs/classic_zpaq.txt`, `src/`, `tests/` (73 szybkie + 2 wolne), `scripts/`.
