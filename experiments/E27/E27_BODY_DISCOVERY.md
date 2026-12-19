# E27.0: co robot sam ustalił o swoim ciele

19 grudnia 2026. Liczby: `logs/E27/analiza.json` (12 robotów 0–11), `logs/E27/e27_1/`. Wynik potwierdzający (kryteria zapisane przed biegiem).

## Co dostał, a czego nie

| Robot dostał | Robot nie dostał |
|---|---|
| 6 kanałów poleceń w [−1, 1] (kolejność i znaki losowe dla każdego robota) | długości członów, osie, kolejność przegubów, kinematykę, Jacobian, zakresy |
| zaszumione odczyty enkoderów (losowe przesunięcia ±0,2 rad) | nazwy i funkcje kanałów |
| położenie czubka szczęki z szumem 1 mm (S0, **uprzywilejowane**: dokładny punkt z symulatora) | żadnego gotowego ruchu ani definicji „dobrego ruchu” |
| odmowę, gdy polecenie zeszłoby pod podłogę (1 bit) | |
| **w modelach M4 i M5: klasę „łańcuch przegubów obrotowych”** (od człowieka) | w M5 kolejności przegubów |

## Co ustalił (dzieciństwo 1000 gaworzeń, 12 robotów)

| Własność ciała | Jak | Wynik |
|---|---|---|
| który kanał rusza obserwowanym punktem | regresja liniowa skutku na odczyty | kanał szczęki wskazany jako bez wpływu u wszystkich robotów, u których M5 znalazł kolejność (kolejność „trafiona” 12/12 przy 100 i 1000 gaworzeń) |
| kolejność przegubów (która część jest „za” którą) | przegląd 120 kolejności + konkurujące hipotezy na odłożonych danych (M5) | **12 z 12 robotów** (dokładnie ta sama kolejność 10 z 12; w 2 innych różniło się tylko miejsce szczęki, które przy samym czubku jest nieustalalne). Przy 100 gaworzeniach też 12 z 12 (dokładnie: 5) |
| kierunek i wielkość skutku, zależność od ustawienia | parametry łańcucha (oś i punkt każdego przegubu) | błąd 2,7 mm w obszarze dzieciństwa przy szumie 1,6 mm (prawdziwa kinematyka) |
| skutki wielu kanałów naraz | T2: 4–6 kanałów naraz, w dzieciństwie najwyżej 2 | M5 2,7 mm (jak T0), MLP 3,1 mm (jak T0) |
| polecenie → kąt (napędy) | regresja wielomianowa po wszystkich kanałach | 0,014 rad w obszarze dzieciństwa, **0,041 rad poza nim** (model napędów nie ma struktury i źle ekstrapoluje) |
| zasięg i ograniczenia | nie modelowane wprost | **nie sprawdzone**: robot nie buduje mapy zasięgu, tylko odmowy warstwy bezpieczeństwa (49 na 1000 ruchów) |

## Najważniejsze zastrzeżenie

Robot **nie odkrył, że jest łańcuchem przegubów**. Tę klasę modeli podałem ja. Odkrył kolejność przegubów i ich parametry w obrębie tej klasy. To jest identyfikacja struktury z podanej rodziny (kalibracja z wyborem kolejności), a nie odkrywanie anatomii od zera. Uczeń bez żadnej wiedzy o ciele (MLP) niczego takiego nie ustalił: przewiduje dobrze tylko tam, gdzie był.

## Czy to jest nowe

Nie jako metoda: kalibracja kinematyczna i wybór struktury spośród hipotez są znane (Hollerbach i Wampler 1996, Sturm 2009, Bongard 2006). Nowe jest tylko to, że tu kolejność ustala się **z samego czubka i enkoderów**, bez znaczników na każdej części, u 12 z 12 robotów i już po 100 ruchach. Sturm 2009 wymagał znaczników 6D na każdej części. Nie sprawdzałem, czy działa to przy prawdziwej kamerze zamiast S0.
