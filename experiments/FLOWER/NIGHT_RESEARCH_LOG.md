# Dziennik nocy badawczej (17/18 grudnia 2026)

Godziny z zegara systemowego. Wpisy dopisywane na bieżąco, bez poprawiania wstecz.

- **19:46** Polecenie przyjęte. E26.1B: 11 z 21 nauk skończonych, 5 procesów pracuje, zamrożonych kryteriów nie zmieniam. Wolna pamięć 43%, komputer dzielony z innymi programami (Xcode, przeglądarka), obciążenie wysokie.
- **19:50** Dopóki trwa E26.1B, limit 5 procesów jest zajęty: robię tylko literaturę, audyt i projekt. Zlecone równolegle: trzy przeglądy literatury i audyt projektu.
- **19:54** Audyt projektu gotowy (PROJECT_CAPABILITY_MAP.md). Wniosek: uczenia się z nieudanego zamiaru nie badał wprost żaden eksperyment; najbliżej LP w E9/E15.
- **19:57** Literatura C (maszyny) gotowa. Sama zasada 'użyj porażek i modelu do wyboru próby o największym przyroście kompetencji' NIE jest nowa (TIP, EISP, SAGG-RIAC, Multi-DEX, IT&E). Ryzyko: gdy żaden świat z modelu nie zawiera rozwiązania, kryterium nie ma na co wskazać → trzeba to zmierzyć.
- **20:05** Literatura A (dzieci) i B (ruch) gotowe w notatkach. Kod FLOWER (kartka.py, uczniowie.py) działa na ziarnie roboczym 0. Błąd wydajności: obrazek liczony wprost był wąskim gardłem, zastąpiony iloczynem osi (różnica 4e-16).
- **20:05** Krótkie sprawdzenia kodu szły jako szósty proces obok pięciu z E26.1B, czyli ponad limit. Od teraz żadnych obliczeń FLOWER do końca E26.1B; w tym czasie źródła, teoria i tekst.
- **20:04** E0 sprawdzone niezależnie: 8192 decyzje przeliczone z samego wzoru (160·akcja/b), zgodność pełna; sumy kontrolne zamrożonych plików w porządku. Werdykt E0 bez zmian.
- **20:05** Sprawdzanie źródeł: Gopnik 2017 potwierdzone dosłownie (0,92 / 0,56 / 0,60 / 0,28 / 0,25). Beck 2014, Adolph 2012 i Smith 2018 nie dały się ponownie otworzyć (blokada przed robotami, nie obchodzę jej). Liczby TIP potwierdzone tylko częściowo.
- **20:06** E26.1B zwolniło: procesy mają około 25% rdzenia zamiast około 80%, bo komputer zajmują inne programy (przeglądarka, aplikacje). Nie zamykam ich. Nowy szacunek końca: 21:15–23:30. CHILD_LEARNING_LITERATURE.md gotowe.
- **20:24** Teoria (części 1–6 z przewidywaniami) zapisana przed wynikami. Pilotaż FLOWER na ziarnach roboczych: na ten czas wstrzymuję jeden własny proces E26.1B (SIGSTOP, potem SIGCONT), żeby zostać przy pięciu. Nie zmienia to wyniku nauki.
- **20:54** Pilotaż (2 ziarna robocze, bez wniosków): próg sukcesu 0,15 za łatwy (los osiąga 0,134 w trybie W), zmieniam na 0,10. CMA-ES na pustych kartkach stoi w miejscu, więc G losuje do pierwszego śladu. Dodany prosty rywal Z: poprawianie własnej najlepszej próby bez modelu. P (podcele od człowieka) też przez Z, bo CMA było za wolne.
- **21:44** Prerejestracja FLOWER i małego transferu do robota zamrożona (FROZEN.sha256) przed głównym biegiem. Pilotaż robota: 1000 ruchów bez nauki modelu trwa < 1 min; na jednym ziarnie roboczym zamiar w powtarzalnej sytuacji dał 16 chwilowych uniesień > 15 mm, los 0 (jedno ziarno, bez wniosku).
- Bieg główny rusza na 4 procesach, bo E26.1B ma już tylko jeden ostatni model.
- **22:12** E26.1B skończone, 21/21 modeli, sumy kontrolne zgodne. Werdykt wg zamrożonych kryteriów: ODRZUCONE. M1 +15%, M2 +5% błędu wobec M0 przy udanych podniesieniach; wykryte uniesienia: 0 z 294 u wszystkich uczonych, 73% u reguły z wpisanym chwytem (przy 33% fałszywych).
- FLOWER tryb S (336 żyć) policzony; wyników jeszcze nie analizuję, najpierw E26.1B.
- **22:15** Tryb S: F ma sukces w 54% światów, wszystkie pozostałe metody 0%. Ciekawość przez niezgodę modeli (B2) jednak wyraźnie lepsza od losu, wbrew mojemu oczekiwaniu. Pamięć tylko 5 ostatnich prób nie szkodzi F: wiedza z porażek siedzi w modelu, nie w spisie prób.
- Warunek transferu spełniony (F lepsze od A). Uwaga: Z, czyli sama pamięć bez modelu, w S nie wygrało z losem, więc transfer bez modelu może się nie udać. Robot w kolejce po FLOWER.
- **22:28** Wyobraźnia robota (eksploracyjnie, 40 przedmiotów × 200 ruchów): modele z życia z ciekawości przewidują najwyżej 24 mm, ponad 10 mm tylko u 0,075% kandydatów. Najśmielsze wyobrażenie dało średnio 1,9 mm wobec 0,4 mm u losu, uniesień 0.
- **22:28** **BŁĄD WŁASNY w zamrożonym kodzie:** w uczniowie.py ramię D ma ocenę zawsze ≤ 0, a warunek „gdy wszystkie oceny ≤ 0,0001, losuj” zamieniał je w los. Wynik D z głównego biegu i porównanie F − D są NIEWAŻNE. Kryteria K1–K7 nie używają D. F, F0, B, B2, C, E, N, G, Z, H, P, A, A2 nie są dotknięte (sprawdzone w kodzie). Zamrożonego pliku nie ruszam; poprawione D liczę osobno (uczniowie2.py, logs/FLOWER/poprawka) na tych samych ziarnach 0–23.
