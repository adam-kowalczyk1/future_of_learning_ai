# Raport E17-3: czy jeden model opisuje naraz stary świat i stół 14°? (2026-12-15)

**Wszystkie 24 jednostki wersji głównej są kompletne** (ziarna 44–55, kwadrat i prostokąt), razem z kontrolą ORACLE. Bieg był zatrzymany na polecenie użytkownika o 08:07 i dokończony za jego zgodą o 08:46, bez zmian w kodzie treningu i kryteriach. Wersja pierwotna (ze zjazdami klocka w danych) nie została policzona poza pilotem. Prerejestracja: PREREG Iteracja 114 z dopiskiem 1. Wykresy: `to_human/RAPORT_E17_3.html`. Dane: `logs/E17/e173/`, analiza: `logs/E17/analiza_e173.json`. Tylko symulacja, Mac, 0 USD.

## Decyzja
**B: dopiero identyfikator świata pomaga.** Wspólny model bez tej informacji przekracza dopuszczalny błąd predykcji w obu światach. Ten sam trening z prawdziwym identyfikatorem świata mieści się w kryterium w obu, a sama większa sieć nie. Następne pytanie: czy kontekst da się wywnioskować z kilku własnych pchnięć.

**Zastrzeżenie:** decyzję rozstrzygnął błąd predykcji, nie sukces. Pod względem sukcesu wspólny model dorównuje specjalistom już bez identyfikatora, a ORACLE dodaje tylko ok. 0,02.

Kryterium (zapisane przed biegiem, takie samo w obu światach): strata sukcesu względem specjalisty najwyżej 0,05 i wzrost błędu najwyżej 25%, z całym przedziałem 95%.

## Wynik główny (24 jednostki, różnica względem specjalisty danego świata)
| ramię | świat | sukces | Δ sukcesu | Δ błędu predykcji | stan |
|---|---|---|---|---|---|
| sekwencyjny (stary → stół) | stary | 0,679 | −0,123 [−0,166; −0,080] | +99% [+59; +151] | TRACI |
| sekwencyjny | stół 14° | 0,640 | +0,020 [+0,005; +0,035] | +3% [+1; +5] | OK |
| przemieszany | stary | 0,802 | +0,000 [−0,011; +0,011] | **+36% [+20; +54]** | TRACI (tylko błąd) |
| przemieszany | stół 14° | 0,624 | +0,004 [−0,010; +0,018] | **+29% [+15; +44]** | TRACI (tylko błąd) |
| **ORACLE (zna prawdziwy świat)** | stary | 0,825 | +0,024 [+0,008; +0,039] | **−2% [−3; −1]** | OK |
| **ORACLE** | stół 14° | 0,645 | +0,025 [+0,010; +0,041] | **−1% [−3; +1]** | OK |
| kontrola 9 wejść (stałe wejście) | stary | 0,813 | +0,011 [−0,002; +0,025] | +35% [+19; +53] | TRACI (tylko błąd) |
| kontrola 9 wejść | stół 14° | 0,630 | +0,010 [−0,006; +0,025] | +28% [+14; +43] | TRACI (tylko błąd) |

Specjaliści: sukces 0,801 na starym świecie i 0,620 na stole. W obcym świecie: specjalista starego na stole 0,575 (−0,045 [−0,063; −0,027]), specjalista stołu na starym 0,674 (−0,127 [−0,164; −0,090]).

- **Sukces:** wspólny model dorównuje specjalistom w obu światach. Sekwencyjny zapomina stary świat.
- **Błąd predykcji:** wspólny model jest wyraźnie gorszy od specjalistów w obu światach, a przy tym planiście nie widać tego w sukcesie.

## Skąd ta strata (analiza po fakcie, po 12 jednostek)
**Cała strata wspólnego modelu pochodzi z prostokąta.** Błąd wspólnego modelu względem specjalisty: kwadrat +0% i −2%, prostokąt **+84% i +69%** (stary świat i stół). Prostokąt ma tarcie 0,3, a pochylenie 14° odpowiada 0,25, więc klocek jest blisko zsuwania i te same pchnięcia dają inne skutki. Kwadrat ma tarcie 0,6 i prawie nie odczuwa pochylenia. Klocki różnią się też kształtem, masą i tempem uczenia, więc samo tarcie nie jest udowodnioną przyczyną.

## Kontrola ORACLE (24 jednostki)
| ORACLE minus | Δ błędu, stary | Δ błędu, stół | Δ sukcesu, stary | Δ sukcesu, stół |
|---|---|---|---|---|
| przemieszany | −28% [−37; −18] | −23% [−31; −14] | +0,023 [+0,007; +0,040] | +0,021 [+0,006; +0,037] |
| kontrola 9 wejść | −27% [−37; −17] | −22% [−31; −13] | +0,012 [−0,004; +0,028] | +0,015 [−0,001; +0,030] |

Dodatkowe wejście zwiększa sieć z 5126 do 5190 parametrów (+1,2%). Kontrola z tą samą większą siecią, ale bez informacji, ma błąd jak zwykły wspólny model (−1% w obu światach). Pomaga więc informacja, nie rozmiar. U prostokąta, gdzie strata była największa, ORACLE schodzi z +84% i +69% do −3% i 0%.

ORACLE dostaje odpowiedź z zewnątrz. To górna granica tego, co mógłby dać kontekst, a nie umiejętność robota.

## Błąd danych, który podważa część wniosków z E16–E17
Na stole jest łata o losowym, często bardzo małym tarciu. Na pochylonym stole klocek zjeżdżał z niej po nieskończonym blacie symulatora na dziesiątki metrów, a te skutki wchodziły do nauki. W E17-2 było to **4,6% pchnięć na stole 14° i 3,6% na stole 7°, a 0 w czterech pozostałych światach**. Zjazdy są też w sondach stołu 10° (E17-0).

- W pilocie (1 ziarno × 2 klocki) specjalista stołu ze zjazdami w danych miał sukces 0,005. Po ograniczeniu skutku do 0,15 m miał 0,62.
- Wersja główna E17-3 używa tej poprawki. Ustaliłem ją po pilocie, a przed biegiem głównym. Wtedy też zaostrzyłem miarę błędu: liczy się na pchnięciach bez zjazdów.
- **Wniosek „uczenie szkodzi na stole” z E16 i E17-0/1/2 trzeba traktować jako niepewny**, dopóki nie powtórzymy go na poprawionych danych. Wyniki dla klocka, napędu, tarcia i rozmiaru nie mają tego błędu.

## Tylko 300 przejść ze stołu (drugorzędne, 24 jednostki)
Względem modelu, który stołu nie widział: trening przemieszany **poprawia** sukces na stole o +0,025 [+0,008; +0,042] i zachowuje stary świat (+0,001 [−0,017; +0,019]). Sekwencyjny pogarsza stół o −0,027 [−0,044; −0,008] i stary świat o −0,211 [−0,267; −0,157].

## Dane i koszt
- Przejścia w nauce na jednostkę: stary świat średnio 1999 (1996–2000), stół 1999 (1997–2000); zestaw drugorzędny 300 ze stołu.
- Sekwencyjny i przemieszany dostały te same prezentacje przykładów i po 48 000 kroków, różni je tylko kolejność. Specjaliści: 24 000 kroków; podwojenie kroków nie zmienia ich błędu (stary +0,1%, stół −0,2%).
- Ocena: 200 celów i 400 odłożonych pchnięć na świat.
- Ok. 61 minut zegarowo (51 + 10), 5 procesów, do 1,2 GB na proces.

## Czego test nie rozstrzygnął
1. Czy robot umie sam rozpoznać świat z własnych pchnięć.
2. Ile szkody z E17 zrobiły zjazdy klocka, a ile samo uczenie. Wymaga powtórki adaptacji z E17 na poprawionych danych.
3. Czy większy błąd predykcji zaszkodzi w trudniejszym zadaniu. Tu sukces prawie go nie pokazał.
4. Czy wniosek dotyczy innych zmian niż stół 14°. Przy tych dwóch klockach kontekst był potrzebny tylko prostokątowi.

## Następny krok
Według reguły: sprawdzić, czy kontekst (stary świat czy stół) da się wywnioskować z kilku własnych pchnięć. Test zrobiłbym głównie na prostokącie, bo tam jest co poprawiać, z kwadratem jako kontrolą, i na danych bez zjazdów. Wymaga osobnej zgody i prerejestracji. Bramki nie stroiłem, E18 nie uruchomiłem.
