# E27: audyt przestrzeni ruchów i co da się z nich wywnioskować

18 grudnia 2026. Liczby: `logs/E27/audyt_akcji.json` (robot audytowy 950, prawdziwa symulacja). To audyt projektanta, a nie doświadczenie ucznia.

## Co zbadałem

- **729 kombinacji** {−δ, 0, +δ} dla 6 kanałów, z 9 stanów (start, 6 losowych, blisko granic, łokieć wyprostowany), przy trzech amplitudach δ = 0,02; 0,1; 0,3 (w jednostkach polecenia, gdzie cały zakres to [−1, 1]). Razem 19 683 ruchów.
- Do tego: odwracalność, cykl tam i z powrotem, dwie drogi do tego samego polecenia, polecenie poza zakresem, opóźnienie 0,4 s, losowe polecenia z całego zakresu.

## Wyniki

| Klasa ruchu | Co pokazał audyt | Czego uczeń może się z niej nauczyć |
|---|---|---|
| ruch jednego kanału | ruch czubka 3–190 mm zależnie od kanału i amplitudy | kolumnę lokalnego Jacobianu: kierunek i wielkość skutku |
| kanał bez skutku | jeden kanał (szczęka) przesuwa czubek najwyżej o 2–3 mm, czyli w granicach szumu; obrót nadgarstka o 3–11 mm | że kanał nie rusza obserwowanym punktem (szczęka) albo prawie nie rusza (obrót wokół osi blisko czubka) |
| dwa i więcej kanałów | przy δ = 0,02 skutek jest sumą pojedynczych z dokładnością do szumu (mediana 4–6 mm); przy δ = 0,1 odchylenie 7–12 mm; przy δ = 0,3 54–111 mm | małe ruchy: zależność lokalnie liniowa; duże: wyraźne interakcje kanałów, czyli nieliniowa geometria |
| rząd lokalnego Jacobianu | zawsze 3 (położenie 3D) przy 6 kanałach | czubek ma 3 stopnie swobody; 2–3 kanały są nadmiarowe, więc ten sam punkt da się osiągnąć różnie (T5) |
| osobliwość (łokieć wyprostowany) | więcej ruchów bez widocznego skutku (15 z 729 przy δ = 0,02) i większa nieliniowość | utrata kierunków ruchu w pewnych ustawieniach |
| odwracalność i cykl | powrót do startu z dokładnością 0,7–2,7 mm (szum) | ciało jest odwracalne; brak pamięci stanu poza położeniem |
| dwie drogi do tego samego polecenia | różnica 3,8 mm | położenie zależy tylko od polecenia, nie od drogi (brak histerezy powyżej szumu) |
| polecenie poza zakresem | różnica 0,017 rad, czyli szum | polecenie jest przycinane do zakresu; poza nim nie da się niczego dowiedzieć |
| opóźnienie 0,4 s | zmienia odczyt o 42 mm | opóźnienie widać tylko dlatego, że odczyt jest w stałej chwili 0,6 s |
| odmowy bezpieczeństwa | 28% losowych poleceń z całego zakresu; w stanie „blisko granic” odmowa wszystkich 729 | granica bezpieczeństwa (podłoga); uczeń widzi tylko „odmowa”, nie jej przyczynę |
| kontakty z otoczeniem | brak: kolizje wyłączone, jest tylko odmowa przy podłodze | nic o kontakcie: **świadome ograniczenie E27** |

## Co jest identyfikowalne (S0: tylko położenie czubka + enkodery)

1. **Odwzorowanie enkodery → czubek** jest w pełni identyfikowalne w obszarze, który uczeń odwiedził: to zwykła funkcja ciągła.
2. **Parametry łańcucha** (oś i punkt każdego przegubu, punkt czubka): identyfikowalne tylko z dokładnością do przekształceń, które nie zmieniają przewidywań. Należą do nich przesunięcie punktu na osi, stałe przesunięcia enkoderów (wchłaniane przez następne człony) i znak osi razem ze znakiem enkodera. Długości członów nie są osobno identyfikowalne bez założenia o budowie przegubu.
3. **Kanał szczęki:** jego oś i punkt są **nieidentyfikowalne** z S0, bo nie rusza czubkiem. Tak samo jego miejsce w łańcuchu (stąd w kryterium P4 kolejność różniąca się tylko miejscem szczęki liczy się jako trafiona).
4. **Orientacja chwytaka:** nieidentyfikowalna z S0 (jeden punkt). Błędu orientacji nie mierzę; wymagałoby to S1 (kilka znaczników) albo kamery (S2).
5. **Kolejność pozostałych przegubów:** w zasadzie identyfikowalna (różne kolejności dają różne funkcje), ale gdy czubek leży blisko osi obrotu nadgarstka, kolejności różniące się zamianą przegubów nadgarstka dają bardzo podobne przewidywania. **Spodziewam się tu pomyłek** (pilotaż: robot 901).
6. **Napędy:** polecenie → kąt jest identyfikowalne (prawie liniowe, z małym ugięciem od grawitacji, ok. 0,01–0,02 rad). Masa wpływa tylko przez to ugięcie, więc +0,3 kg będzie trudno zauważyć.

## Gdzie można oszukać miarę albo wyciec informacja

- **Wyciek z symulatora:** S0 to dokładny punkt z symulatora z szumem 1 mm. Na prawdziwym robocie kamera dałaby większy i nierówny błąd. Wyniki E27 to więc **górna granica** możliwości.
- **Warstwa bezpieczeństwa** używa prawdziwej kinematyki. Uczeń może pośrednio uczyć się z odmów, gdzie jest podłoga. To dodatkowa informacja (1 bit na odmowę), ujawniam ją.
- **Egzamin:** T1 to „dziura” w dwóch kanałach (ramię i łokieć). Wybrałem je, znając budowę; uczeń jej nie zna.
- **Nagroda za sięganie** (E27.5): odległość czubka od celu. Nie da się jej oszukać bez faktycznego zbliżenia czubka. Można ją jednak spełnić inaczej, niż zamierzał projektant (inna konfiguracja tego samego punktu), co nie jest błędem.
- **Ciekawość błędem przewidywania** może utknąć przy szumie: tu szum jest mały i stały, więc ten problem raczej nie wystąpi. To ograniczenie realizmu, a nie zaleta metody.
