# E30: prerejestracja egzaminu (śledzenie, rozkład serwa, kotwica modelu)

Zapisane 21.12.2026 przed jakimkolwiek wynikiem na robotach 212–235. Pilotaże i strojenie: tylko roboty 198–199.

## Zgody i granice

- Zlecenie użytkownika z 21.12: poprawić własne śledzenie, wyjaśnić przewagę serwa, teoria jednostki, bez treningu nowego mózgu, bez badania utraty napędu. Później: „planuj sobie eksperymenty też na noc”, „masz cała noc na eksperymenty”.
- 0 USD, najwyżej 5 procesów, bez fizycznego robota. Żadna sieć nie jest trenowana. Modele W5c są zamrożone (E28). Uczy się tylko filtr liniowy serwa w trakcie życia.

## Co pokazał pilotaż (198–199, bez wartości dowodowej)

- Dokładność pojedynczego ruchu: stare śledzenie (DIS) mediana 2,75 px i 68% pomiarów ≤ 5 px. Osiem innych metod: 2,5–4,3 px i 53–70%. **Dokładności nie udało się poprawić.** Kamera 90 klatek/s: 69–70%. Ponowne odnajdywanie punktu z zapamiętanego widoku i metoda „sztywna”: bez zysku.
- Samoocena działa: zgoda komisji ≥ 3 daje 87–96% dobrych pomiarów, zgoda < 1 tylko 14%.
- Zamrożony W5c po zmianie napędów przewiduje 28 px ruchu przy zerowej komendzie (robot 198).
- W tym samym regulatorze W5c z kotwicą i bez niej (robot 198): dom 11 i 11 celów, po zmianach napędów 9 i 7 wobec 0 i 0.

## Dane

- Roboty 212–235 (24), po jednym życiu na wariant. Światy i zmiany jak w E29 (te same roboty i zmiany, znane z E29). **Nowe są cele, pozy startowe i ruchy** (przesunięcie numeru okresu w generatorze celów: część D 30, część C 60, część T 90; E29 używało 0–8).
- Ograniczenie: roboty i ich zmiany nie są świeże, świeże są zadania. Modele W5c powstały w E28 bez wiedzy o tych celach.

## Części

**D. Serwo rozebrane na operacje.** Idealny pomiar punktu, 5 okresów po 40 ruchów (dom i cztery zmiany), 10 wariantów z `e30_serwo.py`.
**T. Śledzenie w pętli.** 3 okresy po 40 ruchów (dom, dwie pierwsze zmiany: jedna kamery, jedna napędów). Warianty: `stare`, `pew`, `stare+Wkotu`, `kom+Wkotu`, `pew+Wkotu`. Powrót do pewnej pozycji kosztuje ruch z budżetu.
**C. Rozkład na liczby.** `rozklad.py`: 20 póz na świat, 5 światów.

Miara główna: liczba celów naprawdę osiągniętych (≤ 10 px według prawdy) na okres 40 ruchów. Jednostka: robot. Bootstrap mediany różnic w parach, rng(0), 10 000 powtórzeń, przedziały 99,6% (12 tez). Najmniejszy ważny efekt: 0,5 celu na okres.

## Tezy

| Teza | Treść | Zakres | Przewidywanie |
|---|---|---|---|
| D1 | Zapominanie jest potrzebne: B > Bzap | po zmianach | tak |
| D2 | Same jednostki lokalne nie są gorsze od pełnego serwa: Bjedn ≥ B | po zmianach | tak |
| D3 | Wspólna suma jest potrzebna: Bjedn > Bhebb | po zmianach | tak |
| D4 | Patrzenie jest potrzebne: B > Bslepe | po zmianach | tak |
| D5 | Kotwica naprawia model po zmianie napędów: Wkot > Wabs | zmiany napędów | tak |
| D6 | Model z kotwicą i uczeniem serwa bije samo serwo: Wkotu > B | po zmianach | tak |
| T1 | Samoocena śledzenia pomaga serwu: pew > stare | 3 okresy | niepewne |
| T2 | Całość bez uprzywilejowania bije stare serwo ze śledzeniem: pew+Wkotu > stare | 3 okresy | tak |
| T3 | Mniej fałszywych „trafiłem”: udział u stare > pew | 3 okresy | tak |
| C1 | Stały błąd W5c po zmianie napędów > 10 px | napędy | tak |
| C2 | Kotwica zmniejsza błąd małego kroku (0,05) co najmniej o połowę | napędy | tak |
| C3 | Po zmianie kamery w ≥ 50% póz krok z W5c może zwiększać błąd (ρ ≥ 1) | kamera | niepewne |

Reguły werdyktu są w `e30_analiza.py` (funkcje `lepszy`, `niegorszy`): POTWIERDZONE, ODRZUCONE (przedział wyklucza najmniejszy ważny efekt), NIEROZSTRZYGNIĘTE. T3: ODRZUCONE, gdy przedział wyklucza różnicę 0,05.

Opisowo, bez werdyktu: `stare+Wkotu` i `kom+Wkotu` (oddzielają zysk z modelu od zysku z komisji i z samooceny), Wkot − B, Wkotu − Wkot, Bbezp, Bzamr, wyniki osobno dla domu, kamery i napędów.

## Kontrole

- Każdy okres ma dokładnie 40 ruchów; brak zduplikowanych i brakujących robotów; przerwane biegi wznawiane po okresie (część T) lub po wariancie (część D).
- Najważniejsze liczby liczy drugi kod: `sprawdzenie_e30.py`.
- Kryteriów, wariantów ani ustawień nie zmieniam po starcie. Brak przewagi nie oznacza automatycznie odrzucenia.

## Ustawienia zamrożone po pilotażu

- `krok0` = 40 px (pilotaż, 12 okresów na wariant: `pew` 1,08 i `pew+Wkotu` 2,42 celu na okres; przy 80 px 1,17 i 2,00).
- Pozostałe jak w kodzie: `zgoda` = 0,5, `promien` = 3 px, `krok_min` = 10 px, `skroc` = 0,5, `wydluz` = 1,5, szum pomiaru 25 / 8 / 4 / 2 px dla zgody < 1, 1–2, 2–3 i ≥ 3. Regulator i filtr serwa: HP z E29 bez zmian.
- Pilotaż dla porównania (cele na okres): `ideal` 3,33, `ideal+Wkotu` 5,25, `stare` 0,83, `wag` 0,83, `kom+Wkotu` 2,58. **`kom+Wkotu` (bez samooceny) wypadł nie gorzej niż `pew+Wkotu`**, więc zysk w T2 może pochodzić głównie z modelu. Rozdzielą to opisowo warianty `stare+Wkotu` i `kom+Wkotu`.
- Dwa ustawienia pilotażu (pB, pC) nie ruszyły przez błąd w kolejce i nie zostały powtórzone w wariancie `wag`.
- Skróty kodu: `FROZEN.sha256`.

