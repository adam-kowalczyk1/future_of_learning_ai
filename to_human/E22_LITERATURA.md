# E22: co już istnieje, a co mogłoby być nasze (stan na 16.12.2026)

Pytanie E22: czy robot potrafi rozpoznać granice własnej wiedzy i wykorzystać je przy podejmowaniu decyzji?

**Jak czytać źródła.** Przegląd ok. 50 prac, większość na poziomie streszczenia. Liczby z MOPO, KiTe i ActivePusher sprawdzono drugi raz na stronach prac, ale przez narzędzie streszczające. Przed cytowaniem w publikacji trzeba je odczytać z oryginału.

## Najkrócej
- **Samo „planuj ostrożniej tam, gdzie model jest niepewny” jest znane**, także w pchaniu klocków.
- **Kontrola „znam wielkość błędu, ale nie kierunek” też istnieje.** MOPO (2020) ma wariant z prawdziwą wielkością błędu jako karą i nazywa go górną granicą swojej metody. Na jednym zbiorze wypadł lepiej od miary wyuczonej (6984 wobec 6406), na drugim gorzej (3819 wobec 4017). Nie jest więc ścisłą granicą.
- **Najbliższa praca to KiTe (2026):** pchanie z przeszkodami, do 1000 losowych pchnięć na obiekt, wyuczona niepewność. Na tle kary za niepewność osiąga w symulacji 86–88% wobec 28–46%. Planuje jednak całą drogę z góry i nie poprawia planu po każdym pchnięciu.
- **Nie znaleźliśmy** w pchaniu robota, który wykonuje ruch sprawdzający tylko wtedy, gdy spodziewana korzyść przewyższa jego koszt.

## Co jest znane, a co byłoby nasze
| mechanizm | najbliższa praca | ocena |
|---|---|---|
| niepewność modelu w planowaniu | [PILCO 2011](https://spiral.imperial.ac.uk/entities/publication/5d3d92ac-439a-47c4-beb8-311c3c7122cc), [PETS 2018](https://arxiv.org/abs/1805.12114), [Hewing 2017](https://arxiv.org/abs/1705.10702) | **znane** |
| to samo w pchaniu (planista B) | [Arruda 2017](https://arxiv.org/abs/1710.04005), [ActivePusher 2025](https://arxiv.org/abs/2506.04646) | **znane** |
| największa szansa osiągnięcia celu (planista C) | [KiTe 2026](https://arxiv.org/abs/2605.09046) | **znane** w planowaniu z góry; z poprawianiem planu po każdym ruchu nie znaleźliśmy |
| przewidywanie błędu własnego modelu | [MDE 2021](https://arxiv.org/abs/2206.05573), [McConachie 2020](https://arxiv.org/abs/2001.11051) | **znane** |
| szum zależny od ruchu w pchaniu | [Bauza i Rodriguez 2017](https://arxiv.org/abs/1704.03033) | **znane** |
| kalibracja lokalna | [LUCCa 2024](https://arxiv.org/abs/2409.08249) | **znane** |
| odległość od danych jako niepewność | [Knuth 2020](https://arxiv.org/abs/2010.08993), [SUMO 2024](https://arxiv.org/abs/2408.12970) | **znane** |
| ruch sprawdzający z rachunkiem kosztu (planista D) | zasada: [BAMCP 2012](https://arxiv.org/abs/1205.3109), [Act-Then-Measure 2023](https://arxiv.org/abs/2303.08271); pchanie: [Pushing Neural Process 2025](https://arxiv.org/abs/2504.17924) | zasada **znana**, taki pomiar w pchaniu **nieznaleziony** |
| drabina wartości wiedzy o własnym błędzie na jednym zamrożonym modelu | sama wyrocznia: [MOPO 2020](https://arxiv.org/abs/2005.13239) | miejsce użycia **nieznalezione**, pewność średnia |
| rozdzielenie „nie znam tego świata” od „mój model jest tu zły” i decyzja zależna od rodzaju niewiedzy | osobne części znane | dla zmiennych tworzonych w trakcie życia **nieznalezione**, pewność średnia |

## Czego uczą wcześniejsze wyniki
- **Lepsze przewidywanie nie musi dać lepszego działania.** To znany problem ([Lambert 2020](https://arxiv.org/abs/2002.04523)), który widzieliśmy też w E21.
- **Kara za niepewność nie zawsze pomaga.** W KiTe prawie nic nie dała, a w ActivePusher pomogła.
- **Dobre szeregowanie błędów nie oznacza dobrej skali.** Planista liczący szansę sukcesu potrzebuje skali, dlatego kalibrację mierzymy osobno ([praca z 2026](https://arxiv.org/abs/2611.02699)).
- **Aktywne sprawdzanie świata bywa bez wartości.** W prostym układzie zysk był bliski zera ([Dual GP-MPC 2025](https://arxiv.org/abs/2511.08542)).
- **Wariancja procesu Gaussa przy stałym szumie mówi tylko, jak daleko są dane,** a nie gdzie robot się mylił. Dlatego dodaliśmy pamięć własnych pomyłek.

## Wniosek dla projektu
Wkładem nie może być samo „niepewność pomaga”. Może nim być uczciwy pomiar: ile warta jest wiedza o własnym błędzie, gdy robot ma 1000 doświadczeń i planuje od nowa po każdym ruchu, oraz kiedy opłaca się ruch sprawdzający. To wkład pomiarowy, nie nowa zasada.
