# Odkrywanie i „łączenie kropek”: analogia, kombinacja odległej wiedzy, anomalie, odkrywanie z literatury — u ludzi i w maszynach; wiarygodność ocen nowości (stan na 2026-12-05)

Wątek B2 rundy „Pytania, integracja i myślenie”. Tylko literatura; nic nie uruchamiano.
Legenda głębokości czytania: **[FT]** = przeczytany pełny tekst (wyfiltrowane fragmenty: abstrakt + akapity z wynikami/ograniczeniami), **[ABS]** = tylko abstrakt, **[SN]** = tylko fragment z wyszukiwarki (search snippet; liczby z niego oznaczone „(SN)”), **[PAM]** = z pamięci, NIEZWERYFIKOWANE — nie opierać na tym tez.
Wcześniejsze ustalenia projektu (nie badane ponownie): pomysły LLM oceniane jako bardziej nowe przed wykonaniem, przewaga znika/odwraca się po wykonaniu; 24% ocenianych dokumentów badawczych AI to plagiat-podobne; niezależna kontrola: 42% eksperymentów „AI Scientist” nie powiodło się.

## Karty źródeł (dopisywane na bieżąco)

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
- Wieloagentowy system na Gemini: generowanie–krytyka–ulepszanie hipotez, „turniej” (Elo) jako ewolucja; więcej compute w czasie testu → wyższa jakość w ocenach automatycznych.
- Walidacja: nowe kandydaty do repurposingu leków i synergiczne kombinacje dla AML **potwierdzone in vitro**; również odkrywanie celów i mechanizmy oporności przeciwdrobnoustrojowej.
- [PAM, niezweryfikowane]: wcześniejsza wersja opisywała 3 leki na zwłóknienie wątroby, z których 2 działały w organoidach, oraz „odtworzenie” niepublikowanego mechanizmu cf-PICI (wynik znany zespołowi, nieopublikowany) — to ostatnie jest test „retrospektywny z ukrytym wynikiem”, nie prospektywny.
- Ograniczenia: oceny Elo są samoreferencyjne (system ocenia sam siebie); brak liczby wszystkich przetestowanych kandydatów (mianownik) w abstrakcie.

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
