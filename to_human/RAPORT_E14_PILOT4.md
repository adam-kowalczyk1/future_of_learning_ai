# E14 — pilot z 4× większym budżetem (2026-12-12)

**Krótko:** na nowych prawach z znanych rodzin (T1–T3b) wyniki wyszły ponad zero. Na nowej rodzinie (T4) prawie nic: 1 wygrana gra na 30 u B i u C, 0 u A i AL. Na G⁺ wszystkie ramiona mają 0. To jedno ziarno, więc to sprawdzenie działania, nie tendencja.

Ustawienia: 1 ziarno, pula wszystkich 856 praw treningowych, 240 tys. ruchów i 8000 kroków nauki na ramię, Mac, 0 USD.

## Ruchy do kryterium (mniej = lepiej; 31 = nie doszła w 30 ruchach)

| | znane T0 | nowa wartość T1 | nowa para T2 | nowe złożenie T3a | głębsze T3b | **nowa rodzina T4** | G⁺ |
|---|---|---|---|---|---|---|---|
| **AL** — A z losowymi aliasami | 26,7 | **26,1** | 26,5 | 25,2 | 28,8 | 31,0 | 31,0 |
| **A** — własne eksperymenty | 26,7 | 30,1 | 28,4 | 22,9 | 29,7 | 31,0 | 31,0 |
| **B** — losowe | 27,7 | 30,2 | 28,5 | 26,4 | 31,0 | 30,5 | 31,0 |
| **C** — naśladowanie Bayesa | **11,4** | 27,3 | 27,4 | **18,2** | **26,5** | 30,2 | 31,0 |
| **D** — A z pomieszaną lampą (kontrola) | 30,1 | 31,0 | 30,1 | 27,0 | 31,0 | 31,0 | 31,0 |
| *uczeń bayesowski (zna całą gramatykę)* | – | 10,9 | 10,5 | 11,3 | 15,2 | 12,0 | 31,0 |
| *gracz znający prawa z treningu, bez lampy* | – | 23,7 | 27,9 | 22,0 | 24,4 | 29,3 | 30,9 |

(Uczniowie odniesienia grali na tych samych prawach, ale na innych przykładach.)

## Co z tego widać (tylko jako sprawdzenie działania)
- **Kontrola D działa:** z pomieszaną lampą sieć jest najgorsza prawie wszędzie, czyli pozostałe ramiona naprawdę korzystają z odpowiedzi świata.
- **AL na nowej wartości (T1):** 26,1 ruchu wobec 30,1 u A. Aliasy mogły pomóc, ale to 1 ziarno.
- **Słabo w porównaniu z odniesieniami:** na nowych prawach sieci są zwykle na poziomie gracza, który zna prawa z treningu i ignoruje lampę, albo gorzej. Tylko C wyraźnie go wyprzedza na T3a.
- **A uczy się z własnych gier:** pole we własnych grach rośnie z rundy na rundę, u A od 0,08 do 0,18, u AL od 0,07 do 0,17. U D nie rośnie (0,09 → 0,07).

## Czas
Jedno ziarno przy jednej wielkości puli (5 ramion) to ok. 5,6 h na Macu. Główną część zajmują własne gry ramion A, AL i D.
- **Pełny bieg główny** (pule 10, 100 i 856 × 12 ziaren × 5 ramion): ok. 200 h na Macu.
- **Na wynajętej maszynie**, która liczy 8 komórek naraz: ok. 1 doba.

Pliki: `logs/E14/r2_*_N0_s0_b240k.*`, `logs/E14/pilot4.log`, `logs/E14/analiza.json`.
