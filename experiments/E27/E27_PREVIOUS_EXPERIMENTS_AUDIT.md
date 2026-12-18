# E27: audyt ustaleń z poprzednich eksperymentów

18 grudnia 2026. Sprawdziłem każde zdanie z polecenia w plikach wynikowych. Pełna mapa 26 zdolności jest w [PROJECT_CAPABILITY_MAP.md](../FLOWER/PROJECT_CAPABILITY_MAP.md).

| Ustalenie z polecenia | Ocena | Na czym opieram | Poprawka |
|---|---|---|---|
| E0: model wykorzystuje wcześniejsze doświadczenie | **prawda, wąsko** | podmiana zapisu zmienia 512/512 decyzji, placebo 0/512; przeliczone ponownie 17.12 (8192 z 8192 zgodnych ze wzorem) | „doświadczenie” to jedna liczba podawana przez program, nie pamięć robota; prosty próg działa identycznie |
| E0: słabo generalizuje na nową dynamikę | **prawda** | nieznane tłumienie 2: 12% wobec 100% u wzoru | uczono na dwóch światach; na wielu światach te same 256 epizodów dało 100% (eksploracyjnie) |
| E26: ciekawość zwiększa liczbę interakcji | **prawda** | poruszony przedmiot w 82% ruchów wobec 29% na oślep | jeden robot |
| E26: ciekawość nie gwarantuje kompetencji | **prawda, mocniej** | E26: 0 uniesień w obu życiach; FLOWER: ciekawość 0 z 24 światów przy najlepszej wiedzy | – |
| E26.1B: modele kompozycyjne nie przewidywały podnoszenia | **prawda** | 0 z 294 zauważonych uniesień; M1 +15%, M2 +5% błędu; werdykt ODRZUCONE | jeden robot, dwie architektury, jedna runda strojenia |
| E26.1C: dodatkowe doświadczenia poprawiają przewidywanie | **prawda, bez przekroczenia progu** | zauważone 36% wobec 0%; −18,6% błędu przy progu 20% → NIEROZSTRZYGNIĘTE | – |
| E26.1C: pogorszenie starszych zdolności | **prawda** | przesunięte +43%, przewrócone +12%; fałszywe uniesienia 11% | dane z jednym przedmiotem na życie: to może być nierównowaga danych, nie zapominanie |
| FLOWER: planowanie z modelem dało nieosiągany wcześniej wynik | **prawda w 2D** | 13 z 24 światów wobec 0 u 12 innych reguł; po poprawce błędu D wystarcza zwykłe planowanie | metoda znana (planowanie z modelem zastępczym) |
| FLOWER: ostatnie 5 doświadczeń lepsze od wszystkich | **prawda tylko w trybie S** | FLOWER-3: −0,114 i −0,084 (S); w H brak różnicy (L2 ODRZUCONE) | model ma też pamięć w wagach; „5 ostatnich” nie znaczy, że reszta nie była potrzebna |
| Alloy Robotics: sieć IK ~20 mm, +55 mm na 100 mm poza danymi | **niesprawdzalne** | postu nie znaleziono w 3 wyszukiwaniach (przegląd literatury) | traktuję tylko jako pytanie: czy błąd MLP rośnie z odległością od danych, a modelu ze strukturą nie |

## Co z tego wynika dla E27

1. **Liczyć osobno wiedzę i umiejętność.** W projekcie wielokrotnie rozjeżdżały się (E26, FLOWER).
2. **Zawsze sprawdzić prosty punkt odniesienia** i prawdziwą kinematykę (B0). Prawie każdy dotychczasowy zysk znikał przy dobrej klasyce.
3. **Pamięć krótka bywa lepsza, ale nie zawsze**, i to trzeba mierzyć na zmianie ciała, a nie zakładać.
4. **Uważać na własne błędy w kodzie.** W FLOWER jedno ramię przez błąd w warunku losowało zamiast planować.
