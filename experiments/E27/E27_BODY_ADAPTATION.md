# E27.2 i E27.4: zmiana ciała, wykrycie, adaptacja, pamięć

19 grudnia 2026. 12 robotów, dzieciństwo 1000 gaworzeń, potem bez ostrzeżenia zmiana ciała i 100 dalszych gaworzeń. Liczby: `logs/E27/analiza.json` (część e27_2). Kryteria A1–A6 zapisane przed biegiem.

## Werdykty

| Nr | Teza | Werdykt | Liczby |
|---|---|---|---|
| A1 | Zmiana wykrywana bez fałszywych alarmów | **ODRZUCONE** | wszystkie 8 zmian wykryte (mediana 1–16 interakcji), ale fałszywy alarm w kontroli bez zmiany u **11 z 12** robotów (mediana po 56 interakcjach) |
| A2 | Diagnoza rodzaju zmiany | **NIEROZSTRZYGNIĘTE** | trafna w 53% (próg potwierdzenia 60%, odrzucenia 40%) |
| A3 | Adaptacja szybsza niż od zera | **NIEROZSTRZYGNIĘTE** | po 25 interakcjach ≤ 1,5 × dawny błąd dla 4 z 8 zmian (długość ±10%, kamera, enkoder); dla wzmocnienia, masy i opóźnienia > 3 ×. Nauka od zera: 39–89 × |
| A4 | Struktura adaptuje się lepiej przy zmianie geometrii | **POTWIERDZONE** | łańcuch − najlepsze MLP na T3 po 10 interakcjach: −61 mm [−64; −57] |
| A5 | Pamięć krótka szkodzi bez zmiany | **POTWIERDZONE** | okno 5 − zamrożony po 100 interakcjach w kontroli: +7,0 mm [3,8; 11,1] |
| A6 | Adaptacja nie niszczy starego ciała | **NIEROZSTRZYGNIĘTE**, raczej nie | najlepszy wariant po 100 interakcjach: na starym ciele 0,9–8,6 × dawny błąd; > 4 × dla 4 z 8 zmian |

## Błąd przewidywania skutku polecenia (mm, średnio z 12 robotów)

Przed zmianą: 3,7 mm (MLP) i 3,4 mm (łańcuch). Kolumny „po k”: najlepszy z 13 wariantów pamięci po k interakcjach. Kolumny: liczba interakcji z nowym ciałem.

| Zmiana | bez adaptacji | najlepszy wariant po 5 | po 25 | po 100 | który |
|---|---|---|---|---|---|
| przedramię +10% | 14,4 | 10,8 | **5,3** | **4,3** | łańcuch, nowe dane z karą za odejście od starych parametrów |
| ramię −10% | 12,2 | 7,0 | **5,0** | **3,9** | jw. |
| przesunięcie obserwacji (kamera) | 27,6 | **4,4** | **4,8** | **3,6** | łańcuch, tylko kontekst (3 przesunięcia obserwacji + 6 przesunięć enkoderów) |
| przesunięcie enkodera | 3,7 | 3,7 | 3,7 | 3,7 | brak potrzeby: skutek polecenia się nie zmienił, zmienił się tylko odczyt |
| wzmocnienie napędu 0,8 | 22,4 | 22,2 | 15,3 | 16,7 | żaden nie wraca do 3,7 |
| zakres 40% | 7,2 | 7,0 | 6,9 | 6,7 | jw. |
| masa +0,3 kg | 12,9 | 9,4 | 12,5 | 11,0 | jw. |
| opóźnienie 0,4 s | 45,1 | 44,8 | 43,6 | 41,7 | jw. |

## Co z tego wynika

1. **Zmiany geometrii i obserwacji robot odrabia w 5–25 interakcjach**, jeśli model ma strukturę i zmienia niewiele parametrów. Przesunięcie obserwacji wystarczy poprawić 9 liczbami („kontekst”), a jedna interakcja daje już 4,4 mm.
2. **Zmian napędów nie odrabia** (wzmocnienie, masa, opóźnienie). Model napędów to prosta regresja bez struktury. Przy oknie 20 próbek i silnym przyciąganiu do starych wartości zmienia się za wolno, a opóźnienia nie potrafi wyrazić. **To błąd mojego projektu, a nie granica zasady.**
3. **Nauka od zera przy tym samym budżecie jest katastrofą** (po 25 interakcjach błąd 39–89 razy większy niż przed zmianą). Dawna wiedza jest bardzo cenna, nawet gdy jest trochę nieaktualna.
4. **Wykrycie: czułe, ale z fałszywymi alarmami.** Próg oparłem na resztach z danych uczących. Takie reszty są mniejsze niż na nowych danych, więc w kontroli bez zmiany detektor też w końcu alarmuje. To znany błąd kalibracji progu na danych uczących. Poprawka (próg z danych odłożonych) nie była sprawdzona przed biegiem, więc nie zmieniam werdyktu.
5. **Diagnoza:** przesunięcie obserwacji, enkoder i opóźnienie rozpoznane prawie zawsze (12, 12 i 11 z 12). **Zmianę długości członu mylił z przesunięciem obserwacji (22 z 24)**: przy małych ruchach wydłużone przedramię wygląda lokalnie jak przesunięta kamera. Zmiany wzmocnienia, zakresu i masy często uznawał za brak zmiany.

## Pamięć (E27.4): co lepsze?

| Wariant pamięci | bez zmiany (po 100) | po zmianie geometrii | stare ciało po 100 |
|---|---|---|---|
| wszystko (stara + nowa) | 3,6 (dobrze) | prawie bez adaptacji (13,2 po 100 przy +10%) | **zachowane** (4,3) |
| okno 5 | 10,7 (**szkodzi**) | wolno i nierówno | zniszczone (14,0) |
| okno 20 | 9,4 | lepiej niż okno 5 | zniszczone |
| kontekst (MLP, 15 liczb) | 4,2 | dobra przy kamerze (3,9), słabsza przy długości (5,0) | zniszczone przy kamerze (27) |
| łańcuch: nowe dane z karą | 4,1 | **najlepsza przy długości** | zniszczone (14,5) |
| łańcuch: kontekst | 4,0 | **najlepsza przy kamerze** | zniszczone (27) |

**Wniosek:** nie ma jednej najlepszej pamięci. Pamięć pełna chroni przed fałszywą adaptacją i zachowuje stare ciało, ale prawie się nie uczy nowego. Pamięć krótka i kontekst szybko się adaptują, ale zapominają stare ciało. Wynik FLOWER „5 ostatnich lepsze od wszystkich” **nie przenosi się** jako ogólna reguła: bez zmiany ciała okno 5 jest wyraźnie gorsze (+7 mm).

**Powrót do starego ciała (T8)** przetestowałem tylko jako błąd modelu po adaptacji na starym ciele, a nie jako ponowną adaptację po 5 i 25 interakcjach. **To zaplanowane, ale niewykonane.** Test „zapamiętany kontekst przy powrocie” jest w testach przyczynowych.
