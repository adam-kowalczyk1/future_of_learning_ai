# Sterowanie ramieniem robota przez ogólne modele językowe / wizyjno-językowe — przegląd literatury (wstępny)

Data przeglądu: 2026-12-08. Status: W TOKU (zapis przyrostowy).
Kontekst: test dwóch modeli (Claude Fable 5.2, Claude Opus 5.5) sterujących SO-101 (LeRobot, 6 serw pozycyjnych) z 3 kamerami. Wyniki testu przyjdą później. Ten plik jest niezależny od konkretnego ustawienia.

Oznaczenia głębokości: [PEŁNY] = czytany pełny tekst (lub odpowiednia tabela/sekcja), [ABS] = tylko streszczenie, [SNIPPET] = tylko fragment z wyszukiwarki.
"NIE ZNALAZŁEM" = szukałem, nie znalazłem.

Słowniczek (raz):
- VLM (vision-language model) — model językowy przyjmujący obrazy.
- VLA (vision-language-action) — model trenowany na danych robota, wypisuje akcje (np. pi0, OpenVLA). Tu NIE o nich, chyba że jako szybki kontroler.
- IK (inverse kinematics, kinematyka odwrotna) — liczy kąty stawów z zadanej pozycji końcówki (chwytaka).
- Zero-shot — bez dotrenowania na zadaniu.
- Pętla zamknięta (closed loop) — po każdym ruchu nowa obserwacja i korekta; pętla otwarta — plan wykonany "na ślepo".

(sekcje poniżej uzupełniane w toku)
