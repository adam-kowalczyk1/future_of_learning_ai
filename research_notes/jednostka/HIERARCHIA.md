# Czy z jednostek-relacji może powstać rozwijająca się hierarchia?

Data: 22.12.2026, etap 3 eksperymentu E31. Teoria i literatura, bez treningu sieci. Kontynuacja [JEDNOSTKA.md](JEDNOSTKA.md).

Oznaczenia: **[M]** własne wyprowadzenie, sprawdzone liczbowo w [sprawdzenie_hierarchii.py](sprawdzenie_hierarchii.py) (H1–H9), **[W]** publikacja, **[H]** hipoteza do sprawdzenia.
Literatura: *(tekst)* = czytane fragmenty pełnego tekstu, *(streszczenie)* = tylko streszczenie, *(omówienie)* = tylko opis w innym źródle.

## 0. Odpowiedź w skrócie

1. **Tak, jednostka może brać na wejście inne jednostki.** Nowe zależności daje jednak tylko w trzech przypadkach: gdy mnoży sygnały, gdy między poziomami jest własny czujnik, albo gdy ta sama jednostka służy wielu sytuacjom. Sama głębokość nic nie dodaje.
2. **Zysk z hierarchii to przede wszystkim tańsza pamięć.** Zmianę kamery i zmianę napędów można pamiętać osobno i składać, zamiast pamiętać każdą parę.
3. **Przypominanie jest z natury tańsze niż uczenie.** Wybór spośród M wspomnień kosztuje ok. ln M ruchów, a nauka W wag co najmniej W/2 ruchów (przy dwóch liczbach na ruch).
4. **Układ, w którym każda jednostka uczy się tylko lokalnie, może się rozpaść, nawet gdy każda z osobna jest stabilna.** Potrzebna jest wspólna suma.
5. **Powstawanie, zanikanie i łączenie da się opisać jedną regułą kosztu.** Nie ma jednak dowodu, że taki proces sam dojdzie do dobrej struktury, a część prac wskazuje, że nie dochodzi.
6. **„Elementarne reprezentacje ruchu” nie są własnością samego robota.** Zależą od tego, co robot obserwuje.

## 1. Kiedy hierarchia w ogóle coś daje [M]

Jednostka pierwszego poziomu: `m = w·x`. Drugiego poziomu: `u = v·m = (v·w)·x`. Iloczyn dwóch wag to nadal jedna waga, więc stos zwykłych jednostek nie potrafi niczego, czego nie potrafi jeden poziom. Przy zależności y = x₁·x₂ pięć dodatkowych jednostek liniowych zostawia 98% niewyjaśnionej zmienności, a jedna jednostka mnożąca 0% (H9).

| Kiedy hierarchia pomaga | Dlaczego | Przykład w robocie |
|---|---|---|
| **Mnożenie** (jedna jednostka zmienia wagę drugiej) | wpływ zależy od stanu | ten sam napęd przesuwa punkt inaczej w innej pozie |
| **Czujnik pośredni** | rozstrzyga, który poziom się zmienił | enkoder między komendą a obrazem |
| **Współdzielenie** | K zmian kamery i N zmian napędów to K + N wspomnień zamiast K·N | kamera z jednego okresu i napędy z innego (H6: błąd 0 wobec 0,25 dla najlepszej całej listy) |

## 2. Stabilność [M]

**Twierdzenie.** Niech L poziomów uczy się naraz z jednego błędu ε, a s_l to ślad jednostki l (jak bardzo jej waga zmienia wynik). Poprawka Δw_l = μ·ε·s_l / N zmienia błąd w pierwszym przybliżeniu o czynnik 1 − μ·Σs² / N.

- Jeśli każda jednostka dzieli tylko przez własne s_l², łączny krok wynosi μ·L. Dla μ·L > 2 układ może się rozbiec, choć każda jednostka osobno jest stabilna.
- Jeśli wszystkie dzielą przez **wspólną sumę** Σs² + r, łączny krok jest zawsze mniejszy od μ, niezależnie od liczby jednostek i poziomów.

Sprawdzenie (H1), krok 0,9: przy osobnym dzieleniu 1–2 poziomy zbiegają, 3 poziomy dają błąd 77, a 5 i 8 rozbiega. Przy wspólnej sumie wszystkie zbiegają.

**Granica twierdzenia:** to przybliżenie pierwszego rzędu, dla uczenia, nie dla całej pętli robot + uczenie + zmienny świat. W pełnej pętli gwarancji nie mam.

Literatura ostrzega mocniej:
- [Ioannou 1986](https://doi.org/10.1109/tac.1986.1104282) *(streszczenie)*: zdecentralizowane sterowanie adaptacyjne może stracić stabilność przy dowolnie słabych połączeniach.
- [Rohrs i in.](https://ntrs.nasa.gov/citations/19830005594) *(streszczenie)*: nieuwzględniona szybka dynamika albo stałe zakłócenie może rozbić klasyczny regulator adaptacyjny.
- [Anderson 1985](https://doi.org/10.1016/0005-1098(85)90058-5) *(streszczenie)*: bez różnorodnych ruchów pojawiają się nagłe wybuchy oscylacji.
- Za pomysłem: [twierdzenie o małym wzmocnieniu dla sieci](https://arxiv.org/abs/math/0506434) *(streszczenie)*. Sieć stabilnych układów jest stabilna, gdy promień spektralny macierzy wzmocnień jest mniejszy od 1. To gotowy test projektowy.

**Niepewność w hierarchii.** Jednostka trzymająca tylko własną niepewność nie wie, że jej wejścia są skorelowane, a wyjścia innych jednostek zwykle są. Przy korelacji 0,95 jej błąd jest **ok. 45 razy** większy, niż sama deklaruje (kwadrat błędu do deklarowanej wariancji, H7). Pełna wspólna niepewność trzyma ok. 1. Wniosek: niepewność trzeba prowadzić wspólnie w małych grupach jednostek, które działają razem.

## 3. Przypisywanie przyczyn

- **Z końca łańcucha widać tylko iloczyn.** Gdy naprawdę zmienia się tylko poziom 2 (z 1,0 na 1,6), układ bez czujnika pośredniego dzieli winę po połowie: 1,27 i 1,27. Z czujnikiem: 0,99 i 1,59 (H2) [M]. Błędnie podzielonej zmiany nie da się potem złożyć z innym wspomnieniem.
- **Własne działanie w celu nie bada wszystkiego.** Ruchy do celu w obrazie leżą w 2 z 6 kierunków (H3) [M]. Pozostałe cztery są nieznane i robot o tym nie wie, dopóki poza się nie zmieni.
- **Ile eksperymentów potrzeba:** ok. log₂N + 1, jeśli wolno ruszać wieloma zmiennymi naraz, i N − 1 przy ruszaniu po jednej ([Eberhardt i in. 2005](https://arxiv.org/abs/1207.1389) *(streszczenie)*). Założenia: brak ukrytych zmiennych i pętli zwrotnych, a robot w pętli drugie założenie łamie.
- **Ukrytej przyczyny nie da się rozpoznać bez działania na nią:** [Squires i in.](https://arxiv.org/abs/2211.16467) *(streszczenie)*, po jednej interwencji na zmienną ukrytą. Bez założeń z góry rozdzielenie czynników jest niemożliwe ([Locatello i in. 2019](https://arxiv.org/abs/1811.12359) *(streszczenie)*).
- **Więcej wejść może zaszkodzić:** [de Haan i in. 2019](https://arxiv.org/abs/1905.11979) *(streszczenie)*.

## 4. Eksplozja liczby relacji

- Z d sygnałów powstaje ok. dᵏ iloczynów k-tego rzędu. Dla 20 sygnałów i trójek to ponad tysiąc kandydatów.
- **Danych może wystarczyć, obliczeń nie.** Znalezienie s prawdziwych relacji wśród p kandydatów wymaga rzędu s·log(p − s) prób ([Wainwright](https://arxiv.org/abs/math/0702301) *(tekst)*), ale dla niezależnych wejść. Skorelowane wejścia psują gwarancję.
- **Każdy dodatkowy kandydat zwiększa szansę fałszywego trafienia.** Przy stałym progu 3 fałszywe przywołania rosną od 0,7% dla jednego wspomnienia do 77% dla 200. Próg podniesiony o ln M trzyma je poniżej 1% (H5) [M]. Tej reguły używają jednostki w E31.
- Wyuczona wiedza potrafi kosztować więcej, niż daje: [Minton 1990](https://doi.org/10.1016/0004-3702(90)90059-9) *(omówienie)*. Uczenie optymalnej struktury sieci przyczynowych jest NP-trudne ([Chickering i in. 2004](https://jmlr.org/papers/v5/chickering04a.html) *(streszczenie)*).
- W mechanizmie schematów Dreschera wyniki złożone trzeba było ograniczyć właśnie z powodu eksplozji ([Ramstad 1993](https://ftp.mirrorservice.org/sites/www.bitsavers.org/pdf/mit/lcs/tr/MIT-LCS-TR-0563.pdf) *(tekst)*).

## 5. Zapominanie i pamięć

- **Jedna lista:** poprawka po ruchu x zmienia przewidywanie dla x′ proporcjonalnie do ich podobieństwa. Szybkie dostosowanie i trwała pamięć wykluczają się: to ta sama liczba (tempo zapominania) o dwóch przeciwnych skutkach.
- **Wiele list:** zapis się nie nadpisuje, ale pojawia się nowy błąd, zły wybór.
- **Koszt wyboru:** ok. ln M / D ruchów, gdzie D to różnica przewidywań w jednostkach szumu. Zmierzone (H4): 2,4 ruchu dla 10 wspomnień, 3,9 dla 100, 5,5 dla 1000. Nauka 24 wag wymaga co najmniej 12 ruchów [M].
- **Dowód przeciw nadinterpretacji:** w modelu COIN ([Heald i in. 2021](https://www.biorxiv.org/content/10.1101/2020.11.23.394320v1.full) *(tekst)*) szybszy powrót do znanej sytuacji to przywołanie starej pamięci, a nie szybsze uczenie. Dlatego E31 mierzy przypominanie, składanie i uczenie nowych światów **osobno**.

## 6. Czy jednostki mogą same powstawać, zanikać i łączyć się

Jedna reguła kosztu wystarcza do opisania wszystkich czterech zdarzeń [H]. Zysk to skrócenie opisu własnych obserwacji, w tych samych jednostkach co próg przywołania:

| Zdarzenie | Warunek | Zagrożenie |
|---|---|---|
| **Powstanie** | nowa relacja zmniejsza błąd na *kolejnych* ruchach bardziej niż ½·ln n + ln(liczba kandydatów) | kandydat dobrany do szumu |
| **Zanik** | przewidywania bez niej nie są gorsze o więcej niż jej koszt | usunięcie jednostki potrzebnej innym, a nie sobie |
| **Łączenie** | dwie jednostki zawsze działają razem albo mają wagi równe w granicach niepewności | utrata różnicy, która pojawi się później |
| **Awans na wejście** | jej *wyjście* pomaga innej jednostce, a robot umie ją poruszyć niezależnie | zależność pozorna |

Za:
- [Cascade-Correlation](https://papers.nips.cc/paper/1989/hash/69adc1e107f7f7d035d7baf04342e1ca-Abstract.html) *(streszczenie)*: jednostki dodawane po jednej, a ich wejścia zamrażane.
- [Dohare i in., Nature 2024](https://arxiv.org/abs/2306.13812) *(streszczenie)*: stała wymiana małej części nieużytecznych jednostek zapobiega utracie zdolności uczenia się.
- [GVF Networks](https://arxiv.org/abs/1807.06763) *(tekst)*: prosta pętla „twórz i usuwaj” bije zestaw losowy.

Przeciw: w tej samej pracy autorzy przyznają, że usuwanie nie widzi użyteczności złożonej, a najprostsza reguła uczenia przewidywań z przewidywań rozbiega się już na 6 stanach. Moduły uczone razem słabo się specjalizują ([Mittal i in. 2022](https://arxiv.org/abs/2206.02713) *(tekst)*). Solidnej pracy o *łączeniu* takich jednostek nie znalazłem.

## 7. Elementarne ruchy

Najprostsza definicja [M]: elementarny ruch to kierunek własnej aktywności, który coś zmienia w obserwacji, czyli główny kierunek macierzy wpływu. Przy punkcie w obrazie są zawsze **dokładnie dwa**, niezależnie od liczby napędów. Dla innej obserwacji są inne: między dwoma losowymi zestawami kąty wynoszą np. 37° i 87° (H8).

- Można je odkryć samemu, bez anatomii. Nie są jednak uniwersalnym alfabetem ruchu.
- Podobny zarzut dotyczy synergii mięśniowych: mogą wynikać z mechaniki i zadania, a nie z budowy sterownika ([Kutch i Valero-Cuevas 2012](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3342930/) *(streszczenie)*).
- Zachowania mogą powstawać bez celu ([DEP](https://arxiv.org/abs/1505.00835) *(tekst)*), ale DEP ich sam nie zapamiętuje.

**Wniosek:** trwałej wartości szukałbym nie w samych ruchach, lecz w relacjach, które pozostają prawdziwe po zmianie obserwacji i ciała.

## 8. Najmocniejsze argumenty przeciw całemu pomysłowi

1. Lokalnie poprawne jednostki nie gwarantują stabilnej całości.
2. Znaczenie jednostki wyższego poziomu jest nieokreślone, jeśli robot nie umie jej poruszyć niezależnie od innych.
3. Trafne nie znaczy użyteczne, a koszt wyszukiwania rośnie z każdą nową jednostką.
4. Hierarchia i specjalizacja nie pojawiają się niezawodnie. Czasem cały zysk bierze się z lepszej eksploracji ([Nachum i in. 2019](https://arxiv.org/abs/1909.10618) *(streszczenie)*).
5. Zysk z pamięci to zwykle przypominanie, a nie uczenie się szybciej.

## 9. Najbliższe istniejące systemy

| System | Co wspólne | Czego brakuje |
|---|---|---|
| [QLAP, Mugan i Kuipers 2012](https://web.eecs.umich.edu/~kuipers/papers/Mugan-tamd-12.pdf) *(tekst)* | małe modele zależności zamieniane w działania i używane wyżej, usuwanie zbędnych, ciekawość | zdarzenia dyskretne, ruchy podstawowe podane z góry, brak pamięci zmienionego ciała |
| Schematy Dreschera *(tekst reimplementacji)* | jednostki tworzą nowe jednostki i nowe pojęcia | mały świat dyskretny |
| [Uczenie schematu ciała, Sturm i in. 2008](https://cvai.cit.tum.de/_media/spezial/bib/sturm08icra.pdf) *(tekst)* | lokalne modele z własnych ruchów i jednej kamery, wybór po błędzie | struktura to drzewo przegubów, a nie otwarta hierarchia |
| GVFN, plan Alberta/OaK *(tekst)* | przewidywania zbudowane z przewidywań, wymiana słabych | małe zadania; OaK to plan, nie wynik |
| COIN, [MOSAIC](https://www.inf.ed.ac.uk/teaching/courses/mlsc/HW2papers/HarWolKaw.pdf) *(tekst, streszczenie)* | wiele modeli wybieranych po błędzie | pamięć modeli, bez relacji między relacjami |

**Ocena nowości:** każdy element już istnieje. Nie znalazłem systemu łączącego wszystkie z pokazaną stabilnością, ale szukałem krótko, więc to nie jest dowód, że go nie ma.

## 10. Zasady projektowe, które z tego wynikają

1. Wspólna suma na każdy błąd. Wspólna niepewność w małych grupach.
2. Niższy poziom wolniejszy albo zamrożony, zanim powstanie wyższy.
3. Osobny czujnik na każdy poziom, gdzie tylko się da.
4. Pamięć osobno dla każdego poziomu, próg przywołania rosnący o ln M.
5. Nowa jednostka tylko po poprawie na ruchach, których nie widziała.
6. Zawsze punkt odniesienia: płaski układ z taką samą liczbą ruchów.
