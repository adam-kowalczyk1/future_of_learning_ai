# E27: przegląd literatury

18 grudnia 2026. Dwa szczegółowe przeglądy (karty prac z oznaczeniem, co przeczytano): [ciało, zmiana ciała, wybór eksperymentów](notatki/lit_cialo.md) oraz [struktura praw, ekstrapolacja, pamięć](notatki/lit_struktura.md). Do tego [analiza pracy AOE i matematyka E27.6](notatki/e27_6_matematyka.md). Prace czytały modele pomocnicze; w pełnym tekście czytano m.in. Bongard 2006, Chen 2022, Hu 2025, Sturm 2009, Cully 2015, Schmidt i Lipson 2009, Xu i in. 2021 oraz Rainforth i in. 2023 (część).

## Co jest już rozwiązane

| Problem | Stan | Najważniejsze prace |
|---|---|---|
| Parametry **znanego** łańcucha kinematycznego z pomiarów | rozwiązane od dekad; z kilkudziesięciu póz | kalibracja: Hollerbach i Wampler 1996, Borm i Menq 1991 |
| Wybór póz najlepszych dla tych parametrów | rozwiązane (D-, A-optymalność, indeksy obserwowalności) | Borm i Menq 1991, Sun i Hollerbach 2008, Martinez-Cantin 2010 |
| Topologia ciała, gdy widać **każdą część** | w praktyce rozwiązane dla kilku części | Sturm 2009 (znaczniki 6D na każdej części) |
| Wybór ruchów rozstrzygających między modelami własnego ciała | pokazane, ale słabo: 43% poprawnych topologii wobec 23–27% przy ruchach losowych, 16 akcji, n = 30 | Bongard, Zykov, Lipson 2006 |
| Szybka adaptacja przez wybór z gotowej mapy zachowań | pokazane (mediana 8 prób) | Cully 2015 (bez diagnozy ciała) |
| Powrót do starego ciała po naprawie | pokazane tylko przy znacznikach na każdej części: 0,45 kroku wobec 16,5 przy nowej awarii | Sturm 2009 |

## Co jest otwarte

1. **Ekstrapolacja nie jest wprost testowana** w pracach o samomodelowaniu (Chen 2022 i Hu 2025 dzielą dane losowo z tej samej siatki). Teoria: sieć z ReLU poza danymi zachowuje się liniowo (Xu 2021). Ekstrapolacja jest możliwa tylko wtedy, gdy prawdziwy mechanizm należy do klasy modeli **i** dane rozróżniają wszystkie hipotezy, które poza danymi przewidują co innego.
2. **Topologia z samego efektora** (bez znaczników na każdej części) i to, czy model, który **sam** wybrał strukturę, ekstrapoluje.
3. **Lokalizacja zmiany i retencja starej wiedzy** w modelach uczonych, bez znaczników na każdej części.
4. **Uczciwe porównanie reguł wyboru eksperymentu** przy tym samym budżecie, w jednym środowisku.

## Ważne zastrzeżenia

- **„Odkrywanie ciała” przy podanym łańcuchu to kalibracja**, a nie odkrywanie anatomii. Hu 2025 podaje obroty dwóch pierwszych stawów, a mimo to bywa opisywane jako odkrywanie „bez wiedzy”.
- **Klasę modeli zawsze dostarcza człowiek:** operatory w regresji symbolicznej, graf w sieciach grafowych, postać równań, przestrzeń topologii u Bongarda. E27 też to robi (M4, M5).
- **Regresja symboliczna** (Schmidt i Lipson 2009) przy niepełnych danych znajdowała fałszywe proste prawa, a końcowe równanie wybierał człowiek z około 10 kandydatów. W E27 jej nie uruchamiam: M5 przeszukuje zamkniętą klasę łańcuchów, co jest jej odpowiednikiem dla kinematyki.
- **Post Alloy Robotics** (sieć IK, 20 mm w obszarze, +55 mm na 100 mm poza) nie został znaleziony. Nie cytuję tych liczb; mierzę to samo zjawisko sam.
- **Pamięć:** przy pełnej pamięci i jednym skoku obciążenie maleje jak 1/k (k nowych próbek); przy oknie W wariancja rośnie jak 1/W. Krótka pamięć wygrywa, gdy skok jest duży względem szumu. Jeśli stany wracają, lepsza jest pamięć z jawnym kontekstem (CAVIA, RMA). Wzory wyprowadził model pomocniczy; sprawdziłem je ręcznie dla modelu liniowego.
- **Wybór eksperymentu „pod decyzję”** to w teorii planowania eksperymentów optymalność c (Elfving 1952), a pod model ogólnie optymalność A lub I. Najlepszym eksperymentem dla decyzji bywa sama próba planu ([analiza E27.6](notatki/e27_6_matematyka.md)).

## Gdzie E27 może coś dodać (skromnie)

1. Prerejestrowane krzywe błędu w funkcji odległości od zbadanego obszaru dla modeli bez struktury, ze strukturą podaną i ze strukturą wybraną z danych.
2. Odsetek robotów, u których kolejność przegubów da się odtworzyć z samego czubka i enkoderów.
3. Wykrycie, diagnoza i retencja przy ośmiu rodzajach zmiany ciała, z kontrolą bez zmiany.
4. Porównanie siedmiu reguł wyboru eksperymentu przy tym samym budżecie.

Żadna z tych rzeczy nie jest nowym mechanizmem. To pomiary, których w przeczytanych pracach brakuje.
