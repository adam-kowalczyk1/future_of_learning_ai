# Dziennik badań: neuron dla rozwoju robota

Tor wyłącznie teoretyczny: bez symulacji, treningów ani uruchamiania kodu. Eksperymenty wykonuje zespół.

Oznaczenia: [W] wiedza, [M] wyprowadzenie własne, [H] hipoteza, [S] spekulacja.

## Iteracje

| Nr | Data | Pytanie | Plik |
|---|---|---|---|
| 1 | 2026-12-19 | Jak od zera zaprojektować neuron dla autonomicznego rozwoju robota? | [ITERACJA_01.md](ITERACJA_01.md) |

## Ustalenia

1. [M] Kinematyka szeregowego łańcucha obrotowego jest dokładnie wieloliniowa w (1, cos, sin) każdego kanału. Ta klasa nie zależy od kolejności, znaków ani przesunięć enkoderów. Do sprawdzenia w H0.
2. [M] W pudełku ±0,5 rad ta dokładna baza jest bardzo źle uwarunkowana: wzmocnienie szumu ~10⁴ dla składników wyższego rzędu. Do ekstrapolacji nie wystarcza dokładna klasa funkcji. Potrzebny jest związek grupowy: krzywizna wynika z generatora. Do sprawdzenia w H1.
3. [M] Mieszane drugie pochodne czubka wyznaczają kolejność przegubów:
   - ∂²p/∂qᵢ∂qⱼ = ωᵢ × Jⱼ, gdy i jest przed j;
   - oś ωᵢ = Jᵢ × Hᵢᵢ / |Jᵢ|².

   Daje to lokalną regułę O(n²) („kto obraca mój generator, ten jest przede mną”). Do sprawdzenia w H0 i H2.
4. [M] Wzmocnienie i opóźnienie napędu to amplituda i faza odpowiedzi na drganie. Demodulacja to zespolona reguła Hebba. Wiele kanałów można badać naraz w różnych częstotliwościach. Do sprawdzenia w H3.
5. [M] Zaskoczenie π|ε|² ma rozkład wykładniczy, gdy model jest poprawny. Próg fałszywych alarmów można więc ustalić analitycznie, pod warunkiem że precyzja zależy od rejonu. Do sprawdzenia w H4.
6. [W, E27] Przy dobrej strukturze wybór eksperymentów prawie nie ma znaczenia, a samo działanie jest najlepszym eksperymentem (R4 ODRZUCONE). Wysiłek należy więc wkładać w reprezentację, nie w ciekawość.

## Hipotezy

Status wszystkich: do sprawdzenia.

| Id | Treść w skrócie | Moja ocena |
|---|---|---|
| H0 | kontrola wyprowadzeń 3.1 i 3.3 na B0 | — |
| H1 | dokładna baza bez więzów grupy: T3 > 2 × M5 | 65% |
| H2 | kolejność z nawiasu Liego: ≥ 10/12 przy N = 300, ≥ 11/12 przy N = 1000 | 55% |
| H3 | drganie i demodulacja: wzmocnienie < 5%, opóźnienie < 0,05 s | 80% (masa 40%) |
| H4 | precyzja zależna od rejonu: fałszywe alarmy ≤ 2/12 | 60% |
| H5 | D-efektywność losowego gaworzenia dla łańcucha ≥ 0,7 | 60% |
| H6 | maska „ja” z kontyngencji fazy Gabora: IoU ≥ 0,7; cień wejdzie do maski | 50% / 75% |

## Odrzucone pomysły

| Pomysł | Powód |
|---|---|
| Skalarna jednostka typu ReLU jako podstawa | E27: MLP 72 mm na T3 wobec 4,9 mm struktury; nie ma związku między małymi a dużymi ruchami |
| Impulsy jako warunek konieczny | brak argumentu obliczeniowego; czas impulsu względem rytmu to jedna z realizacji fazy |
| Uczenie wszystkich wag przez perturbację | wariancja rośnie z liczbą parametrów (Werfel, Xie, Seung 2005); zostaje tylko dla nielicznych parametrów |
| Osobny moduł ciekawości jako główny motor eksperymentów | E27.3 (łańcuch) i E27.6 (R4 ODRZUCONE) |
| Pełny iloczyn tensorowy 3ⁿ jako model docelowy | eksploduje przy wielu przegubach i jest źle uwarunkowany w małym pudełku; zostaje jako narzędzie lokalne |

## Nierozwiązane problemy

1. Kontakt, chwyt, tarcie, ruchy nieodwracalne: to nie są grupy. Jednostka wykrywa awarię modelu, ale nie wie, co ją spowodowało.
2. Zawijanie fazy we wzroku przy dużych ruchach. Potrzebne wiele skal i schemat od zgrubnego do dokładnego.
3. Szum drugich pochodnych w regule kolejności przy obserwacji z kamery.
4. Precyzja przy powolnej zmianie: zmiana sama się ukrywa.
5. Masa, sprężystość i tłumienie wymagają wielu częstotliwości drgania.
6. Odróżnienie „moje ciało” od „spowodowane przeze mnie” (cień, popychany przedmiot).
7. Skąd jednostki iloczynowe (ramki) i jak ograniczyć liczbę prób łączenia.
8. Robot dostaje założenie o symetrii fizycznej (grupa), choć nie dostaje anatomii. Czy da się obejść bez żadnego założenia? Na razie nie widzę sposobu.

## Następny kierunek

Iteracja 2: organizacja sieci. Główne pytanie: czy drzewo ciała da się odkryć regułą z 3.3 na jednostkach wizualnych (fazy łat obrazu) zamiast na czubku S0? To jest most do E28.
