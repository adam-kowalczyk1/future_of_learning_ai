# Sześć operacji na wiedzy: co da się wyprowadzić z jednej zasady, a czego nie

Dokument teoretyczny do E21 (16.12.2026). Zaimplementowany i testowany jest tylko CREATE. Pozostałe pięć operacji to analiza na papierze. Wzory oznaczone ✔ sprawdza numerycznie `tests/test_osie.py`.

## Najkrócej
- **Jedna zasada wystarcza do oceniania wszystkich sześciu zmian:** zmianę warto zachować, gdy na przyszłych doświadczeniach oszczędza więcej błędu, niż kosztuje jej utrzymanie.
- **Ta sama zasada podpowiada, gdzie szukać zmiany, tylko w części przypadków.** Dla CREATE, DEFORM, DELETE i MERGE kierunek wynika z rachunku. Dla COMPOSE nie wynika.
- **SPLIT jest wyjątkiem.** Z samego przewidywania nie da się ustalić, która z dwóch zmiennych to nachylenie, a która tarcie. Potrzebne są działania robota zmieniające jedną rzecz naraz albo dodatkowe założenie.
- **W naszym modelu cztery operacje to jedna:** zmiana liczby wymiarów o jeden w górę (CREATE, SPLIT) albo w dół (DELETE, MERGE), a reszta to obrót osi.
- **Oryginalność jest umiarkowana.** Składniki są znane. Nie znaleźliśmy pracy, która łączy je w jednej regule dla ukrytych zmiennych w robocie, ale przegląd nie był wyczerpujący.

---

## 1. Model
Skutek pchnięcia *t*: **y_t = f₀(x_t) + Σ_k c_k(t)·W_k·φ(x_t) + szum**

- *x_t*: pchnięcie, *φ(x)*: jego cechy, *f₀*: część wspólna dla wszystkich światów,
- *c_k(t)*: wartość ukrytej zmiennej *k*, stała do następnej, niezapowiedzianej zmiany świata, z rozkładem początkowym N(0, 1),
- *W_k*: jak zmienna *k* zmienia skutek pchnięcia.

To w zasadzie model HiP-MDP ([Doshi-Velez i Konidaris 2013](https://arxiv.org/abs/1308.3513)). Nie jest naszym wkładem.

**Wspólny cel** to długość opisu przeżytych doświadczeń, liczona na bieżąco:

L(M) = Σ_t −log p_M(y_t | przeszłość) + κ·(liczba liczb w pamięci)

Pierwszy składnik sam karze zbędną złożoność. Wynika to z reguły łańcuchowej: suma przewidywań „krok po kroku” równa się minus logarytmowi wiarygodności brzegowej całych danych ([Grünwald 2004](https://arxiv.org/abs/math/0406077)).

## 2. Skąd biorą się kandydaci na zmianę

### DEFORM: doskonalenie tego, co jest
Zwykłe uczenie: ruch wzdłuż gradientu ∂L/∂W. Działa, dopóki gradient nie jest zerem.

### CREATE: nowa zmienna
Nowa oś zaczyna od W = 0. **W tym punkcie gradient jest dokładnie zerem**, bo dodatnie i ujemne c są równie prawdopodobne. Zwykłe uczenie nigdy nie ruszy z miejsca, potrzebny jest drugi rząd. Dla małej osi ε·w zysk w jednym odcinku stałego świata wynosi ✔:

Δ log p ≈ ½ε²·[(Σ_t wᵀg_t)² − wᵀHw], gdzie g_t = φ(x_t) ⊗ r_t, r_t to wybielona reszta, a H = Σ_t φφᵀ ⊗ I.

Gdy model jest kompletny, oba składniki średnio się znoszą. Zostają iloczyny **różnych** pchnięć g_t·g_s. Stąd trzy wnioski:
1. **Najlepszy kierunek nowej osi** to główny wektor własny kowariancji błędów między różnymi pchnięciami tego samego świata. To uzasadnia użycie SVD na opóźnionej kowariancji reszt.
2. **Szum niezależny w czasie daje zero** bez względu na wielkość, więc sam nie podpowiada osi.
3. **Szum skorelowany w czasie daje dodatni sygnał.** Żadna metoda oparta tylko na przewidywaniu go nie odrzuci, bo taki szum naprawdę da się przewidywać.

Pokrewne: liczba czynników z opóźnionej kowariancji ([Lam i Yao 2012](https://arxiv.org/abs/1206.0613)) i podział neuronu w punkcie siodłowym z warunku drugiego rzędu ([Liu i in. 2019](https://arxiv.org/abs/1910.02366)).

### SPLIT: rozdzielenie pomieszanych właściwości
Jeśli oś *k* miesza dwie właściwości, potrzebny jest drugi wymiar. W tym modelu to dokładnie CREATE, a potem obrót. **Obrót nie zmienia przewidywań:** dla dowolnej macierzy ortogonalnej Q zestaw QW daje tę samą wiarygodność ✔. Dlatego samo przewidywanie nie wskaże „właściwego” podziału. To szczególny przypadek znanego ograniczenia ([Locatello i in. 2018](https://arxiv.org/abs/1811.12359)).

Podział staje się możliwy, gdy:
- świat zmienia po jednej właściwości naraz, w różnych chwilach (por. [Lachapelle i in. 2021](https://arxiv.org/abs/2107.10098)), albo
- robot sam wykonuje działania czułe na jedną właściwość (por. [Ahuja i in. 2022](https://arxiv.org/abs/2209.11924), [Causal Curiosity](https://arxiv.org/abs/2010.03110)).

### DELETE: usunięcie zbędnej osi
Odwrotność CREATE: porównanie modelu z osią i bez niej. Dla modeli różniących się tylko rozkładem początkowym różnicę da się policzyć bez ponownej nauki ([Friston i in. 2018](https://arxiv.org/abs/1805.07092)).

### MERGE: połączenie osi
Jeśli dwie zmienne zawsze zmieniają się razem, macierz E[ccᵀ] ma wartość własną bliską zera. Po obrocie do osi głównych wystarczy usunąć tę jedną. **MERGE = obrót + DELETE.** Uwaga: właściwości powiązane tylko chwilowo zostaną sklejone, a po zerwaniu związku trzeba będzie znów dzielić. Sprawdza to scenariusz 6 w E21.

### COMPOSE: złożenie zależności
Na przykład wpływ tarcia zależy od nachylenia: nowy składnik c_i·c_j·V·φ(x). Tu gradient względem V w zerze **nie** jest zerem (Σ_t c_i c_j φ⊗r_t), więc gotowego kandydata łatwo ocenić. Możliwych złożeń jest jednak nieskończenie wiele i cel nie mówi, które sprawdzać. Znane podejścia przeszukują gramatykę ([Grosse i in. 2012](https://arxiv.org/abs/1210.4856)) albo budują bibliotekę pojęć ([DreamCoder 2020](https://arxiv.org/abs/2006.08381)).

## 3. Wspólna reguła decyzji
Każdy kandydat M′ przewiduje **równolegle** z obecnym modelem M, zanim zobaczy wynik. Po każdym pchnięciu:

- D_t = (błąd M − błąd M′), przycięte do ±1,
- δ = koszt utrzymania zmiany: **dodatni**, gdy model rośnie, **ujemny**, gdy maleje (usuwana oś może być minimalnie użyteczna),
- kapitał: K_t = K_{t−1}·(1 + λ_t(D_t − δ)), a stawka λ_t zależy tylko od przeszłości,
- zmiana zostaje, gdy K_t ≥ 1/α_j, gdzie suma α_j po kolejnych kandydatach nie przekracza α.

**Gwarancja.** Jeśli średni zysk przy znanej przeszłości nigdy nie przekracza δ, kapitał jest nadmartyngałem. Wtedy z nierówności Ville'a szansa, że **kiedykolwiek** osiągnie 1/α, nie przekracza α ([Waudby-Smith i Ramdas 2020](https://arxiv.org/abs/2010.09686)). Nie trzeba zakładać rozkładu szumu ani ustalać z góry długości obserwacji.

**Czego gwarancja nie obejmuje:**
- Osi, która pomaga przez chwilę, a średnio nie. Hipoteza mówi o każdym pchnięciu, nie o średniej.
- Nieprzyciętego błędu. Test dotyczy błędu przyciętego.
- Znaczenia osi. Potwierdzony jest zysk w przewidywaniu, a nie „prawdziwa właściwość świata”.
- Wykrywalności. Gwarancja ogranicza fałszywe osie i nic nie mówi o tym, ile prawdziwych robot przeoczy.

## 4. Co wynika z jednej zasady
| operacja | skąd kandydat | rząd warunku | czy kierunek wynika z celu | ocena wspólną regułą |
|---|---|---|---|---|
| DEFORM | gradient | pierwszy | tak | zbędna (ciągła nauka) |
| CREATE | wektor własny kowariancji między pchnięciami | drugi | tak | tak, δ > 0 |
| SPLIT | jak CREATE, potem obrót | drugi | **tylko wymiar, nie obrót** | tak dla wymiaru |
| MERGE | zerowa wartość własna E[ccᵀ] | – | tak | tak, δ < 0 |
| DELETE | oś o najmniejszym wkładzie | – | tak | tak, δ < 0 |
| COMPOSE | brak ogólnego źródła | pierwszy dla danego kandydata | **nie** | tak, δ > 0 |

**Warunek stabilności:** próg tworzenia musi być wyższy od progu usuwania (δ_CREATE > −δ_DELETE). Inaczej oś na granicy opłacalności byłaby na przemian dodawana i usuwana.

## 5. Najbliższe istniejące prace
| obszar | praca | co już robi | czego nie robi |
|---|---|---|---|
| model ukrytych parametrów | [HiP-MDP 2013](https://arxiv.org/abs/1308.3513) | ten sam rodzaj modelu, liczba osi z danych | zna chwile zmiany świata, uczy się na gotowym zbiorze |
| automatyczna liczba wymiarów | [Bishop, Bayesian PCA](https://papers.nips.cc/paper/1549-bayesian-pca) | zbędne wymiary same się wyłączają | zaczyna od dużego modelu |
| nieparametryczne mieszaniny | [Xu i in. 2020](https://arxiv.org/abs/2006.11441), [MOLe](https://arxiv.org/abs/1812.07671) | tworzą, a Xu także łączy i usuwa całe modele | dodają przypadki, nie osie |
| wykrywanie zmian w uczeniu ze wzmocnieniem | [Alegre i in. 2021](https://arxiv.org/abs/2105.09452) | nowy model po wykryciu zmiany, ograniczone fałszywe alarmy | nie dodaje osi |
| sieci konstruktywne | [Cascade-Correlation 1989](https://proceedings.neurips.cc/paper/1989/hash/69adc1e107f7f7d035d7baf04342e1ca-Abstract.html), [Growing Neural Gas 1994](https://papers.nips.cc/paper/1994/hash/d56b9fc4b0f1be8871f5e1c40c0067e7-Abstract.html) | nowe jednostki dokładane stopniowo | brak testu na przyszłych danych |
| plastyczność strukturalna | [Kappel i in. 2015](https://arxiv.org/abs/1504.05143) | zmiana połączeń jako próbkowanie z rozkładu | nie dotyczy ukrytych zmiennych świata |
| aktywne wnioskowanie | [Friston i in. 2023](https://arxiv.org/abs/2311.10300) | rozbudowa modelu w miarę napływu danych | w streszczeniu nie podaje kontroli fałszywych dodań |
| operacje zmieniające wymiar | [Green 1995](https://academic.oup.com/biomet/article-abstract/82/4/711/252058), [Jain i Neal](https://www.cs.utoronto.ca/~radford/mixsplit.abstract.html), [Hughes i Sudderth 2013](https://proceedings.neurips.cc/paper/2013/hash/d490d7b4576290fa60eb31b5fc917ad1-Abstract.html) | jeden rozkład ocenia dodawanie, dzielenie i łączenie | ruchy zaprojektowane ręcznie |
| **test K wobec K+1 stanów** | [Nicosia 2026](https://www.biorxiv.org/content/10.64898/2026.07.07.737005v1) | zakłady sprawdzają, czy brakuje stanu ukrytego | tylko diagnoza; stany nieciągłe; niczego nie dodaje |
| **zgłoś kandydata, oceń na przyszłości** | [Qu i in. 2026](https://arxiv.org/abs/2609.27051), [SGM 2025](https://arxiv.org/abs/2510.10232) | ta sama zasada przyjmowania zmian | nie dotyczy ukrytych zmiennych ani robotów |

## 6. Ocena oryginalności
| element | ocena | pewność |
|---|---|---|
| bramka z zakładami dla zmian w systemie | **znana** | wysoka |
| test „czy brakuje kolejnego stanu ukrytego” | **znany** dla stanów nieciągłych | wysoka |
| dodawanie *ciągłej* ukrytej zmiennej do modelu ruchu robota przez taką bramkę | **nie znaleźliśmy** | średnia |
| zestawienie sześciu operacji z rozdziałem „kto proponuje, kto ocenia, co gwarantuje” | **nie znaleźliśmy w całości**; części są znane | średnia |
| ochrona przed pomyleniem szumu skorelowanego z właściwością świata | **częściowo znana** (wybielanie w czasie) | średnia |

Uczciwe sformułowanie: *według naszej wiedzy pierwsze użycie bramki z zakładami do przyjmowania nowej ciągłej zmiennej ukrytej w nauczonym modelu ruchu robota*. To połączenie znanych części. O jego wartości decyduje wynik E21, nie teoria.

## 7. Co mogłoby obalić to ujęcie
1. **CREATE przegrywa z dobrze dobraną stałą liczbą osi** przy podobnym koszcie. Wtedy ujęcie jest ładne, ale niepotrzebne.
2. **Robot nie wykrywa prawdziwych osi przy 1000 doświadczeń**, bo dowody z przyszłości zbierają się zbyt wolno.
3. **Zbędne osie powstają częściej niż w 5% światów bez ukrytych zmian.** Oznaczałoby to błąd w założeniach albo w kodzie.

## 8. Co pokazał E21 (dopisane po wynikach)
| punkt z rozdziału 7 | co się stało |
|---|---|
| 1. CREATE przegrywa ze stałą liczbą osi | **Przy 1000 pchnięć remis** (−0,2% [−1,4; +1,0]), przy 3–4 razy większym koszcie obliczeń. Ujęcie jest spójne, ale w tych warunkach nie było potrzebne. |
| 2. Zbyt wolne zbieranie dowodów | **Tak, to główna słabość.** Informacja jest gotowa po ok. 150 pchnięciach, dowody dopiero po kolejnych 310–370. Nowego czynnika w połowie życia robot nie wykrywa. |
| 3. Zbędne osie częściej niż w 5% światów | **Nie.** 0 z 48 żyć. |

Potwierdziły się też dwa wnioski z rachunku: szum skorelowany zawsze tworzy oś (24 z 24 żyć), a samo przewidywanie nie rozdziela właściwości (po 4000 pchnięć przestrzeń zawiera nachylenie i napęd prawie w całości, ale tylko około połowa osi jest czysta). Pełny raport: `to_human/RAPORT_E21.md`.

## Źródła
Strony prac z tabel 5 i 6 oraz większość cytowań z rozdziału 2 otwarto i sprawdzono 16.12.2026, zwykle na poziomie streszczenia. Nie udało się otworzyć strony SMEM (Ueda i in. 2000) ani oryginałów Ville'a (1939) i Dawida (1984), dlatego ich nie cytuję jako przeczytanych.
