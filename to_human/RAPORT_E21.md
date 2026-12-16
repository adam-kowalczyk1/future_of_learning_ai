# Raport E21 CREATE: czy robot sam decyduje, ilu zmiennych potrzebuje? (16.12.2026)

24 roboty, 216 żyć po 1000 pchnięć, 36 żyć po 4000, 12 096 prób zadań. Kryteria zapisane przed pomiarem (PREREG, Iteracja 122). Wykresy i przebiegi do odtworzenia: `to_human/RAPORT_E21.html`. Dane: `logs/E21/bieg/`. Tylko symulacja, Mac, 0 USD. Robot dostaje położenie klocka z szumem, nie widzi go kamerą.

## Odpowiedź
**Werdykt CREATE: POTWIERDZONE, ale w wąskim znaczeniu.** Robot sam dodaje zmienną, gdy ta poprawia przewidywanie, i nie dodaje jej bez potrzeby. **Nie jest to jednak lepsze od stałej, dobrze wybranej liczby zmiennych** i nie daje wymaganego zysku w nowych zadaniach.

| test zapisany przed biegiem (przedziały 98,3%) | wynik | ocena |
|---|---|---|
| T1: błąd wobec robota bez osi, światy z 2 i 4 właściwościami (próg −5%) | −7,0% [−9,1; −4,9] | spełniony |
| T2: zbędne osie w światach bez ukrytych zmian (próg ≤ 10% żyć) | 0 z 48 | spełniony |
| T3: wobec najlepszej stałej liczby osi (2, wybrana po fakcie) | −0,2% [−1,4; +1,0] | **równoważny** |
| T4: sukces w nowych zadaniach wobec robota bez osi (próg +0,05) | +0,038 [+0,008; +0,071] | **niespełniony** |

**Skąd bierze się korzyść?** Z powściągliwości. W świecie stałym dwie zbędne osie psują przewidywanie o 13%, a CREATE ich nie tworzy. W światach z ukrytymi właściwościami jest odwrotnie: dwie stałe osie mają po 1000 pchnięć błąd o 4–5% mniejszy niż CREATE. Wynik średni zależy więc od tego, jak często świat jest stały.

---

## Siedem pytań

### 1. Czy robot sam wykrywa, że brakuje mu informacji?
**Częściowo.** Po 1000 pchnięć oś powstała w 18 z 24 żyć z dwiema właściwościami, w 16 z 24 z czterema i tylko w 6 z 24 z jednym nachyleniem. Nowego czynnika, który pojawia się w połowie życia, **nie wykrywa**: nowa oś w 25% żyć, w grupie kontrolnej też 25%.

### 2. Czy tworzy użyteczną reprezentację?
**Użyteczną tak, czytelną zwykle nie.** To, co robot stworzył po 4000 pchnięć:
- **dwie właściwości:** da się z niego odczytać nachylenie i napęd prawie tak dobrze jak z modelu, który je zna (0,78 wobec 0,79). Tylko 54% osi dotyczy głównie jednej właściwości, a w ostrzejszym teście (zmiana jednej rzeczy naraz) 15%;
- **cztery właściwości:** 0,41 wobec 0,62. Długości klocka robot nie znalazł wcale, a czystych osi jest 13%.

### 3. Czy wie, kiedy przestać?
**Tak, gdy nic się nie zmienia.** 0 zbędnych osi w 48 krótkich i 12 długich życiach. **Wyjątek zapisany z góry:** szum skorelowany w czasie zawsze bierze za właściwość świata (24 z 24 żyć, bez zysku w nowych światach).

### 4. Czy ta wiedza pomaga w nowych czynnościach?
**Trochę, poniżej progu.** Sukces pierwszej próby: wyrocznia 0,49, CREATE 0,46, jedna stała oś 0,44, regresja 0,44, bez osi 0,42, dwie stałe osie 0,39, cztery 0,37. Po 4000 pchnięć CREATE ma 0,51, dwie stałe osie 0,53, bez osi 0,46 (12 ziaren).

### 5. Czy jest wydajniejsze od prostych metod?
**Nie.**
- Kosztuje 3–4 razy więcej obliczeń niż dwie stałe osie, bo trzy modele uczą się równolegle (14–18 s wobec 4,6 s na życie).
- Liczba osi wybrana raz, po całym życiu, przewiduje lepiej: CREATE ma błąd o 2,8% [2,1; 3,7] większy.
- W zadaniach prosta regresja jest nieodróżnialna: +0,016 [−0,013; +0,046].
- **Przy 4000 pchnięć (drugorzędne)** CREATE jest lepszy od najlepszej stałej liczby o 4,3% [2,3; 6,2]. Cała ta przewaga pochodzi ze świata stałego. W działaniu jej nie ma: −0,017 [−0,049; +0,012] wobec dwóch osi.

### 6. Co robot odkrył, a co dostał od nas?
| odkrył sam | dostał od nas |
|---|---|
| że jakaś zmienna jest potrzebna i kiedy ją dodać | postać modelu: skutek = część wspólna + suma ukrytych wpływów |
| jak ta zmienna zmienia skutek pchnięcia | osiem cech opisujących pchnięcie |
| jej wartość w nowym świecie po kilku pchnięciach | założenie, że świat zmienia się rzadko i skokowo |
| | próg dowodu, minimalny zysk 2%, sufit 6 osi |
| | dokładne położenie klocka z szumem, planista i cele |

Nachylenie i długość klocka są „ukryte” tylko z naszego wyboru. Robot z kamerą mógłby je zobaczyć.

### 7. Czy jest tu oryginalny wkład?
**Skromny.** Nie znaleźliśmy pracy, która przyjmuje nową *ciągłą* zmienną w modelu ruchu robota przez zakład o przyszłe doświadczenia. Składniki są znane, a w E21 mechanizm nie wygrał z prostym wyborem stałej liczby. Zgodnie z warunkiem zapisanym w teorii (rozdział 7, punkt 1) to argument przeciw jego praktycznej wartości.

---

## Diagnostyka eksploracyjna (po wynikach głównych, niczego nie potwierdza)

### Dlaczego lepsze przewidywanie nie daje lepszego działania?
- **Planista wybiera ruchy, na których modele mylą się bardziej.** Dla dwóch osi błąd rośnie z 16,8 na ruchach losowych do 19,1 na wybranych, dla czterech z 17,3 do 20,2. Przewaga nad modelem bez osi znika.
- **Nie widać, żeby planista celował we własne błędy danego modelu.** Ten efekt jest nieodróżnialny od zera u wszystkich. Wybrane ruchy są po prostu trudniejsze.
- **Więcej osi nie poprawia kolejności planów**, a przy czterech lekko ją pogarsza.
- **Największa rezerwa jest w dokładności modelu na wybranych ruchach.** Gdy 16 najlepszych planów sprawdzono w kopii symulatora, sukces wzrósł z 0,39–0,50 do 0,67–0,71 u wszystkich, także bez osi. Robot takiej kopii nie ma, to górna granica.

### Dlaczego zmienne powstają tak późno?
- **Robot czeka na pewność, nie na informację.** Pierwsza oś pomaga w nowych światach już po ok. 150 pchnięciach. Zebranie dowodów trwa kolejne 310–370. Dla drugiej osi w długim życiu: 812 i 1636 pchnięć.
- **Łagodniejszy próg ma cenę.** Dziesięć razy łagodniejszy obniża błąd o 4,9% [3,5; 6,3], ale tworzy zbędne osie w 29% żyć bez ukrytych zmian. Pięć razy łagodniejszy: 3,3% [2,0; 4,7] i 8%.
- **Pierwsza zmienna nie przyspiesza następnej:** różnica +34 pchnięcia [−42; +112]. Nie widać też opóźnienia.

## Co się sprawdziło z moich przewidywań
Trafione: T1, T2, werdykt, WYBÓR lepszy od CREATE, oś przy szumie skorelowanym. Nietrafione: spodziewałem się raczej, że CREATE będzie gorszy od stałej liczby (dawałem 0,35), niż że będzie równoważny (0,30). W diagnostyce nie potwierdziło się, że planista wykorzystuje błędy modelu (dawałem 0,4–0,5) ani że każdy model myli się bardziej na wybranych ruchach (0,7).

## Ograniczenia
- Jeden kształt zadań (pchanie klocka), jedna symulacja, żadnego fizycznego robota.
- Test zapamiętywania po przerwie okazał się pusty: w żadnym życiu nie było jeszcze osi, którą można by zapomnieć.
- W budżecie 4000 był błąd techniczny: końcowy pomiar się nie wykonał i uzupełniono go z zapisanych modeli. Ostatnia nauka przypada na 3900. pchnięcie.
- Budżet 4000 to 12 ziaren i analiza drugorzędna.

## Wniosek
Robot potrafi ostrożnie dodać zmienną, ale ta ostrożność kosztuje go setki doświadczeń. Przy 1000 interakcji lepszym kierunkiem niż kolejne osie jest dokładność przewidywania na ruchach, które planista naprawdę wybiera. Zajmuje się tym E22.
