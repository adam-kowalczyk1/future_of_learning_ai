# E28: integracja sceny SO-101 i izolowany interfejs ucznia (pilotaż techniczny)

19 grudnia 2026. Tylko integracja i pilotaż, bez treningu i bez prerejestracji, bo nie ma tu żadnego porównania uczniów. Istniejące środowisko SO-ARM100 (`src/sim/so100.py`, E27) zostało nietknięte.

## 1. Co to za środowisko

`lerobot/so101-tabletop-mujoco` istnieje na Hugging Face [VERIFIED]:
- repozytorium modelu, Apache-2.0, 18,4 MB;
- przypięte do commita `e68145d8bd793c27fa2c13e31369a616895c5acb`;
- pobrane do `data/so101_tabletop/` (poza gitem) skryptem [pobierz_so101.sh](pobierz_so101.sh), z sumą kontrolną trzech głównych plików.

Zawartość:
- **Ramię:** `robotstudio_so101/so101.xml` z MuJoCo Menagerie (commit `0059d433`), wywodzi się od TheRobotStudio SO-ARM100. Ma 19 siatek STL i kamerę `wrist_cam` na chwytaku.
- **Scena:** `so101_tabletop.xml` zawiera:
  - stół 80×80 cm, cztery klocki 3 cm i zielone pudełko;
  - dwie lampy: kierunkową z góry i punktową z cieniem;
  - kamery `front` (0,5 m przed robotem, fovy 60°) i `top`.
- **`env.py`:** środowisko Gymnasium dla LeRobot EnvHub. **Przeczytane, nieuruchomione.**

Czego z `env.py` nie da się użyć dla naszego ucznia:
- `step()` zwraca nagrodę (odsetek klocków w pudełku), `terminated` i `info` z liczbą klocków.
- `agent_pos` podaje dokładne kąty stawów w stopniach, bez szumu i bez przesunięcia zera.
- Chwytak ma skalę 0–100, a pozostałe stawy stopnie, więc sam zakres zdradza, który kanał to chwytak. Nazwy stawów są w metadanych.
- Losowanie kamery w `env.py` dotyczy tylko położenia (±1 cm), nie orientacji.
- W XML wszystkie cztery klocki stoją w tym samym punkcie i rozsuwa je dopiero losowanie w `env.py`. Bez niego klocki na starcie się rozpychają. U nas dostają stałe, rozłączne miejsca.

**Co bierzemy:** scenę, ramię, siatki, kamery i lampy, czyli całą infrastrukturę obrazu. Model kompilujemy tak jak `env.py` (`MjSpec.attach` w punkcie `so101_mount`, opcje fizyki ramienia), ale własnym kodem.

## 2. SO-ARM100 (E27) a SO-101: porównanie

Liczone na samych ramionach, bez stołu, w `pilot_integracja.py`. Liczby z `logs/E28/integracja/wynik.json`.

| | SO-ARM100 (Menagerie `trs_so_arm100`, E27) | SO-101 (Menagerie `robotstudio_so101`) |
|---|---|---|
| odległości między kolejnymi osiami stawów [mm] | 107,0 / 116,0 / 135,0 / 60,1 | 64,8 / 116,0 / 135,0 / 63,7 |
| kąty między kolejnymi osiami | 90° / 0° / 0° / 90° | 90° / 0° / 0° / 90° |
| od zgięcia nadgarstka do czubka [mm] | 160,5 (punkt czubka z E27) | 160,6 (`gripperframe`) |
| masa ramienia [kg] | 0,609 | 0,498 |
| serwo: kp / kv | 50 / 4,5–5,1 (tłumienie krytyczne) | 998 / 2,73 |
| maks. moment [N·m] | 3,5 | 2,94 |
| bezwładność wirnika / tłumienie / tarcie | 0,1 / 0 / 0,1 | 0,028 / 0,6 / 0,052 |
| krok fizyki [s] | 0,002 | 0,005 (u nas 1/210, by 30 kroków sterowania/s było całkowite) |
| zakres barku [rad] | −3,32 … 0,17 | −1,75 … 1,75 (to samo 200°, inne zero) |
| skok 0,3 rad, łokieć: czas do 90% / przeregulowanie | 210 ms / brak | 100 ms / 18% |
| skok 0,3 rad, bark: czas do 90% / przeregulowanie | 222 ms / brak | 100 ms / 30% |
| ugięcie barku pod ciężarem (ramię poziomo) | 11,2 mrad | 0,6 mrad |
| kolizje | wyłączone w E27 | włączone (ramię, stół, klocki) |

Co z tego wynika:
- **Geometria** ramienia i przedramienia jest ta sama: 116 i 135 mm, takie same osie. Różni się odcinek od podstawy do barku (65 wobec 107 mm) i masa.
- **Napędy** są inne. SO-101 jest szybki, sztywny i przeregulowany. SO-ARM100 jest wolny i miękki, ugina się 20× bardziej.
- Autor `so101.xml` sam zaznacza w komentarzu, że te wzmocnienia to nie jest wierna kopia prawdziwego serwa STS3215.
- Wniosek: wyniki E27 o napędach (wzmocnienie, masa, opóźnienie) nie przenoszą się automatycznie na SO-101. Kinematyka powinna się przenieść.

## 3. Interfejs ucznia: `src/sim/so101_zmysly.py`

**Izolacja procesów:**
- Symulator działa w **osobnym procesie**. Proces ucznia w ogóle nie importuje mujoco (sprawdza to test).
- Uczeń dostaje uchwyt `Zmysly` z dwiema metodami: `krok(komenda, okresy)` i `obserwuj()`. Uchwyt trzyma tylko jedno łącze.
- Na łączu ucznia symulator przyjmuje tylko te dwie wiadomości. Każda inna, np. „prawda” albo „kamera”, dostaje odmowę i nic nie zmienia.
- Eksperymentator ma osobne łącze (`Swiat`): zmienia kamerę, światło, cienie, ruchomy przedmiot i pozę. Do **oceny** dostaje prawdę: kąty, XYZ, położenia klocków, maskę segmentacji ramienia.

**Co dostaje uczeń** (i nic więcej):

| klucz | co | typ |
|---|---|---|
| `rgb` | obrazy z kamer ucznia, domyślnie `front` 240×320 (`wrist_cam` opcjonalnie) | krotka `uint8 (H, W, 3)` |
| `enkodery` | 6 kanałów: znormalizowany kąt + nieznane przesunięcie (±0,05) + szum (0,002) | `float32 (6,)` |
| `komenda` | ostatnia własna komenda | `float32 (6,)` w [−1, 1] |
| `czas` | czas symulacji [s] | `float` |

**Ujednolicenie kanałów:**
- Każdy kanał przyjmuje [−1, 1] liniowo na cały zakres swojego napędu, także chwytak.
- Szum i przesunięcie enkodera są w tych samych jednostkach dla wszystkich kanałów, więc ani zakres, ani szum nie zdradzają chwytaka.
- Kolejność i znak kanałów są losowe dla każdego robota, jak w E27. Chwytak trafił na różne kanały u 8 robotów testowych.

**Zablokowane:** nagroda, `info`, `terminated`/`truncated`, prawdziwe XYZ, głębia, segmentacja, nazwy stawów, model i dane MuJoCo.

## 4. Pełny przykład danych przekazanych do modelu

Uczeń wysyła `("krok", [0.1, -0.2, 0.0, 0.3, -0.1, 0.05], 1)`, czyli jeden okres 1/30 s. Dostaje:

```
rgb       = (array uint8 (240, 320, 3),)   # logs/E28/integracja/przyklad_rgb.png (bezstratnie), sha256 37829d5e…; piksel [0,0] = [218, 215, 205]
enkodery  = [-0.3177, -0.5923, -0.3075, 0.0340, -0.0742, -0.5358]   # float32
komenda   = [ 0.1000, -0.2000,  0.0000, 0.3000, -0.1000,  0.0500]   # float32
czas      = 0.0333
```

- Te same dane co do bitu są w `logs/E28/integracja/przyklad_obserwacja.npz`.
- Enkodery są daleko od komendy, bo ramię po 1/30 s dopiero rusza z pozy startowej.
- Widok obu kamer, które może dostać uczeń, jest w `logs/E28/integracja/kamery_front_i_nadgarstek.png`.

## 5. Sześć testów

Wynik: **6 z 6 zaliczonych** (po poprawkach z punktu 7).

Jak liczone:
- Piksel jest „zmieniony”, gdy któryś kanał różni się o więcej niż 10 poziomów.
- Maska ramienia pochodzi z segmentacji i służy wyłącznie do oceny.
- Progi zaliczenia ustaliłem w skrypcie przed pierwszym przebiegiem. Testy 1 i 2 najpierw oblały przez błąd z punktu 7, a progów nie zmieniałem.

| test | zmienione piksele | z tego poza ramieniem | max zmiana enkodera | warunek | wynik |
|---|---|---|---|---|---|
| 1. ta sama poza, kamera przesunięta o 3/−2/2 cm | 32,5% | 50,3% | 0,0072 (szum) | obraz się zmienia, enkodery nie | zaliczony |
| 2. ta sama poza, kamera obrócona o 6° | 38,6% | 50,5% | 0,0064 (szum) | j.w. | zaliczony |
| 3. ta sama kamera, inna poza (komenda +0,25) | 61,8% | 44,6% (cień) | 0,25 | enkodery się zmieniają, mniej niż połowa zmian poza ramieniem | zaliczony |
| 4. robot stoi, czerwony klocek krąży | 4,5% | 100% | 0,0024 (szum) | ≥ 90% zmian poza ramieniem | zaliczony |
| 5. robot stoi, zmienia się światło | 82,3% | 89,0% | 0,0061 (szum) | obraz się zmienia, enkodery nie | zaliczony |
| 6. ruch robota a jego cień | 31,3% | 10 648 px | 0,31 | z cieniami > 3× więcej zmian poza ramieniem niż bez | zaliczony (10 648 wobec 193 px) |

Obrazy: [logs/E28/integracja/arkusz_testow.png](../../logs/E28/integracja/arkusz_testow.png), w kolumnach przed, po i mapa zmian.

Ważne dla E28:
- Gdy robot się rusza, **prawie połowa zmienionych pikseli leży poza ramieniem**. To przede wszystkim cień.
- Uczeń, który uzna za „ciało” wszystko, co zmienia się razem z jego komendą, weźmie cień za część siebie.
- Zmiana światła przy nieruchomym robocie zmienia 82% obrazu. Detektor zmian ciała oparty na surowych pikselach będzie alarmował.

## 6. Testy jednostkowe wycieku: `tests/test_so101_zmysly.py`

Osiem testów, wszystkie przechodzą:
1. tylko dozwolone klucze i typy, a `krok` nie zwraca krotki z nagrodą;
2. uchwyt ucznia bez obiektów symulatora;
3. łącze ucznia odrzuca wiadomości eksperymentatora;
4. **proces ucznia nie ładuje mujoco**;
5. enkodery mają szum ok. 0,002 i niezerowe przesunięcie, nie są prawdą;
6. jednakowy zakres komend i chwytak na różnych kanałach u różnych robotów;
7. obraz to zdjęcie, a nie mapa etykiet;
8. brak XYZ chwytaka w wartościach liczbowych.

**Sprawdzenie, że testy łapią wyciek:**
- dodanie `"nagroda"` do obserwacji oblewa 2 testy;
- usunięcie szumu i przesunięcia z enkoderów oblewa 1 test;
- po przywróceniu kodu przechodzi 8 z 8.

## 7. Błędy i ograniczenia

- **Mój błąd:** po zmianie kamery albo lampy nie wołałem `mj_forward`, więc obraz się nie zmieniał i testy 1 i 2 oblały. Poprawione.
- **Mój błąd:** w pierwszym porównaniu napędów SO-101 stał w scenie z klockami i uderzał w nie, stąd błędy rzędu 0,2–0,4 rad. Porównanie liczę teraz na samym ramieniu.
- **Pierwsza kontrola testu 6 była zła:** zgaszenie lampy punktowej zostawiało cień od lampy kierunkowej. Teraz kontrola wyłącza cienie we wszystkich lampach.
- **Kolizje są włączone:** ramię może uderzyć w stół i klocki. W E27 kolizje były wyłączone i była warstwa bezpieczeństwa (czubek ≥ 3 cm nad podłogą). Tu jej jeszcze nie ma.
- **Tempo:** ok. 70 kroków ucznia na sekundę przy jednej kamerze 240×320, łącznie z renderowaniem i przesyłem między procesami.
- **Ścieżka do czcionki:** `arkusz.py` używa czcionki macOS (Arial), tylko do podpisów.
- **Czego nie zrobiłem:**
  - nie ma ucznia ani treningu;
  - nie ma losowania położenia i orientacji kamery dla każdego robota (eksperymentator ma do tego `Swiat.kamera`, ale nie jest wpięte w ziarno robota);
  - nie ma zmian ciała;
  - nie ma prerejestracji E28.

## Pliki

- [src/sim/so101_zmysly.py](../../src/sim/so101_zmysly.py): interfejs.
- [tests/test_so101_zmysly.py](../../tests/test_so101_zmysly.py): testy wycieku.
- [pilot_integracja.py](pilot_integracja.py), [arkusz.py](arkusz.py), [pobierz_so101.sh](pobierz_so101.sh).
- `logs/E28/integracja/`: `wynik.json`, obrazy testów, przykład obserwacji.
