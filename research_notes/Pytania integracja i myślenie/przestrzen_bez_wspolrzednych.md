# Przestrzeń bez współrzędnych: jak mózg i maszyny zapisują „gdzie”, i co to daje dla uczenia i przenoszenia (wątek B6, stan na 2026-12-05)

Status: ZAKOŃCZONE w tej rundzie (2026-12-05). Tylko literatura; nic nie uruchamiano, żadnych eksperymentów ani kodu projektu.
Notatka do kandydata **T30** (sposób zapisu przestrzeni decyduje o przenoszeniu), z odniesieniami do T27 (czy uczący się system sam wytworzy taki zapis), T28/T29 (mało prób, przenoszenie na podobne zadania). Projekt dotyczy **ogólnych zasad uczenia maszynowego**, nie uczenia robota pisania (pisanie odręczne to osobny projekt właściciela). Zgodnie z korektą właściciela (2026-12-05) proponowane testy opieram na tanich, ogólnych środowiskach: małe symulowane światy, nawigacja w siatce lub w przestrzeni ciągłej, proste sięganie/przesuwanie obiektów w symulacji, gry, abstrakcyjne zadania relacyjne; tanie ramię 6-DoF (SO-ARM100/SO-101) najwyżej jako jedno opcjonalne środowisko. Literatura o pisaniu i motor equivalence została tylko jako dowód o tym, jak zapis przestrzeni daje przenoszenie (jedna krótka podsekcja).

Oznaczenia głębokości czytania: **[PEŁNY]** = pełny tekst przefiltrowany po słowach kluczowych (abstrakt + akapity z wynikami/ograniczeniami); **[ABSTRAKT]** = tylko abstrakt/strona abs/metadane; **[SNIPPET]** = tylko tekst wyniku wyszukiwarki; **[PAMIĘĆ — NIEZWERYFIKOWANE]** = wiedza modelu, nie sprawdzona w tej rundzie (liczby z tej kategorii nie mogą wejść do tez bez sprawdzenia).

Nie powtarzam źródeł już opisanych w `kilka_prob_i_przenoszenie.md` (S15 Instant Policy — graf względny punkty obiektu ↔ chwytak, 1–2 demonstracje; S17 Neural Descriptor Fields — SE(3)-ekwiwariancja, 5–10 demonstracji, >85% sukcesu) — tylko się do nich odwołuję.

## Rejestr źródeł (dopisywany na bieżąco; numeracja P1…)

### Uczenie maszynowe i robotyka

#### P1. Schaeffer, Khona, Koyejo, Fiete 2023 — "Disentangling Fact from Grid Cell Fiction in Trained Deep Path Integrators"
- arXiv:2312.03954 (odpowiedź na krytykę ich pracy NeurIPS 2022 "No Free Lunch from Deep Learning in Neuroscience: A Case Study through Models of the Entorhinal-Hippocampal Circuit", dalej NFL). URL: https://arxiv.org/abs/2312.03954 — **[PEŁNY]** (filtrowany).
- Liczby: w NFL wytrenowano **>11 000** głębokich sieci rekurencyjnych do całkowania ścieżki (path integration) w szerokim przeszukaniu hiperparametrów; **większość nauczyła się całkować ścieżkę, ale mało która miała strojenie podobne do komórek siatki**. Strojenie siatkowe pojawiało się tylko przy specjalnie dobranym nadzorowanym celu „Difference-of-Softmaxes” (DoS) — cel ten **nie poprawia** jakości całkowania ścieżki, a okres siatki jest ustawiany wprost przez hiperparametry DoS wybrane przez badaczy.
- Teza: „unified theory” powstawania komórek siatki w sieciach (Sorscher i in.) to „teoria struktury Fouriera w nadzorowanych celach”, nie teoria całkowania ścieżki; płytkie autoenkodery bez żadnego sygnału prędkości też dają siatki przy celach DoS/DoG. Sieci z celem DoG rozwijają siatki tylko w wąskim, niespójnym przedziale hiperparametrów.
- Ograniczenia: tekst polemiczny autorów krytyki; strona przeciwna (Sorscher, Mel, Ocko, Giocomo, Ganguli) ma własną odpowiedź — tu znana tylko pośrednio.
- Znaczenie dla T27/T30: „sieć ucząca się całkować ruch sama wymyśli kod siatkowy” jest twierdzeniem spornym; zadanie ruchowe samo w sobie **nie wymusza** konkretnego kodu, który neuronaukowiec rozpoznałby jako „przestrzenny”.

#### P2. Yang i in. 2024 — "EquiBot: SIM(3)-Equivariant Diffusion Policy for Generalizable and Data Efficient Learning"
- CoRL 2024 (PMLR v270); arXiv:2407.01479. URL: https://arxiv.org/abs/2407.01479 — **[PEŁNY]** (filtrowany; liczby z tabel skalowania nie wyciągnięte — **luka**).
- Architektura gwarantuje, że gdy wejście (chmura punktów sceny + propriocepcja) jest przesunięte, obrócone i **przeskalowane**, wyjście (akcje chwytaka: prędkości 6D) przesuwa się, obraca i skaluje tak samo — „nawet bez pełnego wytrenowania”.
- Liczby: 6 zadań w symulacji; w realu **10 wariantów 6 zadań** mobilnej manipulacji, uogólnienie na nowe obiekty i sceny po **ok. 5 minutach demonstracji ludzkich na zadanie**. Bazowy Diffusion Policy z augmentacją trenowany na skalowaniu obserwacji w zakresie **0,5×–1,5×** (wg wyniku wyszukiwarki) i mimo to słabszy.
- Koszt/założenia: wejście to *object-centric* chmura punktów (trzeba segmentować obiekt); skalowanie całej sceny jest przybliżeniem — fizyka (siła, masa, tarcie) się nie skaluje.
- Znaczenie dla T30: najbliższy znaleziony odpowiednik „wykonaj ten sam ruch większy/obrócony/gdzie indziej bez dodatkowych prób”: gwarancja przez konstrukcję, nie przez dane — ale tylko dla przekształceń wpisanych w architekturę.

#### P3. Wang i in. (grupa Walters/Platt) 2024 — "Equivariant Diffusion Policy"
- CoRL 2024; arXiv:2407.01812. URL: https://arxiv.org/abs/2407.01812 — **[PEŁNY]** (filtrowany).
- Symetria: obroty wokół osi grawitacji (SO(2) i podgrupa dyskretna C_u). Liczby: 12 zadań MimicGen, **średnio +21,9 pp sukcesu** względem Diffusion Policy przy **100 demonstracjach**; na sprzęcie **20–60 demonstracji** wystarcza na 6 zadań (w tym długie „pieczenie bajgla”), gdzie zwykły Diffusion Policy „działa słabo”.
- Ważny szczegół dla T30: autorzy rozróżniają sterowanie **absolutne** (pozycja chwytaka w układzie świata) i **względne** (przyrost, „velocity control”) i wyprowadzają dla obu reprezentacje grupy — ekwiwariancja nie wymaga rezygnacji z liczb XY, wymaga określenia, *jak liczby transformują się pod obrotem*.
- Ograniczenia: symetria tylko płaska (obrót wokół pionu), dyskretna; brak skali.

#### P4. Zhu, Wang, Biza, Su, Walters, Platt 2022 — "Sample Efficient Grasp Learning Using Equivariant Models"
- RSS 2022; arXiv:2202.09468. URL: https://arxiv.org/abs/2202.09468 — **[PEŁNY]** (filtrowany).
- Liczby: chwytanie z góry (SE(2)) z sieci ekwiwariantnej — dobra aproksymacja funkcji chwytu po **ok. 600 próbach**, czyli **ok. 1,5 h** nauki na prawdziwym robocie, od zera, online. Porównanie skali: inne detektory chwytu trenowane na **>7 mln**, **>2 mln**, **>6,7 mln** chmur, **>700 tys.** symulowanych chwytów.
- Ograniczenia: tylko chwyty z góry (2D), nie 6-DoF; zysk w dużej części z ekwiwariancji (sekcja ablacji), ale też z szeregu sztuczek algorytmicznych.
- Znaczenie: na tanim sprzęcie ekwiwariancja przekłada się na godziny, nie dni — rząd wielkości porównywalny z NJF (2–3 h losowych komend).

#### P5. Zeng, Florence, Tompson i in. 2020 — "Transporter Networks: Rearranging the Visual World for Robotic Manipulation"
- CoRL 2020; arXiv:2010.14406. URL: https://arxiv.org/abs/2010.14406 — **[PEŁNY]** (filtrowany; dokładne wartości tabel nie wyciągnięte).
- Akcja jako *przemieszczenie w przestrzeni obrazu* (gdzie wziąć → gdzie odłożyć), konwolucje dają ekwiwariancję przesunięć, obroty przez obracanie cech. „Orders of magnitude” bardziej oszczędne w danych niż alternatywy; na części zadań **uczenie z 1 demonstracji**; obiekty i strefy docelowe losowo ustawiane i obracane zarówno w treningu, jak i teście, więc 1 demonstracja wymaga niezmienniczości względem nieznanych konfiguracji. Przewyższa nawet bazę z prawdziwymi pozami obiektów (GT-State MLP) — ta ostatnia „nie ekstrapoluje daleko poza rozkład treningowy”.
- Ograniczenia (autorzy): **wrażliwość na kalibrację kamera–robot**; niejasne, jak włączyć siłę/moment do przestrzennej przestrzeni akcji; symulator nie oddaje szumu realnych czujników głębi.
- Znaczenie: bezpośredni kontrprzykład dla „bezwzględne pozy są lepszą reprezentacją” — baza z dokładnymi pozami przegrywa z kodem obrazowo-względnym.

#### P6. Whittington, Warren, Behrens 2022 — "Relating transformers to models and neural representations of the hippocampal formation"
- ICLR 2022; arXiv:2112.04035. URL: https://arxiv.org/abs/2112.04035 — **[PEŁNY]** (filtrowany, bez liczb).
- Transformer z **rekurencyjnym kodowaniem pozycji** odtwarza komórki miejsca i siatki; formalny związek z modelem TEM (TEM-t), z „dramatycznym” zyskiem wydajności względem wersji neuronaukowej. Autorzy zastrzegają: związek jest matematyczny (struktura modelu), nie dowód, że mózg uczy się tych samych reprezentacji.

#### P7. Hill, Lampinen, Schneider, Clark, Botvinick, McClelland, Santoro 2020 — "Environmental drivers of systematicity and generalization in a situated agent"
- ICLR 2020; arXiv:1910.00571. URL: https://arxiv.org/abs/1910.00571 — **[PEŁNY]** (filtrowany).
- Wynik: w świecie siatkowym 2D zmiana widoku z **stałego, allocentrycznego 9×9** na **egocentryczny 5×5 wycentrowany na agencie** utrudniła naukę zadania treningowego, ale **istotnie poprawiła wynik testu uogólniania** (t(8)=2,35, p<0,05), co wyjaśniło większość różnicy w uogólnianiu między światem 3D a pierwotnym 2D. Kontrola: egocentryczne okno w pełni obserwowalne M=0,64 (SD 0,04) vs egocentryczne częściowo obserwowalne M=0,60 (SD 0,14), różnica nieistotna — autorzy wnioskują, że działa **niezmienny układ odniesienia**, nie częściowa obserwowalność. Wartość dla stałego widoku allocentrycznego nie została wyciągnięta z tabeli (**luka**).
- Ograniczenia: 5 replik na warunek; zadanie językowo-przestrzenne w symulacji, nie sterowanie ramieniem.
- Znaczenie dla T30: jeden z nielicznych kontrolowanych testów „egocentryczne vs allocentryczne wejście → uogólnianie”; efekt dodatni, ale umiarkowany, i z kosztem wolniejszej nauki zadania treningowego.

#### P8. Chapin, Machado, Dellandréa, Chen 2026 — "Slot-based Object-Centric Representations…" (SOCR/SBOCR; wersje wcześniejsze arXiv:2505.11563, 2506.19408)
- arXiv:2601.21416 (projekt: spotlight-iros.github.io). URL: https://arxiv.org/abs/2601.21416 — **[PEŁNY]** (filtrowany).
- Wynik: polityki na reprezentacjach slotowych (rozkład sceny na obiekty bez nadzoru) „drastycznie” lepsze od globalnych/gęstych cech (DINOv2, CLIP, R3M itp.) przy przesunięciach **oświetlenia, tekstury i bałaganu** (MetaWorld, LIBERO, real), bez douczania. Słabość: **„slot merging”** przy dużym bałaganie — cechy rozpraszaczy wpadają do slotów zadania; zwiększanie liczby slotów K>10 poprawia odporność OOD (do 0,60 przy K=20), ale obniża wynik w rozkładzie.
- Ograniczenia: tylko autorzy, brak niezależnej replikacji; testowane przesunięcia są **wizualne**, nie geometryczne (pozycja/rozmiar/obrót).
- Znaczenie dla T30: obiektowość pomaga na „wygląd”, ale nie wiadomo z tej pracy, czy na „gdzie/jak duże” — ważne rozróżnienie.

#### P9. Wang, Hu, Song, Walters, Platt 2025 — "A Practical Guide for Incorporating Symmetry in Diffusion Policy"
- NeurIPS 2025; arXiv:2505.13431 (v4 z 18.12.2025). URL: https://arxiv.org/abs/2505.13431 — **[PEŁNY]** (filtrowany).
- Twierdzenie (dowód): **kamera na chwytaku (eye-in-hand) + akcje względne (relative/delta trajectory w układzie chwytaka) dają niezmienniczość SE(3) „za darmo”** — jeśli świat się przesunie/obróci, ani obraz z ręki, ani trajektoria względna się nie zmieniają. Bez specjalnej architektury.
- Liczby (12 zadań MimicGen): relative trajectory > absolute w **10/12** zadań; średnio **+5,9 pp** (sama kamera na ręce z szerokim polem widzenia) i **+7,4 pp** (ręka + kamera zewnętrzna). Ablacja: zamiana względnej trajektorii na absolutną w pełnym modelu: **−11,1 pp** (4 zadania); zamiana wstępnie wytrenowanego enkodera na zwykły CNN: **−19,6 pp** (czyli reprezentacja wizualna ważyła więcej niż układ odniesienia akcji). Ich prosta metoda dorównuje/przewyższa pełne architektury ekwiwariantne.
- **Wynik negatywny wewnątrz pracy:** *delta trajectory* (przyrosty krok po kroku) ma **tę samą gwarancję teoretyczną**, a empirycznie wypada **gorzej od absolutnej o 2,9 pp** średnio (działa tylko w prostych zadaniach). Teoretyczna niezmienniczość ≠ praktyczny zysk.
- Propriocepcja **łamie symetrię**, ale jej usunięcie (ostrzejsze założenie niezmienniczości) **obniża** wynik — kontekst bezwzględny bywa potrzebny. Większość porażek: ograniczenia pojedynczego obrazu z ręki (zasłanianie, brak widoku celu).

#### P10. "Demystifying Action Space Design for Robotic Manipulation Policies" 2026
- ICML 2026; arXiv:2602.23408. URL: https://arxiv.org/abs/2602.23408 — **[PEŁNY]** (filtrowany; autorzy nie odczytani — **luka bibliograficzna**).
- Liczby: **>13 000** przebiegów na prawdziwym robocie dwuramiennym (AgileX), **>500** wytrenowanych modeli, 4 scenariusze. Wynik: **akcje delta konsekwentnie lepsze od absolutnych** we wszystkich paradygmatach uczenia „przy nowoczesnych praktykach”; delta „chunk-wise” (względem początku fragmentu) znacząco lepsze od delta „step-wise”. Przestrzeń przegubów vs przestrzeń zadania: komplementarne — przeguby sprzyjają **stabilności sterowania**, przestrzeń zadania **uogólnianiu**. Autorzy nazywają to kompromisem „learning stability vs control accuracy” (rząd pochodnej) i „learning alignment vs execution robustness” (układ przestrzenny).
- Znaczenie: największe znalezione badanie wprost porównujące zapis bezwzględny i względny; wspiera T30 co do kierunku, ale pokazuje, że korzyść zależy od szczegółów (chunk vs step).

#### P11. "Do You Need Proprioceptive States in Visuomotor Policies?" 2025
- arXiv:2509.18644. URL: https://arxiv.org/abs/2509.18644 — **[PEŁNY]** (filtrowany; autorzy nie odczytani).
- „State-free Policy”: usunięcie wejścia z propriocepcji (bezwzględnej pozy ramienia), akcje **względne w układzie końcówki**, dwie szerokokątne kamery na nadgarstku. Średni sukces przy przeniesieniu na nowe położenia: **wysokość 0% → 85%**, **poziomo 6% → 64%** (pick-and-place, składanie koszuli, manipulacja całym ciałem, kilka robotów).
- Mechanizm wg autorów: bezwzględny stan pozwala „zapamiętać trajektorię” zamiast patrzeć na scenę — klasyczny skrót (shortcut). Warunek: pełna obserwacja zadania z kamer na ręce.
- Znaczenie dla T30: najmocniejszy liczbowy wynik „zapis względny daje przeniesienie na nowe miejsca”; jednocześnie pokazuje, że **samo dodanie bezwzględnych współrzędnych na wejście może zniszczyć przenoszenie** (efekt skrótu), nawet jeśli informacja względna też jest dostępna.

### Neuronauka (kody przestrzeni w mózgu)

#### N1. Hafting, Fyhn, Molden, Moser, Moser 2005 — "Microstructure of a spatial map in the entorhinal cortex"
- Nature 436:801; DOI 10.1038/nature03721. URL: https://doi.org/10.1038/nature03721 — **[ABSTRAKT]** (przez Europe PMC REST).
- Komórki siatki (grid cells) w dMEC: aktywne, gdy pozycja zwierzęcia pokrywa się z dowolnym wierzchołkiem regularnej siatki trójkątów równobocznych. Sąsiednie komórki mają wspólną orientację i odstęp, różne fazy; odstęp i rozmiar pól rosną od grzbietowej do brzusznej części. Mapa **zakotwiczona w punktach orientacyjnych, ale trwa w ich braku** → część mapy opartej na całkowaniu ścieżki.
- Liczby odstępów (ok. 30 cm do kilku metrów) — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N2. Høydal, Skytøen, Andersson, Moser, Moser 2019 — "Object-vector coding in the medial entorhinal cortex"
- Nature 568:400; DOI 10.1038/s41586-019-1077-7 — **[ABSTRAKT]** (obcięty; liczby z wyników niedostępne).
- Komórki wektora obiektu (object-vector cells): strzelają, gdy zwierzę jest w określonej **odległości i kierunku od dowolnego obiektu** — kod relacyjny „ja względem rzeczy”, ogólny dla obiektów. Odsetek komórek i stabilność przy przesuwaniu obiektów — **[PAMIĘĆ — NIEZWERYFIKOWANE]**: ok. 10% komórek MEC, pole „przesuwa się razem z obiektem”, kierunek w układzie allocentrycznym.

#### N3. Alexander i in. 2020 — "Egocentric boundary vector tuning of the retrosplenial cortex"
- Science Advances 6:eaaz2322; PMC7035004. URL: https://europepmc.org/article/PMC/PMC7035004 — **[PEŁNY]** (filtrowany).
- Liczby: z 555 neuronów RSC **45,8%** ma istotne korelacje przestrzenne; **17,3% (96/555)** to egocentryczne komórki granic (EBC) — strzelają, gdy granica jest w określonym kierunku i odległości **względem zwierzęcia**; 19,1% przy progu prędkości >5 cm/s; 21,4% gdy kierunek liczony względem kierunku ruchu (ale strojenie silniejsze względem kierunku głowy: MRL 0,22 vs 0,14). Kod niezależny od samego ruchu i **niezmienny względem kontekstu**; autorzy interpretują go jako ogniwo transformacji egocentryczne ↔ allocentryczne.
- Ograniczenia: szczury, puste areny; korelacja, nie przyczynowość.

#### N4. Georgopoulos, Schwartz, Kettner 1986 — "Neuronal population coding of movement direction"
- Science 233:1416; DOI 10.1126/science.3749885 — **[ABSTRAKT]**.
- Pojedyncze neurony kory ruchowej są **szeroko** strojone do kierunku ruchu w 3D, a mimo to ruch jest precyzyjny: suma wektorów preferowanych kierunków ważona aktywnością (**population vector**) wskazuje kierunek ruchu. Kod bez osi XY: kierunek jest „głosowaniem” wielu szerokich jednostek.
- Ograniczenie znane z późniejszej literatury: kora ruchowa koduje też siłę, prędkość, pozę ramienia; wektor populacyjny to odczyt, a nie dowód, że mózg „liczy” kierunek tą metodą — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N5. Sreenivasan & Fiete 2011 — "Grid cells generate an analog error-correcting code for singularly precise neural computation"
- Nature Neuroscience 14:1330; DOI 10.1038/nn.2901 — **[ABSTRAKT]**.
- Kod siatkowy (kilka modułów o różnych okresach) z zaszumionymi neuronami pozwala idealnemu obserwatorowi oceniać położenie z dokładnością „jakościowo innej klasy” niż znane sensoryczne i ruchowe kody populacyjne; prosta sieć potrafi korygować błędy kodu. Odpowiedź na pytanie „czy kod przestrzenny traci precyzję?” — **niekoniecznie**: wielomodułowy kod okresowy może być *bardziej* precyzyjny niż pojedyncza liczba z szumem, przy tej samej liczbie neuronów. Wzrost zasięgu wykładniczy z liczbą modułów — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N6. Banino, Barry, Uria, Blundell, Lillicrap, Mirowski, …, Kumaran 2018 — "Vector-based navigation using grid-like representations in artificial agents"
- Nature 557:429; DOI 10.1038/s41586-018-0102-6 — **[ABSTRAKT]** (obcięty).
- Sieć rekurencyjna uczona całkowania ścieżki (z nadzorem na kodach komórek miejsca i kierunku głowy) wykształciła jednostki podobne do komórek siatki; agent RL z tą reprezentacją lokalizował cele w nieznanych i zmiennych środowiskach, wykazywał skróty (shortcuts) i „przewyższał profesjonalnego gracza” — **[PAMIĘĆ — NIEZWERYFIKOWANE]** co do dokładnych liczb (dropout 50% w warstwie liniowej był potrzebny do powstania siatek — **[PAMIĘĆ — NIEZWERYFIKOWANE]**; to jeden z „wtrąconych” wyborów krytykowanych w P1).

#### N7. Taube, Muller, Ranck 1990 — "Head-direction cells recorded from the postsubiculum in freely moving rats. I."
- J Neurosci 10:420; PMC6570151 — **[ABSTRAKT]**. Ok. **26%** komórek postsubiculum to komórki kierunku głowy: strzelają zależnie od kierunku głowy w płaszczyźnie poziomej, **niezależnie od położenia, zachowania i pozycji tułowia**; wektory maksymalnego strzelania równoległe w całej komorze (kod kierunku, nie punktu docelowego). Szerokość strojenia ok. 90° — **[PAMIĘĆ — NIEZWERYFIKOWANE]**.

#### N8. Solstad, Boccara, Kropff, Moser, Moser 2008 — "Representation of geometric borders in the entorhinal cortex"; Lever, Burton, Jeewajee, O'Keefe, Burgess 2009 — "Boundary vector cells in the subiculum of the hippocampal formation"
- Science 322:1865 — **[ABSTRAKT]**; J Neurosci 29:9771, PMC2736390 — **[ABSTRAKT]**.
- Komórki granic (border cells): strzelają przy granicach o określonej orientacji; aktywność **utrzymuje się po rozciągnięciu otoczenia i w klatkach innego rozmiaru i kształtu w innych pomieszczeniach**; rzadkie (**<10%** populacji lokalnej). Komórki wektora granicy (BVC) w subiculum — przewidziane przez modele (O'Keefe & Burgess 1996; Hartley i in. 2000) jako wejście do komórek miejsca: pole = odległość + kierunek do granicy.
- Znaczenie: kod „relacja do geometrii otoczenia” przenosi się na nowe rozmiary/kształty pomieszczeń bez douczania — ale komórki miejsca zbudowane z BVC **rozciągają się** razem z otoczeniem (O'Keefe & Burgess 1996 — **[PAMIĘĆ — NIEZWERYFIKOWANE]**), czyli „przeniesienie na rozmiar” w mózgu jest częściowe i przewidywalne z geometrii.

#### N9. Graziano, Yap, Gross 1994 — "Coding of visual space by premotor neurons"; Zipser & Andersen 1988 — gain fields w 7a; Pouget & Snyder 2000 — "Computational approaches to sensorimotor transformations"
- Science 266:1054 — **[ABSTRAKT]**; Nature 331:679 — **[ABSTRAKT]**; Nat Neurosci 3:1192 — **[ABSTRAKT]**.
- Graziano: wiele neuronów brzusznej kory przedruchowej ma wzrokowe pola recepcyjne **w przestrzeni przy ręce/ramieniu**; pola **przesuwają się, gdy porusza się ramię, a nie gdy porusza się oko** — kod „centrowany na kończynie” (peripersonal space).
- Zipser & Andersen: neurony 7a łączą położenie bodźca na siatkówce z pozycją oka (**gain fields** — mnożnikowa modulacja), a sieć uczona propagacją wsteczną odtwarza takie odpowiedzi i dekoduje położenie w przestrzeni. Pouget & Snyder: reprezentacja pośrednia z **funkcji bazowych** (basis functions) — populacja koduje *wiele układów odniesienia naraz*, a odczyt liniowy wybiera potrzebny; to „świeża perspektywa na kwestię układów odniesienia”.
- Znaczenie dla T30: mózg nie wybiera *jednego* układu (egocentrycznego **albo** allocentrycznego); trzyma populację, z której liniowo da się odczytać wiele. Teza „względne zamiast XY” jest więc uproszczeniem — biologia sugeruje „mieszane/wielo-układowe kody + tani odczyt”.

#### N10. Gil, Ancau, Schlesiger, Neitz, Allen, De Marco, Monyer 2018 — "Impaired path integration in mice with disrupted grid cell firing"
- Nature Neuroscience 21:81; DOI 10.1038/s41593-017-0039-3 — **[ABSTRAKT]**. Selektywne zaburzenie strzelania komórek siatki (usunięcie receptorów NMDA w rejonie retro-hipokampalnym) **upośledza całkowanie ścieżki**, bez wpływu na inne typy komórek przestrzennych w MEC i hipokampie. Najbliższy dowód przyczynowy „kod siatkowy → całkowanie ścieżki”.

#### N11. Constantinescu, O'Reilly, Behrens 2016 — "Organizing conceptual knowledge in humans with a gridlike code"
- Science 352:1464; PMC5248972 (pełny tekst przez API: błąd 500) — **[ABSTRAKT]**. Ludzie „nawigujący” po dwuwymiarowej przestrzeni pojęć (w oryginale: ptaki o zmiennej długości szyi i nóg — **[PAMIĘĆ — NIEZWERYFIKOWANE]**) dają heksagonalny sygnał fMRI w obszarach podobnych do tych przy nawigacji przestrzennej; sygnał stabilny w sesjach w odstępie godziny i ponad tygodnia. Interpretacja autorów: globalne kody relacyjne mogą porządkować wiedzę niewizualną, gdy leży w dwóch ciągłych wymiarach.
- Ograniczenie: fMRI mierzy sygnał zbiorczy (modulacja sześciokrotna), nie pojedyncze komórki; brak testu, czy ten kod *przyczynowo* daje przenoszenie.

#### N12. Behrens, Muller, Whittington, Mark, Baram, Stachenfeld, Kurth-Nelson 2018 — "What Is a Cognitive Map? Organizing Knowledge for Flexible Behavior"
- Neuron 100:490; DOI 10.1016/j.neuron.2018.10.002 — **[ABSTRAKT]**. Przegląd: mapa poznawcza = kod **relacji między bytami**, a nie współrzędnych; mapy przestrzenne mogą być szczególnym przypadkiem ogólnego mechanizmu porządkowania wiedzy; agenci sztuczni z takimi zasadami uczą się map podobnych do mózgowych. Sekcja o „ekstremalnych uogólnieniach” u ludzi jest wprost spekulacją (sami autorzy).

#### N13. Whittington, Muller, Mark, Chen, Barry, Burgess, Behrens 2020 — "The Tolman-Eichenbaum Machine: Unifying Space and Relational Memory through Generalization in the Hippocampal Formation"
- Cell 183:1249; PMC7707106 — **[PEŁNY]** (filtrowany).
- Rozdział: komórki śródwęchowe = **baza wiedzy strukturalnej** (niezależna od bodźców), hipokamp = wiązanie tej struktury z bodźcami (pamięć). Po uczeniu na wielu środowiskach powstają jednostki jak komórki siatki, pasmowe, granic, wektora obiektu; w hipokampie komórki miejsca i punktów orientacyjnych, które **remapują** między środowiskami.
- Kluczowy wynik jakościowy: w **nowym** środowisku TEM poprawnie przewiduje obserwację przy **pierwszym** powrocie do węzła **nową krawędzią** (zero-shot, możliwe tylko dzięki wiedzy strukturalnej); jego wynik „śledzi liczbę odwiedzonych węzłów, a nie krawędzi” — czyli uczy się każdego miejsca raz, a połączenia wynikają ze struktury. To samo w zadaniach niewizualnych (wnioskowanie przechodnie, hierarchie społeczne: wnioskuje relacje nigdy nie widziane).
- Ograniczenia: symulowane grafy 2D/abstrakcyjne, czyste obserwacje dyskretne; liczby dokładności nieodczytane z rycin (**luka**).

#### N14. Mark, Moran, Parr, Kennerley, Behrens 2020 — "Transferring structural knowledge across cognitive maps in humans and models"
- Nature Communications 11:4783; PMC7508979 — **[PEŁNY]** (filtrowany).
- Ludzie uczyli się trzech abstrakcyjnych grafów przez dwa dni; ci z poprawnym „priorem strukturalnym” (dzień 1 na grafach heksagonalnych) lepiej wnioskowali o **nieobserwowanych krawędziach** w dniu 2. **Efekt mały:** trafność 0,54 vs 0,50 (t=2,29, p=0,016, pytania o brakujące połączenia), 0,56 vs 0,52 (p=0,0068, wszystkie pytania), 30 osób na grupę, df=58; w nawigacji osoby z poprawnym priorem częściej wybierały węzły łączące.
- Znaczenie dla T30/T28: przenoszenie *struktury* u ludzi jest realne, ale w tym paradygmacie ledwo powyżej przypadku — ważne ostrzeżenie przed oczekiwaniem „przeniesienia bez prób” z samej struktury.

### Uczenie maszynowe — powstawanie kodów i ich koszt (cd.)

#### P12. Cueva & Wei 2018 — "Emergence of grid-like representations by training recurrent neural networks to perform spatial localization"
- ICLR 2018; arXiv:1803.07770 — **[ABSTRAKT]**. RNN uczona lokalizacji z prędkości w arenach 2D: pojawiają się jednostki siatkowe, granic, pasmowe; kolejność pojawiania zgodna z rozwojem u zwierząt. Interpretacja: „naturalne rozwiązanie”. Kontrargument: P1 (wybór celu nadzorowanego i regularyzacji).

#### P13. Schaeffer, Khona, Ma, Eyzaguirre, Koyejo, Fiete 2023 — "Self-Supervised Learning of Representations for Space Generates Multi-Modular Grid Cells"
- NeurIPS 2023; arXiv:2311.02316 — **[ABSTRAKT]** + **[SNIPPET]**. Ta sama grupa co krytyka P1: ramy samonadzorowane (dane, augmentacje, straty, architektura) **bez dostępu do nadzorowanej pozycji** dają **wiele modułów** siatek, a sieci i reprezentacje **uogólniają poza rozkład treningowy** (wg abstraktu/snippetu; liczby nieodczytane). Ablacje: kiedy siatki powstają, a kiedy nie.
- Uwaga krytyczna (moja): straty projektuje się tu z wiedzą o tym, jaki kod ma powstać (normatywnie), więc pytanie „czy powstaje sam z siebie” przesuwa się na „czy ograniczenia normatywne są naturalne”.

#### P14. Xu, Gao, Wu i in. — konforemna izometria (conformal isometry) komórek siatki
- arXiv:2210.02684 (2022) — **[ABSTRAKT]**; wersja ICLR 2025 i arXiv:2405.16865 — **[SNIPPET]**; krytyka „The Principle of Isomorphism” arXiv:2510.02853 (2025) — **[SNIPPET]**.
- Hipoteza: lokalne przesunięcie wektora aktywności populacji w przestrzeni neuronów jest **proporcjonalne** do przesunięcia agenta w przestrzeni fizycznej (kod „mierzy” odległości bez osi), a zwarta abelowa grupa Liego daje topologię torusa; w eksperymentach numerycznych izometria konforemna prowadzi do wzorów heksagonalnych. Kontra (2025): sama izometria konforemna **nie wystarcza** do heksagonów; potrzebna płaska rozmaitość Riemanna dla metryki + abelowa grupa Liego dla całkowania ścieżki.
- Znaczenie dla T30: precyzyjna wersja „liczby znaczą co innego” — kod nie musi mieć osi XY, ale musi **zachowywać metrykę i grupę ruchów** (przesunięcia składają się jak przesunięcia). To kryterium testowalne na każdej wyuczonej reprezentacji.

#### P15. Laflaquière & Ortiz 2019 — "Unsupervised Emergence of Egocentric Spatial Structure from Sensorimotor Prediction"
- NeurIPS 2019; arXiv:1906.01401 — **[PEŁNY]** (filtrowany).
- Naiwny agent uczący się tylko **przewidywać następne wrażenia czuciowe** z komend ruchowych wytwarza reprezentację ruchową, która oddaje **topologię i regularność metryczną** pozycji czujnika w **egocentrycznym** układzie — bez wiedzy a priori i bez nadzoru.
- **Warunki (kluczowe dla T27):** topologia pojawia się tylko gdy agent doświadcza spójnych czasoprzestrzennie przejść (warunek I); **metryka tylko wtedy, gdy otoczenie się przesuwa między doświadczeniami** tak, że ta sama pozycja czujnika występuje w różnych konfiguracjach świata (warunek II). W statycznym otoczeniu — tylko topologia; przy losowym ruchu otoczenia w trakcie przejścia — nic.
- Ograniczenia: proste agenty (ramię w siatce 2D, symulacja), brak testu na zadaniu docelowym.
- Znaczenie dla T27: „robot sam wymyśli zapis przestrzenny” — **tak, ale warunkowo, zależnie od struktury eksploracji**; to daje konkretny, falsyfikowalny warunek.

#### P16. Wang, Park, Zhu, Zhao, Walters, Platt 2023 — "The Surprising Effectiveness of Equivariant Models in Domains with Latent Symmetry"
- ICLR 2023; arXiv:2211.09231 — **[PEŁNY]** (filtrowany; liczby nieodczytane).
- Gdy symetria w danych jest tylko utajona/częściowa (np. obrót obiektu, a nie całego obrazu z perspektywą), narzucenie ekwiwariancji „nie pasującej dokładnie” **nadal pomaga**, o ile jest to symetria *zewnętrzna* (extrinsic: przekształca dane poza rozkład, ale ich nie myli); symetria *niepoprawna* (incorrect: utożsamia sytuacje wymagające różnych akcji) **szkodzi**.
- Znaczenie: daje kryterium kosztu T30 — zapis względny/symetryczny kosztuje, gdy utożsamia stany, które zadanie rozróżnia (np. gdy bezwzględne położenie ma znaczenie: granice stołu, grawitacja, zasięg ramienia).

#### P17. Neural Jacobian Fields — Li i in. 2024/2025 — "Controlling diverse robots by inferring Jacobian fields with deep networks"
- arXiv:2407.08722 (Nature 2025 — **[PAMIĘĆ — NIEZWERYFIKOWANE]**) — **[PEŁNY]** (filtrowany).
- Sieć mapuje obraz z kamery na **pole jakobianów wizualno-ruchowych** (wrażliwość każdego punktu 3D na każdy siłownik) — czyli lokalne, względne „jak ruch silnika przesunie ten punkt”, bez modelu kinematyki w XY. Trening: **2–3 h** wideo losowych komend z **12** kamer RGB-D (do treningu; sterowanie z jednej kamery). Roboty: pneumatyczna dłoń, platforma HSA, Allegro (16 DoF), tanie ramię Poppy z „istotnym luzem”. Błędy: głębia średnio od 1,109 mm (HSA) do 6,519 mm (dłoń pneumatyczna); przepływ optyczny: największy błąd dla Poppy, 6,797 px (luz). Błąd śledzenia pozy celu — wartość wycięta przez filtr (**luka**).
- Znaczenie: istniejący dowód, że zapis „lokalny i względny” (jakobian w obrazie) wystarcza do sterowania tanim sprzętem; koszt — wiele kamer do treningu, precyzja ograniczona luzem i błędem głębi (mm).

#### P18. Manuelli, Gao, Florence, Tedrake 2019 — "kPAM: KeyPoint Affordances for Category-Level Robotic Manipulation"
- ISRR 2019; arXiv:1903.06684 — **[ABSTRAKT]**. Zamiast pozy 6-DoF względem szablonu — **semantyczne punkty kluczowe 3D**, a cel jako koszty/ograniczenia geometryczne na punktach (np. „ucho kubka na haczyku”). Uzasadnienie: znajomość pozy i rozmiaru kubka względem kubka kanonicznego **nie wystarcza**, by go powiesić — przy dużej zmienności kształtu poza bezwzględna jest złą reprezentacją. Liczby sukcesu — nieodczytane (**luka**).

### Samolokalizacja, „podróż w myślach”, mapy w nowych środowiskach (dopisane na prośbę właściciela)

#### N15. Hardcastle, Ganguli, Giocomo 2015 — "Environmental boundaries as an error correction mechanism for grid cells"
- Neuron 86:827; DOI 10.1016/j.neuron.2015.03.039 — **[ABSTRAKT]**. Całkowanie ścieżki jest rekurencyjne, więc błąd się kumuluje. U gryzoni na długich trasach w otwartej arenie **błąd rośnie z czasem i dystansem od ostatniego kontaktu z granicą**; jest to **spójny dryf całego wzoru siatki** (cała mapa przesuwa się razem); kontakt z granicą daje **korektę zależną od kierunku** (koryguje składową prostopadłą do ściany) — kandydat na podłoże: komórki granic. Symulacje sieci atraktorowej: punkty orientacyjne są konieczne dla stabilności siatki. Wielkość dryfu w cm/s — nieodczytana (**luka**).

#### N16. Campbell, Ocko, Mallory, Low, Ganguli, Giocomo 2018 — "Principles governing the integration of landmark and self-motion cues in entorhinal cortical codes for navigation"
- Nature Neuroscience 21:1096; PMC6205817 — **[ABSTRAKT]**. W wirtualnej rzeczywistości ze zmienionym wzmocnieniem (gain) między krokiem myszy a ruchem obrazu: komórki granic idą za punktami orientacyjnymi, a komórki siatki i prędkości — za **kombinacją** lokomocji, przepływu optycznego i punktów orientacyjnych zależnie od kontekstu. Model sieci: **przejście fazowe** między reżimem, w którym siatka trzyma się układu punktów orientacyjnych, a reżimem, w którym się od niego „odrywa”. Zachowanie myszy przy nawigacji z całkowania ścieżki zgodne z tymi zasadami.

#### N17. Ścieżki „do przodu” i preplay: Johnson & Redish 2007; Pfeiffer & Foster 2013; Dragoi & Tonegawa 2011
- Johnson & Redish, J Neurosci 27:12176 (PMC6673267) — **[ABSTRAKT]**: w CA3 przy punkcie decyzji w labiryncie T zdekodowana pozycja **przemiata do przodu**, najpierw jedną odnogą, potem drugą; częściej przed zwierzęciem niż za nim; zależne od wymagań zadania i doświadczenia; w paśmie theta/gamma, nie w falach ostrych (sharp waves).
- Pfeiffer & Foster, Nature 497:74 (PMC3990408; pełny tekst przez API: błąd 500) — **[ABSTRAKT]** + **[SNIPPET]**: w otwartej arenie, **przed** ruchem do zapamiętanego celu, hipokamp generuje krótkie sekwencje trajektorii od bieżącego miejsca **do celu**; przewidują one najbliższe zachowanie **także dla nigdy nie doświadczonych par start–cel**. Liczba zdarzeń trajektorii (snippet: „…out of 2,028 trajectory events…”) — urwana, dokładnych odsetków brak (**luka**).
- Dragoi & Tonegawa, Nature 469:397 (PMC3104398) — **[ABSTRAKT]**: **preplay** — sekwencje komórek miejsca z przyszłego, nowego doświadczenia pojawiają się „istotną liczbę razy” w odpoczynku/śnie **przed** tym doświadczeniem → wewnętrzna dynamika dostarcza gotowych sekwencji, do których przypina się nowe miejsce. (Uwaga: preplay jest sporny metodologicznie — **[PAMIĘĆ — NIEZWERYFIKOWANE]**, nie sprawdzałem krytyk.)
- (Replay i planowanie ogólnie obejmuje osobny wątek; tu tylko aspekt mapy przestrzennej.)

#### N18. Całkowanie ścieżki u mrówek i ludzi — dokładność
- **[SNIPPET]** (wynik wyszukiwarki; źródła: Müller & Wehner 1988; Harootonian, Wilson, Hejtmánek, Ziskin, Ekstrom 2020 "Path integration in large-scale space and with novel geometries" PLoS Comput Biol, PMC7244182; Chrastil & Warren): u *Cataglyphis* **dłuższe wyprawy → większe błędy**, błędy **systematyczne** (stronnicze w jedną stronę), nie tylko losowe; u ludzi w zadaniu *triangle completion* błędy systematyczne rosną **logarytmicznie z długością ścieżki** (jak prawo Webera–Fechnera), a część błędu pochodzi z *wykonania* drogi powrotnej, nie z oceny położenia. Liczb procentowych nie znaleziono (**luka**).

#### N19. Motor equivalence — pisanie różnymi efektorami (jedna krótka podsekcja w syntezie)
- Rijntjes, Dettmers, Büchel, Kiebel, Frackowiak, Weiller 1999 — "A blueprint for movement: functional and anatomical representations in the human motor system", J Neurosci 19:8043 — **[ABSTRAKT]**: podpis palcem wskazującym ręki dominującej i dużym palcem stopy; parametry wyuczonego ruchu przechowywane w **wtórnych** obszarach czuciowo-ruchowych ręki (grzbietowa i brzuszna boczna kora przedruchowa), **dostępnych także dla stopy** — somatotopia wtórnych obszarów jest funkcjonalna, nie anatomiczna.
- Raibert 1977 (raport MIT), Merton 1972, Wright 1990/1993 (Acta Psychologica) — **[SNIPPET]** (wtórny opis): to samo zdanie pisane palcami/nadgarstkiem vs łokciem/barkiem (**ok. 10× większe**), zębami, stopą — **podobny kształt**; zmiana efektora/rozmiaru daje **małe, przewidywalne** zmiany zmienności przestrzennej i czasu — zgodne ze skalowaniem wspólnego, niezależnego od efektora programu. Wing 2000 (Current Biology, "Motor control: Mechanisms of motor equivalence in handwriting") — **[SNIPPET]**: rola kory ciemieniowej. Pisanie stopą daje **większy** produkt (snippet) — rozmiar nie jest w pełni swobodnym parametrem.

#### P19. George, Rikhye, Gothoskar, Guntupalli, Dedieu, Lázaro-Gredilla 2021 — "Clone-structured graph representations enable flexible learning and vicarious evaluation of cognitive maps" (CSCG)
- Nature Communications 12:2392; PMC8062558 — **[PEŁNY]** (filtrowany).
- Model sekwencji z „klonami” obserwacji (ta sama obserwacja w różnych kontekstach → różne ukryte stany), uczony EM z par obserwacja–akcja. Liczby: z **50 000** kroków błądzenia losowego przy **aliasowanych** (powtarzających się) obserwacjach odtwarza **idealnie** graf 2D pokoju. **Schemat:** graf przejść z pokoju 1 (uczony na **10 000** krokach) użyty w nowym pokoju o tym samym układzie i innych obserwacjach (uczy się tylko macierz emisji): nauka **szybsza niż od zera**, pokój jest nauczony w pełni, **gdy każde miejsce zostało odwiedzone co najmniej raz**; po krótkim przejściu po obwodzie model planuje **skrót przez nieodwiedzone miejsca** (zwraca poprawny ciąg akcji, choć nie zna obserwacji po drodze). Planowanie w grafie („vicarious evaluation”), omijanie przeszkód przez przeplanowanie.
- Ograniczenia: środowiska dyskretne, siatkowe; układ pokoju identyczny (przeniesienie tylko emisji); liczba kroków w nowym pokoju z ryciny — nieodczytana.

#### P20. Gornet & Thomson 2023/2024 — "Automated construction of cognitive maps with visual predictive coding"
- bioRxiv 10.1101/2023.09.18.558369 (wersja czasopismowa: Nature Machine Intelligence 2024 — **[PAMIĘĆ — NIEZWERYFIKOWANE]**) — **[ABSTRAKT]**. Agent w wirtualnym środowisku uczy się **tylko przewidywać następny obraz**; ukryta reprezentacja **ilościowo odzwierciedla odległości przestrzenne**, pozwala określić położenie względem punktów orientacyjnych z samego obrazu i wspiera nawigację wektorową; jednostki ukryte mają zlokalizowane, nakładające się „sąsiedztwa” (jak pola miejsca). Liczby korelacji odległości — nieodczytane (**luka**).

#### P21. Vafa i in. 2024 — "Evaluating the World Model Implicit in a Generative Model"
- NeurIPS 2024; arXiv:2406.03689 — **[SNIPPET]**. Transformery trenowane na sekwencjach kursów taksówek w Nowym Jorku: przewidywany następny skręt jest poprawny **prawie w 100%**, ale odtworzona „mapa” Manhattanu jest niespójna (ulice o niemożliwych kierunkach, wiadukty); po zamknięciu **1%** ulic trafność spada z prawie 100% do **67%** (liczba z omówienia MIT News — wtórne). Metryki inspirowane twierdzeniem Myhilla–Nerode’a.
- Znaczenie: „dobrze przewiduje, gdzie będę” **nie implikuje** spójnej mapy, ani przenoszenia na zmienione środowisko.

#### P22. Momennejad i in. 2023 — "Evaluating Cognitive Maps and Planning in Large Language Models with CogEval"
- NeurIPS 2023; arXiv:2309.15129 — **[SNIPPET]**. 8 modeli językowych (m.in. GPT-4): pozorna kompetencja w prostych grafach, systematyczne porażki w planowaniu (halucynowane nieistniejące przejścia, pętle); autorzy: brak „mapy poznawczej” ukrytej struktury relacyjnej.

#### P23. Ijspeert, Nakanishi, Hoffmann, Pastor, Schaal 2013 — "Dynamical Movement Primitives: Learning Attractor Models for Motor Behaviors"; Luo, Wu, Gombolay 2020 — DMP* (arXiv:2012.03898)
- Neural Computation 25:328 — **[SNIPPET]**; arXiv:2012.03898 — **[ABSTRAKT]**.
- DMP: ruch jako układ dynamiczny przyciągany do celu, z wyuczonym członem kształtu; równania są **niezmiennicze względem przesunięcia, skali przestrzennej i czasowej** (rozmiar ruchu skaluje się z odległością start–cel), więc te same parametry kształtu dają ruch w nowym miejscu/rozmiarze. Znane słabości (snippety): gdy zmieniają się *jednocześnie* start i cel, a zwłaszcza kierunek start→cel, klasyczny DMP zniekształca kształt — potrzebne rozszerzenia z jawną rotacją/skalą („frame-independent DMP”); DMP* Luo i in. dodaje odporność, ale wyniki ilościowe nieodczytane.
- Znaczenie: precedens „zapis względem celu jako uprzedzenie” w uczeniu z demonstracji — niezmienniczość jest *zaprojektowana*, a jej granice (obrót) są znane.

#### Indeks URL dla wpisów bez osobnej linii URL
- N2 https://doi.org/10.1038/s41586-019-1077-7 · N4 https://doi.org/10.1126/science.3749885 · N5 https://doi.org/10.1038/nn.2901 · N6 https://doi.org/10.1038/s41586-018-0102-6 · N7 https://doi.org/10.1523/JNEUROSCI.10-02-00420.1990 · N8 https://doi.org/10.1126/science.1166466 oraz https://doi.org/10.1523/JNEUROSCI.1319-09.2009 · N9 https://doi.org/10.1126/science.7973661, https://doi.org/10.1038/331679a0, https://doi.org/10.1038/81469 · N10 https://doi.org/10.1038/s41593-017-0039-3 · N11 https://doi.org/10.1126/science.aaf0941 · N12 https://doi.org/10.1016/j.neuron.2018.10.002 · N13 https://europepmc.org/article/PMC/PMC7707106 · N14 https://europepmc.org/article/PMC/PMC7508979 · N15 https://doi.org/10.1016/j.neuron.2015.03.039 · N16 https://doi.org/10.1038/s41593-018-0189-y · N17 https://doi.org/10.1523/JNEUROSCI.3761-07.2007, https://doi.org/10.1038/nature12112, https://doi.org/10.1038/nature09633 · N18 https://europepmc.org/article/PMC/PMC7244182 · N19 https://doi.org/10.1523/JNEUROSCI.19-18-08043.1999 · P12 https://arxiv.org/abs/1803.07770 · P13 https://arxiv.org/abs/2311.02316 · P14 https://arxiv.org/abs/2210.02684, https://arxiv.org/abs/2405.16865, https://arxiv.org/abs/2510.02853 · P15 https://arxiv.org/abs/1906.01401 · P16 https://arxiv.org/abs/2211.09231 · P17 https://arxiv.org/abs/2407.08722 · P18 https://arxiv.org/abs/1903.06684 · P19 https://europepmc.org/article/PMC/PMC8062558 · P20 https://doi.org/10.1101/2023.09.18.558369 · P21 https://arxiv.org/abs/2406.03689 · P22 https://arxiv.org/abs/2309.15129 · P23 https://doi.org/10.1162/NECO_a_00393, https://arxiv.org/abs/2012.03898
- Bilans głębokości: **[PEŁNY]** (filtrowany) — P1, P2, P3, P4, P5, P6, P7, P8, P9, P10, P11, P15, P16, P17, P19, N3, N13, N14 (18); **[ABSTRAKT]** — N1, N2, N4–N12, N15–N17, N19, P12, P13, P14 (2210.02684), P18, P20, P23 (DMP*); **[SNIPPET]** — N18, Raibert/Merton/Wright/Wing, P14 (wersje 2024–2025), P21, P22, P23 (Ijspeert 2013), NFL 2022 (tylko przez P1).

---

## 1. Kody przestrzeni w mózgu: co to jest i co dają

### Takeaway
Mózg nie trzyma „pozycji XY” w jednym miejscu, tylko **wiele populacji kodujących relacje**: ja→granica (EBC, BVC, border), ja→obiekt (object-vector), kierunek głowy, okresowy kod metryczny (grid), lokalne pola (place), oraz **mieszane kody układów odniesienia** (gain fields, basis functions) z których odczyt liniowy daje potrzebny układ. Dają one: całkowanie ścieżki (przyczynowo powiązane z kodem siatkowym), nawigację wektorową i skróty, przenoszenie na nowe rozmiary/kształty pomieszczeń (częściowe), szybkie remapowanie. Ale kod siatkowy **jest** kodem metrycznym — „bez współrzędnych” znaczy „bez jawnej osi”, nie „bez metryki”.

### Cited Findings
- Komórki siatki: regularna trójkątna siatka pól, moduły o rosnącym odstępie, mapa zakotwiczona w punktach orientacyjnych, ale trwająca bez nich — [Hafting i in. 2005](https://doi.org/10.1038/nature03721) [ABSTRAKT].
- Zaburzenie strzelania komórek siatki (bez wpływu na inne typy komórek) upośledza całkowanie ścieżki u myszy — [Gil i in. 2018](https://doi.org/10.1038/s41593-017-0039-3) [ABSTRAKT].
- Ok. 26% neuronów postsubiculum to komórki kierunku głowy, niezależne od położenia i zachowania — [Taube i in. 1990](https://doi.org/10.1523/JNEUROSCI.10-02-00420.1990) [ABSTRAKT].
- Komórki granic (<10% populacji MEC) zachowują strojenie po rozciągnięciu otoczenia i w klatkach innego rozmiaru/kształtu w innych pokojach — [Solstad i in. 2008](https://doi.org/10.1126/science.1166466) [ABSTRAKT]; BVC w subiculum przewidziane jako wejście do komórek miejsca — [Lever i in. 2009](https://doi.org/10.1523/JNEUROSCI.1319-09.2009) [ABSTRAKT].
- Komórki wektora obiektu: „duża frakcja” neuronów MEC strzela w danej odległości i kierunku od **dowolnego** obiektu, niezależnie od położenia obiektu w arenie i jego kształtu — autorzy: „vector coding jako dominująca forma kodowania pozycji w MEC” — [Høydal i in. 2019](https://doi.org/10.1038/s41586-019-1077-7) [ABSTRAKT].
- Egocentryczne komórki granic w RSC: 17,3% (96/555) neuronów; kod niezależny od ruchu własnego i niezmienny względem kontekstu; proponowany pomost ego↔allo — [Alexander i in. 2020](https://europepmc.org/article/PMC/PMC7035004) [PEŁNY].
- Neurony przedruchowe z polami wzrokowymi przy ręce, przesuwającymi się z ramieniem, nie z okiem (kod centrowany na kończynie) — [Graziano i in. 1994](https://doi.org/10.1126/science.7973661) [ABSTRAKT]; gain fields w 7a odtwarzane przez sieć uczoną backpropagation — [Zipser & Andersen 1988](https://doi.org/10.1038/331679a0) [ABSTRAKT]; reprezentacje z funkcji bazowych jako ogólny mechanizm transformacji, uczenia i pamięci krótkotrwałej — [Pouget & Snyder 2000](https://doi.org/10.1038/81469) [ABSTRAKT].
- Kierunek ruchu przewidywany przez wektor populacyjny szeroko strojonych neuronów M1 — [Georgopoulos i in. 1986](https://doi.org/10.1126/science.3749885) [ABSTRAKT].
- Wielomodułowy kod siatkowy z zaszumionymi neuronami: dokładność „jakościowo innej klasy” niż znane kody sensoryczne i ruchowe; korekta błędów prostą siecią — [Sreenivasan & Fiete 2011](https://doi.org/10.1038/nn.2901) [ABSTRAKT].
- Agent z jednostkami siatkopodobnymi nawigował do celów w nieznanych i zmiennych środowiskach lepiej niż ekspert-człowiek i bazy porównawcze; wykonywał skróty — [Banino i in. 2018](https://doi.org/10.1038/s41586-018-0102-6) [ABSTRAKT].

### Inferences
- Biologia popiera *część* T30: kody relacyjne (ja→granica, ja→obiekt) przenoszą się na nowe obiekty, rozmiary i kształty otoczenia bez nauki — ale obok nich istnieje **metryczny kod siatkowy** i allocentryczna mapa hipokampa. Lepsze sformułowanie: „zapis przez relacje + metrykę zachowującą grupę ruchów, bez jawnych osi”.
- Gain fields/basis functions sugerują, że alternatywą dla „względne zamiast XY” jest **kod mieszany**, z którego liniowo odczytuje się dowolny układ — to jest bezpośrednio testowalne w małej sieci.

### Gaps
- Brak twardych liczb o tym, *ile* nauki oszczędza zwierzęciu dany kod (mózg nie ma warunku kontrolnego „bez kodu”); jedyny przyczynowy wynik z tej rundy to Gil 2018 (bez liczb w abstrakcie).
- Odsetki komórek wektora obiektu, szerokość strojenia HD, odstępy siatek — tylko z pamięci, niezweryfikowane.

## 2. Samolokalizacja: całkowanie ruchów własnych i korekta punktami orientacyjnymi (prośba właściciela, pkt 1)

### Takeaway
„Wiedzieć, gdzie jestem” = całkowanie własnych ruchów (path integration) **plus** okresowa korekta z otoczenia. Samo całkowanie zawsze dryfuje (u mrówek, ludzi, w komórkach siatki), a korekta jest lokalna i kierunkowa (granica koryguje składową prostopadłą). W sieciach uczących się całkowanie ruchów jest łatwe (prawie każda z >11 000 sieci się go nauczyła), ale to nie wymusza konkretnego kodu.

### Cited Findings
- Błąd w komórkach siatki rośnie z czasem i dystansem od ostatniego kontaktu z granicą; jest to spójny dryf całego wzoru; kontakt z granicą daje korektę zależną od kierunku — [Hardcastle i in. 2015](https://doi.org/10.1016/j.neuron.2015.03.039) [ABSTRAKT].
- Przy rozjechaniu (gain) ruchu nóg i obrazu w VR komórki granic idą za punktami orientacyjnymi, a siatki i prędkości za kombinacją sygnałów; model: przejście fazowe między „trzymaniem się” a „oderwaniem” od układu punktów orientacyjnych; zachowanie myszy zgodne — [Campbell i in. 2018](https://doi.org/10.1038/s41593-018-0189-y) [ABSTRAKT].
- U mrówek *Cataglyphis* dłuższe wyprawy → większe, systematyczne błędy; u ludzi (triangle completion) błąd systematyczny rośnie logarytmicznie z długością drogi, część błędu z wykonania drogi powrotnej — wynik wyszukiwarki odwołujący się m.in. do [Harootonian i in. 2020](https://europepmc.org/article/PMC/PMC7244182) [SNIPPET].
- >11 000 sieci RNN trenowanych do całkowania ścieżki: większość się nauczyła, mało która ma strojenie siatkowe bez specjalnego celu DoS — [Schaeffer i in. 2023](https://arxiv.org/abs/2312.03954) [PEŁNY].
- Agent uczący się tylko przewidywać obraz buduje reprezentację odzwierciedlającą odległości i lokalizuje się względem punktów orientacyjnych z samego obrazu — [Gornet & Thomson 2023](https://doi.org/10.1101/2023.09.18.558369) [ABSTRAKT].
- Wynik z robotyki o tym samym kształcie: polityka z bezwzględnym stanem (propriocepcja) uczy się „pamiętać trajektorię”; po jej usunięciu i przejściu na akcje względne: przeniesienie w pionie 0%→85%, w poziomie 6%→64% — [State-free Policy 2025](https://arxiv.org/abs/2509.18644) [PEŁNY].

### Inferences
- Dla uczącego się systemu kod względny/przyrostowy (całkowanie przyrostów) bez kotwic **musi** dryfować; więc T30 powinno mówić „względne + rzadkie kotwice”, a nie „względne zamiast bezwzględnego”. Analogia w ML: delta step-wise przegrywa (P9: −2,9 pp vs absolutne), delta chunk-wise wygrywa (P10) — kotwica co fragment.
- Mierzalny podpis dryfu (błąd ∝ czas od ostatniej kotwicy, korekta kierunkowa) można sprawdzić w każdej wyuczonej sieci w symulowanej nawigacji — tani test bez sprzętu.

### Gaps
- Liczby dryfu (cm/s, % dystansu) dla komórek siatki, mrówek i ludzi — nieodczytane (abstrakty bez liczb; pełne teksty niedostępne).
- Nie znalazłem pracy ML, która wprost mierzy „dryf vs czas od kotwicy” w wyuczonym integratorze i wiąże go z przenoszeniem.

## 3. „Podróż w myślach” po mapie przestrzennej (prośba właściciela, pkt 2; replay ogólnie — inny wątek)

### Takeaway
Hipokamp generuje sekwencje pozycji **przed** zwierzęciem (theta sweeps przy decyzji), sekwencje **do celu** przed ruchem — także dla nowych par start–cel — oraz (spornie) **preplay** nowych tras przed ich przebyciem. Maszynowe analogi, w których agent planuje, „przechodząc” po wyuczonym grafie/mapie zamiast działać (CSCG, TEM), dają skróty przez nieodwiedzone miejsca i planowanie dla nowych par start–cel bez dodatkowych prób.

### Cited Findings
- Przy punkcie decyzji w CA3 zdekodowana pozycja przemiata do przodu kolejno obiema odnogami, zależnie od zadania i doświadczenia — [Johnson & Redish 2007](https://doi.org/10.1523/JNEUROSCI.3761-07.2007) [ABSTRAKT].
- Przed ruchem do zapamiętanego celu: krótkie sekwencje od bieżącego miejsca do celu, przewidujące najbliższe zachowanie także dla nowych kombinacji start–cel — [Pfeiffer & Foster 2013](https://doi.org/10.1038/nature12112) [ABSTRAKT]; liczba zdarzeń (2 028 wg urwanego snippetu) — [SNIPPET].
- Preplay: sekwencje przyszłego, nowego doświadczenia pojawiają się w odpoczynku przed nim — [Dragoi & Tonegawa 2011](https://doi.org/10.1038/nature09633) [ABSTRAKT].
- CSCG po krótkim przejściu po obwodzie nowego pokoju zwraca poprawny najkrótszy ciąg akcji przez **nieodwiedzone** miejsca; po przeszkodzie przeplanowuje — [George i in. 2021](https://europepmc.org/article/PMC/PMC8062558) [PEŁNY].
- Agent z kodem siatkopodobnym wykonuje skróty przypominające ssacze — [Banino i in. 2018](https://doi.org/10.1038/s41586-018-0102-6) [ABSTRAKT].
- Kontra: transformery z prawie 100% poprawnych następnych skrętów mają niespójną mapę i tracą trafność (do 67%) po zamknięciu 1% ulic — [Vafa i in. 2024](https://arxiv.org/abs/2406.03689) [SNIPPET]; modele językowe halucynują przejścia i wpadają w pętle w zadaniach mapy poznawczej — [Momennejad i in. 2023](https://arxiv.org/abs/2309.15129) [SNIPPET].

### Inferences
- „Myślenie o przestrzeni” w sensie właściciela ma operacyjną definicję: **planowanie przez symulację w mapie** (rollout w wyuczonym modelu przejść) daje trasy dla nowych par start–cel i skróty bez prób. Warunek konieczny (P21): mapa musi być **spójna** (pętle się zamykają), a nie tylko dobra w przewidywaniu następnego kroku.

### Gaps
- Brak liczb z Pfeiffer & Foster (pełny tekst niedostępny przez API).
- Nie znalazłem bezpośredniego porównania „agent planujący po mapie vs agent bez mapy” na **liczbie prób** w nowym środowisku z tym samym układem — CSCG pokazuje to jakościowo.

## 4. Mapy poznawcze poza przestrzenią fizyczną i przenoszenie struktury (pkt 3 właściciela + pytanie 2)

### Takeaway
Ta sama maszyneria (heksagonalny sygnał, TEM, CSCG) koduje relacje w przestrzeniach pojęciowych i abstrakcyjnych grafach. Model, który **oddziela strukturę od bodźców** i uczy się przewidywać „gdzie będę po akcji X”, w nowym środowisku o tej samej strukturze potrzebuje **jednej wizyty na miejsce**, a nie na każde połączenie (TEM: „performance tracks nodes visited, not edges”; CSCG: „pokój nauczony, gdy każde miejsce odwiedzone raz”). U ludzi przenoszenie struktury jest istotne, ale **małe** (0,54 vs 0,50).

### Cited Findings
- Heksagonalny sygnał fMRI przy „nawigacji” w 2D przestrzeni pojęć, stabilny przez ponad tydzień — [Constantinescu i in. 2016](https://doi.org/10.1126/science.aaf0941) [ABSTRAKT].
- Mapa poznawcza jako kod relacji między bytami, przestrzeń jako szczególny przypadek — [Behrens i in. 2018](https://doi.org/10.1016/j.neuron.2018.10.002) [ABSTRAKT].
- TEM: rozdział struktury (MEC) i pamięci bodźców (hipokamp); w nowym środowisku zero-shot przewidywanie przy pierwszym powrocie nową krawędzią; wnioskowanie przechodnie i hierarchie społeczne — [Whittington i in. 2020](https://europepmc.org/article/PMC/PMC7707106) [PEŁNY]; transformer z rekurencyjnym kodowaniem pozycji ≈ TEM, z dużym zyskiem wydajności — [Whittington i in. 2022](https://arxiv.org/abs/2112.04035) [PEŁNY].
- CSCG: graf 2D z 50 000 kroków przy obserwacjach aliasowanych; schemat z 10 000 kroków w pokoju 1 przyspiesza naukę pokoju 2 — [George i in. 2021](https://europepmc.org/article/PMC/PMC8062558) [PEŁNY].
- Ludzie: poprawny prior strukturalny → lepsze wnioskowanie o nieobserwowanych krawędziach, 0,54 vs 0,50 (p=0,016) i 0,56 vs 0,52 (p=0,0068), n=30+30 — [Mark i in. 2020](https://europepmc.org/article/PMC/PMC7508979) [PEŁNY].
- Agent egocentryczny lepiej uogólnia w zadaniu językowo-przestrzennym (t(8)=2,35, p<0,05), kosztem wolniejszej nauki zadania treningowego — [Hill i in. 2020](https://arxiv.org/abs/1910.00571) [PEŁNY].

### Inferences
- Najmocniejsza wersja T30 dla przestrzeni abstrakcyjnych: przeniesienie wynika nie z „względności” zapisu, tylko z **faktoryzacji**: struktura (jak akcje zmieniają położenie) osobno od wyglądu (co jest w danym miejscu). Wtedy koszt nowego środowiska ≈ liczba nowych miejsc, nie liczba par (wprost pasuje do T28: „liczba prób = to, czego jeszcze nie wiem”).
- Rozbieżność skali efektu (modele: zero-shot; ludzie: +4 pp) sugeruje, że w modelach struktura jest dana idealnie (ta sama topologia), a u ludzi trzeba ją najpierw rozpoznać.

### Gaps
- Brak liczb dokładności TEM/CSCG w tej rundzie (ryciny).
- Brak testu tych modeli na przestrzeniach ciągłych z szumem i na zmianie **rozmiaru** struktury (Mark 2020 wspomina rozmiar grafu, ale liczb nie odczytałem).

## 5. Czy takie kody powstają same w sieciach uczących się? (pytanie 3; T27)

### Takeaway
Spór otwarty. Wczesne prace (Cueva & Wei 2018; Banino 2018) mówiły „siatki powstają naturalnie z całkowania ścieżki”; Schaeffer, Khona, Fiete (NFL 2022, odpowiedź 2023) pokazali na >11 000 sieciach, że powstają tylko przy wybranych celach/regularyzacjach; ta sama grupa (2023) uzyskała wielomodułowe siatki z samonadzoru bez nadzorowanej pozycji, ale z normatywnie zaprojektowanymi stratami. Niezależnie od siatek: **reprezentacja odzwierciedlająca metrykę przestrzeni** powstaje z przewidywania sensomotorycznego — pod warunkiem odpowiedniej eksploracji (Laflaquière & Ortiz: metryka tylko gdy otoczenie przesuwa się względem czujnika).

### Cited Findings
- RNN uczona lokalizacji z prędkości: jednostki siatkowe, granic, pasmowe; kolejność jak w rozwoju — [Cueva & Wei 2018](https://arxiv.org/abs/1803.07770) [ABSTRAKT].
- >11 000 sieci; siatki tylko przy celu DoS, który nie poprawia całkowania; okres siatki ustawiony hiperparametrami badaczy; „unified theory” = teoria struktury Fouriera celów, nie całkowania ścieżki — [Schaeffer i in. 2023](https://arxiv.org/abs/2312.03954) [PEŁNY].
- Samonadzór bez pozycji → wiele modułów siatek, uogólnianie poza rozkład — [Schaeffer i in. 2023 NeurIPS](https://arxiv.org/abs/2311.02316) [ABSTRAKT/SNIPPET].
- Izometria konforemna → heksagony w modelu rekurencyjnym — [Xu i in. 2022](https://arxiv.org/abs/2210.02684) [ABSTRAKT]; sama izometria konforemna nie wystarcza — [Principle of Isomorphism 2025](https://arxiv.org/abs/2510.02853) [SNIPPET].
- Topologia i metryka egocentrycznej pozycji czujnika z samego przewidywania; topologia wymaga spójnych przejść, metryka — ruchu otoczenia między doświadczeniami — [Laflaquière & Ortiz 2019](https://arxiv.org/abs/1906.01401) [PEŁNY].
- TEM uczony przewidywania na wielu środowiskach wytwarza komórki siatki, granic, wektora obiektu, miejsca — [Whittington i in. 2020](https://europepmc.org/article/PMC/PMC7707106) [PEŁNY].
- Czy kod pomaga zadaniom w dół: tak według Banino 2018 (nawigacja, skróty) [ABSTRAKT]; Schaeffer i in. wskazują, że cel DoS dający siatki **nie poprawia** całkowania ścieżki [PEŁNY] — dowody o pożytku „w dół” są więc mieszane.

### Inferences
- Dla T27: „robot sam wytworzy przestrzenny zapis” jest **warunkowo** poparte — zależy od celu (przewidywanie sensomotoryczne), struktury eksploracji (P15) i uprzedzeń architektury (P1). Teza musi nazwać te warunki, inaczej jest niefalsyfikowalna.
- Wygląd komórek („czy to wygląda jak siatka?”) jest złym kryterium; lepsze: **czy kod zachowuje metrykę i składanie ruchów** (P14) i **czy przewiduje zero-shot przeniesienie** (P1 ostrzega przed oceną przez podobieństwo do danych biologicznych).

### Gaps
- Nie znalazłem odpowiedzi Sorschera i in. w pełnym tekście ani prac 2025–2026 rozstrzygających, czy emergentne siatki poprawiają *przenoszenie*; to luka do zamknięcia tanim eksperymentem (sekcja tez).

## 6. ML i robotyka: które wybory reprezentacji dają niezmienniczość i przenoszenie „za darmo” (pytanie 4)

### Takeaway
Najsilniejsze liczby: (a) **kamera na ręce + akcje względne** daje niezmienniczość SE(3) z dowodu i +5,9/+7,4 pp średnio; (b) **usunięcie bezwzględnego stanu + akcje względne** daje skok przeniesienia 0→85% / 6→64%; (c) **sieci ekwiwariantne**: 600 prób (1,5 h) zamiast milionów, +21,9 pp przy 100 demonstracjach, 5 minut demonstracji ze skalą; (d) **akcje jako przemieszczenia w obrazie** (Transporter): rzędy wielkości mniej danych, pokonują bazę z prawdziwymi pozami; (e) **sloty obiektowe** — odporność na wygląd, nie testowane na geometrię. Wszystkie te zyski dotyczą przekształceń, które **zaprojektowano** jako symetrie.

### Cited Findings
- Eye-in-hand + relative trajectory = niezmienniczość SE(3); 10/12 zadań; +5,9 i +7,4 pp; ablacja −11,1 pp przy powrocie do absolutnej; delta step-wise −2,9 pp vs absolutna — [Wang i in. 2025](https://arxiv.org/abs/2505.13431) [PEŁNY].
- >13 000 przebiegów, >500 modeli: delta konsekwentnie lepsze od absolutnych; przeguby = stabilność, przestrzeń zadania = uogólnianie — [Demystifying Action Space Design 2026](https://arxiv.org/abs/2602.23408) [PEŁNY].
- State-free + relative EEF: 0→85% (wysokość), 6→64% (poziom) — [2025](https://arxiv.org/abs/2509.18644) [PEŁNY].
- SE(2)-ekwiwariantne chwytanie: ~600 prób, ~1,5 h na robocie; inne metody: miliony symulowanych chwytów — [Zhu i in. 2022](https://arxiv.org/abs/2202.09468) [PEŁNY].
- Equivariant Diffusion Policy: +21,9 pp przy 100 demo (12 zadań MimicGen); 20–60 demo na sprzęcie — [Wang i in. 2024](https://arxiv.org/abs/2407.01812) [PEŁNY].
- EquiBot (SIM(3), także skala): nowe obiekty i sceny po ~5 min demonstracji na zadanie; baza z augmentacją skali 0,5–1,5× słabsza — [Yang i in. 2024](https://arxiv.org/abs/2407.01479) [PEŁNY].
- Transporter: 1 demonstracja na części zadań przy losowych pozycjach i obrotach; lepszy niż MLP na prawdziwych pozach, który „nie ekstrapoluje daleko” — [Zeng i in. 2020](https://arxiv.org/abs/2010.14406) [PEŁNY].
- NDF (SE(3)): 5–10 demo, >85% — i Instant Policy (graf względny): 1–2 demo — opisane w `kilka_prob_i_przenoszenie.md` (S17, S15).
- Ekwiwariancja niepasująca dokładnie, ale „zewnętrzna”, pomaga; „niepoprawna” szkodzi — [Wang i in. 2023](https://arxiv.org/abs/2211.09231) [PEŁNY].
- Sloty: odporność na światło/teksturę/bałagan; slot merging; OOD do 0,60 przy K=20 kosztem wyniku w rozkładzie — [Chapin i in. 2026](https://arxiv.org/abs/2601.21416) [PEŁNY].
- Punkty kluczowe zamiast pozy 6-DoF przy zmienności kształtu w kategorii — [Manuelli i in. 2019](https://arxiv.org/abs/1903.06684) [ABSTRAKT].
- Sterowanie bez modelu kinematyki z pola jakobianów w obrazie, 2–3 h losowych komend, tanie ramię z luzem — [Li i in. 2024](https://arxiv.org/abs/2407.08722) [PEŁNY].
- Egocentryczne okno w świecie siatkowym poprawia uogólnianie (p<0,05) — [Hill i in. 2020](https://arxiv.org/abs/1910.00571) [PEŁNY].

### Inferences
- „Wewnątrz sieci wszystko jest liczbami; zmienia się, co znaczą” — literatura to potwierdza dosłownie: Equivariant Diffusion Policy ma reprezentację grupy zarówno dla akcji absolutnych, jak i względnych (P3). Kluczowe nie jest „względne vs XY”, tylko **czy przekształcenie zadania (przesunięcie, obrót, skala) działa na liczby w sposób, który sieć zna z konstrukcji** — wtedy przeniesienie jest bez prób; inaczej trzeba je wyuczyć z różnorodnych danych.
- Dwa mechanizmy zysku są różne i warto je rozdzielać w tezach: (i) **niezmienniczość wejścia** (eye-in-hand, egocentryczne okno, brak bezwzględnego stanu) — usuwa skrót „zapamiętaj trajektorię”; (ii) **ekwiwariancja wyjścia** (akcja obraca/skaluje się z wejściem) — daje poprawną akcję w nowej pozie.

### Gaps
- Brak tabel z wynikami EquiBot przy różnych skalach (liczby z tabel nie wyciągnięte).
- Prawie wszystkie wyniki to manipulacja z kamerami 3D lub symulacja MimicGen; brak dowodów dla serw hobbystycznych z luzem poza NJF.

## 7. Motor equivalence (krótko; tylko jako dowód o zapisie przestrzeni)

### Takeaway
Wyuczony kształt ruchu przenosi się między efektorami i rozmiarami z małymi, przewidywalnymi zmianami — program jest przechowywany „ponad” mięśniami (wtórne obszary przedruchowe, kora ciemieniowa), czyli w zapisie przestrzennym/względnym względem samego kształtu, nie w poleceniach dla konkretnych stawów.

### Cited Findings
- Podpis palcem ręki i dużym palcem stopy aktywuje wspólne wtórne obszary ręki (PMd/PMv) dostępne dla stopy — [Rijntjes i in. 1999](https://doi.org/10.1523/JNEUROSCI.19-18-08043.1999) [ABSTRAKT].
- Pismo ~10× większe ramieniem, zębami, stopą — podobny kształt; zmiany zmienności i czasu małe i przewidywalne (Merton 1972, Raibert 1977, Wright 1990/1993); pisanie stopą daje większy produkt — wynik wyszukiwarki [SNIPPET], źródła pierwotne nieczytane.
- DMP: niezmienniczość przesunięcia, skali przestrzennej i czasu wbudowana w równania; słabość przy zmianie kierunku start→cel — [Ijspeert i in. 2013](https://doi.org/10.1162/NECO_a_00393) [SNIPPET]; [Luo i in. 2020](https://arxiv.org/abs/2012.03898) [ABSTRAKT].

### Inferences
- U ludzi przeniesienie na rozmiar i efektor jest „prawie za darmo”, ale nie idealne — to kalibruje oczekiwania wobec T30: przewidywać **małą, mierzalną** stratę, nie zero.

### Gaps
- Brak ilościowych danych pierwotnych (Wright, Raibert) w tej rundzie.

## 8. Kompromis precyzji: kiedy kody względne/populacyjne przegrywają z bezwzględnymi (pytanie 6)

### Takeaway
Kody względne przegrywają, gdy: (1) zadanie zależy od **bezwzględnego kontekstu** (granice, grawitacja, zasięg, pozycja bazy) — wtedy symetria jest „niepoprawna”; (2) błąd się **kumuluje** (delta step-wise, całkowanie bez kotwic); (3) potrzebna jest **globalna spójność** mapy (pętle, objazdy); (4) obserwacja względna jest niepełna (eye-in-hand traci cel z widoku). Kody populacyjne same w sobie **nie muszą** tracić precyzji (kod siatkowy ma bardzo wysoką dokładność), ale lokalne pola (jak komórki miejsca/RBF) nie ekstrapolują poza obszar pokryty.

### Cited Findings
- Delta step-wise ma tę samą gwarancję co relative trajectory, a jest gorsza od absolutnej o 2,9 pp; usunięcie propriocepcji (silniejsza niezmienniczość) obniża wynik — [Wang i in. 2025](https://arxiv.org/abs/2505.13431) [PEŁNY].
- Kompromis stabilność sterowania (przeguby/absolutne) vs uogólnianie (przestrzeń zadania/delta) — [Demystifying 2026](https://arxiv.org/abs/2602.23408) [PEŁNY].
- Niepoprawna symetria szkodzi — [Wang i in. 2023](https://arxiv.org/abs/2211.09231) [PEŁNY].
- Transporter wrażliwy na kalibrację kamera–robot — [Zeng i in. 2020](https://arxiv.org/abs/2010.14406) [PEŁNY]; Instant Policy: za mała precyzja dla ciasnych tolerancji — S15 w `kilka_prob_i_przenoszenie.md`.
- NJF: błędy głębi 1,1–6,5 mm, największy błąd przepływu (6,8 px) dla taniego ramienia z luzem — [Li i in. 2024](https://arxiv.org/abs/2407.08722) [PEŁNY].
- Dryf całkowania ścieżki bez kotwic — [Hardcastle i in. 2015](https://doi.org/10.1016/j.neuron.2015.03.039) [ABSTRAKT]; mapa „dobra lokalnie” bywa niespójna globalnie — [Vafa i in. 2024](https://arxiv.org/abs/2406.03689) [SNIPPET].
- Kod siatkowy: precyzja wyższa niż typowe kody populacyjne — [Sreenivasan & Fiete 2011](https://doi.org/10.1038/nn.2901) [ABSTRAKT].
- Slot merging pod bałaganem, kompromis K (OOD vs w rozkładzie) — [Chapin i in. 2026](https://arxiv.org/abs/2601.21416) [PEŁNY].

### Inferences
- Rozsądna wersja T30 przewiduje **krzywą**: im bardziej zadanie zależy od bezwzględnego kontekstu, tym mniejszy zysk kodu względnego, aż do straty; najlepszy jest kod mieszany (jak gain fields) lub względny z rzadką kotwicą.

### Gaps
- Brak wyników mm-precyzji dla polityk ekwiwariantnych na tanim sprzęcie; brak bezpośredniego porównania precyzji RBF/place-code vs skalarnego XY w sterowaniu (znane mi wyniki o Fourier features/RBF — **[PAMIĘĆ — NIEZWERYFIKOWANE]**).

---

## Tabela: sposób zapisu przestrzeni → gdzie → co daje → czego kosztuje → znaczenie dla T30

| Sposób zapisu przestrzeni | Gdzie (mózg / ML / robotyka) | Co daje (liczby) | Czego kosztuje | Znaczenie dla T30 |
|---|---|---|---|---|
| Bezwzględne XY / bezwzględny stan (propriocepcja) | ML i robotyka klasyczna | Precyzja i globalna spójność; stabilność sterowania (P10) | Skrót „zapamiętaj trajektorię”: przeniesienie na nowe położenie 0% (pion), 6% (poziom) (P11); MLP na prawdziwych pozach przegrywa z Transporterem (P5) | Warunek kontrolny; P11 sugeruje, że *dodanie* XY do wejścia może zniszczyć przenoszenie |
| Egocentryczny (względem ciała/czujnika) | RSC: EBC 17,3% neuronów (N3); kamera na ręce (P9); okno egocentryczne (P7) | +5,9/+7,4 pp, −11,1 pp po powrocie do absolutnej (P9); uogólnianie p<0,05 (P7); 0→85%, 6→64% (P11) | Wolniejsza nauka zadania treningowego (P7); niepełna obserwacja (P9); utrata kontekstu bezwzględnego | Rdzeń T30, dobrze poparty liczbami |
| Względem celu / akcje względne (relative, delta) | DMP (P23); polityki dyfuzyjne (P9, P10) | Delta > absolutne w >13 000 przebiegach (P10); niezmienniczość skali/przesunięcia w DMP | Kumulacja błędu: delta step-wise −2,9 pp vs absolutne (P9); DMP źle znosi obrót kierunku start→cel | Popiera T30 pod warunkiem „kotwicy” co fragment |
| Populacja lokalnych pól (komórki miejsca, RBF, klony) | Hipokamp; CSCG (P19); TEM (N13) | Nowy pokój nauczony po 1 wizycie na miejsce; skróty przez nieodwiedzone miejsca (P19); remapowanie | Brak ekstrapolacji poza pokryty obszar (niezweryfikowane); liczba jednostek rośnie z obszarem | Część „populacja komórek miejsca” T30 — daje szybkie wiązanie, nie przeniesienie na nowe położenia poza pokryciem |
| Kod siatkowy (wielomodułowy, okresowy) | MEC (N1); Banino (N6); SSL (P13) | Przyczynowo potrzebny do całkowania ścieżki (N10); skróty (N6); precyzja „innej klasy” (N5) | Powstawanie w sieciach sporne (>11 000 sieci, P1); dryf bez kotwic (N15) | Kryterium: zachowanie metryki i grupy ruchów (P14), nie wygląd komórek |
| Wektor do rzeczy: kierunek głowy, granica, obiekt | N7 (26% HD), N8 (<10% border), N2 (OVC) | Przenoszenie na nowe rozmiary/kształty pokoju i nowe obiekty bez nauki (N8, N2) | Zakotwiczone w punktach orientacyjnych; pola miejsca rozciągają się z otoczeniem (niezweryfikowane) | Najbliższy biologiczny odpowiednik relacji „bliżej / na lewo od” |
| Kod mieszany / gain fields / funkcje bazowe | 7a, kora przedruchowa (N9) | Wiele układów odniesienia naraz, odczyt liniowy (N9) | Liczba jednostek rośnie z liczbą łączonych zmiennych (niezweryfikowane) | Alternatywa dla „względne *zamiast* XY”: „względne *i* XY w populacji” |
| Wektor populacyjny kierunku | M1 (N4) | Precyzyjny kierunek z szeroko strojonych jednostek | To odczyt, nie dowód mechanizmu | Przykład „liczby znaczą kierunek, nie oś” |
| Sieci ekwiwariantne (SE(2), SE(3), SIM(3)) | P2, P3, P4, P16; NDF (S17) | ~600 prób / 1,5 h (P4); +21,9 pp przy 100 demo, 20–60 demo (P3); ~5 min demo, w tym skala (P2); 5–10 demo >85% (S17) | Tylko zaprojektowane symetrie; niepoprawna symetria szkodzi (P16); fizyka nie skaluje się | Najmocniejszy dowód „przeniesienie bez prób” — ale symetria jest dana, nie wyuczona |
| Przestrzeń obrazu / visual servoing / jakobian w obrazie | Transporter (P5); NJF (P17) | 1 demo na części zadań; „rzędy wielkości” mniej danych (P5); sterowanie po 2–3 h losowych komend (P17) | Wrażliwość na kalibrację (P5); błędy 1–7 mm, 12 kamer do treningu (P17) | Popiera tezę „działaj na błędach w obrazie, nie we współrzędnych świata” |
| Sloty obiektowe | P8 | Odporność na światło/teksturę/bałagan; OOD do 0,60 przy K=20 | Slot merging; spadek w rozkładzie przy dużym K | Dotyczy wyglądu, nie geometrii — nie dowodzi T30 |
| Punkty kluczowe / grafy relacyjne | kPAM (P18); Instant Policy (S15) | 1–2 demo bez douczania (S15) | Wymaga segmentacji/detektora punktów; mała precyzja dla ciasnych tolerancji (S15) | Relacje „część obiektu ↔ chwytak” jako zapis względny |
| Struktura relacyjna (mapa poznawcza: TEM, CSCG, siatki pojęciowe) | N11–N14, P19, P6 | Zero-shot dla nieprzebytych krawędzi (N13); ludzie 0,54 vs 0,50 (N14) | Modele na dyskretnych zabawkowych grafach; u ludzi efekt mały | Rozszerza T30 na przestrzenie abstrakcyjne (T30b) |
| Mapa z samego przewidywania (predictive coding, sensomotoryka) | P15, P20; kontra P21, P22 | Metryka i topologia bez nadzoru (P15); lokalizacja z obrazu (P20) | Warunki eksploracji (P15); „dobre przewidywanie ≠ spójna mapa” (P21: 67% po zamknięciu 1% ulic) | Kluczowe dla T27 i T30b |

---

## Słowa kluczowe i nazwy zjawisk

place cells, grid cells (moduły, odstęp, faza), head-direction cells, border cells, boundary vector cells (BVC), object-vector cells (OVC), egocentric boundary cells (EBC), allocentric vs egocentric reference frame, peripersonal space, arm-centred receptive fields, gain fields, basis functions (sensorimotor transformations), population vector, population code, path integration, landmark-based error correction, coherent drift, phase transition (landmark vs self-motion), remapping (global/rate), theta sequences / forward sweeps, vicarious trial and error, replay, preplay, trajectory events, cognitive map (Tolman), structural abstraction / structural generalisation, schema, Tolman-Eichenbaum Machine (TEM, TEM-t), recurrent position encoding, clone-structured cognitive graph (CSCG), splitter cells, transitive inference, hexagonal (grid-like) fMRI signal, conceptual space, conformal isometry, Lie group representation, torus topology, Difference-of-Softmaxes (DoS) / Difference-of-Gaussians (DoG) targets, "No Free Lunch from Deep Learning in Neuroscience", self-supervised grid cells, sensorimotor contingencies, sensorimotor prediction, visual predictive coding, equivariance / invariance (SE(2), SE(3), SIM(3), C_n), extrinsic vs incorrect symmetry, latent symmetry, frame averaging, eye-in-hand, relative trajectory, delta (step-wise vs chunk-wise) actions, absolute vs delta action space, joint-space vs task-space, state-free policy, proprioception shortcut, spatial action maps / Transporter Networks, visual servoing, visuomotor Jacobian field (NJF), keypoint affordances (kPAM), Neural Descriptor Fields, object-centric / slot representations, slot merging, Dynamical Movement Primitives (translation/scale invariance), motor equivalence, effector independence, Myhill–Nerode world-model metrics.

## Wyniki negatywne i spory

1. **Siatki z całkowania ścieżki nie powstają „same”**: >11 000 sieci całkuje ścieżkę, mało która ma siatki bez celu DoS; DoS nie poprawia całkowania; okres siatki ustawia badacz — [P1](https://arxiv.org/abs/2312.03954). Spór z Sorscher i in. („unified theory”) nierozstrzygnięty w źródłach z tej rundy.
2. **Izometria konforemna** — wystarczająca do heksagonów wg Xu i in. ([P14](https://arxiv.org/abs/2210.02684)), niewystarczająca wg „Principle of Isomorphism” 2025 ([snippet](https://arxiv.org/abs/2510.02853)).
3. **Teoretyczna niezmienniczość ≠ zysk**: delta step-wise ma gwarancję SE(3) jak relative trajectory, a wypada gorzej od absolutnej (−2,9 pp) — [P9](https://arxiv.org/abs/2505.13431).
4. **Usunięcie bezwzględnego kontekstu bywa szkodliwe**: silniejsza niezmienniczość (bez propriocepcji) obniża wynik w P9; niepoprawna symetria szkodzi ([P16](https://arxiv.org/abs/2211.09231)).
5. **Dobre przewidywanie następnego kroku nie daje spójnej mapy** — prawie 100% poprawnych skrętów, niespójny Manhattan, spadek do 67% po zamknięciu 1% ulic ([P21](https://arxiv.org/abs/2406.03689), snippet); LLM halucynują przejścia w zadaniach mapy ([P22](https://arxiv.org/abs/2309.15129), snippet).
6. **Przenoszenie struktury u ludzi jest małe**: 0,54 vs 0,50 ([N14](https://europepmc.org/article/PMC/PMC7508979)).
7. **Egocentryczny zapis spowalnia naukę zadania treningowego**, choć poprawia test ([P7](https://arxiv.org/abs/1910.00571)).
8. **Sloty obiektowe**: slot merging w bałaganie; kompromis K między OOD a wynikiem w rozkładzie ([P8](https://arxiv.org/abs/2601.21416)).
9. **Całkowanie ścieżki dryfuje** u zwierząt i ludzi; bez kotwic mapa się rozjeżdża ([N15](https://doi.org/10.1016/j.neuron.2015.03.039), N18).
10. **Preplay** jest metodologicznie sporny (z pamięci, niezweryfikowane w tej rundzie).

## Niespójności i sprzeczności

- **Między pracami o akcjach względnych:** P10 („delta konsekwentnie lepsze od absolutnych”) vs P9 („delta gorsze od absolutnych o 2,9 pp”). Pogodzenie: P10 rozróżnia delta *chunk-wise* (lepsze) i *step-wise* (znacząco gorsze), a P9 „relative trajectory” ≈ chunk-wise. Słowo „delta” znaczy w tych pracach różne rzeczy — teza musi nazwać wariant.
- **Propriocepcja:** P9 — usunięcie propriocepcji (ostrzejsza niezmienniczość) **obniża** wynik; P11 — usunięcie stanu **podnosi** przeniesienie 0→85%. Różnica w ocenie: P9 mierzy głównie w rozkładzie MimicGen, P11 — przeniesienie na nowe położenia; oraz P11 wymaga dwóch szerokokątnych kamer na nadgarstku („pełna obserwacja”). Wniosek: bezwzględny stan pomaga w rozkładzie i szkodzi poza nim — klasyczny kompromis skrótu.
- **Emergencja vs krytyka:** Cueva & Wei, Banino („siatki powstają naturalnie z całkowania”) vs P1 (tylko przy wybranych celach/regularyzacji) vs P13 (ta sama grupa co P1: powstają z samonadzoru — ale ze stratami zaprojektowanymi normatywnie) vs TEM (powstają z przewidywania wielu środowisk). Wspólny mianownik: **kod zależy od celu i ograniczeń, nie od samego zadania ruchowego**.
- **„Pożytek w dół”**: Banino — siatki dają lepszą nawigację i skróty; P1 — cel dający siatki nie poprawia samego całkowania. Nie ma w źródłach testu: dwa integratory o równej dokładności, jeden z siatkami, drugi bez → przeniesienie.
- **„Cognitive map” w neuronauce vs ML:** w neuronauce (Tolman; Behrens N12; TEM N13) = **struktura relacji** pozwalająca na wnioskowanie o nieprzebytych drogach i skróty, z oddzieleniem struktury od bodźców; w ML/LLM (P21, P22) = dowolny wewnętrzny model świata oceniany po przewidywaniach lub po przechodzeniu grafu opisanego tekstem; w robotyce — często po prostu mapa metryczna (SLAM, por. P20). Te same słowa, różne kryteria: model może „mieć mapę” w sensie ML (dobre przewidywanie) i nie mieć jej w sensie Tolmana (P21).
- **„Bez współrzędnych” vs kod siatkowy:** T30 kontrastuje „przestrzennie” z „XY”, ale najbardziej znany kod przestrzenny mózgu (siatki) jest **metryczny i działa jak układ współrzędnych** (okresowy, wielomodułowy, z całkowaniem wektorów). Różnica jest w formie (rozproszona, okresowa, z korekcją błędów), nie w braku metryki.
- **Ego vs allo:** P7, P9, P11 pokazują zysk z zapisu egocentrycznego, a mapa hipokampa (dająca skróty, N17, N13) jest allocentryczna; EBC (N3) i gain fields (N9) to pomosty. T30 łączy „względem ciała” i „populację komórek miejsca” w jedną tezę — w biologii to dwa różne układy, które się uzupełniają.
- **Skala:** komórki granic utrzymują strojenie w pokojach innej wielkości (N8), DMP i EquiBot skalują ruch z konstrukcji, a u ludzi pisanie stopą daje większy produkt (N19, snippet) i fizyka manipulacji się nie skaluje (P2) — „przeniesienie na rozmiar” jest geometrycznie łatwe, dynamicznie nie.
- **Wielkość efektu przenoszenia struktury:** modele (TEM, CSCG) — zero-shot/1 wizyta na miejsce; ludzie (N14) — +4 pp. Możliwa przyczyna: w modelach struktura testowa jest identyczna z treningową.

## Luki i kandydaci na tezy

Każda teza: uzasadnienie → dokładne zapytania użyte w tej rundzie → jednozdaniowy tani test (NIE uruchamiany). Środowiska testowe zgodnie z korektą właściciela: małe symulowane światy (siatka 2D, nawigacja ciągła), proste sięganie/przesuwanie w symulacji 2D, abstrakcyjne zadania relacyjne; ramię SO-101 najwyżej jako opcja.

**T30 (doprecyzowana).** *Przy tej samej liczbie danych polityka, której wejście i wyjście są zapisane względem agenta i celu (wektor agent→cel, akcja względna fragmentami), przenosi się bez dodatkowych prób na przesunięcia, obroty i skalowanie zadania, a polityka na bezwzględnym XY nie; dodanie bezwzględnego XY do wejścia względnego obniża przeniesienie (skrót).*
- Uzasadnienie: P9 (+5,9/+7,4 pp, −11,1 pp), P10 (>13 000 przebiegów), P11 (0→85%, 6→64% i efekt skrótu), P7 (p<0,05), P5, P2–P4; ograniczenia P9 (delta step-wise), P16 (niepoprawna symetria).
- Zapytania: WebSearch „absolute vs relative action representation imitation learning generalization unseen positions ablation”; „"A Practical Guide for Incorporating Symmetry in Diffusion Policy" relative trajectory eye-in-hand”; „EquiBot SIM(3)-equivariant diffusion policy scale generalization”; arXiv HTML 2505.13431, 2602.23408, 2509.18644, 2407.01479, 2407.01812; arXiv PDF 1910.00571, 2010.14406, 2202.09468.
- Test: w symulacji 2D (punkt lub ramię 2-członowe sięga/pcha klocek do celu) wytrenuj z 50 epizodów w jednej ćwiartce trzy wersje (XY, względna, względna+XY) i zmierz sukces bez douczania w pozostałych ćwiartkach, po obrocie o 90° i skali 2× — teza upada, jeśli wersja względna nie ma przewagi ≥20 pp nad XY albo jeśli względna+XY nie jest gorsza od względnej.

**T30b (prośba właściciela: „myśleć o przestrzeni — gdzie jestem, w tym miejscu”).** *Uczeń, który musi przewidywać „gdzie będę (co zobaczę), jeśli zrobię X”, i ma oddzielony moduł struktury (jak akcje zmieniają położenie) od modułu wyglądu/pamięci, uczy się nowego środowiska o tej samej strukturze po ~1 wizycie na miejsce (a nie na połączenie), wnioskuje poprawnie o nieprzebytych połączeniach i planuje skróty bez prób — tak samo w świecie nawigacyjnym i w abstrakcyjnej przestrzeni relacyjnej.*
- Uzasadnienie: TEM („performance tracks nodes visited, not edges”, zero-shot przy pierwszym powrocie nową krawędzią, wnioskowanie przechodnie) — N13; CSCG (schemat przyspiesza naukę, nauczony gdy każde miejsce odwiedzone raz, skróty przez nieodwiedzone miejsca) — P19; ludzie +4 pp — N14; ostrzeżenie: dobre przewidywanie ≠ spójna mapa — P21, P22; samolokalizacja wymaga kotwic — N15, N16; sekwencje do celu dla nowych par start–cel — N17.
- Zapytania: Europe PMC TITLE „The Tolman-Eichenbaum Machine: Unifying Space and Relational Memory”, „Clone-structured graph representations enable flexible learning…”, „Transferring structural knowledge across cognitive maps in humans and models”, „Environmental boundaries as an error correction mechanism for grid cells”, „Hippocampal place-cell sequences depict future paths to remembered goals”, „Automated construction of cognitive maps with visual predictive coding”; WebSearch „Vafa evaluating world model implicit generative model Manhattan map incoherent; CogEval cognitive maps LLM planning”, „Pfeiffer Foster 2013 place-cell sequences future paths goal percentage…”.
- Test (min. dwa rodzaje środowisk): (a) siatka 2D 5×5–9×9 z losowymi teksturami pól (nowe tekstury w każdym środowisku, ta sama topologia) i (b) abstrakcyjna przestrzeń relacyjna (np. hierarchia/linia porządku 7 elementów z akcjami „wyżej/niżej” albo 2D przestrzeń cech z akcjami zmieniającymi jedną cechę), opcjonalnie (c) przestrzeń stawów symulowanego ramienia 2-DoF z dyskretnymi krokami — porównaj ucznia z oddzieloną strukturą (TEM/CSCG-podobny) z LSTM bez rozdziału przy tej samej liczbie kroków: teza upada, jeśli po odwiedzeniu wszystkich miejsc nowego środowiska trafność przewidywania na **nieprzebytych** połączeniach nie jest wyraźnie powyżej przypadku albo liczba kroków do 90% trafności nie spada co najmniej 2× względem nauki od zera w obu środowiskach (a) i (b).

**T30c (samolokalizacja z kotwicą).** *Wyuczony integrator ruchów własnych dryfuje proporcjonalnie do czasu/drogi od ostatniej kotwicy, a rzadkie obserwacje kotwic (granica, punkt orientacyjny) wystarczają, by zapis względny dorównał bezwzględnemu w precyzji; bez kotwic zapis względny przegrywa na długich epizodach.*
- Uzasadnienie: N15 (dryf, korekta kierunkowa), N16 (przejście fazowe), N18 (błąd rośnie z drogą), P9 (step-wise delta), P10 (chunk-wise).
- Zapytania: WebSearch „path integration error accumulates distance desert ant Cataglyphis homing error percent human triangle completion”; Europe PMC TITLE „Principles governing the integration of landmark and self-motion cues…”.
- Test: w ciągłej arenie 2D RNN dostaje prędkości i co N kroków (N ∈ {∞, 50, 10}) obserwację granicy; zmierz błąd pozycji vs czas od kotwicy — teza upada, jeśli błąd nie rośnie z czasem od kotwicy albo jeśli kotwica co 50 kroków nie obniża błędu końcowego o ≥50%.

**T30d (kod metryczny, nie „wygląd siatki”, przewiduje przeniesienie).** *Spośród sieci o równej dokładności całkowania ścieżki przeniesienie na większą arenę bez douczania lepiej przewiduje miara izometrii konforemnej kodu (lokalne odległości w przestrzeni neuronów ∝ odległościom fizycznym) niż wskaźnik „gridness”.*
- Uzasadnienie: P1 (siatki ≠ lepsze całkowanie), P14 (izometria konforemna), N6 (pożytek w dół), N5 (precyzja kodu okresowego).
- Zapytania: WebSearch „grid cells emerge deep learning path integration critique 2024 2025 conformal isometry”, „Schaeffer self-supervised learning representations for space multi-modular grid cells NeurIPS 2023”; arXiv HTML 2312.03954.
- Test: wytrenuj ~30 małych RNN-integratorów z różnymi regularyzacjami w arenie 1×1, zmierz gridness, izometrię konforemną i błąd w arenie 2×2 — teza upada, jeśli korelacja błędu z izometrią nie jest wyraźnie silniejsza niż z gridness.

**T30e (kod mieszany > czysto względny, gdy zadanie zależy od kontekstu bezwzględnego).** *Gdy część zadania zależy od bezwzględnego miejsca (np. „nie wyjeżdżaj poza strefę”, „wróć do bazy”), populacja łącząca względne i bezwzględne (gain-field/funkcje bazowe) bije zarówno czysto względny, jak i czysto bezwzględny zapis na przeniesieniu.*
- Uzasadnienie: N9 (gain fields, funkcje bazowe), P9 (propriocepcja łamie symetrię, ale pomaga), P16 (niepoprawna symetria szkodzi), P10 (kompromis stabilność/uogólnianie).
- Zapytania: Europe PMC TITLE „Computational approaches to sensorimotor transformations”, „A back-propagation programmed network that simulates response properties of a subset of posterior parietal neurons”, „Coding of visual space by premotor neurons”.
- Test: w świecie 2D z celem ruchomym i stałą strefą zakazaną porównaj trzy kody wejścia przy przesunięciu celu do nowej części areny — teza upada, jeśli kod mieszany nie jest najlepszy w ≥2 z 3 przekształceń.

**T27-warunek (czy uczący się system sam wytworzy zapis przestrzenny).** *Reprezentacja oddająca metrykę przestrzeni powstaje z samego przewidywania sensomotorycznego tylko wtedy, gdy eksploracja zawiera ruchy otoczenia względem czujnika (warunek II Laflaquière & Ortiz); w statycznym świecie powstaje tylko topologia — i tylko metryczna wersja daje przeniesienie na nowe położenia.*
- Uzasadnienie: P15, P20, N13; kontra P1 (kod zależy od celu).
- Zapytania: arXiv PDF 1906.01401; Europe PMC TITLE „Automated construction of cognitive maps with visual predictive coding”.
- Test: agent w siatce 2D uczony przewidywać obserwację po akcji, w wariantach „świat statyczny” vs „świat losowo przesuwany między epizodami”; zmierz korelację odległości w przestrzeni ukrytej z odległościami prawdziwymi i sukces dojścia do celu w nowych położeniach — teza upada, jeśli oba warianty dają podobną korelację metryczną (różnica <0,1) lub podobne przeniesienie.

**T30f („podróż w myślach” po mapie zamiast prób).** *Agent, który planuje przez symulację w wyuczonej mapie przejść, osiąga nowe pary start–cel i skróty bez dodatkowych epizodów, a agent bez mapy (model-free) wymaga nowych prób; przewaga znika, gdy mapa jest lokalnie dobra, ale globalnie niespójna.*
- Uzasadnienie: N17 (sekwencje do celu dla nowych par), P19 (skróty przez nieodwiedzone miejsca), N6 (skróty), P21 (niespójne mapy). (Replay/planowanie ogólnie — inny wątek; tu tylko mapa przestrzenna.)
- Zapytania: Europe PMC TITLE „Neural ensembles in CA3 transiently encode paths forward of the animal at a decision point”, „Preplay of future place cell sequences by hippocampal cellular assemblies”, „Hippocampal place-cell sequences depict future paths to remembered goals”.
- Test: w siatce 2D z przeszkodami porównaj planowanie BFS w wyuczonym modelu przejść z polityką Q-learning na 20 nowych parach start–cel po zamknięciu jednego przejścia — teza upada, jeśli agent z mapą nie osiąga ≥80% sukcesu bez prób, gdy model-free < 30%.

**Luki ogólne (bez tez):**
- Brak w tej rundzie liczb z: EquiBot (tabele skali), TEM i CSCG (ryciny), Pfeiffer & Foster (odsetki zdarzeń), Hardcastle (dryf), Høydal (odsetek OVC), Constantinescu (wielkość efektu).
- Nie znalazłem pracy porównującej bezpośrednio kod populacyjny typu place-cell/RBF z wejściem skalarnym XY pod kątem przeniesienia na nowe położenia w RL — to najtańsza i najbardziej bezpośrednia luka dla „populacji komórek miejsca” z T30 (zapytania: brak trafień w ramach przeszukanych tematów; nie szukałem osobno „Fourier features RL extrapolation” — do następnej rundy).
- Brak niezależnej replikacji wyników slotów obiektowych (P8) i State-free Policy (P11).
- Odpowiedź Sorschera i in. na NFL — nieczytana.
