# Algorytmy „ciekawości” (motywacji wewnętrznej) i ich zmierzone efekty — rejestr dla E9

*Zapis przyrostowy, 2026-12-09. Stan wiedzy: grudzień 2026. Etykiety: [PEŁNY] = czytany pełny tekst (HTML arXiv/ar5iv), właściwa sekcja lub tabela; [ABS] = tylko streszczenie (export.arxiv.org API); [SNIPPET] = fragment z wyszukiwarki; [STARSZE] = wynik sprzed 2022. [WNIOSEK] = moje rozumowanie, nie twierdzenie źródła.*

*Nie powtarzam tego, co już jest w `research_notes/Sędzia w uczeniu robota/uczenie_bez_sedziego.md` (HER, Disagreement 67%/17%/1% na Sawyerze — tu tylko wyjaśnienie, skąd 1%; ALAN; Skew-Fit; Plan2Explore z abstraktu — tu liczby z tabeli).*

**Słowniczek (raz):** *motywacja wewnętrzna* — nagroda liczona przez samego robota, nie przez sędziego; *model w przód* (forward model) — przewiduje skutek akcji: (stan, akcja) → następny stan; *model odwrotny* — (stan, pożądany skutek) → akcja; *zespół modeli* (ensemble) — kilka modeli w przód uczonych z różnych losowych startów; *niezgoda* (disagreement) — rozrzut ich przewidywań; *niepewność epistemiczna* — z braku danych (maleje z danymi); *aleatoryczna* — szum świata (nie maleje); *postęp uczenia* (learning progress, LP) — o ile spada błąd modelu w danym rejonie w czasie; *pseudo-licznik* — przybliżona liczba odwiedzin stanu z modelu gęstości; *empowerment* — ile wpływu (informacji) akcje mają na przyszłe stany; *pokrycie* (coverage) — jaka część przestrzeni została odwiedzona.

---
