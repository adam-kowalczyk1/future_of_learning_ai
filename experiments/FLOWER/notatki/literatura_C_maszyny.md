# Przegląd C: motywacja wewnętrzna, robotyka rozwojowa, uczenie warunkowane celem, sprawdzenie nowości

Data przeglądu: 2026-12-17. Pytanie przewodnie: jak układ może nauczyć się zrealizować zamiar, którego jeszcze nigdy nie zrealizował.

## 0. Jak czytać oznaczenia

| Znak | Co naprawdę zrobiono |
|---|---|
| **[PEŁNY TEKST]** | Tekst pracy czytany bezpośrednio (metody i wyniki) |
| **[PEŁNY TEKST, WYCIĄG]** | Pełny tekst otworzyło narzędzie, które odpowiadało na szczegółowe pytania o metody i liczby. Zwykle objęło pierwsze 100 tys. znaków, więc dodatki bywają pominięte. Liczby przed cytowaniem w publikacji trzeba sprawdzić w oryginale |
| **[ABSTRAKT]** | Tylko streszczenie lub opis bibliograficzny |
| **[ŹRÓDŁO WTÓRNE]** | Wiadomość z innej pracy, z automatycznego streszczenia albo z opisu wyszukiwarki |
| **[NIEOTWARTE]** | Wiedza ogólna, niesprawdzona w tym przeglądzie |

Wiele prac podaje wyniki tylko na wykresach. Wtedy piszę „bez liczby w tekście” i nie odczytuję wartości z rysunku. Własne wnioski oznaczam słowem **Wniosek**.

## 1. Najważniejsze w ośmiu zdaniach

1. Zasada „wybierz następną próbę tak, żeby najwięcej dowiedzieć się o drodze do tego celu, korzystając z modelu wyuczonego na poprzednich próbach” **już istnieje**. Najbliżej jest TIP (Mehta i in. 2022), zwłaszcza jego odmiana oTIP, która wybiera całą próbę naraz.
2. Zasada „wybierz to, co da największy oczekiwany przyrost umiejętności” też istnieje pod nazwą *Expected Improvement in Skill Performance* (da Silva, Konidaris, Barto 2014). Wybiera jednak **zadanie do ćwiczenia**, a nie sposób wykonania próby dla zadanego celu.
3. Ciekawość liczona błędem przewidywania świata może być **gorsza od losu**, gdy celem są umiejętności: 91% wobec 93% (Santucci i in. 2013).
4. HER w podnoszeniu i przenoszeniu **nie odkrył chwytu sam**. Połowa epizodów zaczynała się od zapisanego stanu z kostką w chwytaku. Autorzy dodają, że później wystarczyło, by część celów leżała na stole.
5. Podnoszenie bez wprost podanego chwytu pojawiło się w CEE-US, ale w symulacji, przy pełnym stanie, z modelem rozdzielonym na obiekty i po około 60 tys. przejść.
6. Przy znanym celu i ciągłej odległości prosty planista na modelu jest bardzo mocny. W jednym z zadań BARL zwykłe MPC potrzebowało 36 próbek, a metoda informacyjna 96.
7. Samo „ponawianie po porażce” daje zysk nawet bez zrozumienia porażki. W pracy z 2026 r. wskazówka dotycząca **innej** porażki pomagała prawie tak samo jak właściwa. Bez takiej kontroli nie wolno twierdzić, że układ uczy się z porażek.
8. Nie znalazłem pracy porównującej wszystkie siedem podejść A–G na tym samym modelu, zadaniu i budżecie.

## 2. Pojęcia: od zaskoczenia do rozbieżności zamiaru i rzeczywistości (zadanie 1)

| Pojęcie | Sens formalny | Metody | Do czego ciągnie | Główna wada |
|---|---|---|---|---|
| **Nowość** | Brak odpowiednika w pamięci; w praktyce −log częstości stanu albo odległość od archiwum | Zliczanie, RND, novelty search, MEGA (najrzadszy osiągnięty cel) | Tam, gdzie nie byłem | Nie wie, czy to ma związek z celem; zależy od opisu stanu |
| **Zaskoczenie** | Niezgodność przewidywania z obserwacją: błąd modelu, −log P(o), albo KL między przekonaniem po i przed | ICM, modele „adversarial” | Tam, gdzie model się myli | „Zaszumiony telewizor”: szum nigdy nie przestaje zaskakiwać |
| **Niepewność (wiedzy)** | Rozrzut modeli w zespole albo oczekiwany zysk informacji o parametrach świata | Plan2Explore, MAX, CEE-US, EIG_T, DIP | Tam, gdzie modele się nie zgadzają | Uczy się także rzeczy zbędnych dla celu; szum bywa mylony z niewiedzą |
| **Aktywność** | Zmienność odczuć albo entropia działań; pokrewne: sterowalność jako I(działanie; następny stan) | VarM u Oudeyera i Kaplana, bonus entropii, empowerment | Do ruchu lub zachowania wpływu | Aktywność nie jest uczeniem; empowerment potrafi utknąć w „strefie wygody” |
| **Postęp uczenia** | Spadek błędu przewidywania w czasie, w podobnych sytuacjach | IAC, γ-Progress | Tam, gdzie model się poprawia | Mierzy model, nie umiejętność; pomiar opóźniony i zaszumiony |
| **Postęp kompetencji** | Zmiana wyniku w osiąganiu celu: C(teraz) − C(wcześniej), często wartość bezwzględna | SAGG-RIAC, CURIOUS, AMB, TP-PEI, EISP | Do celów, w których robię postęp | Gdy wszystkie próby kończą się tak samo, równa się zeru i nic nie podpowiada |
| **Rozbieżność zamiaru i rzeczywistości** | Odległość d(cel, wynik) albo −d² | Uczenie warunkowane celem, MPC, PILCO, serwowizja, iteracyjne uczenie sterowania; pomiar kompetencji w SAGG-RIAC | Do zmniejszania błędu | Minimum lokalne; brak wskazówki, gdy żadna próba nie ruszyła danego wymiaru celu |

Trzy rozróżnienia, które trzeba utrzymać:

- **Nowość to nie zaskoczenie.** Nowość wymaga porównania z pamięcią, zaskoczenie porównania z przewidywaniem. Znana rzecz w niespodziewanym miejscu zaskakuje, choć nie jest nowa (Barto, Mirolli, Baldassarre 2013).
- **Wiedza to nie kompetencja.** Oudeyer i Kaplan (2007) dzielą sygnały na oparte na wiedzy (o świecie) i na kompetencji (w osiąganiu własnych celów).
- **Rozbieżność to wielkość, a postęp to jej pochodna.** SAGG-RIAC liczy kompetencję wprost jako −‖cel − wynik‖², a zainteresowanie jako wartość bezwzględną jej zmiany w oknie ostatnich prób. „Rozbieżność zamiaru i rzeczywistości” nie jest więc nową wielkością.

## 3. Karty prac

### 3.1. Systematyka i sygnały wewnętrzne

**Oudeyer P.-Y., Kaplan F. (2007). What is intrinsic motivation? A typology of computational approaches.** Frontiers in Neurorobotics 1. DOI 10.3389/neuro.12.006.2007. **[PEŁNY TEKST, WYCIĄG]** (wzory są na stronie obrazkami, więc znam je z opisu słownego)
- Wprowadza m.in. nowość predykcyjną (błąd), postęp uczenia (spadek błędu w regionie), maksymalizację niekompetencji i maksymalizację postępu kompetencji.
- Ostrzeżenie: naiwne porównywanie błędu w czasie nagradza przejście od liści na wietrze do białej ściany. Błąd spadł, ale niczego się nie nauczono. Porównywać wolno tylko podobne sytuacje.
- Praca teoretyczna, bez porównania liczbowego.

**Oudeyer P.-Y., Kaplan F., Hafner V. (2007). Intrinsic Motivation Systems for Autonomous Mental Development (IAC).** IEEE Trans. Evolutionary Computation 11(2), 265–286. **[ABSTRAKT]**
- Robot dzieli przestrzeń czuciowo-ruchową na regiony i wybiera region o największym postępie uczenia. Według streszczenia zaczyna od rzeczy łatwych, przechodzi do trudniejszych i omija te, których nie da się nauczyć.

**Barto A., Mirolli M., Baldassarre G. (2013). Novelty or Surprise?** Frontiers in Psychology. DOI 10.3389/fpsyg.2013.00907. **[PEŁNY TEKST, WYCIĄG]** Praca pojęciowa, bez nowych doświadczeń.

**Santucci V. G., Baldassarre G., Mirolli M. (2013). Which is the best intrinsic motivation signal for learning multiple skills?** Frontiers in Neurorobotics 7:22. DOI 10.3389/fnbot.2013.00022. **[PEŁNY TEKST, WYCIĄG]**
- Układ: symulowane ramię o 2 stopniach swobody, 8 celów (2 łatwe, 2 trudne, 4 nieosiągalne), 400 tys. prób, 20 powtórzeń na każde z 9 temp uczenia.
- Najlepszy sygnał: błąd przewidywania **własnego powodzenia** w wybranym zadaniu (TP-PE), średnio ok. 130 tys. prób do 95%. Wersja z poprawą tego błędu (TP-PEI): ok. 150 tys.
- Błąd modelu świata (KB-PE): ok. 91%, **poniżej wyboru losowego** (ok. 93%). Najlepsze powtórzenie KB-PEI było na poziomie losu.
- Ograniczenia: cele podane z góry, prosta kinematyka, parametry dobrane ręcznie. Praca bada wybór zadania, nie wybór ruchu.

**Ten A., Kaushik P., Oudeyer P.-Y., Gottlieb J. (2021). Humans monitor learning progress in curiosity-driven exploration.** Nature Communications 12. DOI 10.1038/s41467-021-26196-w. **[PEŁNY TEKST, WYCIĄG]**
- 382 osoby, 4 zadania (jedno nie do nauczenia), 250 swobodnych prób.
- Model wyboru z poprawnością i postępem razem był najlepszy dla 70,7% osób z celem zewnętrznym i 74,0% bez niego. Średnie AIC 492 wobec 693 dla losu.
- Ograniczenie: to korelacyjny model wyboru **czynności**, a nie dowód, że postęp steruje doborem ruchu w jednym zadaniu.

**Kim K. i in. (2020). Active World Model Learning with Progress Curiosity.** ICML 2020, arXiv 2007.07853. **[PEŁNY TEKST, WYCIĄG]**
- Wynik końcowy względem losu w świecie z szumem: γ-Progress 13,79; δ-Progress 2,46; RND 0,85; niezgoda modeli 0,76; błąd przewidywania 0,59. Świat mieszany: 7,83; 2,2; 1,25; 0,62; 0,62.
- Ograniczenie: agent tylko kieruje wzrok, dostaje idealne współrzędne obiektów i gotowy graf zależności. Wynik dotyczy jakości modelu świata, **nie umiejętności**.

**„From Curiosity to Competence: How World Models Interact with the Dynamics of Exploration” (2025).** arXiv 2507.08210. **[PEŁNY TEKST]** (nazwisk autorów nie było w pobranym tekście)
- Świat kratkowy, agent tablicowy i Dreamer; nowość, zysk informacji, empowerment i ich połączenia; 5 powtórzeń po 10 tys. kroków dla agenta tablicowego.
- Sam zysk informacji odkrywa najwięcej, ale częściej „ginie” i grzęźnie w losowych przejściach. Sam empowerment prawie nie bada. Suma obu daje najlepszy stosunek odkryć do strat. U Dreamera efekt jest słabszy.

### 3.2. Wybieranie własnych celów

**Baranes A., Oudeyer P.-Y. (2013). Active Learning of Inverse Models with Intrinsically Motivated Goal Exploration in Robots (SAGG-RIAC).** arXiv 1301.4862. **[PEŁNY TEKST]** (przeczytane definicje, wyniki ilościowe i wnioski)

| Układ | Porównanie | Wynik |
|---|---|---|
| Ramię 15 stopni swobody, 15 powtórzeń | cele a ruchy losowe | Cele „istotnie” skuteczniejsze; błędy tylko na wykresie |
| Ramię 15 stopni, 200 tys. mikroruchów | SAGG-RIAC a pozostałe | Najlepszy, p = 0,002 na końcu |
| Ramię 7 stopni | losowe cele a losowe ruchy | **Losowe ruchy lepsze** po 25 tys. mikroruchów; losowe cele dogoniły je dopiero na końcu |
| Przestrzeń celów 1000 × 500, osiągalne 100 × 50 | wszystkie cztery metody | Uczył się skutecznie tylko SAGG-RIAC |
| Czworonóg, 24 parametry, 10 tys. prób | zasięg odkrytych położeń | Ruchy: u do ±5, v do ±2,5. SAGG-RIAC: u prawie 2 razy, v do 3 razy szerzej (do 7,5) |
| Wędka, 4 parametry, 10 powtórzeń | SAGG-RIAC a losowe ruchy | Lepszy po 1000 udanych prób |

- Ważny szczegół: RIAC w przestrzeni ruchów (postęp **modelu**) był na ramieniu **gorszy od losowych ruchów**, a na czworonogu tylko nieco lepszy.
- Niższy poziom metody już robi to, o co pytamy: bierze najbliższą wcześniejszą próbę, liczy lokalny model odwrotny i dodaje szum proporcjonalny do odległości od celu.
- Ograniczenia podane przez autorów: niskowymiarową przestrzeń celów podaje człowiek; jej przybliżone granice także; obejście przeszkody zależy od optymalizatora na niższym poziomie, nie od SAGG-RIAC.

**Forestier S., Portelas R., Mollard Y., Oudeyer P.-Y. Intrinsically Motivated Goal Exploration Processes (IMGEP).** arXiv 1708.02190. **[PEŁNY TEKST, WYCIĄG]**
- Symulacja 2D z narzędziami (100 tys. prób, 100 powtórzeń), Minecraft (40 tys.), robot Poppy.
- Zbadana przestrzeń narzędzia: cele według postępu 62%, losowe cele modułowe 37%. Osobno: jedna płaska przestrzeń celów ok. 10% wobec ok. 60%. Losowe działania **nigdy** nie poruszyły narzędzia.
- Zabawka (najtrudniejszy krok): 3,3% wobec 0,5%. Nawet najlepsza metoda ledwo tam dotarła.
- **Najważniejszy szczegół:** mutacja, która zachowuje ruch do chwili pierwszego poruszenia obiektu i zmienia tylko dalszą część, poruszała narzędzie w 95% prób. Zwykła mutacja całego ruchu: 7%. Dla zabawki 53% wobec 0,9%.
- Ręcznie ułożony program nauki bywał równie dobry lub lepszy (wózek w Minecrafcie, mediany: 17 wobec 11).
- Ograniczenia: gotowe widzenie i śledzenie obiektów, ręcznie opisane przestrzenie celów, kłopot przy złożonych stanach początkowych.

**Colas C. i in. (2019). CURIOUS.** arXiv 1810.06284. **[PEŁNY TEKST, WYCIĄG]**
- Wybór modułu według bezwzględnego postępu kompetencji, 10 powtórzeń. Po zakłóceniu czujnika powrót do 95% w 43 tys. epizodów wobec 78 tys. przy wyborze losowym (p < 10⁻⁴).
- Przewaga nad losem rośnie z liczbą modułów niemożliwych do opanowania. **Wniosek:** postęp kompetencji opłaca się głównie wtedy, gdy jest z czego wybierać.

**Colas C., Karch T., Sigaud O., Oudeyer P.-Y. (2022). Autotelic Agents with Intrinsically Motivated Goal-Conditioned RL: a Short Survey.** JAIR, arXiv 2012.09830. **[ABSTRAKT]** Porządkuje reprezentacje celów i sposoby ich wyboru.

**Florensa C., Held D. i in. (2018). Automatic Goal Generation (GoalGAN).** arXiv 1705.06366. **[PEŁNY TEKST, WYCIĄG]**
- Wybiera cele o szansie powodzenia od 0,1 do 0,9. Pokrycie: labirynt punktu 0,98 po 100 iteracjach, mrówka w labiryncie 0,71 po 350.
- Kara za odległość (L2) utknęła w minimum: mrówka przestaje się ruszać. SAGG-RIAC wypadł słabiej, bo jego podział przestrzeni ciążył ku miejscom już odwiedzonym (bez liczb w tekście).
- Wymaga, by początkowa polityka osiągała **jakiekolwiek** cele.

**Pitis S. i in. (2020). MEGA/OMEGA.** arXiv 2007.02832. **[PEŁNY TEKST, WYCIĄG]**
- MEGA dąży do najrzadszych osiągniętych celów. OMEGA stopniowo przechodzi do celów zadanych, gdy osiągnięte zaczynają je obejmować.
- FetchStack2 rozwiązane od zera, bez pokazów. Sam HER nie rozwiązał długich zadań, bo cele leżały daleko od stanów początkowych.
- Cena: miliony kroków. Cele niemożliwe (poza stołem) psuły wynik po ok. 5 mln kroków.

**Hu E. i in. (2023). Planning Goals for Exploration (PEG).** arXiv 2303.13002. **[PEŁNY TEKST, WYCIĄG]**
- Model świata wyobraża sobie, gdzie **naprawdę** skończy polityka zmierzająca do celu g. Wybiera to g, po którym dalsze badanie da najwięcej.
- Wieża z 3 klocków: ok. 30%, inne metody blisko 0.
- **Nie używa celu docelowego** i ocenia stany nowością. Autorzy sami podają, że nie wybiera „celów do ćwiczenia”.

**Pong V. i in. Skew-Fit.** arXiv 1903.03698. **[PEŁNY TEKST, WYCIĄG]**
- Prawdziwy robot otwiera drzwi bez nagrody: 95% powodzeń, prawie bezbłędnie po ok. 5,5 godz.
- Podnoszenie w symulacji jest uproszczone: ruch w dwóch wymiarach, ramię i przedmiot na stałej osi x, 25% celów na podłożu.

**Ecoffet A. i in. (2021). First return, then explore (Go-Explore).** arXiv 2004.12919. **[PEŁNY TEKST, WYCIĄG]**
- Przenoszenie na półki, 9 stawów. PPO: **zero** nagród w 1 mld klatek. PPO z nagrodą za nowość na tych samych komórkach: zero w 2 mld. Go-Explore: wszystkie cztery półki w 20 mln.
- Warunki: przywracanie stanu symulatora oraz komórki, które **wprost zapisują dotyk i chwyt**. Chwyt nie był więc odkryty bez podpowiedzi w opisie stanu.

**Florensa C. i in. (2017). Reverse Curriculum Generation.** arXiv 1707.05300. **[PEŁNY TEKST, WYCIĄG]**
- Start blisko celu i oddalanie się. Uczenie z równomiernych startów: pierścień ok. 10%, klucz ok. 2%.
- Wymaga ustawienia dowolnego stanu i znajomości **co najmniej jednego stanu z osiągniętym celem**. To wprost omija nasze pytanie.

**Lehman J., Stanley K. (2011). Abandoning Objectives.** Evolutionary Computation 19(2), 189–223. **[ABSTRAKT]**
- W zwodniczym labiryncie szukanie nowości dochodzi do celu szybciej niż zmniejszanie odległości od celu. W trudniejszych labiryntach cel jako kryterium prawie zawsze zawodzi (ta druga wiadomość pochodzi z wersji konferencyjnej z 2008 r., przez wyszukiwarkę).

### 3.3. Ciekawość i modele świata

**Pathak D. i in. (2017). ICM.** arXiv 1705.05363. **[PEŁNY TEKST, WYCIĄG]**
- VizDoom: rzadka nagroda 100% wobec 0% dla A3C; bardzo rzadka 66% powtórzeń z pełnym wynikiem wobec 0.
- Mario: ponad 30% poziomu bez nagrody, potem zatrzymanie przy rozpadlinie wymagającej 15–20 właściwych naciśnięć. Autorzy piszą, że metoda nie przenosi się wprost na sytuacje, w których okazji do interakcji jest mało.

**Burda Y. i in. (2018). Large-Scale Study of Curiosity-Driven Learning.** arXiv 1808.04355. **[PEŁNY TEKST, WYCIĄG]**
- 54 środowiska, po 3 powtórzenia. Ciekawość lepsza od losu w ok. 70–75% gier Atari, w części gorsza.
- Telewizor sterowany działaniem agenta drastycznie spowolnił uczenie. Autorzy przypuszczają, że gry są tak projektowane, iż nowość i nagroda idą razem. Nie wolno tego przenosić na manipulację.

**Sekar R. i in. (2020). Plan2Explore.** arXiv 2005.05960. **[PEŁNY TEKST, WYCIĄG]**
- Wynik bez douczania, średnia: 564; ciekawość 489; los 342; Dreamer uczony zadania 695. Na kilku zadaniach przegrywa z losem lub ciekawością. 3 powtórzenia.

**Mendonca R. i in. (2021). LEXA.** arXiv 2110.09514. **[PEŁNY TEKST, WYCIĄG]**
- RoboBins 69,4%, kuchnia 37,5%, z wyuczoną miarą odległości w czasie. Z prostą odległością kosinusową: 45,8% i 6,0%, bo ta miara widzi głównie ramię, a pomija przedmiot. **Wniosek:** miara rozbieżności potrafi decydować o wyniku.

**Sancaktar C., Blaes S., Martius G. (2022). CEE-US.** arXiv 2206.11403. **[PEŁNY TEKST, WYCIĄG]**
- Zespół sieci grafowych i planowanie niezgody modeli. 300 iteracji po 2000 przejść, według autorów ok. 6,5 godz. interakcji.
- Kolejność: przesuwanie ok. iteracji 8, **podnoszenie ok. 30** (z przeliczenia 60 tys. przejść), rzucanie ok. 50.
- Potem bez douczania: przenoszenie 94–97%, wieża z 2 klocków 91%, z 3 już 27%, z 4 tylko 2%.
- Model bez podziału na obiekty potrzebował ok. 10 razy więcej danych. RND, ICM i niezgoda z uczoną polityką rzadko dotykały przedmiotów.
- Ograniczenia: symulacja, pełny stan, nagrodę zadania na końcu podaje człowiek. Nie podano porównania z losem.

**Schneider T. i in. (2022). Active Inference for Robotic Manipulation.** arXiv 2206.10313. **[PEŁNY TEKST, WYCIĄG]**
- Cel: nagroda plus zysk informacji o parametrach modelu. Znajduje rzadką nagrodę w toczeniu kulki. Wersja bez informacji i SAC nie znajdują jej w 10 tys. epizodów.
- **Po jednym powtórzeniu**, więc to tylko wskazówka.

### 3.4. Cele i porażki w uczeniu ze wzmocnieniem

**Andrychowicz M. i in. (2017). Hindsight Experience Replay.** NIPS 2017, arXiv 1707.01495. **[PEŁNY TEKST]**
- Ramię Fetch w symulacji, nagroda 0/1, 5 powtórzeń. DDPG bez HER: żadne zadanie. Z nagrodą za nowość: tylko pewien postęp w ślizganiu. Z HER: prawie doskonale.
- Przełączanie bitów: bez HER do n = 13, z HER do n = 50.
- **Chwyt, sprawdzone w tekście:** „zapisaliśmy jeden stan, w którym kostka jest chwycona” i połowa epizodów treningowych zaczyna się od niego. Przypis: bez tego stanu **nie udało się** wyuczyć żadnej polityki. Później okazało się, że wystarczy, by cel był czasem na stole, a czasem w powietrzu.
- Inne ułatwienia: stała orientacja chwytaka, sterowanie położeniem, położenie przedmiotu podane względem chwytaka, tolerancja 7 cm.
- Nagroda za zmniejszanie odległości **nie rozwiązała żadnego zadania**, także z HER. Agent bywał uczony, by w ogóle nie dotykać kostki.
- Robot: 2 z 5, po dodaniu szumu do obserwacji 5 z 5.

**Kiedy HER zawodzi:**
- *Cele osiągnięte nie stykają się z żądanymi.* Ren Z. i in. (2019), Hindsight Goal Generation, arXiv 1906.04279 **[PEŁNY TEKST, WYCIĄG]**: cele zastępcze długo tkwiły wokół położenia startowego. Ich metoda była lepsza w 4 z 8 środowisk, w pozostałych podobna.
- *Świat losowy.* USHER, arXiv 2207.01115 **[PEŁNY TEKST, WYCIĄG]**: HER ogląda tylko przebiegi, w których się udało, więc zaniża ryzyko. Robot rzucający: ok. 75% wobec 55%. Prawdziwy robot: 6 z 10 wobec 4 z 10.
- **Wniosek:** jeśli przedmiot nigdy nie oderwał się od stołu, HER nie wytworzy ani jednego przykładu „w powietrzu”. Uogólnienie sieci jest wtedy jedyną nadzieją.

**Nair A. i in. (2018). Overcoming Exploration in RL with Demonstrations.** arXiv 1709.10089. **[PEŁNY TEKST, WYCIĄG]**
- Autorzy nazywają przypadkowy chwyt „skrajnie mało prawdopodobnym”. 100 pokazów.
- Układanie 2 i 3 klocków: z pokazami 99%, HER bez pokazów **0%**.

**Pinto L., Gupta A. (2015). Supersizing Self-supervision.** arXiv 1509.06825. **[PEŁNY TEKST, WYCIĄG]**
- 50 tys. prób, 700 godz. Losowe próby udawały się w **8,05%**, ale los działał wewnątrz gotowego programu: zjazd z góry, zamknięcie palców, podniesienie, wykrycie przedmiotu. Losowano tylko x, y i kąt. Nowe przedmioty: 66%.

**„Rethinking Self-Repair in Code-as-Policy Agents” (Aphale S., Singh A., 2026).** arXiv 2611.06863. **[ŹRÓDŁO WTÓRNE: automatyczne streszczenie pracy]**
- 252 porażki w symulowanej manipulacji. Wskazówka po porażce naprawiła 85,3%, zwykłe ponowne losowanie 68,3%.
- Wskazówka z **innej** porażki i stała wskazówka do zadania działały prawie tak samo jak właściwa.
- Dotyczy modeli językowych piszących programy, nie modelu ruchu. Wzór kontroli jest jednak dla nas bardzo cenny.

**Fail2Progress (2025).** arXiv 2509.01746. **[PEŁNY TEKST, WYCIĄG]**
- Z porażki tworzy 20 ukierunkowanych symulacji (zysk informacji, metoda Steina) i poprawia model skutków. Powodzenie: 86%, próbkowanie 53%, samo ponowne planowanie 24%, model wyjściowy 11%.
- Wymaga modelu nauczonego na 40 tys. wykonań, gotowych umiejętności i symulatora.

**Grollman D., Billard A. (2011/2012). Donut as I do / Robot Learning from Failed Demonstrations.** **[ABSTRAKT]** Uczenie z **cudzych** nieudanych pokazów: unikać tego, co zawiodło, i badać tam, gdzie pokazy się różniły. Zaznaczają, że w wielu wymiarach prawdopodobnie potrzeba dodatkowych informacji.

### 3.5. Klasyczna optymalizacja i mało prób

**Deisenroth M. P., Fox D., Rasmussen C. E. Gaussian Processes for Data-Efficient Learning in Robotics and Control (PILCO).** arXiv 1502.02860. **[PEŁNY TEKST, WYCIĄG]**
- Prawdziwe wahadło na wózku: 17,5 s interakcji. Układanie klocków tanim ramieniem: ok. 10 prób na sterownik, 230 s na pięć klocków.
- Model bez niepewności: powodzenie spada z 94,5% do **0%**. To mocny dowód, że niepewność modelu jest konieczna.
- Koszt nasycany sam wywołuje badanie daleko od celu. Ograniczenia: gładka dynamika, przybliżenie jednym rozkładem Gaussa, minima lokalne.

**Chatzilygeroudis K. i in. Przegląd uczenia „w garści prób”.** arXiv 1807.02303. **[PEŁNY TEKST, WYCIĄG]**
- Metody z modelem są zwykle oszczędniejsze, lecz działają w małych przestrzeniach. Optymalizacja bayesowska źle znosi wiele parametrów i żyje z dobrej wiedzy wstępnej.

**Kaushik R., Chatzilygeroudis K., Mouret J.-B. (2018). Multi-DEX.** arXiv 1806.09351. **[PEŁNY TEKST, WYCIĄG]**
- Trzy cele naraz: nowość przewidzianego przebiegu, przewidziana nagroda, mała niepewność modelu. Osobny bufor na rzadkie udane przejścia.
- Rzadkie lub zwodnicze zadania: rozwiązane w ok. 100–200 prób. Black-DROPS, CMA-ES i TRPO w zadaniach z kolejnymi celami i zwodniczym wahadłem pozostały blisko zera.
- **Wniosek:** dokładanie nowości do planowania ku nagrodzie ratuje sytuację, gdy nagroda jest płaska. Wszystko w symulacji, zadania bez chwytania.

**Cully A. i in. (2015). Robots that can adapt like animals (IT&E).** arXiv 1407.3501. **[PEŁNY TEKST, WYCIĄG]**
- Każda nieudana próba obniża ocenę podobnych zachowań przez proces Gaussa. Sześcionóg po uszkodzeniu: mediana 8 prób, 66 s. Ramię: zwykle poniżej 10 prób.
- Cena z góry: 40 mln symulacji, ok. dwa tygodnie. Optymalizacja bayesowska bez tej mapy nie znalazła działającego chodu.

**Chatzilygeroudis K. i in. (2017). Black-DROPS.** arXiv 1703.07261. **[ABSTRAKT]** Planowanie na modelu z niepewnością czarnoskrzynkowym optymalizatorem.

**Jägersand M., Fuentes O., Nelson R. (1997). Experimental Evaluation of Uncalibrated Visual Servoing.** ICRA. **[ABSTRAKT]** Jakobian uczony w trakcie ruchu (Broyden), 3, 6 i 12 stopni swobody, powtarzalność lepsza niż zwykłe sterowanie stawami. Liczby iteracji nie sprawdzono.

### 3.6. Planowanie informacji o celu

**Mehta V. i in. (2022). Exploration via Planning for Information about the Optimal Trajectory (TIP).** arXiv 2210.04642. **[PEŁNY TEKST]**
- Z modelu wyuczonego na wszystkich danych losuje możliwe światy, w każdym planuje najlepszy przebieg i wybiera próbę, która najwięcej powie o tym przebiegu.
- Ten sam model i planista we wszystkich odmianach, więc porównanie jest uczciwe. Mediana liczby **próbek**, 5 powtórzeń:

| Zadanie | TIP: informacja o rozwiązaniu | DIP: informacja o świecie | MPC: prosto do celu | BARL | PETS | SAC |
|---|---:|---:|---:|---:|---:|---:|
| Wahadło | 21 | 36 | 46 | 21 | 5,6 tys. | 7 tys. |
| Wózek | 131 | 161 | 201 | 111 | 1,63 tys. | 32 tys. |
| Beta | 46 | 276 | 76 | 186 | 330 | 12 tys. |
| Beta + obrót | 201 | >500 | >500 | >500 | 400 | 30 tys. |
| Reacher | 251 | >1 tys. | 751 | 251 | 700 | 23 tys. |

- Odmiana wybierająca **całą próbę naraz** (tabela z tekstu pracy):

| Zadanie | oTIP | oMPC | oDIP | Optymalizacja bayesowska |
|---|---:|---:|---:|---:|
| Nieliniowe 1 | 41 | 91 | 51 | 210 |
| Nieliniowe 2 | 51 | 61 | >200 | 60 |
| Ścieżka przy lawie | 41 | 101 | 101 | >2 tys. |

- Ograniczenia: nagroda znana, stan do 10 wymiarów, działanie do 2, dynamika dobrze opisana procesem Gaussa, 22–425 s obliczeń na krok, brak prawdziwego robota i brak chwytania.

**Mehta V. i in. BARL: An Experimental Design Perspective on Model-Based RL.** arXiv 2112.05244. **[PEŁNY TEKST, WYCIĄG]**
- Pyta o dowolny stan i działanie (potrzebny symulator). Reacher 251 wobec 751 dla MPC. W zadaniu beta **MPC było lepsze: 36 wobec 96**.

**Russo D., Van Roy B. Learning to Optimize via Information-Directed Sampling.** arXiv 1403.5556. **[PEŁNY TEKST, WYCIĄG]**
- Minimalizuje (oczekiwana strata)² / (informacja o **najlepszym działaniu**). Żal najwyżej √(λ·H·T), gdy iloraz nie przekracza λ.
- Próbkowanie Thompsona i UCB nie wybiorą działania, o którym wiadomo, że nie jest najlepsze, choćby ujawniało rozwiązanie. Koszt: ok. d prób zamiast log₂ d.
- Knowledge gradient w jednym z przykładów nigdy nie wybiera działania informacyjnego i jego strata rośnie liniowo. Informacja o całym świecie marnuje próby na rzeczy nieistotne.
- **Wniosek:** krótkowzroczne „maksymalizuj oczekiwany przyrost kompetencji po jednej próbie” ma tę samą wadę co knowledge gradient. Gdy żadna pojedyncza próba nie poprawi wyniku, kryterium równa się zeru wszędzie.

**da Silva B., Konidaris G., Barto A. (2014). Active Learning of Parameterized Skills.** ICML 2014, PMLR 32, 1737–1745. **[PEŁNY TEKST, WYCIĄG]**
- Wybiera zadanie, którego ćwiczenie najbardziej podniesie oczekiwany wynik umiejętności w całym rozkładzie zadań (EISP). Symulowana katapulta, 50 terenów. Zwykłe expected improvement było najgorsze (wykresy, bez liczb).
- Jeden wymiar zadania. Zakłada, że po wybraniu zadania **potrafimy znaleźć dla niego prawie najlepszą politykę**. Nasz problem zaczyna się właśnie tam, gdzie to założenie zawodzi.

**„Learning What Matters” (QOED, 2026).** arXiv 2605.12084. **[PEŁNY TEKST, WYCIĄG]** Informacja tylko o tych parametrach fizycznych, które mają znaczenie. Prawdziwe balansowanie: 89% wobec 8% dla informacji o wszystkim, ale po 6 prób na odmianę. Potrzebuje gotowego opisu fizyki.

## 4. Sprawdzenie nowości (zadanie 2)

Zdanie sprawdzane: *„użyj poprzednich nieudanych prób i ich wyników, przez wyuczony model przewidujący, aby wybrać następną próbę o największym oczekiwanym przyroście kompetencji dla zadanego celu”*.

| Najbliższa praca | Porażki jako dane | Wyuczony model przewidujący | Wybiera **próbę** | Dla **zadanego** celu | Kryterium | Czego brakuje |
|---|---|---|---|---|---|---|
| **1. TIP / oTIP** (z BARL) | tak, wszystkie przejścia | tak, proces Gaussa | tak | tak | informacja o najlepszym przebiegu | Kontakt i chwyt, większe wymiary, uczony ogólny model, robot. Informacja to nie to samo co przyrost kompetencji |
| **2. EISP** (da Silva i in.) | pośrednio | model **wyniku**, nie świata | nie, wybiera zadanie | rozkład zadań | **oczekiwany przyrost umiejętności** | Wybór ruchu wewnątrz zadania, którego jeszcze nie umiemy |
| **3. SAGG-RIAC** | tak | tak, lokalna regresja | tak, z szumem wokół najlepszej próby | cele własne | **zmierzony** postęp w regionie | Przewidywanie przyrostu przed próbą; niepewność; cel z góry zadany |
| **4. Multi-DEX** (i PILCO, Black-DROPS) | tak | tak, proces Gaussa | tak | tak | nagroda, nowość, mała niepewność | Nowość nie jest liczona względem celu; brak chwytania |
| **5. IT&E** | tak, wprost | model wyniku z mapą z symulacji | tak | tak | górna granica przewidywanego wyniku | Bez drogiej mapy nie działa; nie uczy się nowego rodzaju zachowania |

Tuż za nimi: Schneider i in. 2022 (nagroda i informacja w manipulacji, jedno powtórzenie), PEG (model i wybór celu, ale bez zadanego celu), Fail2Progress (porażki i informacja, ale dane z symulatora).

**Werdykt.** Sama zasada **nie jest nowa**. Nie należy jej tak przedstawiać. Nie są nowe także: rozbieżność celu i wyniku jako sygnał, postęp kompetencji, zachowanie udanej części ruchu i zmiana reszty.

**Co wydaje się niezrobione** (tylko w granicach tego przeglądu, czyli kilku wyszukiwań, a nie dowodu braku):

1. **Wymiar celu, który nigdy się nie poruszył.** W pracach 1, 3 i 4 wcześniejsze dane zwykle choć trochę zmieniają wielkość docelową, albo cel leży w gładkim świecie. Nie znalazłem próby wyboru według informacji o rozwiązaniu tam, gdzie wysokość przedmiotu była zerowa we wszystkich próbach, a przejście wymaga nieciągłego kontaktu.
2. **Przyrost kompetencji wobec informacji o rozwiązaniu** na tym samym modelu, planiście i budżecie w manipulacji.
3. **Kontrola treści porażki** dla uczonego modelu ruchu: ta sama liczba prób, lecz wyniki przetasowane, cudze lub usunięte.
4. **Ten sam ogólny model świata** w wielu zadaniach zamiast modelu tworzonego od zera dla każdego.

**Wniosek, najważniejsze ryzyko.** Metody typu TIP losują możliwe światy z modelu. Jeśli **żaden** wylosowany świat nie zawiera podniesienia, „najlepszy przebieg” też go nie zawiera i kryterium nie skieruje ku chwytowi. Niepewność modelu musi więc obejmować możliwość, której nigdy nie widziano. Trzeba to sprawdzić przed biegiem: policzyć, w ilu losowaniach modelu cel jest w ogóle osiągany.

## 5. Porównania przy równym budżecie (zadanie 3)

A los, B ciekawość błędem, C postęp modelu, D badanie ku celowi, E postęp kompetencji, F pamięć porażek, G klasyczny optymalizator.

| Porównanie | Wynik | Praca | Siła dowodu |
|---|---|---|---|
| A i B | B gorsze: 91% wobec 93% | Santucci 2013 | Dobra (wiele powtórzeń), bardzo proste ramię |
| A i B | B lepsze w 70–75% gier | Burda 2018 | Szeroka, po 3 powtórzenia, gry |
| A i B, przenoszenie | oba **zero** nagród (B jako nowość, 2 mld klatek) | Go-Explore 2021 | Dobra |
| B i C, jakość modelu | C wyraźnie lepsze przy szumie: 13,79 wobec 0,59 | Kim 2020 | Średnia, nie mierzy umiejętności |
| A i C, umiejętność | C gorsze od losu na ramieniu 15 stopni, nieco lepsze na czworonogu | SAGG-RIAC 2013 | Dobra, 15 powtórzeń na ramieniu |
| C i E | E lepsze; C na poziomie losu | Santucci 2013, SAGG-RIAC 2013 | Dobra, proste układy |
| A (losowe cele) i E | E 62% wobec 37%; w łatwej przestrzeni różnica mniejsza | IMGEP, SAGG-RIAC | Dobra |
| E i program ręczny | Równy lub lepszy program ręczny | IMGEP | Dobra |
| Informacja o świecie i informacja o rozwiązaniu | Druga lepsza we wszystkich 5 i 3 zadaniach | TIP 2022 | Dobra kontrola, 5 powtórzeń, małe układy |
| D (zachłanne) i informacja o rozwiązaniu | Zwykle druga, ale raz MPC 36 wobec 96 | TIP, BARL | Średnia |
| D i G | Model lepszy w 2 z 3 zadań, w trzecim remis (51, 61, 60) | TIP, tabela prób całych | Średnia |
| D + nowość i G, rzadka nagroda | ok. 100–200 prób; CMA-ES i Black-DROPS często blisko zera | Multi-DEX 2018 | Średnia, symulacja |
| F z właściwą i niewłaściwą treścią | Prawie bez różnicy; obie lepsze od losowania | Self-Repair 2026 | Znana ze streszczenia, modele językowe |
| F i ponowne planowanie | 86% wobec 24% | Fail2Progress 2025 | Średnia, dużo wiedzy z góry |

**Luki:** nie znalazłem bezpośredniego porównania E z informacją o rozwiązaniu (TIP), E z G ani F z dobrą kontrolą treści w ruchu robota.

## 6. Kiedy każde podejście zawodzi (zadanie 4)

| Podejście | Warunek porażki | Podstawa |
|---|---|---|
| **A. Los** | Potrzebny długi, dokładny ciąg działań. Czas rośnie wykładniczo z długością | Dowiedzione dla „zamka szyfrowego” (2^H prób) **[ŹRÓDŁO WTÓRNE]**; przełączanie bitów w HER; PPO w Go-Explore |
| **B. Błąd przewidywania** | Szum nie do przewidzenia; zadania nie do opanowania; gdy nowość nie ma związku z celem | Burda 2018, Kim 2020, Santucci 2013 |
| **B′. Niepewność modelu** | Świat dużo większy niż część potrzebna do celu; szum mylony z niewiedzą | Russo i Van Roy (przykład), TIP, arXiv 2507.08210 |
| **C. Postęp modelu** | Model poprawia się tam, gdzie umiejętność nie rośnie; nadmiar stopni swobody | SAGG-RIAC, Santucci 2013 |
| **D. Prosto do celu** | Zwodnicza odległość, minimum lokalne, płaski sygnał, model zbyt pewny siebie | Lehman i Stanley; HER (kara za odległość); PILCO bez niepewności: 0%; Multi-DEX |
| **E. Postęp kompetencji** | Jeden cel i same jednakowe porażki: postęp = 0. Wysoki wymiar celów. Powolny pomiar | Z definicji; SAGG-RIAC i CURIOUS wymieniają dwa ostatnie |
| **F. Pamięć porażek** | Porażki nie zmieniły wielkości docelowej; świat losowy; pamięć odradza całą okolicę, w której leży rozwiązanie | HGG, USHER; ostatnie to **Wniosek** |
| **G. Klasyczne** | Wiele parametrów, rzadka lub nieciągła funkcja celu, zły punkt startu | Chatzilygeroudis, Multi-DEX, Cully |
| **Informacja o rozwiązaniu** | Żaden możliwy świat w modelu nie zawiera rozwiązania; kryterium na jeden krok naprzód; koszt obliczeń | Dwa ostatnie: TIP, BARL; pierwsze to **Wniosek** |

Granice ogólne:

- **Igła w stogu siana.** Jeśli wynik jest taki sam dla wszystkich prób oprócz maleńkiego obszaru i nie ma innej wskazówki, żadna metoda nie będzie średnio lepsza od przeszukiwania. Pomóc może tylko struktura: wiedza wstępna, pośredni sygnał (dotyk, względna odległość, ruch przedmiotu) albo gładkość. **[NIEOTWARTE: twierdzenia No Free Lunch]**
- **Kształtowanie nagrody** bez zmiany najlepszej polityki ma postać γΦ(s′) − Φ(s) (Ng, Harada, Russell 1999). **[NIEOTWARTE]** HER pokazuje, że kilka prostych nagród opartych na odległości, także różnicowych, nie pomogło.

## 7. Podniesienie przedmiotu bez wiedzy o chwycie: co naprawdę było potrzebne

| Praca | Czy chwyt pojawił się sam | Ukryta pomoc |
|---|---|---|
| HER | **Nie** w głównym doświadczeniu | Połowa startów z kostką w chwytaku; później cele częściowo na stole; stała orientacja, położenie względem chwytaka |
| Nair i in. | Nie, HER bez pokazów 0% w układaniu | 100 pokazów, cofanie do ich stanów |
| Go-Explore | Tak, w symulacji | Cofanie stanu; opis komórek zawiera dotyk i chwyt |
| Skew-Fit | Tak, w wersji uproszczonej | Ruch w dwóch wymiarach, wyrównana oś, część celów na podłożu |
| Pinto i Gupta | Częściowo | Gotowy ruch „zjedź, zamknij, podnieś” |
| MEGA/OMEGA | Tak, układanie od zera | Miliony kroków, cele od łatwych do rzadkich |
| **CEE-US** | **Tak, po ok. 60 tys. przejść** | Model z podziałem na obiekty, pełny stan, planowanie niezgody modeli |
| IMGEP | Narzędzia, nie chwyt | Osobna przestrzeń celów dla każdego obiektu, zachowanie początku ruchu |

Powtarzają się trzy składniki: **(1)** cele lub model opisane **przedmiotem**, nie tylko ramieniem, **(2)** stan pośredni, który da się zauważyć i utrzymać (dotyk, pierwszy ruch przedmiotu), **(3)** cele łatwiejsze od końcowego, styczne z tym, co już się zdarza. Żadna z otwartych prac nie pokazała podniesienia na prawdziwym robocie po kilkunastu próbach bez wiedzy o chwycie.

## 8. Co z tego wynika dla doświadczenia

1. **Obowiązkowi rywale:** planowanie prosto do celu na **tym samym** modelu, informacja o świecie, informacja o rozwiązaniu (oTIP), CMA-ES lub optymalizacja bayesowska, los. Bez oTIP twierdzenie o nowości będzie słabe.
2. **Kontrola pamięci porażek:** prawdziwe wyniki, wyniki przetasowane, wyniki z innego zadania, sama większa liczba prób.
3. **Test wstępny:** w ilu losowaniach modelu cel jest osiągalny. Jeśli w żadnym, wyboru próby nie da się uratować samym kryterium.
4. **Prosty rywal z IMGEP:** zachowaj ruch do pierwszego poruszenia przedmiotu, zmieniaj tylko resztę. Daje bardzo duży efekt i nie wymaga modelu świata.
5. **Nie używać samego postępu kompetencji** przy jednym celu i samych porażkach. Trzeba mierzyć także wielkości pośrednie albo przewidywać przyrost na więcej niż jedną próbę.
6. Jawnie spisać całą wiedzę podaną z góry: opis stanu, stałą orientację, gotowe ruchy, starty i cofanie stanu.

## 9. Czego nie sprawdzono

- **Tylko streszczenia:** IAC 2007, Colas 2022 (przegląd), Lehman i Stanley 2011, Black-DROPS, Grollman i Billard, Jägersand 1997. Także Guo i Brunskill 2019, *Directed Exploration for Reinforcement Learning*, arXiv 1906.07805 (polityka warunkowana celem prowadzi do niepewnych stanów).
- **Tylko automatyczne streszczenie:** Self-Repair 2026. Przed użyciem jako argument trzeba otworzyć oryginał.
- **Nieotwarte, choć były na liście:** Schmidhuber, Barto i Singh 2004, Gottlieb i Oudeyer 2018, Poli i in., Moulin-Frier, UVFA 2015, RIG, MAP-Elites (znane przez Cully i in.), entropy search, knowledge gradient (znane przez Russo i Van Roy), iteracyjne uczenie sterowania, Ng 1999, No Free Lunch.
- **Dolne granice liczby prób** znam z opisów wyszukiwarki, nie z dowodów.
- Wyciągi narzędzia mogą zawierać pomyłki. Liczby z HER, SAGG-RIAC i tabeli całych prób oTIP czytałem bezpośrednio. Duża tabela TIP pochodzi z wyciągu.
- Przeszukanie nowości obejmowało trzy wyszukiwania znaczeniowe i kilka zwykłych. Brak trafienia nie dowodzi braku pracy.
