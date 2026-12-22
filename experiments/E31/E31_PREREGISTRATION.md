# E31: prerejestracja egzaminów (widzenie w pętli i pamięć relacji)

Zapisane 22.12.2026 przed jakimkolwiek wynikiem na robotach 236–247.

## Zgody i granice

- Zlecenie użytkownika z 22.12: E31, budżet 5 h, 0 USD, najwyżej 5 procesów, wyłącznie symulacja. Etap 1 (widzenie) najwyżej 2 h obliczeń. Etap 3 bez treningu.
- Zgoda na pobranie czterech gotowych modeli (BootsTAPIR, TAPNext++, CoTracker3, XFeat). Źródła i skróty: `logs/E31/modele_sha256.txt`. CoTracker3 ma licencję niekomercyjną (CC-BY-NC 4.0), pozostałe Apache 2.0.
- Jedyny trening: dzieciństwo nowych robotów (dane i W5c, dokładnie kod z E28.5), bo bez niego nie ma wariantów B–E na świeżych robotach.
- „5 procesów” liczę jako 5 zadań. Każde zadanie z symulatorem ma proces pomocniczy, który pracuje z nim na zmianę (jak w E28–E30).

## Dane

- **Strojenie:** roboty 198–199 i 212–219 (znane z E28–E30). Nie wchodzą do egzaminu.
- **Egzamin:** roboty 236–247, nigdy wcześniej nieużyte. Projekt E29 rezerwował je dla swojego etapu 2, który się nie odbył; jeśli kiedyś ruszy, potrzebuje innych robotów.
- Jedno życie = 10 okresów po 40 ruchów, bez zapowiedzi zmian: P0 dom, Z1–Z4 cztery zmiany (2 kamery, 2 napędy), R0 powrót do domu, R1 powrót do pierwszej zmiany, X1 niewidziana kombinacja widzianej kamery i widzianych napędów, X2 całkiem nowa kamera i napędy, U1 w domu ginie jeden napęd ramienia.
- Dwa zestawy celów (przesunięcia 60 i 160). Jednostką jest robot: średnia z zestawów.

## Część P: pamięć relacji, idealny pomiar położenia (uprzywilejowany, taki sam dla wszystkich)

| Wariant | Opis |
|---|---|
| A | klasyczne serwo (Kalman 2×6, ruchy próbne) |
| B | model W5c z kotwicą + serwo z E30 (`Wkotu`) |
| C | jednostki w dwóch poziomach, bez trwałej pamięci |
| D | + pamięć, przywoływana cała lista |
| E | + pamięć, każda jednostka (kanał poziomu 1, grupa poziomu 2) wybiera wspomnienie osobno |
| Dtas, Etas | kontrola: wspomnienia z przetasowanymi wagami |
| Dwyr | sufit, uprzywilejowany: ewaluator wskazuje chwilę zmiany i właściwe wspomnienie |

Równe budżety: 40 ruchów na okres dla każdego. Uczeń nie dostaje nazwy świata, chwili zmiany, numeru okresu, geometrii ani liczby światów. B–E mają to samo dzieciństwo; A go nie ma (różnica kosztu z góry: 1000 ruchów).

## Część W: widzenie w pętli (ustawienia zamrożone osobnym dopiskiem przed pierwszym biegiem części W)

Ten sam uczeń C, te same roboty i cele (przesunięcie 60), okresy Z1 i Z2 (jedna zmiana kamery, jedna napędów), życie zaczyna się od Z1. Prawdziwe położenie punktu podane raz, na starcie celu, tak samo wszystkim. Tylko klatki do bieżącej włącznie. Pomiar: idealny, `dis` (przepływ z E29, 36 klatek na ruch), `tapir512` (BootsTAPIR 512×512, 6 klatek), `tapir512+` (z samooceną).

## Miary

- **Główna:** cele naprawdę osiągnięte (≤ 10 px według prawdy) na okres 40 ruchów.
- **Dodatkowa:** błąd przewidzianego skutku w pierwszych 5 ruchach okresu, podzielony przez długość ruchu (zanim uczeń zobaczy skutek; pojedynczy błąd ucięty na 100 px).
- Bootstrap mediany różnic w parach po robocie, rng(0), 10 000, przedziały 99,6%. Najmniejszy ważny efekt: 0,5 celu na okres albo 10% błędu.

## Tezy

| Teza | Treść | Okresy | Przewidywanie |
|---|---|---|---|
| J1 | Jednostki w dwóch poziomach lepsze od serwa: C > A | Z1–U1 | tak |
| J2 | Lepsze od modelu z serwem z E30: C > B | Z1–U1 | tak |
| J3 | Lepsze od serwa po utracie napędu: C > A | U1 | tak |
| M1 | Przypominanie, cała lista: D > C | R0, R1 | niepewne, raczej nie |
| M2 | Przypominanie, wybór osobny: E > C | R0, R1 | niepewne, raczej nie |
| M3 | Mniejszy błąd na starcie znanego świata: E < C | R0, R1, 5 ruchów | tak |
| M4 | Wybór osobny lepszy od całej listy: E > D | X1, U1 | niepewne |
| M5 | Generalizacja na niewidzianą kombinację: błąd E < C | X1, 5 ruchów | niepewne |
| M6 | Szybsze uczenie całkiem nowego świata: E > C | X2 | nie |
| M7 | Liczy się treść wspomnień: E > Etas | R0, R1, X1 | niepewne |
| M8 | Pamięć nie szkodzi: E ≥ C | Z2–Z4, X2, U1 | tak |
| M9 | Sufit: nawet idealne przywołanie pomaga: Dwyr > C | R0, R1, X1, U1 | niepewne |
| W1 | Gotowy model poprawia sterowanie: C@tapir512+ > C@dis | Z1, Z2 | niepewne |
| W2 | Samoocena pomaga: C@tapir512+ > C@tapir512 | Z1, Z2 | tak |
| W3 | Widzenie wystarcza: C@tapir512+ ≥ idealny − 0,5 | Z1, Z2 | nie |

Rozdzielenie pojęć: **przypominanie** = R0, R1 (M1–M3), **generalizacja** = X1 przed nauką (M5), **przyspieszenie uczenia nowego** = X2 (M6). Zysku w R0 i R1 nie wolno opisać jako szybszego uczenia się.

Reguły werdyktów: funkcje `lepszy`, `niegorszy` (te same co w E30) i `mniejszy` w `e31_analiza.py`. ODRZUCONE tylko wtedy, gdy przedział wyklucza najmniejszy ważny efekt; brak przewagi bez tego to NIEROZSTRZYGNIĘTE.

## Kolejność i reguła czasu

1. Część P, zestaw celów 60, wszystkie roboty i warianty; robot rusza, gdy skończy się jego dzieciństwo.
2. Część W równolegle (najwyżej 2 zadania naraz).
3. Potem zestaw 160 części P albo część R (pamięć z obrazu, tylko opisowa; reguła startu w dopisku W).

Zestaw 160 wchodzi do analizy tylko wtedy, gdy jest pełny dla wszystkich robotów i wariantów. O zakończeniu decyduje wyłącznie zegar (koniec budżetu 12:56), nie wyniki. Jeśli dzieciństwa któregoś robota nie zdążą się policzyć, egzamin obejmuje roboty gotowe, w kolejności numerów; raport poda liczbę.

## Co pokazał pilotaż pamięci (roboty 198–199, 212–219, bez wartości dowodowej)

- Cele w 10 okresach, C / B / A: robot 198 72/48/29, 199 44/35/28, 212 50/42/33, 213 85/58/39.
- E wobec C: 198 76/72, 199 46/44, 213 83/85. Dwyr 198: 68. Zysku z pamięci w celach nie widać.
- Przy właściwym wspomnieniu błąd pierwszych 3 ruchów po powrocie znanej kamery spada (0,62 → 0,32 przy prawdziwych enkoderach, 4 roboty), ale po 3 ruchach uczenie od zera dogania pamięć. Stąd przewidywania „raczej nie” przy M1, M2 i M6.
- Ustawienia jednostek (zapominanie, rozrzut początkowy, próg, reszta) prawie nie zmieniały błędu; zostały wartości domyślne z kodu.

## Kontrole

- Każdy okres ma dokładnie 40 ruchów, każda para robot–wariant występuje raz.
- Najważniejsze liczby liczy drugi, osobno napisany kod.
- Kryteriów, wariantów ani ustawień nie zmieniam po starcie.
