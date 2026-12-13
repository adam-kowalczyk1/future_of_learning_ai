# Dzieciństwo inteligencji — projekt eksperymentu i krytyka (bez implementacji)

Ciekawość odmrożona tylko na potrzeby tego projektu. Nic nie uruchamiam.

## Co mówi nasz E9 (to samo pytanie w innym świecie)
W E9 ramię pchało klocek **bez oceny „udało się”**, a dopiero potem sprawdzaliśmy je na celach (Iteracja 101, 12 ziaren, dwa klocki).
- **LP (postęp uczenia):** sam wybierał cele w rejonach, gdzie jego błąd spadał, i mnożył to przez brak kompetencji; 20% rejonów losowo. Pole pod krzywą miał wyższe od losowych pchnięć na obu klockach (+0,03 i +0,07; p < 0,01).
- **D0 (sama niepewność, rozbieżność 5 sieci):** był **gorszy** od losowych, bo marnował ruchy na skrajne pchnięcia.
- **Zysk LP nie wziął się z lepszego modelu świata**, tylko z tego, gdzie leżały dane.

To pozytywna przesłanka dla K3 i ostrzeżenie dla K2. Ale to był świat **jeden i stały**, a Pracownia to **wiele różnych światów**, w każdej grze nowe prawo.

## Warianty (każdy przy tym samym łącznym budżecie interakcji i kroków nauki)
| | faza swobodna (bez nagrody, przewidywanie lampy) | potem faza z celem |
|---|---|---|
| **K0** | brak — od początku z celem | 100% jak P1a |
| **K1** | 50%: pytania i próby losowe (to nasze B) | 50% jak P1a |
| **K2** | 50%: pytania, których odpowiedzi sieć jest najmniej pewna | 50% jak P1a |
| **K3** | 50%: pytania z „rejonów”, w których jej przewidywanie lampy najszybciej się poprawia (jak LP w E9) | 50% jak P1a |
| **K4** | 50%: gry gracza bayesowskiego (kontrola, demonstracje) | 50% jak P1a |

**Rejon w Pracowni** (potrzebny K3) musi być zdefiniowany bez znajomości prawa. Propozycja: rodzaj pytania widoczny dla sieci, czyli które cechy (kolor, kształt, rozmiar) trójka zmienia względem przykładu. Daje to kilka do kilkunastu rejonów.

## Pięć pytań
**1. Jak mierzyć postęp wiedzy bez dostępu do prawa?**
Tak jak w E9: **błąd przewidywania lampy przed nauczeniem się na danej odpowiedzi** (logarytm straty liczony „na bieżąco”). Spadek tego błędu w rejonie to postęp, a wiedza z zewnątrz nie jest potrzebna. Dla nas, poza siecią, mierzymy dodatkowo to, co znamy, a ona nie: ile niepewności ucznia bayesowskiego usunęły jej pytania (informacyjność).

**2. Jak odróżnić zdobywanie wiedzy od zapamiętywania?**
Trzy testy, które już mamy:
- **ocena na rodzinach, których nie było w żadnej fazie** (T4, z rotacją rodzin);
- **testy kontrfaktyczne:** czy pojedyncza odpowiedź albo wynik próby zmienia wybór (dziś: nie, poza kontrolą C);
- **aliasy wartości:** to samo prawo z innymi kolorami i kształtami.

Wiedza zapamiętana działa tylko na prawach z treningu. Wiedza zdobyta, czyli umiejętność wyciągania wniosków, działa także na nowych.

**3. Jak uniknąć przyciągania przez zjawiska przypadkowe?**
W Pracowni lampa jest deterministyczna, więc klasycznego szumu nie ma. Pułapką są tu **prawa za trudne dla sieci**: niepewność zostaje wysoka, a nauczyć się nie da. K2 będzie do nich ciągnąć (jak D0 w E9), K3 nie, bo tam postęp jest zerowy. **Żeby to sprawdzić, dodałbym jawną pułapkę:** 10% praw z lampą losową w fazie swobodnej. Mierzymy, ile czasu każdy wariant spędza w pułapce.

**4. Jak sprawdzić, że dzieciństwo zmienia szybkość uczenia, a nie tylko wiedzę na starcie?**
To najważniejsze pytanie i tu proponuję najmocniejszy test. Kontrola pozytywna pokazała, że **A uczona od zera na rodzinie T4 w ogóle nie rusza**, a C rusza. Po fazie swobodnej (na rodzinach treningowych) każdy wariant dostaje **ten sam mały budżet nauki z celem na rodzinie T4, której nie widział**. Mierzymy **nachylenie krzywej uczenia** w kolejnych rundach, a nie wynik końcowy. Na starcie wszystkie warianty mają na T4 ok. 0, więc wiedza początkowa niczego nie tłumaczy. Szybsze uczenie się nowej rodziny po dzieciństwie to wprost „uczenie się uczenia”.

**5. Czy obecna Pracownia się do tego nadaje?**
Częściowo. Krytycznie:
- **W Pracowni poznawanie i zadanie to prawie ta sama czynność.** Pytanie jest jednocześnie eksploracją i ruchem w grze, więc faza swobodna różni się od zadaniowej głównie brakiem nagrody.
- **Każda gra to nowy świat.** Dzieciństwo nie poznaje jednego świata, tylko co najwyżej, jak bywają zbudowane prawa. To pytanie o meta-wiedzę, trudniejsze niż w E9.
- **Konsekwencją działania jest jeden bit lampy,** bardzo uboga informacja.
- **Główna przeszkoda leży wcześniej:** nasze sieci nie korzystają w grze z pojedynczej odpowiedzi (107q, 107r). Jeśli dzieciństwo da tylko lepszą wiedzę w wagach, nie poprawi eksperymentowania w grze.

## Moje zdanie i lepsza propozycja
- **Wolę test z punktu 4 od pełnej siatki K0–K4.** Pytanie główne brzmi „czy dzieciństwo przyspiesza przyszłe uczenie”, a ten test odpowiada na nie bez mieszania z wiedzą początkową. Wystarczą K0, K1, K3 i K4; K2 dołożyć tylko, jeśli zależy nam na zjawisku pułapki.
- **Świat lepiej dopasowany do dzieciństwa to pchanie klocka z E9 albo Lampa przyczyn:** jeden trwały świat z bogatymi skutkami działań. W E9 mamy już połowę odpowiedzi (LP > losowe bez celu). Brakuje tam właśnie testu szybkości uczenia po zmianie świata. Zrobił go po części R4: uczeń z danymi ze starej podkładki uczył się nowej lepiej niż uczeń od zera.
- **Uczciwie:** w Pracowni spodziewam się małego efektu, dopóki sieć nie umie wykorzystać odpowiedzi w grze. Dzieciństwo w E9 albo w Lampie przyczyn ma większą szansę coś pokazać, ale to inny świat niż ten, w którym badamy odkrywanie praw.

**Do decyzji (nic nie uruchamiam):** (a) test szybkości uczenia nowej rodziny w Pracowni z K0, K1, K3 i K4; (b) to samo pytanie w świecie z E9; (c) najpierw kierunek 3, potem decyzja.
