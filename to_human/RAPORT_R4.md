# R4 — po zmianie tarcia podkładki: pięć modeli czy prosta korekta? (Iteracja 103, 2026-12-10)

**Co sprawdzaliśmy:** ramię SO-ARM100 (w symulacji) umie pchać klocek do zadanego miejsca i obrotu. Nagle zmienia się podkładka: tarcie spada o połowę albo rośnie dwukrotnie. Robot dostaje 300 prawdziwych pchnięć na nowej podkładce. Pytanie: czy uczeń z pięcioma modelami, który sam wybiera, co ćwiczyć, radzi sobie wyraźnie lepiej niż prostsze sposoby?

Porównaliśmy:
- **C_PIEC** — pięć modeli, ćwiczy tam, gdzie modele się nie zgadzają, douczany po zmianie (badany);
- **BK_ZAMR** — jeden zamrożony model + poprawka o ostatni zmierzony błąd (główny prosty punkt odniesienia, Twoja decyzja);
- **B_JEDEN** — jeden model, douczany po zmianie;
- **A_KOREKTA** — reguła wpisana ręcznie + ta sama poprawka;
- **A0_HEUR** — sama reguła;
- **C_LOS** — pięć modeli, ćwiczenia losowe;
- **C_SZUM** — pięć modeli, ćwiczenia wybierane po przewidzianym szumie;
- **POMIESZANE** — skutki pchnięć pomieszane (kontrola: nie powinno pomagać).

Dwa klocki: kwadrat i prostokąt. 12 ziaren. Egzamin na 50 stałych celach; trafienie = błąd najwyżej 5 mm i 5°. Kryteria zapisane przed pomiarem (PREREG.md, Iteracja 103).

## Wynik

Odsetek trafień: przed zmianą → zaraz po zmianie → po 300 pchnięciach.

| Uczeń | Kwadrat, tarcie ×0,5 | Kwadrat, tarcie ×2 | Prostokąt, tarcie ×0,5 | Prostokąt, tarcie ×2 |
|---|---|---|---|---|
| **C_PIEC (pięć modeli)** | 0,79 → 0,76 → 0,82 | 0,79 → 0,53 → 0,54 | 0,74 → 0,71 → 0,74 | 0,74 → 0,73 → 0,74 |
| BK_ZAMR (zamrożony + korekta) | 0,78 → 0,77 → 0,74 | 0,78 → 0,50 → 0,46 | 0,60 → 0,60 → 0,59 | 0,60 → 0,55 → 0,59 |
| B_JEDEN (jeden model) | 0,75 → 0,76 → 0,77 | 0,75 → 0,48 → 0,52 | 0,60 → 0,60 → 0,61 | 0,60 → 0,55 → 0,64 |
| A_KOREKTA (reguła + korekta) | 0,66 → 0,62 → 0,62 | 0,66 → 0,45 → 0,46 | 0,44 → 0,39 → 0,38 | 0,44 → 0,47 → 0,45 |
| POMIESZANE (kontrola) | 0,79 → 0,76 → 0,73 | 0,79 → 0,53 → 0,45 | 0,74 → 0,71 → 0,65 | 0,74 → 0,73 → 0,69 |

Średni sukces w ciągu 300 pchnięć po zmianie (to była miara główna):

| | Kwadrat | Prostokąt |
|---|---|---|
| C_PIEC | 0,67 | 0,73 |
| BK_ZAMR | 0,61 | 0,59 |
| B_JEDEN | 0,62 | 0,60 |
| A_KOREKTA | 0,53 | 0,45 |

Koszt z góry: uczniowie z modelem — 2000 pchnięć przed zmianą; reguły — 0.

## Werdykt: POTWIERDZONE według zapisanej reguły

Pięć modeli trafia po zmianie częściej niż zamrożony model z korektą (o 6 punktów procentowych na kwadracie i 15 na prostokącie) i niż jeden model (o 5 i 13 punktów). Progi wynosiły 5 i 3 punkty; różnice są pewne na obu klockach.

## Ale: to nie jest „szybszy powrót do formy"

To zastrzeżenie zapisałem jeszcze przed biegiem, po pilocie. Teraz widać je wyraźnie.

1. **Pięć modeli jest lepszych już przed zmianą.** Na prostokącie 0,74 wobec 0,60 — to dokładnie tyle, ile wynosi ich przewaga po zmianie. Gdy liczyć każdego ucznia względem jego własnego poziomu sprzed zmiany, na prostokącie różnicy nie ma, a na kwadracie zostaje ok. 5 punktów, których nie uznaję za pewne.
2. **Na prostokącie zmiana tarcia prawie nie szkodzi** (spadek o 1–4 punkty), więc ten klocek słabo sprawdza „powrót po zmianie".
3. **Przy tarciu ×2 na kwadracie nikt nie wrócił do formy.** Pięć modeli: 0,79 przed, 0,53 zaraz po, 0,54 po 300 pchnięciach. Żadne z 12 ziaren nie odzyskało 90% własnego poziomu. Nie wiem, czy 300 pchnięć to za mało, czy na tej podkładce po prostu nie da się trafiać tak często.

Uczciwy wniosek: **więcej modeli daje lepsze przewidywanie skutków pchnięcia, przed zmianą i po niej. Nie pokazaliśmy, że daje szybszą naukę po zmianie.** Miara, którą wybraliśmy, tych dwóch rzeczy nie rozdziela.

## Twoje pytanie: czy wybór prób po przewidzianym szumie daje coś więcej niż po rozbieżności?

Nie.
- Wybór po przewidzianym szumie (C_SZUM) wobec wyboru po rozbieżności (C_PIEC): na kwadracie gorzej o 2,5 punktu procentowego (lepszy tylko w 2 z 12 ziaren), na prostokącie bez różnicy.
- Wobec losowych ćwiczeń (C_LOS): na kwadracie gorzej o 2,5 punktu, na prostokącie bez pewnej różnicy.
- Powód widać w danych: reguła szumu wybiera pchnięcia, których skutku nie da się przewidzieć (średni błąd modelu na wybranych pchnięciach 9–15 mm wobec 5–7 mm przy rozbieżności). Z takich pchnięć model niewiele się uczy.
- Sam przewidziany szum jest dobrym ostrzeżeniem o błędzie — lepszym niż rozbieżność modeli. Nadaje się więc do oceny „tu mogę się mylić", ale nie do wyboru ćwiczeń.

Przy okazji: wybór po rozbieżności też nie bije losowych ćwiczeń (kwadrat: bez różnicy; prostokąt: +1,5 punktu, niepewne).

## Inne rzeczy, które wyszły

- **Prosta korekta o ostatni błąd prawie nic nie daje.** Na zamrożonym modelu strojenie wybrało dla prostokąta brak korekty. Reguła z korektą jest lepsza od reguły bez korekty tylko na prostokącie.
- **Kontrola działa:** przy pomieszanych skutkach uczeń pogarsza się z każdym pchnięciem (o 5–6 punktów po 300 pchnięciach). Uczenie po zmianie korzysta więc z prawdziwych danych.
- **Powrót na starą podkładkę:** pięć modeli nic nie traci — nie zapomina starej podkładki.
- **Pięć modeli często myli się zgodnie:** w pierwszych 25 pchnięciach po zmianie około połowy największych błędów poprzedzała niska rozbieżność. To samo widzieliśmy w E9.
- **Trzy i dziesięć modeli zamiast pięciu:** policzone na jednym ziarnie, tylko jako sprawdzenie, że działa. Z jednego ziarna nie wyciągam wniosków.

## Jak trafiły przewidywania

Z 15 przewidywań sprawdziło się 7. Najbardziej się pomyliłem co do werdyktu: „potwierdzone" oceniałem na 7%, „odrzucone" na 40%. Nie doceniłem tego, jak bardzo pięć modeli jest lepszych od jednego już na starcie.

## Dwa błędy znalezione po drodze (oba przed biegiem głównym)

1. W pierwszym strojeniu model sprzed zmiany był niewyuczony, bo do uczenia nie weszły zapisane pchnięcia. Poprawione, dodana blokada „do uczenia weszły wszystkie zapisane pchnięcia", strojenie policzone od nowa.
2. Pierwszy start pilota nie policzył żadnego ucznia przez błąd w skrypcie uruchamiającym. Poprawione, pilot policzony od nowa.

Bieg główny nie był nimi dotknięty: 384 biegi, 0 błędów.

## Czego to nie mówi

- To symulacja i jedna zmiana (tarcie). Nic nie mówi o innych przyczynach — tym zajmie się R4b.
- „Jeden model" ma tu pięć razy mniej wag niż „pięć modeli". Nie wiem, czy liczy się liczba modeli, czy po prostu wielkość.
- Ustawienia uczniów stroiłem na 2 ziarnach przy małych różnicach.
- Budżet 300 pchnięć; przy tarciu ×2 na kwadracie to mogło być za mało.

## Co dalej

Jedna propozycja: dokładka „uczeń od zera na nowej podkładce" dla kwadratu przy tarciu ×2. Rozstrzygnie, czy 0,54 to sufit tej podkładki, czy brak czasu na naukę — bez tego nie wiadomo, czy ktokolwiek mógł tam wrócić do formy. Koszt: ok. 1 godziny. Powiedz „tak", jeśli chcesz.

Niezależnie od tego ruszam z R4b (ukryta przyczyna zmiany), bo warunek „po werdykcie R4" jest spełniony. Zatrzymam się po pilocie z kosztem modelu językowego.

Pełne liczby: `findings.md`, sekcja 1zp; pliki `logs/R4/analysis_main.json` i `logs/R4/dodatkowe_main.json`.
