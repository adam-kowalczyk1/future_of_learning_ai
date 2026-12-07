# Podsumowanie dla człowieka — stan na 2026-12-07 04:43 UTC

## Pomiary na laptopie (gałąź pomiary-lokalne): E2 i E1 POTWIERDZONE (zawężone po przeglądzie), E3 NIEROZSTRZYGNIĘTE, E4 ODRZUCONE, E5 POTWIERDZONE (po dokładce), E5b ODRZUCONE

- **E2 (Iteracja 91) — POTWIERDZONE.** Gdy szybka korekta liczy się przy napędzie na świeżym odczycie, opóźnienie szkodzi 5–6 razy mniej: przyrost kosztu na krok opóźnienia 0,0071 (para przy napędzie) wobec 0,0338 (jeden model tej samej wielkości) i 0,0429 (ta sama para w komputerze); 12 ziaren, p = 1/4096. To wynik o **miejscu pętli**, nie o dwóch uczących się modelach: szybka część pary to ręcznie zapisane prawo, a dostrojona klasyka przy napędzie ma prawie ten sam przyrost (0,0078). SO-ARM100 (tylko klasyka): 0,0037 wobec 0,0228. Analiza dodatkowa (niezarejestrowana): klasyka celowała w położenie celu z chwili wysłania polecenia; po poprawce klasyka przy napędzie ma na ruchomym celu koszt 0,084 wobec 0,081 pary — praktycznie remis (wynik niezarejestrowany). Raport: `to_human/RAPORT_E2.md`.
- **E1 (Iteracja 92) — POTWIERDZONE, ale węższe.** Model ciała z 50 epizodów swobodnego ruchu daje **lepszy start** na nowym zadaniu po usterce (kryterium w 29 z 36 przypadków; od zera 1, klasyka 2, kontrola 0; po ziarnach 12/12, p = 1/4096). **Nie** pokazuje szybszego uczenia się po usterce: przez 20 prób poprawia się tyle samo co klasyka. Klasyka nie miała w swoim wzorze osobnego wzmocnienia stawu ani martwej strefy, a co ważniejsze celowała w położenie celu sprzed 50 ms. **Dokładka 96a: przewagi nad dobrą klasyką nie ma** — klasyka z celem z chwili przyłożenia i poprawną budową usterek osiąga kryterium od razu w 36/36 (model ciała 29/36) i kończy z niższym kosztem. Z E1 zostaje lepszy start niż przy nauce od zera. Raport: `to_human/RAPORT_E1.md`.
- **E5 (Iteracja 94) + dokładka 96c — POTWIERDZONE.** Planista co 100 ms przy szybkiej korekcie przy napędzie traci ok. 1%, także gdy wykonawca zna cel tylko z chwili planowania (+1,4%); jeden model przy tej samej liczbie wywołań sieci traci 36%. Granica między 100 a 250 ms (250 ms: +18,5%, 1 s: ×3); przewaga pary rośnie z rzadkością planisty (0,66 → 0,48 → 0,30, p = 1/4096). Raport: `to_human/RAPORT_E5.md`.
- **E5b (Iteracja 97) — ODRZUCONE.** Trening planisty i wykonawcy razem z pełnym gradientem nie bije osobnego ani z odciętym gradientem (różnice 1–12%); za to tworzy prywatne łącze — zamiana partnera psuje parę 3–12 razy (osobno i z odciętym gradientem: ×1,0). Przy planie co 1 s wszystkie pary biją klasykę o 12–33%. Raport: `to_human/RAPORT_E5b.md`.
- **E3 (Iteracja 93) — NIEROZSTRZYGNIĘTE.** Zmiana geometrii to domena klasyki (od razu 12/12). Wśród uczonych: zapis względny nie zauważa przesunięcia podstawy, komórki miejsca najlepiej radzą sobie w nowym rejonie (o 3,5 próby mniej niż XY, p = 0,004). Teza o zapisie dwupiętrowym nie przeszła (słabszy silnik: p = 0,062). Dokładka 96b (12 ziaren): bez prób w nowym rejonie komórki miejsca są lepsze od równie płynnego kodu bez lokalności (0,026 wobec 0,042, p = 0,011), po 10 próbach różnica nieistotna — lokalność daje głównie lepszy start. Raport: `to_human/RAPORT_E3.md`.
- **E4 (Iteracja 95) — ODRZUCONE.** Zmienność w treningu pomaga po usterce z tej samej rodziny (dłuższe opóźnienie −33%, słabszy silnik −3%), ale nie przez „czytanie ciała” z historii — historia pomieszana w czasie działa tak samo. Sonda wnętrza sieci nie przewiduje kosztu po usterce (ρ = −0,06). Raport: `to_human/RAPORT_E4.md`.
- **Otwarte pytania:** szybsze uczenie się po awarii; szczególna rola komórek miejsca; czy sieć używa wiedzy o sile silnika; jak rzadko może działać planista.
- **Lekcje techniczne:** procesy z aplikacji Claude są dławione do ok. 5% rdzenia, gdy okno jest schowane — długie biegi idą przez launchd; tempo uczenia wybrane na krótkim treningu potrafi się rozjechać na długim (E3); miara „liczba prób” ma efekt podłogi, gdy model ma dokładną budowę (E2) — zawsze obok miara bez progu; gdy kilka zmian dzieli te same ziarna, test licz po ziarnach.

*Uwaga o godzinach: w zapiskach z 3 grudnia od ok. 08:00 godziny w nagłówkach szacowałem zamiast odczytywać z zegara i odjechały do przodu nawet o 3 godziny. Kolejność i treść są poprawne; wiarygodne czasy są w historii commitów.*

## Robotyka: przegląd literatury i tezy (2026-12-04 23:44 UTC)

- **Zmiana kierunku na Twoje polecenie:** robotyka jest wątkiem głównym; najpierw literatura i tezy, potem testy. Niczego nie uruchamiałem w symulacji.
- **Raport:** `reports/Tani trening robotów mapa i tezy.md` — mapa dziedziny, słownik pojęć, ocena naszego wyniku, 23 tezy uporządkowane od biologii, kierunki odradzane, ograniczenia. Notatki z 14 wątków czytania (9 o robotyce, 5 o tym, jak uczą się ludzie i zwierzęta) są w `research_notes/Tani trening robotów mapa i tezy/`.
- **Nasz wynik z rusztowaniem PD jest częściowo znany i może nie dotyczyć prawdziwego serwa.** W naszej symulacji regulator PD jest opóźniony razem z siecią; w serwie hobbystycznym pętla działa wewnątrz serwa, przed opóźnieniem. Na prawdziwym ramieniu znak efektu może być odwrotny (teza T1).
- **Największa luka:** nikt nie opublikował uczenia od zera bezpośrednio na ramieniu klasy SO-100 / SO-101 / Koch ani pomiaru, jak wyuczone sterowanie znosi tam zmianę dynamiki.
- **Główna myśl z biologii:** szybka stabilizacja siedzi przy „mięśniu” (u nas: w serwie), a wolny ośrodek wysyła rzadkie nastawy z wyprzedzeniem. Pytanie badawcze brzmi więc: co i jak często wysyłać do serwa, a nie: jak zbudować drugą pętlę w komputerze.
- **Do Twojej decyzji:** które tezy testować. Najtańsze: T21 i częściowo T2 na już zapisanych wynikach; potem T1.
- **Zastrzeżenia:** większość źródeł czytana we fragmentach lub ze streszczeń; wiele prac z 2026 r. to nierecenzowane preprinty; „nie znalazłem” często opiera się na jednym–dwóch zapytaniach.

## Runda: pytania, integracja, myślenie, VLA (2026-12-05 14:04 UTC)

- **Raport:** `reports/Pytania integracja i myślenie.md` — co już istnieje dla Twoich pomysłów T24–T31, stan modeli VLA, siedem tez scalonych z dwóch niezależnych syntez, kierunki odradzane, poprawki do poprzedniego raportu.
- **Główny wniosek:** robot uczy się w kilku próbach tylko wtedy, gdy wcześniej ktoś zapłacił za wiedzę o rodzinie możliwych zmian, a każda próba niesie dużo informacji o tym, co się zmieniło. Mechanizmy z Twoich pomysłów prawie zawsze już istnieją; brakuje pomiaru „ile prób po zmianie wobec ucznia bez mechanizmu i wobec taniej klasyki”.
- **Pomiary u Ciebie:** prompt `to_human/PROMPT_POMIARY_LOKALNE.md` i skill `pomiar-adaptacji-robota`; pierwszy eksperyment E2.

## Iteracja 90 — nierozstrzygnięte (2026-12-05 09:53 UTC)

- Pytanie: czy różnica „pułapki gotowej podpowiedzi” dalej rośnie przy 18 000 kroków małego modelu. Na jednym pełnym seedzie wyszło 0,102 bita/bajt — między zapisanymi z góry progami (0,07 i 0,12).
- Co widać: różnica przestaje rosnąć po ok. 6000 kroków i się nie zamyka (0,100 / 0,121 / 0,120 / 0,105 / 0,101 / 0,102 co 3000 kroków).
- Drugi seed jest niepełny: kontener był czterokrotnie zamrażany w trakcie godzinnych biegów. W tle nic się już nie liczy.

## Po przeprowadzce (2026-12-03 19:00 UTC)

- **Maszyna docelowa nie ma karty graficznej.** To kontener chmurowy: 4 rdzenie, 15 GiB RAM, torch 2.15 na CPU; znika po bezczynności, trwałe jest tylko repozytorium.
- **Iteracja 88 (test skali 25 M parametrów) nadal bez wyniku i tutaj niewykonalna:** ok. 4,8 s na krok, czyli ponad 80 godzin na jeden seed. Potrzebna maszyna z GPU; pakiet `deploy/prior_order/run.sh` i progi czekają bez zmian.
- **Iteracja 89 — potwierdzone (pomiar kontrolny):** „pułapka gotowej podpowiedzi” z Iteracji 59 odtwarza się na innym procesorze i innej wersji torch. Różnica między podpowiedzią od kroku 0 a włączaną później: 0,0836 bita/bajt (laptop: 0,0808), trzy seedy w pełni rozdzielone; średnie ramion odbiegają od laptopa najwyżej o 0,006.
- **Środowisko:** dane pobrane i zgodne z sumami kontrolnymi, 87 testów przechodzi. Liczba odniesienia „2,0409” w `MASTER_PROMPT.md` dotyczyła innego korpusu — poprawione.

## Przeprowadzka na serwer (17:45)

- **Repozytorium:** `https://github.com/adam-kowalczyk1/future_of_learning_ai` (prywatne) — cała historia, kod, surowe logi i wszystkie zapiski; bez katalogu `data/`.
- **Prompt dla następnego agenta:** `MASTER_PROMPT.md`. **Jak uruchomić na serwerze:** `README.md` (cztery komendy; dane publiczne pobiera `scripts/fetch_data.sh`).
- **Sprawdzone:** świeży klon + pobranie danych + testy przechodzą na tym laptopie. **Niesprawdzone:** Linux i karta CUDA — kod nigdy nie był na nich uruchamiany.
- **Iteracja 88 nie ma wyniku.** Test skali „pułapki gotowej podpowiedzi” (25 M parametrów) doszedł do połowy pierwszego z trzech biegów; laptop zasnął ok. 13:20–13:30 i uruchomił się ponownie o 14:17, a bieg tego nie przeżył. Do policzenia na serwerze w mocniejszej wersji (3 seedy zamiast jednego).
- **Do skopiowania ręcznie, jeśli mają być powtarzane stare iteracje:** `data/corpus.bin`, `data/code.bin`, `data/ckpt68/` (komenda `rsync` w `README.md`).

**W 30 sekund:** od 15:10 (2 grudnia) pętla szuka rzeczy nowych i każdą hipotezę najpierw sprawdza w literaturze; nadal nie ma niczego na miarę „przełomu”. Najnowszy potwierdzony wynik pochodzi z robotyki w symulacji (Iteracje 81–86): stałe rusztowanie z regulatora PD wokół uczonej polityki przyspiesza naukę na początku, ale nie poprawia jakości końcowej, a poza zakresem fizyki z treningu zostawia politykę gorszą o 6–9% (cztery niezależne pomiary po 12 seedów). Arena gramatyczna (72–80) jest zamknięta dla metod liczonych w minutach: wszystko kończy przy 58–61%. Pakiet do sprawdzenia „pułapki gotowej podpowiedzi” poza laptopem nadal czeka na Twoją decyzję.

## Robotyka w symulacji: rusztowanie PD przyspiesza naukę, ale kosztuje odporność (Iteracje 81–86)

Ramię o dwóch stawach sterowane momentem, wyłącznie symulacja. Polityka uczona przez różniczkowalny symulator z losowaną fizyką. Porównanie: sama sieć wobec tej samej sieci dodanej do dostrojonego regulatora PD; po 12 seedów. Koszt: niżej = lepiej.

| Kroki treningu | W zakresie treningowym (sieć / PD + sieć) | Poza zakresem fizyki (sieć / PD + sieć) | Różnica poza zakresem |
|---|---|---|---|
| 150 | 0,126 / 0,114 | 0,198 / 0,199 | 0% |
| 600 | 0,1126 / 0,1105 | 0,188 / 0,205 | +9,1% (p = 0,0001) |
| 1200 | 0,1104 / 0,1094 | 0,191 / 0,204 | +7,1% (p = 0,002) |
| 2400 | 0,1089 / 0,1092 | 0,185 / 0,195 | +5,7% (p = 0,034) |

- **Co potwierdzone (Iteracje 83, 84, 86 — trzy rozłączne zestawy seedów przy 600 krokach: +6,4%, +7,3%, +9,1%; oraz 2400 kroków):** rusztowanie PD daje szybki start, ale po dłuższym treningu w zakresie jest remis, a poza zakresem fizyki rusztowanie pozostaje gorsze.
- **Gdzie powstaje strata (Iteracja 84, zaplanowana siatka):** tylko przy długim opóźnieniu sterowania połączonym z małym tarciem lepkim (+14% przy 600 krokach, +8,5% przy 2400). W pozostałych kombinacjach rusztowanie jest przy 600 krokach lepsze o 2–5%.
- **Kolejność:** człon PD włączany dopiero w połowie treningu odzyskał przy 600 krokach około jednej trzeciej straty (na granicy istotności). Przy 2400 krokach (Iteracja 87) późne włączenie odzyskało około połowy straty, ale nieistotnie statystycznie (−2,95%, p = 0,18) — nierozstrzygnięte.
- **Czego NIE wolno z tego wyprowadzać (Iteracja 85, odrzucona):** między seedami przy 600 krokach biegi lepsze w zakresie są gorsze poza nim (r = −0,85), ale to nie jest wymiana, którą steruje długość treningu — dłuższy trening poprawia jedno i drugie, a przy 2400 krokach ta korelacja znika.
- **Iteracja 81 (odrzucona):** po 10% treningu nie da się przewidzieć, która struktura regulatora będzie najlepsza po pełnym treningu.
- **Ograniczenia:** jedno ramię, jeden symulator, efekt kilku procent, strata maleje z treningiem (nie wiem, czy nie zniknie przy jeszcze dłuższym), nic na sprzęcie. Że stałe wzmocnienie źle znosi opóźnienie przy małym tłumieniu, to klasyka sterowania; nowe jest tylko to, że uczona reszta tego nie naprawia, a sama sieć uczona tym samym budżetem kończy lepiej.

## Główny wynik: gotowa podpowiedź od pierwszego kroku to pułapka (Iteracje 59–68)

Sieć dostaje na wyjściu poprawne statystyki zliczeń n-gramów. Jeśli ma je od pierwszego kroku, kończy trwale gorsza niż wtedy, gdy dostaje je po kilkuset krokach samodzielnej nauki. Wszystkie porównania przy równej liczbie kroków, po 3 seedy, seedy rozdzielone.

**Skalowanie** (bity na bajt; „od początku / później”, w nawiasie różnica):

| Model | 2000 kroków | 6000 kroków |
|---|---|---|
| mały (d = 96) | 2,048 / 1,967 (0,081) | 1,993 / 1,853 (0,140) |
| 5× większy (d = 240) | 2,035 / 1,859 (0,177) | 1,954 / 1,735 (0,219) |

Różnica rośnie z rozmiarem modelu i z długością treningu. Model „od początku” bywa gorszy nawet od sieci, która statystyk w ogóle nie dostała (przy d = 240 po 2000 kroków: 2,035 wobec 1,902).

**Co sprawdziłem, żeby to obalić:**

| Próba | Wynik |
|---|---|
| Czy liczy się kolejność, czy sama przerwa od podpowiedzi? (59) | Kolejność: losowe wyłączanie 2,087 i odwrotna kolejność 2,060 są gorsze nawet od „od początku” |
| Czy to kwestia tempa uczenia? (59, 64) | Nie: siatki domknięte z obu stron |
| Czy wystarczy, żeby model sam włączał podpowiedź? (63) | Nie: włącza ją w 250–500 kroków i wpada w to samo (2,051) |
| Czy to artefakt moich statystyk (kolizje, ostre „weto”)? (66) | Nie: przy samym rzędzie 2 różnica 0,266, przy ograniczonym wecie 0,080 |
| Czy to dlatego, że model sam stroi wagę podpowiedzi? (67) | Nie: przy stałej wadze różnica 0,153 |
| Czy pień naprawdę niesie mniej informacji? (68, sonda) | Tak: 3,78 bita/bajt wobec 2,88 („później”) i 2,13 (sama sieć) |

**Granice:** nie dotyczy pamięci podawanej na wejściu (Iteracja 60) ani podpowiedzi w sterowaniu ramieniem robota (Iteracja 61, symulacja). To własność podpowiedzi statystycznej na wyjściu modelu językowego, nie ogólna zasada uczenia.

**Gdzie to leży w literaturze (sprawdzone 03:50):** to instancja znanego zjawiska — „okresów krytycznych” w sieciach głębokich (prace z 2017–2025) i zachłannej konkurencji ścieżek: źródło dostępne wcześnie wypiera drugie na stałe. Mechanizm ogólny jest więc znany; moje są: przypadek statystyk n-gramowych na wyjściu modelu językowego, jego skalowanie i kontrole. To nie jest rzecz, do której nikt nie doszedł.

**Czego to nie znaczy i co jest otwarte:**
- To nie rekord jakości: tablice uczone gradientem nadal są lepsze od podpowiedzi włączanej później.
- Opublikowane prace (NGRAMRES 2022, Cold Fusion 2018) raportują korzyść z podpowiedzi od początku — odwrotnie. Trzy lokalne próby wyjaśnienia rozbieżności zawiodły; zostają skala, tokeny zamiast bajtów i lepsze wygładzanie statystyk. Znam te prace ze streszczeń, nie z pełnych tekstów.
- Jeden korpus bajtowy, modele do 3 M parametrów, okna 128 bajtów.

**Do Twojej decyzji:** pakiet do sprawdzenia na modelu o rząd wielkości większym — `deploy/prior_order/` (szacunek 5–9 GPU-godzin, ok. 10–20 USD, niezmierzone; ścieżka CUDA nieuruchamiana). Opis i zastrzeżenia w `to_human/SCALING_ESCALATION.md`. Sam niczego poza laptopem nie uruchamiam.

## Iteracje 69–71 i zmiana areny (03:00–04:45)

Trzy odrzucenia z rzędu:

| Iteracja | Pytanie | Wynik (bity na bajt, mniej = lepiej) |
|---|---|---|
| 69 | Czy podpowiedź ze zliczeń włączana późno zastąpi uczone tablice przy równym czasie (104 s)? | Nie: 2,029 wobec 1,774 dla tablic; jako dodatek do tablic pogarsza (1,805) |
| 70 | Czy pułapka dotyczy też głosów posortowanej pamięci dodanych do wyjścia? | Nie: 1,5834 od początku wobec 1,5804 później; na wejściu te same głosy dają 1,4825 |
| 71 | Czy tymczasowa faza „worków bajtów” przyspiesza trening (metoda z NeurIPS 2026 dla tokenów)? | Nie: bez tablic 2,26–2,32 wobec 2,11; z tablicami 1,907 wobec 1,896 |

**Iteracja 71 dokładniej.** Opublikowana metoda przez pierwsze 20–40% kroków podaje modelowi średnią kilku sąsiednich tokenów zamiast pojedynczych i raportuje 2–2,5× mniej obliczeń przy modelach 3–10 mld parametrów. Sprawdziłem wersję bajtową, także z własnym wariantem (haszowane n-gramy w worku zachowują kolejność). W mojej skali szkodzi. N-gramy w worku zmniejszają stratę z 0,20 do 0,011, ale zysku nie ma. Tempo uczenia sprawdzone z obu stron. Jeden seed — do odrzucenia wystarczył.

**Wzorzec z Iteracji 59–71.** Każda wczesna „pomoc” (gotowa podpowiedź na wyjściu, cel wielobajtowy, zgrubne wejście) zostawia w tej skali trwałą stratę, a dla dwóch z nich literatura dużych modeli raportuje znak przeciwny. Wniosek: słabym ogniwem jest arena. Bity na bajt na Wikipedii nagradzają pamięć dosłowną (klasyczne kompresory biją każdą moją sieć), a wyniki nie przenoszą się w górę skali.

**Zmiana areny (Pętla Zewnętrzna nr 16).** Nowa miara główna: test BLiMP — 59 875 par zdań „poprawne / niepoprawne” w 67 zestawach; model zalicza parę, gdy zdaniu poprawnemu przypisuje większe prawdopodobieństwo (50% = losowo). Nauka na korpusie BabyLM 2026 Strict-Small (dokładnie 10 mln słów, 54 MB). Dlaczego: to zadeklarowana granica efektywności danych, zliczanie i pamięć dosłowna nie rozwiązują jej z góry, a ocena jest tania. Mały model bajtowy uczony minuty będzie daleko od czołówki konkursu — celem jest granica „trafność gramatyczna za czas na laptopie”.

## Arena gramatyczna: 10 mln słów (Iteracje 72–80) — zamknięta dla metod „minutowych”

Miara: trafność na teście BLiMP (59 875 par zdań poprawne/niepoprawne; 50% = losowo). Wszystko uczone na tych samych 10 mln słów.

| Metoda | Trafność | Koszt |
|---|---|---|
| Zwykły model bajtowy, 2000 kroków | 51,5% | ok. 105 s |
| Dyskryminator podmienionych słów (Iteracja 77) | 53,7% | 104 s |
| Słowny model n-gramowy (klasyka) | 55,9% | ok. 30 s zliczania |
| Przepis bajtowy pod zegarem | 57,7% / 60,3% | 104 s / 600 s |
| Sieć ucząca się na ciągu klas słów | 58,9% / 60,8% | 104 s / 600 s |
| **Model n-gramowy na klasach słów, bez sieci** | **59,6%** | ok. 45 s na procesorze |
| *Oficjalny punkt odniesienia: GPT-2, 124 M parametrów, 10 epok* | *66,4%* | *o rzędy wielkości więcej obliczeń (z karty modelu, nie mierzyłem)* |
| *Oficjalny punkt odniesienia: GPT-BERT, 31 M parametrów, 10 epok* | *71,7%* | *jw.* |

**Co ustaliłem (każde zdanie ma za sobą prerejestrowany pomiar):**
- W tej skali gramatyka jest produktem ubocznym kompresji: konfiguracje sieci leżą na jednej prostej, ok. 20 punktów trafności na bit na bajt (72).
- Klasy słów policzone samym zliczaniem (5–9 s) są lepszym alfabetem dla gramatyki niż słowa i bajty: n-gram klasowy 59,6% wobec słownego 55,9% (74). Podane sieci jako dodatkowe tablice nie zwracają kosztu (73).
- Sieć ucząca się na ciągu klas nie przebija zliczania w 104 s (75), a po 600 s wyprzedza je o ok. 1 punkt (76). Sześć razy więcej czasu daje sieciom 2–2,6 punktu.
- Wszystkie modele oparte na przewidywaniu następnego elementu mylą się w tych samych zestawach (korelacje 0,88–0,94). W 15–18 z 67 zestawów są poniżej 40% i dłuższy trening tego prawie nie zmienia.
- Zmiana sygnału uczącego na „odróżnij zdanie prawdziwe od podróbki” (77) daje model słabszy (53,7%) i niestabilny między seedami; połączenie jego oceny ze zliczaniem nic nie wnosi (78).
- Systematyczny błąd w zestawach trudnych nie pochodzi z częstości słów ani długości zdań, tylko z częstości lokalnych konstrukcji (79); cechy nielokalne dodane do zliczania go nie usuwają (80).
- Dlatego o 09:35 zamknąłem tę arenę dla metod liczonych w minutach. Otwarte pozostają większe modele i godziny treningu — to decyzja o budżecie, której sam nie podejmuję.

**Czego nie twierdzę.** Żaden z tych wyników nie jest rzeczą, do której nikt nie doszedł: modele klasowe to klasyka z 1992 r., wykrywanie podmienionych tokenów to ELECTRA z 2020 r. Nowy jest tylko pomiar tych metod na tym teście w skali sekund i minut na laptopie. Najbardziej użyteczna obserwacja: ok. 90% wyniku naiwnego oficjalnego punktu odniesienia (59,6 z 66,4) daje zliczanie w niecałą minutę; pozostałe punkty kosztują nieporównanie więcej.

Pobrałem dwa publiczne zbiory z Hugging Face (korpus BabyLM, licencja MIT; pary BLiMP w wersji filtrowanej) do `data/` — poza repozytorium.

## Bilans kursu „szukać rzeczy nowych” (Iteracje 54–71)

- Potwierdzone: pamięć rosnąca w trakcie czytania (55) i pułapka gotowej podpowiedzi (59, 62, 64–68).
- Nierozstrzygnięte: 54, 57, 58. Odrzucone: 56, 60, 61, 63, 69, 70, 71.
- Osiem pomysłów odpadło przed testem (trzy opublikowane, jeden nie na temat, dwa rozumowaniem; 3 grudnia doszły: ranking regulatorów z symulatora — bliskie prace istnieją; zegar optymalizatora na wiersz tablicy — zmierzone już w Iteracji 37).
- Trzy iteracje wymagały powtórki z powodu moich błędów pomiarowych — wszystkie wykryte przed werdyktem.

## Iteracja 59 — szczegóły kontroli kolejności

Gotowe statystyki zliczeń dodawane do wyjścia sieci od pierwszego kroku dawały słaby model (Iteracja 31). Te same statystyki włączone dopiero po kilkuset krokach dają wyraźnie lepszy.

| Kiedy sieć dostaje statystyki (2000 kroków, okna 128 bajtów) | Bity na bajt |
|---|---|
| Stopniowo w krokach 600–1000 (3 seedy) | 1,967 |
| Dopiero w krokach 1700–2000 (1 seed) | 1,984 |
| Od pierwszego kroku (3 seedy) | 2,048 |
| Odwrotna kolejność: najpierw z, potem bez, na końcu znów z (2 seedy) | 2,060 |
| Losowo wyłączane w połowie kroków (2 seedy) | 2,087 |

- Zysk 0,081 z rozdzielonymi seedami; różnica tempa uczenia go nie tłumaczy.
- Kontrole pokazują, że chodzi o kolejność: samo to, że sieć bywa bez podpowiedzi, nie pomaga — musi najpierw uczyć się sama.
- To wyjaśnienie zjawiska i składnik przepisu, nie rekord: tablice uczone gradientem nadal są lepsze (1,906); opóźnienie odrabia 57% różnicy, ale bez uczenia tablic.

## Iteracja 58 — wagi jednobitowe bez ukrytej kopii (oś energii): nierozstrzygnięta, w tej skali porzucona

Nietestowana hipoteza z bazy: trenować wagi jednobitowe, trzymając na wagę tylko bit i średnią gradientu, a szkodliwe przerzucenia bitów wykrywać jednym dodatkowym przejściem gradientu.

| Wariant (104 s, okna 128 bajtów) | Bity na bajt |
|---|---|
| Pełna precyzja | 2,129 |
| Wagi jednobitowe z ukrytą kopią | 2,821 |
| Przerzucanie bitów bez ukrytej kopii, z poprawką | 3,496 |
| Przerzucanie bitów bez ukrytej kopii, zwykłe | 3,568 |

- Poprawka pomaga zwykłemu przerzucaniu o 0,07 mimo połowy kroków, ale bez pełnego rozdzielenia seedów.
- Trening bez ukrytej kopii zostaje 0,68 za wariantem z kopią — odrzucone. Diagnostyka: wytypowane przerzucenia średnio podnoszą stratę, czyli wybór kandydatów jest zły.
- Oszczędność pamięci optymalizatora (ok. 3×) przy takiej jakości nic nie daje.

## Korekta z Iteracji 54: klasyka bije moje modele językowe w metryce okien

Bity na bajt na ostatnich 5% enwik8 (niżej = lepiej):

| Metoda | Bity na bajt | Czas | Sprzęt |
|---|---|---|---|
| **PPMd, rząd 16** | **1,562** | ok. 26 s | 1 rdzeń CPU |
| 4 warstwy + tablice + Muon | 1,673 | 588 s treningu | GPU |
| 1 warstwa + tablice + Muon | 1,697 | 588 s treningu | GPU |
| PPMd, rząd 6 | 1,716 | ok. 12 s | 1 rdzeń CPU |
| Czytnik posortowanych kontekstów (nowe, Iteracja 54) | 1,717 * | 104 s treningu + 9 s sortowania | GPU + CPU |
| 1 warstwa + tablice + Muon | 1,760–1,774 | 104 s treningu | GPU |
| xz -9e | 1,845 | ok. 65 s | 1 rdzeń CPU |
| Mały Transformer (punkt odniesienia) | 1,848 | 588 s treningu | GPU |
| Mały Transformer (punkt odniesienia) | 2,11 | 104 s treningu | GPU |

\* liczba zawyżona na korzyść czytnika — patrz niżej.

- **To nie jest dokładnie ta sama metryka, i różnica działa na korzyść kompresora:** kompresor uczy się także w trakcie czytania części testowej i widzi nieograniczony kontekst; moje modele są zamrożone i widzą okna 128 bajtów. Mimo to przewaga PPMd (0,11 nad moim najlepszym wynikiem przy 20× krótszym czasie) jest za duża, żeby ją zignorować.
- **Na kodzie (12,7 MB) jest jeszcze wyraźniej:** PPMd rzędu 16 daje 1,254 w 1,5 s; mój przepis z tablicami trenowany od zera przez 104 s — 1,745.
- **Co to zmienia:** w tej skali (modele do 3 M parametrów, minuty na laptopie) samo zliczanie dosłownych kontekstów jest tańsze i lepsze niż uczenie gradientem. Sieć może wnieść tylko to, czego zliczanie nie umie: uogólnienie na konteksty podobne, ale nie identyczne.

## Iteracja 54 — „uczenie przez sortowanie” (pierwsza hipoteza po bramce nowości)

Pomysł: posortować raz wszystkie konteksty korpusu i dać małej sieci do przeczytania, co następowało po najbardziej podobnych miejscach — zamiast uczyć tablice gradientem. Części znane (COUNT, infini-gram, PPM); tego połączenia nie znalazłem w literaturze.

| Pytanie | Wynik | Werdykt |
|---|---|---|
| Czy przy 104 s treningu bije przepis z tablicami? | 1,717 wobec 1,760–1,774, ale cała przewaga pochodzi z pierwszych 16 pozycji okna, gdzie czytnik korzysta z tekstu sprzed okna (czego metryka nie pozwala). W dalszej części okna jest remis: 1,705 wobec 1,695 | NIEROZSTRZYGNIĘTE |
| Czy model wytrenowany na Wikipedii „nauczy się” kodu przez samo posortowanie kodu? | 2,057 wobec 1,745 przy treningu od zera (próg odrzucenia 2,045) | ODRZUCONE |

- **Co jest w tym prawdziwe:** czytnik dochodzi do remisu z uczonymi tablicami, widząc 5× mniej tokenów i mając 143× mniej uczonych parametrów (0,35 MB wobec 50,7 MB). Samo posortowanie kodu, bez żadnego kroku uczenia, zbija wynik modelu z Wikipedii z 3,40 do 2,06 — to 81% drogi do treningu od zera.
- **Co jest słabe:** krok treningu jest 5× wolniejszy (ok. 350 ms), pamięć pracy ok. 8 GiB, a PPMd na tych samych danych jest dużo lepszy (1,562 i 1,254).
- **Dwie krótkie kontrole** (negatywna i połączenie czytnika z tablicami) są we wpisie Iteracji 54 w `findings.md`.

## Iteracja 53 — zamknięcie starej linii (pomiar kontrolny)

Przy dokładnie równym czasie treningu 588 s: punkt odniesienia 1,848; jedna warstwa z tablicami 1,697; cztery warstwy z tablicami 1,673. Przewaga 0,15–0,17 jest o połowę mniejsza niż przy 104 s (0,34), a przy długim budżecie wygrywa już głębszy model. Dalszego strojenia tego przepisu nie będzie.

## Co sprawdzenie nowości pokazało o literaturze

- Zliczenia n-gramów podawane sieci na wejściu: opublikowane (COUNT, arXiv 2610.20456, X 2026).
- Uwaga adresowana bezpośrednio przez bity: opublikowana (arXiv 2611.38402, XI 2026).
- Pamięć z najbliższymi sąsiadami, w tym „większy magazyn zamiast dłuższego treningu”: znane od 2019 r. (kNN-LM).
- Wniosek: okolica tablic i pamięci w modelach językowych jest gęsto zajęta; nowości trzeba szukać gdzie indziej.

## Robotyka — wcześniejsze wyniki (do Iteracji 61; wyłącznie symulacja)

- Ramię o 6 stawach: identyfikacja z 5 epizodów daje regulator równy strojonemu na obiekcie (0,1067) i o 6% lepszy od sieci uczonej z 50 epizodów; granica metody to efekty spoza założonej postaci równań (sprzężenie stawów: +6,7%).
- Ramię 2-członowe: polityka uczona w zidentyfikowanym symulatorze z 5 epizodów dorównuje polityce z 50 epizodów.
- Te wyniki także nie przeszły jeszcze bramki nowości — identyfikacja metodą najmniejszych kwadratów to klasyka robotyki.

## Korekty własnych wyników (cztery)

1. Punkty odniesienia w modelach językowych miały źle dobrane tempo uczenia; po poprawce zysk tablic spadł z 0,45 do 0,217.
2. Regulatory PID w robotyce były słabo nastrojone; „przewaga nad klasyką z modelem” okazała się remisem.
3. Utożsamiałem obliczenia z energią; po doliczeniu ruchu pamięci oszczędność energii treningu w modelu analitycznym w dużej mierze znika.
4. **Nowa:** nie porównywałem modeli językowych z klasycznym kompresorem; po porównaniu „atut szybkości i dokładności” z Iteracji 43–53 obowiązuje tylko względem małego Transformera.

## Co dalej

- Wybór następnej hipotezy z kolejki. Kandydaci: priorytet uwagi wyliczony ze zliczeń (modele językowe), granica jakość–czas w kompresji strumieniowej, kontynuacje wyniku z robotyki (wzmocnienie rusztowania ustawiane przez sieć; ramię 6-stawowe w symulacji).
- Do Twojej decyzji: (1) pakiet `deploy/prior_order/` — sprawdzenie „pułapki gotowej podpowiedzi” na modelu o rząd wielkości większym; (2) czy pętla ma przeznaczać godziny laptopa na modele 10–30 M parametrów, żeby zmierzyć, kiedy pojawia się składnia.
- Zaparkowane: pamięć posortowana (54–57), wagi jednobitowe (58), kolejność podpowiedzi (59–70), faza worków bajtów (71), arena gramatyczna w skali minut (72–80), przesiewanie struktur regulatora (81).

## Ograniczenia całości

- Robotyka: wyłącznie symulacja; nic nie było uruchamiane na fizycznym robocie.
- Energia: wyłącznie model analityczny.
- Skala: modele do ok. 3 M parametrów, korpusy 13–100 MB, okna 128 bajtów; wnioski o przewadze klasyki dotyczą tej skali.
- Nowa arena (od Iteracji 72): model bajtowy widzi zdania testu bez żadnej pamięci zewnętrznej; suma log-prawdopodobieństw po bajtach faworyzuje krótsze zdanie, jak w każdej ocenie tego testu.

## Gdzie co jest

`findings.md` (wpisy iteracji; syntezy 1e–1u; literatura w 2.6–2.9), `results.tsv`, `DEAD_ENDS.md`, `IDEAS_QUEUE.md`, `PREREG.md`, `PROTOCOL.md` (cele v3 i v4), `logs/classic_baseline.json`, `logs/classic_sweep.json`, `logs/classic_zpaq.txt`, `src/`, `tests/` (87 szybkich + 2 wolne), `scripts/`.
