# Co już istnieje? Polowanie na prior art dla pomysłów J1–J7 (stan na 2026-12-05)

> Zadanie: dla każdego pomysłu właściciela znaleźć publikację, która robi TO SAMO (albo jak najbliżej), sprawdzić ją w tekście samej pracy (abstrakt + metoda lub wyniki) i uczciwie ocenić. Skala: **ISTNIEJE** (praca robi to samo), **ISTNIEJE CZĘŚCIOWO** (robi główną część, brakuje wymienionych elementów), **NIE ZNALAZŁEM** (po wymienionych zapytaniach nic nie robi głównej części).
>
> Głębokość czytania: **[FT]** = przeczytany fragment pełnego tekstu (abstrakt + akapity metody/wyników, ok. 3–6 tys. znaków); **[ABS]** = tylko streszczenie; **[SN]** = tylko skrót z wyszukiwarki. Wcześniejsze notatki (pytania_i_projektowanie_eksperymentow.md, integracja_dwoch_ucznow.md, kilka_prob_i_przenoszenie.md, przyroda_integracja_zbiorowa.md) traktuję jako punkt wyjścia; tu dopisuję tylko to, co nowe lub bliższe.
>
> Plik zapisywany przyrostowo (po każdym pomyśle).

## J1. Drugi model uczy się, które pytania pomagają pierwszemu — i czy ta umiejętność pytania PRZENOSI SIĘ na nowy obszar lub nowego ucznia

**Pomysł w jednym zdaniu:** model-pytający (nauczyciel, generator zadań) uczy się, jakie pytania/zadania pomagają modelowi-rozwiązującemu (uczniowi) zrobić coś wartościowego, a nauczona umiejętność pytania działa potem także dla innego ucznia albo w innej dziedzinie.

**Werdykt: ISTNIEJE CZĘŚCIOWO.** Sama pętla „pytający uczony nagrodą za postęp ucznia” istnieje i jest dobrze opisana (R-Zero, AZR, SOAR, TSCL, asymmetric self-play, POET — patrz wcześniejsze notatki). Przeniesienie wyuczonego pytającego na NOWEGO ucznia (inna architektura, inna rodzina modeli) też jest pokazane — od 2018 r. Natomiast przeniesienie pytającego na naprawdę NOWĄ DZIEDZINĘ (np. matematyka → kod → biologia) i kryterium „uczeń wynalazł coś wartościowego” (zamiast „podniósł wynik na teście”) — nie znalazłem.

**Najbliższe prace (nowe względem wcześniejszych notatek):**

1. **Learning to Teach (L2T)** — Yang Fan, Fei Tian, Tao Qin, Xiang-Yang Li, Tie-Yan Liu, ICLR 2018, arXiv 1805.03643, https://arxiv.org/abs/1805.03643 — **[FT]** (abstrakt + opis ustawień eksperymentu + wyniki 5.2).
   - Co zrobili: model-nauczyciel (polityka uczona algorytmem REINFORCE — uczenie ze wzmocnieniem, gdzie nagrodą jest wynik ucznia) wybiera, które przykłady treningowe pokazać uczniowi (sieci MLP, ResNet, LSTM). To „pytający” w wąskim sensie: wybiera dane, nie tworzy nowych pytań.
   - Przeniesienie: dwa ustawienia testu — (a) nowy uczeń o tej samej architekturze na innej połowie danych; (b) nowy uczeń o INNEJ architekturze na INNYM zbiorze: nauczyciel wytrenowany z MLP na MNIST uczy ResNet na CIFAR-10; autorzy: „one can achieve a satisfactory performance on CIFAR-10 only using roughly half of the training data”. Warunek przeniesienia według autorów: taki sam opis stanu ucznia dla nauczyciela.
   - Czego brakuje względem J1: zadanie to wybór przykładów, nie układanie pytań; „inna dziedzina” to tylko inny zbiór obrazów (MNIST → CIFAR-10), nie inna dziedzina wiedzy; miarą jest szybkość osiągnięcia dokładności, nie „wynalazek”.

2. **Socratic-Zero: Bootstrapping Reasoning via Data-Free Agent Co-evolution** — arXiv 2509.24726 (2025), https://arxiv.org/abs/2509.24726 — **[FT]** (abstrakt + ustawienia + wyniki).
   - Co zrobili: trzy modele — Teacher (Qwen3-235B, stały), Solver (uczony DPO) i Generator (Qwen3-32B, uczony naśladować strategię nauczyciela ważoną wartością pytań dla ucznia). Pytania Generatora testowano na NOWYM uczniu z innej rodziny: DeepSeek-R1-Distill-Llama-8B dostrojony na 3000 wygenerowanych pytaniach osiąga 37,72% średnio, vs 37,13% (dane od Qwen3-235B), 37,63% (Claude-4.1-Opus), 36,62% (GPT-5). Sam Solver: +20,2 pkt na 7 testach matematycznych; na GLM4-9B +17,1 pkt.
   - Czego brakuje: dziedzina jedna (matematyka); różnice wobec silnych modeli są rzędu 0,1–1 pkt bez podanego rozrzutu; Generator uczy się głównie przez naśladowanie nauczyciela, nie wyłącznie z postępu ucznia.

3. **Learning to Pose Problems: Reasoning-Driven and Solver-Adaptive Data Synthesis** — arXiv 2511.09907 (2025), https://arxiv.org/abs/2511.09907 — **[FT]** (fragmenty wyników).
   - Co zrobili: generator zadań uczony z nagrodą od rozwiązującego; średni zysk +3,4% na 10 testach; generator trenowany na MATH przenosi się na inne „zbiory nasion” (GSM8K, DAPO) — dane nadal pomagają.
   - Czego brakuje: przeniesienie tylko między zbiorami zadań matematycznych; nie sprawdzono, czy wyuczony generator pomaga innemu, nowemu uczniowi niż ten, z którym się uczył (w wersji wizualnej ten sam model był generatorem i uczniem).

4. **Model-Based Meta Automatic Curriculum Learning (MM-ACL)** — Zifan Xu, Yulin Zhang, Shahaf S. Shperberg, Reuth Mirsky i in., CoLLAs 2023, PMLR v232, https://proceedings.mlr.press/v232/xu23a.html — **[ABS]**.
   - Co zrobili: „meta-nauczyciel” uczy się przewidywać, o ile poprawi się uczeń na jednym zadaniu, gdy ćwiczy inne, i na tej podstawie układa programy nauki dla NOWYCH zadań docelowych z tej samej rodziny (grid-world, nawigacja wizualna); lepsza wydajność próbkowa niż inne metody.
   - Czego brakuje: przeniesienie w obrębie jednej rodziny zadań; bez liczb w streszczeniu.

5. Już znane z wcześniejszych notatek (dla kompletności): Meta-ACL (Portelas i in. 2020, nauczyciel przenosi doświadczenie na nowych uczniów o innym ciele), Visual Curiosity (przeniesienie pytającego na nowy system wzrokowy: AUC 0,59 vs 0,33 losowo), RLT (nauczyciel 7B uczony nagrodą za zrozumienie ucznia, użyty dla innych i większych uczniów). Narvekar & Stone (ICML 2020, „curriculum policy” uogólniająca się na niewidziane zadania docelowe) — znam tylko ze skrótu wyszukiwarki **[SN]**.

**Czego nadal nikt nie zrobił:** nikt nie pokazał, że pytający wyuczony z jednym uczniem w jednej DZIEDZINIE (np. matematyka) zadaje lepsze niż losowe/heurystyczne pytania nowemu uczniowi w innej dziedzinie (np. kod, fizyka), z miarą „uczeń znalazł coś nowego i wartościowego”, a nie wynikiem na stałym teście.

## J2. Uczeń (rozwiązujący) sam uczy się, jakie sygnały wysłać pytającemu, ZANIM ten zapyta

**Pomysł w jednym zdaniu:** rozwiązujący nie czeka biernie, aż pytający go zmierzy, tylko uczy się wysyłać pytającemu własne komunikaty (o czym nie wie, co mu się prawie udaje, gdzie jest niepewny), a treść tych komunikatów jest wyuczona tak, by pytający zadawał potem lepsze pytania.

**Werdykt: NIE ZNALAZŁEM** (pracy, która robi główną część: wyuczony komunikat ucznia do GENERATORA PYTAŃ/PROGRAMU NAUKI, z treścią ponad „pomóż mi”, oceniany po tym, czy poprawia pytania). Znalazłem trzy kawałki, każdy robi inną część — żaden nie łączy ich w jedno.

**Najbliższe prace:**

1. **Socratic Students: Teaching Language Models to Learn by Asking Questions** — arXiv 2512.13102 (2025, wersje do 2026), https://arxiv.org/abs/2512.13102 — **[FT]** (abstrakt + opis protokołu + wyniki).
   - Co zrobili: model-uczeń rozwiązuje zadanie (GSM8K, HumanEval) i może zadawać pytania silniejszemu modelowi-nauczycielowi, który daje wskazówki, ale nigdy odpowiedzi. Uczeń uczy się TREŚCI pytań (metoda ODQS: kilka kandydatów pytania, każdy sprawdzony po wyniku Pass@k ucznia, potem DPO — uczenie z par „lepsze/gorsze”). Wynik: Pass@5 do +54,7% (matematyka) i +22,9% (kod); ten sam wynik o 3 tury szybciej.
   - Co pasuje do J2: komunikat idzie od ucznia do nauczyciela, ma treść (nie tylko „pomóż”) i jest wyuczony po skutku.
   - Czego brakuje: nauczyciel jest STAŁY (nie uczy się z komunikatów i nie układa programu nauki — tylko odpowiada); komunikat dotyczy bieżącego zadania, a nie tego, czego uczeń nie wie ogólnie; brak sygnału „zanim zapytają” — to klasyczne proszenie o pomoc z treścią.

2. **MAGELLAN: Metacognitive predictions of learning progress guide autotelic LLM agents in large goal spaces** — Loris Gaven, Thomas Carta, Clément Romac, Cédric Colas, Sylvain Lamprier, Olivier Sigaud, Pierre-Yves Oudeyer; ICML 2025 (PMLR 267), arXiv 2502.07709, https://arxiv.org/abs/2502.07709 — **[ABS]** + skrót wyszukiwarki o mechanizmie.
   - Co zrobili: agent-LLM uczy się przewidywać WŁASNE kompetencje i postęp w nauce dla setek celów (także nowych, z podobieństwa znaczeń); te przewidywania trafiają do selektora celów, który wybiera cele proporcjonalnie do przewidywanego postępu. Tylko z MAGELLAN agent opanowuje całą dużą, zmieniającą się przestrzeń celów (Little-Zoo).
   - Co pasuje do J2: wyuczony „raport ucznia o sobie” zasila układanie programu nauki.
   - Czego brakuje: odbiorca raportu nie jest uczącym się pytającym (to prosta reguła „wybieraj cel o największym postępie”); raport jest uczony, by był TRAFNY, a nie by pomagał pytającemu; uczeń i „pytający” to jeden system.

3. **LeCTR** (Omidshafiei i in. 2019, arXiv 1805.07830 — już w notatkach) i **Kolb i in.** (arXiv 1912.05525) — uczeń uczy się, KIEDY poprosić o radę (1 bit). **Emergent Communication in a Multi-Modal, Multi-Step Referential Game** (Evtimova, Drozdov, Kiela, Cho; ICLR 2018, arXiv 1705.10369) — **[ABS]**: wymiana wiadomości w OBIE strony między nadawcą i odbiorcą, długość rozmowy rośnie z trudnością — ale to gra w rozpoznawanie obiektu, nie para nauczyciel–uczeń z programem nauki.
4. Uczenie nauczyciela z BIERNEJ informacji zwrotnej ucznia (nie wyuczony komunikat): **Learning to Teach with Student Feedback / Interactive Knowledge Distillation** (Liu, Sun, Qiu, Huang; arXiv 2109.04641) **[SN]**, MetaDistil („BERT Learns to Teach”, arXiv 2106.04570) **[SN]**, Montessori-Instruct, L2T (J1) — nauczyciel odczytuje wynik/gradient ucznia; uczeń niczego nie „mówi”.

**Zapytania (WebSearch, dosłownie):** „bidirectional emergent communication teacher student agents student learns to send messages to teacher curriculum reinforcement learning”; „"Learning to Teach with Student Feedback" knowledge distillation teacher updated with student feedback”; „MAGELLAN metacognitive predictions of learning progress guide autotelic LLM agents goal curriculum”; „self-play LLM solver generates natural language feedback to the proposer about its weaknesses, proposer conditions next questions on solver's report”; „student language model learns to ask the teacher model questions to improve its own learning, reinforcement learning, student-initiated interaction 2025”; „machine teaching where the learner communicates its state or uncertainty to the teacher, learned learner-to-teacher message improves teaching, two-way cooperative teaching neural agents”. Plus zapytania z wcześniejszej notatki (pytania_i_projektowanie_eksperymentow.md, Pytanie 4).

**Czego nadal nikt nie zrobił:** nikt nie uczy ucznia wysyłać UCZĄCEMU SIĘ pytającemu wiadomości o własnym stanie (z nagrodą za to, że następne pytania pytającego bardziej mu pomagają) i nie sprawdza tego przeciw kontrolom: kanał przecięty, kanał z szumem, kanał z ręczną heurystyką (np. lista błędów).

