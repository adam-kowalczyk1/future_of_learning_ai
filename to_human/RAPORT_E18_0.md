# Raport E18-0: czy dźwięk mówi robotowi więcej niż ruch i obciążenie napędów? (16.12.2026)

Wszystkie 24 ziarna policzone, bez odstępstw od protokołu. Kryteria zapisano przed pomiarem (PREREG, Iteracja 118). Wykresy: `to_human/RAPORT_E18_0.html`. Dane: `logs/E18/pelny/`, analiza: `logs/E18/analiza_e180.json`, `logs/E18/odczyt_laczony.json`. Tylko symulacja, **dźwięk syntetyczny**, Mac, 0 USD.

## Odpowiedź
**Nie. W tej symulacji dźwięk nie pomaga, tylko szkodzi.** Po dodaniu dźwięku błąd przewidywania skutków pchnięć rośnie o 4–6%, w obu scenariuszach głośności. Wszystkie cztery testy: **ODRZUCONE**.

**Czy kolejne zmysły zmniejszają liczbę interakcji potrzebnych do poznania przedmiotu?**
- **Obciążenie napędów: trochę.** Jakość, którą sam ruch daje po 10 pchnięciach, robot z obciążeniem osiąga po ok. 7,6 [5,4; 9,6].
- **Dźwięk: nie.** Robot z dźwiękiem nie osiąga tej jakości nawet po 20 pchnięciach.

To nie dowodzi, że prawdziwy dźwięk jest bezużyteczny. Mówi, że przy takim dźwięku i tylu danych nie warto dokładać mikrofonu do obecnego systemu.

## Wyniki potwierdzające (średnio dla 1–5 interakcji, przedziały 98,75%)
Warunek wstępny spełniony: znajomość prawdziwego tarcia i masy zmniejsza błąd o 21,8% [19,0; 24,8], więc jest co odkrywać. Plus oznacza większy błąd, czyli gorzej.

| pytanie | głośność | wobec robota bez dźwięku | wobec większej sieci | wobec dźwięku pomieszanego | werdykt |
|---|---|---|---|---|---|
| dźwięk ponad ruch | słaby | +5,9% [+4,5; +7,4] | +5,6% [+4,2; +7,2] | −4,1% [−5,5; −2,8] | **ODRZUCONE** |
| dźwięk ponad ruch | silny | +4,2% [+2,9; +5,7] | +4,0% [+2,5; +5,5] | −5,3% [−6,9; −3,7] | **ODRZUCONE** |
| dźwięk ponad obciążenie | słaby | +5,1% [+4,0; +6,3] | +4,2% [+3,0; +5,4] | −2,5% [−3,5; −1,6] | **ODRZUCONE** |
| dźwięk ponad obciążenie | silny | +5,3% [+4,1; +6,4] | +4,4% [+3,1; +5,6] | −2,3% [−3,5; −1,1] | **ODRZUCONE** |

## Dlaczego dźwięk szkodzi?
Dwa wyniki razem dają prawdopodobne wyjaśnienie (to interpretacja, nie osobno sprawdzony mechanizm):
1. **Robot wykorzystuje trochę informacji z dźwięku:** właściwy dźwięk jest lepszy niż pomieszany o 2–5%.
2. **Koszt jest większy niż zysk:** dźwięk to 144 dodatkowe liczby na pchnięcie, a robot poznał tylko 100 przedmiotów. Uczy się przypadkowych zbieżności.

Sprawdziłem też, czy winny jest sam uczeń (eksploracyjnie). Prosty odczyt tarcia z etykietami, zupełnie inną metodą, **też nie zyskuje na dźwięku**, gdy ma już ruch i obciążenie: po 3 pchnięciach −0,02, po 5 −0,04 i −0,09 (miara R²). Jedyny ślad korzyści to pierwsze pchnięcie przy dźwięku „silnym”: +0,08 [−0,01; +0,17], niepewne. Dźwięk „silny” wnosi natomiast nieco informacji o masie po 3 pchnięciach: +0,12 [+0,04; +0,20], ale masa prawie nie wpływa na skutki pchnięć.

---

## Wyniki po kolejnych interakcjach
Błąd przewidywania na nowych przedmiotach, mniej = lepiej.

| robot ma | 0 | 1 | 2 | 3 | 5 | 10 | 20 |
|---|---|---|---|---|---|---|---|
| ruch | 0,570 | 0,542 | 0,520 | 0,511 | 0,497 | 0,482 | 0,472 |
| **ruch + obciążenie** | 0,572 | **0,529** | **0,507** | **0,501** | **0,489** | **0,475** | 0,468 |
| ruch + dźwięk słaby | 0,571 | 0,565 | 0,550 | 0,542 | 0,531 | 0,515 | 0,507 |
| ruch + dźwięk silny | 0,572 | 0,553 | 0,543 | 0,535 | 0,523 | 0,510 | 0,503 |
| wszystko, dźwięk słaby | 0,573 | 0,554 | 0,537 | 0,527 | 0,513 | 0,497 | 0,488 |
| wszystko, dźwięk silny | 0,573 | 0,551 | 0,536 | 0,529 | 0,515 | 0,502 | 0,494 |
| zna tarcie i masę | 0,446 | 0,446 | 0,446 | 0,446 | 0,446 | 0,446 | 0,446 |

Najwięcej daje samo patrzenie na skutki: po 20 pchnięciach robot z samym ruchem odrabia ok. 80% różnicy do robota, który zna tarcie i masę.

## Ile mówi każdy zmysł z osobna?
Korelacja odczytu z prawdziwą właściwością nowego przedmiotu (1 = idealnie). Odczyt uczony z etykietami, poza nauką robota.

| zmysł | tarcie po 1 | po 3 | po 5 | po 20 | masa po 20 |
|---|---|---|---|---|---|
| skutki ruchu | 0,36 | 0,55 | 0,61 | **0,81** | 0,25 |
| obciążenie jak w serwie | 0,31 | 0,50 | 0,56 | 0,72 | **0,43** |
| obciążenie idealne | 0,35 | 0,59 | 0,62 | 0,76 | 0,46 |
| dźwięk słaby | 0,07 | 0,29 | 0,36 | 0,47 | 0,26 |
| dźwięk silny | 0,35 | 0,41 | 0,43 | 0,59 | 0,36 |

Obciążenie i dźwięk mówią głównie to, co widać już w ruchu, dlatego dodają mało.

## Koszt
| | ruch | obciążenie | dźwięk |
|---|---|---|---|
| przetworzenie jednej obserwacji | 0,035 ms | 0,035 ms | **0,75 ms** |
| surowe dane z jednego pchnięcia | 48 B | 1,6 kB | **86,5 kB** |
| dodatkowe parametry (5 sieci) | 34 915 łącznie w bazie | +2 520 | +7 080 |

- **Cały system ze wszystkimi zmysłami:** 44 515 parametrów, 174 kB wag i 14,5 kB pamięci na 20 pchnięć. Bez dźwięku: 37 435 parametrów i 146 kB.
- **Czas:** odczytanie kontekstu zajmuje ok. 0,2 ms, a samo pchnięcie 2,7 s. Obliczenia nie są więc ograniczeniem, także z dźwiękiem.
- **Eksperyment:** 10 godzin procesora, do 0,6 GB pamięci na proces.

## Gdy jeden zmysł przestanie działać (eksploracyjne)
Brakujący sygnał zastąpiony średnią z nauki, średnio dla 1–5 interakcji:

| robot | traci | błąd wobec sprawnego | błąd wobec robota z samym ruchem |
|---|---|---|---|
| ruch + obciążenie | obciążenie | +12% | +10% |
| ruch + dźwięk | dźwięk | +10…12% | +16% |
| wszystko | obciążenie | +6…9% | +9…12% |
| wszystko | dźwięk | +4…7% | +7…10% |

Robot uczony z dodatkowym zmysłem i pozbawiony go jest **gorszy niż robot, który nigdy go nie miał**. Zmysły nie działają więc jako wzajemne zabezpieczenie. Naprawić to może nauka z losowo wyłączanymi zmysłami, czego nie sprawdzałem.

## Odporność na inny hałas i inną syntezę
Błąd robota ze wszystkimi zmysłami wobec robota bez dźwięku, w tych samych warunkach:

| zmiana tylko w teście | dźwięk słaby | dźwięk silny |
|---|---|---|
| hałas ×3 | **+22%** | **+25%** |
| hałas ×⅓ (ciszej niż w nauce) | **+25%** | **+22%** |
| inny mikrofon i stół | +13% | +11% |
| inna synteza | +8% | +6% |
| drugi scenariusz dźwięku | +7% | +8% |
| inne serwo | +5% | +5% |
| szum serwa ×3 | +5% | +5% |
| wszystko naraz | **+21%** | **+24%** |

Dźwięk szkodzi w każdych warunkach, a przy zmianie hałasu szkodzi kilka razy mocniej. Nawet cisza przeszkadza, bo jest inna niż w nauce.

## Obciążenie napędów
- **Pomaga mało, ale pewnie:** błąd −2,1% [−3,0; −1,2] wobec samego ruchu i −2,3% wobec większej sieci bez obciążenia.
- **Idealny pomiar dałby dwa razy więcej:** −4,3% [−5,4; −3,4], a jakość z 10 pchnięć po ok. 3,9 [3,2; 6,1].
- **Realizm:** odczyt naśladuje rejestr `Present_Load` serw STS3215 z SO-101: kroki 0,1%, ok. 60 odczytów na sekundę, tarcie przekładni i rozrzut między próbami. Parametry pochodzą z publicznych pomiarów cudzych serw. Pominięte są luz, temperatura i spadki napięcia. **Na naszym ramieniu tego nie sprawdzono**, więc na prawdziwym robocie zysk może być mniejszy.

## Budżet 1000 interakcji
Przy 1000 zamiast 2000 interakcji nauki:
- błąd rośnie o ok. 20% u wszystkich uczniów (z samym ruchem +20,6%);
- obciążenie nadal pomaga o 2,3% [1,7; 3,0];
- dźwięk nadal szkodzi o ok. 4%.

Dodatkowe zmysły **nie zastępują więc doświadczenia**. Podwojenie liczby interakcji daje ok. 8 razy więcej niż dodanie obciążenia.

## Co to znaczy dla robota
1. **Mikrofonu na razie nie dodawać** i nie kupować pod ten cel. Dźwięk zostaje poza E20.
2. **Obciążenie warto zapisywać,** bo serwa podają je za darmo, ale nie należy oczekiwać dużego zysku.
3. **Najtańszym i najlepszym zmysłem jest obserwacja skutków własnych ruchów.**

## Granice
- Dźwięk jest wymyślony z sił i prędkości symulatora. Zależność głośności od nacisku to założenie. Prawdziwy robot przechylający przedmioty w pudełku (Tilt-Bot, [arXiv 2007.01851](https://arxiv.org/abs/2007.01851)) zyskał na dźwięku: błąd spadł z 0,180 do 0,159. Tam nie porównano jednak dźwięku z obciążeniem napędów.
- Wynik dotyczy jednego sposobu nauki: małych sieci, stałej liczby kroków i 100 przedmiotów. Przy tysiącach przedmiotów koszt dodatkowych liczb mógłby zniknąć.
- Przedmioty różniły się tylko tarciem i masą. Dźwięk może być cenniejszy tam, gdzie ruch nic nie mówi, np. przy rozpoznawaniu materiału albo zawartości.

## Przewidywania a wynik
Bramka (0,85): trafione. T2 ODRZUCONE (po pilocie 0,85 i 0,8): trafione. Obciążenie lepsze niż sam ruch (0,5): zaszło. Dźwięk szkodliwy przy wszystkich zmianach naraz (0,6): trafione. Idealne obciążenie wyraźnie lepsze od realistycznego (0,6): trafione.
