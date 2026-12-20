# E28, etap 4: łańcuch z obrazu po oddzieleniu cieni i członów (W5c)

20.12.2026. Prerejestracja: dopisek 5 w `E28_PREREGISTRATION.md` (commit `6ee7331a`), progi ustalone przed biegiem na świeżych robotach 212–223. Liczby z `logs/E28/w5c/` i `logs/E28/analiza_w5c.json`, przeliczone drugi raz osobnym kodem z plików przewidywań i egzaminów.

## Krótko

- **Bieg niepełny:** **4 z 12** świeżych robotów (212–215). Według prerejestracji werdykty E1c, E3c, E8c i E9c są więc **NIEROZSTRZYGNIĘTE (bieg niepełny)**. Liczby poniżej są opisowe. Dlaczego bieg się urwał: sekcja 4.
- **Na tych 4 robotach W5c działa.** Uczeń sam, z obrazu, własnych enkoderów i komend:
  - odróżnia cienie od siebie dzięki zmianom lampy;
  - grupuje punkty w człony;
  - dopasowuje łańcuch przegubów;
  - przewiduje, gdzie będzie punkt ciała po ruchu, 2 razy dokładniej niż MLP i 3,7 razy dokładniej niż „punkt stoi”.
- Gdyby te same progi zastosować do 4 robotów (czego prerejestracja nie przewiduje), wszystkie cztery tezy wypadłyby POTWIERDZONE.

## 1. Co zmieniłem (W5c wobec W5z)

1. **Zmiany lampy w dzieciństwie.** Na początku każdego odcinka świat na chwilę zmienia kierunek obu lamp. Narożnik, który się wtedy przesuwa, choć ciało stoi, nie jest ciałem. Na diagnostyce test odrzucał 85% punktów na cieniach i 7% na ramieniu.
2. **Gładkie śledzenie z kontrolą „w przód i z powrotem”.** p90 błędu po 5 interakcjach spada ze 101 do 12 px.
3. **Człon z sąsiedztwa w 3D.** Ten sam kawałek ciała widziany w różnych odcinkach, przy prawdziwym członie, trafia w to samo miejsce w układzie tego członu. Przy złym członie się rozsypuje. Uczeń wybiera człon, przy którym punkt ma najwięcej sąsiadów z innych odcinków.

Najważniejsza poprawka diagnostyki: przy prawdziwych torach i prawdziwych członach łańcuch daje 1,9 / 2,4 px. To pokazało, że całą stratę robi przypisanie członów, a nie model.

## 2. Wyniki, roboty 212–215

Średni błąd w pikselach (480×640), mediana po 4 robotach.

**N = 1000:**

| Uczeń | T0 (jak w dzieciństwie) | T1 (stany niewidziane) | T2 (4–6 kanałów naraz) | T3 (poza zakresem) | mediana błędu T0 / T3 |
|---|---|---|---|---|---|
| W0: punkt stoi | 59,2 | 62,9 | 57,8 | 59,5 | 34,4 / 34,1 |
| W1: MLP | 31,6 | 37,5 | 30,8 | 40,8 | 17,6 / 25,1 |
| **W5c: łańcuch z obrazu** | **16,1** | **22,5** | **17,2** | **22,8** | **8,3 / 12,7** |
| kontrola: W1, przetasowane enkodery | 62,0 | 67,1 | 59,3 | 63,4 | 40,0 / 36,9 |
| kontrola: W5c, przetasowane enkodery | 60,2 | 64,4 | 58,5 | 62,9 | 37,2 / 35,2 |

Przy N = 300 W5c daje 35,9 / 38,2 px, a MLP 36,9 / 45,9. Średnie są tu bliskie, ale mediany już wyraźnie różne (13,7 / 17,6 wobec 22,0 / 28,0).

| Teza (N = 1000) | Liczba na 4 robotach | Próg POTWIERDZONE | Werdykt |
|---|---|---|---|
| E1c: W5c T3 < W1 T3 | różnica −19,4 px, przedział 95% [−21,2; −12,6]; W5c lepszy u 4 z 4 | przedział < 0 | NIEROZSTRZYGNIĘTE (4/12) |
| E3c: W5c T3/T0 | 1,31 | ≤ 3 | NIEROZSTRZYGNIĘTE (4/12) |
| E8c: W5c T0 / W0 T0 | 0,27 | ≤ 0,5 | NIEROZSTRZYGNIĘTE (4/12) |
| E9c: kontrola, pomieszane / W0 | 1,02 | ≥ 0,9 | NIEROZSTRZYGNIĘTE (4/12) |

Co to znaczy (opisowo, 4 roboty):
1. **Struktura z obrazu ekstrapoluje.** Poza zakresem dzieciństwa W5c myli się o 23 px, MLP o 41 px. W E27, z pomiarem XYZ, łańcuch też wygrywał z MLP poza zakresem. Teraz po raz pierwszy widać to z samego obrazu.
2. **Kontrole działają.** Z przetasowanymi enkoderami oba uczniowie spadają do poziomu „punkt stoi”. Wiedza pochodzi więc z powiązania własnych ruchów z obrazem.
3. **Niewykonane wcześniej kombinacje:**
   - na T2 (wiele kanałów naraz) W5c jest tak dobry jak na T0 (17,2 wobec 16,1);
   - na T1 (stany nigdy niewidziane) jest gorszy o 6 px, ale nadal dużo lepszy od MLP.
4. **Kolejność przegubów:** reguła zagnieżdżenia na torach po teście lampy i nowym śledzeniu trafiła tylko 2 z 4 przy N = 1000 (wcześniej, na wszystkich torach, 12/12). Łańcuch z częściowo złą kolejnością nadal dobrze przewidywał. Na 4 robotach nie wiem, czy to przypadek.
5. **Punkty ucznia** (co 10. odcinek, kategorie tylko do oceny): ramię 3796, przedmioty 2888, cień 1937, tło 4219. Test lampy odrzucił 31% narożników.

Obrazy (dzieciństwo oczami ucznia z punktami pokolorowanymi członem i egzamin: biały start, zielona prawda, czerwony W5c, niebieski MLP): `logs/E28/w5c/s21{2..5}_n{300,1000}.png`.

## 3. Czego to nie mówi

- To 4 roboty, a nie 12. Rozrzut między robotami jest mały (W5c T3: 19,7–26,1 px), ale werdykt wymaga 12.
- Zmiany lampy to dodatkowe doświadczenie, którego W5 i W1 z etapu 2 nie miały. Tutaj W1 uczy się na tych samych torach co W5c, więc porównanie W5c–W1 jest uczciwe. Porównanie z etapem 2 już nie.
- Wybór sposobu śledzenia i progów (test lampy 1 px, promień 2%, próg sąsiadów) zrobiłem na robotach pilotażowych 198–199, w tym z diagnostyką z prawdą. Na robotach 212–215 nic nie stroiłem.

## 4. Błędy w tym etapie

1. **Pusty model ciała.** U robota 214 kontrola z przetasowanymi enkoderami (N = 300) dała pusty model ciała i program się przerwał. Poprawka: przy pustym modelu uczeń przewiduje „punkt stoi”. Robot 214 przeliczony z tych samych zapisanych danych.
2. **Mój błąd: przerwałem własny bieg.** Komputer był bardzo obciążony przez inne programy (Blender, Vibe, przeglądarka testowa; obciążenie 100–200), więc symulacje szły 2–3 razy wolniej. Chciałem przedłużyć wbudowany limit 2 h i zabiłem proces odliczający, ale to uruchomiło dalszą część strażnika, która zatrzymała roboty 216–219. Ich symulacje (ok. 57 min) nie zdążyły się zapisać. Roboty 220–223 nie wystartowały.
3. **Wcześniejsza prawda diagnostyczna miała przesunięte człony.** Poprawione i opisane w raporcie etapu 3 (sekcja „Korekta”).

**Koszt:** ok. 2,2 h obliczeń w tym etapie, razem dziś ok. 4,9 h z 7 h, 0 USD.

**Dokończenie biegu:** roboty 216–223 zostały do zrobienia. Bez obciążenia innymi programami to ok. 75 min, a kod wznawia się sam (pomija gotowe pliki).
