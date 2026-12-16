# E20: nowe czynności w nieznanych warunkach (projekt i pilot, 2026-12-16)

**Stan: pełny bieg skończony 16.12.2026. Werdykt: POTWIERDZONE na granicy progu. Wyniki: `to_human/RAPORT_E20.md`. Poniżej pierwotny projekt, bez zmian.** Kryteria: PREREG, Iteracja 120. Plan: `plans/E20.json`. Kod: `scripts/E20.py`. Tylko symulacja, Mac, 0 USD.

## Pytanie
Czy robot, który sam rozpoznaje warunki po kilku pchnięciach, **lepiej wykonuje czynności, których nigdy nie ćwiczył**, niż ten sam robot bez tej umiejętności, przy równej liczbie doświadczeń?

E17-4 mierzyło przewidywanie, a E19 nowe czynności w znanym świecie. E20 łączy oba.

## Przebieg
1. **Dzieciństwo:** losowe pchnięcia jednym prostokątem na stole 0° i 14°, bez informacji, który stół jest który. Budżety 200, 500, 1000 i 4000.
2. **Nowe warunki:** nachylenie 7°, nachylenie 16°, większe tarcie, masa ×3, krótszy klocek oraz kombinacja czterech zmian naraz. Znany stół 14° jest kontrolą poza główną miarą.
3. **Nowe czynności:** obrót w miejscu, wąskie przejście, ominięcie przeszkody. Robot dostaje tylko cel i strefy zakazane.

| ramię | co może zmienić w nowym świecie |
|---|---|
| A | nic, model bez kontekstu |
| B | odkrytą zmienną (5 pchnięć próbnych, wagi zamrożone) |
| B bez rozpoznania | nic, zmienna ustawiona na 0 |
| C | dostaje najlepszą możliwą wartość zmiennej (górna granica) |
| D | wagi sieci, na tych samych pchnięciach |
| E | prostą średnią błędów zamiast odkrytej zmiennej |
| F | zmienną z losowej chwili dzieciństwa (kontrola) |

**Miara główna:** sukces pierwszej próby przy budżecie 1000, średnio po 6 nowych światach i 3 czynnościach, 24 ziarna. **Potwierdzenie** wymaga, żeby B było lepsze od A o co najmniej 0,05 i pewnie lepsze od D i F.

## Pilot (jedno ziarno, niczego nie rozstrzyga)
| | sukces w 6 nowych światach |
|---|---|
| prawdziwa dynamika (3 konfiguracje) | 0,91 |
| A: 200 / 500 / 1000 / 4000 pchnięć | 0,48 / 0,49 / 0,60 / 0,63 |
| B: 200 / 500 / 1000 / 4000 pchnięć | 0,44 / 0,47 / 0,56 / 0,65 |
| B bez rozpoznania, 1000 | 0,52 |
| C, najlepsza możliwa zmienna, 1000 | 0,57 |
| D, adaptacja wag, 1000 | 0,56 |
| E, prosta statystyka, 1000 | 0,52 |
| F, losowa zmienna, 1000 | 0,49 |

- **Wykonalność:** w każdym świecie zadania da się rozwiązać (0,78–1,00 przy prawdziwej dynamice).
- **Najtrudniejszy świat to 16°:** A 0,22, B 0,11 wobec 0,89 przy prawdziwej dynamice.
- **Koszt:** 18 minut na ziarno, ok. 1,5 godziny na całość przy 5 procesach, 0 USD.

## Krytyka projektu
- **Nadal spodziewam się raczej wyniku negatywnego, ale mniej pewnie niż po pilocie.** Po pilocie dawałem 0,03 na POTWIERDZONE i 0,75 na ODRZUCONE. W nocy E19-R pokazało, że w dwóch znanych światach odkryta zmienna poprawia nowe zadania o 0,05 (1000 pchnięć) i 0,07 (4000). Teraz daję 0,08 na POTWIERDZONE i 0,55 na ODRZUCONE. Próg +0,05 leży dokładnie tam, gdzie efekt w znanych światach, a w nowych będzie on pewnie mniejszy.
- **Propozycja przed biegiem:** dopisać drugi test potwierdzający przy 4000 pchnięć, gdzie zmienna jest lepiej nauczona. Ramiona już są w planie, więc nic to nie kosztuje. Główne kryterium bez zmian.
- **Przy 1000 pchnięciach zmienna jest słabsza.** W E17-4 odzyskała wtedy 0,27 przewagi modelu znającego świat, a przy 4000 pchnięciach 0,72.
- **Masa prawie nie zmienia pchnięć.** Ten świat sprawdza głównie, czy kontekst nie szkodzi.
- **Jedna zmienna może nie wystarczyć.** Pokaże to różnica między C i prawdziwą dynamiką.

## Czy warto uruchomić?
**Tak.** To pierwszy test, w którym robot użyje odkrytej wiedzy w warunkach, których nie zna. Wynik POTWIERDZONE byłby najmocniejszym wynikiem projektu. Wynik ODRZUCONE powie, że rozpoznawanie działa tylko w znanych światach, i przesunie wysiłek na dokładność modelu. To tani sposób, by nie budować E21 na elemencie, który nie pomaga robotowi działać.
