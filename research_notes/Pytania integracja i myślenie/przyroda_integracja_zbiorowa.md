# Przyroda: integracja części w jedno „indywiduum" i zbiorowe rozwiązywanie problemów bez centralnego mózgu (stan na 2026-12-05)

Cel: materiał do tezy T26 („dwa modele — pytający i generujący pomysły — uczą się współpracy tak ściśle, że zachowują się jak jeden rozwijający się umysł"). Notatki wyciągają WARUNKI i MECHANIZMY z przyrody z liczbami i eksperymentami oraz oceniają, czy istnieje rygorystyczny odpowiednik w uczeniu maszynowym (ML). Tylko literatura, żadnych eksperymentów.

Legenda głębokości czytania (przy każdym źródle):
- **[PEŁNY TEKST]** – czytany pełny tekst (przefiltrowany po słowach kluczowych: abstrakt + akapity z wynikami/ograniczeniami).
- **[ABSTRAKT]** – czytany tylko abstrakt (Europe PMC / arXiv).
- **[SNIPPET]** – tylko fragment z wyników wyszukiwarki (najniższa pewność).
- **[NIEZWERYFIKOWANE]** – liczba z pamięci, niepotwierdzona w tej sesji.

Uwaga techniczna: pełne teksty PNAS i części starszych prac Royal Society w Europe PMC zwracały błąd 500 (nie należą do licencji OA), więc tam opieram się na abstraktach.

---

## 1. Przejścia ewolucyjne w indywidualności (ETI): kiedy osobne jednostki stają się jednym indywiduum?

### Takeaway
Przejście przebiega w dwóch krokach — (1) powstaje kooperująca grupa, (2) grupa przekształca się w zintegrowaną całość — i wymaga współpracy, podziału pracy, komunikacji, wzajemnej zależności oraz znikomego konfliktu wewnątrz grupy; w eksperymentach (snowflake yeast) kluczowe okazały się klonalność (wąskie gardło „jedna komórka → nowa grupa"), selekcja na poziomie grupy narzucona z zewnątrz i fizyczne „sklejenie" losów, a nie wyrafinowane mechanizmy tłumienia konfliktu. Najbliższy formalny most do ML to „evolutionary connectionism" (Watson i in.): warunki ETI = warunki uczenia funkcji nierozkładalnych (non-decomposable), ale jest to hipoteza bez twardego testu ilościowego.

### Cited Findings
- **West, Fisher, Gardner, Kiers 2015, „Major evolutionary transitions in individuality", PNAS 112:10112, PMC4547252** [ABSTRAKT; pełny tekst niedostępny – błąd 500]: przejście rozbijają na dwa kroki: „formation of a cooperative group and the transformation of that group into an integrated entity"; kroki te wymagają „cooperation, division of labor, communication, mutual dependence, and negligible within-group conflict"; powtarzalną rolę grały warunki ekologiczne i SPOSÓB tworzenia grup (klonalny/„fraternal" vs. „egalitarian"), natomiast „within-group kin discrimination and mechanisms to actively repress competition" odegrały rolę MNIEJSZĄ w wielu kluczowych punktach — [West et al. 2015](https://doi.org/10.1073/pnas.1421402112)
- **Ratcliff, Denison, Borrello, Travisano 2012, „Experimental evolution of multicellularity", PNAS 109:1595, PMC3277146** [ABSTRAKT]: drożdże S. cerevisiae selekcjonowane na szybkie opadanie (sedymentacja) szybko wyewoluowały „clustering genotypes" z nową historią życia: rozmnażanie przez wielokomórkowe propagule, faza juwenilna, zdeterminowany wzrost; klastry są „uniclonal, minimizing within-cluster genetic conflicts of interest"; prosty podział pracy pojawił się szybko — wyższy odsetek apoptozy, który zwiększa produkcję propagul (martwe komórki są „punktami złamania") — [Ratcliff et al. 2012](https://doi.org/10.1073/pnas.1115323109). Liczby z pamięci [NIEZWERYFIKOWANE]: 60 dni / 60 transferów selekcji, klastry we wszystkich 10 liniach.
- **Bozdag i in. 2023, „De novo evolution of macroscopic multicellularity", Nature, PMC10425966** (MuLTEE) [ABSTRAKT]: po 600 rundach selekcji na większy rozmiar linie beztlenowe stały się makroskopowe — ok. **2 × 10^4 razy większe** (skala mm) i ok. **10^4 razy bardziej wytrzymałe** mechanicznie, przy zachowaniu klonalnego cyklu życia; mechanizm: wydłużone komórki → splątanie gałęzi; linie konkurujące o niski poziom tlenu urosły tylko ok. **6×** — tlen ograniczał rozmiar — [Bozdag et al. 2023](https://doi.org/10.1038/s41586-023-06052-1)
- **Rainey 2023, „Major evolutionary transitions in individuality between humans and AI", Phil Trans R Soc B 378:20210408, PMC9869444** [PEŁNY TEKST, filtrowany]: kluczowa jest „heritable variance in fitness at higher levels" — może być NARZUCONA Z ZEWNĄTRZ („ecological scaffolding": np. maty mikrobiologiczne wokół rozstawionych trzcin, które są dyskretne, umierają i „rodzą się" przez rozproszenie); warunek dla symbiozy człowiek–AI: interakcje wpływające na dostosowanie muszą być dziedziczone razem; „Selection at the collective level will drive alignment of replicative fates and increase co-dependency, thus alleviating need for continual imposition of externally imposed scaffolds". Rak jako przykład konfliktu poziomów (komórka „wyłamuje się" z programu) — [Rainey 2023](https://doi.org/10.1098/rstb.2021.0408)
- **Watson, Levin, Buckley 2022, „Design for an individual: connectionist approaches to the evolutionary transitions in individuality", Front Ecol Evol 10:823588** [PEŁNY TEKST, filtrowany]: hipoteza: „the conditions necessary to evolve a new level of individuality are described by the conditions necessary to learn non-decomposable functions" (funkcje nieliniowo-separowalne, „deep model induction"); ETI to „the evolutionary equivalent of deep learning (i.e., multi-level model induction)"; podkreślają, że przejście musi być wyjaśnione selekcją „od dołu", jako „evolved or coevolved changes to relationships between existing evolutionary units – not as some kind of instantaneous jump in the unit of selection"; lista składników: kompartmentalizacja ograniczająca dobra publiczne, nieodwracalne zależności („from ecological trade to division of labour"), synchronizacja i centralizacja reprodukcji, wąskie gardło reprodukcyjne, sekwestracja linii płciowej — [Watson et al. 2022](https://doi.org/10.3389/fevo.2022.823588)
- **Moran & Sloan 2015, „The Hologenome Concept: Helpful or Hollow?", PLoS Biol, PMC4670207** [ABSTRAKT]: intymne, dawne i mutualistyczne związki z gospodarzem NIE dowodzą selekcji na rzecz gospodarza; podobieństwo mikrobiomów u spokrewnionych gospodarzy nie implikuje koewolucji; selekcja na poziomie „hologenomu" bywa, ale „should not be accepted as the null hypothesis" — [Moran & Sloan 2015](https://doi.org/10.1371/journal.pbio.1002311)
- **Ku, Martin i in. 2015, „Endosymbiotic gene transfer from prokaryotic pangenomes", PNAS, PMC4547308** [ABSTRAKT]: wniosek teorii endosymbiozy: z czasem „the majority of genes once present in the organelle genomes were relinquished to the chromosomes of the host (endosymbiotic gene transfer)" — to mechanizm nieodwracalnej zależności — [Ku et al. 2015](https://doi.org/10.1073/pnas.1421385112). Liczby z pamięci [NIEZWERYFIKOWANE]: ludzki mtDNA koduje 13 białek (37 genów), mitochondrialny proteom ~1000–1500 białek jest kodowany w jądrze; Martin i in. 2002 szacowali ~18% genów jądrowych Arabidopsis pochodzenia sinicowego.

### Inferences
- Lista warunków ETI przekłada się na parę uczących się modeli następująco (moje mapowanie, nie z literatury): **wspólna nagroda** ≈ wyrównanie interesów (ale West 2015 sugeruje, że wspólny los rozmnażania — klonalność/wąskie gardło — był ważniejszy niż „policja"); **jeden model nie działa bez drugiego** ≈ wzajemna zależność / transfer genów do gospodarza (nieodwracalność!); **wąskie gardło informacyjne** ≈ jednokomórkowe wąskie gardło (bottleneck) synchronizujące „genotyp" obu części; **dziedziczenie razem** (Rainey) ≈ wspólne checkpointy/wspólna selekcja par zamiast osobnej selekcji modeli.
- W snowflake yeast podział pracy (apoptoza) pojawił się jako produkt selekcji na poziomie GRUPY narzuconej z zewnątrz (sedymentacja). Analogia ML: zewnętrzne kryterium oceniające parę jako całość (np. wynik końcowy pary), a nie każdego członka osobno.
- Endosymbioza pokazuje kierunek: integracja = przeniesienie „kodu" z partnera do gospodarza aż do utraty autonomii partnera. W ML odpowiada temu destylacja jednego modelu w drugi — co może ZNOSIĆ parę zamiast ją integrować (ryzyko, że „jeden umysł" to po prostu jeden model).

### Gaps
- Brak ilościowego testu hipotezy Watsona (warunki ETI = warunki uczenia funkcji nierozkładalnych) — nie znalazłem eksperymentu, który mierzyłby to na sieciach.
- Pełne teksty West 2015 i Ratcliff 2012 niedostępne (PNAS poza licencją OA w Europe PMC); liczby szczegółowe niezweryfikowane.
- Volvocine algae (Michod: soma/germ, próg rozmiaru ~ kilkadziesiąt–kilkaset komórek) — nie sprawdzone w tej sesji.

---

## 2. Rozproszone ciało z centralnym mózgiem: ośmiornica

### Takeaway
U Octopus vulgaris tylko ok. 1/3 neuronów tworzy CNS, reszta jest w PNS (głównie w ramionach); ramię odcięte od mózgu wykonuje niemal normalny ruch wyciągnięcia (lokalny program motoryczny), ale mózg potrafi nauczyć się sterować pojedynczym ramieniem do celu, używając zarówno wzroku, jak i informacji dotykowej/proprioceptywnej z ramienia — podział: centrum wybiera cel i uczy się z nagrody, peryferia realizują parametryzowane prymitywy ruchowe.

### Cited Findings
- **Sumbre, Gutfreund, Fiorito, Flash, Hochner 2001, „Control of octopus arm extension by a peripheral motor program", Science** [ABSTRAKT]: wyciągnięcie ramienia można wywołać mechanicznie lub elektrycznie w ramionach, których połączenie z mózgiem PRZECIĘTO; kinematyka „almost identical to normal behavior" → „the basic motor program for voluntary movement is embedded within the neural circuitry of the arm itself" — [Sumbre et al. 2001](https://doi.org/10.1126/science.1060976)
- **Gutnick, Byrne, Hochner, Kuba 2011, „Octopus vulgaris uses visual information to determine the location of its arm", Curr Biol** [ABSTRAKT]: wcześniej ośmiornice „consistently fail in operant tasks" wymagających połączenia nagrody z położeniem ramienia; brak wyraźnej somatotopii w wyższych ośrodkach motorycznych; w labiryncie trójwyborowym ośmiornica nauczyła się prowadzić JEDNO ramię do wizualnie oznaczonego celu — [Gutnick et al. 2011](https://doi.org/10.1016/j.cub.2011.01.052)
- **Gutnick, Zullo, Hochner, Kuba 2020, „Use of Peripheral Sensory Information for Central Nervous Control of Arm Movement by Octopus vulgaris", Curr Biol** [ABSTRAKT]: „only one third of the neurons constitute the CNS, while the rest are located in an elaborate PNS"; dwuwyborowe labirynty dla pojedynczego ramienia: CNS używa informacji o ruchu ramienia i dotyku do zadań wyuczonych operantnie; wniosek: ramiona mają „great capacity to act independently" ale „are also subject to central control" — [Gutnick et al. 2020](https://doi.org/10.1016/j.cub.2020.08.037)
- **Hochner i in. 2023, „Embodied mechanisms of motor control in the octopus", Curr Biol (minireview)** [ABSTRAKT]: ~30 lat badań; wyższe ośrodki motoryczne sterują kończynami o ogromnej liczbie stopni swobody „without using body-part maps" (brak somatotopii jak u kręgowców); kontrola „embodied" w morfologii — [Hochner et al. 2023](https://doi.org/10.1016/j.cub.2023.09.008)
- Liczby popularne [NIEZWERYFIKOWANE w tej sesji]: ~500 mln neuronów łącznie, ~2/3 w ramionach (szacunki Younga 1971); „fetching" (przenoszenie pokarmu do pyska) przez quasi-staw z trzema segmentami (Sumbre i in. 2005/2006).

### Inferences
- Podział pracy u ośmiornicy: **centrum = wybór celu + uczenie z nagrody + integracja wzroku; peryferia = gotowe, szybkie prymitywy ruchowe**. To odpowiada hierarchicznemu RL (high-level policy wybiera cel/opcję, low-level controller go realizuje). Ważne: kanał „w górę" (proprioceptywny) istnieje, ale jest ubogi — centrum nie ma mapy ciała.
- Dla T26: model „pytający" mógłby być odpowiednikiem centrum (wybór celu, nagroda), a model „generujący" — ramion (szybkie lokalne generowanie). Ośmiornica sugeruje, że integracja nie wymaga pełnej reprezentacji jednego modelu w drugim (brak somatotopii), wystarcza wąski kanał celu i informacji zwrotnej.

### Gaps
- Nie zweryfikowałem liczb neuronów ani prac o komunikacji ramię–ramię (interbrachial commissure) z pełnego tekstu.

---
