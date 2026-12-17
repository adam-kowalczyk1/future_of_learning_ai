# Teoria zamiaru: co musi być prawdą, żeby porażka uczyła

Część 1–6 napisana 17 grudnia 2026 ok. 20:20, **przed** wynikami FLOWER. Zgodność z pomiarami jest w części 7, dopisanej później.

Oznaczenia: **[D]** dowiedzione niżej, **[Z]** znane z literatury, **[H]** hipoteza do sprawdzenia.

## 1. Słownik

| Pojęcie | Zapis | Znaczenie |
|---|---|---|
| stan | s | gdzie są ręka i rzeczy |
| próba | a | cały program ruchu |
| świat | w (nieznany) | jak ruch zamienia się w skutek: y = f_w(a) + szum |
| opis skutku | φ(y) | to, co uczeń w skutku dostrzega |
| zamiar | g | pożądany φ(y) |
| przewidywany skutek | ŷ_t(a) | z tego, czego uczeń nauczył się do próby t |
| błąd przewidywania | δ = ‖y − ŷ‖ | „stało się coś innego, niż myślałem” |
| błąd celu | ε = d(φ(y), g) | „nie wyszło to, czego chciałem” |
| wyobrażona luka | ε̂ = d(φ(ŷ), g) | „przewiduję, że mi nie wyjdzie” |
| niepewność | rozrzut f_w(a) po światach w zgodnych z pamięcią | „nie wiem, co się stanie” |
| wiedza | K = −średni δ na próbach z rozkładu μ | zależy od tego, **gdzie** mierzymy |
| kompetencja | C(g) = szansa, że najlepsza próba, jaką uczeń potrafi wskazać, da ε ≤ τ | |
| postęp wiedzy / kompetencji | ΔK / ΔC na próbę | |
| koszt próby | c(a) | czas, ryzyko, zużycie |

## 2. Dwa błędy są niezależne

Gdy d spełnia nierówność trójkąta, a φ jest L-ciągłe: **|ε − ε̂| ≤ L·δ**. **[D]**

Wniosek: gdy przewidywanie jest doskonałe (δ = 0), zostaje ε = ε̂, a to może być dowolnie duże. Uczeń może **bezbłędnie przewidywać własną porażkę**. Ciekawość, która nagradza δ albo jego spadek, niczego wtedy więcej nie zrobi, choć zamiar jest daleko.

| | ε małe | ε duże |
|---|---|---|
| **δ małe** | umiem i wiem | **wiem, że nie umiem** (ciekawość milczy) |
| **δ duże** | udało się przypadkiem | nie umiem i nie wiem |

## 3. Wartość próby

Najbardziej naturalny wybór następnej próby:

**V(a) = E_y[ C po zobaczeniu y ] − C teraz − λ·c(a)**

To nie jest nowe. W statystyce ta wielkość to wartość informacji z próby (knowledge gradient), dla całych ruchów robi to TIP (informacja o najlepszym przebiegu), a dla wyboru zadań do ćwiczenia EISP (oczekiwany przyrost umiejętności). **[Z]** Porównanie: [literatura, część 4](notatki/literatura_C_maszyny.md).

Inne reguły to przybliżenia V, które gubią inną jego część:

| Reguła | Co maksymalizuje | Co gubi |
|---|---|---|
| błąd przewidywania | δ | czy da się go zmniejszyć i czy ma związek z g |
| niezgoda modeli | niepewność | związek z g |
| postęp modelu | ΔK | związek z g |
| prosto do celu | −ε̂ | to, czego się nauczę z porażki |
| postęp kompetencji | ΔC zmierzone wstecz | nic, dopóki ΔC nie jest stale równe 0 |
| oczekiwana poprawa | E[max(0, ε najlepszy − ε)] | światy, których uczeń sobie nie wyobraża |

## 4. Kiedy porażka niesie informację

Niech sukces wymaga po kolei warunków E₁, …, E_m (palce przy kredce → chwyt → dobry nacisk → właściwa kreska). Niech q_i oznacza szansę, że próba spełniająca warunki do i−1 spełni także i, gdy próbujemy na ślepo.

**Twierdzenie 1 (igła).** Jeśli każda nieudana próba wygląda tak samo we wszystkich możliwych światach, a sukces leży w jednym z 1/p równie prawdopodobnych miejsc, to **każda** metoda potrzebuje średnio co najmniej (1/p + 1)/2 prób. **[D]**
*Dowód.* Porażka wyklucza tylko wypróbowane miejsce, więc reszta pozostaje równie prawdopodobna. Przy dowolnej kolejności bez powtórek miejsce sukcesu jest na jednostajnie losowej pozycji. ∎
Pamięć, ciekawość czy model mogą tu przyspieszyć najwyżej dwa razy.

**Twierdzenie 2 (iloczyn zamienia się w sumę).** Jeśli uczeń *widzi*, które warunki spełnił, *pamięta* tę próbę i po jej zmianie warunki zachowują się z szansą r_i, a następny dochodzi z szansą q_i, to oczekiwana liczba prób jest najwyżej **Σ 1/(r_i·q_i)**. Uczeń bez pamięci potrzebuje **1/(q₁·q₂·…·q_m)**. **[D]**
*Dowód.* Gdy najdalsza zapamiętana próba spełnia i−1 warunków, każda jej zmiana daje i-ty warunek z szansą co najmniej r_i·q_i niezależnie od innych prób. Czas oczekiwania jest geometryczny, a etapy się sumują. ∎
(Zasada jest znana: tak działa Go-Explore i „kamienie milowe” w IMGEP. **[Z]**)

**Wniosek roboczy:** porażka uczy dokładnie tyle, ile widać w niej spełnionych warunków. Potrzebne są naraz trzy rzeczy: **widoczność** etapu, **pamięć** próby i **powtarzalność** po małej zmianie (r_i niezbyt małe).

## 5. Kiedy mechanizm z matematycznej konieczności zawodzi

1. **Niewidoczny etap.** Dwa kolejne warunki bez widocznego śladu między nimi sklejają się w jeden o szansie q_i·q_{i+1}. Wszystkie niewidoczne: wracamy do Twierdzenia 1. **[D]**
2. **Sama nagroda za pełny sukces.** Dopóki sukcesów nie ma, historia nagród to same zera i nie rozróżnia prób. **[D]**
3. **Sam błąd celu.** Jeśli ε zmienia się dopiero po ostatnim warunku, do tego czasu jest stały i nie wskazuje kierunku. **[D]** Dokładnie tak jest z wysokością przedmiotu przed chwytem.
4. **Postęp kompetencji przy jednym celu.** Same jednakowe porażki dają ΔC = 0 dla każdej próby, więc reguła wybiera losowo. Ratują ją tylko inne, łatwiejsze cele. **[D]**
5. **Oczekiwana poprawa.** Jeśli w żadnym świecie, który uczeń bierze pod uwagę, żadna rozważana próba nie poprawia wyniku, V = 0 dla wszystkich. Uczeń nie może wybrać drogi, której sobie nie wyobraża. **[D]**
6. **Ciekawość błędem przy losowym zjawisku.** Nieprzewidywalny szum ma δ > 0 zawsze, więc przyciąga bez końca. **[D]**
7. **Mała zmiana niszczy skutek** (r_i ≈ 0): pamięć nie pomaga. **Cel nieosiągalny:** żadna reguła nie pomoże, potrzebna jest rezygnacja. **[D]**

## 6. Przewidywania do sprawdzenia

1. **[H]** Wiedza i kompetencja rozejdą się: ciekawość da lepsze przewidywanie w miejscach, które odwiedza, bez lepszego rysowania.
2. **[H]** Gdy błąd celu widać od razu (tryb W), wygra prosty optymalizator albo planowanie prosto do celu. Pamięć rzadkich skutków będzie stratą.
3. **[H]** Gdy trzeba najpierw chwycić kredkę, wygrają metody, które wracają do własnych rzadkich skutków.
4. **[H]** Zasłonięcie kredki (niewidoczny etap) zabierze tę przewagę, choć świat i ruchy są te same.
5. **[H]** Przetasowanie wyników między próbami sprowadzi metody z pamięcią do poziomu losu.
6. **[H]** Robot: pamięć najwyższego położenia przedmiotu da podniesienia w 1000 ruchach, w których los i ciekawość nie dały żadnego.

## 7. Co pokazały pomiary (dopisane 18 grudnia ok. 0:20, po FLOWER i FLOWER-2)

| Przewidywanie z części 6 | Wynik |
|---|---|
| 1. Wiedza i kompetencja się rozejdą | **tak.** Ciekawość (B2) przewiduje najlepiej (0,31 wobec 0,87 u F), a nie osiąga celu w żadnym świecie |
| 2. Gdy błąd widać od razu, wygra prosta metoda | **nie całkiem.** CMA-ES i poprawianie najlepszej próby dochodzą do celu w 83% światów, ale w medianie po 208–270 próbach; planowanie modelem po 30 |
| 3. Gdy trzeba chwycić kredkę, wygrają rzadkie skutki | **nie.** Wygrało planowanie modelem; same rzadkie skutki (N) nie lepsze od losu |
| 4. Zasłonięcie kredki zabierze przewagę | **tak**, −0,35 punktu |
| 5. Przetasowanie wyników sprowadzi do losu | **tak** |

**Poprawka do części 3.** Spodziewałem się, że trzeba czegoś na kształt V(a), z niepewnością i rekordem do pobicia. Wystarczyło coś prostszego: **wybierz próbę, której wyobrażony skutek jest najbliżej zamiaru**, pod warunkiem że wyobrażenie pochodzi z modelu uczonego na własnych porażkach. Dodanie niepewności (oczekiwana poprawa) nie dało pewnego zysku. Losowanie jednego modelu z pięciu (Thompson) dało go nieco więcej.

**Dlaczego to działa, skoro twierdzenie 1 mówi o igle w stogu?** Bo w trybie S porażki **nie** wyglądają tak samo: przesunięta kredka i krótka kreska są widoczne. Model uczy się z nich, jak ruch zmienia położenie kredki i kiedy powstaje ślad. Potem może sobie wyobrazić ruch, którego jeszcze nie wykonał. To jest przejście od iloczynu do sumy z twierdzenia 2, tylko wykonane przez model, a nie przez spis prób.

**Gdzie i dlaczego przestało działać.** W trybie H pierwszy ślad zdarza się w 0,3% prób, a w 400 próbach zamiaru nie osiągnął nikt. Wyobraźnia jest tak dobra jak doświadczenia: nie da się wyobrazić skutku, którego ani razu nie było blisko (część 5, punkt 5). Ten sam problem ma robot E26: jego modele po 2000 ruchach wyobrażają sobie przedmiot najwyżej 24 mm nad stołem.

**Uproszczony opis, który zgadza się z danymi:**

1. Zamiar g jest dany. Uczeń widzi skutek y każdej próby, także nieudanej.
2. Model skutków f̂ uczy się na parach (próba, skutek), najlepiej na **ostatnich, bliskich** próbach (hipoteza L, w trakcie sprawdzania).
3. Następna próba: a = argmin d(φ(f̂(a)), g) po kandydatach wokół dotychczasowych prób.
4. Postęp jest możliwy, dopóki (i) jakaś porażka zmienia widoczny skutek w stronę zamiaru i (ii) model potrafi to uogólnić na sąsiednie próby.

To nie jest nowa teoria. To zwykłe sterowanie predykcyjne z modelem uczonym na bieżąco (w sterowaniu: model lokalny i uczenie iteracyjne; w uczeniu maszynowym: optymalizacja z modelem zastępczym). **Nowe jest tylko to, że w naszym projekcie właśnie tego brakowało:** robot E26 miał model świata, ale nie używał go do wybierania prób pod zamiar.
