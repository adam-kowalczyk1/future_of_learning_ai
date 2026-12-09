# Ruch ramienia robota z tekstu: gesty, przenoszenie ruchu człowieka, trajektorie z języka, dane (stan na 2026-12-09)

(SZKIC — zapis przyrostowy; pełne sekcje poniżej będą uzupełniane.)

Znalezione do tej pory (abstrakty z export.arxiv.org API [ABS]):
- GenEM 2401.14673; ELEGNT 2501.12493; EMOTION 2410.23234; ImitationNet 2309.05310; S3LE 2103.06447; AnyTeleop 2307.04577; RT-Trajectory 2311.01977; VoxPoser 2307.05973; Code as Policies 2209.07753; LATTE 2208.02918; ExTraCT 2401.03701; MotionGPT 2306.14795; MotionGlot 2410.16623; DROID 2403.12945.
- 2026: ECHO 2603.16188, TextOp 2602.07439, Kinora 2611.11601 (humanoidy); DemoBridge 2607.09519 (ludzka ręka → ramię); Augmented Body Communicator 2505.05832 (LLM + ramię).

## Zapis pośredni (liczby już potwierdzone w pełnych tekstach)
- GenEM [PEŁNY]: GPT-4 (gpt-4-0613, temp 0), few-shot CoT → kod sterujący z API robota; badanie 1: 30 osób (1 odrzucona), 10 zachowań, 3 warunki, Likert 7-pkt; GenEM++ gorszy od animatora w 2/10 (Shake, Follow); badanie 2: 24 osoby; wideo online. Robot mobilny + symulowany Spot.
- ELEGNT [PEŁNY]: lampa na przerobionym 6-DOF ramieniu (WidowX 250), ruchy zaprojektowane ręcznie przez badaczy i animatorów (NIE z LLM); 30 zrekrutowanych → 21 ważnych; 6 zadań; skala 0–100.
- EMOTION [PEŁNY]: humanoid; LLM generuje sekwencję 22 liczb/krok (pozycja 3D + Euler 3D dłoni + 5 palców ×2 ręce); 2 demonstracje z Apple Vision Pro ("idle", "right-hand wave"); IK + interpolacja; 30 → 22 ważnych; 10 gestów.
- ABC 2505.05832 [PEŁNY]: LLM bezpośrednio generujący wartości silników ramienia → „uncontrolled movements”; zamiast tego wybór z biblioteki nagranych ruchów; 6 użytkowników (4 DMD, 2 ALS), 14 osób w teście rekomendacji.
- ImitationNet [PEŁNY]: TIAGo++ (2× 7-DoF), 15 mln losowych póz robota + HumanML3D 14 616 ruchów / 28,59 h; MSE kątów 0,21 vs S3LE 0,44; 1,5 kHz vs 0,4 kHz; RTX A4000; limity i kolizje robi whole-body controller.
- RT-Trajectory [PEŁNY]: nowe zadania, szkice od człowieka: 2D 50%, 2.5D 67%, RT-1 17%, RT-2 11%, RT-1-goal 26%.
- ExTraCT [PEŁNY]: preferowany ~80%; 15 osób w badaniu symulacyjnym; próg podobieństwa 0,6.
