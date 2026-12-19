# Neuron dla rozwoju robota — iteracja 1

Data: 2026-12-19. Tor teoretyczny: bez symulacji, bez treningów, bez uruchamiania kodu. Eksperymenty z części 6 wykonuje zespół.

Pytanie: **gdybyśmy dziś od zera projektowali sztuczny neuron do autonomicznego rozwoju robota, jak powinien działać i dlaczego?**

Oznaczenia w tekście:
- **[W] wiedza**: opublikowane wyniki albo nasze zmierzone dane z plików;
- **[M] wyprowadzenie**: własna matematyka, sprawdzona na papierze, ale bez testu liczbowego;
- **[H] hipoteza**: własna, falsyfikowalna, z protokołem w części 6;
- **[S] spekulacja**: kierunek bez sposobu sprawdzenia na teraz.

---

## 0. Odpowiedź w skrócie

Neuron dla robota powinien być **jednostką przekształcenia**, a nie detektorem cechy.

- Jego stan to **faza**: punkt na okręgu, czyli liczba zespolona o module ~1.
- Własne polecenia robota **obracają** tę fazę.
- Jednostka uczy się lokalnie **generatora**: które kanały sterowania obracają jej fazę i z jaką szybkością.
- Z generatora przewiduje swoje następne wejście.
- Na zewnątrz wysyła dwie rzeczy: przekonanie (fazę) i rzadki sygnał błędu ważony własną, skalibrowaną niepewnością.
- Jednostka, która wie, **kto obraca jej generator**, wie też, gdzie stoi w łańcuchu ciała.

Dlaczego tak:
1. Dane z E27: dobra struktura dała błąd przewidywania nowych ruchów 4,9 mm wobec 72 mm sieci MLP.
2. Ciało z przegubami obrotowymi to **grupa przekształceń**. W grupie lokalny generator wyznacza ruchy globalne przez odwzorowanie wykładnicze. Dlatego coś, czego nauczono się z małych ruchów, przenosi się na duże.
3. Mózgi zwierząt liczą na fazorach tam, gdzie chodzi o kierunek i ruch własny: kompas muszki, komórki siatki, kwadraturowe pary w V1.
4. Ta sama jednostka obejmuje też napęd. Opóźnienie i wzmocnienie to faza i amplituda odpowiedzi na drganie, a tego E27.2 nie odrobiło.

Najważniejsza nowa rzecz w tej iteracji to **lokalna reguła ustalania kolejności przegubów z nawiasu Liego** (część 3.3). Kolejność wychodzi z O(n²) porównań parami, z małych ruchów, bez przeszukiwania 120 permutacji jak w M5 z E27. Nie znalazłem tego w literaturze, ale robotyka zna wszystkie składniki, więc mogło już być zrobione.

---

## 1. Wymagania, z których wynika projekt

Wymagania wywodzę z sytuacji robota, nie z istniejących sieci.

| Wymaganie | Skąd | Konsekwencja dla neuronu |
|---|---|---|
| W1. Dane są nieliczne, sekwencyjne i zbierane przez działanie | robot ma setki, nie miliony ruchów | uczenie lokalne, online, możliwe w jednym kroku |
| W2. Świat ciała ma symetrię grupową (obroty przegubów, ruch sztywny) | fizyka | stan jako element grupy (faza), składanie przez mnożenie |
| W3. Trzeba oddzielić skutki własnych ruchów od świata | reaferencja | każda jednostka porównuje przewidywanie z kopii polecenia z obserwacją |
| W4. Ciało się zmienia (zużycie, uszkodzenie, narzędzie) | E27.2 | skalibrowany sygnał zaskoczenia i szybka plastyczność z zachowaniem starej wersji |
| W5. Między jednostkami a skutkiem jest fizyczna pętla, nieróżniczkowalna | robot | brak propagacji wstecznej przez świat; przypisanie zasługi lokalne albo przez perturbację |
| W6. Napędy mają dynamikę (opóźnienie, wzmocnienie, masa) | E27.2: nie odrobione | jednostka musi mieć stan czasowy, nie tylko odwzorowanie statyczne |
| W7. Utrata jednostek nie może wyłączać zachowania | odporność | kod populacyjny, nadmiarowość |

Wnioski z naszych danych [W, pliki E27]:
- **Struktura ponad wszystko.** Model łańcucha przewiduje nowe ruchy z błędem 4,9 mm (M5, T3, N = 1000), MLP z błędem 72,3 mm.
- **Przy dobrej strukturze wybór eksperymentów prawie nie ma znaczenia.** W E27.3 różnice reguł A–G dla modelu łańcucha były rzędu ułamków milimetra (poza dwoma odstającymi robotami w regule A), a dla MLP wynosiły dziesiątki milimetrów.
- **Samo działanie jest najlepszym eksperymentem.** R4 ODRZUCONE: osobne eksperymenty pod zamiar dały 0,67 celu mniej niż działanie z douczaniem.
- **Detektor zmiany bez kalibracji jest bezużyteczny**: 11 z 12 fałszywych alarmów.
- **Zastrzeżenie:** E27 dawało dokładne położenie czubka (S0). Wszystko to jest górną granicą.

Wniosek projektowy: wysiłek wkładać w **reprezentację zgodną z symetrią ciała**, a nie w osobny moduł ciekawości.

---

## 2. Co już wiadomo w nauce (wybór)

### 2.1 Neurony biologiczne jako coś więcej niż suma ważona [W]
- **Przedziały.** Neuron piramidowy warstwy 5 ma dwa wejścia: podstawne (dane z dołu) i apikalne (kontekst, sprzężenie z góry). Ich zbieżność w czasie wywołuje salwę (Larkum 1999). Salwy i pojedyncze impulsy mogą nieść dwa różne sygnały naraz (Naud i Sprekeler 2018). Uczenie sieci przez salwy opisali Payeur i in. 2021.
- **Dendryty liczą.** Jeden neuron korowy wymaga do odtworzenia sieci 5–8-warstwowej (Beniaguev i in. 2021). Iloczyny na dendrytach opisali Mel oraz Koch i Poggio.
- **Neuron jako sterownik.** Moore, Genkin, Chklovskii i in. 2024 (PNAS) traktują neuron jako sterownik sprzężenia zwrotnego, który uczy się dynamiki otoczenia z danych. Model ten odtwarza asymetrię STDP. Najbliższa nam praca o „pojedynczej jednostce”.
- **Plastyczność:**
  - trójczynnikowa: ślad kwalifikowalności plus neuromodulator;
  - BTSP: jednorazowe utworzenie pola miejsca po plateau dendrytycznym, w skali sekund (Bittner 2017);
  - kaskada konsolidacji na wielu skalach czasu (Benna i Fusi 2016);
  - skalowanie homeostatyczne (Turrigiano).

### 2.2 Fazy i grupy w mózgu [W]
- **Kompas muszki.** Muszka owocowa ma atraktor pierścieniowy kierunku głowy (Seelig i Jayaraman 2015). W centralnym kompleksie dodaje wektory zapisane jako sinusoidalne profile populacji, czyli fazory (Lyu, Abbott, Maimon 2022; Lu i in. 2022). Obwód planowania ruchu muszki opisano jako szukanie operatora grupy Liego (NeurIPS 2024).
- **Komórki siatki.** Model oscylatorów sterowanych prędkością (Burgess 2007): faza całkuje prędkość własną. Teoria grupowa komórek siatki: Gao, Wu i in. 2021. Moduły w wielu skalach tworzą kod korygujący błędy (Fiete 2008). Do tego precesja fazowa w hipokampie.
- **V1 i ruch.** Pary kwadraturowe (proste komórki w V1) to fazory. Mały ruch obrazu przesuwa ich fazę (Fleet i Jepson 1990; powiększanie ruchu Wadhwa 2013).
- **Kora ruchowa i ciemieniowa.** Neurony kory ruchowej są strojone kosinusowo do kierunku (Georgopoulos). Pola wzmocnienia w korze ciemieniowej to iloczyny funkcji kilku zmiennych, z których liniowy odczyt daje przekształcenia współrzędnych (Pouget i Sejnowski 1997).

### 2.3 Przewidywanie, reaferencja, sterowanie [W]
- **Reaferencja.** Odejmowanie przewidywanego skutku własnego ruchu (von Holst i Mittelstaedt 1950).
- **Kodowanie przewidujące.** Rao i Ballard 1999. Siatkówka koduje informację o przyszłości blisko granicy optymalnej (Palmer, Marre, Berry, Bialek 2015).
- **„Przewidywania zamiast poleceń”.** Adams, Shipp, Friston 2013. Polecenie ruchowe jest przewidywaniem propriocepcji, a odruch zamyka pętlę. To samo mówi hipoteza punktu równowagi Feldmana. Nasze serwa pozycyjne działają dokładnie tak.
- **Pary modeli.** MOSAIC: pary model prosty i odwrotny z odpowiedzialnością liczoną z błędu przewidywania (Wolpert i Kawato 1998).
- **Móżdżek** jako filtr adaptacyjny uczony regułą LMS (Dean, Porrill).
- **Sieci zrównoważone.** Kodują dowolny liniowy układ dynamiczny i znoszą utratę neuronów (Boerlin, Machens, Denève 2013).
- **Gaworzenie celowe** (goal babbling, Rolf, Steil, Gienger 2010). Uczenie modelu odwrotnego przez próby sięgania jest znacznie wydajniejsze od losowych ruchów. Zgadza się to z naszym R4.

### 2.4 Reprezentacje grupowe z działania [W]
- **Teoria:** reprezentacje rozplątane zdefiniowane przez grupy symetrii (Higgins 2018). Wymagają interakcji ze środowiskiem (Caselles-Dupré 2019).
- **Uczenie grupy z akcji:**
  - Quessard i in. 2020;
  - autokoder homomorfizmu, czyli reprezentacja ρ(a) taka, że z' = ρ(a) z (Keurti i in. 2023);
  - nieprzywiedlne reprezentacje grup przemiennych (Cohen i Welling 2014);
  - operatory grup Liego bez nadzoru (Sohl-Dickstein, Wang, Olshausen 2010).
- **Kodowanie przez potęgowanie fazorów:** fractional power encoding i spatial semantic pointers w architekturach symbolicznych wektorowych (Frady, Kleyko, Sommer 2021; Komer i Eliasmith).
- **Wymiar przestrzeni z praw sensomotorycznych.** Philipona, O'Regan, Nadal 2003; Laflaquière 2015.

### 2.5 Nowsze modele „bogatszego neuronu” [W]
- **Ciągłe sieci o stałych czasowych zależnych od wejścia:** Liquid Time-Constant Networks (Hasani 2021).
- **Neuron z pamięcią:** Expressive Leaky Memory neuron (Spieler 2023).
- **Synchronizacja jako reprezentacja:** Continuous Thought Machine (2025) daje każdemu neuronowi prywatny model jego historii.

### 2.6 Odkrywanie struktury kinematycznej [W]
- **Kalibracja i wybór struktury:** Hollerbach i Wampler 1996; Sturm 2009/2011 (wymaga znaczników na częściach).
- **Struktura z obrazu przez rzędy macierzy:**
  - rozkład macierzy trajektorii punktów (Yan i Pollefeys 2008);
  - rzędy macierzy póz w czasie (Nikovski 2025);
  - arXiv 1903.04410.
- **Wizualne modele siebie:** Chen, Kwiatkowski, Vondrick, Lipson 2022; AutoURDF; modele na gaussowskim splattingu (2025).
- **Właściwość algebraiczna:** kinematyka prosta jest wielomianem w cos q i sin q przegubów (standard, wykorzystywany np. w rozwiązywaniu kinematyki odwrotnej przez rugowniki).

---

## 3. Matematyka

### 3.1 Kinematyka jako wieloliniowa funkcja fazorów [M]

Przegub obrotowy o osi k (wektor jednostkowy, macierz iloczynu wektorowego K) obraca o kąt q zgodnie ze wzorem Rodriguesa:

  R(q) = I + sin q · K + (1 − cos q) · K².

Każdy element R(q), a więc i macierzy jednorodnej 4×4, jest **liniowy w φ(q) = (1, cos q, sin q)**. Położenie czubka łańcucha szeregowego to iloczyn takich macierzy przeplecionych stałymi. Dlatego:

  p(q) = W · [φ(q₁) ⊗ φ(q₂) ⊗ … ⊗ φ(qₙ)], W ∈ ℝ^{3 × 3ⁿ}.

Funkcja jest **dokładnie wieloliniowa**: stopnia co najwyżej 1 w każdej parze (cos qₖ, sin qₖ).

**Niezmienniczości.** Robot widzi odczyt kanału u, a nie kąt q: qₖ = sₖ·u_{π(k)} + oₖ, gdzie π to permutacja kanałów, sₖ = ±1 znak, oₖ przesunięcie. Ponieważ cos(s·u + o) i sin(s·u + o) są liniowe w (cos u, sin u), zachodzi φ(qₖ) = Aₖ·φ(u_{π(k)}) z odwracalną macierzą Aₖ 3×3. Zatem p = W' · ⊗ⱼ φ(uⱼ).

Wniosek: ta sama klasa modeli, **bez znajomości kolejności, znaków i przesunięć**. Kanał bez wpływu na czubek (szczęka) dostaje w W' wagi zero.

**Struktura pociągu tensorowego.** Iloczyn macierzy 4×4, z których każda zależy od jednego przegubu, to tensor train o wymiarze wiązania ≤ 4. Wynika z tego, że rozwinięcie W' według podziału {wyjście, przeguby 1..k} | {k+1..n} ma rząd ≤ 4, a podziały niezgodne z łańcuchem rzędy wyższe (do 9 i 27 przy n = 5). Kolejność i kierunek łańcucha są w zasadzie zapisane w rzędach. Wyjście (x, y, z) „wisi” po stronie podstawy.

**Haczyk (najważniejszy w tej części).** W E27 gaworzenie odbywało się w pudełku ±0,5 rad. Na takim przedziale cos u ≈ 1 − u²/2 jest prawie współliniowy z 1, a składnik „krzywizny” każdego przegubu ma odchylenie standardowe ok. 0,075. Iloczyn takich składników dla pięciu przegubów ma odchylenie ok. 2·10⁻⁶. Szum 1 mm przenosi się więc na te współczynniki ze wzmocnieniem rzędu 10⁴.

Model jest dokładny co do klasy, ale **źle uwarunkowany**. Regularyzacja ograniczy wariancję kosztem obciążenia, które przy ekstrapolacji szacuję na milimetry do kilkunastu milimetrów.

**Morał.** Sama dokładna baza funkcji nie wystarcza do ekstrapolacji. Potrzebny jest **związek między małymi a dużymi ruchami**, czyli struktura grupy (część 3.2). To jest falsyfikowalne (H1).

### 3.2 Dlaczego grupa ekstrapoluje: generator i wykładnik [M]

Dla przegubu obrotowego K² jest wyznaczone przez K. Współczynnik przy (1 − cos q), czyli krzywizna, **nie jest wolnym parametrem**: wynika z tego samego generatora K, który daje nachylenie przy sin q.

Z małych ruchów dobrze wyznaczamy nachylenie (pierwszą pochodną). Grupa przez R(q) = exp(qK) dostarcza całą resztę. Ogólnie: przy działaniu grupy Liego lokalny generator wyznacza ruchy globalne.

To jest sedno odpowiedzi na pytanie „dlaczego”:

> Jednostka, która uczy się **generatora** (prędkości obrotu własnej fazy względem poleceń) i składa przewidywania przez wykładnik, uczy się z małych ruchów czegoś, co przenosi się na duże. Jednostka, która uczy się **cechy** (ReLU, gaussowska funkcja bazowa, nawet dokładna baza trygonometryczna bez więzów), tego nie robi.

Zgodne z E27: MLP 72 mm, model łańcucha 4,9 mm. Zgodne też z komórkami siatki: całkowanie prędkości przez obrót fazy.

### 3.3 Kolejność przegubów z nawiasu Liego, lokalnie [M]

Oznaczenia: J_j = ∂p/∂q_j to kolumna jakobianu czubka, ω_j to oś przegubu j w układzie świata, r_j punkt na osi. Wtedy J_j = ω_j × (p − r_j). Rachunek (tożsamość Jacobiego) daje mieszane drugie pochodne:

  ∂²p/∂qᵢ∂qⱼ = ωᵢ × Jⱼ, gdy i jest **przed** j w łańcuchu;
  ∂²p/∂qᵢ∂qⱼ = ωⱼ × Jᵢ, gdy j jest przed i;
  ∂²p/∂qᵢ² = ωᵢ × Jᵢ.

Z trzeciego wzoru oś da się odczytać bez znajomości budowy: **ωᵢ = (Jᵢ × Hᵢᵢ) / |Jᵢ|²**, gdzie Hᵢᵢ = ∂²p/∂qᵢ². Jest to dokładne, bo Jᵢ ⟂ ωᵢ.

**Reguła:** dla każdej pary (i, j) policz Hᵢⱼ oraz dwa kandydaty ωᵢ × Jⱼ i ωⱼ × Jᵢ. Mniejsza odległość wskazuje, kto jest wcześniej. Z n(n−1)/2 pojedynków wychodzi porządek.

- **Znaki** się znoszą: przy zmianie znaku kanału oba kandydaty i Hᵢⱼ zmieniają się tak samo.
- **Przesunięcia** nie grają roli, bo wszystko liczy się lokalnie.
- **Kolejność kanałów** nie jest potrzebna.

Potrzebne są tylko pierwsze i drugie pochodne czubka po kanałach w jednym otoczeniu. Przy n = 5 to wielomian drugiego stopnia, 21 współczynników na współrzędną, wyznaczalny ze stu kilkudziesięciu ruchów w pudełku. W porównaniu: M5 w E27 przeszukiwało 120 permutacji, a potem 8 najlepszych.

**Sformułowanie jako reguła neuronu:** jednostka j obserwuje, jak zmienia się jej własny generator, gdy porusza się kanał i. Jeśli ruch i obraca generator j, to i stoi przed j. Kto obraca mój generator, ten jest przede mną. To lokalna korelacja dryfu generatora z aktywnością innego kanału, w duchu reguły Hebba.

**Kiedy zawiedzie:**
- gdy |Jᵢ| ≈ 0, np. obrót nadgarstka przy czubku leżącym prawie na osi: oś niewyznaczalna, zbyt słaby sygnał;
- przy przypadkowych równościach ωᵢ × Jⱼ ≈ ωⱼ × Jᵢ.

Osie równoległe (trzy pochylenia SO-ARM) **nie** psują reguły, bo Jᵢ ≠ Jⱼ przy różnych ramionach dźwigni. Przewiduję więc, że błędy kolejności skupią się na przegubach nadgarstka. To się zgadza z E27: dokładna kolejność u 10 z 12 robotów. Nie sprawdzałem, które przeguby były wtedy błędne.

**Nowość:** wzór ∂Jⱼ/∂qᵢ = ωᵢ × Jⱼ jest standardem w teorii śrub i pochodnych jakobianu. Nie znalazłem użycia go do ustalania kolejności przegubów z samego czubka. Rząd macierzy do ustalania łańcucha był używany na pozach części (Nikovski 2025, Yan i Pollefeys 2008), nie na drugich pochodnych czubka.

### 3.4 Napęd jako faza: wzmocnienie i opóźnienie [M]

Drgnięcie polecenia o małej amplitudzie ε i częstotliwości ω_j daje odczyt enkodera z odpowiedzią H_j(iω_j). Korelacja odczytu z e^{−iω_j t}, uśredniona w czasie, to demodulacja synchroniczna (lock-in). Jest to **zespolona reguła Hebba**: iloczyn wejścia i własnego „zegara” jednostki.

- |H| daje wzmocnienie.
- −arg H/ω daje opóźnienie, dla czystego opóźnienia dokładnie.
- Zmiana masy przesuwa odpowiedź przy częstotliwościach bliskich pasmu serwa.

Każdy kanał dostaje inną częstotliwość, niebędącą harmoniczną pozostałych, więc wszystkie mierzą się naraz: podział częstotliwości jak w wielowymiarowym extremum seeking (Ariyur i Krstić 2003).

Szum: przy szumie enkodera σ = 0,003 rad, amplitudzie 0,02 rad i T próbkach błąd fazy ≈ σ / (ε·√(T/2)). Przy T = 1000 (20 s przy 50 Hz) to ok. 0,007 rad. Przy 1 Hz daje to błąd opóźnienia ok. 1 ms.

Ta sama zasada daje **przypisanie zasługi przez pętlę ciała bez propagacji wstecznej**. Jednostka drga z własną częstotliwością, globalny skalarny sygnał błędu jest rozgłaszany do wszystkich, a każda demoduluje go swoją częstotliwością i dostaje swój składnik gradientu. Odpowiednik biologiczny: zmienność wnoszona przez LMAN u ptaków śpiewających (Fiete i Seung 2006).

**Ograniczenie [W]:** wariancja takich estymatorów rośnie z liczbą perturbowanych parametrów (Werfel, Xie, Seung 2005). Dlatego tylko dla **nielicznych** parametrów: wzmocnień, opóźnień, kilku parametrów modułu. Wagi uczyć regułami lokalnymi (LMS).

Nie znalazłem prac, które dają każdemu neuronowi osobną częstotliwość perturbacji do uczenia sieci. W sterowaniu to standard.

### 3.5 Skalibrowane zaskoczenie [M]

Jeśli błąd zespolony ε ma rozkład normalny ze znaną wariancją σ², to S = |ε|²/σ² ma rozkład wykładniczy z parametrem 1. Próg t daje fałszywe alarmy z prawdopodobieństwem e^{−t} **analitycznie**, bez strojenia na danych.

Warunek: σ² musi być **wariancją w tym rejonie przestrzeni**. Model myli się bardziej przy ekstrapolacji niż w środku pudełka. Stała σ² daje fałszywe alarmy na brzegach. Podejrzewam, że to jest przyczyna 11 z 12 fałszywych alarmów w E27.2. To hipoteza H4, nie sprawdzałem kodu detektora pod tym kątem.

Jednostka trzyma więc precyzję π(rejon), uczoną lokalnie: π⁻¹ ← (1 − λ)·π⁻¹ + λ·|ε|². Robi to na dwóch skalach czasu, bo inaczej powolna zmiana rozmyje precyzję i sama się ukryje.

---

## 4. Projekt: jednostka fazowo-przewidująca (JFP)

### 4.1 Budowa

| Część | Co robi | Analogia biologiczna |
|---|---|---|
| **Stan** z = r·e^{iθ}, kilka skal | przekonanie o zmiennej okresowej: kącie, fazie łaty obrazu, fazie odpowiedzi napędu | atraktor pierścieniowy, faza impulsu względem rytmu |
| **Wejście podstawne** | dowód: ẑ_obs = wᴴ x (para kwadraturowa) | dendryty podstawne |
| **Wejście apikalne** | przewidywanie: z_pred = z · exp(Σⱼ (αⱼ + i·gⱼ)·Δaⱼ) z kopii polecenia Δa; kontekst; cel z* | dendryty apikalne, kopia eferentna |
| **Wejście mnożące** | złożenie z jednostką-rodzicem: z_świat = z_rodzic · z_lokalny | pola wzmocnienia, iloczyny dendrytyczne |
| **Komparator** | ε = ẑ_obs − z_pred; S = π·|ε|² | soma, zbieżność apikalno-podstawna |
| **Wyjście 1** | przekonanie z (gęsto) | częstość/faza impulsów |
| **Wyjście 2** | błąd √π·ε, tylko gdy S > t₀ (rzadko) | salwy |
| **Wyjście 3** | indeks kontyngencji κ = 1 − Var(ε)/Var(Δẑ_obs): ile zmian tłumaczą moje własne polecenia | (spekulacja) |

**Cel i zamiar.** Sygnał zamiaru to Im(conj(z*)·z), sinus różnicy faz, jak w neuronach PFL muszki. Ruch: Δa = −k·Σ gᵀ·Im(conj(z*)·z). Generatory są kolumnami jakobianu w przestrzeni faz, więc **model odwrotny wynika z prostego bez osobnej nauki**: sterowanie transpozycją jakobianu. Zgadza się to z E27.5, gdzie sięganie działało dzięki modelowi.

### 4.2 Plastyczność (wszystko lokalne)

1. **Generator.**
   Wzór: Δgⱼ = η·π·δθ·Δaⱼ, gdzie δθ = Im(conj(z_pred)·ε)/|z|² to błąd fazy.
   To LMS na fazie: korelacja błędu fazy z własnym poleceniem.
2. **Dowód.**
   Wzór: Δw = η_w·π·conj(ε)·x.
   Zespolone LMS, wolne.
3. **Precyzja.**
   Śledzenie |ε|² w rejonie, na dwóch skalach czasu.
4. **Plateau.** Gdy suma skumulowana (S − 1) przekroczy próg ustalony analitycznie (3.5):
   - okno szybkiej plastyczności, jak BTSP;
   - **nowe gniazdo kontekstu**: kopia (g, w), bez nadpisywania starej;
   - gniazdo wybierane przez najmniejsze bieżące S, odpowiedzialność jak w MOSAIC.
   To pamięć ciał (E27.4) bez katastrofalnego zapominania.
5. **Struktura.** Połączenie mnożące i → j powstaje, gdy ruch i obraca generator j (3.3).
6. **Drganie.** Jednostka związana z kanałem sterowania dodaje e^{iωⱼt}·ε i demoduluje swoje wejście (3.4). Uczy się w ten sposób wzmocnienia i opóźnienia swojego napędu.
7. **Konsolidacja.** Kopie g na kilku skalach czasu (kaskada Benny i Fusiego).

### 4.3 Jak z jednostek wyłania się reszta (zarys, rozwinąć w iteracji 2)

- **Model ciała.** Jednostki proprioceptywne i ramek łączą się w drzewo przez regułę 5. Drzewo to anatomia, której nikt nie podał.
- **Ja i świat.** Jednostki obrazu (pary Gabora) z wysokim κ to „to, co sam poruszam”. Niskie κ to świat. Średnie κ i nagły spadek przewidywalności to kontakt: przedmiot to miejsce, w którym model grupowy ciała przestaje działać [S].
- **Tokeny ruchowe** [S]. Token to element grupy exp(Σ gΔa), czyli „obrót o kwant w kierunku generatora”. Sekwencja tokenów to iloczyn. Częste kierunki to synergie. Tokeny byłyby więc wyuczonymi zbiorami generującymi grupy ruchu, a nie kodami z kwantyzacji wektorowej.
- **Pamięć.** Fazy podtrzymywane przez atraktory, gniazda kontekstu, kaskada konsolidacji.
- **Zamiar.** Docelowe fazy na części jednostek. Działanie to wyrównywanie faz.

---

## 5. Krytyka własna (próby obalenia)

1. **„To tylko cechy Fouriera i LMS”.** Przy wejściu z enkoderów cały projekt sprowadza się do dobrej bazy plus ograniczenia grupowego. Wartość jest w tezie, że **jeden typ jednostki** obsługuje propriocepcję, wzrok i dynamikę napędu. Tego jeszcze nie pokazałem. Kluczowy jest test wzroku (H6).
2. **To nadal wiedza podana przez człowieka.** „Moje działania są elementami grupy” to założenie o fizyce (ciała sztywne, przeguby). Jest słabsze niż „łańcuch przegubów obrotowych” z E27, ale to wciąż założenie. Uczciwie: robot nie dostaje anatomii, ale dostaje rodzaj symetrii. Bez takiego założenia nie widzę drogi do ekstrapolacji (część 3.1).
3. **Kontakt nie jest grupą.** Chwyt, tarcie, przedmioty miękkie, ruchy nieodwracalne to co najwyżej półgrupa. Jednostka fazowa pokaże tylko, **że** model zawodzi (κ, S), a nie co się dzieje. Nierozwiązane.
4. **Zawijanie fazy we wzroku.** Faza łaty obrazu jest jednoznaczna tylko do pół długości fali. Potrzebne wiele skal, jak moduły siatki, i schemat od zgrubnej do dokładnej. Duże ruchy między klatkami psują przewidywanie.
5. **Skala.** 3ⁿ cech eksploduje (humanoid: 3³⁰). Drzewo z reguły 5 rośnie liniowo, ale reguła wymaga dobrych drugich pochodnych. Szum kwadratowo psuje ich ocenę.
6. **Perturbacje się nie skalują** (Werfel 2005). Używać tylko do nielicznych parametrów.
7. **Precyzja przy zmianach.** Zmiana zawyża wariancję, przez co zaskoczenie maleje i zmiana się ukrywa. Dwie skale czasu łagodzą problem, ale go nie usuwają.
8. **Impulsy.** Nie widzę argumentu obliczeniowego, że impulsy są konieczne. Czas impulsu względem rytmu to naturalna realizacja fazy. To pytanie o sprzęt (neuromorficzny), nie o zasadę.
9. **Masa i dynamika.** Przesunięcie fazy przy jednej częstotliwości nie rozróżnia masy, sprężystości i tłumienia. Potrzebne kilka częstotliwości, czyli więcej czasu drgania.
10. **Czy dziecko tak robi?** Niemowlęta zaczynają od ruchów spontanicznych i wykrywania kontyngencji (Watson; Rochat). Drżenie fizjologiczne istnieje, ale nie znam dowodu, że służy identyfikacji napędu [S].

---

## 6. Hipotezy do sprawdzenia (instrukcje dla zespołu)

Wspólne zasady: świeże ziarna, progi wpisane do prerejestracji przed biegiem, pary po robocie, mediany z przedziałami bootstrap. Progi poniżej to **propozycje**, do przyjęcia lub zmiany przed pomiarem.

### H0 — sprawdzenie wyprowadzeń (to nie hipoteza, tylko kontrola mojej matematyki)
- **3.1:** na prawdziwej kinematyce B0 bez szumu dopasować W' z cech ⊗ⱼ φ(uⱼ) przy losowych przesunięciach i znakach kanałów, punkty z pełnego zakresu przegubów. Oczekiwane: resztka ≤ 10⁻⁶ mm.
- **3.3:** na B0 policzyć J i H różnicami skończonymi i zastosować regułę par. Oczekiwane: prawdziwa kolejność u 12 z 12 robotów.
- Jeśli któreś zawiedzie, błąd jest w moim wyprowadzeniu i trzeba je poprawić przed resztą.

### H1 — dokładna baza bez więzów grupy źle ekstrapoluje
- **Twierdzenie.** Model wieloliniowy p = W'·⊗ⱼ φ(uⱼ) (wszystkie 6 kanałów, regresja grzbietowa, λ dobrane walidacją krzyżową tylko na danych dzieciństwa), uczony na danych E27.1 przy N = 1000, ma na T3 błąd **większy niż 2 × M5** (ponad 9,8 mm, mediana z 12 robotów). Na T0 jest blisko M5 (≤ 1,5 × M5 T0).
- **Odrzucenie:** T3 ≤ 2 × M5. Wtedy dokładna baza wystarcza i argument z części 3.1–3.2 jest błędny.
- **Kontrole:** (a) pomieszane pary enkoder–czubek: T0 rzędu rozrzutu danych; (b) baza drugiego stopnia na przegub (dodatkowo cos 2u, sin 2u) nie powinna poprawić T0 o więcej niż 10%. Jeśli poprawi, w danych jest coś poza sztywną kinematyką.
- **Koszt:** sekundy na robota.
- **Moja ocena:** 65% na wynik zgodny z twierdzeniem.

### H2 — kolejność z nawiasu Liego
- **Twierdzenie.** Reguła z 3.3, zastosowana do pochodnych z wielomianu drugiego stopnia dopasowanego do pierwszych N ruchów dzieciństwa E27.1 wokół środka pudełka, daje pełną kolejność 5 przegubów ramienia u **≥ 10 z 12** robotów przy N = 300 i **≥ 11 z 12** przy N = 1000. Błędy, jeśli są, dotyczą par z udziałem przegubu obrotu nadgarstka.
- **Dodatkowo:** kanał szczęki rozpoznany jako niewpływający, bo |J| poniżej 1% średniej, u ≥ 11 z 12.
- **Odrzucenie:** ≤ 8 z 12 przy N = 1000.
- **Kontrole:** pomieszane pary dają dokładną kolejność u ≤ 1 z 12 (szansa 1/120); wynik M5 z E27 dla porównania.
- **Koszt:** O(n²) porównań na robota, bez przeszukiwania.
- **Moja ocena:** 55%. Największe ryzyko to szum drugich pochodnych przy obserwacji z szumem 1 mm w pudełku ±0,5 rad.

### H3 — drganie i demodulacja identyfikują wzmocnienie i opóźnienie
- **Wymaga zmiany środowiska:** odczyty enkoderów w czasie, ≥ 20 Hz, zamiast jednego odczytu po 0,6 s.
- **Protokół:**
  - w spoczynku w 5 losowych pozach dodać do poleceń sinusoidy o amplitudzie 0,02 rad, z częstotliwościami 0,5; 0,7; 1,1; 1,3; 1,7 Hz (bez wspólnych harmonicznych);
  - przez 20 s demodulować odczyt każdego kanału jego częstotliwością.
- **Twierdzenie.** Po zmianach z E27.2 (wzmocnienie 0,8; opóźnienie 0,4 s):
  - błąd względny wzmocnienia < 5%;
  - błąd opóźnienia < 0,05 s, u ≥ 11 z 12 robotów;
  - w kontroli bez zmiany fałszywy alarm (test z 3.5 na |ΔH|) u ≤ 1 z 12.
  - Zmiana masy +0,3 kg: wykryta (zmiana |H| lub arg H ponad próg) u ≥ 8 z 12 przy najwyższej częstotliwości. To słabsza część.
- **Odrzucenie:** wzmocnienie lub opóźnienie poza tymi granicami u ponad 2 robotów.
- **Moja ocena:** 80% dla wzmocnienia i opóźnienia, 40% dla masy.

### H4 — precyzja zależna od rejonu usuwa fałszywe alarmy
- **Protokół:** dane i zmiany z E27.2. Precyzja π(x) to odwrotność lokalnej wariancji reszt, oszacowana na danych dzieciństwa przez k najbliższych sąsiadów w przestrzeni enkoderów (k = 30), z reszt walidacji krzyżowej. Statystyka S_t = π(x_t)·|ε_t|²/3 (trzy współrzędne). CUSUM na (S_t − 1). Próg z rozkładu chi-kwadrat wyznaczony **analitycznie** na fałszywy alarm ≤ 5% w horyzoncie testu, bez strojenia na robotach testowych.
- **Twierdzenie:** fałszywe alarmy ≤ 2 z 12 (było 11 z 12), wykrycie zmian geometrii i kamery ≥ 10 z 12 w ≤ 25 interakcjach.
- **Odrzucenie:** fałszywe alarmy ≥ 5 z 12 albo wykrycie < 8 z 12.
- **Kontrola:** ten sam detektor ze stałą σ² ma powtórzyć dużą liczbę fałszywych alarmów. Jeśli nie powtórzy, przyczyna 11 z 12 była inna niż myślę.
- **Moja ocena:** 60%.

### H5 — dlaczego wybór eksperymentów nie pomagał modelowi łańcucha
- **Twierdzenie:**
  - D-efektywność losowego gaworzenia (reguła A z E27.3) dla macierzy informacji Fishera modelu łańcucha, względem planu D-optymalnego w tym samym pudełku i z tą samą liczbą ruchów, wynosi ≥ 0,7 przy 100 ruchach;
  - dla cech MLP, liczonych jako macierz Fishera w punkcie wyuczonym, < 0,4.
- **Wyjaśnienie:** przy dobrej klasie modeli przypadek jest już prawie optymalnym planem, więc mądrzejszy wybór ma mało do poprawienia.
- **Odrzucenie:** D-efektywność dla łańcucha < 0,5. Wtedy moje wyjaśnienie E27.3 jest złe, bo plan losowy był słaby, a łańcuch i tak był odporny z innego powodu.
- **Koszt:** analiza na istniejących plikach E27.3. Plan D-optymalny przybliżony algorytmem wymiany (Fedorov).
- **Moja ocena:** 60%.

### H6 — „ja” w obrazie z kontyngencji fazy (do E28)
- **Protokół:**
  - wejście ucznia tylko RGB (interfejs z E28);
  - bank zespolonych filtrów Gabora: 3 skale, 4 orientacje, na siatce łat;
  - małe kroki poleceń (≤ 2°), dla każdej łaty zmiana fazy Δφ i regresja Δφ ≈ Σ gⱼΔaⱼ;
  - κ = R² tej regresji;
  - maska „ja” = κ powyżej progu Otsu (bez etykiet).
  - Ocena: IoU z segmentacją MuJoCo, **tylko do oceny**, nigdy jako wejście.
- **Twierdzenie:** IoU ≥ 0,7 po ≤ 200 ruchach.
- **Kontrole:**
  - pomieszane Δa: IoU ≤ 0,2;
  - przedmiot poruszany niezależnie (test 4 z E28): ≥ 90% jego pikseli poza maską.
- **Przewidywanie, które może mnie skompromitować:** cień ramienia (test 6 z E28) **zostanie zaliczony do „ja”**, bo jest w pełni kontyngentny. Kontyngencja mówi „spowodowane przeze mnie”, a nie „to moje ciało”. Jeśli cień nie wejdzie do maski, mój model tej jednostki jest błędny albo cień jest zbyt słaby dla filtrów.
- **Odrzucenie:** IoU < 0,5.
- **Moja ocena:** 50% dla IoU ≥ 0,7; 75% dla przewidywania o cieniu.

---

## 7. Co dalej (wybór kierunku)

Najbardziej obiecujące jest połączenie 3.3 z H6. Pytanie: **czy drzewo ciała da się odkryć z faz łat obrazu, a nie z czubka S0?** Reguła „kto obraca mój generator, ten jest przede mną” działa na każdej jednostce fazowej, także wizualnej. Jeśli tak, to droga od kamery do anatomii jest lokalna i nie wymaga S0.

Iteracja 2:
- organizacja sieci: jak jednostki wizualne i proprioceptywne łączą się w drzewo;
- skąd biorą się ramki (jednostki iloczynowe);
- jak zapobiec eksplozji połączeń;
- jak wygląda błąd przy kontakcie.
