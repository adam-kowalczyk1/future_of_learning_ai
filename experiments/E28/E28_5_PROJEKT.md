# E28.5: projekt (bez uruchamiania)

Zgoda użytkownika z 21.12 rano obejmuje tylko projekt i koszt. Nic z tego nie zostało uruchomione. Kryteria poniżej to **szkic**. Zamrożę je w osobnym dopisku 6 do `E28_PREREGISTRATION.md` po pilotażu na robocie pilotażowym 199 i przed pierwszym wynikiem na świeżych robotach.

## Wspólne zasady

**Świat i egzamin**
- Świat: ten sam `so101_zmysly.py` (zamrożony), ta sama scena E28-B i ta sama kamera ucznia (`B.KAMERA`).
- Egzamin: ten sam generator `e28b.egzamin`, 300 punktów na test, wybieranych z prawdziwej maski ramienia. Prawda służy tylko do oceny.
- Roboty: świeże **224–235** (12). Pilotaż wyłącznie na 199 (w razie potrzeby 198).

**Co dostaje uczeń**
- Uczeń widzi tylko RGB, enkodery, komendy i czas.
- Nie dostaje XYZ, masek, geometrii, kalibracji kamery ani chwil zdarzeń świata. Wyjątek: ramię „wyrocznia” w teście 4, opisane jako takie.

**Statystyka i procedura**
- Statystyka jak w dopisku 5:
  - błąd zestawu = średnia odległość w px;
  - mediana po robotach;
  - bootstrap mediany różnic par po robocie, rng(0), 10 000 losowań, przedział 95%.
- Główne tezy (H1, H3, H4, H5) dostają przedział 98,75% (Bonferroni na 4).
- Za mało robotów: NIEROZSTRZYGNIĘTE.
- Bieg przez launchd, najwyżej 4 procesy naraz. Start, gdy GPU < 40% przez 3 minuty.
- Punkty kontrolne co 15 min, z odtwarzaniem sprawdzanym bit w bit (jak w dopisku 5c).
- Nowy kod w nowych plikach (`experiments/E28/e285*.py`). `w5c.py`, `w5z.py` i `e28b.py` zostają bez zmian.

**Jedna zmiana świata wobec etapu 5 (potrzebna w teście 4, wspólna dla wszystkich)**
- Na początku odcinka uczeń sam trzyma ramię nieruchomo przez 3 klatki (ta sama komenda, fizyka idzie dalej).
- Eksperymentator zmienia lampy na jedną z tych klatek, wylosowaną, i zaraz je przywraca.
- W etapie 5 zmiana szła na dodatkowym obrazie bez kroku fizyki, w chwili znanej uczniowi.
- „Wyrocznia” dostaje prawdziwą parę klatek, więc odpowiada W5c z etapu 5.

## 1. Uczciwe porównanie W5c i MLP (4 ramiona na tych samych danych)

| ramię | tory do nauki | uwagi |
|---|---|---|
| W5c_f | po teście lampy (jak dotąd) | kolejność członów z torów po filtrze |
| W5c_bez | wszystkie | kolejność z torów bez filtra |
| W1_f | po teście lampy | MLP bez zmian, tylko wejście przefiltrowane |
| W1_bez | wszystkie (jak dotąd) | |

Kontrole: W0, W1_f-pomieszane, W5c_f-pomieszane. N = 1000 (wynik główny etapu 5).

**Rozkład luki z etapu 5:**

W1_bez − W5c_f = (W1_bez − W1_f) + (W1_f − W5c_f)

Pierwszy składnik to sam filtr, drugi to struktura łańcucha. Obie części podam z przedziałami.

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H1: struktura pomaga przy równym filtrze, W5c_f T3 < W1_f T3 | przedział < 0 | dolna granica przedziału > −3 px |
| H1b (opisowo): filtr pomaga MLP, W1_f T3 < W1_bez T3 | przedział < 0 | przedział > 0 |

Wstępnie i poza werdyktem można to policzyć od razu na zapisanych danych 212–223. Koszt to około 25 min samych dopasowań, bez symulacji. Te roboty były już oglądane, więc wynik będzie tylko wskazówką.

## 2. Poprawność wewnętrznej geometrii

Prawda do oceny (pozycje osi przegubów i głębokości w układzie kamery) pochodzi z osobnej instancji MuJoCo w skrypcie oceny. Uczeń jej nie widzi.

**2a. Czy błędna ogniskowa jest kompensowana głębokością?**
- Przy słabej perspektywie obraz zależy głównie od ilorazu ogniskowa / głębokość.
- Porównam wyuczone f / Z̄ (Z̄ = mediana wyuczonej głębokości punktów ciała) z prawdziwym 415,7 / Z̄_prawda.
- Kompensacja jest POTWIERDZONA, gdy:
  - mediana |log(f_ucznia / 415,7)| ≥ 0,2;
  - jednocześnie mediana |log((f/Z̄)_ucznia / (f/Z̄)_prawda)| ≤ 0,1.
- Dodatkowo podam zakres głębokości ramienia względem odległości kamery. Przy wąskim zakresie ogniskowa jest z obrazu słabo rozróżnialna, nie z winy ucznia.

**2b. Proporcje członów i kąty osi**
- Skala globalna jest z samego obrazu nierozróżnialna, więc porównam tylko wielkości niezależne od skali:
  - stosunek długości ramienia do przedramienia (odległości między kolejnymi osiami);
  - kąty między kolejnymi osiami.
- Odniesienie: łańcuchy z losowego startu i W5c-pomieszane.
- POTWIERDZONE, gdy mediana |log błędu stosunku| ≤ log 1,25 i mediana błędu kątów ≤ 15°.

**2c. Różne parametry, te same obrazy?**
- Uczeń i tak robi 8 startów. Zapiszę parametry każdego z nich.
- Wśród startów ze stratą ≤ 1,1 × najlepszej porównam:
  - rozrzut parametrów: f, stosunki długości, kąty;
  - rozrzut ich przewidywań na egzaminie T0 (największa różnica w px).
- Dodatkowo policzę widmo JᵀJ przewidywań względem parametrów w najlepszym dopasowaniu. Kierunki o wartościach własnych < 10⁻⁶ × największej to kombinacje, których obraz nie rozstrzyga.
- Opisowo, bez werdyktu. Oczekuję co najmniej skali globalnej.

**2d. Nowa perspektywa po osobnym oszacowaniu położenia kamery**

Po dzieciństwie eksperymentator przesuwa kamerę na nowe miejsce (obrót wokół pola pracy o 20–30°, odległość ±15%) i nie mówi o tym uczniowi.

Uczeń wykonuje K = 5, 10 albo 20 interakcji, czyli 1, 2 lub 4 odcinki, tym samym programem.

| ramię | co się dopasowuje |
|---|---|
| W5c_poza | tylko 6 parametrów położenia kamery względem całego łańcucha; łańcuch, ogniskowa i model ciała zamrożone |
| W5c_od_zera | cały W5c tylko na nowych K interakcjach |
| W1_dostrojony | MLP douczony na K interakcjach (ten sam budżet) |
| W1_stary | MLP bez zmian |
| W0 | punkt stoi |

- Egzamin T0 i T3 w nowym widoku, ten sam generator, 300 punktów.
- Miara główna projektu: **liczba interakcji po zmianie** do kryterium. Kryterium: T0 ≤ 1,25 × T0 tego samego ucznia przed zmianą. Brak kryterium przy K = 20 oznacza wynik cenzurowany.
- H2d jest POTWIERDZONE, gdy oba warunki są spełnione:
  - W5c_poza osiąga kryterium przy K ≤ 10 u co najmniej 9 z 12 robotów;
  - W5c_poza T3 < W1_dostrojony T3 (przedział < 0).
- H2d jest ODRZUCONE, gdy W5c_poza nie osiąga kryterium przy K = 20 u co najmniej 6 z 12 robotów.

## 3. Przydatność wiedzy: nowy cel wizualny bez XYZ

**Zadanie**
- Uczeń wybiera własny punkt na ciele: narożnik, który jego model przypisuje do najdalszego członu.
- Eksperymentator podaje tylko piksel celu g. Uczeń nie dostaje XYZ ani konfiguracji.
- g to prawdziwe położenie tego samego punktu ciała w wylosowanej konfiguracji c*. Liczy je eksperymentator przez `punkty` i `rzut`; uczeń tego nie widzi.
- Cele, na robota:
  - 10 w pudełku treningowym;
  - 10 poza nim (jak T3).
- Cele z punktem zasłoniętym w c* odpadają przed losowaniem kolejnych.

**Ramiona.** Planer jest ten sam dla wszystkich modeli: CEM, 2 iteracje × 256 próbek komend.

| ramię | jak działa |
|---|---|
| W5c | planuje modelem ciała, wykonuje, patrzy (śledzenie), planuje dalej; najwyżej 5 interakcji |
| W1 | to samo z MLP jako modelem w przód |
| klasyka: serwo wizualne bez kalibracji | Jakobian obrazu 2×6 z 6 ruchów próbnych na robota, potem poprawki Broydena; najwyżej 5 interakcji na cel |
| losowe | jedna losowa komenda z pudełka (poziom przypadku) |
| W0 | bez ruchu (odległość startu od celu) |
| dolna granica | komenda c* (pokazuje, ile wynosi sam błąd serw) |

**Miary**
- Błąd po 1 interakcji, prawdziwy, w px.
- Liczba interakcji do ≤ 10 px. Brak w 5 oznacza wynik cenzurowany.

**Teza.** H3 jest POTWIERDZONE, gdy oba warunki są spełnione:
- W5c po 1 interakcji < W1 po 1 interakcji (przedział < 0);
- mediana liczby interakcji W5c ≤ 3 dla celów w pudełku.

H3 jest ODRZUCONE, gdy W5c nie jest lepszy od serwa wizualnego w liczbie interakcji do kryterium, czyli gdy przedział różnicy jest > 0.

## 4. Autonomia: bez podawania chwili zmiany lampy

Uczeń nie wie, na którą z 3 nieruchomych klatek przypada zmiana lamp. Wykrywa ją sam.

**Zaprogramowane**
- Pomysł „zmiana, kiedy stoję, to nie ja”.
- Miara zmiany obrazu: mediana po obrazie |ΔI| między kolejnymi nieruchomymi klatkami. Odporna na lokalne drgnięcia serw.

**Wyuczone z jego danych**
- Granica „była zmiana / nie było” to podział Otsu logarytmu tej miary po wszystkich nieruchomych parach z dzieciństwa.
- Próg przesunięcia narożnika zastępuje ręczne 1 px: 99,5. percentyl przesunięć narożników w parach uznanych za spokojne.

| ramię | test lampy |
|---|---|
| W5c_wyrocznia | prawdziwa para klatek (= W5c_f z testu 1) |
| W5c_auto | para wykryta przez ucznia, próg z danych |
| W5c_bez | brak (= z testu 1) |

**Tezy**

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H4a: wykrywanie (prawda tylko do oceny), czułość i precyzja na poziomie zdarzeń, mediana po robotach | obie ≥ 0,95 | któraś < 0,8 |
| H4b: bez straty jakości, W5c_auto T3 − W5c_wyrocznia T3 | górna granica przedziału < 2 px | dolna granica > 2 px |

Fałszywe alarmy widać wprost: w każdym odcinku co najmniej jedna para nieruchomych klatek jest bez zmiany lamp.

## 5. Nieruchome części ciała

**Przyczyna, sprawdzona w kodzie i logach (koszt 0)** [VERIFIED]
- `e28b.tory` przyjmuje tylko tory, które odeszły o ≥ 1,5 px. Nieruchome punkty nie trafiają do nauki.
- `w5z.przy_kazdym_czlonie` sprawdza tylko człony 1–6, a `w5z.gestosc` zwraca członom k > 0. Model ciała nie ma klasy „nieruchome”: `k_hist[0] = 0` u wszystkich 8 robotów etapu 5.
- Punkt egzaminu na podstawie dostaje więc człon najbliższych punktów modelu (1 i dalej) i przewidywany jest jego ruch.
- Na podstawę przypada 30–48 z 300 punktów egzaminu, a W5c przewiduje ruch > 1 px u 75–100% z nich. Mediana przewidywanego ruchu podstawy to 2–9 px (`logs/E28/w5c/*_przewidywania.npz`, `egzamin_s*.pkl`).

**Ramiona** (te same dopasowane modele, zmienia się tylko przewidywanie, więc bez kosztu dopasowania)

| ramię | reguła |
|---|---|
| W5c | jak dotąd |
| W5c_S (odkrywa) | narożnik śledzony cały odcinek, po teście lampy, ruch < 1,5 px, choć ≥ 2 kanały zmieniły się o ≥ 0,1 → dowód „nie rusza się, cokolwiek robię”; takie punkty wchodzą do modelu jako człon 0 |
| W5c_R (zaprogramowane) | brak punktu modelu w promieniu 5 px → punkt stoi |

Głębokość punktu, który się nie rusza, jest nierozróżnialna (brak paralaksy). W5c_S kładzie go więc na tylnej płaszczyźnie. To założenie zaprogramowane: punkty ruchome zawsze wygrywają z nim w tym samym pikselu.

| teza | POTWIERDZONE | ODRZUCONE |
|---|---|---|
| H5a: podstawa, W5c_S na punktach egzaminu z prawdziwej podstawy | mediana ≤ 2 px | > 5 px |
| H5b: bez szkody dla reszty, W5c_S T0 i T3 − W5c | górna granica przedziału < 1 px | dolna > 1 px |

**H5c (opisowo).** Ile „nieruchomych” punktów ucznia leży naprawdę na podstawie, a ile na stole i tle? Spodziewam się większości na tle.

Nieruchoma własna podstawa i nieruchomy stół są nierozróżnialne z samej kontrolowalności. Uczeń może odkryć, że coś się nie rusza, ale nie to, że jest jego. Do przewidywania to nie przeszkadza. Do przynależności potrzebna jest inna wskazówka: styk z ruchomym członem 1 (zaprogramowane założenie „ciało jest spójne”) albo inny zmysł. Opiszę to w raporcie jako przypadek nierozróżnialny.

## Przypadki nierozróżnialne

Nie oczekuję, że uczeń je rozpozna:
1. Skala globalna (wszystkie długości i głębokości × α).
2. Ogniskowa wobec głębokości przy słabej perspektywie.
3. Głębokość punktu, który nigdy się nie rusza.
4. Własna nieruchoma podstawa wobec nieruchomego tła.
5. Cień ramienia, gdy oświetlenie nigdy się nie zmienia (rusza się dokładnie z komendami).
6. Zmiana lamp w trakcie ruchu (widać ją tylko w klatkach nieruchomych).

## Koszt

Podstawa szacunku [VERIFIED z logów etapów 4–5]:
- Dzieciństwo (200 odcinków, 1000 interakcji) trwa 25–27 min na robota przy 4 naraz i wolnym GPU (`czas_sym_s` w `dane_s212–219.npz`).
- Jedno dopasowanie W5c przy N = 1000 to 40–124 s (`info.W5c.czas_s`).
- Przy zajętym GPU (Blender) tempo spadło z ok. 7 do 2,2 odcinka/min, czyli ok. ×3.

| część | symulacja | obliczenia ucznia | zegar przy wolnym GPU |
|---|---|---|---|
| pilotaż na 199 (wszystkie nowe ścieżki kodu) | 1 dzieciństwo + 2d + 3 | ok. 10 min | 0,75 h |
| 1, 4, 5: dzieciństwo 224–235 + egzamin | 12 × ok. 30 min, 4 naraz | 7 dopasowań na robota (W5c ×4, W1 ×3), W5c_S i W5c_R bez dopasowań | 1,6 h + 0,4 h |
| 2a–2c | brak (zapisane modele + prawda MuJoCo) | widma, starty | 0,2 h |
| 2d | 20 interakcji + egzamin T0/T3 w nowym widoku, na robota | dopasowania K = 5, 10, 20 | 0,3 h |
| 3 | ok. 350 interakcji na robota | CEM | 0,6 h |
| wstępne 1 na 212–223 (poza werdyktem) | brak | 4 dopasowania na robota | 0,4 h |
| **razem** | | | **ok. 4,2 h** (przy Blenderze na GPU do ok. 10 h) |

- Pieniądze: 0 USD, bez AWS i płatnych API.
- Procesy: najwyżej 4 symulacje naraz plus strażnik limitu (≤ 5).
- Pamięć: dotąd ok. 1,5 GB na proces, czyli poniżej 75% RAM.

**Proponowany budżet:** 4,5 h obliczeń, twardy limit w strażniku, start tylko przy wolnym GPU.

Kolejność etapów, od najtańszego i najbardziej rozstrzygającego:
1. wstępne 1 na 212–223 (0,4 h);
2. pilotaż;
3. dopisek 6;
4. dzieciństwo 224–235 z testami 1, 4 i 5;
5. testy 2d i 3;
6. testy 2a–2c.

Etapy da się przerwać po każdym kroku.

## Ryzyka

- Detektor zmiany lamp może być na granicy czułości, gdy lampa zmienia głównie cienie, a mało jasność stołu. Pilotaż pokaże rozdzielenie; jeśli go nie ma, opiszę to przed dopiskiem 6, a nie po wynikach.
- Serwo wizualne bez kalibracji może wygrać z modelem ciała w celach w pudełku. To byłby uczciwy wynik negatywny dla H3.
- Model ciała nie jest dziś zapisywany (`w5c.robot` zapisuje tylko przewidywania). Nowy kod musi zapisywać łańcuch i chmurę, inaczej testy 2 i 3 wymagają ponownych dopasowań.
