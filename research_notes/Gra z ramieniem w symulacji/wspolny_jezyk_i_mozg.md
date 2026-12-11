# Wspólny język i mały „mózg” robota: języki pośrednie, małe modele świata, gry komunikacyjne — wkład do gry z ramieniem w symulacji

Legenda dowodów: [PEŁNY] — przeczytany pełny tekst lub duża część strony; [ABS] — streszczenie / strona arXiv / strona wydawcy; [SNIPPET] — tylko fragment z wyszukiwarki; [PAM] — z mojej pamięci (wiedza do VI 2026), nie sprawdzone w tej sesji — traktować jako wskazówkę do weryfikacji.
Data notatek: 2026-12-10. Budżet: ~15 wywołań narzędzi, więc wiele liczb pochodzi ze streszczeń.

---

## 1. Jaki język pośredni najlepiej działa między planerem (LLM) a umiejętnościami robota i ile kosztuje?

### Takeaway
Nie ma jednego zwycięzcy: kod (Code as Policies) daje najwięcej swobody, ale jest zawodny (RoboInspector: 4 typy błędów, poprawka do +35% niezawodności); lista gotowych umiejętności (SayCan) jest bezpieczna, ale zamknięta; PDDL + klasyczny planer daje gwarancję poprawności planu, ale wymaga dobrze zdefiniowanych predykatów. Świeże wyniki (2025–2026) wskazują na hybrydy: LLM tłumaczy na formalny język (PDDL lub jego „opakowanie” w Pythonie), solver liczy plan, a pętla obserwuj–popraw naprawia błędy.

### Cited Findings
- **SayCan** łączy LLM z gotowym zestawem umiejętności: LLM ocenia, która umiejętność jest „użyteczna”, a funkcja wartości (affordance) — czy jest „wykonalna” teraz. Wynik na robocie mobilnym w kuchni: ok. 84% poprawnych planów i ok. 74% udanych wykonań na 101 poleceniach [PAM] — [SayCan, arXiv 2204.01691](https://arxiv.org/abs/2204.01691)
- Przegląd IJCAI 2024 ustawia systemy na osi od symbolicznych do „embeddingowych”: SayCan wiąże polecenia z **zamkniętą listą dyskretnych umiejętności** (sieci neuronowe), a Code as Policies generuje **kod Pythona wołający zdefiniowane API** [SNIPPET] — [Cohen i in., A Survey of Robotic Language Grounding, IJCAI 2024](https://www.ijcai.org/proceedings/2024/0885.pdf)
- **Code as Policies**: LLM pisze program (pętle, warunki, arytmetyka na współrzędnych) z wywołaniami funkcji percepcji i sterowania; hierarchiczne generowanie kodu (rekurencyjne definiowanie brakujących funkcji) poprawiało wyniki na ich benchmarku RoboCodeGen [PAM, liczb nie podaję z pamięci] — [arXiv 2209.07753](https://arxiv.org/abs/2209.07753)
- **VoxPoser**: LLM pisze kod, który buduje 3D „mapy wartości” (gdzie iść, czego unikać) z pomocą modelu wizja-język, a planer ruchu (MPC) wyznacza trajektorię; zero-shot, bez treningu [PAM]. Inna praca zauważa, że VoxPoser nadal potrzebuje zewnętrznych optymalizatorów trajektorii, by zamienić mapy w ruch [SNIPPET] — [arXiv 2307.05973](https://arxiv.org/abs/2307.05973); [Act-Observe-Rewrite, arXiv 2603.04466](https://arxiv.org/pdf/2603.04466)
- **RoboInspector (2025)**: badanie zawodności kodu-polityk w VoxPoser i Code as Policies na **216 kombinacjach** zadanie × polecenie × LLM; wyróżnia **4 główne zawodne zachowania** prowadzące do porażki manipulacji; ich metoda poprawki z informacją zwrotną o porażce daje **do 35%** wzrostu niezawodności (symulacja + realny robot) [ABS] — [arXiv 2508.21378](https://arxiv.org/abs/2508.21378)
- Krytyka z 2026: w SayCan implementacje umiejętności są stałe — LLM „nie może do nich sięgnąć”; w Code as Policies **brak pętli informacji zwrotnej**, która wymusiłaby ponowne sprawdzenie kodu. Autorzy proponują agenta, który działa–obserwuje–przepisuje kod w kontekście [SNIPPET, preprint niezrecenzowany] — [Act-Observe-Rewrite, arXiv 2603.04466](https://arxiv.org/pdf/2603.04466)
- **PDDL jako język pośredni**: przegląd kilkunastu potoków „LLM jako formalizator” (ACL Findings 2026). Pośrednie reprezentacje w stylu gramatyk lub łańcucha myśli w języku naturalnym **nie poprawiają** wyników względem bezpośredniego generowania PDDL; autorzy proponują pośredni język „wysokozasobowy” — **opakowanie PDDL w Pythonie** [SNIPPET/ABS] — [arXiv 2505.14763](https://arxiv.org/html/2505.14763v2); [ACL Findings 2026.415](https://aclanthology.org/2026.findings-acl.415.pdf)
- **PDDLLM (2025)**: wyprowadza dziedzinę planowania (predykaty, akcje) z **jednej demonstracji**; na 1200 zadaniach w 9 środowiskach bije 6 baz LLM o **≥20 punktów proc.** skuteczności, przy mniejszym koszcie tokenów; wdrożone na kilku realnych robotach [SNIPPET] — [arXiv 2505.18382](https://arxiv.org/html/2505.18382v4)
- Benchmark 2025: 9 LLM vs klasyczny planer Fast Downward na 5 dziedzinach PDDL (barman, blocks, elevator, satellite, tidybot); najlepsze LLM to modele „rozumujące” (o1, Claude 3.7 Thinking), ale klasyczny planer pozostaje punktem odniesienia [SNIPPET] — [arXiv 2507.23589](https://arxiv.org/html/2507.23589v1)
- Potok Sense–Plan–Code–Act (MDPI, I 2026): percepcja → LLM tworzy opis w PDDL → heurystyczny planer daje poprawny plan → drugi LLM zamienia plan na kod → kompilacja i test w symulacji [SNIPPET] — [MDPI MAKE 8(1):22](https://www.mdpi.com/2504-4990/8/1/22)
- **ProgPrompt** (programowy prompt z listą dostępnych akcji i obiektów, asercje jako warunki wstępne) i **SayPlan** (planowanie na 3D grafie sceny z hierarchicznym przeszukiwaniem, by zmieścić duże sceny w kontekście) — oba pokazały, że jawna lista obiektów/akcji w prompcie zmniejsza „halucynowane” akcje [PAM] — [ProgPrompt, arXiv 2209.11302](https://arxiv.org/abs/2209.11302); [SayPlan, arXiv 2307.06135](https://arxiv.org/abs/2307.06135)

### Inferences
- Dla gry z ramieniem w symulacji najrozsądniejszy „język akcji” to **mały, zamknięty zestaw prymitywów w składni wywołań funkcji** (np. `pick(obj)`, `place(obj, region)`, `push(obj, dir)`, `look(region)`), z jawną listą obiektów sceny — to łączy zalety SayCan (bezpieczeństwo, sprawdzalność) i Code as Policies (kompozycja). Pełny Python zostawić jako wariant eksperymentalny.
- Warstwa reguł/hipotez powinna mieć **format sprawdzalny maszynowo** (predykaty w stylu PDDL albo funkcje Pythona `rule(state, action) -> bool`), bo wtedy można automatycznie liczyć, czy hipoteza jest zgodna z historią prób — bez sędziego-LLM.
- Główny koszt języka-kodu to niezawodność (błędy wykonania, brak pętli zwrotnej), główny koszt PDDL — ręczne lub wyuczone predykaty; dlatego warto mierzyć oba w tej samej grze.

### Gaps
- Nie znalazłem badania 2025–2026, które na tym samym zestawie zadań porównuje bezpośrednio: kod vs PDDL vs graf sceny vs lista umiejętności (z kosztem tokenów i czasem). Porównania są rozproszone.
- Liczb dla SayCan, Code as Policies, ProgPrompt i SayPlan nie zweryfikowałem w tej sesji (oznaczone [PAM]).
- Nie znalazłem źródła o tzw. „językach zdarzeń” (event languages) dla robotów jako osobnej kategorii — w praktyce rolę tę pełnią logi przejść stan–akcja–efekt (patrz pkt 5).

---

## 2. Małe modele świata trenowane na logach strukturalnych: jak małe mogą być i czego się uczą?

### Takeaway
Bardzo małe transformery uczone tylko na sekwencjach tokenów (ruchów) odtwarzają wewnętrznie stan świata i reguły — nawet 1 warstwa i 1 głowica w Othello. Alternatywa — „model świata jako kod” (WorldCoder) — jest znacznie oszczędniejsza w próbach i łatwo przenosi się na nowe zadania przez edycję programu. Dla gry z odkrywaniem reguł oba podejścia są realne w skali laptopa/jednej karty.

### Cited Findings
- **Othello-GPT**: GPT uczony wyłącznie na sekwencjach ruchów, bez wiedzy o planszy i regułach, generuje legalne ruchy, a sondy (probes) odczytują z niego stan planszy; interwencja w tę reprezentację zmienia przewidywane ruchy [SNIPPET] — [Li i in., arXiv 2210.13382](https://arxiv.org/abs/2210.13382)
- Kontynuacja: nawet **bardzo małe modele — do 1 warstwy i 1 głowicy uwagi** — grają w Othello i mają **liniowo zakodowany** stan planszy; prosta interwencja liniowa wystarcza, by zmienić ich decyzje [SNIPPET] — [Linear Latent World Models… Othello-GPT, arXiv 2310.07582](https://arxiv.org/html/2310.07582v2)
- **MetaOthello (2026)** — kontrolowane badanie „wielu reguł w jednym modelu”: transformer 8 warstw × 8 głowic, wymiar 512, kontekst 59 tokenów, słownik 66 tokenów; **20 mln sekwencji** na grę (40 mln dla modelu mieszanego), 250 epok. Warianty reguł: Classic, NoMidFlip (inna reguła odwracania), DelFlank (pionki usuwane zamiast odwracane), Iago (te same reguły, przemieszane tokeny) [PEŁNY] — [arXiv 2602.23164](https://arxiv.org/html/2602.23164)
- MetaOthello, wyniki: jakość gry 0,983–0,997 (znormalizowane α); model mieszany traci ok. 0,5%. Stan planszy jest **wspólny** dla wariantów (podobieństwo sond Classic–NoMidFlip ≈0,95). Sonda „która gra” osiąga ≈**90%** w warstwach 5–8; konflikt reguł jest wykrywany przez MLP w warstwie 4 i trasowany przez głowicę w warstwie 5. Gdy dwie reguły są nadal możliwe, model trzyma **obie hipotezy** i je ważył; gdy jedna jest wykluczona — wcześnie się „zobowiązuje” do jednej [PEŁNY] — [arXiv 2602.23164](https://arxiv.org/html/2602.23164)
- Ten sam efekt dla warcabów (praca studencka ACL 2024, słabszy dowód) [SNIPPET] — [ACL SRW 2024.48](https://aclanthology.org/2024.acl-srw.48.pdf)
- **WorldCoder (NeurIPS 2024)**: agent LLM pisze **program w Pythonie** będący modelem świata (funkcja przejścia T̂: S×A→S i nagrody R̂), uczy się przez interakcję; jest **bardziej oszczędny w próbach niż głębokie RL**, oszczędniejszy obliczeniowo niż agenci w stylu ReAct i przenosi wiedzę między środowiskami przez **edycję kodu**; testy: gridworldy, Sokoban, AlfWorld [ABS/SNIPPET] — [arXiv 2402.12275](https://arxiv.org/abs/2402.12275)
- Modele świata w tokenach dla RL: IRIS (transformer na dyskretnych tokenach obrazu) osiągał dobre wyniki na Atari 100k, tj. ok. 2 godziny gry [PAM] — [arXiv 2209.00588](https://arxiv.org/abs/2209.00588)
- Decision Transformer traktuje RL jako modelowanie sekwencji (zwrot, stan, akcja) i działa z danych offline [PAM] — [arXiv 2106.01345](https://arxiv.org/abs/2106.01345)

### Inferences
- Liczba danych to główny koszt małych transformerów: MetaOthello zużył **dziesiątki milionów** sekwencji. W symulacji ramienia z prostą fizyką reguł i krótkimi epizodami to wykonalne, ale nie przy kilkuset epizodach na regułę. Przy małej liczbie prób lepszy będzie **model-jako-kod** (WorldCoder) albo hybryda: mały transformer przewiduje efekt akcji, a jawne hipotezy reguł są w kodzie.
- MetaOthello to gotowy wzór pomiaru „czy model wie, która reguła obowiązuje”: sonda identyfikująca regułę + test, czy po zmianie reguły model trzyma kilka hipotez. To można przenieść 1:1 do gry z ramieniem (reguła = ukryty wariant fizyki/punktacji).
- Tokenizacja logów jako krótkich zdań (np. `OBS kostka_czerwona@A | ACT push(kostka_czerwona, lewo) | EFF kostka_czerwona@B, punkt+1`) pozwala jednemu małemu modelowi czytać wszystkie eksperymenty.

### Gaps
- Nie znalazłem badania, które podaje **minimalną liczbę epizodów** potrzebną małemu transformerowi do odkrycia reguły w manipulacji (nie w grach planszowych).
- Nie sprawdziłem liczb dla IRIS i Decision Transformer w tej sesji ([PAM]).
- Brak liczby parametrów w MetaOthello (autorzy jej nie podają; z wymiarów można szacować rząd ~25 mln — to moje wyliczenie, nie dane z pracy).

---

## 3. Gry komunikacyjne: czy wspólny język przyspiesza uczenie i jakie są pułapki pomiaru?

### Takeaway
Tak, ale warunkowo: u ludzi język przekazuje reguły skuteczniej niż pokaz, gdy pojęcie jest **złożone** (Sumers i in. 2023, N=416 i N=568), a pokaz wygrywa przy łatwych zadaniach i przy różnicach w percepcji. W sztucznych agentach język wyłoniony w grze referencyjnej może przyspieszyć naukę nowego zadania, lecz dowody są skromne, a metryki łatwo oszukać (sygnał bez „słuchania”, kompozycyjność nie równa się uogólnieniu).

### Cited Findings
- **Lazaridou i in. (2016/ICLR 2017)**: gra referencyjna dwóch agentów (nadawca widzi cel wśród obrazów, odbiorca wybiera); agenci szybko osiągają wysoką skuteczność, ale symbole niekoniecznie odpowiadają ludzkim pojęciom; dołożenie nadzorowanego uczenia na etykietach obrazów czyni język bardziej zrozumiałym dla ludzi [PAM] — [arXiv 1612.07182](https://arxiv.org/abs/1612.07182)
- **Foerster i in. (2016)**: RIAL/DIAL — agenci uczą się protokołu komunikacji w wieloagentowym RL; DIAL przepuszcza gradient przez kanał [PAM] — [arXiv 1605.06676](https://arxiv.org/abs/1605.06676)
- **Lowe i in. (2019), pułapki pomiaru**: większość metryk mierzy **pozytywne sygnalizowanie** (wiadomość zależy od obserwacji), a nie **pozytywne słuchanie** (wiadomość zmienia działanie odbiorcy); to drugie może nie występować mimo pierwszego. Proponują **CIC — przyczynowy wpływ komunikacji** na akcje odbiorcy. Przykład skrótu: agenci przekazują informację **liczbą tur** przed końcem gry, niezależnie od treści [SNIPPET] — [arXiv 1903.05168](https://arxiv.org/abs/1903.05168)
- Przegląd: samo wyłączenie kanału i spadek wyniku **niewiele dowodzi**, bo kanał dodaje sieci pojemności niezależnie od „znaczenia” [SNIPPET] — [Emergent Multi-Agent Communication in the Deep Learning Era, arXiv 2006.02419](https://arxiv.org/pdf/2006.02419)
- **Chaabouni i in. (ACL 2020)**: języki wyłonione mogą opisywać nowe złożenia pojęć, ale **kompozycyjność nie koreluje z uogólnianiem**; daje za to przewagę w **przekazywaniu języka nowym uczniom** [SNIPPET] — [arXiv 2004.09124](https://arxiv.org/abs/2004.09124). Spór: Auersperger i Pecina (2022) twierdzą, że na właściwym zbiorze danych kompozycyjność jest jednak kluczowa dla uogólniania, a brak korelacji to artefakt metryki topographic similarity [SNIPPET] — [arXiv 2206.04751](https://arxiv.org/pdf/2206.04751)
- Kottur i in. (2017) „Natural language does not emerge 'naturally'”: bez presji (mały słownik, ograniczona pamięć) agenci tworzą niekompozycyjne „kody” [PAM] — [arXiv 1706.08502](https://arxiv.org/abs/1706.08502)
- **Transfer języka do nowego zadania**: język wyłoniony w grze referencyjnej o relacjach przestrzennych wielu obiektów, przeniesiony do nowego wielokrokowego zadania, działał lepiej niż cechy obrazu z pretreningu i lepiej niż uczenie języka od zera; kluczowa dla uogólniania była **różnica wejść nadawcy i odbiorcy** [SNIPPET] — [arXiv 2302.08084 (AAAI 2024)](https://arxiv.org/abs/2302.08084)
- Język o relacjach przestrzennych w grze referencyjnej: **>90%** skuteczności, z testem, czy ludzie umieją odczytać protokół [SNIPPET] — [arXiv 2406.07277](https://arxiv.org/pdf/2406.07277)
- Nowe (2026): gry referencyjne między **agentami VLM** (badanie protokołów nieprzejrzystych dla ludzi) [SNIPPET] — [arXiv 2601.20641](https://arxiv.org/html/2601.20641v1); różnice percepcji nadawca/odbiorca kształtują strukturę protokołu [SNIPPET] — [arXiv 2601.22041](https://arxiv.org/html/2601.22041v1)
- **Talking Heads (Steels, 1999–2001)**: pierwszy duży eksperyment, w którym **otwarte populacje** ucieleśnionych agentów (kamery patrzące na tablicę z kształtami) budowały wspólny słownik przez „grę w zgadywanie”; użytkownicy WWW mogli uczyć agentów słów; pierwsza faza trwała 4 miesiące latem 1999; analizowano dochodzenie do spójności i wygaszanie polisemii i synonimii [SNIPPET] — [Steels, The Talking Heads experiment, Language Science Press 2015 (open access)](https://langsci-press.org/catalog/view/49/56/263-2); [IJCAI 1999](https://ijcai.org/proceedings/1999/123). Rząd wielkości: setki agentów, setki tysięcy gier, kilka tysięcy słów, rdzeń ok. kilkuset słów [PAM — nie zweryfikowane]
- **Pedagogia (Shafto, Goodman, Griffiths 2014)**: nauczyciel dobiera przykłady pomocne, a uczeń wnioskuje, **wiedząc**, że przykłady są dobrane celowo; to pozwala uczyć się znacznie szybciej niż z losowych przykładów [SNIPPET] — [Cognitive Psychology 71:55–89](https://web.stanford.edu/~ngoodman/papers/shaftogg14.pdf). Ograniczenie: dorośli w roli nauczyciela dawali bardzo informatywne przykłady, a mimo to **uczyli nieskutecznie** (Aboody i in. 2023) [SNIPPET] — [CogSci 2023](https://compdevlab.yale.edu/docs/2023/aboody2023-cogsci.pdf)
- **„Show or tell” (Sumers, Ho, Hawkins, Griffiths, Cognition 2023)**: w grach wieloosobowych w czasie rzeczywistym (badanie 1: **N=416**) język był lepszy od pokazu przy uczeniu **złożonych** pojęć, bo przekazuje abstrakcyjną regułę, a pokaz — tylko przykłady, z których uczeń musi regułę wywnioskować. Badanie 2 (**N=568**): usunięcie cech obiektów z interfejsu nauczyciela **mocno osłabiło nauczanie językiem**, ale nie pokazem [ABS] — [Cognition 232:105326](https://cocosci.princeton.edu/papers/sumers2023show.pdf)
- Wcześniejsza wersja (2020): pokaz jest **odporniejszy na różnice we wspólnej percepcji** niż wyjaśnienie [ABS] — [arXiv 2012.09035](https://arxiv.org/abs/2012.09035). Analogiczny wynik u agentów neuronowych: przy łatwych zadaniach wygrywa pokaz, przy trudnych — język [SNIPPET] — [arXiv 2305.11374](https://arxiv.org/pdf/2305.11374.pdf)

### Inferences
- W grze z ramieniem trzeba mierzyć **słuchanie**, nie tylko mówienie: np. CIC (ile zmienia się rozkład akcji ucznia po wiadomości) oraz test „zamień wiadomość na losową/z innego epizodu” — i sprawdzić, czy nie ma kanałów ubocznych (długość wiadomości, liczba tur, czas).
- „Szybciej uczy się nowej reguły” należy mierzyć jako **liczbę prób do kryterium** po zmianie reguły (zgodnie z metodyką skilla pomiar-adaptacji-robota), z trzema ramionami: (a) bez komunikacji, (b) pokaz (demonstracja), (c) język — oraz osią złożoności reguły, bo Sumers przewiduje interakcję: język pomaga przy regułach złożonych, pokaz przy prostych.
- Wspólna percepcja jest warunkiem skuteczności języka (badanie 2 Sumersa) — w symulacji można to manipulować wprost (np. nauczyciel nie widzi koloru).
- Język wyłoniony przez RL będzie najpewniej nieczytelny; jeśli celem jest „wspólny język człowiek–robot”, lepiej zacząć od **stałego słownika** (prymitywy + predykaty) i mierzyć tylko, czy go używa skutecznie, a wariant „emergentny” traktować jako kontrolę.

### Gaps
- Nie znalazłem badania 2025–2026, które liczbowo mierzy przyspieszenie nauki nowej reguły dzięki wyłonionemu językowi w manipulacji robotem.
- Brak dokładnych liczb z Talking Heads (rozmiar słownika, liczba gier) zweryfikowanych w tej sesji.
- Brak pełnych efektów liczbowych z Shafto i in. 2014 (tylko opis jakościowy).

---

## 4. Gry, w których dwie strony (człowiek–robot lub agent–agent) muszą razem odkryć regułę: wyniki i projekty

### Takeaway
Najbliższe gotowe wzory to: „Show or tell” (nauczyciel zna regułę nagradzania, uczeń działa) oraz LARC (jeden człowiek opisuje regułę zadania ARC słowami, drugi wykonuje) — w LARC **88% zadań (354/400)** dało się przekazać samym językiem drugiej osobie. To prawie dokładnie projekt „jeden widzi regułę, drugi działa”.

### Cited Findings
- **LARC** (Acquaviva i in., NeurIPS 2022 D&B): gra dwuosobowa — opisujący widzi przykłady zadania ARC i pisze instrukcję, budujący widzi tylko instrukcję i nowe wejście; zbiór zawiera zweryfikowane instrukcje dla **88% zadań (354 z 400)**. „Programy naturalne” używają znacznie szerszego zakresu pojęć niż typowy DSL i zawierają dużo **wyjaśnień i potwierdzeń**, których nie ma w kodzie wykonywalnym; obecne metody syntezy programów nie umiały tego w pełni wykorzystać [ABS/SNIPPET] — [arXiv 2106.07824](https://arxiv.org/abs/2106.07824)
- **Show or tell**: nauczyciel zna regułę wartości obiektów, uczeń zbiera obiekty; porównanie kanału język vs demonstracja w czasie rzeczywistym, N=416 i N=568 (wyniki w pkt 3) [ABS] — [Cognition 2023](https://cocosci.princeton.edu/papers/sumers2023show.pdf)
- **Ham, Zhao, Griffiths, Vélez (2025)**: nauczanie motywów, które można łączyć; model próbkowania pedagogicznego lepiej opisuje decyzje nauczycieli niż próbkowanie jednostajne [SNIPPET] — [cocosci.princeton.edu/ham2025teaching](https://cocosci.princeton.edu/papers/ham2025teaching.pdf)
- Gry w odnoszenie się do figur (tangramy, Clark i Wilkes-Gibbs 1986; Hawkins i in.): w powtarzanych rundach para tworzy **konwencje** i opisy skracają się [PAM] — np. [Hawkins i in., arXiv 2104.05857](https://arxiv.org/abs/2104.05857)
- Talking Heads to wersja „robot–robot + człowiek z zewnątrz” tej samej idei (pkt 3) [SNIPPET] — [Steels 2015](https://langsci-press.org/catalog/view/49/56/263-2)

### Inferences
- Proponowany projekt gry (wniosek z powyższych): **Nauczyciel** (widzi ukrytą regułę, np. „punkt, gdy czerwony leży na lewo od niebieskiego”) i **Wykonawca** (ramię w symulacji, widzi scenę, nie zna reguły). Warunki: (1) brak kanału, (2) kanał pokazu (nauczyciel steruje ramieniem w 1–3 próbach), (3) kanał języka ze stałego słownika predykatów, (4) kanał swobodny (LLM). Oś trudności: reguły 1-, 2-, 3-cechowe (wg Sumersa przewaga języka rośnie ze złożonością). Metryki: prób do kryterium, % reguły odtworzonej jako jawna hipoteza, CIC, koszt tokenów.
- Zmiana reguły w połowie sesji (jak warianty w MetaOthello) mierzy, czy **ustalony wspólny język** przyspiesza naukę **kolejnej** reguły — to właściwy test „wspólny język = szybsze uczenie”, bo pierwsza reguła zawiera koszt ustalenia słów.
- Kontrola skrótów: wiadomość przemieszana między epizodami; nauczyciel widzący inną percepcję; limit długości wiadomości.

### Gaps
- Nie znalazłem opublikowanych badań człowiek–**robot fizyczny/symulowany ramię** z ukrytą regułą do wspólnego odkrycia (jest dużo w grach 2D i w ludzkich eksperymentach). To prawdopodobna luka w literaturze, ale moje wyszukiwanie było ograniczone.
- Brak sprawdzonych liczb o skracaniu się opisów w grach tangramowych.

---

## 5. Praktyka: jeden wspólny format logów, który przeczyta jeden mały model

### Takeaway
Standardem de facto jest struktura RLDS / LeRobotDataset: epizod → kroki z obserwacją, akcją, flagami `is_first/is_last/is_terminal` i polem tekstowym `language_instruction`/`task`. Wersja v3 trzyma wiele epizodów w jednych plikach Parquet i odtwarza epizody z metadanych. Warto do tego dodać własne kolumny tekstowe: wiadomości, hipotezy, przewidziany i rzeczywisty efekt.

### Cited Findings
- Przenoszenie DROID do LeRobot: flagi `is_first`, `is_last`, `is_terminal` jako bool i `language_instruction` jako tekst (warianty `_2`, `_3`) [SNIPPET] — [LeRobot docs: porting datasets v3](https://huggingface.co/docs/lerobot/porting_datasets_v3)
- LeRobotDataset v3: wiersze wielu epizodów sklejone w wspólnych plikach, widok epizodu odtwarzany z metadanych; metadane epizodów w `meta/episodes/` jako Parquet z `episode_index`, `length`, `task`, `task_index` [SNIPPET] — [LeRobot v3 docs](https://huggingface.co/docs/lerobot/main/en/lerobot-dataset-v3); [DeepWiki any4lerobot](https://deepwiki.com/Tavish9/any4lerobot/1.3-lerobot-dataset-format)
- Notatki wtórne wspominają kolumny językowe typu lista-struktur (`language_persistent`, `language_events`) — może zależeć od wersji [SNIPPET, źródło wtórne] — [learn-ai notes](https://wang-x-xia.github.io/learn-ai/embodied-infrastructure/lerobot-dataset-v3/)
- Rerun eksportuje nagrania do Parquet LeRobot, mapując strumień `/language_instruction` na pole zadania i wyrównując serie do zadanej częstotliwości [SNIPPET] — [Rerun docs](https://rerun.io/docs/howto/query-and-transform/lerobot_export)
- `language_table_sim` przeszło RLDS → v2.0 → v3.0 z zachowaniem instrukcji (precedens konwersji) [SNIPPET] — [HF dataset card](https://huggingface.co/datasets/mateoguaman/language_table_sim/blob/main/README.md)

### Inferences
- Proponowany schemat (wniosek, nie standard): na krok — `episode_id, step, rule_id (ukryte), role (teacher/actor), obs_symbolic (tekst: lista obiektów z pozycjami), obs_ref (ścieżka do obrazu), action (np. "push(red, left)"), msg (tekst lub tokeny), hypothesis (kod/predykat), predicted_effect, actual_effect, reward, is_first/is_last`. Wszystko w Parquet zgodnym z LeRobot v3 + identyczna serializacja tekstowa „zdania zdarzenia”, którą łatwo tokenizować dla małego transformera (jak sekwencje ruchów w Othello-GPT).
- Ukryta reguła i jej wersja muszą być w logu (jako etykieta niewidoczna dla agentów) — wtedy można trenować sondy „która reguła” (jak MetaOthello) i liczyć dokładność hipotez.
- Zapis `predicted_effect` obok `actual_effect` daje za darmo metrykę jakości modelu świata (błąd przewidywania) we wszystkich eksperymentach.

### Gaps
- Dokładny, aktualny schemat LeRobot v3 zmieniał się między wydaniami — trzeba sprawdzić w kodzie (`src/lerobot/datasets/`) przed wdrożeniem.
- Nie znalazłem standardu logowania **dialogu i hipotez** w robotyce; pola `msg`/`hypothesis` to propozycja własna.
