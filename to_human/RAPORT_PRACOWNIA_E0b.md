# Pracownia, wersja 0b: czy poprawiona gra coś mierzy?

*Wersja tekstowa, bez modelu językowego. Tylko symulacja na procesorze, 0 USD. Stan: 2026-12-10 10:17 UTC.*

## Co sprawdzaliśmy

Etap 0 pokazał, że gra była za łatwa: zapas klocków zdradzał prawo, jedna runda prawie wystarczała, a pytania nic nie dawały. Na Twoje „Popraw grę" zmieniłem pięć rzeczy i powtórzyłem etap 0.

- **Zapas:** zawsze pełny zestaw 24 klocków, taki sam w każdej rundzie. Nic w nim nie zależy od prawa.
- **Przykład:** jeden wiersz zamiast dwóch. Uczeń wypełnia dwa wiersze sześcioma klockami.
- **Pytanie:** dowolne trzy klocki na podkładce; lampa mówi, czy ta trójka spełnia regułę. Kosztuje jeden ruch.
- **Głębokość 3:** prawa z trzech części są w grze.
- **Odkładane rodziny:** tylko trzy naprawdę osobne (KOLEJNOŚĆ, LICZBA, MIEJSCE).

Uczniowie (wszyscy znają gramatykę praw):
- **Przegląd po kolei** — trzyma się pierwszego prawa, które pasuje do dotychczasowych lamp. Nie pyta.
- **Asekurant** — wybiera wypełnienie, które pasuje do największej części możliwych praw. Nie pyta.
- **Bayesowski z pytaniami** — próbuje, gdy jest dość pewny, inaczej zadaje najbardziej pouczające pytanie.
- **Bayesowski bez wiedzy o zmianie prawa** — nie wie, że po 3 trafieniach prawo się zmienia.

Bieg: 12 ziaren, 432 prawa z gramatyki i 36 spoza niej, po każdym drugie prawo bez ostrzeżenia. Budżet 30 ruchów na prawo (próby i pytania razem), kryterium 3 trafienia z rzędu. Reguły odczytu zapisałem przed biegiem.

## Wynik

**Przestrzeń praw urosła ze 23 tysięcy do 3 milionów**

| Głębokość | Grywalnych praw |
|---|---|
| 1 | 59 |
| 2 | 20 296 |
| 3 | 3 031 775 |

**Prawa z gramatyki: wynik i odsetek sesji bez kryterium**

Wynik to „pole": 1 = kryterium w pierwszym możliwym ruchu, 0 = brak kryterium w 30 ruchach.

| Uczeń | Głębokość 1 | Głębokość 2 | Głębokość 3 |
|---|---|---|---|
| Bayesowski z pytaniami | 0,87 (0%) | 0,59 (6%) | 0,47 (6%) |
| Asekurant, bez pytań | 0,89 (0%) | 0,35 (46%) | 0,35 (48%) |
| Przegląd po kolei, bez pytań | 0,85 (0%) | 0,39 (39%) | 0,33 (43%) |

- Uczeń z pytaniami potrzebuje średnio 4,8 / 12,3 / 16,0 ruchu na głębokości 1 / 2 / 3. Zadaje średnio 7 pytań na prawo.
- **Pytania pomagają.** Uczeń z pytaniami jest lepszy od asekuranta o 0,12 pola; tak było w każdym z 12 ziaren. Na głębokości 2 różnica to 0,24, na głębokości 3 — 0,13.
- Na głębokości 1 pytania lekko szkodzą (−0,02): prawo jest tak proste, że szkoda ruchu na pytanie.
- Przegląd po kolei kończy w 5 ruchach tylko w 14% sesji na prawach głębokości 2–3. W etapie 0 kończył w 3–4 prawie zawsze.
- Asekurant i przegląd po kolei są praktycznie równe (różnica 0,003).

**Zmiana prawa bez ostrzeżenia**

| Uczeń | Wynik na drugim prawie | Próby „po staremu" |
|---|---|---|
| Bayesowski z pytaniami | 0,59 | 0,04 na prawo |
| Ten sam, bez wiedzy o zmianie | 0,47 | 0,73 na prawo |

Wiedza o tym, że prawo się zmienia, daje 0,13 pola (w każdym z 12 ziaren).

**Prawa spoza gramatyki**

Żaden uczeń nie doszedł do kryterium w żadnej z 36 sesji. W etapie 0 dochodzili w ponad połowie, bo zapas zdradzał prawo.

**Testy generatora**

| Test | Wynik | Odczyt |
|---|---|---|
| Losowy uczeń rzadziej niż 1 na 10 000 | 176 praw ze 177 poniżej progu; jedno ma 1,2 na 10 000; średnio 0,05 na 10 000 | **nie przechodzi dla każdego prawa** |
| Antyasekuracyjny, na rundzie | w żadnej rundzie jedno wypełnienie nie pasuje do ponad połowy możliwych praw (średnio do 15%) | przechodzi |
| Antyasekuracyjny, na uczniach | uczeń z pytaniami lepszy od asekuranta o 0,12 | przechodzi |
| Zapas nie zdradza prawa | zapas jest zawsze ten sam | spełnione z konstrukcji |

## Werdykt

Wersja 0b, tak jak etap 0, nie rozstrzyga żadnej tezy. Odpowiedź na pytanie „czy gra coś mierzy" brzmi teraz: **tak.**

Wszystkie trzy warunki zapisane przed biegiem są spełnione:
1. Przegląd po kolei nie kończy już w 3–5 ruchach (14% sesji wobec progu 50%).
2. Zadawanie pytań daje mierzalną przewagę.
3. Najlepszy uczeń nie jest ani przy suficie, ani przy podłodze (0,53 na głębokości 2–3, 6% sesji bez kryterium).

Z 8 przewidywań sprawdziło się 7. Nie sprawdziło się jedno: że test losowego ucznia przejdzie dla każdego prawa.

## Czego to nie mówi

- **Wszyscy czterej uczniowie znają gramatykę.** Gra rozróżnia, jak dobrze uczeń używa ruchów. Nie wiemy jeszcze, jak wypadnie ktoś, kto gramatyki nie zna — to pytanie etapów 1 i 3.
- **Uczeń z pytaniami nie jest najlepszym możliwym.** Liczy na próbce 4000 praw i 16 kandydatów. Prawdziwy sufit gry może leżeć wyżej.
- **Jedno prawo ze 177 przekracza próg losowego ucznia.** To za mało, żeby psuć wyniki, ale próg grywalności trzeba lekko zaostrzyć przed etapem 1.
- Symulacja losowego ucznia przez prawdziwy kod gry jeszcze się liczy (40 000 sesji). Dopiszę wynik.
- Dalej nie ma: ukrytej masy w prawach, „trudnych negatywów", nauczyciela, Lampy przyczyn.
- Warstwa treningowa dla „mózgu" jest mała (1300–2200 praw), bo dwie z trzech osobnych rodzin są odłożone. To sprawa etapu 3.

## Co dalej

Jedna propozycja: **etap 1 na tej wersji gry** — model językowy jako uczeń i nauczyciel. Najpierw pilot z kosztem i czasem; przed biegiem głównym zapytam, jeśli wyjdzie ponad 20 USD albo 6 godzin. Przy okazji zaostrzę próg grywalności, żeby test losowego ucznia przechodził dla każdego prawa.
