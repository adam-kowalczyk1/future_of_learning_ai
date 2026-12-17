# FLOWER: czy porażki działają przyczynowo?

Noc 17/18 grudnia 2026. Wszystkie testy w trybie S (kredkę trzeba chwycić), 24 światy, 400 prób, ta sama metoda co w głównym biegu. Liczby: `logs/FLOWER/analiza.json`, `analiza2.json`, `mechanizm.json`.

## Odpowiedź

**Tak. Uczeń wykorzystuje treść własnych porażek, a nie tylko ich liczbę.** Gdy do pamięci trafia wynik innej, losowej próby, postęp znika do poziomu losu, choć liczba prób, ich wybór i model są te same. Liczy się jednak co innego, niż zakładałem: **przydaje się to, czego porażki uczą model o skutkach, a nie spis porażek ani rekord do pobicia.**

## Osiem pytań z polecenia

| Pytanie | Odpowiedź | Dowód |
|---|---|---|
| Czy wynik poprzedniej próby wpływa na następną? | **tak** | z przetasowanymi wynikami F spada z 0,145 do 0,593, czyli do poziomu losu (0,596) |
| Czy po usunięciu pamięci porażek postęp zanika? | **nie, jeśli zostaje model** | pamięć tylko 5 ostatnich prób: F 0,114 wobec 0,145 (różnica −0,031 [−0,11; 0,03]); F0 0,109 wobec 0,187 (p = 0,001). Wiedza z porażek siedzi w wagach modelu |
| Czy po podmianie wyniku zmienia działanie odpowiednio? | **tak, w sumie** | podmiana wyników niszczy naukę (wyżej). Pojedynczej podmiany „krok po kroku”, jak w E0, nie robiłem |
| Czy korzysta z częściowego sukcesu? | **tak** | gdy o celu wie tylko „udało się / nie”, F spada do 0,541 (los 0,596) |
| Czy zmienia strategię po wielokrotnej porażce? | **niepotrzebne** | wyjście z zastoju (F wobec F0) nic nie dało: +0,015 [−0,047; 0,078] |
| Czy unika jałowego powtarzania? | **nie** | prawie identyczna próba bez poprawy: F 33%, Z 38%, los 0%. Powtarzanie jest tu częścią nauki, nie błędem |
| Czy korzysta z doświadczeń przy innym celu? | **tak** | 100 prób na nowy rysunek: 0,201 z pamięcią wobec 0,479 od zera; z pamięcią przetasowaną 0,393 |
| Czy kompetencja działa przy nowej dynamice? | **częściowo** | inne silniki i progi: 0,403 z pamięcią wobec 0,557 od zera; sukcesów 0% |

## Co jest nośnikiem informacji

1. **Widoczność etapu pośredniego jest konieczna.** Zasłonięcie kredki (świat i ruchy te same, uczeń nie widzi jej położenia) zabiera F 0,352 punktu błędu. To potwierdza [teorię](THEORY_OF_INTENTION.md): porażka uczy tylko tyle, ile widać w niej spełnionych warunków.
2. **Stopniowany błąd celu jest konieczny.** Sama informacja „udało się / nie” zostawia ucznia na poziomie losu, bo sukcesów nie ma.
3. **Całkowite porażki nie są konieczne.** Usunięcie prób z pustą kartką (88% prób losowych!) nie zaszkodziło. Porażki uczą głównie wtedy, gdy częściowo się udało.
4. **Ważniejszy jest model lokalny niż ogólny** (hipoteza po fakcie, sprawdzana w FLOWER-3). Pamięć tylko ostatnich prób była nie gorsza albo lepsza.

## Wiedza i kompetencja rozchodzą się

| Uczeń | Błąd przewidywania ruchów rysujących | Najlepszy rysunek |
|---|---|---|
| B2 ciekawość | **0,31** | 0,413 |
| F zamiar + model | 0,87 | **0,145** |
| A los | 1,20 | 0,596 |

Ciekawość zbiera najlepszą wiedzę o tym, jak rysuje ręka, a nie osiąga zamiaru. Ta wiedza się jednak nie marnuje: przy nowym celu pamięć życia B2 pomaga tak samo jak pamięć życia F (0,216 i 0,201).

## Czego te testy nie pokazują

- Uczeń nie wybiera zamiaru sam. Zamiar podaje człowiek.
- Podział świata na rękę, kredkę i listek podał człowiek.
- Pierwszy ślad wszystkie metody znajdowały w podobnym czasie, głównie przypadkiem. Mechanizm pomaga **po** pierwszym częściowym sukcesie, a nie w jego znalezieniu. Wyjątek to tryb H: F0 znajdował pierwszy ślad po medianie 72,5 próby, los po 316.
