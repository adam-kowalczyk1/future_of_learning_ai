# Chwyt i umiejętności poniżej modelu językowego (SO-101, wolny planista LLM) — rejestr rozwiązań

Data: 2026-12-09. Status: W TOKU (zapis przyrostowy).
Kontekst: test użytkownika 2026-12-08 (patrz `analiza_testu_uzytkownika.md`): płaska płytka ~2 cm chwytana z góry 0/5 (Opus 5.5), Fable 5.2 tylko pchał płytki (4 płytki, 32 min, 94 ruchy); rolka taśmy 1/1; tkanina 3/8 (tylko gdy ruchoma szczęka zgarnęła brzeg przyciśniętej tkaniny). Chwytak SO-101: jedna szczęka ruchoma, STS3215, moment 15%. Jedno wywołanie = jedna akcja, 6–8 s na wywołanie.

Oznaczenia: [PEŁNY] pełny tekst/tabela czytana; [ABS] tylko streszczenie; [SNIPPET] tylko fragment z wyszukiwarki. „NIE ZNALAZŁEM” = szukałem, nie znalazłem. [WNIOSEK] = moje wnioskowanie.

Słowniczek (raz):
- Chwyt nieprehensylny (non-prehensile) — ruch bez zamykania palców: pchanie, przesuwanie, obracanie o krawędź.
- Pre-grasp — ruch przygotowujący obiekt do chwytu (np. zsunięcie płytki do krawędzi stołu, by wystawała).
- IBVS (image-based visual servoing) — serwowizja: pętla, która co klatkę przesuwa ramię, aż obiekt znajdzie się w zadanym miejscu obrazu (np. w środku obrazu z kamery na nadgarstku).
- ACT, Diffusion Policy, SmolVLA, pi0/pi0.5 — wyuczone polityki (sieci), które z obrazów i stanu robota wypisują ruchy stawów kilkadziesiąt razy na sekundę; uczone z pokazów człowieka (teleoperacja ramieniem-liderem).
- HIL-SERL — uczenie ze wzmocnieniem na prawdziwym robocie z poprawkami człowieka (human-in-the-loop).

---
## Notatki robocze (surowe)

