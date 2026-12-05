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
