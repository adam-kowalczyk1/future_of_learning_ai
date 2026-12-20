# E28, etap 3: próba naprawy łańcucha z obrazu (W5 → W5z)

20.12.2026, ok. 11:08–11:53 obliczeń. Liczby z `logs/E28/w5z/`. Wszystko na danych syntetycznych i robotach pilotażowych 198–199. Werdykty bez zmian (dopisek 4).

## Krótko

**W5 nie jest naprawiony.**
- **Na danych syntetycznych nowa wersja (W5z) działa.**
- **Na prawdziwym obrazie nie:** w pilotażu myli się mniej więcej tak samo jak MLP.

**Diagnostyka pokazała, gdzie leży problem:**
- sam model łańcucha i sposób przewidywania są dobre;
- psuje percepcja ucznia: tory, które zjeżdżają z ramienia, i cienie, które ruszają się razem z ramieniem;
- najbardziej psuje przypisanie punktów do członów.

Biegu głównego nie uruchomiłem.

## 1. Dane syntetyczne

Losowy łańcuch tej samej klasy, spójne „kije” punktów jako człony, prawdziwe enkodery robota 199, szum 0,5 px, 20% torów-śmieci. Plik: `logs/E28/w5z/syntetyka.json`.

| Łańcuch | T0: W5z / punkt stoi (mediana, px) | T3: W5z / punkt stoi |
|---|---|---|
| 1 | 3,4 / 29,8 | 6,3 / 54,5 |
| 2 | 4,2 / 26,8 | 5,0 / 27,1 |
| 3 | 5,2 / 39,4 | 4,5 / 46,3 |

Poprzednia wersja W5 nie przechodziła tego sprawdzenia. Zmiany:
- kolejność z reguły zagnieżdżenia;
- człon z danych, nie z naprzemiennego zgadywania;
- dopasowanie LBFGS z wielu startów.

## 2. Prawdziwy obraz, roboty pilotażowe

Średnie błędy w pikselach (T0 / T3), N = 1000. Pliki: `logs/E28/w5z/pilot/`.

| uczeń | robot 198 | robot 199 |
|---|---|---|
| W5z | 40,9 / 40,8 | 36,6 / 50,8 |
| MLP (W1) | 36,4 / 42,4 | 35,3 / 44,6 |
| punkt stoi | 61,4 / 58,5 | 58,0 / 63,5 |

Reguła zagnieżdżenia trafiła kolejność na obu robotach, a mimo to łańcuch nie wnosi nic ponad MLP.

## 3. Diagnostyka: co psuje

Robot 199, N = 300. Eksperymentator zna prawdziwe położenie i człon każdego punktu ucznia (wyłącznie do diagnozy). Pliki: `logs/E28/w5z/diagnoza/`.

Egzamin T0 / T3, mediana w pikselach:

| Co dostaje łańcuch | T0 / T3 |
|---|---|
| prawdziwe tory i prawdziwe człony (granica możliwości modelu) | **7,5 / 9,4** |
| tory ucznia, prawdziwe człony | 12,5 / 19,5 |
| tory ucznia, człony z reguły ucznia | 23,9 / 34,6 |
| dla porównania: punkt stoi | 26,0 / 32,2 |
| dla porównania: MLP, ten sam robot, N = 300 (pilotaż) | 21,6 / 35,0 |

Trzy przyczyny, od największej:
1. **Przypisanie punktów do członów.** Z członami z reguły ucznia błąd rośnie z 12,5 do 23,9 px. Punktów z „jednoznacznym” członem było 822, ale tylko 35% z nich leży na ramieniu, a człon ma dobry tylko 9%.
2. **Ruchome punkty, które nie są ciałem.** Tylko 38–46% punktów ruszających się razem z robotem leży na ramieniu. Reszta to głównie cienie ramienia na stole. Dla „rusza się, gdy ja się ruszam” cień wygląda jak ciało (wymóg 8). Nie jest jednak sztywny, więc psuje dopasowanie łańcucha.
3. **Śledzenie przez kilka interakcji.** Błąd na ramieniu (mediana / p90):

   | po interakcjach | 1 | 2 | 5 |
   |---|---|---|---|
   | śledzenie jak w e28b | 0,4 / 13 px | 2,9 / 43 px | 10,9 / 101 px |
   | przepływ wygładzony + kontrola „w przód i z powrotem” | 0,14 / 4,8 px | 0,8 / 8 px | 2,2 / 11,6 px |

   Lepsze śledzenie zachowuje jednak mniej punktów.

**Najlepsza wersja w pełni po stronie ucznia** (lepsze śledzenie + człony z danych): 16,9 / 21,5 px. Punkt stoi: 26,0 / 32,2. Plik: `logs/E28/w5z/diagnoza/proba.json`. To jeden robot i dane diagnostyczne, więc to sprawdzenie działania, a nie wynik do porównań.

Próby, które nie pomogły (zostają w plikach):
- kontrola „w przód i z powrotem” 1,5 px przy ostrym przepływie: wynik gorszy;
- człon z „marginesu” przy dopasowanym łańcuchu: wynik gorszy.

## 4. Co by to naprawiło (do decyzji, nie zrobione)

1. **Oddzielenie cieni od ciała, zanim powstanie łańcuch:**
   - zmiany lampy w dzieciństwie (jak zdarzenia świata w E28-A), bo cień się wtedy przesuwa, a ciało nie;
   - albo test sztywności grup punktów.
2. **Człony z grupowania ruchu zamiast z pojedynczych torów:** punkty, które zawsze ruszają się razem, to jeden człon (segmentacja ruchu).
3. **Lepsze śledzenie jako stała część ucznia:** przepływ wygładzony z kontrolą „w przód i z powrotem”.

Koszt etapu: ok. 45 min obliczeń. Razem dziś ok. 2 h 45 min z budżetu 7 h, 0 USD.

## Korekta (2026-12-20 12:49, zegar systemowy): błąd w prawdzie diagnostycznej

W diagnostyce z sekcji 3 prawdziwy człon punktu wyznaczałem przez numerowanie kolejnych id ciał MuJoCo od 1. Do ciał ramienia należy jednak podstawa (bez przegubu) oraz mocowanie kamery na chwytaku. Przez to wszystkie człony prawdy były przesunięte o 1, a szczęka chwytaka o 2.

Poprawne przypisanie:

| ciało | człon |
|---|---|
| podstawa | 0 |
| bark | 1 |
| ramię | 2 |
| przedramię | 3 |
| nadgarstek | 4 |
| chwytak i mocowanie kamery | 5 |
| szczęka | 6 |

Kod poprawki: `w5c.czlon_prawdziwy`. Przeliczenie z tych samych zapisanych danych: `experiments/E28/diagnoza_poprawka.py` → `logs/E28/w5c/diagnoza/poprawka.json`.

Poprawione liczby (robot 199, N = 300, mediana T0 / T3; punkt stoi 26,0 / 32,2):

| | śledzenie jak e28b | śledzenie gładkie + w przód i z powrotem |
|---|---|---|
| prawdziwe tory i prawdziwe człony | **1,9 / 2,4** (było błędnie 7,5 / 9,4) | 1,9 / 2,3 |
| tory ucznia, prawdziwe człony | 9,2 / 15,0 (było błędnie 12,5 / 19,5) | 6,6 / 7,5 |
| tory i człony ucznia | 20,0 / 27,0 | 16,3 / 23,9 |
| reguła członów: trafne wśród jednoznacznych torów ramienia | 51% (było błędnie 9%) | 76% |

Wniosek z sekcji 3 trzyma się, a nawet staje się wyraźniejszy:
- sam model łańcucha jest bardzo dobry;
- przy gładkim śledzeniu tory ucznia wystarczają;
- większość straty bierze się z przypisania członów.

Wyniki samego ucznia z sekcji 2 i z pliku `proba.json` nie zależały od prawdy i są bez zmian.
