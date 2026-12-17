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
