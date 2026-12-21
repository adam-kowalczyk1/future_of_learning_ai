# Elementarna jednostka ucząca się: dlaczego serwo wygrywa i co z tego wynika

Data: 21–22.12.2026. Praca teoretyczna: żaden nowy mózg nie był trenowany.

Oznaczenia: **[W]** wiedza z publikacji albo z naszych plików, **[M]** własne wyprowadzenie (wzory sprawdzone liczbowo w [sprawdzenie_wzorow.py](sprawdzenie_wzorow.py)), **[H]** hipoteza do sprawdzenia, **[S]** spekulacja.

## 0. Odpowiedź w skrócie

1. **Serwo nie jest mądrzejsze od naszego modelu. Zadaje łatwiejsze pytanie.** Model odpowiada na pytanie „gdzie będzie punkt przy dowolnej pozie?”. Serwo pyta: „w którą stronę i jak mocno przesunie się punkt, jeśli teraz ruszę tym kanałem?”. To 12 liczb, a 6 ruchów próbnych daje dokładnie 12 równań.
2. **Serwo nie musi mieć racji. Musi się mylić o mniej niż 100%.** Dopóki krok zmniejsza błąd, następne spojrzenie poprawia resztę.
3. **Najmniejsza sensowna jednostka to nie neuron, tylko relacja**: jedna liczba „ile moja aktywność zmienia tę obserwację” i druga „jak bardzo jestem tego pewna”. Jednostki współpracują przez dwie wspólne sumy.
4. **Taka jednostka w większości już istnieje** pod innymi nazwami (filtr Kalmana dla Jakobianu, regresja bayesowska online, adaptacyjne sterowanie bez modelu). Nowością nie jest reguła. Otwarte pozostaje to, jak z wielu takich relacji zrobić pamięć, która przyspiesza następne uczenie.

## 1. Serwo rozłożone na najmniejsze operacje

| # | Operacja | Wzór | Co daje informacyjnie |
|---|---|---|---|
| 1 | Różnica | Δu = u₂ − u₁ | Usuwa wszystko, co stałe: położenie kamery, przesunięcie napędu, zero skali |
| 2 | Kopia własnego polecenia | a = c₂ − c₁ | Mówi, która część zmiany może być moja |
| 3 | Przewidywanie | m = J a (suma iloczynów) | Zamienia wiedzę na twierdzenie, które da się obalić |
| 4 | Zaskoczenie | ε = Δu − m | Zostawia tylko to, czego jeszcze nie wiem |
| 5 | Podział zasługi | k = P a / (aᵀP a + r) | Więcej poprawki dostaje kanał, który był aktywny i niepewny |
| 6 | Poprawka | J ← J + ε kᵀ | Uczenie w jednym kroku |
| 7 | Spadek niepewności | P ← P − k aᵀP | Kanał sprawdzony uczy się wolniej |
| 8 | Zapominanie | P ← P + qI | Stara wiedza traci ważność |
| 9 | Błąd do celu | e = cel − u | Liczony z obserwacji, nie z przewidywania |
| 10 | Odwrócenie | a = Jᵀ(JJᵀ + μI)⁻¹ e | Te same wagi czytane wstecz: kto może zmniejszyć ten błąd |
| 11 | Pobudzenie | własny ruch, próbny albo zwykły | Bez własnego ruchu wpływu nie da się poznać (osobne ruchy próbne okazały się niekonieczne, część 7) |

Wszystko sprowadza się do pięciu działań podstawowych: **odejmowanie, mnożenie dwóch sygnałów, wspólna suma, dzielenie przez sumę i pamięć, która wycieka.** Nie ma tu warstw, funkcji nieliniowych ani propagacji wstecznej.

### 1.1. Ile informacji potrzeba [M]

- Niewiadomych jest 12 (2 współrzędne × 6 kanałów). Jeden ruch daje 2 równania. Sześć niezależnych ruchów daje układ, który się **rozwiązuje**, a nie „uczy statystycznie”.
- Ruch próbny przesuwa punkt o ok. 30 px przy szumie 1–2 px, czyli daje 4–5 bitów na liczbę. Razem wystarcza ok. 50–60 bitów.
- Model świata musi znać funkcję dla wszystkich póz, wszystkich punktów ciała i jednej kamery naraz. Tysiące doświadczeń idą na wiedzę, z której przy jednym celu używa się drobnego ułamka.

### 1.2. Dlaczego wolno się mylić [M]

Po jednym kroku błąd wynosi e₂ = (I − J\* K) e₁, gdzie J\* to prawdziwy wpływ, a K to krok liczony z oszacowania. Jeśli ‖I − J\* K‖ = ρ < 1, błąd po n krokach jest najwyżej ρⁿ razy początkowy.

- Sama pomyłka kierunku o kąt θ daje ρ = 2 sin(θ/2). Pomyłka o 35° to ρ = 0,60, czyli po 6 krokach zostaje 5% błędu. Granica to 60°.
- Zły rozmiar kroku jest nieszkodliwy między 0 a 2 razy właściwy.
- **Pomyłka stała działa inaczej.** Jeśli model twierdzi, że przy zerowym ruchu punkt przesunie się o b, robot zatrzyma się w odległości b od celu i żadna liczba kroków tego nie naprawi.

Stąd główny wniosek: **liczy się nie wielkość błędu modelu, lecz jego rodzaj.** Błąd proporcjonalny do ruchu znika w pętli, a błąd stały zostaje.

### 1.3. Dlaczego nasz model przegrał

Pomiar na 24 robotach, po 20 póz w każdym z 5 światów (E30 część C, `logs/E30/egzC_opis.json`). Model zamrożony, bez uczenia. „Sondy” to wpływ policzony z 6 ruchów próbnych. Mediany.

| | Dom | Zmiana kamery | Zmiana napędów |
|---|---|---|---|
| Ruch przewidywany przez model przy **zerowej** komendzie | 0,9 px | 1,3 px | **23,5 px** |
| Błąd wpływu, model | 34% | **66%** | 50% |
| Błąd wpływu, sondy | 16% | 17% | 18% |
| Udział póz, w których krok z modelu nie zmniejsza błędu (ρ ≥ 1) | 27% | **80%** | 38% |
| To samo dla sond | 1% | 0% | 2% |

Są więc **dwie różne awarie**:

- **Po zmianie napędów psuje stały błąd.** C1: 23,5 px [17,9; 28,3], POTWIERDZONE. Liczenie tylko różnicy przewidywań („kotwica”) zostawia 20% błędu małego kroku [13%; 27%], C2 POTWIERDZONE.
- **Po zmianie kamery psuje kierunek.** U typowego robota w 83% póz [73%; 89%] krok z modelu może oddalać od celu, C3 POTWIERDZONE. Kotwica tego nie naprawi, trzeba nauczyć się wpływu od nowa.

Jest też druga strona. Wpływ zależy od pozy: po przesunięciu komendy o 0,1 / 0,2 / 0,4 zmienia się o 18% / 36% / 64%. Dlatego sondy wygrywają przy małych krokach (1,2 wobec 4,9 px w domu), a przy dużym kroku 0,4 lepszy jest model (25,8 wobec 29,3 px). **Serwo zna dokładnie jedno miejsce, model zna niedokładnie całą okolicę.** To tłumaczy, czemu ich połączenie jest najlepsze.

Wariant C z E29 (model + serwo) uczył się poprawki liniowej w ruchu: R·a. Dla a = 0 taka poprawka wynosi zero, więc **z samej konstrukcji nie mogła usunąć stałego błędu**. To był błąd mojego projektu, a nie dowód, że łączenie modelu z serwem nie działa. Werdykty E29 pozostają bez zmian.

## 2. Elementarna jednostka

### 2.1. Definicja [M]

Jednostka opisuje jedną parę: własny kanał aktywności i oraz obserwację y. Przechowuje:

- `w`: wpływ (ile zmieni się y na jednostkę mojej aktywności),
- `p`: niepewność tego wpływu,
- `x`: ślad własnej niedawnej aktywności.

W każdej chwili:

```
ślad          x_i ← suma ostatnich własnych aktywności z wagami opóźnień
przewidywanie m_i = w_i x_i ,   niepewność  s_i = p_i x_i²
wspólne       M = Σ m_j ,       S = Σ s_j + r            (dwie sumy rozgłaszane do wszystkich)
zaskoczenie   ε = Δy − M
uczenie       k_i = p_i x_i / S ,   w_i ← w_i + k_i ε ,   p_i ← (1 − k_i x_i) p_i + q_i
działanie     a_i = w_i e / (Σ w_j² + μ) + ruch próbny ∝ √p_i
```

Jednostka nie zna swojego numeru, liczby pozostałych, przegubów ani geometrii. Słyszy tylko dwie sumy i błąd.

### 2.2. Sześć wymaganych własności

| Własność | Jak jest spełniona | Granica |
|---|---|---|
| Odkrywa wpływ własnej aktywności | iloczyn śladu i zaskoczenia, po odjęciu tego, co wyjaśnili inni | musi się sama poruszyć; dwa kanały ruszające się zawsze razem są nie do rozróżnienia, znana jest tylko ich suma |
| Integruje skutki opóźnione | kilka śladów o różnych opóźnieniach, osobna waga na każdy | nie zobaczy skutku późniejszego niż najdłuższy ślad; k śladów to k razy więcej ruchów próbnych |
| Ocenia wiarygodność | `p` przed ruchem, ε²/S po ruchu (powinno wynosić średnio 1) | jedno zaskoczenie nie odróżnia szumu od zmiany świata |
| Aktualizuje się lokalnie | potrzebuje własnych `w`, `p`, `x` i dwóch sum | bez wspólnej sumy przestaje działać (niżej) |
| Współpracuje | suma przewidywań dzieli zasługę, suma kwadratów wag dzieli pracę | sama przekątna niepewności nie pamięta, że dwa kanały się mylą |
| Nie zna anatomii | nic w regule od niej nie zależy | wiedza jest lokalna: ważna w okolicy bieżącej pozy |

### 2.3. Co sprawdziłem liczbowo [M]

Zadania czysto matematyczne, bez robota:

- Przy ruchach próbnych po jednym kanale zbiór jednostek jest **dokładnie** równy pełnemu filtrowi Kalmana.
- Przy ruchach skorelowanych czysta reguła Hebba myli się o 135%, jednostki ze wspólną sumą o 1,5%, a pełny filtr o 1,1%. **Wspólna suma jest więc konieczna, a pełna macierz niepewności prawie nie.**
- Skutek opóźniony o 3 kroki: ze śladami błąd 0,7%, bez śladów 99%.
- Stałego błędu 28 poprawka liniowa nie usuwa (zostaje 27,1), a zakotwiczenie usuwa go całkowicie.
- **Wynik przeciw mojemu pomysłowi:** otwieranie niepewności po zaskoczeniu (18,5 ruchu do odzyskania wpływu) nie było szybsze niż dobrze dobrane stałe zapominanie (16,5). Bez zapominania: brak powrotu w 80 ruchach.

### 2.4. Czego taka jednostka nie potrafi

- **Nie pamięta.** Po zmianie świata nadpisuje starą wiedzę, więc po powrocie uczy się od nowa.
- **Nie przewiduje daleko.** Wpływ zależy od pozy, a jednostka zna go tylko tu i teraz.
- **Nie zauważy przeszkody ani zasłonięcia**, dopóki się nie wydarzy.

To są dokładnie miejsca, w których model świata powinien mieć przewagę, jeśli będzie używany jako **podpowiedź z podaną niepewnością**, a nie jako wyrocznia.

## 3. Prostsza reprezentacja

Neurony nie są tu potrzebne. Ten sam układ można zapisać na trzy równoważne sposoby:

1. **Macierz i jej niepewność**: J (2×6) i P (6×6). Najkrótszy zapis, dokładny dla jednego miejsca.
2. **Lista relacji**: trójki (kanał, obserwacja, wpływ ± niepewność). Rośnie tam, gdzie wpływ jest niezerowy. Pozwala dodawać i usuwać kanały oraz obserwacje.
3. **Graf czynników** z komunikatami Gaussa: relacje jako krawędzie, wspólne sumy jako węzły. Ta sama matematyka, gotowa na rozproszenie.

**Zalecam zapis 2.** Jest najprostszy z tych, które spełniają wszystkie sześć wymagań, a pamięć dostaje się w nim naturalnie: to kilka list relacji z etykietą sytuacji.

## 4. Czy to już istnieje

| Rozwiązanie | Wspólne z jednostką | Czego brakuje albo co jest inne |
|---|---|---|
| Klasyczne serwo z uczonym Jakobianem (Broyden, Kalman; Hosoda i Asada, Jägersand) | prawie wszystko: wpływ, niepewność, poprawka po ruchu | scentralizowana macierz, brak opóźnień, brak pamięci wielu sytuacji |
| Uczenie hebbowskie | iloczyn dwóch lokalnych sygnałów | uczy się współwystępowania, nie wpływu; brak zaskoczenia i niepewności |
| [DEP, Der i Martius 2015](https://arxiv.org/abs/1505.00835) | uczenie z pochodnych czujników w pętli ciało–świat, bez wiedzy o ciele | tworzy zachowania samorzutne, nie dąży do zadanego celu |
| Predictive coding | błąd przewidywania ważony precyzją | klasycznie wyjaśnia wejście; działanie wymaga rozszerzenia (active inference), np. [ramię z regulatorem active inference](https://arxiv.org/abs/1909.12768) |
| Sterowanie adaptacyjne z modelem odniesienia | parametry poprawiane w pętli, dowody stabilności | zwykle z góry znana struktura równań robota |
| Adaptacyjne sterowanie bez modelu (Hou) | jedna uczona „pochodna” wpływu wejścia na wyjście, tylko z danych | brak jawnej niepewności i podziału zasługi między jednostki |
| [Neuron jako regulator sterowany danymi, 2024](https://arxiv.org/abs/2401.01489) | pojedynczy neuron steruje otoczeniem; szum potrzebny do uczenia | głównie układy skalarne; współpraca wielu neuronów zostawiona na później |
| [ISO-learning, Porr i Wörgötter 2002](https://proceedings.neurips.cc/paper_files/paper/2002/file/10907813b97e249163587e6246612e21-Paper.pdf) | ślady czasowe zamieniają odruch w działanie wyprzedzające | brak niepewności |
| [Synapsy bayesowskie, Aitchison i in. 2021](https://arxiv.org/abs/1410.1029) | niepewność na każdą wagę ustala szybkość uczenia | nie dotyczy sterowania ciałem |
| [Lokalne jednostki sensomotoryczne, 2020](https://arxiv.org/abs/2004.12097) | rozproszone jednostki uczą się lokalnego Jakobianu, z dowodem stabilności | jednostka to obszar pozy, a nie relacja; liczba jednostek rośnie wykładniczo z liczbą stopni swobody |
| [Blokowanie i odblokowanie modułów, 12.2026](https://arxiv.org/abs/2612.14069) | wnioskowanie, który moduł się zmienił, i przywoływanie znanych poprawek | podział na moduły podany z góry |
| Zwykłe sieci głębokie | mogą przybliżyć dowolny wpływ | uczenie globalne, brak własnej niepewności, zapominanie |

Opisy opieram na streszczeniach i omówieniach, nie na pełnej lekturze wszystkich prac.

**Ocena nowości:** sama jednostka to przekątny filtr Kalmana ze śladami. Nie jest nowa. Nie znalazłem pracy, która łączy wszystkie sześć własności, sprawdza je na zmianie kamery i napędów oraz mierzy, czy **pamięć relacji zmniejsza liczbę prób przy następnej zmianie**. Brak znaleziska to nie dowód, że takiej pracy nie ma.

## 5. Co zmieniłbym w architekturze

1. **Pętla z relacji jako podstawa.** Działa od pierwszych 6 ruchów i niczego nie zakłada.
2. **Model świata jako podpowiedź.** Podaje początkowe `w`, ale tylko jako różnicę przewidywań (zakotwiczenie) i z niepewnością, która rośnie, gdy model się myli.
3. **Pamięć jako zbiór list relacji.** Nowa sytuacja najpierw sprawdza, czy pasuje stara lista. Uczenie od zera tylko wtedy, gdy żadna nie pasuje.
4. **Pewność pomiaru musi obejmować całą historię celu.** W E30 robot rozpoznawał nieudany pojedynczy ruch, ale nie błąd zebrany wcześniej, i sama samoocena nie dała więcej trafień (T1 ODRZUCONE). Najpierw potrzebne jest lepsze widzenie.

## 6. Przewidywania, które można obalić [H]

| | Przewidywanie | Co je obala |
|---|---|---|
| J1 | Same jednostki lokalne dorównują pełnemu serwu | strata ≥ 0,5 celu na 40 ruchów |
| J2 | Bez wspólnej sumy układ wyraźnie słabnie | różnica < 0,5 celu |
| J3 | Zakotwiczenie naprawia model po zmianie napędów, ale nie po zmianie kamery | brak poprawy po zmianie napędów |
| J4 | Zakotwiczony model jako podpowiedź pozwala pominąć 6 ruchów próbnych bez straty | wynik gorszy od serwa o ≥ 0,5 celu |
| J5 | Pamięć list relacji skraca powrót do znanej sytuacji z 6 ruchów do 2 lub mniej | potrzebne ≥ 5 ruchów |

J1–J4 sprawdza część D eksperymentu E30, bez treningu sieci. J5 wymaga nowego mechanizmu pamięci, więc czeka na decyzję.

## 7. Co pokazał egzamin (E30 część D) [W]

24 roboty, 5 okresów po 40 ruchów, idealny pomiar punktu, kryteria zapisane wcześniej. Liczby to cele na 40 ruchów, mediana robotów. Pełny zapis: `logs/E30/egzD_analiza.json`.

| Wariant | Dom | Zmiana kamery | Zmiana napędów |
|---|---|---|---|
| Pełne serwo | 3,0 | 3,0 | 3,5 |
| Same jednostki lokalne | 3,0 | 2,5 | 3,5 |
| Bez wspólnej sumy (Hebb) | 0,5 | 0,0 | 0,5 |
| Bez patrzenia w trakcie | 0,0 | 0,0 | 0,0 |
| Bez zapominania | 3,0 | 1,25 | 3,0 |
| Nauka tylko w 6 pierwszych ruchach | 3,0 | 0,25 | 3,0 |
| Bez ruchów próbnych | 3,0 | 2,5 | 4,0 |
| Model W5c bez kotwicy | 6,0 | 0,75 | 0,5 |
| Model W5c z kotwicą | 6,0 | 1,25 | 4,75 |
| Model W5c z kotwicą i uczeniem serwa | 5,5 | 3,0 | 4,5 |

| | Wynik | Werdykt |
|---|---|---|
| J1 | jednostki lokalne − pełne serwo: −0,25 [−0,75; 0,25] | NIEROZSTRZYGNIĘTE (stratę 0,5 celu trudno wykluczyć) |
| J2 | ze wspólną sumą − bez niej: +2,4 [2,0; 3,0] | POTWIERDZONE |
| J3 | kotwica po zmianie napędów: +4,0 [2,75; 5,5]; po zmianie kamery 0,0 [0,0; 0,5] | część o napędach POTWIERDZONA; brak zysku po zmianie kamery tylko opisowo |
| J4 | model z kotwicą i uczeniem, bez ruchów próbnych, − serwo: +0,9 [0,25; 1,5] | POTWIERDZONE, i to z przewagą |
| J5 | pamięć list relacji | nie badane |

**Co z tego wynika**

- Najważniejsze operacje to **patrzenie po każdym ruchu** i **wspólna suma**. Bez którejkolwiek z nich układ prawie nie działa.
- Zapominanie i ciągłe uczenie liczą się głównie po zmianie kamery, czyli tam, gdzie zmienia się kierunek wpływu.
- **Ruchy próbne nie są wyraźnie potrzebne.** Zwykłe działanie też uczy (opisowo). To przeczy mojej tezie, że bez operacji 11 wpływu nie da się poznać: potrzebny jest własny ruch, ale nie musi być próbny.
- Model świata ma wiedzę, której serwo nie ma: w domu 6,0 wobec 3,0. Po zmianie napędów psuł go głównie stały błąd. Po zmianie kamery kotwica nie wystarcza, potrzebne jest uczenie.
- Najlepszy układ to podpowiedź modelu poprawiana regułą serwa.
