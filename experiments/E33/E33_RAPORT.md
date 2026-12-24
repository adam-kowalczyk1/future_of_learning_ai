# E33: czy robot umie policzyć, gdzie jest jego punkt, gdy zasłania go ramię

2026-12-24 20:19, zegar systemowy. Tylko zapisy E31, bez symulatora, 0 USD. Kryteria zapisane przed wynikiem (commit `8c6fbaa9`), kod metody bez zmian po zapisaniu.

## Odpowiedź

**Częściowo.** Robot liczy położenie zasłoniętego punktu około dwa razy dokładniej niż dotychczasowy uczeń, ale nie wykazano, że mieści się w 10 px. Typowy błąd po co najmniej 3 widzianych pozach to 21 px.

| Teza | Wynik | Przedział 99% | Werdykt |
|---|---|---|---|
| **H1:** zasłonięty punkt po ≥ 3 widzianych pozach, błąd ≤ 10 px | 21,3 px | 6,8 do 36,4 px | **NIEROZSTRZYGNIĘTE** |
| **H2:** przy pierwszym zasłonięciu geometria lepsza od ucznia C | 16,0 wobec 53,8 px, iloraz 0,39 | 0,28 do 0,68 | **POTWIERDZONE** |
| **H3:** doszlifowanie modelu ciała w trakcie życia pomaga | 19,4 wobec 35,2 px, iloraz 0,64 | 0,48 do 0,83 | **POTWIERDZONE** |

12 robotów (236–247), 24 życia, 9600 póz, w tym 1960 z niewidocznym punktem (462 po co najmniej 3 widzianych). Robotów z błędem do 10 px w H1: 4 z 12.

## Zastrzeżenie do H2: porównanie nie było równe

Zauważone po wyniku. Uczeń C przewidywał **przed** ruchem, z samej komendy, a geometria dostawała enkodery **po** ruchu. Odtworzyłem ucznia C z zapisów (różnica od oryginału: mediana 0,02 px) i dałem mu te same enkodery:

| Pozy | Geometria | C z tymi samymi enkoderami | Iloraz [99%] |
|---|---|---|---|
| pierwszy raz zasłonięte | 16,0 px | 38,5 px | 0,53 [0,35; 0,80] |
| w tym po ≥ 3 widzianych | 13,9 px | 20,7 px | 0,57 [0,29; 1,43] |
| widoczne po ≥ 3 widzianych | 2,4 px | 3,9 px | 1,10 [0,62; 1,36] |

Uczciwa przewaga to więc około 2 razy, nie 3. Po co najmniej 3 widzianych pozach przewagi nad C już nie wykazano. Werdykt H2 dotyczy zapisanego wcześniej porównania i zostaje.

## Gdzie metoda zawodzi (opis po wyniku)

- **Różnice między robotami są ogromne:** od 3,8 do 105,5 px.
- **Nowa kamera szkodzi najbardziej.** Po powrocie do domu błąd wszystkich niewidocznych póz to 11,7 px, po utracie napędu w domu 10,1 px, a w dwóch ostatnich światach z nowymi zmianami 55,4 i 51,8 px.
- **Za ramieniem jest łatwiej niż poza kadrem:** 16,6 wobec 82,4 px. Sama część H1 w kadrze: 16,3 px [6,3; 32,1], nadal bez rozstrzygnięcia.
- **Dobre dopasowanie do widzianych póz nie wystarcza.** Przy podobnie długich ruchach (od 40 px) błąd wynosi 7,8 px dla widocznych i 33,7 px dla zasłoniętych. Zasłonięcie zdarza się w pozach mniej podobnych do już widzianych.
- **Z prawdziwym śledzeniem obrazu jest gorzej.** Przy BootsTAPIR (6 robotów, 2 pierwsze zmienione światy) typowy błąd to ok. 30 px po ≥ 3 widzianych, tylko 31 póz. Doszlifowanie modelu tam nie pomogło (30,1 wobec 27,1 px).

## Czego to nie dowodzi

- Nie sprawdzono, czy robot trafia dzięki temu częściej. To był tylko błąd przewidywania na zapisanych ruchach.
- Główne liczby zakładają bezbłędne położenie punktu, gdy jest widoczny, i znajomość chwili zmiany świata. To warunki korzystniejsze niż w prawdziwym robocie.
- Zapisy tych robotów były znane z E31 i E32; nowa była tylko metoda.

## Kontrola

`sprawdzenie_e33.py` (osobny kod) odtworzyło każdą pozę wprost z zapisów E31 i dało te same liczby oraz werdykty.

## Rekomendacja

Krótki pilotaż w symulatorze: gdy punkt zniknie, robot jedzie dalej według policzonego położenia. Warunek dalszych badań ten sam co w E32: co najmniej +0,5 celu na 40 ruchów wobec samego śledzenia. **[HYPOTHESIS]** Oceniam szansę na ok. 25%: typowy błąd nadal przekracza 10 px, a w E32 jazda na ślepo z gorszym przewidywaniem nie dała zysku. Jeśli pilotaż nie przejdzie, następna w kolejności jest druga kamera.

Pliki: [prerejestracja](E33_PREREGISTRATION.md), `logs/E33/wyniki.json`, `sprawdzenie.txt`, `diagnoza.log`, `uczciwe_h2.log`, `podsumowanie_tapir.txt`.
