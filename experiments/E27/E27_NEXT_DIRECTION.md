# E27: co dalej

19 grudnia 2026. Propozycja, nic z tego nie jest uruchomione.

## Jedno następne badanie: E28, odkrywanie ciała z obrazu

**Pytanie:** czy wynik E27.1 (robot sam znajduje kolejność przegubów i przewiduje ruchy poza zbadanym obszarem z błędem ok. 5 mm) przeżyje zamianę idealnego pomiaru czubka na obraz z kamery?

**Dlaczego to, a nie co innego:** w E27 każda liczba zależy od tego, że robot dostaje dokładne XYZ czubka z symulatora. Na prawdziwym SO-101 tego nie będzie. Jeśli wynik nie przeżyje zejścia na obraz, dalsze badania nad wyborem eksperymentów i adaptacją na S0 mówią mało o prawdziwym robocie.

**Jak (szkic):**
- `mujoco.Renderer`: jedna kamera RGB o nieznanym dla robota położeniu i orientacji, obraz np. 160×120. Czubek oznaczony kolorem, a detektor koloru daje położenie w pikselach (2D, bez głębi).
- Uczeń: łańcuch obrotowy jak M5 i kamera otworkowa z nieznanymi parametrami (położenie, orientacja, ogniskowa), dopasowywane razem. Robot dostaje wtedy klasę „łańcuch + kamera otworkowa” od człowieka i trzeba to jasno napisać.
- Kontrola: MLP na pikselach; M5 na S0 (górna granica z E27).
- Egzamin jak T0–T3, ale w pikselach i, dla oceny, w mm przez uprzywilejowaną projekcję wsteczną.
- Druga kamera jako wariant: czy dwa widoki przywracają wynik S0?
- „Zmiana kamery” jako prawdziwe przesunięcie i obrót w scenie z ponownym renderowaniem.

**Kryteria do zapisania przed biegiem (propozycja):** kolejność przegubów trafiona u ≥ 9 z 12 robotów; błąd T3 łańcucha ≤ 3 × T0; jeśli kolejność trafiona u ≤ 6 z 12, to wynik E27.1 nie przenosi się na obraz.

**Koszt (szacunek, bez pilotażu):** renderowanie ok. 1–3 ms na klatkę, więc dzieciństwo 1000 ruchów to sekundy. Dopasowanie łańcucha z kamerą to kilka razy więcej parametrów niż M5, więc pewnie 2–4 h obliczeń na 12 robotów. Pilotaż na 1–2 robotach przed decyzją.

## Kolejne, w tej kolejności

1. **Naprawić detektor zmian** (próg z odłożonych danych, nie z treningowych) i powtórzyć A1/A2 na zapisanych już danych. Mało obliczeń, a usuwa największą słabość E27.2.
2. **Wiedza o granicach ciała:** model odmów warstwy bezpieczeństwa uczony razem z modelem ciała, użyty przez reguły ciekawości. Bezpośrednio sprawdza hipotezę, dlaczego reguła E utknęła.
3. **Lepszy model napędów** (struktura serwa pierwszego rzędu z opóźnieniem zamiast wielomianu) i powtórzenie zmian wzmocnienia, masy i opóźnienia.
4. **L7:** druga zmiana ciała i powrót do starego (T8). Czy kolejna adaptacja idzie szybciej?
5. **E27.6 w warunkach, w których osobny eksperyment może się opłacić:** próba droga albo ryzykowna (kara za odmowę lub kolizję), cele częściowo nieosiągalne. Analiza matematyczna przewiduje, że wtedy D6 może wygrać z D.
6. Drugi rodzaj ciała (np. ramię 2-członowe z `src/sim/arm.py`) dla wszystkiego powyżej.

## Czego nie robić

- Nie dokładać kolejnych reguł ciekawości na S0. E27.3 pokazuje, że przy modelu łańcucha różnice między regułami wynoszą dziesiąte części milimetra.
- Nie przenosić niczego na fizyczne ramię przed E28.
