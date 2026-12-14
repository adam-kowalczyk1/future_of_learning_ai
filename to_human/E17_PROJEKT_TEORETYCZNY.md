# Projekt teoretyczny (bez implementacji): kiedy aktualizować wiedzę, kiedy ją zachować, kiedy adaptować tymczasowo

Stan: 2026-12-14. Tylko projekt — żadnego kodu, żadnych biegów. Pytanie od Ciebie: czy system może sam nauczyć się rozpoznawać, kiedy aktualizacja jego wiedzy będzie korzystna, kiedy powinien zachować dotychczasową, a kiedy potrzebuje tymczasowej adaptacji — bez założenia, że przyczyną jest zapominanie.

## 1. Co już wiemy (z E16, dane w `logs/E16/main/`, 24 jednostki, K0 = uczenie z celem zadaniowym, 300 pchnięć) [VERIFIED]

| świat | start | po 300 pchnięciach (uczenie) | losowe pchnięcia | wagi zamrożone | stary świat: zmiana po uczeniu / zamrożone |
|---|---|---|---|---|---|
| inny klocek | 0,345 | 0,534 | 0,516 | 0,316 | −0,044 / −0,005 |
| napęd 0,85 | 0,462 | 0,609 | 0,607 | 0,479 | −0,036 / −0,005 |
| rozmiar 1,3 | 0,676 | 0,743 | 0,727 | 0,669 | −0,005 / −0,005 |
| środek masy 15 mm | 0,623 | 0,605 | 0,595 | 0,630 | −0,012 / −0,005 |
| tarcie ×2 | 0,672 | 0,665 | 0,643 | 0,666 | −0,040 / −0,005 |
| **stół 10°** | 0,627 | **0,436** | 0,408 | **0,630** | **−0,304** / −0,005 |

Różnica „uczenie − zamrożone” to Twoje +21,8 pp (klocek) i −19,4 pp (stół). Dalsze fakty:
- Stół: pogorszenie występuje **także przy losowych pchnięciach** (0,408), więc nie wynika z celowości doboru doświadczeń; **i dotyczy starego świata** (−0,30 zamiast −0,04 gdzie indziej): uczenie na danych ze stołu psuje model szeroko, nie tylko „nie pomaga” w nowym świecie.
- W skanie światów treningowych (`logs/E16/skan_tr.json`) po 300 pchnięciach na stole błąd modelu na sondzie z nowego świata **rósł** (stół 5°: 0,74 → 0,90; 12°: 1,33 → 1,76), a przy innych zmianach malał albo prawie stał. Czyli dla stołu dane z nowego świata pogarszają także przewidywanie w nowym świecie.
- Seria A→B: start na B po adaptacji do A jest niższy o 0,07–0,10 niż start z modelu bazowego (K0 −0,099 [−0,171; −0,038]; E16-0 −0,086; E16-1 −0,072). Nie ma różnic między ramionami wyboru doświadczeń.
- Zapas dla bramki: reguła „zamroź, jeśli w tym TYPIE świata uczenie średnio szkodzi” (ocena leave-one-unit-out) daje 0,631 wobec 0,599 przy zawsze uczeniu i 0,565 przy zawsze zamrożeniu; wyrocznia na jednostkę (zawyżona szumem oceny) 0,648. **Realny zapas ≈ +3 pp, górna granica ≈ +5 pp** — i to przy znajomości typu świata, której system nie ma.

## 2. Konkurencyjne wyjaśnienia (nie zakładam, że to zapominanie)

| H | wyjaśnienie | co przewiduje | co by je obaliło |
|---|---|---|---|
| H1 | **Zapominanie / dryf wag** | rośnie błąd na starych danych niezależnie od typu zmiany; skaluje się z liczbą kroków i tempem uczenia; więcej powtórek starych danych pomaga | błąd na starej sondzie stoi, a nowa się pogarsza; klocek i napęd (też duże zmiany) nie zapominają (−0,04) |
| H2 | **Sprzeczne dane / brakująca zmienna kontekstowa**: skutek pchnięcia zależy od ukrytej cechy świata (nachylenie), której wejścia sieci nie zawierają, więc te same cechy dają inne skutki w starych i nowych danych (pół wsadu to stare dane) | uczenie samymi nowymi danymi (bez powtórek) poprawia nowy świat bardziej niż mieszane; reszty modelu w nowym świecie mają spójną, niskowymiarową strukturę; błąd rośnie w obu światach | dodanie wejścia kontekstowego albo głowy z poprawką niczego nie zmienia; reszty to biały szum |
| H3 | **Przeuczenie / szum optymalizacji przy małych danych** (12 kroków na pchnięcie, świeży stan Adama, mało przykładów w nowym regionie) | szkoda skaluje się z liczbą kroków i tempem; mniejsze tempo / wcześniejsze zatrzymanie ją usuwa; wariancja między powtórkami duża | obniżenie tempa nie pomaga; ten sam reżim daje duży zysk dla klocka |
| H4 | **Planista wykorzystuje błędy modelu** (model bardziej błędny tylko lokalnie, a planista wybiera pchnięcia, w których model jest najbardziej zbyt optymistyczny) | błąd na sondzie własnej NIE rośnie, a sukces spada; planowanie z karą za niezgodę zespołu poprawia | błąd na sondzie zadaniowej rośnie razem z sukcesem spadającym (sama wiedza jest gorsza) |
| H5 | **Zadanie niewrażliwe na zmianę, a nauka dodaje szum**: stół 10° prawie nie przeszkadza (start 0,627 ≈ ocena bazowa), więc „nie ma czego się uczyć”, a każda aktualizacja jest losową perturbacją | zamrożone ≈ start; szkoda znika przy małym tempie; błąd sondy w nowym świecie NIE jest wyraźnie gorszy od bazowego | skan treningowy: błąd sondy bazowego modelu na stole 5–12° jest wyraźnie wyższy niż na świecie bazowym (0,59 → 0,74–1,33), więc zmiana JEST istotna dla przewidywania |
| H6 | **Zanieczyszczenie bufora** (A→B): dane z A zostają w pamięci i w B stanowią połowę wsadu z „bieżącego świata” albo powtórki | start po A poprawia się, gdy dane A zostaną usunięte z bufora, niezależnie od wag; nie poprawia się przy resecie wag do bazy z zatrzymaniem danych A | reset wag bez zmiany bufora lecz wyłączenie powtórek nic nie zmienia → wtedy H1 |
| H7 | **Zapadnięcie różnorodności zespołu** (niska niezgoda 5 sieci po nauce → pewność bez pokrycia) | po uczeniu niezgoda U spada szybciej niż błąd; plan o wysokiej „pewności” zawodzi | U zachowuje się zgodnie z błędem |

Wstępny, nietestowany odczyt [HYPOTHESIS]: dla stołu najbardziej zgodne z danymi są H2 (brak zmiennej kontekstowej; skutek zależy od kierunku pchnięcia względem osi nachylenia, a sieć widzi w cechach tylko kierunek i położenie) i H3; H1 samo nie tłumaczy, czemu klocek i napęd nie zapominają. Nie rozstrzygam tego bez eksperymentów niżej.

## 3. Eksperymenty rozróżniające (tylko opis; bez nowych mechanizmów — zmieniane są tylko parametry istniejącego uczenia i miary)

- **X1 rozkład przyczyn pogorszenia.** Dla każdego świata testowego E16 (i treningowych) w ramionach „uczenie” i „zamrożone” mierzyć w czasie t ∈ {0, 50, 100, 200, 300}: błąd na sondzie starego świata, błąd na sondzie nowego świata, błąd na sondzie zadaniowej, niezgodę U oraz sukces. Rozdziela: H1 (stary rośnie), H2/H3 (nowy rośnie), H4 (błąd stoi, sukces spada), H7 (U spada szybciej niż błąd).
- **X2 udział powtórek ze starych danych** f ∈ {0, 0,5, 1,0} (dziś 0,5 z bieżącego świata). Rozdziela H2/H6 (zysk przy braku starych danych) od H1 (zysk przy większej liczbie starych).
- **X3 tempo i liczba kroków** (×¼, ×½, ×1, ×2) przy tej samej liczbie pchnięć. H3 wymaga, by szkoda malała z krokami, H5 — by znikała przy małym tempie, H2 — by nie znikała.
- **X4 struktura reszt** modelu bazowego na pchnięciach w stole: czy reszty są niskowymiarowe, zależne od kierunku względem osi i spójne (→ H2: istnieje ukryta zmienna kontekstowa możliwa do wywnioskowania z własnego doświadczenia) czy białoszumowe.
- **X5 czynnikowy A→B:** wagi {zachowane, reset do bazy} × bufor {z danymi A, bez A}. H6 → efekt bufora; H1 → efekt wag; oba → interakcja.
- **X6 planowanie z karą za niezgodę** (tylko zmiana oceny): czy sukces w stole wraca bez zmiany uczenia (H4).
Każdy to cała faza po 12 ziaren × 2 klocki; koszt rzędu godzin na Macu (jak E16: ok. 2,5 h na 24 jednostki). Predykcje i progi zapisałbym w prerejestracji przed każdym.

## 4. Jak mógłby wyglądać mechanizm (dopiero po X1–X6; teraz nic nie implementuję)

**Trzy decyzje:** COMMIT (zapisz do trwałej wiedzy: wagi i bufor), HOLD (zachowaj wiedzę, nie aktualizuj), TEMP (adaptacja tymczasowa: niskowymiarowa poprawka / zmienna kontekstowa z zerową wartością początkową i zanikiem, wnioskowana z reszt; awans do COMMIT tylko po potwierdzeniu w kolejnych epizodach albo światach).
**Sygnały dostępne z własnego doświadczenia (bez eksperta i bez parametrów świata):** (s1) błąd tentatywnej aktualizacji na nowych, wstrzymanych własnych pchnięciach (walidacja przed zatwierdzeniem); (s2) błąd na kotwicy starych doświadczeń (zachowanie wiedzy); (s3) struktura reszt: spójna niskowymiarowa → kandydat na TEMP/kontekst, szumowa → HOLD; (s4) statystyka zmiany: nagła vs stopniowa; (s5) trend niezgody zespołu; (s6) wynik własnych prób zadaniowych.
**Uczenie bramki:** wartość każdej decyzji = różnica przyszłego błędu zadaniowego między klonem po decyzji a klonem bez niej — **to jest dokładnie ta maszyneria klonów i powtórek, którą właśnie buduję w diagnostyce E16-1b** (jeśli diagnostyka pokaże, że etykieta przez klonowanie jest powtarzalna). Bramka uczy się na światach treningowych z różnorodnymi typami zmian (takimi jak klocek, gdzie COMMIT daje +21,8 pp, i takimi jak stół, gdzie szkodzi −19,4 pp) i jest testowana na rodzajach zmian, których nie widziała.
**Związek z celem długoterminowym:** TEMP jako wnioskowanie zmiennej kontekstowej (nachylenie, masa, tarcie jako ukryty czynnik wywnioskowany z reszt) łączy się z wewnętrzną reprezentacją geometryczno-fizyczną; COMMIT/HOLD to zarządzanie pamięcią (co wchodzi do trwałej wiedzy); jeden mózg, bez eksperta; w kosztach liczy się liczba własnych doświadczeń (1000).

## 5. Etapy i kryteria zatrzymania (do prerejestracji dopiero po zgodzie)
1. **E17-0 (X1–X6):** wyjaśnienie przyczyny. Jeśli przyczyną jest zwykła optymalizacja (H3/H5: mniejsze tempo usuwa szkodę), to poprawką jest parametr, nie bramka — zapisuję to jako wynik i zamykam kierunek bramki.
2. **E17-1 zapas:** ocena krzyżowa zapasu bramki (decyzje wg typu świata, potem wg sygnałów dostępnych systemowi); kontynuować tylko jeśli zapas ≥ +3 pp na świeżych światach i nie jest usuwalny jednym parametrem.
3. **E17-2 reguła stała** (np. COMMIT tylko gdy aktualizacja nie pogarsza wstrzymanych własnych pchnięć i kotwicy) jako punkt odniesienia — musi być dostrojona i policzona jak E16-0.
4. **E17-3 bramka uczona** dopiero po powyższych; porównanie z COMMIT zawsze, HOLD zawsze, regułą stałą i wyrocznią; nowe rodzaje zmian zarezerwowane.
Ryzyka: etykiety wartości decyzji mogą być równie zaszumione jak etykiety E16-1 (stąd najpierw diagnostyka E16-1b); zapas ≈ +3 pp jest mały względem szumu oceny (±1–2 pp przy 24 jednostkach); TEMP wymaga nowego elementu architektury — nie wolno go dodawać bez wyniku E17-0 (H2 musi być poparta).
