---
name: pomiar-adaptacji-robota
description: Mierzy, ile prawdziwych prób (epizodów) potrzebuje uczący się robot w symulacji, żeby po zmianie — nowym zadaniu, uszkodzeniu, zużyciu, zmianie opóźnienia lub ciała — osiągnąć kryterium, w porównaniu z uczniem bez badanego mechanizmu, przy tym samym budżecie i z kosztem zapłaconym z góry. Prowadzi przez plan, walidację planu, prerejestrację, bieg, analizę i raport. Używany przy każdym eksperymencie z tez T1–T31 projektu future_of_learning_ai (model własnego ciała, adaptacja po uszkodzeniu, kilka prób na nowe zadanie, ruchy-pytania, zapis przestrzeni, dwa systemy w robocie, rusztowanie PD) oraz gdy użytkownik prosi „zmierz”, „sprawdź w symulacji”, „ile prób”, „czy szybciej dochodzi do siebie”.
---

# Pomiar adaptacji robota

Jedna miara łączy tezy projektu: **liczba prawdziwych prób po zmianie do osiągnięcia kryterium — wobec ucznia bez badanego mechanizmu, przy tym samym budżecie, z kosztem z góry podanym obok.** Mechanizmy z tez prawie zawsze już istnieją w literaturze; brakuje właśnie tego pomiaru (`research_notes/Pytania integracja i myślenie/co_juz_istnieje_*.md`).

Pliki pomocnicze (czytaj, gdy są potrzebne):
- [eksperymenty.md](eksperymenty.md) — gotowe projekty eksperymentów E1–E5 (ciała, zmiany, uczniowie, przewidywania).
- [szablony.md](szablony.md) — szablon prerejestracji, wpisu wyniku i raportu dla użytkownika.

## Zasady nienaruszalne

1. **Tylko symulacja.** Żadnych komend do fizycznego robota, portów szeregowych ani USB, chyba że użytkownik w rozmowie wprost pozwoli na konkretny eksperyment.
2. **Kryteria przed pomiarem.** Plan → walidacja → prerejestracja w `PREREG.md` i commit `research(protocol): …` przed pierwszym wynikiem głównego porównania. Pilot (czas, działanie) wolno zrobić wcześniej; to, co w nim widać, wpisz do prerejestracji.
3. **`src/eval/` jest zamrożone** (`FROZEN.sha256`). Nowa miara = nowy plik poza nim.
4. **Jeden werdykt**: POTWIERDZONE / ODRZUCONE / NIEROZSTRZYGNIĘTE. Etykiety dowodu: [VERIFIED], [REPORTED], [INFERRED], [HYPOTHESIS], [NOT VERIFIED]. Bez słów „przełom”, „rewolucja”.
5. **Liczby tylko z plików** w `logs/`; własne wcześniejsze wyniki cytuj z `findings.md` (ostatnie korekty), nie z podsumowań.

## Miara (`src/analysis/trials.py`)

- **Próba** = epizod w świecie „rzeczywistym” eksperymentu (symulator ze zmianą). Kroki w wewnętrznym modelu ucznia to obliczenia, nie próby — licz je osobno.
- **Kryterium** z prerejestracji, utrzymane przez `sustain` kolejnych prób: `trials_to_criterion(curve, threshold, higher_is_better, sustain)`.
- **Budżet** po zmianie; brak kryterium w budżecie = wynik cenzurowany (`None`), nigdy liczba „na oko”.
- **Koszt z góry** osobno (próby, kroki symulacji, godziny GPU, a przy nauczycielu także minuty nauczyciela, liczba przejęć sterowania i pokazów): `cost_ledger()`; zwrot kosztu na wielu zadaniach: `break_even_tasks()`.
- **Odległość zadań** definiuj z parametrów zadania albo reprezentacji ucznia, nigdy przez liczbę prób.
- **Statystyka**: pilot 1–2 ziarna; główne porównanie ≥ 12 ziaren (≥ 24 przy efektach rzędu kilku procent), pary po ziarnie i zmianie; `paired_permutation_test()` albo `sign_flip_p()` (dokładny do 16 par, powyżej z poprawką +1 — nigdy nie raportuj p mniejszego niż 1/2^n dla n par) i `bootstrap_ci_median()`.

## Ramiona obowiązkowe

- **badany** — uczeń z mechanizmem z tezy;
- **bez_mechanizmu** — ten sam uczeń bez mechanizmu, ten sam budżet prób (i wariant z tym samym łącznym kosztem, jeśli mechanizm płaci z góry);
- **klasyka** — najlepsza tania metoda klasyczna, dostrojona: identyfikacja parametrów najmniejszymi kwadratami + kompensacja (`src/learning/sysid.py`, `src/learning/sysid6.py`), poprawka między powtórzeniami, przy serwach pozycyjnych także „wyślij cel” (u = 0);
- **kontrola_negatywna** — świat bez zjawiska albo pomieszane wejścia: przewaga musi zniknąć;
- **z_nauczycielem** — gdy cel da się osiągnąć z poprawkami nauczyciela (człowiek z ramieniem-liderem albo w symulacji klasyczny regulator przejmujący sterowanie, jak HG-DAgger / HIL-SERL / Live Imitation): uczeń, który uczy się na przejęciach, liczonych jako koszt;
- przy tezie o parze modeli: **jeden_model_tej_samej_wielkosci**, **przeciety_kanal**, **atrapy**; przy tezie „struktura pomaga”: **obca_struktura**;
- **co najmniej dwa różne rodzaje ciał lub zadań** (np. `src/sim/arm.py` — ramię 2-członowe z momentem; `src/sim/so100.py` — SO-ARM100 z serwami pozycyjnymi).

Każdego ucznia stroisz osobno w zamkniętej siatce z optimum wewnątrz (wzór: `scripts/lr_bracket.py`).

## Przebieg — skopiuj listę i odhaczaj

```
- [ ] 0. Bramka celu: jaka jest najtańsza ZNANA droga do celu użytkownika (nauczyć zadania w kilku próbach, przenieść na podobne, wrócić po zmianie) — także z człowiekiem w pętli, na prawdziwym ramieniu albo klasyką? Wpisz ją do planu jako ucznia do pobicia albo jako zalecenie praktyczne. Nowość nie jest filtrem dla zaleceń.
- [ ] 1. Bramka nowości: karta tezy w reports/ + co_juz_istnieje_*.md; najbliższe prace i różnica
- [ ] 2. .venv/bin/python -m pytest -q  → wszystko przechodzi
- [ ] 3. Plan w plans/<id>.json (wzór: plans/PRZYKLAD.json)
- [ ] 4. .venv/bin/python -m src.analysis.plan_check plans/<id>.json → popraw → powtórz aż „PLAN OK”
- [ ] 5. Kod scripts/<id>.py + testy w tests/; domyślne ścieżki src/ bez zmian
- [ ] 6. Pilot (1–2 ziarna) → szacunek czasu; > ok. 6 h całości → zaproponuj rdzeń i zapytaj użytkownika
- [ ] 7. Prerejestracja w PREREG.md (szablony.md) → commit research(protocol) → push
- [ ] 8. Bieg wznawialny: każde ziarno osobnym procesem, wynik od razu do logs/<id>/, wagi zapisane, caffeinate -i na macOS
- [ ] 9. Analiza skryptem → werdykt według progów
- [ ] 10. results.tsv, findings.md, research-state.yaml, IDEAS_QUEUE.md → commit → push
- [ ] 11. Raport dla użytkownika prostym polskim (szablony.md)
```

## Pułapki z historii projektu

- **Nigdy nie podpisuj szablonu zdań jako „toku rozumowania” robota ani modelu** (decyzja użytkownika, 2026-12-10). Na nagraniach i w raportach pokazuj tylko to, co system naprawdę liczy: aktywacje, przewidywania, kandydatów, liczby — opisane jako liczby. Tekst „myślenia” wolno pokazać tylko wtedy, gdy model naprawdę go napisał (np. odpowiedzi modelu językowego z dziennika R4b), słowo w słowo, ze źródłem. Własne podpisy oznaczaj jako opis, nie jako głos robota.
- Zasady bezpieczeństwa („tylko symulacja”) ograniczają DZIAŁANIA, nie pomysły. Przez to przez kilka rund pominięto uczenie z poprawkami człowieka (HIL-SERL, Live Imitation), choć było w notatkach — zob. PROTOCOL.md v9.

- W `src/sim/arm.py` całe sterowanie, łącznie z członem PD, jest przykładane po `delay` krokach; w prawdziwym serwie pętla pozycyjna działa przed opóźnieniem. Sprawdź, po której stronie opóźnienia leży regulator, zanim zinterpretujesz wynik.
- Biegi 83–86 używały `--kp 4.0 --kd 0.2`, nie domyślnych wzmocnień skryptu. Parametry biegu czytaj ze skryptu uruchomieniowego.
- Wynik w zakresie treningu nie przewiduje odporności poza nim (r = −0,85 między ziarnami, Iteracja 85).
- Głęboko uczone modele świata źle znoszą lokalne zmiany (literatura LoCA) — przewiduj to uczciwie.
- Biegi godzinne bez punktów kontrolnych giną przy uśpieniu maszyny (Iteracje 88, 90). Wagi polityk z Iteracji 81–87 nie zostały zapisane.
