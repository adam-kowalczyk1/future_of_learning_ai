# Dlaczego sieci neuronowe nie uogólniają na nowe reguły i kombinacje, a ludzie (i zwierzęta) tak — diagnoza pod projekt poprawek

Stan na 2026-12-10. Etykiety przy każdym twierdzeniu:
- **[PEŁNY]** — przeczytałem pełny tekst lub pełną stronę HTML pracy w tej sesji.
- **[ABS]** — przeczytałem abstrakt lub stronę arXiv.
- **[SNIPPET]** — tylko fragment z wyszukiwarki lub opis z drugiej ręki.
- **[PAM]** — z mojej pamięci (wiedza do połowy 2026). W tej sesji tego nie sprawdziłem, więc przed cytowaniem trzeba to zweryfikować.

Ograniczenie techniczne: domeny `nature.com` i `ar5iv.labs.arxiv.org` są w tej sesji zablokowane (błąd DNS). Dlatego dokładnych liczb z Webb, Holyoak i Lu (2023, Nature Human Behaviour) nie odczytałem ze źródła.

---

## Pytanie 1. Mechanizmy porażki: shortcut learning, interpolacja i ekstrapolacja, problem wiązania, debata o systematyczności, teoria uogólniania kompozycyjnego 2024–2026 (kiedy jest możliwe i przy jakich danych)

### Takeaway
Sieć uczy się najtańszej reguły, która wystarcza na danych treningowych (skrót). Gdy w danych nie ma przykładów rozróżniających „prawdziwą” regułę od skrótu, nic nie zmusza jej do nauczenia się tej prawdziwej. Prace teoretyczne z lat 2025–2026 mówią w praktyce jedno: uogólnianie kompozycyjne jest możliwe, ale tylko wtedy, gdy trening **pokrywa** przestrzeń części składowych (każdy moduł lub prymityw musi wystąpić w wielu różnych kontekstach). Ludzka przewaga polega na tym, że człowiek wnosi gotowe prymitywy, wiązanie ról ze zmiennymi i aktywne testowanie hipotez. Nie musi więc mieć tego pokrycia w danych z jednego zadania.

### Cited Findings

**Shortcut learning**
- [ABS] Geirhos i in. (2020, *Nature Machine Intelligence*, perspektywa) definiują skróty jako „reguły decyzyjne, które działają na standardowych benchmarkach, ale nie przenoszą się” na trudniejsze warunki testowe, np. świat rzeczywisty. Twierdzą też, że wiele różnych problemów deep learningu to objawy tego samego zjawiska. Analogie wskazują w psychologii porównawczej, edukacji i lingwistyce: zwierzęta i uczniowie też uczą się skrótów. Praca nie zawiera nowych liczb eksperymentalnych. Zaleca zmianę sposobu benchmarkowania na testy poza rozkładem treningowym (o.o.d.). — [arXiv 2004.07780](https://arxiv.org/abs/2004.07780)
- [PAM] Klasyczne przykłady skrótów zebrane w tej perspektywie:
  - CNN na ImageNecie opierają się na teksturze zamiast kształtu. Wynika to z eksperymentu z obrazami o sprzecznych wskazówkach (kot z teksturą słonia) w Geirhos i in. 2019, ICLR.
  - Krowy na plaży nie są rozpoznawane, bo model nauczył się tła trawy (Beery i in. 2018).
  - Modele NLI korzystają z heurystyki nakładania się słów; pokazuje to zbiór HANS (McCoy i in. 2019).
- [PEŁNY] W benchmarkach typu Raven skróty są wbudowane w generator. W oryginalnym zbiorze RAVEN poprawną odpowiedź dało się odgadnąć bez patrzenia na kontekst, z samego zbioru odpowiedzi. Dlatego powstał I-RAVEN. Autorzy A-I-RAVEN piszą, że na I-RAVEN i I-RAVEN-Mesh różnica między walidacją a testem jest „pomijalna, bo oba podziały mają ten sam rozkład”. — [arXiv 2406.11061 (HTML v2)](https://arxiv.org/html/2406.11061v2)
- [PAM] Context-blind baseline na oryginalnym RAVEN osiągał bardzo wysoką trafność. Hu i in. 2021, AAAI, raportują rząd wielkości około 70–90%; dokładną liczbę trzeba sprawdzić.

**„Sieci interpolują” kontra „w wysokim wymiarze wszystko jest ekstrapolacją”**
- [SNIPPET/ABS] Balestriero, Pesenti i LeCun (2021) definiują interpolację jako punkt wewnątrz otoczki wypukłej danych treningowych. Pokazują, że przy wymiarze powyżej około 100 interpolacja w tym sensie „prawie na pewno nigdy nie zachodzi”. Wniosek: geometryczna definicja interpolacji i ekstrapolacji nie mówi, czy model dobrze uogólnia. — [arXiv 2110.09485](https://arxiv.org/abs/2110.09485)
- Wniosek dla nas: argument „sieci tylko interpolują” trzeba sformułować inaczej. Chodzi nie o otoczkę wypukłą pikseli, ale o to, czy kombinacja czynników lub reguł w teście ma wsparcie w treningu. To podejście „coverage”, opisane niżej.

**Problem wiązania (binding)**
- [ABS] Greff, van Steenkiste i Schmidhuber (2020) twierdzą, że główną przyczyną braku ludzkiego uogólniania jest niezdolność sieci do dynamicznego i elastycznego wiązania informacji rozproszonej po sieci. Bez tego nie powstają reprezentacje symbolopodobne (obiekty), które są potrzebne do systematycznego uogólniania. Rozkładają problem na trzy części:
  1. **segregacja** — wydzielenie bytów z surowego wejścia;
  2. **reprezentacja** — utrzymanie bytów jako rozdzielonych w reprezentacji wewnętrznej;
  3. **kompozycja** — użycie bytów do nowych wnioskowań i zachowań.

  Proponują kombinację biasów indukcyjnych, np. sloty obiektowe i iteracyjne grupowanie, zamiast doklejania osobnego modułu symbolicznego. — [arXiv 2012.05208](https://arxiv.org/abs/2012.05208)

**Debata o systematyczności (Fodor i Pylyshyn, Marcus)**
- [PEŁNY] Lake i Baroni (2023, *Nature*) streszczają zarzut Fodora i Pylyshyna (1988) tak: sieci „nie mają tego rodzaju systematyczności i dlatego nie są wiarygodnymi modelami poznawczymi”. — [PMC10620072](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072)
- [PAM] Marcus (1998, *Cognitive Psychology*; 2001, *The Algebraic Mind*) pokazał, że sieć wytrenowana na funkcji tożsamości na części cech (np. bitów) nie uogólnia jej na wartości cech niewidziane w treningu („training space”). Marcus i in. (1999, *Science*) pokazali, że 7-miesięczne niemowlęta po 2 minutach ekspozycji odróżniają wzorce ABA i ABB na nowych sylabach. To argument, że ludzie mają operacje na zmiennych już we wczesnym okresie życia.
- [PEŁNY] Standardowy seq2seq na SCAN ma 99,27% błędów (exact match) w podziale „add jump”. Model widzi „jump” tylko w izolacji i musi go skomponować. Na „around right” ma 51,13% błędów, na „opposite right” 100%. MLC (transformer meta-uczony na strumieniu zadań kompozycyjnych) schodzi do 0,22%, 0,04% i 0,06% błędów. Na podziale długości (length split) MLC nadal ma **100% błędów**. Produktywność, czyli dłuższe wyjścia niż w treningu, pozostaje więc nierozwiązana. — [PMC10620072](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072)
- [SNIPPET] Preprint z 2026 r. (arXiv 2606.14512) twierdzi, że wnioski MLC są „przedwczesne” i że model ma trudności z nauką nawet prostych reguł. Nie zweryfikowałem tego. — [arXiv 2606.14512](https://arxiv.org/pdf/2606.14512)

**Teoria uogólniania kompozycyjnego 2025–2026: warunki na dane**
- [ABS] **Coverage principle** (Chang i in., arXiv 2505.20278, v3 z 2 marca 2026). Dopasowywanie wzorców formalizują jako równoważność funkcjonalną: dwa fragmenty wejścia dają ten sam wynik przy reszcie wejścia ustalonej. Ustalenia:
  1. Sukces na danym przykładzie dobrze przewiduje **liczba kontekstów, które „świadczą”** o tej równoważności.
  2. Udowadniają ciasną granicę złożoności próbkowej dla struktury dwuskokowej (two-hop). Wykładnik prawa skalowania danych zgadza się z eksperymentem w zakresie 20× parametrów, zarówno dla Transformera, jak i Mamby.
  3. **Wieloznaczność ścieżki** (zmienna wpływa na wynik kilkoma drogami) to bariera strukturalna. Model nie tworzy wtedy jednej reprezentacji pośredniej.
  4. Chain-of-Thought zmniejsza potrzebne dane, ale nie usuwa problemu wieloznaczności ścieżki.

  — [arXiv 2505.20278](https://arxiv.org/abs/2505.20278)
- [SNIPPET] Według streszczenia wyszukiwarki ta sama praca mówi, że niezawodne uogólnianie na zadaniu dwuskokowym wymaga danych rosnących **co najmniej kwadratowo** z rozmiarem zbioru tokenów. Abstrakt na arXiv nie podaje formy funkcji, więc tę liczbę trzeba sprawdzić w pełnym tekście. — [ResearchGate](https://www.researchgate.net/publication/392133312_The_Coverage_Principle_A_Framework_for_Understanding_Compositional_Generalization)
- [ABS] Redhardt, Akram i Schug (NeurIPS 2025, Spotlight), „Scaling can lead to compositional generalization”. Samo skalowanie danych i modelu daje uogólnianie kompozycyjne, **pod warunkiem że rozkład treningowy wystarczająco pokrywa przestrzeń zadań**. Wyniki:
  - Dowodzą, że zwykły MLP aproksymuje szeroką klasę rodzin zadań kompozycyjnych z liczbą neuronów **liniową w liczbie modułów**.
  - Gdy sieć uogólnia, składniki zadania da się liniowo odczytać z aktywacji. Ta miara koreluje z porażkami modeli text-to-image w składaniu znanych pojęć.

  — [arXiv 2507.07207](https://arxiv.org/abs/2507.07207)
- [SNIPPET] Z tej samej pracy: wsparcie zadań niekompozycyjne lub rozłączne oraz **rzadkie występowanie kilku modułów** szkodzą uogólnianiu kompozycyjnemu. — [arXiv 2507.07207](https://arxiv.org/html/2507.07207)
- [SNIPPET] „Does Data Scaling Lead to Visual Compositional Generalization?” (arXiv 2507.07102): o uogólnianiu kompozycyjnym w wizji decyduje **różnorodność danych, a nie ich ilość**. — [arXiv 2507.07102](https://arxiv.org/html/2507.07102.pdf)
- [SNIPPET] Nowsze prace z 2026 r. (daty do weryfikacji):
  - arXiv 2611.13498 wprowadza ciągłą miarę „module coverage”, od próbkowania jednorodnego do skrajnych naruszeń wsparcia, oraz procedurę budowy podziałów train/test z kontrolowanym przesunięciem pokrycia. — [arXiv 2611.13498](https://arxiv.org/pdf/2611.13498)
  - arXiv 2606.10153 formalizuje pokrycie całkowite i brzegowe kombinacji atrybutów i podaje dolną granicę pokrycia potrzebnego do uogólniania. — [arXiv 2606.10153](https://arxiv.org/html/2606.10153)

### Inferences
- Wszystkie te mechanizmy sprowadzają się do jednej diagnozy. Sieć uczy się funkcji, którą wyznaczają dane, a nie reguły, którą miał na myśli projektant. Jeśli prymityw (np. reguła „Progression” na atrybucie „Type”) nigdy nie pojawił się w treningu, nawet dobry model nie ma podstaw, żeby go poprawnie złożyć. A-I-RAVEN robi dokładnie to: trening zawiera dla wybranego atrybutu tylko regułę „Constant”. Patrz pytanie 4.
- Z tego wynikają trzy dźwignie projektowe:
  1. **Dane:** zaplanowane pokrycie prymitywów w wielu kontekstach, różnorodność zamiast wolumenu, unikanie modułów rzadkich.
  2. **Architektura:** wiązanie i sloty, rozdzielenie ról od wypełniaczy, odczytywalność składników jako diagnostyka.
  3. **Trening:** meta-uczenie na strumieniu zadań kompozycyjnych (MLC). Ono jednak nie rozwiązuje uogólniania na długość.
- Liniowa odczytywalność składników z aktywacji (Redhardt i in.) to tania miara do monitorowania własnych modeli, zanim pojawi się test o.o.d.

### Gaps
- Nie odczytałem dokładnego wykładnika ani „kwadratowej” granicy z pełnego tekstu Chang i in. Abstrakt podaje tylko, że wykładnik istnieje i zgadza się z eksperymentem.
- Nie zweryfikowałem preprintu krytycznego wobec MLC (2606.14512) ani dat prac 2606 i 2611.
- Konkretne liczby z klasycznych przykładów skrótów (texture bias, HANS, context-blind RAVEN) są z pamięci.

---

## Pytanie 2. Jak ludzie rozwiązują Raven i jak uogólniają reguły: structure-mapping, indukcja reguł, pamięć robocza, rozwój dzieci (relational shift), zwierzęta; co czyni regułę „nową” dla człowieka

### Takeaway
Ludzie rozwiązują Raven, indukując reguły z małego, znanego zestawu typów reguł. Muszą przy tym trzymać w pamięci roboczej wiele celów naraz. Sama liczba „tokenów reguł” w zadaniu wyjaśnia około 57% wariancji trafności. Kluczem do uogólniania jest dopasowanie struktury relacji (structure-mapping), a nie podobieństwo obiektów. Ta zdolność rozwija się u dzieci jako „przesunięcie relacyjne” (relational shift), głównie dzięki wiedzy i językowi relacji. Dla człowieka „nowa reguła” to prawie zawsze nowa kombinacja znanych prymitywów. To ten sam warunek pokrycia co w teorii ML, tylko spełniony przez całe życie doświadczeń.

### Cited Findings

**Raven u ludzi (Carpenter, Just i Shell 1990)**
- [SNIPPET] Wyższe wyniki w Raven odróżniają dwie zdolności: indukcja abstrakcyjnych relacji oraz zarządzanie dużym zbiorem celów w pamięci roboczej. — [DTIC ADA221448](https://apps.dtic.mil/sti/pdfs/ADA221448.pdf), [CMU KiltHub](https://kilthub.cmu.edu/articles/journal_contribution/What_one_intelligence_test_measures_A_theoretical_account_of_the_processing_in_the_Raven_Progressive_Matrices_Test/6619121)
- [SNIPPET] Model produkcyjny zakłada, że człowiek stosuje jedną lub więcej reguł z taksonomii typów reguł. Liczba tokenów reguł w zadaniu wyjaśnia **57% wariancji** trafności. Wersja modelu z większą pamięcią roboczą rozwiązywała więcej zadań. — [DTIC ADA221448](https://apps.dtic.mil/sti/pdfs/ADA221448.pdf)
- [PAM] Dwa symulatory nazywały się FAIRAVEN (przeciętny student) i BETTERAVEN (najlepsi studenci). BETTERAVEN miał dodatkowo jawny monitor celów (goal management) i abstrakcyjne reguły. Taksonomia obejmuje 5 typów reguł:
  - stała w wierszu,
  - progresja ilościowa,
  - dodawanie/odejmowanie figur,
  - rozkład trzech wartości,
  - rozkład dwóch wartości.

  Do tej taksonomii odwołują się generatory RAVEN i I-RAVEN (reguły Constant, Progression, Arithmetic, Distribute Three).
- [SNIPPET] Późniejsze prace (Unsworth i Engle, Harrison i in.) częściowo kwestionują model Carpentera. Korelacja pamięć robocza–Raven nie rośnie z trudnością zadania, co lepiej pasuje do „uwagowego” ujęcia pamięci roboczej. — [Harrison, Shipstead i Engle 2015](https://englelab.gatech.edu/articles/2015/Harrison,%20Shipstead,%20and%20Engle_2015.pdf), [Unsworth i Engle 2005](https://Www.Gwern.net/doc/dual-n-back/2005-unsworth.pdf)

**Structure-mapping i relational shift (Gentner)**
- [PAM] Structure-mapping theory (Gentner 1983, *Cognitive Science*) mówi, że analogia to dopasowanie **systemów relacji**, a nie atrybutów obiektów. Ludzie preferują dopasowania spójnych, głębokich struktur relacji (zasada systematyczności). Ta sama maszyneria porównywania (SME) służy do abstrakcji schematów.
- [SNIPPET] Hipoteza relational shift (Gentner 1988): małe dzieci opierają się na podobieństwie obiektów, starsze dzieci i dorośli na wspólnych relacjach. Gdy oba typy podobieństwa konkurują, młodsze dzieci wybierają dopasowanie obiektowe. — [Gentner 1995, „Two forces”](https://qrg.northwestern.edu/papers/Files/QRG_Dist_Files/QRG_1995/Gentner_1995_Two_Forces_Development_Relational_Similarity.pdf)
- [SNIPPET] Rattermann i Gentner (1998, *Cognitive Development* 13(4): 453–478) potwierdzili relational shift u 4–5-latków w zadaniu mapowania przyczynowego, po korekcie metod Goswami i Browna (1989). — [Rattermann i Gentner 1998](https://acnpsearch.tweb-dev.unibo.it/singlejournalindex/46730455)
- [SNIPPET] Mechanizm jest sporny. Halford (1992) widzi przyczynę we wzroście pojemności przetwarzania, a Gentner i Rattermann w przyroście **wiedzy dziedzinowej** (oraz języka relacji). — [Gentner i Rattermann 1991](https://groups.psych.northwestern.edu/gentner/papers/gentner&Rattermann-1991.pdf)
- [PAM] Narzędzia, które przyspieszają przesunięcie relacyjne:
  - porównywanie dwóch przykładów obok siebie (Christie i Gentner 2010; Gentner i Medina 1998);
  - progresywne wyrównywanie (progressive alignment): najpierw bliskie pary, potem dalekie (Kotovsky i Gentner 1996);
  - etykiety relacyjne, np. „tata/mama/dziecko” dla trzech obiektów różnej wielkości (Rattermann i Gentner 1998b; Loewenstein i Gentner 2005).

**Zwierzęta**
- [PAM] Szympansica Sarah (Premack) i szympansy trenowane na żetonach symbolicznych „taki sam/inny” rozwiązywały zadania relational matching-to-sample (relacja między parami), a szympansy bez takiego treningu nie (Thompson, Oden i Boysen 1997).
- [PAM] Pszczoły miodne uczą się pojęć „taki sam/inny” i przenoszą je między modalnościami (Giurfa i in. 2001, *Nature*).
- [PAM] Pawiany i inne naczelne bez języka gorzej niż ludzie (nawet dzieci) rozpoznają regularność geometryczną i sekwencje rekurencyjne (Sablé-Meyer i in. 2021, PNAS; Dehaene i in. 2022, „language of thought”).

  Wniosek z tych badań: symbole i etykiety relacji wspierają abstrakcję.

**Hipotezy, prymitywy, program induction**
- [PEŁNY] Ludzie w zadaniu few-shot uczenia instrukcji w pseudojęzyku dali **80,7%** odpowiedzi zgodnych z algebraicznym standardem (n = 25). Na wyjściach dłuższych niż widziane w nauce mieli **72,5%**. W zadaniu otwartym (n = 29) ludzie stosowali biasy indukcyjne:
  - one-to-one: 62,1%,
  - iconic concatenation: 79,3%,
  - mutual exclusivity: 93,1%,
  - wszystkie trzy naraz: 58,6%.

  Ludzie nie są więc idealnie systematyczni, ale mają mocne, wspólne biasy kompozycyjne. — [Lake i Baroni 2023, PMC10620072](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072)
- [PAM] Lake, Salakhutdinov i Tenenbaum (2015, *Science*, Bayesian Program Learning): uczenie z jednego przykładu nowych znaków pisma przez indukcję programu z kroków i części. To model ludzkiego uogólniania jako wyszukiwania w przestrzeni programów z priorem kompozycyjnym.
- [PAM] Testowanie hipotez u ludzi jest aktywne, ale stronnicze. W zadaniu 2-4-6 (Wason 1960) ludzie częściej proponują przykłady potwierdzające (positive test strategy, Klayman i Ha 1987).

  Wniosek: przewaga człowieka nie polega na idealnej logice, tylko na generowaniu kandydackich reguł ze znanych prymitywów i ich sprawdzaniu.
- [PAM] W ARC (Chollet 2019) przeciętny człowiek rozwiązuje około 64% zadań ze zbioru ewaluacyjnego, a prawie każde zadanie rozwiązuje ktoś (H-ARC, LeGris i in. 2024). Liczbę trzeba zweryfikować.

**Co czyni regułę „nową” dla człowieka**
- [SNIPPET] + [PEŁNY] Reguły w Raven pochodzą z małej taksonomii (5 typów u Carpentera; 4 reguły w I-RAVEN). Dorosły zna je z życia: liczenie, progresja, rozkład trzech elementów. Trudność zadania wynika głównie z **liczby reguł naraz** (57% wariancji), a nie z ich obcości. — [DTIC](https://apps.dtic.mil/sti/pdfs/ADA221448.pdf), [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- [PEŁNY] Lewis i Mitchell: ludzie (n = 134, Prolific) utrzymują w przybliżeniu stałą trafność na analogiach literowych z alfabetem przestawionym (2, 5, 10 lub 20 liter permutowanych) i symbolicznym. Ogólnie mają 75,3% (95% CI 73,4–77,3%). — [arXiv 2402.08955](https://arxiv.org/html/2402.08955v1)

### Inferences
- Dla człowieka „nowa reguła” w teście typu A-I-RAVEN (np. Progression na kształcie, gdy w nauce był tylko Constant) **nie jest nowa**. Progresja jest znanym prymitywem z tysięcy innych kontekstów. Człowiek ma więc pokrycie, którego brak modelowi wytrenowanemu tylko na A-I-RAVEN. Uczciwe porównanie człowiek–model musi kontrolować przedtreningowe prymitywy obu stron.
- Ludzkie mechanizmy, które da się przełożyć na projekt, i ich odpowiedniki w ML:

  | Mechanizm ludzki | Odpowiednik w ML |
  |---|---|
  | jawne rozdzielenie obiektów i relacji | sloty, binding |
  | porównywanie przykładów | contrastive pairs, „która z dwóch par różni się relacją” |
  | etykiety relacji (język) | pomocnicze cele przewidywania nazwy reguły |
  | ograniczona pamięć robocza i zarządzanie celami | rozwiązywanie reguła po regule, scratchpad |
  | generowanie i testowanie hipotez ze znanych prymitywów | program search, DSL reguł |

- Rozwój dziecka sugeruje kolejność curriculum: najpierw bliskie porównania z silnym podobieństwem obiektów, potem dalekie. To progressive alignment.

### Gaps
- Nie znalazłem danych o tym, jak ludzie radzą sobie z **naprawdę nowym typem reguły** w Raven, spoza taksonomii Carpentera (np. reguła modulo albo XOR na kształtach). Takie badanie byłoby najlepszym odpowiednikiem testu o.o.d. dla ludzi.
- Liczby z badań nad zwierzętami i z ARC są z pamięci.
- Spór „pojemność kontra wiedza” w relational shift pozostaje nierozstrzygnięty.

---

## Pytanie 3. Czy LLM-y lepiej uogólniają na nowe reguły? (Webb, Holyoak i Lu 2023; zadania kontrfaktyczne; Wu i in. 2023) — i co to mówi o mechanizmach

### Takeaway
LLM-y robią to lepiej niż małe sieci trenowane od zera, bo pretrening daje im ogromne pokrycie prymitywów. GPT-3 dorównywał ludziom lub ich przewyższał na tekstowych macierzach typu Raven. Gdy jednak zmienia się „domyślne” założenia zadania (przestawiony alfabet, inna baza liczbowa), trafność modeli spada systematycznie i mocno, a trafność ludzi nie. Część spadku to konkretna słabość, np. liczenie pozycji, którą narzędzie (wykonanie kodu) naprawia. Wniosek mechanistyczny: LLM-y mają częściowo abstrakcyjne procedury, ale wiele z nich jest przywiązanych do częstych w danych wariantów zadania.

### Cited Findings
- [SNIPPET] Webb, Holyoak i Lu (2023, *Nature Human Behaviour* 7: 1526–1541, online 31 lipca 2023) zbudowali Digit Matrices: tekstowe zadanie o strukturze reguł z Raven's Standard Progressive Matrices. GPT-3 (text-davinci-003) wykazał „zaskakująco silną zdolność indukcji abstrakcyjnych wzorców, dorównując lub przewyższając ludzi w większości ustawień”. Wstępne testy GPT-4 wypadły jeszcze lepiej. Dane i problemy są w repozytorium `emergent_analogies_LLM`. — [Nature](https://www.nature.com/articles/s41562-023-01659-w), [arXiv 2212.09196](https://arxiv.org/abs/2212.09196v3)
- [PEŁNY] Webb i in. przebadali 57 studentów UCLA w części z analogiami literowymi. Dla GPT-3 wygenerowali 100 problemów na każdy typ (według Lewis i Mitchell). — [arXiv 2402.08955](https://arxiv.org/html/2402.08955v1)
- [PEŁNY] Lewis i Mitchell (2024) zbudowali kontrfaktyczne analogie literowe: alfabet z 2, 5, 10 lub 20 przestawionymi literami oraz alfabety symboliczne. Łączna trafność:

  | Uczestnik | Trafność | 95% CI | Próbki |
  |---|---|---|---|
  | Ludzie | 75,3% | [73,4–77,3] | 1 876 (n = 134) |
  | GPT-3 (text-davinci-003) | 48,8% | [46,7–50,9] | 6 840 |
  | GPT-3.5 | 35,0% | [33,0–37,0] | 6 840 |
  | GPT-4 | 45,2% | [43,1–47,3] | 6 840 |

  Trafność ludzi jest w przybliżeniu stała we wszystkich alfabetach. Trafność GPT spada przy permutacji i jeszcze bardziej przy symbolach. — [arXiv 2402.08955](https://arxiv.org/html/2402.08955v1)
- [PEŁNY] Odpowiedź Webb i in. (arXiv 2404.13070) na tych samych typach problemów:
  - GPT-4 bez narzędzi jest gorszy od ludzi (P = 8,9×10⁻¹³). Liczebności grup ludzkich: N = 99 i N = 97.
  - **GPT-4 z wykonaniem kodu** dorównuje ludziom (P = 0,496 dla różnicy).
  - Autorzy przypisują spadek „konkretnej trudności z problemami wymagającymi liczenia” pozycji liter, a nie ogólnej niezdolności do analogii.
  - 46% (23/50) „błędów” GPT-4 to poprawne alternatywne reguły. U ludzi według Lewis i Mitchell było to 39%.
  - W wariancie extend-sequence z odstępem 2 GPT-4 z kodem pomylił się 9 razy na 10.

  — [arXiv 2404.13070](https://arxiv.org/html/2404.13070v2)
- [ABS] Wu i in. („Reasoning or Reciting?”, NAACL 2024) badają 11 zadań w wariantach kontrfaktycznych, które łamią domyślne założenia. Modele działają na nich nietrywialnie, ale trafność **spada znacząco i konsekwentnie** względem warunków domyślnych. Wniosek autorów: modele mają pewną abstrakcyjną zdolność, ale często polegają na wąskich, nieprzenoszalnych procedurach. — [arXiv 2307.02477](https://arxiv.org/abs/2307.02477)
- [PAM] Przykłady zadań u Wu i in.:
  - arytmetyka w bazie 9 lub 11 zamiast 10,
  - Python z indeksowaniem od 1,
  - szachy z zamienionymi pozycjami startowymi gońców i skoczków,
  - składnia SVO/OSV,
  - rysowanie obrazów obróconych lub odwróconych.

  Spadki bywały bardzo duże (dziesiątki punktów procentowych na arytmetyce). Dokładne liczby trzeba sprawdzić w tabelach.
- [PEŁNY] Kontrapunkt z MLC: mały transformer meta-uczony na strumieniu zadań kompozycyjnych osiąga na pseudojęzyku 82,4% (sampling) wobec 80,7% u ludzi. Najbardziej systematyczny bieg z dekodowaniem zachłannym osiąga 100%. Artykuł wspomina tylko „wstępne eksperymenty” z GPT-4, z których wynika, że systematyczność to „nadal wyzwanie albo co najmniej otwarte pytanie”. — [PMC10620072](https://pmc.ncbi.nlm.nih.gov/articles/PMC10620072)
- [SNIPPET] Doniesienia prasowe o pracy Lake i Baroni mówią, że MLC i ludzie wypadli lepiej niż ChatGPT i GPT-4. — [ScienceDaily](https://www.sciencedaily.com/releases/2023/10/231025163006.htm)

### Inferences
- Wyniki „emergentnej analogii” i wyniki kontrfaktyczne nie są sprzeczne, jeśli przyjąć hipotezę pokrycia. LLM-y mają gęste pokrycie prymitywów w ich **domyślnej** formie (standardowy alfabet, baza 10). Gdy zadanie wymaga tego samego prymitywu w rzadkiej formie, pokrycie znika i trafność spada. Tak przewiduje coverage principle (Chang i in.). Ludzie mają operację na zmiennych (pozycja w dowolnym podanym porządku), więc ich trafność się nie zmienia.
- Wynik z wykonaniem kodu ma znaczenie projektowe. Część „braku reguły” to brak niezawodnej operacji pomocniczej (liczenie, indeksowanie). Dodanie narzędzia, czyli symbolicznej zmiennej z wiązaniem, przywraca ludzką trafność. To zgadza się z diagnozą Greffa i in. o wiązaniu.
- Do testowania własnych modeli: każdą deklarację „model zna regułę X” warto sprawdzić wariantem kontrfaktycznym tej samej reguły, z ludzką grupą kontrolną na tym samym materiale.

### Gaps
- Brak dokładnych liczb z Webb i in. 2023 (Digit Matrices: GPT-3 kontra ludzie, generatywnie i wielokrotny wybór). `nature.com` i `ar5iv` są zablokowane w tej sesji, a wersja HTML odpowiedzi Webb i in. podaje tylko, że „GPT-3 przewyższył ludzi”.
- Lewis i Mitchell podają rozbicie na alfabety tylko na wykresach. W tekście są wyłącznie wartości łączne.
- Nie sprawdziłem, jak modele „rozumujące” z lat 2025–2026 (o-series, R1-like) wypadają na kontrfaktycznych wariantach Wu i in. ani na kontrfaktycznych analogiach.

---

## Pytanie 4. Pułapki pomiaru: jak upewnić się, że „nowa reguła” jest naprawdę nowa, i dlaczego walidacja na rozkładzie treningowym wprowadza w błąd

### Takeaway
Walidacja losowana z tego samego rozkładu co trening mierzy dopasowanie, a nie uogólnianie. Na A-I-RAVEN modele mają 86–96% na walidacji i 19–44% na teście z wstrzymaną kombinacją reguła×atrybut. Najlepszy znany przykład: DRNet ma **93,9% walidacji i 44,3% testu**. „Nowość” trzeba zdefiniować konstrukcyjnie, czyli jako wstrzymaną kombinację prymitywów lub wariant kontrfaktyczny. Trzeba też sprawdzić skróty (context-blind baseline), duplikaty i kontaminację pretreningu.

### Cited Findings
- [PEŁNY] Konstrukcja A-I-RAVEN (Małkiński i Mańdziuk, 2024/2025):
  - 10 reżimów: 4 podstawowe i 6 rozszerzonych.
  - W reżimach podstawowych wstrzymany jest jeden atrybut: Position (obejmuje Number), Color, Size lub Type. W treningu i walidacji ten atrybut ma tylko regułę **Constant**. W teście ma inną regułę: Progression, Arithmetic lub Distribute Three.
  - Reżimy rozszerzone wstrzymują pary atrybutów (ColorSize, ColorType, SizeType) albo zamieniają Constant w treningu na inną regułę dla Color.

  — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- [PEŁNY] Liczby walidacja → test (z tabel):

  | Reżim | Model | Walidacja | Test | Różnica (p.p.) |
  |---|---|---|---|---|
  | A/Type | DRNet | 93,9% | **44,3%** | −49,6 |
  | A/Type | MRNet | 93,0% | 19,4% | −73,7 |
  | A/Color | MRNet | 86,2% | 33,6% | −52,6 |
  | A/Size | MRNet | 88,1% | 20,6% | −67,5 |
  | A/ColorType | DRNet | 96,0% | 29,5% | −66,4 |
  | A/ColorType | SCL | 96,4% | 32,0% | −64,4 |
  | A/ColorSize | SCL | 94,2% | 40,8% | −53,4 |
  | A/Color-Progression | SCL | 88,8% | 75,6% | −13,2 |

  Na I-RAVEN i I-RAVEN-Mesh różnica jest pomijalna, bo „oba podziały mają ten sam rozkład”. — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- [SNIPPET] SCL ma 83,4% testu na I-RAVEN, ale 32,0% (A/ColorType) do 76,7% (A/Position) na reżimach A-I-RAVEN. — [arXiv 2406.11061](https://arxiv.org/pdf/2406.11061)
- [SNIPPET] I-RAVEN-Mesh dodaje komponent siatki (11–12 linii). Każda macierz ma co najmniej jedną błędną odpowiedź różniącą się tylko siatką, co wymusza patrzenie na nowy komponent. Zbiór służy do mierzenia transferu: fine-tuning na ułamkach danych od 1/64 do całości. — [arXiv 2406.11061](https://arxiv.org/html/2406.11061v2)
- [ABS] Geirhos i in. zalecają benchmarki o.o.d. zamiast i.i.d. jako standard raportowania. — [arXiv 2004.07780](https://arxiv.org/abs/2004.07780)
- [ABS] Wu i in.: wariant kontrfaktyczny to sposób na oddzielenie „recytowania” wzorca z pretreningu od rozumowania. Porównuje się ten sam model na wariancie domyślnym i kontrfaktycznym. — [arXiv 2307.02477](https://arxiv.org/abs/2307.02477)
- [PEŁNY] Lewis i Mitchell projektują kontrfaktyczne problemy tak, by „raczej nie występowały w danych pretreningowych”. Ludzi testują na tym samym materiale jako kontrolę. — [arXiv 2402.08955](https://arxiv.org/html/2402.08955v1)
- [PEŁNY] Webb i in. (2404.13070) pokazują drugą stronę pułapki. Część „błędów” to poprawne reguły alternatywne (46% błędów GPT-4, 39% błędów ludzi). Zadanie z jedną „prawidłową” odpowiedzią może więc zaniżać wynik. Wariant kontrfaktyczny może też niechcący dodać nową trudność (liczenie), która nie dotyczy badanej reguły. — [arXiv 2404.13070](https://arxiv.org/html/2404.13070v2)
- [ABS] Coverage principle jako narzędzie pomiaru: liczba kontekstów świadczących o równoważności funkcjonalnej przewiduje sukces na danym przykładzie. Daje to sposób na zmierzenie, czy przykład testowy jest „w pokryciu”. — [arXiv 2505.20278](https://arxiv.org/abs/2505.20278)
- [SNIPPET] arXiv 2611.13498 proponuje ciągłą miarę module coverage i procedurę budowy podziałów o kontrolowanym przesunięciu pokrycia. — [arXiv 2611.13498](https://arxiv.org/pdf/2611.13498)

### Inferences
Lista kontrolna, aby „nowa reguła” była naprawdę nowa:
1. **Zdefiniuj nowość konstrukcyjnie.** Wypisz prymitywy (reguły, atrybuty, obiekty) i wstrzymaj konkretną kombinację, jak w A-I-RAVEN, albo cały prymityw. Opisz, czy test sprawdza „nową kombinację znanych prymitywów” (systematyczność), „nowy prymityw” (najtrudniejsze, prawie nikt tego nie rozwiązuje), czy „dłuższą kompozycję” (produktywność, na której MLC ma 100% błędów).
2. **Walidacja musi być o.o.d.** Trzymaj osobny podział walidacyjny z innym wstrzymaniem niż test, bo inaczej dobór hiperparametrów „widzi” test. Raportuj zawsze parę walidacja i.i.d. / test o.o.d.
3. **Baseline skrótów.** Model bez kontekstu (tylko odpowiedzi), model na samych cechach powierzchniowych oraz losowanie. Jeśli context-blind ma wysoki wynik, benchmark jest skażony.
4. **Duplikaty i kontaminacja.** Deduplikacja na poziomie reprezentacji (embedding albo kanoniczna forma reguły), nie tylko surowych bajtów. Dla LLM-ów obowiązkowo wariant kontrfaktyczny tego samego zadania.
5. **Kontrola ludzka na tym samym materiale.** Pozwala odróżnić „zadanie trudne” od „model zawodzi”. Trzeba też dopuścić poprawne reguły alternatywne.
6. **Diagnostyka wewnętrzna.** Liniowa odczytywalność składników z aktywacji (Redhardt i in.) i liczba kontekstów świadczących (Chang i in.) jako predyktory, zanim test się nie powiedzie.

### Gaps
- Nie znalazłem standardowej, szeroko przyjętej procedury wykrywania „bliskich duplikatów reguł” w benchmarkach abstrakcyjnego rozumowania. Każdy zespół robi to po swojemu.
- Nie zweryfikowałem dokładnej liczby context-blind na oryginalnym RAVEN.
- Nie sprawdziłem, czy wyniki A-I-RAVEN zostały powtórzone na nowszych architekturach, np. slotowych lub neurosymbolicznych, po 2025 roku.
