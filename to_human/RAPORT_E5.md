# E5 — jak rzadko może „myśleć” wolny mózg robota, gdy szybki odruch działa przy silniku? (Iteracja 94, 2026-12-06 10:00 UTC)

> **Korekta po przeglądzie (2026-12-06 10:34 UTC).** Werdykt zawieszony (zob. niżej), a wniosek węższy. (1) Zmierzyłem **jeden** wolniejszy rytm: plan co 100 ms zamiast co 10 ms kosztuje +1,1%. Jak rzadko planista może działać, nadal nie wiadomo. (2) „Ten sam koszt obliczeń” znaczy tu: tyle samo wywołań sieci tej samej wielkości na sekundę. Przy napędzie para i tak co 10 ms liczy prawo impedancji (kilka mnożeń, nie wliczone), a jeden model przez 100 ms trzyma stały moment. Porównanie mierzy więc wartość tych lokalnych korekt przy rzadko wywoływanej sieci, nie czas procesora ani energię. (3) Znalazłem sam przy projektowaniu dokładki: prawo przy napędzie dostawało w każdym kroku aktualny cel z zadania, a jeden model nie. Planista nie musiał więc sam wyznaczać trajektorii. Dla modelu VLA, który sam jest źródłem celu, +1,1% jest zbyt optymistyczne. Sprawdzę to w dokładce: tam prawo przy napędzie zna cel tylko z chwili planowania.

**Co sprawdzaliśmy:** w E2 wyszło, że para „planista + odruch” wygrywa dzięki temu, że odruch liczy przy silniku na świeżym odczycie. Teraz planista (odpowiednik wolnego modelu VLA) wysyła plan tylko co 10 kroków (co 100 ms), a nie co krok. Pytania: ile to kosztuje, czy taka para wygrywa z jednym modelem tej samej wielkości, który przy tej samej liczbie wywołań sieci też może liczyć tylko co 10 kroków (między wywołaniami trzyma stały moment), i czy pomaga, gdy odruch odsyła planiście swój błąd („flaga”).

Symulacja, ramię 2-członowe, 12 ziaren (te same co w E2). Kryteria zapisane przed pomiarem (PREREG.md, commit 93db154).

## Wynik

| uczeń | błąd w zakresie treningowym | przyrost błędu na krok opóźnienia | próby po zmianie opóźnienia (0 / 1) |
|---|---|---|---|
| **para: planista co 10 kroków, odruch przy silniku** | **0,0957** | **0,0073** | 12 / 0 |
| to samo + odruch odsyła planiście swój błąd | 0,0956 | 0,0074 | 12 / 0 |
| para: planista co 10 kroków, odruch w komputerze | 0,1116 | 0,0353 | 11 / 1 |
| jeden model co 10 kroków (tyle samo wywołań sieci) | 0,1445 | 0,0439 | 4 / 8 |
| dla porównania (E2): para co krok, odruch przy silniku | 0,0946 | 0,0071 | 12 / 0 |
| dla porównania (E2): jeden model co krok | 0,1061 | 0,0338 | 7 / 5 |

Koszt z góry: 0 prawdziwych prób; trening w symulatorze, procesor laptopa.

## Werdykt: POTWIERDZONE (był zawieszony, odwieszony po dokładce 96c)

W tym biegu prawo przy napędzie dostawało cel z zadania w każdym kroku, a jeden model nie, więc werdykt zawiesiłem. Dokładka 96c (12 ziaren) dała obu ten sam dostęp do celu: wykonawca zna go tylko z chwili planowania. Wynik się utrzymał. Planista co 100 ms traci 1,4%, a para jest o 34% lepsza od jednego modelu (p = 1/4096). Granica leży między 100 a 250 ms: przy 250 ms strata 18%, przy 1 s koszt ×3. Jeden model traci odpowiednio 36%, ×2,2 i ×9,4.

- **Planista może myśleć 10 razy rzadziej prawie bez straty** (+1,1% błędu), o ile odruch działa przy silniku. Sprawdziłem tylko ten jeden rytm. Gdy odruch jest w komputerze, to samo spowolnienie kosztuje +9,5%, a jeden model spowolniony 10 razy traci 36%.
- **Przy tej samej liczbie wywołań sieci para wygrywa z jednym modelem**: błąd o 34% niższy, przyrost błędu z opóźnieniem 6 razy mniejszy (we wszystkich 12 ziarnach, p = 1/4096), po zmianie opóźnienia o 0,67 próby mniej (p = 0,004).
- **Sygnał zwrotny od odruchu do planisty nic nie dał** (różnica 0,0%).
- Odcięcie planisty podnosi błąd o 79%, a wiadomości z innego przebiegu z tym samym celem tylko o 1% — planista wysyła plan ruchu rozpisany w czasie, odruch dba o chwilę.

## Czego to nie mówi

- To symulacja prostego ramienia; 100 ms to wciąż szybki planista jak na prawdziwe modele VLA (te liczą raz na kilkaset ms do kilku sekund).
- „Para” to planista + prosty odruch bez własnej sieci, a „flaga” to tylko 2 liczby — bogatszy kanał zwrotny mógłby coś dać.
- Zmieniało się tylko opóźnienie i tarcie.

## Co dalej

Zrobione w dokładce 96c: granica między 100 a 250 ms przy celu ruchomym i liniowej ekstrapolacji celu. Następne pytanie (E5b): czy szybka część może być uczoną siecią i jak ją łączyć z planistą.

Pliki: `findings.md` (sekcja 1zb), `logs/E5/analysis_main.json`, `PREREG.md` (Iteracja 94), `plans/E5.json`, `scripts/E5.py`, `scripts/E5_analyze.py`.
