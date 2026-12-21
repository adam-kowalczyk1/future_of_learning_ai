# E29, etap 1: czy robot nauczył się poprawiać własne błędy ruchowe?

21.12.2026. Kryteria zamrożone przed egzaminem (`E29_PREREGISTRATION.md`, commit `194f8267`). Dopisek 1 (`2f3288be`) powstał już po obejrzeniu wyników i nie zmienia werdyktów.

## Krótko

- **Nie nauczył się.** Uczony korektor (E), który czytał historię „chciałem – przewidywałem – zrobiłem – zobaczyłem”, po zmianie kamery albo napędów osiągał tyle samo celów co zamrożony W5c: mniej niż 1 na 40 ruchów. To wynik negatywny, a nie brak danych: przedział wyklucza poprawę o pół celu.
- **Najlepsze było klasyczne serwo wizualne**, bez żadnego modelu ciała. Po zmianach 2–4 cele na 40 ruchów, u 24 z 24 robotów lepiej niż zamrożony W5c.
- **Doświadczenie wcześniejszych zmian nic nie dało.** Robot po czterech zmianach radził sobie z piątą tak samo jak bliźniak, który tyle samo ćwiczył bez zmian.
- **Mój błąd w planerze** osłabił wszystkie warianty z modelem. Po poprawce (diagnoza po fakcie) są lepsze, ale po zmianach serwo nadal prowadzi o ok. 2 cele na okres.
- **Bramka 1 niespełniona.** Etapu 2 w tej postaci nie warto uruchamiać.

![wynik](../../logs/E29/etap1/wynik.png)

## 1. Co zmierzono

- **24 roboty** (212–235). Każdy wariant przeżywa to samo życie: 9 okresów po 40 ruchów, te same cele i zmiany. Ruchy próbne wliczone. Budżet sprawdzony niezależnie: dokładnie 40 w każdym okresie.
- **Okresy:** dom, cztery zmiany (kamera albo napędy), powrót do domu, powrót do pierwszej zmiany, niewidziany zestaw znanych zmian, wszystko nowe.
- **Położenie punktu podawał ewaluator** (idealne śledzenie). To zmiana względem projektu, zapisana przed egzaminem: z własnym śledzeniem robot gubił w pilotażu punkt o 10–36 pikseli i wszystkie warianty były blisko zera. Własne śledzenie zmierzyłem osobno (część 4).

## 2. Oficjalne werdykty

Przedziały 99%, bootstrap mediany par po robocie. ODRZUCONE oznacza, że przedział wyklucza najmniejszy efekt, który uznałem za ważny.

| teza | wynik | werdykt |
|---|---|---|
| P1: korektor poprawia błędy po zmianach (E − A) | 0,0 celu [−0,25; 0,25] | **ODRZUCONE** |
| P2: W5c + serwo lepsze od samego serwa (C − B) | −2,6 celu [−3,1; −1,8] | **ODRZUCONE** (serwo lepsze) |
| P3: podmiana historii psuje skutek decyzji korektora | −0,5 px [−14,9; 8,0] | **NIEROZSTRZYGNIĘTE** |
| P4: uczenie się uczenia (E − bliźniak, wszystko nowe) | 0,0 celu [0; 0] | **ODRZUCONE**, z zastrzeżeniem |
| P5: korektor nie zapomina domu | 0 celów [−2; 1] | **NIEROZSTRZYGNIĘTE** |

**Zastrzeżenie do P4.** W ostatnim okresie obaj, E i bliźniak, osiągali zwykle 0 celów. Przy takiej podłodze test nie mógł pokazać uczenia się uczenia, więc odrzucenie jest formalne i słabe. Miara bez podłogi (końcowa odległość od celu) też nie pokazuje przewagi: E gorszy o 5,8 px, przedział 95% [−2,7; 26,2]. Reguła powinna była wymagać wyniku powyżej podłogi. Tego nie przewidziałem.

**Średnia liczba osiągniętych celów na 40 ruchów**

| wariant | po zmianie kamery | po zmianie napędów |
|---|---|---|
| A: zamrożony W5c | 0,4 | 0,7 |
| **B: serwo** | **2,2** | **3,5** |
| C: W5c + serwo | 0,3 | 0,5 |
| D: W5c uczony po każdym ruchu | 0,3 | 0,8 |
| E: uczony korektor | 0,2 | 0,7 |
| E + sztuczne zmiany w nagraniach (podpowiedź człowieka) | 0,2 | 0,8 |

- **Korektor bez W5c (E0)** był najgorszy: po zmianach zwykle 0 celów. Samo dzieciństwo mu nie wystarczyło.
- **Nawet wersja z podpowiedzią człowieka** o rodzajach zmian nie pomogła. Problemem nie jest więc tylko zbyt mała różnorodność przeżyć; zawiodła też ta budowa korektora.
- **W domu korektor nawet szkodził:** o 1 cel mniej niż zamrożony W5c.

## 3. Moja luka: brak kary za duży ruch

W projekcie planer miał karę za duży ruch. W kodzie jej nie było i prerejestracja tego nie odnotowała. Warianty A, C, D i E ruszały więc naraz wszystkimi napędami prawie maksymalnym krokiem, a serwo robiło najmniejszy wystarczający ruch.

**Diagnoza po fakcie** (te same roboty, cele i budżet; kara dobrana na robotach pilotażowych; 95%, bez werdyktu):

| wariant | dom: bez kary → z karą | po zmianach: bez kary → z karą |
|---|---|---|
| A: zamrożony W5c | 3,5 → 5,0 | 0,4 → 0,9 |
| C: W5c + serwo | 3,0 → 4,5 | 0,4 → 0,8 |
| E: korektor | 2,0 → 4,0 | 0,4 → 0,9 |
| B: serwo | 4,0 | 2,9 |

- **W domu** W5c z rozsądnym planerem dorównuje serwu.
- **Po zmianach** serwo nadal wygrywa: C − B = −2,0 celu [−2,25; −1,5].
- **Korektor** nadal nic nie wnosi: E − A po zmianach 0,0 [−0,1; 0,25].

Wniosek z P1 przetrwał poprawkę. Przy P2 część przewagi serwa pochodziła z mojego błędu, ale nie cała.

**Prawdopodobne wyjaśnienie, niesprawdzone osobno:** po zmianie model ciała jest mocnym, ale fałszywym przekonaniem. Serwo zaczyna bez przekonań i szybciej wierzy temu, co widzi.

## 4. Skąd bierze się błąd: widzenie, przewidywanie, sterowanie

Mediany na ruch, z karą nieuwzględnioną (bieg główny):

| | widzenie | przewidywanie | sterowanie (ile planer sam zostawia do celu) |
|---|---|---|---|
| A w domu | 0 | 18 px | 2 px |
| A po zmianach | 0 | **44 px** | 3 px |
| E po zmianach | 0 | **47 px** | 5 px |

Planer znajduje ruch, który według modelu trafia w cel. **Myli się model, nie planer.** (Serwo ogranicza długość kroku, więc jego „sterowanie” nie jest z tym porównywalne.)

**Własne śledzenie punktu** (12 robotów, dom i dwie zmiany, opisowo):

| wariant | punkt zgubiony o | cele: idealne śledzenie → własne |
|---|---|---|
| A | 21 px | 1,3 → 0,5 |
| **B** | 14 px | **3,3 → 0,8** |
| C | 18 px | 1,5 → 0,3 |
| E | 27 px | 0,7 → 0,3 |

Z własnymi oczami serwo traci trzy czwarte wyniku. **Widzenie jest dziś większym ograniczeniem niż sposób korygowania ruchu.** Przewaga serwa nad W5c maleje do 0,5 celu [0; 1].

## 5. Czy historia zmienia decyzję i jej skutek?

Ta sama sytuacja i cel, raz z właściwą pamięcią, raz z pamięcią z innego świata. Obie decyzje wykonane naprawdę.

| wariant | decyzja się zmienia | właściwa pamięć daje lepszy ruch o |
|---|---|---|
| B: serwo | tak | **11,5 px [0,5; 15,3]** |
| C: W5c + serwo | tak | 8,6 px [−3,2; 17,5] |
| D: W5c uczony | tak | 7,4 px [−1,8; 11,7] |
| E: korektor | tak | −0,5 px (99%: [−14,9; 8,0]) |

To najważniejszy wynik tej próby. Korektor **reagował** na historię, bo jego decyzje się zmieniały, ale zmieniały się **bezużytecznie**. Gdybyśmy patrzyli tylko na zmianę przewidywań albo decyzji, uznalibyśmy, że korzysta z pamięci. Dopiero wykonanie obu ruchów pokazało, że nie. U serwa ten sam test wykrył korzyść, więc test działa.

## 6. Trzy rzeczy, które prosiłeś rozróżnić

| pytanie | wynik dla korektora E |
|---|---|
| Szybsza adaptacja: czy w drugiej połowie okresu idzie lepiej niż w pierwszej? | nie: 0,0 [0; 0,25] |
| Pamięć sytuacji: czy pomaga powrót do już widzianej zmiany? | nie widać: 0,0 [0; 0], ale znów przy podłodze |
| Uczenie się uczenia: czy wcześniejsze zmiany pomagają w całkiem nowej? | nie widać (część 2) |
| Zapominanie: czy po powrocie do domu działa jak dawniej? | średnio tak, ale rozrzut za duży na werdykt |

- **W5c uczony po każdym ruchu (D)** po powrocie do domu był wyraźnie gorszy od zamrożonego: −2,5 celu [−3; −1]. Uczenie na bieżąco zepsuło to, co umiał, a po zmianach nic nie dało.

## 7. Ile to kosztowało każdy wariant

| wariant | interakcje w życiu | wcześniejsze doświadczenie | uczenie na jedno życie (procesor) |
|---|---|---|---|
| A | 360 | 1000 interakcji dzieciństwa + dopasowanie W5c | — |
| **B** | 360, w tym 6 próbnych | **żadne** | praktycznie 0 |
| C | 360 | jak A | 1 s |
| D | 360 | jak A | 173 s |
| E | 360 | jak A + dostęp do ok. 3000 przykładów z dzieciństwa | 5700 kroków uczenia, 24 s |

Serwo wygrało, mając najmniej: bez dzieciństwa i bez modelu ciała.

## 8. Czego robot nauczył się sam, co zaprogramowaliśmy, co można usunąć

**Nauczył się sam**
- Model ciała W5c z własnego dzieciństwa: z obrazu i enkoderów (wcześniej, w E28).
- Związek komenda → odczyt enkodera.
- Serwo: na bieżąco, jak każdy napęd przesuwa punkt na obrazie. To jedyna wiedza zdobyta w trakcie życia, która naprawdę pomogła.
- Korektor nauczył się przewidywać skutki na nagraniach z dzieciństwa, ale ta umiejętność nie przeniosła się na poprawianie ruchów.

**Zaprogramowaliśmy my**
- Budowę ciała w W5c: 6 przegubów obrotowych, kamera otworkowa.
- W serwie: skutek ruchu jest liniowy, reguła uaktualniania i reguła „rusz tak, żeby zmniejszyć odległość”.
- W korektorze: co ma być w historii (cztery pola), długość pamięci, kiedy śpi, na czym się uczy.
- W D: listę parametrów wolno zmieniać, dobraną ze znajomością rodzajów zmian.
- Planer, długość ruchu (1,2 s), próg „jestem u celu”, warstwę bezpieczeństwa.
- Wybór punktu na chwytaku i, w biegu głównym, jego dokładne położenie.

**Co można usunąć w następnym eksperymencie**
1. **Uprzywilejowane śledzenie punktu.** Najpilniejsze: bez tego wyniki nie mówią o robocie, który patrzy sam. Trzeba lepszego własnego śledzenia.
2. **Sztywne zaufanie do modelu ciała.** Robot powinien sam oceniać, na ile jego model jest dziś wiarygodny, i po zmianie szybko przestawać mu ufać.
3. **Gotową listę pól historii** (badanie M w `E29_DODATEK_PROJEKT.md`). Dopiero wtedy, gdy będzie działał jakikolwiek uczony mechanizm korekty.
4. **Stałą długość ruchu** (badanie R).

Liniowości i reguły kierunku w serwie na razie bym nie usuwał: to najmocniejszy punkt odniesienia, jaki mamy.

## 9. Trzy zaprojektowane badania (nieuruchomione)

`E29_DODATEK_PROJEKT.md`: samodzielne odkrywanie pamięci (M), elementarnych ruchów i ich końca (R) oraz innego sposobu dojścia do celu po utracie napędu (U).

Etap 1 zmienia dla nich punkt wyjścia. W badaniu U głównym kandydatem jest **serwo**, a nie uczony korektor: kolumna martwego napędu powinna u niego sama zaniknąć. To przewidywanie, nie wynik.

## 10. Ograniczenia, błędy, koszt

- **Nie obaliłem pomysłu uczonej korekty.** Obaliłem ten korektor: mała sieć, uczona na nagraniach z jednego dzieciństwa, w tym zadaniu.
- **Zmiany były duże i od razu całkowite.** Mniejszych ani stopniowych nie badałem.
- **Ustawienia strojone na 2 robotach.** Dla D i kary w planerze najlepsza wartość leżała na krawędzi sprawdzanego zakresu.
- **Roboty 212–235 znamy z E28 i E28.5.** Świeże były cele, zmiany i życia.
- **Luka w planerze** (część 3) i **brak warunku podłogi w P4** to moje błędy projektowe.
- **Limit 5 procesów:** ok. 12:45 przez mniej więcej 2 minuty mogło działać 6, bo próba pięciu wariantów nałożyła się na testy repozytorium. W głównych biegach liczyłem 4 roboty naraz; każdy robot ma dodatkowo proces samego symulatora.
- **Koszt:** ok. 3,8 h z 5 h, 0 USD (`logs/E29/budzet.md`). Punkt kontrolny po każdym okresie życia. Żaden bieg główny nie zgłosił błędu.
- **Sprawdzenie:** drugi kod policzył trafienia od nowa z surowych odległości; mediany zgodne, przedziały prawie takie same (`logs/E29/etap1/sprawdzenie.json`).
