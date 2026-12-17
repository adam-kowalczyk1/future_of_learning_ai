# E1: projekt prerejestracji (NIEZAMROŻONY, NIEURUCHOMIONY)

Do zamrożenia po pilotażu na ziarnach 2000–2003 i po zgodzie użytkownika.

**Miara główna:** średni zysk na zadanie = trafienie (1 albo 0) minus koszt pomiarów. Cel ± 10%.
**Dane:** 12 ziaren nauki, po 200 żyć testowych na ziarno, równo po wszystkich parach (p, c). Ziarno jest jednostką, bootstrap po ziarnach i życiach.
**Budżet nauki:** ten sam dla wszystkich uczonych wariantów, wybrany w pilotażu, podany w interakcjach.

**GO, gdy wszystkie:**
1. Zysk modelu minus zysk najlepszej prostej reguły (dostrojonej na danych nauki) ma dolną granicę 95% powyżej 0.
2. Model odrabia co najmniej połowę różnicy między najlepszą prostą regułą a filtrem Bayesa.
3. Częstość pomiaru rośnie z p i maleje z c (oba przedziały nie obejmują 0).
4. Podmiana dawnego zapisu zmienia decyzję wyraźnie rzadziej niż podmiana świeżego.
5. Przemieszana historia usuwa przewagę.

**NO-GO:** filtr Bayesa bije najlepszą regułę o co najmniej 5% zysku, a model nie spełnia punktu 1 lub 2.
**INCONCLUSIVE:** filtr Bayesa nie bije najlepszej reguły o 5%. Wtedy zadanie jest za łatwe i nie rozróżnia uczniów.

**Przewidywania:** GO 0,3; najczęstsza przyczyna porażki to punkt 1 (0,5).
