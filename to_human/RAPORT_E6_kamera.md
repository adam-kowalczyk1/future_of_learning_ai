# Dokładka E6 — czy wynik przetrwa prawdziwszą kamerę? (Iteracja 99b, 2026-12-09)

**Co sprawdzaliśmy:** w E6 klatka z kamery docierała po 20 ms, 50 razy na sekundę. Prawdziwa kamera USB zwykle spóźnia się bardziej. Wziąłem te same wyuczone sieci (bez ponownego uczenia) i oceniłem je, gdy klatka dociera po 20, 40, 60 i 80 ms (zakres dla OV9281) oraz przy ok. 33 klatkach na sekundę (D415). Klasyka dostała te same warunki, ale wie, jak stara jest klatka.

12 ziaren, dwa ciała. Kryteria zapisane przed pomiarem (PREREG.md, commit e15280e).

## Wynik

Błąd śledzenia ruchomego obiektu przy 50 klatkach/s (mniej = lepiej, mediana z 12 ziaren):

| opóźnienie klatki | 20 ms | 40 ms | 60 ms | 80 ms |
|---|---|---|---|---|
| C1 planista + szybka droga | 0,056 | 0,105 | 0,217 | 0,304 |
| C1 sam planista | 0,301 | 0,308 | 0,306 | 0,302 |
| C1 jedna sieć | 0,228 | 0,224 | 0,228 | 0,242 |
| C1 klasyka | **0,036** | **0,049** | **0,060** | **0,073** |
| C2 planista + szybka droga | 0,034 | 0,143 | 0,301 | 0,415 |
| C2 sam planista | 0,222 | 0,226 | 0,230 | 0,235 |
| C2 jedna sieć | 0,159 | 0,168 | 0,181 | 0,193 |
| C2 klasyka | 0,039 | **0,048** | **0,057** | **0,070** |

Koszt: 0 nowych prób, 17 minut liczenia.

## Werdykt: ODRZUCONE

Przewaga szybkiej drogi **nie przetrwała** dłuższego opóźnienia klatki.

- **Przy 20 ms** (tak jak w treningu) wszystko jest jak w E6.
- **Przy 40 ms** błąd pary rośnie 2 razy na C1 i 4 razy na C2. Para wciąż wygrywa z planistą, ale na C2 już nie spełnia progu wobec jednej sieci.
- **Przy 60 ms** na C2 para jest gorsza od samego planisty we wszystkich 12 ziarnach.
- **Przy 80 ms** na C1 para jest równa planiście, na C2 prawie 2 razy gorsza.
- **Klasyka traci łagodnie:** przy 80 ms jej błąd jest tylko 2 razy większy i jest 4–6 razy lepsza od pary.

**Dlaczego:** błąd pary rośnie też wtedy, gdy obiekt stoi w miejscu (17 razy na C1, 26 razy na C2). Samo spóźnienie nie dałoby błędu przy stojącym obiekcie, więc szybka pętla traci stabilność. Moje wyjaśnienie (niesprawdzone wprost): szybka droga łączy starą klatkę z bieżącymi kątami ramienia. Kamera jest na nadgarstku, więc sieć czyta obraz tak, jakby ramię było już gdzie indziej. Klasyka używa kątów z chwili zrobienia klatki i dlatego się trzyma.

**Sama rzadsza klatka** (33 zamiast 50 na sekundę, przy 20 ms) kosztuje mało: błąd pary rośnie o 9% na C1 i o 69% na C2, a przewaga nad planistą i jedną siecią zostaje.

**Planista trochę pomaga:** przy dłuższym opóźnieniu para psuje się wolniej niż sama szybka droga.

## Co to znaczy dla prawdziwego ramienia

- Sieć uczona przy jednym opóźnieniu kamery jest na nie bardzo czuła. Już 20 ms różnicy dużo zmienia.
- Przed uczeniem pod OV9281 trzeba **zmierzyć opóźnienie całego toru kamery**. Tej liczby nie mamy.
- Klasyczne sterowanie z obrazu jest tu bezpieczniejszym punktem wyjścia.

## Czego to nie mówi

- Sieci nie były uczone przy dłuższym opóźnieniu. To test „co się stanie, jeśli kamera okaże się wolniejsza, niż zakładaliśmy”, a nie „czy da się nauczyć przy wolniejszej kamerze”.
- Opóźnienia prawdziwych kamer nie są zmierzone; 20–80 ms to założenie.
- Obraz jest sztuczny, jak w E6.

## Co dalej

Jedna propozycja: **E6b — jak uodpornić szybką drogę na opóźnienie klatki.** Trzy warianty uczenia szybkiej drogi (planista zostaje z E6):
1. opóźnienie klatki losowane w treningu (20–80 ms);
2. to samo, a sieć dostaje dodatkowo kąty ramienia z chwili klatki i wiek klatki — tak jak klasyka;
3. uczenie przy jednym, właściwym opóźnieniu (gdybyśmy znali kamerę).

Pytanie: czy wariant 2 utrzyma przewagę w całym zakresie 20–80 ms. Zacznę od pilota i podam szacunek czasu.

Pliki: `findings.md` (sekcja 1zl), `logs/E6/analysis_kamera.json`, `PREREG.md` (Iteracja 99b), `scripts/E6_kamera.py`, `scripts/E6_kamera_analyze.py`.
