# Odkrywanie i „łączenie kropek”: analogia, kombinacja odległej wiedzy, anomalie, odkrywanie z literatury — u ludzi i w maszynach; wiarygodność ocen nowości (stan na 2026-12-05)

Wątek B2 rundy „Pytania, integracja i myślenie”. Tylko literatura; nic nie uruchamiano.
Legenda głębokości czytania: **[FT]** = przeczytany pełny tekst (wyfiltrowane fragmenty: abstrakt + akapity z wynikami/ograniczeniami), **[ABS]** = tylko abstrakt, **[SN]** = tylko fragment z wyszukiwarki (search snippet; liczby z niego oznaczone „(SN)”), **[PAM]** = z pamięci, NIEZWERYFIKOWANE — nie opierać na tym tez.
Statystyka czytania: 51 kart źródeł; 11 przeczytanych w pełnym tekście [FT] (K3, K4, K5, K10, K11, K14, K18, K19, K23, K24, K41), ok. 14 tylko abstrakt [ABS], reszta snippet [SN]. Struktura: Q1–Q6 (Takeaway / Cited Findings / Inferences / Gaps) → 2 tabele → karty źródeł K1–K51 → słowa kluczowe → wyniki negatywne → niespójności → luki i tezy T-B2-1…7.
Wcześniejsze ustalenia projektu (nie badane ponownie): pomysły LLM oceniane jako bardziej nowe przed wykonaniem, przewaga znika/odwraca się po wykonaniu; 24% ocenianych dokumentów badawczych AI to plagiat-podobne; niezależna kontrola: 42% eksperymentów „AI Scientist” nie powiodło się.

## Q1. Jak naukowcy faktycznie znajdują pomysły: analogie, anomalie, strong inference, nieudane przewidywania

### Takeaway
Obserwacje „in vivo” (Dunbar) wskazują, że pomysły rodzą się głównie z **nieoczekiwanych wyników omawianych w grupie** oraz z analogii, w większości bliskich. Odległe analogie służą głównie do tłumaczenia innym. Pierwszą reakcją na anomalię jest podejrzenie błędu metody; teoria zmienia się dopiero po powtórzeniu się wzorca. Kuhn opisuje to samo na skalę dziedzin: anomalia jest widoczna tylko na tle precyzyjnego modelu oczekiwań. Strong inference (Platt) to retoryka bez danych ilościowych o przyspieszeniu postępu.

### Cited Findings
- Do 15 analogii w godzinnym spotkaniu laboratorium; laboratoria bardziej udane używały więcej analogii (SN) — [SERC: How Scientists Build Models](https://serc.carleton.edu/resources/37408.html); [ATD summary](https://www.td.org/insights/where-do-new-ideas-come-from)
- „Ponad połowa” omawianych eksperymentów dawała wyniki nieoczekiwane; najpierw wyjaśnienia metodologiczne i nowe eksperymenty, teoria dopiero gdy nieoczekiwane wyniki tworzą wzór (SN, streszczenia wtórne) — [ATD](https://www.td.org/insights/where-do-new-ideas-come-from); [xcorr summary of Dunbar 1995](https://xcorr.net/2014/03/01/how-real-science-labs-work/)
- Zmiana pojęciowa zachodzi, gdy wynik jest zaskakujący, badacz uznaje, że nie wynika z błędu, a grupa kwestionuje interpretację; różnorodność wiedzy w grupie sprzyja analogiom (SN) — [xcorr](https://xcorr.net/2014/03/01/how-real-science-labs-work/)
- „Discovery commences with the awareness of anomaly”; „The more precise and far-reaching that paradigm is, the more sensitive an indicator it provides of anomaly” — [Kuhn 1962, rozdz. 6 (fragmenty)](https://home.csulb.edu/~cwallis/382/readings/690/Kuhn/kuhn.structure.pt4.pdf)
- Peirce/abdukcja: zaskoczenie (naruszenie oczekiwań dziedziny) jest punktem wyjścia nowych hipotez; operacjonalizacja jako surprisal w modelu hipergrafu — [Shi & Evans 2023](https://europepmc.org/article/PMC/PMC10039062)
- Strong inference: krytyka — przeceniony zasięg stosowania, pominięcie formułowania problemu, Quine–Duhem, ignorowanie serendipity, brak kryterium stopu — [O'Donohue & Buchanan 2001](https://cornerstone.lib.mnsu.edu/psyc_fac_pubs/37); „traktat inspiracyjny… siła głównie retoryczna” — [Davis 2006](https://muse.jhu.edu/article/195996)
- Adversarial test dwóch teorii z prerejestrowanymi przewidywaniami: żadna nie wygrała; nieudane przewidywania obu ujawnione; poparcie teorii zależy od wyborów metodologicznych — [COGITATE 2025](https://pubmed.ncbi.nlm.nih.gov/40307561/)

### Inferences
- Dla T26: „pytający” uczy się najlepiej z **błędów przewidywania drugiego modelu**, ale tylko wtedy, gdy oba mają precyzyjne oczekiwania (Kuhn). Słaby model predykcyjny nie generuje użytecznych anomalii.
- Kolejność Dunbara (najpierw „czy to błąd?”, potem „czy to wzór?”, dopiero potem nowa teoria) to gotowa reguła filtrowania zaskoczeń w systemie odkrywającym. Bez niej nagroda za zaskoczenie premiuje błędy (por. AutoDiscovery: ryzyko „spurious findings”, K11).
- Grupa, w której ktoś kwestionuje interpretację, jest w danych Dunbara warunkiem zmiany pojęciowej. To argument za drugim modelem w roli krytyka, a nie tylko generatora.

### Gaps
- Nie zweryfikowałem liczb Dunbara (odsetki analogii lokalnych/regionalnych/odległych, odsetek wyników nieoczekiwanych); PDF-y oryginałów były zablokowane. Nie używać liczb [PAM].
- Nie znalazłem żadnego badania ilościowego, że strong inference przyspiesza postęp dziedziny (ani że nie przyspiesza).
- Nie znalazłem danych o tym, jak często nieudane przewidywania prowadzą do odkryć, a jak często do porzucenia kierunku.

## Q2. Skąd pochodzą przełomowe prace (ilościowo): kombinacje, zakłócenie, ciężar wiedzy, zespoły

### Takeaway
Prace o największym wpływie łączą **konwencjonalny rdzeń z niewielką domieszką nietypowych kombinacji**. Zaskakujące kombinacje (treść × kontekst) wiążą się z 2–5× większą szansą na „hit”, a często wnoszą je outsiderzy z odległych dziedzin. Teza o spadku „zakłócenia” nauki jest **sporna** (artefakty danych, citation inflation; autorzy odpowiadają, że spadek jest odporny). Wskaźniki bibliometryczne „nowości” tylko słabo albo wcale nie zgadzają się z oceną ekspertów.

### Cited Findings
- 17,9 mln prac: wysoka konwencjonalność + wysoka nowość ogona → 9,11 hitów (top 5%) na 100 prac vs tło 5/100; niskie w obu → 2,05/100; zespoły o 37,7% częściej wstawiają nowe kombinacje (SN) — [Uzzi i in. 2013](https://www.kellogg.northwestern.edu/faculty/jones-ben/htm/atypical_combinations_and_scientific_impact.pdf)
- Biomedycyna: najbardziej zaskakujące kombinacje kontekstów ~4× częściej hitem (top 10%), treści ~2×, oba ~5×; patenty ~2×; przyszłe kombinacje przewidywalne (AUC 0,83–0,99) → badacze „wędrują lokalnie”; zaskoczenia częściej od outsiderów publikujących dla odległej dziedziny [FT] — [Shi & Evans 2023](https://europepmc.org/article/PMC/PMC10039062)
- Nowe prace (kombinacje czasopism pierwszy raz w historii) częściej w top 1% w długim okresie, ale z opóźnionym uznaniem, w czasopismach o niższym IF i z wyższą wariancją (SN) — [Wang, Veugelers, Stephan 2017](https://www.nber.org/papers/w22180)
- Spadek CD (45 mln prac, 3,9 mln patentów) — wg Holst i in. wynika z rekordów z zerową liczbą referencji, ukrytych przez błąd seaborn 0.11.2; po ich wyłączeniu spadek dla prac znika [FT] — [Holst i in. 2024](https://arxiv.org/abs/2402.14583)
- Spadek CD jako artefakt citation inflation (dłuższe bibliografie, autocytowania); CD nie nadaje się do porównań międzyokresowych ani korelacji z wielkością zespołu [FT] — [Petersen i in.](https://arxiv.org/abs/2306.01949)
- Odpowiedź: na danych i kryteriach krytyków spadek nadal istotny (p<0,001) i duży; dane krytyków zawierają ≥2,8 mln edytoriali/nekrologów/komentarzy i 1,5 mln książek [FT] — [Park, Leahey, Funk i in. 2025](https://arxiv.org/abs/2503.00184)
- Małe zespoły zakłócają, duże rozwijają (>65 mln prac/patentów/software; efekt u tych samych osób zmieniających wielkość zespołu) (SN) — [Wu, Wang, Evans 2019](https://ideas.repec.org/a/nat/nature/v566y2019i7744d10.1038_s41586-019-0941-9.html)
- Wiek przy pierwszym wynalazku, specjalizacja i zespołowość rosną w czasie (ciężar wiedzy) (SN) — [Jones 2009](https://www.nber.org/papers/w11360)
- Wskaźnik nowości U (Uzzi): +1 SD → +7,47% tagów „new finding” od ekspertów F1000; wskaźnik W (Wang i in.) bez trafności zbieżnej [ABS] — [Bornmann i in. 2019](https://arxiv.org/abs/1910.03233)
- Indeksy zakłócenia: trafność zbieżna „nie w pełni rozstrzygająca”; DI5 nieco lepszy od DI1; dla tagu „new finding” współczynniki ujemne (SN, do weryfikacji) — [Bornmann i in. 2020](https://arxiv.org/abs/1911.08775); [Leibel & Bornmann](https://arxiv.org/abs/2308.02383)

### Inferences
- Wzorzec „rdzeń + ogon” (Uzzi) i wzorzec „zaskoczenie względem przewidywań dziedziny” (Shi & Evans) to dwa operacyjne kandydaty na nagrodę dla pytającego modelu: niska wartość średnia dystansu i wysoki ogon. Obie miary są mierzone względem modelu oczekiwań, nie absolutnie.
- Ponieważ nowość ma opóźnione uznanie (Wang i in.), każda szybka ocena (cytowania po 2–3 latach, natychmiastowa ocena ekspertów lub LLM) **systematycznie zaniża** wartość pomysłów naprawdę nowych. Ocena systemu generującego pomysły na krótkim horyzoncie będzie premiować bliskie kombinacje.
- Ze sporu o CD wynika lekcja metodologiczna dla projektu: wielki wniosek może wisieć na jednym artefakcie danych (rekordy z 0 referencji) i jednym błędzie wykresu. Robustness checks autorów go nie wykryły.

### Gaps
- Wszystkie te miary dotyczą wpływu (cytowań), nie prawdziwości ani użyteczności. Nie znalazłem prac łączących „atypical combinations” z replikowalnością.
- Brak badań przyczynowych (eksperymentów), czy wprowadzenie odległej kombinacji POWODUJE wpływ.

## Q3. Analogia i twórczość: structure-mapping, problem dostępu, bliskie vs dalekie, inkubacja, miary

### Takeaway
Wąskim gardłem jest **przywołanie (access)**, a nie mapowanie. Ludzie rzadko spontanicznie używają strukturalnego analogu (~8% w jednym eksperymencie), a po prostej podpowiedzi robi to większość (~75–92%; liczby z cytowań wtórnych, rozbieżne). W danych z realnego projektowania **bliższe źródła inspiracji dawały lepsze pomysły** niż dalekie, wbrew popularnej tezie. Inkubacja ma mały–średni efekt (d≈0,29). Testy DT i RAT to słabe proxy realnej twórczości.

### Cited Findings
- Bez podpowiedzi ~8% rozwiązań analogicznych; z ogólną podpowiedzią ~75% (Reed i in. 1990) albo 92% (cytowane przez Ormerod 2003) — liczby rozbieżne między źródłami wtórnymi (SN) — [Gick & Holyoak 1980](https://deepblue.lib.umich.edu/handle/2027.42/23210)
- OpenIDEO: odwrotna zależność między dystansem pojęciowym źródeł a twórczością, odporna w różnych źródłach; bliskie źródła → częściej shortlista ekspertów (SN) — [Chan, Dow, Schunn 2015](https://www.lrdc.pitt.edu/Schunn/papers/Chan-Dow-Schun-desstudies-nearfar-inpress.pdf)
- SciMuse: dystans semantyczny do proponowanego współpracownika koreluje ujemnie z oceną zainteresowania (ρ=−0,223); zmieszane z bliskością do własnej dziedziny [FT] — [Gu & Krenn](https://arxiv.org/abs/2405.17044)
- 117 badań, d≈0,29; dłuższe przygotowanie → większy efekt; wymagające zadanie w przerwie → mniejszy (SN) — [Sio & Ormerod 2009](https://pubmed.ncbi.nlm.nih.gov/19210055/)
- SME: mapowanie strukturalne wielomianowe; ograniczenia wczesnej wersji — małe analogie, ręcznie kodowane reprezentacje, brak integracji (SN) — [Forbus i in. 2017](https://groups.psych.northwestern.edu/gentner/papers/ForbusFergusonLovett&Gentner_2017.pdf); spór o reprezentację z Copycat (high-level perception) — [Forbus, Gentner, Markman 1998](https://qrg.northwestern.edu/papers/Files/chalmers/response-Chalmers-et-al-JETAI.html)
- LLM: na kontrfaktycznych wariantach zadań analogii ludzie pozostają wysoko, GPT spadają ostro [ABS] — [Lewis & Mitchell 2024](https://arxiv.org/abs/2402.08955)
- IQ–DT r=0,174; DT „umiarkowanie–silnie” koreluje z osiągnięciami twórczymi wg jednej meta-analizy; zarzuty braku trafności kryterialnej (SN) — [przegląd wyników wyszukiwania](https://www.mdpi.com/2079-3200/9/2/23/htm)

### Inferences
- Dla systemu łączącego kropki: inwestować w **jawne wyszukiwanie kandydatów-analogów** (odpowiednik podpowiedzi), a nie w lepsze mapowanie. W parze modeli drugi model może być „dostawcą podpowiedzi” dla pierwszego.
- Daleka analogia może podnosić wpływ w ogonie (Q2), a jednocześnie średnio obniżać ocenianą jakość (Chan i in., SciMuse). To nie musi być sprzeczność, bo mierzone są różne wyniki (patrz „Niespójności”).
- Inkubację można przetestować w maszynach jako odroczony powrót do porzuconych hipotez. Dowód u ludzi jest umiarkowany, w maszynach go nie znalazłem.

### Gaps
- Brak oryginalnych tabel Gick & Holyoak oraz liczb Chan i in. (wielkości efektu).
- Nie znalazłem walidacji RAT jako predyktora twórczości naukowej.
- Nie znalazłem badań nad problemem „access” w LLM z retrieval vs bez (kandydat na tezę).

## Q4. Maszyny łączące kropki: LBD, embeddingi, human-aware AI, systemy analogii, agenci odkryć LLM, novelty search

### Takeaway
Maszyny dobrze **przewidują, co ludzie zbadają** (LBD time-slicing, word2vec materiałów ~4× ponad losowe, human-aware AI do +400%), ale to głównie predykcja ludzkiej uwagi, nie prawdy. Agenci LLM mają **pojedyncze prospektywne sukcesy z małymi mianownikami**: 3/12, a potem 3/4 synergii; ripasudil; AML in vitro. Niezależne audyty pokazują fałszywe odkrycia (KOSMOS: 1 z 3 fałszywe wobec losowego modelu zerowego). Benchmarki ponownego odkrycia są trudne (<50 F1) i mają nierozwiązany problem wycieku. Nagroda za Bayesian surprise działa lepiej niż LLM-judge „interestingness”, ale 1/3 „zaskoczeń” modelu nie zaskakuje ekspertów.

### Cited Findings
- Swanson ABC: olej rybi–Raynaud bez wspólnych artykułów; migrena–magnez z 43 terminami B; ewaluacja przez replikację znanych odkryć i time-slicing; praktyka ewaluacji „metodologicznie słaba” (SN) — [Preiss i in. 2015](https://academic.oup.com/jamia/article/22/5/987/929275); [BMC Bioinformatics 2024](https://bmcbioinformatics.biomedcentral.com/counter/pdf/10.1186/s12859-024-05881-9.pdf); [arXiv 2502.16450](https://arxiv.org/pdf/2502.16450)
- Word2vec na 3,3 mln abstraktów; retrospektywnie przewidziane termoelektryki lata przed odkryciem; ~4× więcej top-predykcji badanych później niż losowo (SN, komunikat) — [Tshitoyan i in. 2019](https://newscenter.lbl.gov/2019/07/03/machine-learning-algorithms-can-uncover-hidden-scientific-knowledge/)
- Modelowanie rozkładu ludzkiej ekspertyzy poprawia predykcję przyszłych odkryć do 400%; odwrócenie daje hipotezy „alien” [ABS] — [Sourati & Evans 2023](https://arxiv.org/abs/2306.01495)
- Science4Cast: najlepsze metody predykcji krawędzi w sieci pojęć AI używały ręcznie dobranych cech sieci, nie end-to-end [ABS] — [Krenn i in.](https://arxiv.org/abs/2210.00881)
- SciMuse: >100 liderów grup, >4400 pomysłów; średnio 2,40/5, moda 1, 24,9% oceniono na 4–5; pary pojęć z grafu nie lepsze niż GPT z samych tytułów; AUC przewidywania zainteresowania 0,67 [FT] — [Gu & Krenn](https://arxiv.org/abs/2405.17044)
- AutoDiscovery: 5–29% więcej zaskoczeń LLM niż baseline’y; 67% zaskakujących też dla ekspertów; trafność eksperymentów/implementacji ~98%; ryzyko „naukowo fałszywych” odkryć bez nadzoru [FT] — [Agarwal i in. 2025](https://arxiv.org/abs/2507.00310)
- GPT-4: 3/12 kombinacji leków z synergią powyżej kontroli, potem 3/4 z dodatnią synergią [ABS] — [Abdel-Rehim i in.](https://arxiv.org/abs/2405.12258)
- Robin: ripasudil dla dAMD zwalidowany in vitro, ABCA1 jako możliwy cel [ABS] — [Ghareeb i in. 2025](https://arxiv.org/abs/2505.13400)
- Co-Scientist: kandydaci do repurposingu i kombinacje dla AML zwalidowane in vitro; ewolucja turniejowa hipotez [ABS] — [Gottweis i in.](https://arxiv.org/abs/2502.18864)
- KOSMOS w radiobiologii: 1 dobrze poparte, 1 niepewne, 1 fałszywe (DDR–p53 nieodróżnialne od losowych sygnatur genowych) [ABS] — [arXiv 2511.13825](https://arxiv.org/abs/2511.13825)
- FIRE-Bench: najlepsze agenty <50 F1 ponownego odkrycia; wysoka wariancja między przebiegami [FT] — [arXiv 2602.02905](https://arxiv.org/abs/2602.02905)
- Filtr dat publikacji (po odcięciu wiedzy) jako obrona przed wyciekiem; spadek skuteczności po odcięciu to słaby sygnał braku kontaminacji (SN) — [MOOSE-Chem](https://arxiv.org/pdf/2410.07076v3); [ResearchBench](https://arxiv.org/pdf/2503.21248); [ACL 2026](https://aclanthology.org/2026.findings-acl.644.pdf)
- Novelty search: w zwodniczych labiryntach znajduje cel szybciej niż szukanie z celem; działa, bo przestrzeń zachowań jest mała (SN) — [Lehman & Stanley 2011](https://www.cs.swarthmore.edu/~meeden/cs81/f17/papers/lehman_ecj11.pdf)
- Maszyna znajduje sygnał (mugshots → decyzje sędziów), ludzie nazywają cechy różnicujące na zmorfowanych obrazach → nowe hipotezy „well-groomed”, „heavy-faced” (SN) — [Ludwig & Mullainathan 2024](https://www.nber.org/papers/w31017)

### Inferences
- Wspólny mianownik działających systemów: **model oczekiwań + miara odstępstwa** (surprisal w hipergrafie, Bayesian surprise LLM, human-aware rozkład ekspertów). To kandydat na rdzeń zasady T26: pytający maksymalizuje odstępstwo od przewidywań partnera, ale po filtrze modelu zerowego.
- Predykcja „co ludzie zbadają” i predykcja „co jest prawdziwe/wartościowe” to dwa różne cele. Większość ewaluacji LBD i embeddingów mierzy pierwszy. System ucząc się na tym sygnale nauczy się podążać za modą, chyba że jawnie nagradza „alien” (Sourati & Evans).
- Ludwig & Mullainathan, Co-Scientist i Robin realizują podział ról „generator sygnału ↔ interpretator/krytyk”. Wynik każdego jest jednak pokazany bez kontroli w postaci jednego modelu o tej samej mocy (luka znana z `pytania_i_projektowanie_eksperymentow.md`, Q7).

### Gaps
- Brak systematycznego, prospektywnego badania z dużym n i mianownikiem: ile hipotez LLM zostało przetestowanych i ile potwierdzonych, wobec bazowego wskaźnika dla hipotez losowych lub ludzkich.
- Nie znalazłem pełnych liczb dla „alien hypotheses” (Sourati & Evans): jak sprawdzono, że są obiecujące.
- Nie znalazłem niezależnej krytyki eksperymentów labiryntowych novelty search (tylko zastrzeżenia autorów).

## Q5. Jak wiarygodne są oceny nowości (ludzie i maszyny) i jak łapać fałszywą nowość

### Takeaway
Ludzka ocena nowości i wartości jest umiarkowanie zgodna (κ=0,64 dla nowości pomysłów; w NeurIPS ~50% przyjętych prac zostałoby odrzuconych przez drugi komitet). Ocena LLM jest **niestabilna i obciążona na korzyść tekstów generowanych**: ramowanie odwraca ponad połowę werdyktów, retrieval prawie nie pomaga, zgodność człowiek–LLM spada do 22%, a sędziowie widzą „novelty mirage”. Fałszywa nowość ma powtarzalne wzorce: odkrycie na nowo poza lokalną wiedzą recenzentów (Tai), zysk z hiperparametrów przypisany nowości (metric learning), nowa nazwa starego zjawiska (jangle).

### Cited Findings
- 882 prace zduplikowane; 23% niespójnych decyzji; 50,6% przyjętych odrzuconych przez drugi komitet (2014: 49,5%) — [Beygelzimer i in. 2023](https://arxiv.org/abs/2306.03262); [NeurIPS blog](https://blog.neurips.cc/2021/12/08/the-neurips-2021-consistency-experiment)
- Zgodność ekspertów co do nowości: Cohen κ=0,64; checker z literaturą ~13% lepszy od wcześniejszych (SN) — [Shahid i in. 2025](https://arxiv.org/abs/2506.22026)
- Ramowanie („recenzenci uznali jeden za nowy”) zmienia werdykt na >½ identycznych par, trafność ±>50 pkt; sama zmiana promptu odwraca 1/4–1/3 werdyktów; retrieval i więcej rozumowania pomagają mało; dedykowane ewaluatory przegrywają z tanim promptem; ekspert wybrał pomysł ludzki w 30/30 parach [FT] — [Old Ideas, Novel Problems 2026](https://arxiv.org/abs/2610.02022)
- LLM-judge ocenia generowane pytania badawcze jako bardziej nowe, eksperci odwrotnie; zgodność człowiek–LLM do 22% (ekspert–ekspert 60%, LLM–LLM 52%) [FT] — [RQ-Bench 2026](https://arxiv.org/abs/2606.12071)
- 86,5% zgodności z rozumowaniem recenzentów i 75,3% z wnioskiem o nowości na pracach ludzkich ICLR (wynik autorów systemu) (SN) — [arXiv 2508.10795](https://arxiv.org/html/2508.10795v4)
- Reguła trapezów „odkryta” w Diabetes Care 1994, 187 cytowań do 2014 (SN) — [Wikipedia AUC (pharmacokinetics)](https://en.wikipedia.org/wiki/Area_under_the_curve_(pharmacokinetics))
- Deklarowane ponad dwukrotne postępy metric learning okazują się „marginalne w najlepszym razie” po naprawie metodologii [ABS] — [Musgrave i in. 2020](https://arxiv.org/abs/2003.08505)
- Wzorce: brak identyfikacji źródeł zysku, przeciążanie ustalonych terminów [ABS] — [Lipton & Steinhardt 2018](https://arxiv.org/abs/1807.03341)
- Jangle (różne nazwy, to samo zjawisko); przeglądy i meta-analizy nie wykrywają jingle/jangle (SN) — [Hanfstingl i in. 2024](https://www.frontiersin.org/articles/10.3389/fpsyg.2024.1404060/full)
- Nowe prace mają opóźnione uznanie i trafiają do czasopism o niższym IF → szybka ocena zaniża nowość (SN) — [Wang, Veugelers, Stephan 2017](https://www.nber.org/papers/w22180)

### Inferences
- **Prospektywna walidacja jest jedynym mocnym testem nowości i wartości**; retrospektywna ocena (ekspert, LLM, cytowania po 2 latach) jest szumna i obciążona w przewidywalnych kierunkach.
- Dla projektu: prior-art check oparty na jednym LLM z retrieval jest słabą bramką. Potrzebna jest **ślepa, parowa i wielokrotna** ocena: bez etykiety „nasze”, z porównaniem z konkretną znaną pracą, z wyszukiwaniem pod synonimami i w sąsiednich dziedzinach (jangle). Przypadek „critical learning periods” pasuje do wzorca Tai/jangle.

### Gaps
- Brak liczb o skuteczności konkretnych procedur wyszukiwania prior art w wykrywaniu „renamed phenomena” (nie znalazłem ani jednego benchmarku jangle dla ML).
- Nie sprawdziłem wprost inter-rater agreement nowości w Si i in. (prace wcześniejsze projektu).

## Q6. Praktyki, które mierzalnie zmniejszają samooszukiwanie przy syntezie wielu źródeł

### Takeaway
Najmocniejsze liczby dotyczą **rozrzutu wniosków z tych samych danych** (29 zespołów: OR 0,89–2,93; 73 zespoły: 95,2% wariancji niewyjaśnionej przez zidentyfikowane decyzje) i **prerejestracji** (57%→8% pozytywnych RCT; 96% vs 44% pozytywnych). Adversarial collaboration i devil's advocacy mają dowody słabsze lub bez wielkości efektu: DA lepsza od podejścia „ekspertowego” (meta-analiza bez znalezionego d), COGITATE ujawniło porażki przewidywań obu teorii, ale nie wyłoniło zwycięzcy.

### Cited Findings
- 29 zespołów, te same dane: OR 0,89–2,93 (mediana 1,31); 69% istotny efekt, 31% brak (SN) — [Silberzahn i in. 2018](https://eprints.nottingham.ac.uk/48166)
- 73 zespoły, 1261 modeli; decyzje wyjaśniają 2,6%, cechy badaczy ≤1,2%, 95,2% wariancji niewyjaśnione; dla wniosków merytorycznych 80,1% niewyjaśnione; część wyników zmieniła się po wykryciu błędów w kodzie [FT] — [Breznau i in. 2022](https://europepmc.org/article/PMC/PMC9636921)
- Kontra: many-analyst studies mogą przeszacowywać niepewność, gdy zespoły testują różne estymandy (tytuł) — [Auspurg & Brüderl 2023, w Europe PMC](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=TITLE:%22hidden%20universe%20of%20uncertainty%22&format=json)
- RCT NHLBI: 57% pozytywnych przed 2000, 8% po wymogu rejestracji (χ²=12,2, p=0,0005) [FT] — [Kaplan & Irvin 2015](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0132382)
- 96% pozytywnych w standardowej literaturze psychologii vs 44% w Registered Reports (SN) — [Scheel i in. 2021](https://research.tue.nl/en/datasets/an-excess-of-positive-results-comparing-the-standard-psychology-l/)
- Devil's advocacy skuteczniejsza niż podejście ekspertowe (meta-analiza) (SN) — [Schwenk 1990](https://ideas.repec.org/a/eee/jobhdp/v47y1990i1p161-176.html)
- Trening, zespoły i śledzenie najlepszych prognostów „dramatycznie” poprawiły trafność (Brier) (SN) — [Mellers i in. 2014](https://www.psychologicalscience.org/journals/psychological-science/0956797614524255/)
- Adversarial collaboration IIT vs GNWT: obie teorie podważone w kluczowych punktach — [COGITATE 2025](https://pubmed.ncbi.nlm.nih.gov/40307561/)
- Porównanie z losowym modelem zerowym ujawnia fałszywą hipotezę agenta (1/3) — [arXiv 2511.13825](https://arxiv.org/abs/2511.13825)

### Inferences
- Bazowy wskaźnik: przy prerejestracji tylko ~8–44% hipotez daje wynik pozytywny. Jeśli >80% tez projektu „potwierdza się” w literaturze, to sygnał selekcji, a nie trafności.
- Rozrzut many-analysts nie maleje z ekspertyzą (≤1,2% wariancji). Kolejny „lepszy” agent-syntetyk nie usunie rozrzutu; usuwa go dopiero raportowanie wielu niezależnych syntez i przewidywania rozróżniające.

### Gaps
- Brak znalezionych wielkości efektu dla devil's advocacy/red-teamingu, „consider the opposite”, blind analysis.
- NARPS (Botvinik-Nezer i in. 2020, Nature; 70 zespołów fMRI) — znaleziony w Europe PMC (PMC7771346), ale nie w otwartym dostępie; liczb nie czytałem.
- Nie znalazłem badań many-analysts dla **syntez literatury** (meta-analiz/przeglądów), tylko dla analizy danych.

## Tabela 1. Mechanizm odkrywania → dowód u ludzi → odpowiednik w maszynach i jak działał → zasada dla uczącego się systemu

| Mechanizm odkrywania | Dowód u ludzi | Odpowiednik w maszynach i jak działał | Zasada dla uczącego się systemu (T26) |
|---|---|---|---|
| Anomalia / zaskoczenie | Kuhn: odkrycie zaczyna się od anomalii widocznej na tle precyzyjnego paradygmatu; Dunbar: >½ wyników nieoczekiwanych (SN), najpierw podejrzenie błędu, teoria dopiero przy wzorcu; Shi & Evans: zaskakujące kombinacje 2–5× częściej hitem | AutoDiscovery: nagroda Bayesian surprise, MCTS; +5–29% zaskoczeń LLM, 67% zgodnych z ekspertami, ryzyko fałszywych odkryć | Pytający nagradzany za odstępstwo od przewidywań partnera, ale dopiero po teście „czy to błąd?” (replikacja, model zerowy) i „czy to wzór?” (powtórzenie) |
| Kombinacja odległej wiedzy | Uzzi: rdzeń konwencjonalny + ogon nowości → 9,11 vs 5 hitów/100; outsiderzy z odległych dziedzin; Jones: ciężar wiedzy utrudnia jednostkom łączenie | Human-aware AI: do +400% w predykcji odkryć, hipotezy „alien”; SciMuse: pary z grafu nie lepsze od GPT, wysoka przewidywana cytowalność → niższe zainteresowanie | Proponuj kombinacje „bliski rdzeń + mały daleki element”; dystans mierz względem modelu partnera; oceniaj z opóźnieniem, bo szybka ocena karze nowość |
| Analogia bliska vs daleka | Dunbar: analogie głównie lokalne [PAM]; Chan i in.: bliższe źródła → lepsze pomysły; SciMuse: dystans ↓ zainteresowanie | SME (ręczne reprezentacje), Copycat (reprezentacja w trakcie); LLM: spadek na zadaniach kontrfaktycznych | Domyślnie analogie bliskie; dalekie tylko jako kontrolowana eksploracja z osobną oceną |
| Przywołanie analogu (access) | Gick & Holyoak: ~8% bez podpowiedzi → ~75–92% z podpowiedzią (SN) | Brak bezpośredniego testu w LLM (luka); retrieval jako „podpowiedź” | Drugi model dostarcza kandydatów-analogów (podpowiedź); mierzyć zysk z przywołania osobno od zysku z mapowania |
| Literatura ABC (Swanson) | Olej rybi–Raynaud, Mg–migrena (43 terminy B) | Zautomatyzowane LBD; ewaluacja replikacją i time-slicing, „metodologicznie słaba” | Łącz rozłączne zbiory przez pośredników B, ale waliduj przyszłością (time-slicing) i przeciw losowym parom |
| Wiedza ukryta w reprezentacji | — | Word2vec materiałów: ~4× więcej trafień niż losowo (retrospektywnie) | Wspólna przestrzeń reprezentacji pozwala przewidywać kolejne pytania; pamiętać, że przewiduje uwagę ludzi, nie prawdę |
| Kamienie milowe / brak celu | Małe zespoły zakłócają (Wu i in., indeks sporny) | Novelty search: lepszy w zwodniczych labiryntach przy małej przestrzeni zachowań | Archiwum nowych zachowań/pytań jako kamieni milowych; przestrzeń opisu musi być mała i dobrze dobrana |
| Eliminacja alternatyw (strong inference) | Platt: brak danych ilościowych; COGITATE: prerejestrowane przewidywania obu teorii częściowo zawiodły | Audyt KOSMOS z losowym modelem zerowym: 1/3 fałszywe; turniej Co-Scientist (samoocena) | Każda hipoteza z jawną alternatywą i modelem zerowym; nie polegać na samoocenie turniejowej |
| Rozumowanie rozproszone / krytyka | Dunbar: zmiana pojęciowa, gdy grupa kwestionuje; Schwenk: DA > podejście ekspertowe | Ludwig & Mullainathan: maszyna znajduje sygnał, człowiek nazywa; Co-Scientist: generacja–krytyka | Dwa modele o różnych rolach (widzi sygnał / nazywa i kwestionuje); mierzyć wobec jednego modelu o tej samej mocy |
| Inkubacja | Sio & Ormerod: d≈0,29, 117 badań; większy efekt po dłuższym przygotowaniu | Nie znaleziono testów maszynowych | Kolejka odroczonych hipotez, wracających po nowych danych (do przetestowania) |

## Tabela 2. Praktyka badawcza → zmierzony efekt → jak zastosować przy łączeniu 20+ plików notatek

| Praktyka badawcza | Zmierzony efekt | Jak zastosować przy łączeniu 20+ plików notatek |
|---|---|---|
| Many analysts (wiele niezależnych analiz tych samych danych) | 29 zespołów: OR 0,89–2,93, 69% vs 31% wniosków; 73 zespoły: 95,2% wariancji niewyjaśnione, decyzje 2,6%, cechy badaczy ≤1,2% | Dwie lub trzy niezależne syntezy tych samych notatek bez wglądu w siebie; raportować część wspólną i rozrzut; tezy obecne tylko w jednej syntezie oznaczać jako słabe |
| Prerejestracja / Registered Reports | RCT: 57%→8% wyników pozytywnych; psychologia: 96% vs 44% | Przed czytaniem kolejnej rundy zapisać tezę, kryterium sukcesu, test zabójczy i przewidywany odsetek porażek; porównać potem z wynikiem |
| Adversarial collaboration | COGITATE: obie teorie podważone w kluczowych punktach, bez zwycięzcy | Dla spornej tezy dwóch agentów-adwokatów uzgadnia z góry przewidywanie rozróżniające (np. „jeśli X, to w pliku Y powinna być liczba Z”) |
| Devil's advocacy / red team | DA > podejście ekspertowe (meta-analiza; wielkość efektu nieznaleziona) | Obowiązkowa sekcja „najmocniejszy kontrargument + źródło” przy każdej tezie; red-team agent bez dostępu do uzasadnienia tezy |
| Trening, zespoły, śledzenie kalibracji (prognozowanie) | „Dramatyczna” poprawa trafności (Brier); procentów nie zweryfikowano | Przypisywać tezom prawdopodobieństwa; po eksperymencie liczyć Brier dla agentów/rund; ważyć przyszłe tezy kalibracją autora |
| Podwójna niezależna ocena | NeurIPS: 50,6% przyjętych odrzuconych przy powtórce | Ocena „nowe/ważne” zawsze ≥2 niezależnymi sędziami; rozbieżność = brak decyzji, nie średnia |
| Ślepa, parowa ocena nowości | Ramowanie odwraca >½ werdyktów LLM; zgodność człowiek–LLM do 22%; retrieval słabo pomaga | Nie mówić sędziemu, która teza jest „nasza”; porównywać parami z konkretną znaną pracą; szukać pod synonimami (jangle) i w sąsiednich dziedzinach |
| Model zerowy | KOSMOS: 1/3 hipotez nieodróżnialna od losowych sygnatur | Każde „połączenie kropek” między plikami porównać z liczbą równie „przekonujących” połączeń między losowymi parami plików lub akapitów |
| Weryfikacja u źródła i kodu | Breznau: część wyników zespołów zmieniła się po wykryciu błędów w kodzie; Holst: błąd wykresu ukrył artefakt | Liczby wspierające tezy sprawdzać w źródle pierwotnym (nie w notatce); notować głębokość czytania; [PAM] nie może wspierać tezy |

## Karty źródeł

### Nauka o nauce: kombinacje, zakłócenie (disruption), zespoły

**K1. Uzzi, Mukherjee, Stringer, Jones — „Atypical combinations and scientific impact”** (2013, Science 342:468–472, doi 10.1126/science.1240474). URL: https://www.kellogg.northwestern.edu/faculty/jones-ben/htm/atypical_combinations_and_scientific_impact.pdf — **[SN]**.
- 17,9 mln prac z Web of Science, pary czasopism cytowanych razem (15 613 czasopism) porównane z losowo przetasowaną siecią cytowań (SN).
- Prace o wysokiej „median conventionality” I wysokiej „tail novelty” (rdzeń konwencjonalny + mała domieszka nietypowych par): hit rate 9,11 na 100 prac (hit = top 5% cytowań) vs tło 5/100; prace niskie w obu wymiarach: 2,05/100 (SN, wersja robocza).
- Zespoły o 37,7% częściej niż autorzy pojedynczy wstawiają nowe kombinacje w znane dziedziny (SN).
- Ograniczenia: nowość mierzona parami *czasopism* w bibliografii (proxy), wpływ = cytowania; korelacja, nie przyczynowość. Późniejsze prace (Fontana i in. 2020, Bornmann i in. 2019 — patrz niżej, jeśli znalezione) pytają, czy takie wskaźniki w ogóle mierzą nowość widzianą przez ekspertów.

**K2. Park, Leahey, Funk — „Papers and patents are becoming less disruptive over time”** (2023, Nature 613:138–144). **[SN]** przez krytyki i odpowiedź: ~45 mln prac i 3,9 mln patentów, indeks CD (consolidation–disruption) maleje w czasie (z abstraktu Holst i in., [FT]).

**K3. Holst i in. — „Dataset Artefacts are the Hidden Drivers of the Declining Disruptiveness in Science”** (2024, arXiv 2402.14583). URL: https://arxiv.org/abs/2402.14583 — **[FT]** (abstrakt + wyniki; liczby w formułach usunięte przez filtr).
- Błąd w seaborn 0.11.2 (parametr binwidth) „po cichu” usuwał największe punkty z histogramów Park i in.; ukryte były rekordy z zerową liczbą referencji (CD = 1), które jednak zostały w analizie głównej.
- Po wyłączeniu tych rekordów spadek zakłócenia dla prac „znika” (negated), dla patentów „znacznie maleje”. Nawet losowe zachowanie cytowań w symulacji Monte-Carlo odtwarza spadek, jeśli zachować te rekordy.
- Źródłowe dokumenty tych rekordów przeważnie MAJĄ referencje → artefakt bazy.

**K4. Petersen, Arroyave, Pammolli — „The disruption index is biased by citation inflation”** (2023/2024, arXiv 2306.01949; wersja 2406.15311). URL: https://arxiv.org/abs/2306.01949 — **[FT]** (abstrakt; reszta słabo wyfiltrowana).
- Spadek CD przypisany „citation inflation”: rosnąca długość bibliografii zagęszcza sieć i ciągnie CD do 0; rosnące autocytowania podnoszą domykanie triad, które CD właśnie mierzy. Wniosek: CD jest czasowo obciążony i nie nadaje się do porównań między epokami ani do korelacji z innymi zmiennymi zależnymi od czasu (np. wielkość zespołu, cytowania).

**K5. Park, Leahey, Funk i in. — „Robust Evidence for Declining Disruptiveness: Assessing the Role of Zero-Backward-Citation Works”** (2025, arXiv 2503.00184). URL: https://arxiv.org/abs/2503.00184 — **[FT]** (abstrakt + nagłówki).
- Na danych, mierze i kryterium wykluczeń krytyków (Holst i in.) spadek nadal „równy wielkim przemianom nauki”; model regresji krytyków daje istotny spadek (p<0,001) w ich własnych tabelach suplementu.
- Dane krytyków (SciSciNet) mają 3× więcej prac z zerową liczbą referencji, w tym ≥2,8 mln edytoriali, nekrologów, komentarzy i 1,5 mln książek/materiałów konferencyjnych.
- Status: spór otwarty (stan 2026-12); obie strony publikują na arXiv; nie znalazłem rozstrzygającej niezależnej replikacji.

### Analogia i twórczość u ludzi

**K6. Dunbar — „How scientists really reason: scientific reasoning in real-world laboratories”** (1995, rozdział w: Sternberg & Davidson (red.) *The Nature of Insight*, MIT Press) — **[SN]** (streszczenie wtórne: https://xcorr.net/2014/03/01/how-real-science-labs-work/).
- Metoda „in vivo”: rok obserwacji laboratoriów biologii molekularnej (spotkania laboratoryjne, szkice prac).
- Według streszczenia: znacząca zmiana pojęciowa zachodzi, gdy pojawia się zaskakujący wynik, badacz uznaje, że nie jest to błąd, a inni członkowie grupy kwestionują jego interpretację; grupy potrzebują różnorodnych zasobów wiedzy, by tworzyć owocne analogie (SN).
- **Liczb (odsetek analogii lokalnych vs odległych, odsetek wyników nieoczekiwanych) NIE znalazłem w dostępnych źródłach.** Z pamięci [PAM, niezweryfikowane]: większość analogii była „lokalna” (ten sam lub pokrewny organizm), analogie odległe służyły głównie do wyjaśniania innym; ponad połowa wyników była nieoczekiwana; pierwsza reakcja na nieoczekiwany wynik to przypisanie go błędowi metody. Nie używać tych liczb bez sprawdzenia w Dunbar 1995/1997.

**K7. Chan, Dow, Schunn — „Do the best design ideas (really) come from conceptually distant sources of inspiration?”** (2015, Design Studies 36:31–58; nagroda Best Paper 2015). URL: https://www.lrdc.pitt.edu/Schunn/papers/Chan-Dow-Schun-desstudies-nearfar-inpress.pdf — **[SN]**.
- Analiza tekstu setek koncepcji z kilkunastu wyzwań na platformie OpenIDEO: cytowanie źródeł inspiracji wiąże się z większą twórczością, ale **bliższe pojęciowo źródła → lepsze wyniki**; „odwrotna zależność między dystansem pojęciowym a twórczością jest odporna w różnych źródłach inspiracji” (SN, cytat z abstraktu).
- Innowatorzy cytujący bliższe źródła częściej trafiali na shortlistę ekspertów (SN). Towarzyszące: Chan & Schunn 2015 (Cognition) o dystansie kombinacji; Chan, Dow, Schunn 2014 (CSCW) — ten sam kierunek.
- Ograniczenie: dane obserwacyjne z jednej platformy; „dystans” mierzony modelem tematów; wynik przeczy popularnej tezie „daleka analogia = przełom”.

### Maszyny łączące kropki z literatury

**K8. Sourati & Evans — „Accelerating science with human-aware artificial intelligence”** (2023, Nature Human Behaviour; arXiv 2306.01495). URL: https://arxiv.org/abs/2306.01495 — **[ABS]**.
- Modele nienadzorowane trenowane na „symulowanych wnioskowaniach dostępnych poznawczo dla ekspertów” (błądzenia losowe po hipergrafie: materiały/właściwości + AUTORZY) poprawiają przewidywanie przyszłych odkryć **do 400%** względem modeli opartych tylko na treści, zwłaszcza gdy literatura jest rzadka.
- Działają, bo przewidują ludzkie przewidywania i to, KTO je zrobi. Odwrócenie (unikanie tłumu) daje hipotezy „alien” — mało prawdopodobne do wymyślenia przez ludzi w bliskiej przyszłości, a w testach „naukowo obiecujące” (w abstrakcie bez liczb).
- Ograniczenie: ewaluacja retrospektywna (przyszłe publikacje), „obiecujące” dla hipotez alien oceniane proxy (np. teoretyczne właściwości), nie eksperymentem prospektywnym.

**K9. Krenn i in. — „Predicting the Future of AI with AI: High-quality link prediction in an exponentially growing knowledge network” (Science4Cast)** (2022/2023, arXiv 2210.00881; wersja w Nature Machine Intelligence 2023). URL: https://arxiv.org/abs/2210.00881 — **[ABS]**.
- >100 000 prac AI → sieć semantyczna >64 000 pojęć; zadanie: które pary pojęć zostaną połączone w przyszłości. 10 metod; najlepsze używały **ręcznie dobranych cech sieciowych**, nie end-to-end.
- Ograniczenie: przewiduje to, co ludzie ZROBIĄ (popularność), nie to, co jest wartościowe lub prawdziwe.

**K10. Gu & Krenn — „Generating Interesting Scientific Ideas using Knowledge Graphs and LLMs: Evaluations with 100 Research Group Leaders” (SciMuse)** (2024/2025, arXiv 2405.17044). URL: https://arxiv.org/abs/2405.17044 — **[FT]** (abstrakt + wstęp; patrz uzupełnienie niżej).
- Graf wiedzy z 58 mln prac + LLM; >100 kierowników grup (nauki ścisłe → humanistyka) oceniło >4400 spersonalizowanych pomysłów.
- Średnia ocena „interesujące” 2,40/5, **najczęstsza ocena = 1**; 24,9% pomysłów dostało 4 lub 5.
- **Pary pojęć wybrane grafem NIE poprawiły zainteresowania względem bazowego GPT z samych tytułów**; pary o wysokiej przewidywanej cytowalności miały słabą tendencję (1,94σ) do NIŻSZEGO zainteresowania niż pary losowe.
- Zainteresowanie da się jednak przewidywać (sieć na cechach grafu; ranking zero-shot przez LLM).

**K11. Agarwal, Majumder i in. — „AutoDiscovery: Open-ended Scientific Discovery via Bayesian Surprise”** (NeurIPS 2025; arXiv 2507.00310v3). URL: https://arxiv.org/abs/2507.00310 — **[FT]**.
- Odkrywanie bez pytania od człowieka: nagroda = Bayesian surprise (przesunięcie przekonań LLM od priora do posteriora po wykonaniu analizy danych), MCTS z progressive widening; 21 zbiorów danych (biologia, ekonomia, finanse, nauki behawioralne).
- Przy stałym budżecie 5–29% więcej odkryć „zaskakujących dla LLM” niż silne baseline’y wyszukiwania; w badaniu ludzi (>500 hipotez) **67% odkryć zaskakujących dla LLM było zaskakujących też dla ekspertów** (czyli ~1/3 nie). Bayesian surprise dała najwięcej ludzkich zaskoczeń; następna nagroda (np. „interestingness”, „utility” jako LLM-judge) średnio o 0,46 pkt niżej.
- Walidacja agenta: trafność eksperymentu 98,6%, implementacji 98,0% (Gwet AC1 ≈ 0,95–0,98; 175 węzłów z jednego zbioru), deduplikacji 90,8% (IAA 0,75).
- Ograniczenia (autorzy): LLM wprowadza atrybuty nieobecne w danych — bez nadzoru człowieka grozi to „naukowo fałszywymi” odkryciami; zaskoczenie LLM to tylko proxy nowości dla ludzi; brak ugruntowania w literaturze (zaskakujące dla modelu może być znane w literaturze → fałszywa nowość).
- Motywacja z Shi & Evans 2023: nieprawdopodobieństwo (surprisal) hipotezy przewiduje wpływ naukowy.

**K12. Gottweis i in. (Google) — „Towards an AI co-scientist” / „Co-Scientist”** (2025, arXiv 2502.18864, wersja bieżąca). URL: https://arxiv.org/abs/2502.18864 — **[ABS]** (bieżący abstrakt).
- Wieloagentowy system na Gemini: generowanie–krytyka–ulepszanie hipotez, „tournament evolution” (ranking typu Elo — [PAM], w bieżącym abstrakcie tylko „tournament”); więcej compute w czasie testu → wyższa jakość w ocenach automatycznych.
- Walidacja: nowe kandydaty do repurposingu leków i synergiczne kombinacje dla AML **potwierdzone in vitro**; również odkrywanie celów i mechanizmy oporności przeciwdrobnoustrojowej.
- [PAM, niezweryfikowane]: wcześniejsza wersja opisywała 3 leki na zwłóknienie wątroby, z których 2 działały w organoidach, oraz „odtworzenie” niepublikowanego mechanizmu cf-PICI (wynik znany zespołowi, nieopublikowany) — to ostatnie jest test „retrospektywny z ukrytym wynikiem”, nie prospektywny.
- Ograniczenia: oceny turniejowe są samoreferencyjne (system ocenia sam siebie); brak liczby wszystkich przetestowanych kandydatów (mianownik) w abstrakcie.

**K13. Lewis & Mitchell — „Using Counterfactual Tasks to Evaluate the Generality of Analogical Reasoning in Large Language Models”** (2024, arXiv 2402.08955). URL: https://arxiv.org/abs/2402.08955 — **[ABS]**.
- Kontra Webb, Holyoak & Lu 2023 (Nature Human Behaviour: „emergent analogical reasoning” w GPT-3): na wariantach „counterfactual” (np. permutowany alfabet) ludzie zachowują wysoką skuteczność, modele GPT spadają ostro → zdolność analogiczna LLM mniej ogólna niż ludzka (przynajmniej dla modeli z 2023–24).

**K14. Shi & Evans — „Surprising combinations of research contents and contexts are related to impact and emerge with scientific outsiders from distant disciplines”** (2023, Nature Communications 14:1641; PMC10039062). URL: https://europepmc.org/article/PMC/PMC10039062 — **[FT]**.
- Dziesiątki milionów prac (MEDLINE, fizyka) i patentów; model hipergrafu przewiduje, które kombinacje treści (słowa kluczowe/MeSH) i kontekstów (cytowane czasopisma) się pojawią. Przewidywalność wysoka: AUC treści 0,98 (biomedycyna), 0,97 (fizyka), 0,95 (wynalazki); kontekstów 0,99 / 0,88 / 0,83 → „badacze wędrują lokalnie”.
- Nowość = surprisal (nieprawdopodobieństwo w modelu). W biomedycynie prace z najbardziej zaskakującą kombinacją kontekstów są średnio **~4× bardziej** prawdopodobnie „hitem” (top 10% cytowań) niż losowe; zaskakujące treści ~2×; najbardziej zaskakujące treść+kontekst ~5×; efekt silniejszy dla top 1%. Patenty: najbardziej zaskakujące ~2×.
- Zaskakujące postępy powstają „między”, a nie „wewnątrz” badaczy/zespołów: najczęściej gdy naukowcy z jednej dziedziny publikują rozwiązanie problemu dla odbiorców z odległej dziedziny (outsiderzy).
- Ograniczenia: wpływ = cytowania (nie wartość); korelacja; autorzy sami wzywają do badań przyczynowych; wskazują, że subdziedziny bronią się przed „inwazją” outsiderów.

**K15. Gick & Holyoak — „Analogical problem solving”** (1980, Cognitive Psychology 12:306–355). URL: https://deepblue.lib.umich.edu/handle/2027.42/23210 — **[SN]** (liczby z cytowań wtórnych).
- Zadanie promieniowania Dunckera po przeczytaniu historii o generale (analogiczne rozwiązanie „zbieżnych sił”). Bez podpowiedzi, że historia jest istotna, odsetek analogicznych rozwiązań „wyraźnie spada”.
- Liczby (SN, rozbieżne między źródłami wtórnymi): ~8% rozwiązań przed podpowiedzią (Ormerod 2003, porównanie z Gick & Holyoak Exp. 4); ~75% po ogólnej podpowiedzi (Reed i in. 1990, DTIC); 92% w warunku z podpowiedzią (cytowane przez Ormerod 2003). Diagram bez historii: 7% → 60% po podpowiedzi (Gick & Holyoak 1983).
- Wniosek trwały w literaturze: **problem dostępu (access/retrieval)** — ludzie mają analog w pamięci, ale go nie przywołują, gdy podobieństwo jest tylko strukturalne, a nie powierzchowne; mapowanie po podpowiedzi jest łatwe.

**K16. Sio & Ormerod — „Does incubation enhance problem solving? A meta-analytic review”** (2009, Psychological Bulletin 135(1):94–120). URL: https://pubmed.ncbi.nlm.nih.gov/19210055/ — **[SN]**.
- 117 niezależnych badań; średni efekt inkubacji d ≈ 0,29 (nisko-średni; z cytowania wtórnego). Dłuższa faza przygotowania → większy efekt; wypełnienie przerwy zadaniem o wysokim obciążeniu poznawczym → mniejszy efekt. Efekty istotne dla zadań twórczych (divergent), wglądu wizualnego i językowego.
- Ograniczenie: heterogeniczność paradygmatów; możliwy efekt publikacyjny (nie sprawdzono w snippecie).

**K17. Silberzahn i in. — „Many analysts, one data set: Making transparent how variations in analytic choices affect results”** (2018, Advances in Methods and Practices in Psychological Science 1(3):337–356). URL: https://eprints.nottingham.ac.uk/48166 — **[SN]**.
- 29 zespołów, te same dane (czerwone kartki a kolor skóry piłkarzy): OR od 0,89 do 2,93 (mediana 1,31); 20 zespołów (69%) istotny efekt dodatni, 9 (31%) brak istotnego efektu. Krytyczna reanaliza: Auspurg & Brüderl (2021, Socius) — część rozrzutu wynika z różnych pytań/estymandów, nie tylko „wyborów analitycznych”.

**K18. Breznau i in. — „Observing many researchers using the same data and hypothesis reveals a hidden universe of uncertainty”** (2022, PNAS 119(44):e2203150119; PMC9636921; korekta 2024 PMC11214070). URL: https://europepmc.org/article/PMC/PMC9636921 — **[FT]**.
- 73 zespoły, te same dane sondażowe, ta sama hipoteza (imigracja → poparcie dla polityki socjalnej); 72 zespoły złożyły 1261 modeli (71 z wynikami liczbowymi, 1253 modele). Wyniki od dużych ujemnych do dużych dodatnich.
- Zidentyfikowano 166 decyzji projektowych (107 w analizie); **zidentyfikowane decyzje wyjaśniają 2,6% całkowitej wariancji wyników liczbowych, cechy badaczy (ekspertyza, przekonania) maks. 1,2%; 95,2% wariancji niewyjaśnione**; dla wniosków merytorycznych 80,1% niewyjaśnione. Nawet odsetek testów popierających wniosek wyjaśnia tylko ~1/3 rozrzutu wniosków → różni badacze różnie interpretują te same liczby.
- Część zespołów zmieniła wyniki po tym, jak organizatorzy nie mogli ich odtworzyć (błędy w kodzie, niezgodność kodu z zamierzonym modelem).
- Kontra: Auspurg & Brüderl 2023 (tytuł z Europe PMC: „Claims about ‘a hidden universe of uncertainty’ in social research are exaggerated: How many-analyst studies risk overestimating…”) — [SN/tytuł tylko]: many-analyst studies mogą przeszacowywać niepewność, gdy zespoły faktycznie testują różne estymandy.

**K19. Kaplan & Irvin — „Likelihood of Null Effects of Large NHLBI Clinical Trials Has Increased over Time”** (2015, PLOS ONE 10(8):e0132382; PMC4526697). URL: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0132382 — **[FT]** (abstrakt + wyniki).
- 55 dużych RCT NHLBI (1970–2012). Przed 2000: 17/30 (57%) istotna korzyść na pierwszorzędowym punkcie końcowym; po 2000 (gdy wymagano rejestracji w ClinicalTrials.gov): 2/25 (8%); χ²=12,2, p=0,0005. Prerejestracja silnie związana z trendem ku wynikom zerowym; współsponsoring przemysłu i rodzaj komparatora — bez związku.
- Ograniczenie: obserwacyjne porównanie przed/po (inne zmiany w czasie możliwe); n=55.

**K20. Tshitoyan i in. — „Unsupervised word embeddings capture latent knowledge from materials science literature”** (2019, Nature 571:95–98). URL: https://doi.org/gf4kk5 ; komunikat: https://newscenter.lbl.gov/2019/07/03/machine-learning-algorithms-can-uncover-hidden-scientific-knowledge/ — **[SN]**.
- Word2vec na 3,3 mln abstraktów; materiały rankingowane podobieństwem wektora do słowa „thermoelectric”. Retrospektywnie (modele trenowane na literaturze do roku X) przewidziałby część najlepszych termoelektryków odkrytych w następnej dekadzie (np. CuGaTe2) „lata wcześniej”; z top-predykcji ~4× więcej pojawiło się później w badaniach niż przy losowym wyborze (SN, komunikat prasowy). Top-10 predykcji: obliczony power factor nieco wyższy niż średnia znanych termoelektryków (DFT, nie eksperyment).
- Ograniczenia: walidacja retrospektywna (przewiduje, co ludzie zbadają — samospełnianie przez popularność?), część kandydatów nigdy niezbadana; brak niezależnej replikacji „lata wcześniej” w znalezionych wynikach.

### Wiarygodność ocen nowości (ludzie i LLM)

**K21. Beygelzimer, Dauphin, Liang, Wortman Vaughan — „Has the Machine Learning Review Process Become More Arbitrary as the Field Has Grown? The NeurIPS 2021 Consistency Experiment”** (2023, arXiv 2306.03262; blog NeurIPS 2021-12-08). URL: https://arxiv.org/abs/2306.03262 ; https://blog.neurips.cc/2021/12/08/the-neurips-2021-consistency-experiment — **[SN]**.
- 10% zgłoszeń (882 prace) oceniane przez dwa niezależne komitety; 203/882 (23,0%) z niespójną decyzją; akceptacja średnio 22,7%.
- **50,6% prac przyjętych przez jeden komitet zostałoby odrzuconych przez drugi** (2014: 49,5%, szeroki CI, 116 prac). Czyli ocena „wartości/nowości” na poziomie konferencji ML jest w połowie losowa na marginesie akceptacji; nie pogorszyła się mimo wzrostu dziedziny.

**K22. Shahid i in. — „Literature-Grounded Novelty Assessment of Scientific Ideas” (Idea Novelty Checker)** (2025, arXiv 2506.22026). URL: https://arxiv.org/abs/2506.22026 — **[SN]**.
- Pipeline: wyszukiwanie po słowach kluczowych i fragmentach → filtr embeddingami → re-ranking przez LLM po „facetach” + przykłady oznaczone przez ekspertów; ~13% wyższa zgodność z ekspertami niż wcześniejsze podejścia. **Zgodność ekspertów między sobą: Cohen κ = 0,64 (umiarkowana).** → nawet ludzki „złoty standard” nowości jest szumny.

**K23. „Old Ideas, Novel Problems: The Instability of LLM-Based Novelty Evaluation”** (AllenAI, 2026, arXiv 2610.02022). URL: https://arxiv.org/abs/2610.02022 — **[FT]**.
- Benchmark z OpenReview: fragmenty recenzji jawnie potwierdzające/podważające oryginalność, tylko jednomyślne przypadki z górnego/dolnego decyla obszaru; plus pomysły z „waniliowego” generatora LLM.
- Sześć sędziów LLM: **powiedzenie sędziemu, że recenzenci uznali jeden pomysł za nowy, zmienia werdykt na ponad połowie identycznych par i przesuwa trafność o >50 punktów, czasem poniżej losowej**; ta sama zmiana jednemu sędziemu pomaga, innemu szkodzi. Sama zmiana promptu odwraca średnio 1/4–1/3 werdyktów i przesuwa udział „wygranych” silniejszego systemu ideacji do 29 pkt.
- **Retrieval i większy budżet rozumowania pomagają mało lub szkodzą**; w 10 przypadkach, gdzie retrieval odwrócił poprawny werdykt na błędny, przyczyną były mylące odnalezione prace. Dwa wyspecjalizowane ewaluatory nowości (m.in. z AI Scientist v2 i Shahid i in.) przegrały z najtańszym promptem. Sędziowie degradują się, gdy pomysły mniej nowe są generowane przez LLM, a nie ludzkie (czasem poniżej losowej); remisy do 35%.
- Kontrola ekspercka: jeden profesor informatyki, 30 par (25 błędnych dla najlepszego sędziego): **we wszystkich 30 parach wybrał pomysł ludzki i nie uznał za nowy żadnego z 30 pomysłów generowanych**.
- Ograniczenia: jeden ekspert; etykiety słabe dla pomysłów generowanych (założenie „generowany = mniej nowy”); tylko ML/ICLR.

**K24. „On the Limits of LLM-as-Judge for Scientific Novelty Assessment” (RQ-Bench)** (2026, arXiv 2606.12071). URL: https://arxiv.org/abs/2606.12071 — **[FT]**.
- Obiekt: pytania badawcze (RQ) odtworzone z prac arXiv (author-anchored) vs RQ generowane przez model. **Sędziowie LLM konsekwentnie oceniają generowane RQ jako bardzo nowe („novelty mirage”); eksperci dochodzą do odwrotnego wniosku** i wolą RQ autorów.
- Na 50 próbkach (non-obviousness): zgodność ekspert–ekspert 60%, LLM–LLM 52%, **człowiek–LLM tylko do 22%**. Eksperci: win rate RQ autorów 78% i 56%; sędziowie LLM: win rate generowanych 82% (gemini-3.1-pro) i 52% (deepseek-v4-pro).
- Wiele generowanych RQ jest „wąskich lub przywiązanych do źródła” — sędziowie LLM tego nie widzą, jeśli nie są jawnie o to pytani. Ograniczenia: tylko informatyka z arXiv; małe próbki ekspertów.

**K25. Inne prace o ocenie nowości/LLM-judge (tylko snippet)** — „Beyond ‘Not Novel Enough’: Enriching Scholarly Critique with LLM-Assisted Feedback” (2025, arXiv 2508.10795) **[SN]**: 182 zgłoszenia ICLR 2025, 86,5% zgodności z rozumowaniem recenzentów i 75,3% zgodności co do konkluzji nowości (wynik raportowany przez autorów systemu; walidacja na ludzkich pracach, nie na pomysłach generowanych — dokładnie ta luka, którą wskazuje K23).

### Literature-based discovery (LBD) — Swanson i ewaluacja

**K26. Swanson (1986, 1988) i późniejsza ewaluacja LBD** — **[SN]** (przegląd przez wyniki wyszukiwania: Preiss i in. 2015 JAMIA https://academic.oup.com/jamia/article/22/5/987/929275 ; benchmark czasowy BMC Bioinformatics 2024 https://bmcbioinformatics.biomedcentral.com/counter/pdf/10.1186/s12859-024-05881-9.pdf ; „Make Literature-Based Discovery Great Again through Reproducible Pipelines” 2025 arXiv 2502.16450).
- Model ABC: literatura A (olej rybi → zmiany krwi/naczyń: lepkość, agregacja płytek) i literatura C (Raynaud — te same zmiany szkodzą) bez wspólnych artykułów i cytowań; pośrednie terminy B łączą „niepublikowaną wiedzę publiczną”. Migrena–magnez: Swanson wskazał 43 terminy B (SN, wg pracy z 2025).
- Ewaluacja: standardem jest **replikacja znanych odkryć** (system dostaje tylko literaturę sprzed odkrycia) oraz **time-slicing** (trening przed datą graniczną, ocena na przyszłych współwystąpieniach). Benchmark BMC 2024: dziedzina „uznawana za dojrzałą, ale standardowa praktyka ewaluacji jest metodologicznie słaba” (SN). Replikacje Swansona często na krótkich oknach (np. 1983–85), by zawęzić przestrzeń.
- Słabość (wnioskuję z opisu, nie z liczby): „odkrycie” = przyszłe współwystąpienie terminów w literaturze, czyli trafność predykcji tego, co ludzie opublikują — nie prawdziwość ani wartość. Ewaluacja na dwóch słynnych przypadkach jest podatna na dobór (system strojony, aż odtworzy Swansona).
- Nowsze: SKiM-GPT (2025, BMC Bioinformatics, PMC12829140) łączy LBD z oceną hipotez przez LLM — tylko tytuł [SN].

### Metoda: zgodność ocen i strong inference

**K27. Platt — „Strong inference”** (1964, Science 146:347–353) i krytyki — **[SN]**: O'Donohue & Buchanan 2001 „The Weakness of Strong Inference” (Behavior and Philosophy 29:1–20) https://cornerstone.lib.mnsu.edu/psyc_fac_pubs/37 ; Davis 2006 „Strong inference: rationale or inspiration?” (Perspectives in Biology and Medicine) https://muse.jhu.edu/article/195996 .
- Platt: systematyczne eliminowanie rywalizujących hipotez krucjalnymi eksperymentami (alternatywne hipotezy → eksperyment wykluczający → wynik → powtórka); twierdził, że dziedziny tak pracujące (biologia molekularna, fizyka wysokich energii) rozwijają się szybciej.
- Krytyka: Platt przecenił, jak bardzo te dziedziny faktycznie używały metody (brak danych porównawczych — dowód anegdotyczny); metoda pomija formułowanie problemu (pytania typu „co powoduje depresję?” są źle zdefiniowane); problem Quine’a–Duhema (żaden eksperyment nie wyklucza hipotezy w izolacji od założeń pomocniczych); zakłada badania „z góry na dół”, ignoruje obserwacje przypadkowe (serendipity); brak kryterium zakończenia. Davis 2006: tekst Platta to „traktat inspiracyjny, którego siła była głównie retoryczna”. **Nie znalazłem żadnego badania ilościowego, że strong inference przyspiesza postęp** — to luka.

### Nauka o nauce — uzupełnienia

**K28. Wu, Wang, Evans — „Large teams develop and small teams disrupt science and technology”** (2019, Nature 566:378–382; preprint arXiv 1709.02445). URL: https://ideas.repec.org/a/nat/nature/v566y2019i7744d10.1038_s41586-019-0941-9.html — **[SN]**.
- >65 mln prac, patentów i produktów software (1954–2014; preprint: 50 mln — liczby różnią się między wersjami). Małe zespoły częściej „zakłócają” (wyższy indeks D/CD), duże „rozwijają” istniejące; różnica powiększona dla prac o wysokim wpływie; temat i typ badań wyjaśniają niewielką część; efekt występuje na poziomie TYCH SAMYCH osób przechodzących między małymi i dużymi zespołami.
- Uwaga: opiera się na tym samym indeksie CD, który K3–K5 kwestionują dla porównań w czasie; Petersen i in. (K4) wprost ostrzegają przed korelowaniem CD z wielkością zespołu.

**K29. Wang, Veugelers, Stephan — „Bias against novelty in science: A cautionary tale for users of bibliometric indicators”** (2017, Research Policy 46(8); NBER w22180). URL: https://www.nber.org/papers/w22180 — **[SN]**.
- 773 311 artykułów WoS z 2001 r.; nowość = pierwsze w historii kombinacje cytowanych czasopism (ważone trudnością).
- Bardzo nowe prace: częściej w top 1% cytowań w długim okresie, częściej inspirują wysoko cytowane prace, cytowane w szerszym zestawie dyscyplin — ALE wyższa wariancja (ryzyko), **opóźnione uznanie** (rzadziej top w krótkim oknie), publikowane w czasopismach o niższym niż oczekiwany IF, cytowane bardziej poza własną dziedziną niż w niej.
- Implikacja dla oceny: krótkie okna cytowań i IF systematycznie karzą nowość → ocena nowości „na gorąco” jest obciążona przeciw prawdziwej nowości.

**K30. Jones — „The Burden of Knowledge and the ‘Death of the Renaissance Man’: Is Innovation Getting Harder?”** (2009, Review of Economic Studies 76(1):283–317; NBER w11360). URL: https://www.nber.org/papers/w11360 — **[SN]**.
- Mikrodane wynalazców: wiek przy pierwszym wynalazku, specjalizacja i praca zespołowa rosną w czasie; specjalizacja i zespołowość większe w „głębszych” dziedzinach; wiek przy pierwszym wynalazku mało różni się między dziedzinami. Mechanizm: rosnący „ciężar wiedzy” wydłuża edukację i zawęża ekspertyzę → spada zdolność jednostki do łączenia odległej wiedzy → innowacja przechodzi do zespołów. Dokładnych liczb (np. tempa wzrostu wieku) nie zweryfikowałem.
- Krytyka (SN): Franz — specjalizacja tylko częściowo wyjaśnia wzrost zespołów; rośnie też „wielkość pomysłów” (dystans technologiczny).

**K31. Lehman & Stanley — „Abandoning Objectives: Evolution through the Search for Novelty Alone”** (2011, Evolutionary Computation 19(2):189–223) i książka „Why Greatness Cannot Be Planned: The Myth of the Objective” (2015, Springer). URL: https://www.cs.swarthmore.edu/~meeden/cs81/f17/papers/lehman_ecj11.pdf — **[SN]**.
- W zwodniczych (deceptive) labiryntach 2D novelty search (nagroda tylko za nowość zachowania) znajduje cel w istotnie mniejszej liczbie ewaluacji niż przeszukiwanie z celem; w trudniejszym labiryncie metoda z celem „prawie zawsze” zawodzi, novelty search udaje się „niemal za każdym razem” (SN).
- Teza „stepping stones”: kamienie milowe prowadzące do celu nie muszą przypominać celu. Zastrzeżenie samych autorów: działa, bo „jest tylko tyle sposobów zachowania” — tzn. przestrzeń opisu zachowań (behavior characterization) musi być mała/dobrze dobrana. Znane z literatury (PAM, niezweryfikowane tu): w dużych przestrzeniach zachowań czysta nowość zawodzi, stąd quality-diversity (MAP-Elites, NSLC). Linia POET/OMNI opisana w `pytania_i_projektowanie_eksperymentow.md`.

### Fałszywa nowość i „odkrycia na nowo”

**K32. Tai — „A mathematical model for the determination of total area under glucose tolerance and other metabolic curves”** (1994, Diabetes Care 17(2):152–154) — **[SN]** (Wikipedia „Area under the curve (pharmacokinetics)”: https://en.wikipedia.org/wiki/Area_under_the_curve_(pharmacokinetics) ; blog 2014).
- Praca „niezależnie odkryła” regułę trapezów (znaną w farmakokinetyce co najmniej od podręcznika Wagnera 1975; w matematyce od stuleci), przeszła recenzję; wg bloga z 2014 r. miała już 187 cytowań. Autorka odpowiedziała, że metoda była nowa dla jej współpracowników (liczyli kratki). Wzorcowy przykład: nowość względem LOKALNEJ wiedzy recenzentów ≠ nowość względem wiedzy ludzkości.

**K33. Musgrave, Belongie, Lim — „A Metric Learning Reality Check”** (2020, ECCV; arXiv 2003.08505). URL: https://arxiv.org/abs/2003.08505 — **[ABS]**.
- Prace z deep metric learning z 4 lat twierdziły, że często ponad dwukrotnie poprawiają wyniki metod sprzed dekady; po naprawie metodologii (równe warunki, walidacja, strojenie) **faktyczna poprawa w czasie „marginalna w najlepszym razie”**. (Szczegółowe liczby z tabel — nie czytane.)

**K34. Lipton & Steinhardt — „Troubling Trends in Machine Learning Scholarship”** (2018, arXiv 1807.03341; ICML debates). URL: https://arxiv.org/abs/1807.03341 — **[ABS]**.
- Cztery wzorce: (i) mylenie wyjaśnienia ze spekulacją; (ii) brak identyfikacji źródeł zysku empirycznego (np. zysk z hiperparametrów przypisany nowej architekturze); (iii) „mathiness”; (iv) nadużycie języka — terminy o potocznych konotacjach lub **przeciążanie ustalonych terminów** (droga do „renamed known phenomena”). Przyczyny (hipotezy autorów): szybki wzrost społeczności, cienka pula recenzentów, bodźce bibliometryczne.

**K35. Dunbar — uzupełnienie z wyników wyszukiwania** — **[SN]** (https://serc.carleton.edu/resources/37408.html ; https://www.td.org/insights/where-do-new-ideas-come-from ; Dunbar 1997 „How scientists think: On-line creativity and conceptual change in science”, w: Ward, Smith, Vaid (red.) *Creative Thought*, APA).
- Do 15 analogii w godzinnym spotkaniu laboratorium; laboratoria bardziej udane używały więcej analogii (SN). Ponad połowa omawianych eksperymentów dawała nieoczekiwane wyniki (SN, streszczenie popularne). Prezentujący więcej rozumowali o wynikach nieoczekiwanych niż oczekiwanych.
- Sekwencja reakcji na anomalię: najpierw wyjaśnienie metodologiczne i nowy eksperyment „obchodzący” problem; dopiero gdy nieoczekiwane wyniki układają się we wzór — przejście do poziomu teorii i nowych hipotez (SN). Kluczowe czynności wg „How Scientists Build Models: InVivo Science…”: rozumowanie przez analogię, uwaga na nieoczekiwane wyniki, projekt eksperymentu, rozumowanie rozproszone (grupowe).
- Odsetka analogii lokalnych vs odległych nadal NIE zweryfikowałem (PDF-y zablokowane).

### Czy wskaźniki „nowości” mierzą nowość? (walidacja wobec ocen ekspertów)

**K36. Bornmann, Tekles, Zhang, Ye — „Do we measure novelty when we analyze unusual combinations of cited references? A validation study of bibliometric novelty indicators based on F1000Prime data”** (2019, Journal of Informetrics; arXiv 1910.03233). URL: https://arxiv.org/abs/1910.03233 — **[ABS]**.
- Pierwszy ilościowy test trafności zbieżnej (convergent validity) wskaźników nowości z cytowań: U (Uzzi i in. 2013 / Lee, Walsh, Wang 2015) i W (Wang, Veugelers, Stephan 2017) vs tagi ekspertów F1000Prime („new finding”, „hypothesis”).
- U: wzrost o 1 SD → oczekiwana liczba tagów „new finding” +7,47% (zgodnie z oczekiwaniem, ale efekt mały). **W: brak trafności zbieżnej** (tylko niektóre tagi zgodne). → Wskaźnik z K29 (W) może nie mierzyć tego, co eksperci nazywają nowością.

**K37. Bornmann i in. — „Do disruption index indicators measure what they propose to measure?”** (2020, Quantitative Science Studies; arXiv 1911.08775) + **Leibel & Bornmann — „What do we know about the disruption index in scientometrics? An overview of the literature”** (2023/2024, Scientometrics; arXiv 2308.02383). URL: https://arxiv.org/abs/1911.08775 ; https://arxiv.org/abs/2308.02383 — **[ABS]** + [SN] dla współczynników.
- 120 179 prac F1000Prime (2000–2016). Warianty wskaźnika mierzą podobne wymiary (analiza czynnikowa); DI5 „nieco lepszy” od DI1. Wg przeglądu (SN, tabela źle wyekstrahowana — do weryfikacji): dla tagu „new finding” współczynniki DI1 (−2,71) i DI5 (−0,62) były UJEMNE, wbrew oczekiwaniu.
- Przegląd: literatura o trafności zbieżnej „nie w pełni rozstrzygająca”; indeksy cierpią na niespójność, obciążenia czasowe i obciążenia z danych; potrzeba więcej badań, zanim użyje się ich w ocenie badań.

### Maszynowe hipotezy z walidacją eksperymentalną (mianowniki!)

**K38. Abdel-Rehim i in. — „Scientific Hypothesis Generation by a Large Language Model: Laboratory Validation in Breast Cancer Treatment”** (2024/2025, arXiv 2405.12258; J. R. Soc. Interface 2025). URL: https://arxiv.org/abs/2405.12258 — **[ABS]**.
- GPT-4 proponował synergiczne pary leków nieonkologicznych (FDA) przeciw MCF7 vs MCF10A. Runda 1: **3/12** kombinacji z wynikiem synergii powyżej kontroli pozytywnych; runda 2 (na podstawie wyników rundy 1): **3/4** z dodatnim wynikiem synergii (inne kryterium: „dodatni”, nie „powyżej kontroli”).
- Ograniczenia: małe n; brak bazowego wskaźnika trafień dla losowych par (mianownik losowy nieznany z abstraktu); autorzy wprost traktują „halucynacje” jako źródło hipotez.

**K39. Ghareeb i in. (FutureHouse) — „Robin: A multi-agent system for automating scientific discovery”** (2025, arXiv 2505.13400). URL: https://arxiv.org/abs/2505.13400 — **[ABS]**.
- Pętla lab-in-the-loop: hipoteza (wzmocnienie fagocytozy RPE w suchym AMD) → kandydat ripasudil (inhibitor ROCK, wcześniej nieproponowany dla dAMD) → walidacja in vitro → RNA-seq → ABCA1 jako możliwy nowy cel. Eksperymenty wykonywali ludzie; system generował hipotezy, plany i analizy.
- Ograniczenia: pojedynczy przypadek; „nigdy wcześniej nie proponowany” — twierdzenie o nowości autorów systemu (brak niezależnego audytu nowości w abstrakcie); walidacja komórkowa, nie kliniczna.

**K40. „When AI Does Science: Evaluating the Autonomous AI Scientist KOSMOS in Radiation Biology”** (2025, arXiv 2511.13825). URL: https://arxiv.org/abs/2511.13825 — **[ABS]**.
- Niezależna ocena 3 hipotez KOSMOS przeciw prostym zerowym benchmarkom (losowe zestawy genów): H1 (DDR → odpowiedź p53) **fałszywa** (ρ=−0,40, p=0,76, nieodróżnialne od losowych 5-genowych wyników); H2 OGT słabe (r=0,23, p=0,34), CDO1 wyraźny (r=0,70, empiryczne p=0,0039); H3 sygnatura 12 genów C-index 0,61 (p=0,017), ale efekt „nieunikalny” (losowe sygnatury podobne?). Bilans: 1 dobrze poparte, 1 niepewne, 1 fałszywe. **Lekcja: porównanie z losowym modelem zerowym to najtańszy test fałszywego odkrycia.**

**K41. FIRE-Bench — „Evaluating AI Agents on the Rediscovery of Scientific Insights”** (2026, arXiv 2602.02905). URL: https://arxiv.org/abs/2602.02905 — **[FT]** (abstrakt + wstęp).
- Agent dostaje tylko pytanie badawcze z opublikowanej, zweryfikowanej pracy empirycznej o zachowaniu LLM; sam projektuje i wykonuje eksperymenty; ocena względem udokumentowanych wniosków. Najsilniejsze agenty (np. gpt-5): **<50 F1 ponownego odkrycia**, wysoka wariancja między przebiegami, powtarzalne błędy projektu eksperymentu, wykonania i wnioskowania z dowodów. Kontrola kontaminacji: podział wg trudności i dat odcięcia wiedzy modeli — „brak silnych dowodów systematycznej kontaminacji” (SN).

**K42. Kontaminacja w benchmarkach „ponownego odkrycia”** — **[SN]**: MOOSE-Chem (arXiv 2410.07076; 51 prac chemicznych z 2024, „wysokie podobieństwo do ground truth”; argument: odcięcie wiedzy modelu sprzed publikacji); ResearchBench (arXiv 2503.21248; tylko prace z 2024, podzbiór po lipcu 2024 daje bardzo podobne wyniki); praca ACL 2026 (aclanthology 2026.findings-acl.644 lub 2026.acl-long.1693 — nie ustaliłem, która): spadek skuteczności po dacie odcięcia, interpretowany jako sygnał braku kontaminacji, występuje też w pytaniach cloze z tych samych prac → **słaby sygnał**; AACL 2026 (2026.aacl-long.141): zakłócenie „wiedza vs kontekst”, kontrole no-corpus i wrong-corpus.
- Wniosek: retrospektywne „ponowne odkrycie” jest dziś głównym narzędziem oceny; filtr dat to konieczny, ale niewystarczający warunek braku wycieku; prospektywna walidacja jest rzadka i ma małe n (K38–K40).

### Praktyki przeciw samooszukiwaniu — uzupełnienia

**K43. Scheel, Schijen, Lakens — „An Excess of Positive Results: Comparing the Standard Psychology Literature With Registered Reports”** (2021, Advances in Methods and Practices in Psychological Science 4(2)). URL: https://research.tue.nl/en/datasets/an-excess-of-positive-results-comparing-the-standard-psychology-l/ — **[SN]**.
- Pierwsza hipoteza każdego artykułu: **96% wyników pozytywnych w standardowych publikacjach vs 44% w Registered Reports**. Nie porównywano wielkości efektów (SN, praca 2023). Ograniczenie: RR mogą testować inne (ryzykowniejsze) hipotezy — porównanie obserwacyjne.

**K44. Schwenk — „Effects of devil's advocacy and dialectical inquiry on decision making: A meta-analysis”** (1990, Organizational Behavior and Human Decision Processes 47:161–176; też Schwenk 1989 SMJ). URL: https://ideas.repec.org/a/eee/jobhdp/v47y1990i1p161-176.html — **[SN]**.
- Devil's advocacy (DA) ogólnie skuteczniejsza niż podejście „ekspertowe” (rekomendacja bez krytyki); spór DA vs dialectical inquiry (DI) częściowo wyjaśniany biasem zadań (Schweiger & Finger 1984). Valacich & Schwenk 1995: grupy z DA rozważały więcej alternatyw i wybierały lepszą rekomendację. **Wielkości efektu nie znalazłem** (luka).

**K45. COGITATE Consortium — „Adversarial testing of global neuronal workspace and integrated information theories of consciousness”** (2025, Nature 642:133–142; PubMed 40307561). URL: https://pubmed.ncbi.nlm.nih.gov/40307561/ — **[SN]**.
- Adversarial collaboration z prerejestrowanymi przewidywaniami obu teorii (IIT vs GNWT), 256 uczestników, fMRI/MEG/iEEG. Wyniki zgodne z częścią przewidywań obu teorii, ale „istotnie podważają kluczowe założenia obu” (brak „ignition” przy wyłączeniu bodźca i ograniczona reprezentacja w korze przedczołowej — przeciw GNWT; brak trwałej synchronizacji w tylnej korze — przeciw IIT). Autorzy: poparcie dla teorii często silnie zależy od wyborów metodologicznych → wskazówka na **confirmation bias w testowaniu teorii**. Po ogłoszeniu wyników (2023) publiczny spór, czy IIT jest naukowa. Efekt: żadna strona nie została „obalona” — adversarial collaboration nie wymusiła konsensusu, ale ujawniła, które przewidywania zawiodły.

### Analogia obliczeniowa i miary twórczości — uzupełnienia

**K46. SME i Copycat** — **[SN]**: Falkenhainer, Forbus, Gentner 1989 „The Structure-Mapping Engine: Algorithm and examples” (Artificial Intelligence 41) https://groups.psych.northwestern.edu/gentner/newpdfpapers/FalkenhainerForbusGentner89.pdf ; Forbus, Ferguson, Lovett, Gentner 2017 (Cognitive Science) https://groups.psych.northwestern.edu/gentner/papers/ForbusFergusonLovett&Gentner_2017.pdf ; spór Chalmers/French/Hofstadter vs Forbus, Gentner, Markman 1998 „Analogy just looks like high level perception”.
- SME realizuje etap mapowania teorii structure-mapping (dopasowanie relacji, zasada systematyczności; preferencja dla spójnych systemów relacji wyższego rzędu), większość kroków wielomianowa. Samokrytyka (2017): wczesny SME ograniczony do małych analogii, **ręcznie kodowanych reprezentacji** i bez integracji z resztą poznania. Copycat (Hofstadter & Mitchell; Mitchell 1993): analogia jako „percepcja wysokiego poziomu” — reprezentacje budowane w trakcie, stochastycznie; spór 1998 o to, czy reprezentacja może być dana z góry. Brak znalezionych niezależnych benchmarków porównujących oba systemy.
- Dla tezy: główny problem nie jest w mapowaniu, lecz w **wyborze reprezentacji i przywołaniu (access)** — ten sam wniosek co Gick & Holyoak u ludzi (K15).

**K47. Miary myślenia dywergencyjnego (DT) i RAT — trafność** — **[SN]**: Kim 2005 (Journal of Secondary Gifted Education) meta-analiza IQ–DT r=0,174 (~3% wspólnej wariancji); meta-analiza ok. 2021 (Gerver i in.): DT ma „umiarkowane do dużych” korelacje z twórczymi osiągnięciami w realnym świecie (bez liczby w snippecie); inne prace: DT „nękane brakiem trafności dyskryminacyjnej i kryterialnej”; warunki testu (limit czasu, instrukcje) zmieniają wyniki. Remote Associates Test — nie zweryfikowałem żadnej liczby. **Wniosek ostrożny: testy DT/RAT to słabe proxy realnej twórczości naukowej; nie używać ich wyników jako miary „dobrych pomysłów” maszyny.**

**K10 — uzupełnienie z pełnego tekstu SciMuse (arXiv 2405.17044)** — **[FT]**:
- Przewidywanie „wysokiego zainteresowania” (4–5 vs ≤3): AUC 67,4% (GPT-4o, ranking turniejowy Elo zero-shot), 63,2% (sieć nadzorowana na cechach grafu), 60,4% (GPT-3.5). Precision w top-5: 49,2% (sieć), 45,8% (GPT-4o). → przewidywalne powyżej losowego, ale słabo.
- **Dystans semantyczny między oceniającym a proponowanym współpracownikiem koreluje UJEMNIE z zainteresowaniem** (k=−0,309±0,027, ρ=−0,223); także cytowania współpracownika ujemnie (ρ≈−0,15). Autorzy: nie da się oddzielić efektu interdyscyplinarności od preferencji dla bliskości do własnej dziedziny (self-relevance) — oceniający jest jednym z dwóch końców dystansu. Zgodne kierunkowo z Chan, Dow, Schunn (K7): ludzie oceniają wyżej bliskie kombinacje.

**K48. Ludwig & Mullainathan — „Machine Learning as a Tool for Hypothesis Generation”** (2024, Quarterly Journal of Economics 139(2):751–827; NBER w31017). URL: https://www.nber.org/papers/w31017 — **[SN]**.
- Procedura: model uczony na pikselach zdjęć (mugshots) wyjaśnia do połowy przewidywalnej zmienności decyzji sędziów o areszcie (Mecklenburg County, NC); generowane są syntetyczne „zmorfowane” twarze różniące się przewidywanym ryzykiem; ludzie nazywają różnicę → hipotezy „well-groomed” i „heavy-faced”, niewyjaśnione przez demografię ani istniejącą psychologię i (wg autorów) nieznane nawet ekspertom.
- Dla tezy: wzorzec „maszyna znajduje sygnał, człowiek go nazywa” = podział pracy dwóch uczniów (jeden widzi, drugi formułuje pytanie/pojęcie). Ograniczenie: nowość sprawdzana przez autorów (ankiety), jeden zbiór danych.

**K49. Mellers i in. — „Psychological Strategies for Winning a Geopolitical Forecasting Tournament”** (2014, Psychological Science 25(5):1106–1115). URL: https://www.psychologicalscience.org/journals/psychological-science/0956797614524255/ — **[SN]**.
- Turniej IARPA (2 lata): trening (m.in. probabilistyczne rozumowanie), praca w zespołach i śledzenie najlepszych (tracking) „dramatycznie” zwiększyły trafność (Brier); połączenie z algorytmami agregacji najlepsze 2 lata z rzędu. **Dokładnych procentów nie zweryfikowałem** [PAM: trening ~10%, zespoły ~10% poprawy — niezweryfikowane].

**K50. Jingle-jangle fallacies i proliferacja konstruktów** — **[SN]**: Kelley 1927 (jangle = różne nazwy dla tego samego zjawiska); Hanfstingl i in. 2024 (Frontiers in Psychology, doi 10.3389/fpsyg.2024.1404060) https://www.frontiersin.org/articles/10.3389/fpsyg.2024.1404060/full — przyczyną jest luźne powiązanie teorii z operacjonalizacją; **obecne przeglądy i meta-analizy nie wykrywają tych błędów**; artykuł focal w psychologii I-O: liczba konstruktów ponad dwukrotnie wzrosła od 2013, postulat moratorium; Current Directions 2025: LLM jako narzędzie do wykrywania redundancji pojęciowej (bez wyników ilościowych w snippecie).
- Dla projektu: przypadek „nasz wynik = znane critical learning periods (Achille i in. 2017, arXiv 1711.08856) pod inną nazwą” to klasyczny **jangle**.

**K51. Kuhn — „The Structure of Scientific Revolutions”** (1962; rozdz. 6 „Anomaly and the Emergence of Scientific Discoveries”) — **[SN]** (fragmenty tekstu: https://home.csulb.edu/~cwallis/382/readings/690/Kuhn/kuhn.structure.pt4.pdf ; streszczenie https://www.litcharts.com/lit/the-structure-of-scientific-revolutions/chapter-6-anomaly-and-the-emergence-of-scientific-discovery).
- „Discovery commences with the awareness of anomaly” — odkrycie zaczyna się od rozpoznania, że natura naruszyła oczekiwania paradygmatu; następuje okres dostosowywania kategorii, aż anomalia staje się oczekiwana — wtedy odkrycie jest zakończone (proces, nie chwila).
- „Anomaly appears only against the background provided by the paradigm. The more precise and far-reaching that paradigm is, the more sensitive an indicator it provides of anomaly.” → **anomalia wymaga precyzyjnego modelu oczekiwań**; bez predykcji nie ma zaskoczenia. Krytyka: Lakatos (zarzut irracjonalizmu).

## Słowa kluczowe i nazwy zjawisk

- **Ludzie, praktyka naukowa:** in vivo / in vitro cognition (Dunbar), local / regional / remote analogies, distributed reasoning, unexpected findings, methodological explanation first, anomaly, normal science, paradigm, awareness of anomaly, abduction (Peirce), strong inference, crucial experiment, multiple working hypotheses (Chamberlin, nieczytane), Quine–Duhem problem, serendipity, „chance favors the prepared mind”.
- **Analogia i twórczość:** structure-mapping theory, systematicity principle, relational vs surface similarity, analogical access / retrieval problem, hint effect, near vs far analogy, conceptual distance, inspiration sources, incubation effect, preparation period, divergent thinking (DT), Remote Associates Test (RAT), convergent / criterion validity, high-level perception (Copycat), Structure-Mapping Engine (SME).
- **Nauka o nauce:** atypical combinations, median conventionality, tail novelty, hit paper (top 5% / 10% / 1%), novelty score U / W, first-time journal combinations, delayed recognition, sleeping beauties, bias against novelty, disruption index / CD index (DI1, DI5), consolidation vs disruption, citation inflation, triadic closure, zero-backward-citation works (0-bcite), burden of knowledge, team size and disruption, scientific outsiders, surprisal / surprise of combinations, content vs context novelty, hypergraph embedding.
- **Maszyny:** literature-based discovery (LBD), ABC model, undiscovered public knowledge, open vs closed discovery, B-terms, replication of discoveries, time-slicing evaluation, link prediction, semantic network, Science4Cast, latent knowledge in word embeddings, human-aware AI, alien hypotheses, knowledge graph + LLM ideation (SciMuse), Bayesian surprise, belief elicitation, MCTS with progressive widening, open-ended autonomous scientific discovery (ASD), co-scientist, tournament evolution / Elo, lab-in-the-loop, rediscovery benchmark, data contamination / knowledge cutoff leakage, novelty search, stepping stones, deception, behavior characterization, quality-diversity, ML-as-hypothesis-generator (morphing).
- **Ocena nowości:** inter-rater agreement (Cohen κ), consistency experiment, LLM-as-judge, pointwise vs pairwise judging, framing sensitivity, novelty mirage, literature-grounded novelty assessment, prior-art search, reinvention (Tai’s model), jingle-jangle fallacies, construct proliferation, renamed known phenomena, failure to identify sources of empirical gains, mathiness, metric-learning reality check.
- **Metoda:** many analysts / crowdsourced analysis, garden of forking paths, multiverse analysis, hidden universe of uncertainty, preregistration, Registered Reports, adversarial collaboration, devil’s advocacy, dialectical inquiry, red team, forecasting training / teaming / tracking, Brier score, null model / random baseline, blind analysis (nieczytane).

## Wyniki negatywne i spory

1. **Spadek „zakłócenia” nauki — spór otwarty.** Park i in. 2023: spadek CD w 45 mln prac. Holst i in. 2024: spadek dla prac znika po usunięciu rekordów z 0 referencji (błąd seaborn). Petersen i in.: citation inflation czyni CD bezużytecznym między epokami. Park i in. 2025: spadek odporny na dane i kryteria krytyków. Nie znalazłem niezależnego rozstrzygnięcia (K2–K5).
2. **Daleka analogia nie daje lepszych pomysłów w danych projektowych.** Chan, Dow, Schunn 2015: zależność odwrotna; SciMuse: dystans ujemnie skorelowany z zainteresowaniem (K7, K10). To wynik negatywny dla popularnej tezy „daleko = przełom”.
3. **Graf wiedzy nie pomógł LLM wymyślać ciekawszych pomysłów** (SciMuse: pary pojęć z grafu ≈ GPT z tytułów; wysoka przewidywana cytowalność → słaba tendencja do NIŻSZEGO zainteresowania, 1,94σ) (K10).
4. **Analogie LLM nie generalizują na warianty kontrfaktyczne** (Lewis & Mitchell vs Webb i in.) (K13).
5. **Strong inference bez dowodu ilościowego**; krytyka filozoficzna i historyczna (K27).
6. **Many-analysts: spór o interpretację.** Breznau: 95,2% wariancji niewyjaśnione; Auspurg & Brüderl: przeszacowanie, gdy zespoły testują różne estymandy (K17, K18).
7. **Sędziowie nowości LLM są kruchy**; dedykowane ewaluatory przegrywają z tanim promptem; retrieval może szkodzić (K23); „novelty mirage” (K24).
8. **Agenci odkryć: fałszywe i nieodtwarzalne wyniki.** KOSMOS 1/3 fałszywe wobec modelu zerowego (K40); FIRE-Bench <50 F1, duża wariancja (K41); AutoDiscovery: 1/3 zaskoczeń modelu nie zaskakuje ekspertów, a LLM dodaje atrybuty spoza danych (K11). Wcześniej w projekcie: 42% nieudanych eksperymentów AI Scientist, 24% plagiat-podobne.
9. **Ewaluacja LBD metodologicznie słaba**, oparta na dwóch słynnych przypadkach i przyszłych współwystąpieniach (K26).
10. **Bibliometryczne wskaźniki nowości słabo trafne:** W bez trafności zbieżnej; DI1/DI5 ujemnie z tagiem „new finding” (do weryfikacji) (K36, K37).
11. **Pozorny postęp w ML:** metric learning — dwukrotne zyski marginalne po wyrównaniu warunków (K33).
12. **Adversarial collaboration nie dała zwycięzcy** (COGITATE); spór przeniósł się na pytanie, czy IIT jest naukowa (K45).

## Niespójności i sprzeczności

1. **Paradoks dystansu.** Bliskie źródła dają lepsze pomysły w ocenie ekspertów (Chan i in.; SciMuse ρ=−0,223), a zaskakujące, odległe kombinacje i outsiderzy dają 2–5× więcej hitów cytowań (Shi & Evans; Uzzi — ogon). *Możliwe wyjaśnienie:* różne wyniki (natychmiastowa ocena vs cytowania po latach) plus opóźnione uznanie nowości (Wang i in.). Dlatego „ocena ekspertów teraz” i „wpływ później” mogą być ujemnie skorelowane dla dalekich pomysłów. Nie jest to zweryfikowane; to kandydat na tezę T-B2-2.
2. **Ocena nowości pomysłów LLM: ludzie vs ludzie.** Wcześniejsze ustalenie projektu (Si i in.): eksperci oceniali pomysły LLM jako BARDZIEJ nowe przed wykonaniem. Old Ideas (K23): ekspert wybrał pomysł ludzki w 30/30 parach i nie uznał za nowy żadnego generowanego. RQ-Bench (K24): eksperci wolą pytania autorów. *Różnice, które mogą to wyjaśnić:* silny pipeline z nadgeneracją i rankingiem vs „waniliowy” generator, pełne pomysły vs pytania badawcze, normalizacja stylu, jeden ekspert vs wielu. Nie rozstrzygnięte; nie wolno łączyć tych wyników w jedną liczbę „czy LLM są nowatorskie”.
3. **AutoDiscovery opiera się na Shi & Evans** (surprisal przewiduje wpływ), ale mierzy zaskoczenie MODELU, nie dziedziny. 33% niezgodności z ekspertami pokazuje, że to różne wielkości. Uzasadnienie przeniesione z poziomu populacji na poziom pojedynczego modelu jest niesprawdzone.
4. **Co-Scientist: zmienny abstrakt.** Wersja bieżąca (K12) eksponuje AML in vitro. Wcześniejsze wersje i prasa (SN) eksponowały zwłóknienie wątroby i cf-PICI, gdzie „odkrycie” zgadzało się z wynikiem znanym zespołowi, ale nieopublikowanym (test retrospektywny z ukrytą odpowiedzią). Przed cytowaniem sprawdzić, która wersja zawiera które twierdzenie.
5. **Gick & Holyoak — rozbieżne liczby wtórne:** 75% vs 92% po podpowiedzi; 8% vs „~30%” bez podpowiedzi (to drugie z mojej pamięci — [PAM]). Wymaga oryginału.
6. **Wu, Wang, Evans: 65 mln vs 50 mln elementów** między wersjami (preprint vs Nature). Dodatkowo opierają się na indeksie CD, który K4 uznaje za obciążony korelacją z wielkością zespołu.
7. **Wiarygodność LLM-judge: wyniki autorów systemów vs niezależne.** 75–86% zgodności (K25, praca autorów systemu, prace ludzkie) vs ≤22% zgodności człowiek–LLM i niestabilność (K23, K24, prace niezależne, pomysły generowane). Rozbieżność pasuje do wzorca: walidacja na innym rozkładzie niż zastosowanie.
8. **Breznau vs krytyka:** „>95% niewyjaśnione” vs „przeszacowanie”; obie strony mogą mieć rację dla różnych definicji „tej samej hipotezy”.
9. **Wewnątrz projektu:** jeśli plan rundy (PLAN.md) opiera „bramkę nowości” tez na wyszukiwaniu przez agenta LLM, to K23 (retrieval pomaga mało, ramowanie odwraca werdykty) przeczy założeniu, że taka bramka jest wiarygodna. Przypadek „critical learning periods” to empiryczny dowód z samego projektu.
10. **Dunbar — liczby popularne vs moja pamięć:** „ponad połowa wyników nieoczekiwana” (SN) jest spójne z [PAM], ale odsetka analogii lokalnych nie potwierdziłem. Nie budować tez na rozkładzie analogii lokalnych i odległych.

## Luki i kandydaci na tezy

Zapytania faktycznie użyte w tym wątku (wspólne dla poniższych tez; przy każdej tezie wskazuję numery):
- WebSearch: (1) „Dunbar in vivo molecular biology labs analogies unexpected findings percentage local distant analogies”; (2) „Park Leahey Funk 2023 disruption decline critique citation inflation dataset artefacts”; (3) „Uzzi Mukherjee Stringer Jones 2013 atypical combinations 17.9 million papers hit probability”; (4) „Chan Dow Schunn 2015 conceptually distant sources of inspiration design ideas results”; (5) „open-ended scientific discovery Bayesian surprise LLM AutoDS arXiv 2025”; (6) „Gick Holyoak 1980 radiation problem percent solved without hint with hint analogical transfer”; (7) „Sio Ormerod 2009 meta-analysis incubation effect problem solving effect size number of studies”; (8) „Silberzahn 2018 many analysts 29 teams red cards odds ratio range 0.89 2.93”; (9) „Tshitoyan 2019 word embeddings thermoelectric predictions years before discovery materials science literature”; (10) „literature-based discovery evaluation time-slicing replicating Swanson discoveries Raynaud fish oil magnesium migraine review”; (11) „Platt strong inference 1964 critique O'Donohue Buchanan weaknesses Fudge fifty years”; (12) „NeurIPS 2021 consistency experiment accepted papers rejected by second committee fraction Beygelzimer”; (13) „LLM novelty assessment research ideas agreement with expert reviewers literature-grounded novelty checker 2025”; (14) „Wu Wang Evans 2019 Nature large teams develop small teams disrupt 65 million papers patents software”; (15) „Wang Veugelers Stephan 2017 bias against novelty in science novel papers top 1% delayed recognition”; (16) „Jones 2009 burden of knowledge death of the renaissance man age at first invention team size increase”; (17) „Lehman Stanley novelty search abandoning objectives deceptive maze results stepping stones criticism”; (18) „Tai 1994 Diabetes Care mathematical model trapezoidal rule rediscovered area under curve citations”; (19) „Kevin Dunbar "How scientists think" analogies lab meetings unexpected findings proportion within-organism other-organism non-biological”; (20) „Scheel Schijen Lakens 2021 registered reports 44% positive results 96% standard literature”; (21) „devil's advocacy dialectical inquiry meta-analysis Schwenk 1990 decision quality effect size”; (22) „adversarial collaboration outcomes evaluation Clark Tetlock 2023 COGITATE consciousness theories results neither theory”; (23) „Bornmann disruption index validity peer assessments F1000 "new finding" tags correlation”; (24) „prospective evaluation LLM-generated biological hypotheses experimentally tested fraction confirmed 2025 2026”; (25) „hypothesis rediscovery benchmark data contamination knowledge cutoff LLM scientific discovery leakage retrospective evaluation”; (26) „divergent thinking tests predictive validity creative achievement meta-analysis Kim 2008 Said-Metwaly”; (27) „Structure-Mapping Engine Falkenhainer Forbus Gentner 1989 Copycat Hofstadter Mitchell analogy evaluation limitations”; (28) „Ludwig Mullainathan 2024 machine learning as a tool for hypothesis generation QJE mugshots judges novel hypothesis”; (29) „Mellers Tetlock 2014 psychological strategies winning geopolitical forecasting tournament training teaming improvement percent Brier”; (30) „jingle-jangle fallacy construct proliferation redundant constructs renamed same phenomenon psychology study”; (31) „Kuhn anomaly scientific discovery "awareness of anomaly" Structure of Scientific Revolutions discovery commences”.
- Europe PMC REST (search): (E1) TITLE:"hidden universe of uncertainty"; (E2) TITLE:"Variability in the analysis of a single neuroimaging dataset by many teams"; (E3) TITLE:"Likelihood of Null Effects of Large NHLBI Clinical Trials Has Increased over Time"; (E4) TITLE:"An Excess of Positive Results"; (E5) TITLE:"Surprising combinations of research contents and contexts"; (E6) TITLE:"literature-based discovery" AND (evaluation OR review). Pełne teksty: PMC9636921, PMC4526697, PMC10039062.
- arXiv (abs/html): 2402.14583, 2306.01949, 2503.00184, 2306.01495, 2405.17044, 2507.00310v3, 2502.18864, 2210.00881, 2402.08955, 2610.02022, 2606.12071, 2003.08505, 1807.03341, 2306.03262, 1910.03233, 1911.08775, 2308.02383, 2505.13400, 2405.12258, 2602.02905, 2511.13825. (1709.06138 okazał się błędnym ID — inna praca.)

### T-B2-1. Zaskoczenie po bramce błędu i modelu zerowego („najpierw podejrzewaj błąd”)
- **Teza:** W parze pytający–odpowiadający nagroda pytającego = Bayesian surprise odpowiadającego, **liczona tylko dla wyników, które przeszły (a) replikację/alternatywną implementację i (b) test przeciw losowemu modelowi zerowemu**, daje więcej prawdziwych odkryć na jednostkę budżetu niż surowa Bayesian surprise i niż LLM-judge „interestingness”.
- **Uzasadnienie:** Dunbar: naukowcy najpierw przypisują anomalię metodzie, teorię zmieniają dopiero przy wzorcu (K35). AutoDiscovery: surowa surprise bije interestingness, ale 1/3 zaskoczeń nie zaskakuje ekspertów, a LLM wprowadza atrybuty spoza danych (K11). KOSMOS: 1/3 hipotez fałszywa wobec modelu zerowego (K40). Kuhn: anomalia ma sens tylko na tle precyzyjnego modelu (K51).
- **Zapytania:** (1), (5), (19), (24), (31); arXiv 2507.00310, 2511.13825.
- **Tani test (do falsyfikacji):** (i) **tabelaryczne dane syntetyczne z zasadzonymi zależnościami i zasadzonymi „glitchami”** (znana prawda): porównać precyzję i czułość odkryć dla trzech nagród; teza obalona, jeśli bramka nie podnosi precyzji o ≥15 pp albo obniża czułość o >20%. (ii) **proceduralne środowisko RL z ukrytymi regułami i szumem czujników** (np. siatka z ukrytymi przyczynowymi mechanikami): ten sam porównany odsetek prawdziwych vs fałszywych reguł odkrytych w stałym budżecie kroków.

### T-B2-2. Rdzeń konwencjonalny + mały daleki ogon; natychmiastowa ocena karze ogon
- **Teza:** Propozycje złożone w ~80–90% z bliskich elementów i w niewielkiej części z odległego elementu mają wyższą **opóźnioną** wartość niż propozycje całkiem bliskie i całkiem dalekie. Ich **natychmiastowa** ocena (sędzia LLM lub ekspert) jest jednocześnie niższa niż ocena propozycji bliskich, czyli korelacja ocena teraz vs wartość później jest ujemna dla dalekich propozycji.
- **Uzasadnienie:** Uzzi (K1): 9,11 vs 5/100. Shi & Evans (K14): zaskakujące kombinacje 2–5×. Wang i in. (K29): opóźnione uznanie i kara w IF. Chan i in. (K7) i SciMuse (K10): natychmiastowe oceny preferują bliskie.
- **Zapytania:** (3), (4), (15), (2); E5; arXiv 2405.17044.
- **Tani test:** (i) **synteza programów / library learning**: propozycje nowych prymitywów łączących funkcje z tej samej vs odległych bibliotek DSL; „wartość później” = liczba zadań rozwiązanych dzięki prymitywowi po N kolejnych rundach, „ocena teraz” = sędzia LLM; teza obalona, jeśli mieszanka nie wygrywa w wartości później albo korelacja nie jest ujemna dla dalekich. (ii) **time-sliced graf pojęć z literatury** (typu Science4Cast): kombinacje bliskie, mieszane i dalekie zaproponowane na danych do roku t; ocena natychmiastowa przez LLM vs realizacja i cytowania po t+3.

### T-B2-3. Wąskim gardłem łączenia kropek jest przywołanie, nie mapowanie
- **Teza:** W systemach LLM i agentach dostarczenie jawnego kandydata-analogu (odpowiednik „podpowiedzi” Gick & Holyoak) poprawia rozwiązywanie zadań strukturalnie analogicznych **bardziej niż** poprawa kroku mapowania (np. dłuższe rozumowanie przy podanym analogu). W parze modeli najwięcej daje rola „dostawcy analogów”.
- **Uzasadnienie:** Gick & Holyoak: ~8% → ~75–92% po podpowiedzi (K15, SN). SME: problemem są reprezentacje i skala, nie samo mapowanie (K46). LLM zawodzą na wariantach kontrfaktycznych (K13).
- **Zapytania:** (6), (27); arXiv 2402.08955.
- **Tani test:** (i) **kontrfaktyczne zadania analogii literowych** (permutowany alfabet, jak u Lewis & Mitchell): warunki brak analogu / analog w kontekście bez wskazania / analog z podpowiedzią / więcej rozumowania; teza obalona, jeśli zysk z podpowiedzi ≤ zysku z rozumowania. (ii) **zadania siatkowe typu ARC z rozwiązanym zadaniem-źródłem w puli 100 zadań**: retrieval przez drugi model vs brak retrievalu vs dłuższe przeszukiwanie.

### T-B2-4. Ślepa, parowa, wielokrotna bramka nowości wykrywa „jangle” lepiej niż pojedynczy sędzia LLM
- **Teza:** Protokół (a) bez etykiety „nasze”, (b) porównanie parami z konkretną znaną pracą, (c) wyszukiwanie pod ≥3 synonimami i w ≥2 sąsiednich dziedzinach, (d) dwóch niezależnych sędziów, rozbieżność = „nierozstrzygnięte” wykrywa **przemianowane znane zjawiska** co najmniej o 20 pp częściej niż pojedynczy sędzia LLM z retrieval.
- **Uzasadnienie:** K23: ramowanie odwraca >½ werdyktów, retrieval pomaga mało. K24: zgodność człowiek–LLM ≤22%. K50: przeglądy i meta-analizy nie wykrywają jangle. K32: Tai — nowość względem lokalnej wiedzy. Przypadek projektu: critical learning periods.
- **Zapytania:** (13), (18), (30), (12); arXiv 2610.02022, 2606.12071, 2306.03262.
- **Tani test:** (i) **zbiór ~30 znanych par „to samo zjawisko, inna nazwa” w ML** (np. critical learning periods vs nasz wynik; inne pary do zebrania) plus 30 par kontrolnych naprawdę różnych: czułość i swoistość protokołu vs pojedynczy sędzia. (ii) **pary z OpenReview z jednomyślnymi etykietami nowości** (konstrukcja jak w K23) w innej dziedzinie (np. psychologia: pary konstruktów jangle z literatury I-O).

### T-B2-5. Dwie niezależne syntezy tych samych notatek: część wspólna precyzyjniejsza niż pojedyncza synteza
- **Teza:** Dwa agenty syntetyzujące niezależnie te same 20+ plików notatek wskażą zbiory „połączeń/tez” o niskim pokryciu (<50%), jak w badaniach many analysts. **Część wspólna** będzie miała wyższą precyzję (więcej połączeń prawdziwych w źródłach) niż każda synteza osobno, a rozbieżności skupią się tam, gdzie notatki opierają się na [SN]/[PAM].
- **Uzasadnienie:** Silberzahn (K17) i Breznau (K18): rozrzut niewyjaśniony ekspertyzą; NeurIPS (K21): pojedyncza ocena prawie losowa na marginesie; Mellers (K49): zespoły i śledzenie poprawiają trafność.
- **Zapytania:** (8), (12), (29); E1, E2; PMC9636921.
- **Tani test:** (i) **korpus notatek projektu**: dwa agenty bez wglądu, top-15 połączeń każdy; weryfikacja u źródła losowej próbki połączeń; teza obalona, jeśli precyzja części wspólnej ≤ precyzji pojedynczej syntezy. (ii) **syntetyczny korpus 20 plików z zasadzonymi prawdziwymi powiązaniami i wabikami** (powiązania pozorne przez wspólne słowa, różne znaczenie): precyzja i czułość pojedynczych syntez vs części wspólnej vs sumy.

### T-B2-6. Pytający świadomy partnera („human-aware” wewnątrz pary) bije pytającego maksymalizującego własne zaskoczenie
- **Teza:** Pytający, który modeluje, co odpowiadający już przewiduje, i wybiera pytania o największym oczekiwanym zaskoczeniu **dla odpowiadającego** (lub dla pary), prowadzi do szybszego wzrostu kompetencji pary niż pytający maksymalizujący własną niepewność. Analogiczne „alien” pytania (unikanie tego, co para i tak zbada) dają większe przyrosty, ale niższą natychmiastową ocenę.
- **Uzasadnienie:** Sourati & Evans (K8): modelowanie rozkładu ekspertów do +400% w predykcji odkryć, a odwrócenie daje „alien”. Shi & Evans (K14): zaskoczenia pochodzą „między” zespołami. Ludwig & Mullainathan (K48): podział ról. Kuhn: zaskoczenie zależy od modelu oczekiwań (K51).
- **Zapytania:** (5), (28), (31); arXiv 2306.01495, 2507.00310; E5.
- **Tani test:** (i) **dwuagentowe środowisko RL z proceduralnie generowanymi poziomami**, w którym pytający wybiera poziomy/zadania dla ucznia: wybór wg modelu ucznia vs wg własnej niepewności vs losowo; miara: kompetencja ucznia na odłożonych poziomach po stałym budżecie. (ii) **para LLM na zbiorach DiscoveryBench-podobnych (dane tabelaryczne)**: pytania wybierane wg przewidywanego zaskoczenia partnera vs własnego; miara: liczba prawdziwych zależności przyswojonych przez partnera (test na odłożonych pytaniach).

### T-B2-7. Inkubacja maszynowa: odroczony powrót do porzuconych hipotez
- **Teza:** Kolejka porzuconych hipotez wracających dopiero po „dłuższym przygotowaniu” (po N nowych obserwacjach albo nowych umiejętnościach) daje więcej rozwiązań na budżet niż natychmiastowe ponowienie albo trwałe porzucenie.
- **Uzasadnienie:** Sio & Ormerod (K16): d≈0,29, większy efekt po dłuższym przygotowaniu, mniejszy przy obciążeniu w przerwie. Testów maszynowych nie znalazłem (luka, priorytet niski).
- **Zapytania:** (7).
- **Tani test:** (i) **synteza programów z rosnącą biblioteką** (zadania nierozwiązane wracają po dodaniu k nowych prymitywów vs od razu vs nigdy). (ii) **dowodzenie twierdzeń / łamigłówki z lematami**: odroczone ponowienie po zdobyciu nowych lematów; teza obalona, jeśli zysk <5% rozwiązanych zadań przy tym samym budżecie.

### Luki ogólne (bez tez)
- Liczby Dunbara (analogie lokalne vs odległe) — wymagają oryginału (Dunbar 1995, 1997).
- Brak danych ilościowych o strong inference, red-teamingu (wielkość efektu), blind analysis i „consider the opposite” w nauce.
- Brak dużego, prospektywnego badania trafności hipotez LLM z mianownikiem i bazowym wskaźnikiem dla hipotez losowych lub ludzkich.
- Brak benchmarku „renamed phenomena / jangle” dla ML; brak badań many-analysts dla syntez literatury.
- NARPS (PMC7771346) nie był w otwartym dostępie; liczb nie czytałem.
