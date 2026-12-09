# E6 — kamera na nadgarstku: czy szybka droga z obrazu pomaga wolnemu planiście? (Iteracja 99, 2026-12-09)

**Co sprawdzaliśmy:** ramię ma kamerę tylko na nadgarstku i ma trzymać narzędzie nad obiektem, który się rusza. Wolny planista patrzy na 8 klatek i wysyła plan raz na sekundę. Pytanie: czy opłaca się dodać małą szybką drogę, która co klatkę (co 20 ms) dostaje położenie obiektu w obrazie i poprawia cel silników?

Porównaliśmy:
- **DWIE** — planista + szybka droga (badany);
- **PLAN** — sam planista;
- **JEDEN** — jedna sieć tej samej wielkości, z tą samą liczbą obliczeń na sekundę (wywoływana co ok. 0,6 s);
- **SZYBKA** — sama szybka droga, bez planisty;
- **KLAS** — klasyka bez uczenia: z położenia obiektu w obrazie liczy, gdzie on jest i dokąd jedzie, co klatkę.

Dwa ciała: ramię 2-członowe (C1) i SO-ARM100 w MuJoCo (C2, obiekt leży na stole). 12 ziaren. Wszystko w symulacji, obraz jest sztuczny (16 × 16 pikseli, jasna plama). Kryteria zapisane przed pomiarem (PREREG.md, commit 424f208).

## Wynik

Błąd śledzenia ruchomego obiektu (mniej = lepiej, mediana z 12 ziaren):

| | C1 | C2 |
|---|---|---|
| DWIE (planista + szybka droga) | 0,056 | 0,034 |
| PLAN (sam planista) | 0,301 | 0,222 |
| JEDEN (jedna sieć) | 0,228 | 0,159 |
| SZYBKA (sama szybka droga) | 0,060 | 0,033 |
| KLAS (klasyka) | **0,036** | 0,039 |

Koszt z góry: na C1 0 prawdziwych prób, na C2 60 prawdziwych epizodów ruchu na ziarno (na nich uczony jest model świata). Klasyka: 0. Cały bieg: 20 godzin na laptopie (szacowałem 15–16).

## Werdykt: POTWIERDZONE

- **Szybka droga bardzo pomaga.** DWIE ma błąd 5–6,5 razy mniejszy niż sam planista i 4–5 razy mniejszy niż jedna sieć o tym samym budżecie. Tak jest we wszystkich 12 ziarnach na obu ciałach (p = 1/4096).
- **Liczy się świeża informacja.** Gdy szybka droga dostaje położenie obiektu zamrożone w chwili planu, wynik jest 2–3 razy gorszy niż bez szybkiej drogi w ogóle. Gdy dostaje położenia z innego epizodu — 1,6 raza gorszy.

## Trzy rzeczy, które są dla naszej tezy niewygodne

1. **Planista prawie nic tu nie wnosi.** Sama szybka droga jest tak samo dobra jak para: na C1 o 6–8% gorsza (różnica niepewna), na C2 bez różnicy. Planista pomaga dopiero, gdy kamera jest obrócona o 15° na C2: błąd pary rośnie 2,4 raza, a samej szybkiej drogi 6,4 raza. Para jest też stabilniejsza między ziarnami.
2. **Klasyka bez uczenia jest równie dobra albo lepsza.** Na C1 jest lepsza od DWIE o 35% we wszystkich ziarnach. Na C2 nie da się ich odróżnić. Przy obróconej kamerze klasyka jest najlepsza na obu ciałach.
3. **Kontrola nie wyszła czysto.** Przy nieruchomym obiekcie przewaga DWIE nad planistą powinna zniknąć, a względnie została (błąd mniejszy o 32% i 49%). W liczbach bezwzględnych jest jednak 20–65 razy mniejsza niż przy obiekcie ruchomym.

**Po zmianie** (obiekt zaczyna nagle zmieniać kierunek): DWIE osiąga próg (najwyżej 10% gorzej od klasyki) zwykle po 1–2 próbach. Sam planista i jedna sieć nie wracają w 10 próbach. Na C2 dostrojona szybka droga jest potem o 23–34% lepsza od klasyki, ale klasyki nikt nie dostrajał. Te liczby są tylko opisowe.

## Błąd, który znalazłem po biegu

Skrypt analizy niechcący wliczał do głównej miary jeden pomiar z obróconą kamerą (1 z 10 składników na C1, 1 z 4 na C2). Werdykt policzyłem tak, jak było zapisane, i drugi raz bez tego składnika — **w obu wersjach jest ten sam**. Tabela wyżej jest bez tego składnika. Z nim liczby na C2 to: DWIE 0,049, SZYBKA 0,097, KLAS 0,040, i wtedy wyglądałoby, że planista na C2 dużo daje — a to efekt samej obróconej kamery. Przewaga DWIE w tej wersji: 4,6–5,3 raza nad planistą i 3,4–4,0 raza nad jedną siecią. Obie wersje są w `findings.md`.

## Czego to nie mówi

- Obraz jest sztuczny: jedna jasna plama, bez głębi i bez przesłaniania. Obiekt jest zawsze w kadrze i jest jeden — dlatego planista ma mało do roboty.
- Klasyka zna dokładnie geometrię kamery i wie, że obiekt leży na stole.
- DWIE dostał 2–3 razy więcej kroków uczenia niż PLAN i JEDEN (najpierw planista, potem szybka droga).
- Kamera w symulacji ma 50 klatek/s i 20 ms opóźnienia. To jeszcze nie są parametry naszej kamery OV9281.

## Co dalej

Jedna propozycja: **dokładka pod kamerę** (już uzgodniona). Te same wyuczone sieci oceniam przy dłuższym opóźnieniu klatki (20–80 ms, OV9281) i przy ok. 33 klatkach/s (D415). Pytanie: czy przewaga szybkiej drogi przetrwa prawdziwsze parametry kamery. To tylko ocena, bez uczenia, ok. 1–2 godziny.

Potem warto sprawdzić zadanie, w którym planista jest naprawdę potrzebny: obiekt znika z kadru albo są dwa obiekty.

Pliki: `findings.md` (sekcja 1zk), `logs/E6/analysis_main.json`, `logs/E6/analysis_main_bez_obrot.json`, `PREREG.md` (Iteracja 99), `plans/E6.json`, `scripts/E6.py`, `scripts/E6_analyze.py`.
