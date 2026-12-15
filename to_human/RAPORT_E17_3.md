# Raport E17-3: czy jeden model opisuje naraz stary świat i stół 14°? (2026-12-15)

Bieg zatrzymany na polecenie użytkownika o 08:07. **Porównanie główne jest kompletne** (24 z 24 jednostek: ziarna 44–55, kwadrat i prostokąt). **Kontrola ORACLE ma 10 z 24 jednostek**, a wersja pierwotna (ze zjazdami) nie ruszyła poza pilotem. Prerejestracja: PREREG Iteracja 114 z dopiskiem 1. Wykresy: `to_human/RAPORT_E17_3.html`. Dane: `logs/E17/e173/`, analiza: `logs/E17/analiza_e173.json` i `analiza_e173_czesc_b.json`. Tylko symulacja, Mac, 0 USD.

## Decyzja
**Końcowej decyzji nie ma, bo kontrola ORACLE jest niepełna.** Pewne jest jedno: wariant „wspólny model wystarcza, brakuje tylko pamięci” odpada według zapisanego kryterium, bo wspólny model przekracza dopuszczalny błąd predykcji w obu światach. Częściowy wynik wskazuje na wariant „potrzebna informacja o świecie”.

Kryterium (zapisane przed biegiem, takie samo w obu światach): strata sukcesu względem specjalisty najwyżej 0,05 i wzrost błędu najwyżej 25%, z całym przedziałem 95%.

## Wynik główny (24 jednostki, różnica względem specjalisty danego świata)
| ramię | świat | sukces | Δ sukcesu | Δ błędu predykcji | stan |
|---|---|---|---|---|---|
| sekwencyjny (stary → stół) | stary | 0,679 | −0,123 [−0,166; −0,080] | +99% [+59; +151] | TRACI |
| sekwencyjny | stół 14° | 0,640 | +0,020 [+0,005; +0,035] | +3% [+1; +5] | OK |
| przemieszany | stary | 0,802 | +0,000 [−0,011; +0,011] | **+36% [+20; +54]** | TRACI (tylko błąd) |
| przemieszany | stół 14° | 0,624 | +0,004 [−0,010; +0,018] | **+29% [+15; +44]** | TRACI (tylko błąd) |

Specjaliści: sukces 0,801 na starym świecie i 0,620 na stole. W obcym świecie: specjalista starego na stole 0,575 (−0,045 [−0,063; −0,027]), specjalista stołu na starym 0,674 (−0,127 [−0,164; −0,090]).

- **Sukces:** wspólny model dorównuje specjalistom w obu światach. Sekwencyjny zapomina stary świat.
- **Błąd predykcji:** wspólny model jest wyraźnie gorszy od specjalistów w obu światach, a przy tym planiście nie widać tego w sukcesie.

## Skąd ta strata (analiza po fakcie, po 12 jednostek)
**Cała strata wspólnego modelu pochodzi z prostokąta.** Błąd wspólnego modelu względem specjalisty: kwadrat +0% i −2%, prostokąt **+84% i +69%** (stary świat i stół). Prostokąt ma tarcie 0,3, a pochylenie 14° odpowiada 0,25, więc klocek jest blisko zsuwania i te same pchnięcia dają inne skutki. Kwadrat ma tarcie 0,6 i prawie nie odczuwa pochylenia. Klocki różnią się też kształtem, masą i tempem uczenia, więc samo tarcie nie jest udowodnioną przyczyną.

## Kontrola ORACLE, wynik częściowy (10 z 24 jednostek, ziarna 44–48)
| ramię (te same 10 jednostek) | Δ błędu, stary | Δ błędu, stół | Δ sukcesu, stary | Δ sukcesu, stół |
|---|---|---|---|---|
| przemieszany | +33% [+10; +62] | +28% [+6; +55] | −0,006 | +0,015 |
| **ORACLE (zna prawdziwy świat)** | **−3% [−5; −1]** | **−1% [−4; +2]** | +0,017 | +0,046 |
| kontrola 9 wejść (stałe wejście) | +32% [+8; +62] | +26% [+5; +53] | +0,016 | +0,008 |

Identyfikator świata usuwa całą stratę błędu. Większa sieć bez tej informacji (5190 zamiast 5126 parametrów na sieć) nie pomaga. Przy 10 jednostkach to wskazówka, nie rozstrzygnięcie.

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
- 51 minut zegarowo, 5 procesów, do 1,2 GB na proces.

## Czego test nie rozstrzygnął
1. Czy identyfikator świata pomaga na pełnych 24 jednostkach (brakuje 14, ok. 10 minut).
2. Ile szkody z E17 zrobiły zjazdy, a ile samo uczenie (wersja pierwotna, ok. 1 godziny; pełniejsza odpowiedź wymaga powtórki adaptacji z E17 na poprawionych danych).
3. Czy większy błąd predykcji wspólnego modelu zaszkodzi w trudniejszym zadaniu. Tu sukces go nie pokazał.
4. Czy robot umiałby sam rozpoznać świat. ORACLE dostaje odpowiedź z zewnątrz.

## Następny krok
Dokończyć 14 jednostek kontroli ORACLE (ok. 10 minut). Jeśli wynik się utrzyma, zapisana reguła wskaże kierunek: sprawdzić, czy kontekst da się wywnioskować z kilku własnych pchnięć. Bramki nie stroję, E18 nie uruchomiłem.
