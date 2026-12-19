# E27: audyt obserwacji — co robot naprawdę dostaje

19 grudnia 2026, ok. 9:45. Tylko odczyt kodu i jeden przykładowy przebieg. Implementacja niezmieniona; eksperymenty liczyły się w tym czasie dalej.

## Krótko

**Robot nie dostaje obrazu z kamery.** Wszystkie wyniki E27 dotyczą wariantu S0: robot dostaje **dokładne współrzędne XYZ czubka szczęki prosto z MuJoCo**, z dodanym szumem 1 mm, w układzie związanym z podstawą. Działa to jak idealnie skalibrowany zewnętrzny system śledzenia, którego na prawdziwym SO-101 nie ma. **S2 (kamera RGB) nie zostało zaimplementowane. S1 (5 znaczników) jest liczone, ale żaden model go nie używa.** „Zmiana kamery” w E27.2 to dodanie stałego wektora do współrzędnych, a nie zmiana renderowanego obrazu.

## Odpowiedzi na 8 pytań

| Pytanie | Odpowiedź | Gdzie w kodzie |
|---|---|---|
| 1. Surowy obraz RGB? | **Nie.** Nigdzie nie ma renderowania. Wariant S2 jest tylko zaplanowany | brak `mujoco.Renderer` w `experiments/E27/` |
| 2. XYZ wprost z MuJoCo? | **Tak.** `d.xpos` i `d.xmat` ciała `Fixed_Jaw` plus stały punkt na szczęce plus szum N(0; 1 mm) | `cialo.py`, `_znaczniki` i `wykonaj` |
| 3. Dokładne kąty przegubów? | **Nie dokładne, ale prawie.** Dostaje każdy kąt po przetasowaniu kanałów, z losowym znakiem, stałym przesunięciem (±0,2 rad) i szumem 0,003 rad. To odpowiada prawdziwym enkoderom; nie dostaje przy tym informacji, który kanał to który przegub | `cialo.py`, linia z `e = s.znak * s.d.qpos[s.perm] + ...` |
| 4. Położenie podstawy? | **Pośrednio tak.** Podstawa stoi w początku układu MuJoCo, a współrzędne czubka są podawane w tym układzie. Robot nie dostaje więc liczby „gdzie jest podstawa”, ale wszystkie pomiary są względem niej. Podstawa się nie rusza | XML: `<body name="Base">` bez przesunięcia |
| 5. Parametry i położenie kamery? | **Kamery nie ma.** Współrzędne są już w układzie podstawy, co odpowiada **idealnej znajomości położenia i parametrów kamery** (wiedza uprzywilejowana) | jw. |
| 6. Głębokość? | **Tak, pełna:** trzy współrzędne, w tym odległość od „kamery”. Na prawdziwym robocie wymagałoby to kamery głębi albo stereo i kalibracji | jw. |
| 7. Czy M5 dostaje coś niedostępnego czujnikom? | **Dane: nie ponad S0.** `M5.fit(E, Y)` dostaje tylko odczyty enkoderów i XYZ czubka. **Ale samo S0 jest uprzywilejowane** (pytania 2, 5, 6). Do tego M5 ma od człowieka klasę modelu („łańcuch obrotowych przegubów”, 6 przegubów, każdy kanał to jeden przegub). Nie dostaje kolejności, osi ani długości | `modele.py`, `class M5`; wywołanie w `e27_1.py` |
| 8. „Zmiana kamery” w E27.2? | **Przekształcenie matematyczne.** Do wszystkich zwracanych współrzędnych dodawany jest wektor [20, −15, 10] mm. Bez obrotu, bez zmiany obrazu | `cialo.py`: `s.kam[:] = [0.02, -0.015, 0.01]`, a w `wykonaj` `... + s.kam` |

## Prawdziwy przykład (robot 0, pierwsze 3 gaworzenia)

```text
Polecenia C [3,6] (wysyła uczeń):
 [[ 0.      0.      0.      0.      0.3009  0.4565]
  [-0.4997  0.      0.      0.      0.3009  0.2878]
  [-0.4997  0.      0.      0.      0.1188  0.2878]]
Enkodery E [3,6] (WEJŚCIE modeli ciała, rad, przetasowane, ze znakiem, przesunięciem i szumem):
 [[-1.3642  1.5277  0.1992 -0.6399  0.4006  1.2496]
  [-2.1958  1.5263  0.1949 -0.6407  0.4008  0.799 ]
  [-2.2023  1.5268  0.1921 -0.6457  0.071   0.8017]]
Obserwacja S0 Y [3,3] (CEL nauki, metry, układ podstawy, szum 1 mm):
 [[ 0.1917 -0.3418  0.2582]
  [ 0.0802 -0.1646  0.4505]
  [ 0.0399 -0.1859  0.4505]]
Odmowy warstwy bezpieczeństwa: [False False False]
Poprzednie enkodery Ep (wejście modelu napędów razem z C):
 [[-1.3643  1.5252  0.1923 -0.6361 -0.1482  0.0375]
  [-1.3642  1.5277  0.1992 -0.6399  0.4006  1.2496]
  [-2.1958  1.5263  0.1949 -0.6407  0.4008  0.799 ]]
--- ukryte przed uczniem ---
prawdziwe kąty qpos: [ 0.2189 -2.4009  1.4877  0.0016 -0.7644  0.788 ]
perm: [1 2 3 5 0 4]   znak: [ 1  1  1 -1  1 -1]   przesunięcia: [ 0.1965 0.0377 0.1895 0.1473 -0.1456 0.0334]
S1 (5 znaczników, liczone, NIEUŻYWANE przez żaden model):
 [[ 0.0399 -0.1859  0.4505] [ 0.0082 -0.0739  0.1191] [ 0.0078 -0.0861  0.3314] [-0.023 -0.1414 0.4667] [-0.0089 -0.0104 0.2217]]
Zmiana 'kamera': różnica S0 przy tym samym poleceniu [mm]: [ 20. -15.  10.]
```

Czubek stoi tu ok. 0,45 m nad podłogą, a obserwacja to po prostu trzy liczby: x, y, z w metrach.

## Kod, który tworzy obserwację

```python
# experiments/E27/cialo.py
def _znaczniki(s, d):
    return np.array([d.xpos[s.bid[b]] + d.xmat[s.bid[b]].reshape(3, 3) @ np.array(p) for b, p in ZNACZNIKI])

def wykonaj(s, c, zapis=False):
    ...
    e = s.znak * s.d.qpos[s.perm] + s.off + s.enk + s.r.normal(0, 0.003, 6)               # enkodery
    z = s._znaczniki(s.d) + s.kam + s.r.normal(0, 0.001, (5, 3))                            # XYZ z MuJoCo
    return (e, z[3], z[s.zperm], odm, tor) if zapis else (e, z[3], z[s.zperm], odm)         # S0 = z[3] (czubek)

# experiments/E27/e27_1.py (tak samo w e27_2, e27_3, e27_5)
D = dziecinstwo(c, N, seed); ok = ~D["O"]; E, Y = D["E"][ok], D["Y"][ok]
m = M.M5(seed=seed).fit(E, Y)          # M5: tylko E i Y
m = M.M4(kol, seed=seed).fit(E, Y)     # M4: dodatkowo PRAWDZIWA kolejność `kol` z c.perm (uprzywilejowane, ujawnione)
```

## Kto co wie

| Informacja | Uczeń (model ciała i wybór ruchów) | Trener (kod, który uczy model) | Planista (E27.5, E27.6) | Ewaluator i projektant |
|---|---|---|---|---|
| polecenia, które sam wysłał | tak | tak | tak | tak |
| enkodery (przetasowane, z przesunięciem, szumem) | tak | tak | tak (przez model napędów) | tak |
| XYZ czubka z MuJoCo, szum 1 mm (S0) | **tak (uprzywilejowane)** | tak | tak, ze swoich prób | tak |
| odmowa warstwy bezpieczeństwa (1 bit) | tak | tak | tak | tak |
| czas | **nie jako wejście**: każda interakcja trwa stałe 0,6 s, czasu nie podaje się modelom | – | – | – |
| historia poleceń | tylko bieżące polecenie i poprzedni odczyt enkoderów | jw. | jw. | – |
| klasa „łańcuch obrotowy” | M4 i M5 tak, MLP nie | **tak, wpisana w kod modelu** | – | – |
| prawdziwa kolejność przegubów (`perm`) | nie | **M4: tak (uprzywilejowane)**; E27.3 reguła G: tak (ujawnione); E27.3 model oceniający: tak | nie | tak |
| prawdziwe kąty, długości, kinematyka | nie | nie | **tylko reguła G (kontrola uprzywilejowana)** | tak: B0, egzaminy, testy przyczynowe (`prawda`, `katy`) |
| gdzie jest „dziura” T1 (kanały ramienia i łokcia) | nie | nie | nie | **projektant użył `perm`**, żeby wyciąć dziurę z gaworzenia; uczeń dostaje dane już bez niej |
| cele do sięgania | dostaje sam punkt celu | – | tak | wybrane prawdziwą symulacją jako osiągalne |
| rodzaje możliwych zmian ciała | nie | – | – | **diagnoza w E27.2 porównuje hipotezy wymyślone przez człowieka** (przesunięcie obserwacji, enkoder kanału, geometria, napęd) |

## Co z tego wynika dla wniosków

1. **Wszystkie wyniki E27 to górna granica.** Na prawdziwym robocie czubek trzeba by mierzyć kamerą, z błędem większym i nierównym niż 1 mm, z nieznanym położeniem kamery i bez pełnej głębi z jednego obrazu.
2. **„Robot odkrył kolejność przegubów” dotyczy przypadku idealnego pomiaru czubka.** Nie wiemy, czy przeżyje to zamianę S0 na obraz.
3. **„Zmiana kamery” jest najłatwiejszą możliwą wersją:** czyste przesunięcie bez obrotu. Prawdziwe przesunięcie kamery dałoby też obrót, zmianę skali i zniekształcenia. Wynik „4,4 mm po jednej interakcji” nie przenosi się na prawdziwą kamerę.
4. **Czas i dłuższa historia poleceń**, wymienione w poleceniu jako wejście, **nie zostały podane modelom.** To uproszczenie mojej implementacji.
5. **Wiedza projektanta w danych:** wycięcie dziury z gaworzenia korzysta z prawdziwej kolejności kanałów. To decyzja o programie dzieciństwa, a nie informacja dla ucznia, ale trzeba ją ujawnić.

## Co trzeba by zrobić, żeby było uczciwie wobec prawdziwego robota (bez zmian teraz)

- S2: render z `mujoco.Renderer` z kamery o nieznanym położeniu, detekcja czubka w obrazie (2D) przez prosty detektor koloru, bez głębi. Model musiałby wtedy uczyć się także rzutowania.
- Zmiana kamery jako prawdziwe przesunięcie i obrót kamery w scenie, z ponownym renderowaniem.
- Czas i historia poleceń jako wejście, jeśli badamy dynamikę, a nie tylko pozycje ustalone.
