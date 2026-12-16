# Raport E19: nowe czynności bez dodatkowej nauki (16.12.2026)

Wszystkie 24 ziarna policzone. Kryteria zapisano przed pomiarem (PREREG, Iteracja 119). Wykresy i przebiegi: `to_human/RAPORT_E19.html`. Dane: `logs/E19/`, analiza: `logs/E19/analiza_e19.json`, `logs/E19/analiza_kontekst.json`. Tylko symulacja, Mac, 0 USD. Przedziały 95%, jeśli nie napisano inaczej.

## Odpowiedź
**Tak, w wąskim znaczeniu: POTWIERDZONE.** Robot, który znał tylko 1000 własnych losowych pchnięć, bez pokazów i bez zmiany wag wykonał trzy zadania, których nigdy nie ćwiczył. Udało mu się w **59%** [56; 62] pierwszych prób, a w ciągu trzech prób w **87%** [85; 89].

**„Nowa czynność” znaczy tu nowy cel i nowe zakazy, nie nowy rodzaj ruchu.** Wszystkie zadania robot wykonuje tą samą umiejętnością: pchaniem jednego klocka. Sama metoda (model skutków + planowanie) jest znana. Mierzyliśmy, czy działa przy tak małym doświadczeniu.

**Robot użył przy tym wiedzy, którą sam odkrył.** Zmienna opisująca świat, ułożona bez żadnych etykiet, podniosła sukces nowych czynności. Potwierdziło to niezależne powtórzenie na świeżych ziarnach: +0,05 [+0,02; +0,08] przy 1000 pchnięć i +0,07 [+0,02; +0,12] przy 4000. Efekt jest pewny, ale nieduży.

## Zadania
1. **Obrót w miejscu** o 60–90°, bez oddalania się od startu.
2. **Wąskie przejście:** klocek 6 × 3 cm przez szczelinę 5 cm. Mieści się tylko odpowiednio ustawiony.
3. **Ominięcie przeszkody** stojącej na prostej do celu.

Robot dostaje tylko opis celu i stref zakazanych. Stół jest poziomy albo nachylony o 14°, a robot nie wie który.

## Wynik główny (przedziały 98,3%)
| warunek | wynik | spełniony |
|---|---|---|
| lepszy od modelu niewytrenowanego o co najmniej 0,20 | +0,59 [+0,55; +0,62] | tak |
| lepszy od wzoru fizycznego bez nauki | +0,22 [+0,18; +0,27] | tak |
| co najmniej połowa sukcesu przy prawdziwej dynamice | 0,63 [0,57; 0,70] | tak |

## Wszystkie roboty
| robot | 1. próba | do 3 prób | obrót | przejście | przeszkoda |
|---|---|---|---|---|---|
| zna prawdziwą dynamikę (górna granica) | **0,92** | – | 0,99 | 0,89 | 0,88 |
| 40 000 pchnięć, zna nachylenie | 0,85 | 0,99 | 0,97 | 0,74 | 0,84 |
| 4000 pchnięć + odkryty kontekst | 0,70 | 0,94 | 0,87 | 0,60 | 0,61 |
| **1000 pchnięć + odkryty kontekst** | **0,59** | **0,87** | 0,86 | 0,42 | 0,48 |
| 1000 pchnięć, bez kontekstu | 0,53 | 0,80 | 0,83 | 0,36 | 0,40 |
| prosty wielomian, te same 1000 | 0,51 | 0,79 | 0,82 | 0,35 | 0,36 |
| 200 pchnięć | 0,46 | 0,74 | 0,76 | 0,29 | 0,32 |
| wzór fizyczny bez nauki | 0,36 | 0,64 | 0,58 | 0,26 | 0,25 |
| model niewytrenowany | 0,00 | 0,01 | 0,00 | 0,00 | 0,00 |
| losowe pchnięcia | 0,00 | 0,00 | 0,00 | 0,00 | 0,00 |

Prawdziwa dynamika: 12 ziaren i 4 konfiguracje na zadanie, reszta 24 ziarna i 8 konfiguracji.

---

## Skąd bierze się wynik: model czy planista?
| | planuje 1 pchnięcie | planuje 4 pchnięcia |
|---|---|---|
| model z 1000 pchnięć | 0,28 | **0,59** |
| wzór fizyczny | 0,09 | 0,36 |

- **Planowanie kilku ruchów** dodaje +0,30 [+0,27; +0,34].
- **Wyuczony model** dodaje +0,22 [+0,19; +0,26] ponad wzór.
- **Sam planista bez wiedzy** daje 0. Potrzebne są więc obie części, a wkład planisty, napisanego przez nas, jest co najmniej tak duży jak wkład nauki.

## Im dokładniejszy model, tym lepsze działanie
Sukces rośnie razem z dokładnością modelu: 200 pchnięć 0,46, 1000 pchnięć 0,59, 4000 pchnięć 0,70, 40 000 pchnięć 0,85, prawdziwa dynamika 0,92. **To ważna różnica wobec E17-4,** gdzie lepsze przewidywanie nie poprawiało sukcesu. Tam robot mógł poprawić każdy błąd następnym pchnięciem. Tutaj jeden błąd oznacza dotknięcie ściany i porażkę.

## Czy pomaga rozpoznawanie świata? (E19-R, niezależna replikacja)
W głównym biegu robot z odkrytym kontekstem był lepszy niż robot bez niego. Było to jedno z wielu porównań, więc najpierw spróbowałem ten wynik obalić na tych samych modelach, a potem powtórzyłem całość na **24 świeżych ziarnach z nauką od zera** i kryteriami zapisanymi przed pomiarem (PREREG, Iteracja 121).

Sukces pierwszej próby w powtórzeniu:

| robot | 1000 pchnięć | 4000 pchnięć |
|---|---|---|
| **rozpoznaje świat** | **0,60** | **0,66** |
| ten sam model, ignoruje obserwacje | 0,55 | 0,58 |
| model bez kontekstu | 0,55 | 0,59 |
| myli świat (znak zmiennej odwrócony) | 0,49 | 0,45 |

| przewaga rozpoznawania świata (przedziały 98,3%) | 1000 | 4000 |
|---|---|---|
| nad modelem bez kontekstu | +0,050 [+0,023; +0,082] | +0,067 [+0,019; +0,115] |
| nad ignorowaniem obserwacji | +0,049 [+0,014; +0,091] | +0,080 [+0,039; +0,121] |
| nad myleniem świata | +0,116 [+0,070; +0,163] | +0,206 [+0,167; +0,244] |
| **werdykt** | **POTWIERDZONE** (na granicy progu 0,05) | **POTWIERDZONE** |

- **W ciągu trzech prób zysk jest większy:** +0,08 [+0,06; +0,11] przy 1000 i +0,10 [+0,08; +0,12] przy 4000. Robot przenosi rozpoznanie świata z jednej próby na następną.
- **Pomaga tam, gdzie błąd kosztuje:** przy przeszkodzie +0,12 w obu budżetach, w obrocie nic (−0,01 i −0,03, przedziały obejmują 0).
- **Pierwszy wynik był zawyżony:** przy 4000 pchnięć +0,12 w pierwszych ziarnach, +0,07 w powtórzeniu. Za miarodajne uważam powtórzenie.
- **Większe doświadczenie bez rozpoznawania świata daje mało:** model bez kontekstu zyskuje z 4 razy większej liczby pchnięć tylko 0,04.

**Granica:** robot rozpoznaje jeden z dwóch stołów, które znał z dzieciństwa. Nie sprawdzono tu nowych światów. Podaliśmy mu też z góry, że warunki opisuje jedna liczba i że zmieniają się rzadko.

## Gdzie robot zawodzi
- **Porażka to prawie zawsze naruszenie strefy zakazanej:** 41% pierwszych prób, wobec 15% przy modelu z 40 000 pchnięć.
- **Najtrudniejsze jest wąskie przejście:** 0,42.
- **Kolejne próby pomagają,** +0,28 [+0,26; +0,31], ale nie dowodzą uczenia się. Wzór fizyczny, który niczego nie zapamiętuje, zyskuje tyle samo (+0,28). Powtórzenie daje głównie nową szansę.

## Koszt
- decyzja planisty: ok. 32 ms (mediana, jeden rdzeń M1 Max), a pchnięcie trwa ok. 2,7 s;
- model: 25 950 liczb, ok. 0,1 MB;
- nauka na 1000 pchnięciach: ok. 22 s dla modelu bez kontekstu i z kontekstem łącznie;
- cały eksperyment: 3,3 godziny procesora, do 0,6 GB pamięci.

## Najmocniejsza krytyka własnego wyniku
1. **Prosty wielomian osiąga 0,51,** czyli prawie tyle co sieć bez kontekstu (0,53). Sama sieć neuronowa nie jest tu potrzebna. Przewaga pełnego systemu nad wielomianem to +0,08 [+0,05; +0,10].
2. **200 pchnięć daje już 0,46.** Budżet 1000 nie jest w tych zadaniach osiągnięciem. Na prawdziwych robotach pchanie opanowywano po dziesiątkach lub setkach przykładów ([Bauza i in. 2018](https://arxiv.org/abs/1807.09904)).
3. **Człowiek dał robotowi dużo:** planistę, opis celu, obrys klocka i dokładne miejsce stref zakazanych. Robot sam nauczył się tylko skutków pchnięć.
4. **Ściany są umowne.** Klocek przez nie przechodzi, a sędzia kończy próbę. Prawdziwego zderzenia nie sprawdzono.
5. **Położenie klocka pochodzi z symulatora z szumem,** nie z kamery.

## Odstępstwa i przewidywania
- **Odstępstwa:** żadnych w protokole. Bieg wstrzymano na czas E18-0. Podczas jednej decyzji na ziarnie 407 pomiar czasu objął długi postój, więc czas decyzji podaję jako medianę. Nie wpływa to na sukces.
- **Przewidywania po pilocie:** warunki główne (0,99, 0,85 i 0,6) trafione. Kontekst lepszy od braku kontekstu (0,3) zaszło. Lepszy od wielomianu (0,5) zaszło. Najtrudniejsze przejście (0,6) trafione.
