# E23: robot widzi świat kamerą (17.12.2026)

Tylko symulacja, Mac, 0 USD. 24 niezależne życia po najwyżej 1000 interakcji, wliczając samokalibrację i rozpoznanie nowego świata. Pytania i progi zapisano przed biegiem.

## Najkrócej
- **W znanym wyglądzie robot działa z samego obrazu tak samo dobrze jak z gotowymi współrzędnymi.** Wykonuje za pierwszym razem 51% nowych zadań.
- **W nowym wyglądzie sukces spada z 54% do 29%.** Nowe światło sieć znosi dobrze. Zawodzi przy nowych barwach.
- **Sieć nie przerosła prostej geometrii.** Wszystkie nowe warunki razem: 51% dobrych odczytów wobec 63%.
- **Samokalibracja pomaga, gdy ktoś przestawi kamerę:** sukces 52% zamiast 43%.

## Cztery pytania główne (przedziały 98,75%)
| pytanie | wynik | próg | werdykt |
|---|---|---|---|
| **W1.** Czy robot z kamerą działa nie gorzej niż z gotowymi współrzędnymi? | 51,2% wobec 49,5%; +1,7 p.p. [−2,0; +5,4] | dolna granica > −5 p.p. | **POTWIERDZONE** |
| **W2.** Czy sieć widzi w nowych warunkach lepiej niż dostrojona geometria? | 50,8% wobec 63,5%; −12,6 p.p. [−20,4; −5,8] | ≥ +10 p.p. | **ODRZUCONE**, sieć jest gorsza |
| **W3.** Czy samokalibracja usuwa fałszywe zmienne? | 4 z 24 żyć wobec 0 z 24; +16,7 p.p. [0; +37,5] | ≥ +20 p.p. | **NIEROZSTRZYGNIĘTE** |
| **W4.** Czy robot trafnie mówi, co się zmieniło? | 69,9% [65,7; 73,9] | dolna granica ≥ 70% | **NIEROZSTRZYGNIĘTE** |

Cztery liczby przeliczył osobny program napisany przed obejrzeniem wyników. Średnie są takie same.

## Wersje
**V0:** gotowe współrzędne z szumem. **V1:** geometria z progiem barwy od nas. **V1s:** ta sama geometria, dostrojona. **V3:** sieć wskazuje klocek, geometria go mierzy. **V3S:** sama sieć. **V2:** sieć ucząca się tylko z tego, co się rusza. **V2N:** sieć z nauczycielem z symulatora, tylko do porównania.

## Sukces pierwszej próby w nowych światach (przedziały 95%, 576 prób na wersję)
| wersja | znany wygląd | nowy wygląd | przestawiona kamera |
|---|---|---|---|
| V0 | 50,7% | nie mierzono | – |
| V1 | 50,5% | 29,9% | 58,2% |
| V1s | 53,3% | 27,6% | – |
| **V3** | **54,0%** | **29,2%** | **51,9%** |
| V3S | 50,2% | 25,9% | – |
| V2 | 22,2% | 12,7% | – |
| V2N | 49,0% | 28,6% | – |
| V1 bez samokalibracji | 55,2% | 31,6% | 40,8% |
| **V3 bez samokalibracji** | 53,1% | 30,9% | **43,2%** |

W1 policzono na większej próbie (1728 na wersję), stąd inne liczby dla V0 i V3.

## Dobre odczyty (błąd poniżej 5 mm i 10°)
| warunki | V1s | V3 | V3S | V2 |
|---|---|---|---|---|
| jak w dzieciństwie | 100% | 100% | 95% | 22% |
| nowe światło | 86% | **100%** | 98% | 31% |
| nowe barwy i materiały | **80%** | 57% | 55% | 10% |
| nowe kształty | 62% | **73%** | 66% | 14% |
| wszystko naraz | **63%** | 51% | 43% | 9% |
| przestawiona kamera, bez samokalibracji | 53% | 53% | 49% | 14% |

## Odpowiedzi na osiem pytań
1. **Czy V1 można wyłączyć po dzieciństwie?** Regułę barwy tak: V3 działa potem tak samo dobrze w znanym wyglądzie. V3 nadal korzysta jednak z naszej kalibracji, bryły i wysokości klocka.
2. **Czy uczeń może przewyższyć nauczyciela?** Przy nowym świetle (+14 p.p.) i kształtach (+12 p.p.) tak. Przy nowych barwach jest wyraźnie gorszy (−23 p.p.), więc łącznie przegrywa. W pilocie na jednym ziarnie wyglądało to lepiej, niż jest.
3. **Ile interakcji trzeba, żeby nauczyć się widzieć?** W znanym wyglądzie około 50: 95% dobrych odczytów po 10, 100% po 50. W nowym wyglądzie 31% po 10, 47% po 50 i 52% po 990, więc po 50–100 nauka prawie staje. Dziesięć zdjęć tej samej sceny zamiast dwóch nie pomaga. Pomiar eksploracyjny i niepełny: 8 z 12 robotów, stała długość treningu. Cały robot uczy się głównie przez pierwsze 250 interakcji: sukces 24% po 50, 36% po 100, 46% po 250, 51% po 1000 (pomiar eksploracyjny).
4. **Czy robot odróżni przestawioną kamerę od zmienionej fizyki?** Samą kamerę rozpoznaje w 98% przypadków. Fizykę zauważa tylko w 48%, więc połowę zmian przeocza.
5. **Kombinacje zmian:** kamera z ramieniem 88%, kamera z przedmiotem 81%. Gdy wśród zmian jest fizyka: 40–50%.
6. **Fałszywe zmienne:** bez samokalibracji powstały w 4 z 24 żyć, z nią w żadnym. Część różnicy wynika z tego, że robot z samokalibracją ma mniej pchnięć. Przy tej samej ich liczbie są to 2 z 24 życia.
7. **Cały robot wobec V0, z niewidocznymi klockami liczonymi jako porażka:** równy w znanym wyglądzie. W nowym nie mierzyliśmy V0, więc nie wiemy, ile ze spadku bierze się z oczu, a ile z innego kształtu i fizyki.
8. **Podgląd prawdziwych prób** będzie w raporcie zbiorczym.

## Najważniejsze wyniki negatywne
- **Robot nie wie, że coś jest mu obce.** Zgięty chwytak i przesunięte zero serwa przypisuje kamerze w 96–100% przypadków. „Nie wiem” mówi tylko w 31% i 4%.
- **Nauka z samego ruchu (V2) nie działa:** 22% dobrych odczytów nawet w znanym wyglądzie.
- **Strojenie geometrii nie pomogło.** W nowych warunkach V1s jest nawet trochę gorsza od V1 (−3,3 p.p.).
- **Samokalibracja kosztuje około 220 z 1000 interakcji.** Gdy kamera stoi, błąd przewidywania jest o 4,0% [0,9; 7,3] większy niż w V0, a sukces się nie zmienia.
- **Także w znanym wyglądzie nie udaje się prawie połowa prób.** Powodem jest prawie zawsze wejście w strefę zakazaną (44%), nie brak ruchów (2%).

## Skąd spadek w nowym wyglądzie (eksploracyjnie, po obejrzeniu wyników)
W 40% prób robot z V3 choć raz nie zobaczył klocka. Takie próby prawie zawsze się nie udają (2%). Gdy widział klocek cały czas, udawało się 49%. To nie dowód, bo łatwiejsze światy mogą być łatwiejsze pod każdym względem. Sama sieć (V3S) rzadziej gubi klocek (12%), ale mierzy go zbyt niedokładnie i też kończy na 26%.

## Zastrzeżenia
- Obraz jest wyrenderowany, bez zniekształceń obiektywu i prawdziwych materiałów.
- Szum współrzędnych V0 (1,8 mm) jest większy niż błąd oczu w znanym wyglądzie (0,7 mm). „Nie gorzej niż V0” nie znaczy „tak dobrze jak z idealnym położeniem”.
- Dzieciństwo wszystkich wersji z kamerą oglądała geometria V1. V2 nie jest więc w pełni samodzielna.
- W 11 z 72 żyć z samokalibracją robot zużył 991–999 interakcji zamiast 1000. Kamerę na nadgarstku odłożyliśmy.
- Przez 19 minut działało 6 procesów zamiast 5. Czasy mierzono przy pełnym obciążeniu komputera.

## Koszt
| | V1 | V3S | V3 |
|---|---|---|---|
| oczy, na zdjęcie | 24 ms | 21 ms | 38 ms |
| plan ruchu | 55 ms | 58 ms | 58 ms |
| pamięć sieci | – | 0,52 MB | 0,52 MB |

Model ruchu zajmuje 0,07 MB. Nauka sieci trwa ok. 170 s na GPU Maca.

Dane: `logs/E23/bieg/analiza.json`, `sprawdzenie.json`, `dodatki.json`. Kryteria: `PREREG.md`, Iteracja 124.
