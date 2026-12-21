# E28, etap 5, komplet: W5c na 12 robotach, oficjalne werdykty

21.12.2026. Wersja na 8 robotach (`E28_ETAP5_RAPORT.md`) zostaje bez zmian. Jej pliki są w `logs/E28/w5c/etap5_8robotow/`.

## Krótko

- **Bieg:** roboty 220–223 dokończone z punktów kontrolnych tym samym kodem, za zgodą na dodatkowe 1,5 h obliczeń. Bieg trwał ok. 16 min (07:57–08:13), bez błędów, z odtworzeniem świata zgodnym bit w bit.
- **Werdykty:** komplet 12 z 12 robotów. Według progów z dopisku 5, bez zmian, **wszystkie cztery tezy są POTWIERDZONE.**
- **Wynik główny:** na stanach spoza dzieciństwa (T3) łańcuch z obrazu (W5c) myli się średnio o **23,0 px**, MLP o **40,3 px**, a „punkt stoi” o **59,6 px** (mediany po robotach). W5c jest lepszy od MLP u **12 z 12** robotów.
- **Zastrzeżenie, bez zmian od audytu:** MLP uczył się bez filtra lampy, W5c z filtrem. Teza E1c mówi więc: „łańcuch z filtrem lampy jest lepszy od MLP bez filtra”. Ile daje sam filtr, sprawdzi E28.5, część 1 (zaprojektowana, nieuruchomiona).

## 1. Oficjalne werdykty (N = 1000, 12 robotów, progi z dopisku 5)

| teza | wynik [przedział 95%] | próg POTWIERDZONE | werdykt |
|---|---|---|---|
| E1c: W5c T3 < MLP T3 | różnica −18,0 px [−20,8; −11,0], lepszy u 12/12 | przedział < 0 | **POTWIERDZONE** |
| E3c: T3 / T0 W5c | 1,31 [1,19; 1,42] | ≤ 3 | **POTWIERDZONE** |
| E8c: W5c T0 / punkt stoi T0 | 0,31 [0,26; 0,38] | ≤ 0,5 | **POTWIERDZONE** |
| E9c (kontrola): W5c z przetasowanymi enkoderami / punkt stoi | 1,01 [1,00; 1,03] | ≥ 0,9 | **POTWIERDZONE** |

- **Różnice W5c − MLP na T3, kolejno roboty 212–223 (px):** −18,5, −20,3, −21,2, −12,6, −14,0, −8,6, −17,5, −7,0, −32,0, −9,5, −18,7, −27,2.
- **Jak liczone:** przedziały to bootstrap mediany po robotach, rng(0), 10 000 losowań.
- **Niezależne sprawdzenie:** drugi kod (`sprawdzenie_w5c.py`) przelicza błędy z zapisanych przewidywań. Różnica z plikami wyników wynosi 0,0 px. Drugi bootstrap (rng(1), 20 000 losowań) daje ten sam przedział E1c.

## 2. Wszyscy uczniowie, wszystkie testy

Średni błąd robota w px, mediana po 12 robotach i przedział 95%. N = 1000 interakcji dzieciństwa.

| uczeń | T0 (jak w dzieciństwie) | T1 (stany niewidziane) | T2 (4–6 kanałów naraz) | T3 (spoza dzieciństwa) |
|---|---|---|---|---|
| W0: punkt stoi | 55,3 [53,5; 60,0] | 65,8 [56,2; 68,3] | 57,8 [54,5; 62,0] | 59,6 [58,5; 64,1] |
| W1: MLP | 30,2 [28,4; 32,8] | 33,8 [28,4; 48,3] | 30,2 [29,1; 32,3] | 40,3 [38,0; 42,8] |
| W1, enkodery przetasowane | 56,7 [55,2; 61,2] | 66,1 [57,2; 72,8] | 60,1 [56,1; 63,3] | 63,4 [60,3; 66,3] |
| **W5c: łańcuch z obrazu** | **16,8 [14,9; 22,0]** | **22,5 [15,2; 27,0]** | **17,8 [14,9; 20,7]** | **23,0 [20,0; 28,1]** |
| W5c, enkodery przetasowane | 56,5 [53,5; 60,4] | 65,8 [57,2; 69,8] | 58,3 [55,9; 61,4] | 63,7 [60,2; 67,7] |

**Przy N = 300** (opisowo, bez werdyktu):
- W5c T0 / T3: 26,7 / 31,4 px; MLP: 34,4 / 46,3 px.
- Różnica na T3: −11,4 px [−24,0; −3,1]. W5c jest lepszy u 10 z 12 robotów; u robotów 216 i 218 gorszy.

## 3. Rysunki: rzeczywiste obserwacje i przewidywania ucznia

- [`logs/E28/w5c/wynik_T0_T3.png`](../../logs/E28/w5c/wynik_T0_T3.png):
  - kropka to jeden robot, kreska to mediana;
  - W5c jest wyraźnie po lewej (mniejszy błąd) na T0 i T3;
  - obie kontrole z przetasowanymi enkoderami leżą przy „punkt stoi”.
- [`logs/E28/w5c/egzamin_T3.png`](../../logs/E28/w5c/egzamin_T3.png):
  - prawdziwe obrazy RGB widziane przez ucznia, test T3;
  - wiersze to najlepszy, środkowy i najgorszy robot W5c (220, 218, 217);
  - biała kropka to punkt na obrazie przed ruchem;
  - zielona to prawda po ruchu, niebieska to przewidywanie W5c, pomarańczowa to MLP.
  - U robota 217 (najgorszy) W5c przestrzela przy dużym ruchu przedramienia.
- **Pliki per robot:** `logs/E28/w5c/s<robot>_n1000.png` zawierają obrazy dzieciństwa, mapy kontrolowalności i błędy. Przewidywania każdego punktu są w `s<robot>_n1000_przewidywania.npz`.

## 4. Audyt na 12 robotach

Odpowiedzi na 9 pytań audytu z raportu na 8 robotach (`E28_ETAP5_RAPORT.md`, §3) pozostają w mocy, bo kod się nie zmienił. Poniżej liczby przeliczone na 12 robotach (`logs/E28/w5c/audyt.json`, `logs/E28/analiza_w5c.json`).

**Co uczeń wie i skąd**

| rodzaj wiedzy | co | 12 robotów |
|---|---|---|
| zaprogramowane | 6 przegubów obrotowych (jeden na kanał enkodera); kamera otworkowa ze środkiem w środku kadru; chwila zmiany lampy; reguła cienia ≥ 1 px; progi etykiet ruchu; reguła kolejności przez zagnieżdżenie | — |
| wyuczone | kolejność kanałów | trafiona 7/12 |
| wyuczone | ogniskowa | 349–1321 px wobec prawdziwej 416 |
| wyuczone | osie, skale kanałów, głębokości, przypisanie punktów do członów | — |
| z symulatora, tylko do oceny | punkty egzaminu z maski ramienia, kategorie punktów, prawdziwa kolejność i ogniskowa | uczeń ich nie widzi |

**Egzamin**
- Te same 300 punktów na test dla wszystkich uczniów; nic nie zostało odrzucone.
- W5c przewiduje ruch w 100% punktów: nie ma przewidywania „bez zmiany” z braku modelu.

**Ile punktów W5c trafia**
- Błąd < 10 px:

  | uczeń | T0 | T3 |
  |---|---|---|
  | W5c | 52% | 44% |
  | MLP | 36% | 28% |
  | punkt stoi | 30% | 26% |

- W5c jest lepszy od MLP na 73% pojedynczych punktów.

**Punkty trudne do śledzenia (gładkie, bez narożnika), T0 i T3 razem, pierwsze 6 stanów każdego testu**
- W5c 19,3 px, MLP 42,4 px (n = 164 punkty).
- Na punktach z narożnikiem: W5c 26,2 px, MLP 34,7 px.
- Odrzucanie trudnych punktów nie poprawia więc sztucznie wyniku W5c: na egzaminie żadnych punktów się nie odrzuca, a na gładkich W5c wypada lepiej niż średnio.

**Lejek punktów ucznia** (mediana po robotach, % wszystkich narożników)

| etap | % narożników |
|---|---|
| śledzone cały odcinek | 48,8 |
| po teście lampy | 68,6 |
| oba warunki | 35,1 |
| poruszone | 24,5 |
| użyte do dopasowania łańcucha | 2,9 |
| w modelu ciała | 9,8 (2,6–11,5) |

- Test lampy odrzucił 31,4% narożników.

**Co uczeń wybrał do śledzenia** (ocena prawdą, co 10. odcinek)

| kategoria | odsetek |
|---|---|
| ramię | 29,5% |
| przedmioty | 21,5% |
| cień | 14,8% |
| tło | 34,2% |

**Według prawdziwego członu (T3, mediana błędu w px)**

| człon | punkt stoi | MLP | W5c |
|---|---|---|---|
| 0 (podstawa) | 0 | 12,6 | 10,9 |
| 1 | 13,7 | 21,2 | 11,6 |
| 2 | 21,5 | 24,1 | 15,0 |
| 3 | 54,0 | 27,9 | 16,8 |
| 4 | 88,2 | 44,1 | 24,2 |
| 5 | 136,0 | 85,7 | 39,3 |
| 6 | 133,1 | 77,4 | 43,2 |

**Podstawa: przyczyna znaleziona w kodzie**
- `e28b.tory` bierze do nauki tylko tory, które poruszyły się o ≥ 1,5 px.
- `w5z.gestosc` przypisuje punkty wyłącznie członom 1–6. W modelu ciała nie ma więc ani jednego punktu nieruchomego: `k_hist[0] = 0` u wszystkich robotów.
- Punkt podstawy dostaje człon najbliższych punktów modelu, więc przewidywany jest jego ruch.
- Naprawę z testem, czy uczeń sam odkryje części nieruchome, opisuje E28.5, część 5.

## 5. Czego to nie mówi

- **Struktura czy filtr?** E1c nie odróżnia wpływu struktury łańcucha od wpływu filtra lampy, bo MLP nie dostał filtra. Rozstrzygnie to E28.5, część 1.
- **Geometria tylko spójna wewnętrznie:**
  - ogniskowa ucznia myli się nawet 3-krotnie;
  - skala całej sceny jest z obrazu nierozróżnialna;
  - nie wiadomo jeszcze, czy proporcje członów są prawdziwe (E28.5, część 2).
- **Tylko przewidywanie:** wynik dotyczy przewidywania ruchu punktów na obrazie, a nie sterowania. Czy model ciała pomaga osiągnąć cel wizualny, sprawdzi E28.5, część 3.
- **Warunki eksperymentu:**
  - tylko symulacja;
  - jedna stała kamera bez zniekształceń;
  - chwila zmiany lampy podana przez program (E28.5, część 4).

## 6. E28.5: projekt (nieuruchomiony)

Projekt jest w [E28_5_PROJEKT.md](E28_5_PROJEKT.md). Pięć części:
1. 4 ramiona: W5c i MLP, każdy z filtrem lampy i bez niego.
2. Geometria: ogniskowa a głębokość, proporcje członów, nierozróżnialne zestawy parametrów, nowa perspektywa po oszacowaniu położenia kamery.
3. Cel wizualny bez XYZ, porównany z MLP i z klasycznym serwem wizualnym.
4. Samodzielne wykrywanie zmiany lamp.
5. Odkrywanie nieruchomych części ciała.

**Koszt:** ok. 4,2 h obliczeń przy wolnym GPU (do ok. 10 h, gdy GPU zajmuje inny program), 0 USD, ≤ 5 procesów. Proponowany budżet to 4,5 h z twardym limitem. Najtańszy pierwszy krok, część 1 na już zapisanych danych 212–223, kosztuje ok. 0,4 h, ale da tylko wskazówkę poza werdyktem.

## 7. Przebieg i koszt

- 07:54: start zadania launchd (`logs/E28/w5c/bieg4.sh`, `pl.future.w5c4.plist`).
- 07:57:50: GPU < 40% przez 3 minuty, start biegu.
- 08:09: wszystkie 4 roboty mają 200/200 odcinków.
- 08:13:22: koniec. Strażnik limitu (90 min) wyłączony, zadanie launchd usunięte.
- Odtworzenie 133–136 odcinków na robota zgodne bit w bit, bez żadnego błędu w `bieg4.log`.
- **Koszt:** ok. 16 min biegu + kilka sekund analiz z dodatkowych 1,5 h. Łącznie w E28 ok. 7,1 h obliczeń, 0 USD. Inne programy nie były zamykane.
