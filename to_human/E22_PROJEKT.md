# E22: planista, który zna swoje granice (projekt, 16.12.2026)

**Status:** projekt i prerejestracja (PREREG, Iteracja 125). **Pełny bieg nie jest uruchomiony** i czeka na osobną decyzję. Tylko symulacja, Mac, 0 USD.

## Punkt wyjścia
Robot umie ocenić, gdzie jego model się myli (korelacja 0,62 na wybranych ruchach), a mimo to gorzej wykonuje zadania, gdy tej oceny używa. Sukces: 0,453 wobec 0,517 przy stałej ostrożności. Powód: omija ryzyko tak długo, aż kończy mu się 15 ruchów (41% prób wobec 18%).

**Dlatego rozdzielamy dwie rzeczy:**
1. **jakość oceny niepewności:** czy robot wie, jak bardzo może się pomylić;
2. **jakość decyzji:** czy z tej wiedzy robi właściwy użytek.

## Porównanie
Wszyscy planiści mają ten sam zamrożony model, te same propozycje ruchów i te same zadania. Różni ich tylko wybór.

| | kara za ryzyko | szansa ukończenia w pozostałych ruchach |
|---|---|---|
| **stały błąd wszędzie** | **S:** stała ostrożność, dostrojona | **C0** |
| **błąd oceniony z pamięci pomyłek** | **B** | **C** |

- Różnica między wierszami to wartość oceny niepewności.
- Różnica między kolumnami to wartość lepszej decyzji.

Do tego:
- **A:** obecny planista, bez ostrożności.
- **D:** jak C, ale może wykonać ruch sprawdzający, gdy spodziewany zysk przewyższa cenę.
- **Kontrola:** C z niepewnością przypisaną losowym ruchom. Przewaga z wiedzy o sobie musi wtedy zniknąć.
- **Górna granica:** pierwszy ruch oceniany w kopii symulatora. Robot tego nie ma.

## Co liczy planista C
Dla każdego ruchu wyobraża sobie 16 możliwych skutków i wybiera ruch o największej wartości:

**szansa, że ruch nie naruszy zakazu × szansa ukończenia zadania z nowego miejsca przy jednym ruchu mniej**

Ta druga szansa, V(stan, pozostałe ruchy), jest wyuczona wyłącznie z prób w wyobraźni robota: jego własny model plus jego dawne pomyłki. Nie kosztuje żadnej nowej interakcji.

Planista D dolicza cenę ruchu sprawdzającego: utratę jednego ruchu i ryzyko. Wykonuje go tylko wtedy, gdy poznanie świata jest więcej warte.

## Stała ostrożność musi być dobrym przeciwnikiem
- **S:** mnożnik błędu dostrojony z siatki 0; 0,5; 0,75; 1; 1,5 na wyobrażonych zadaniach, tak samo jak u B.
- **S\*:** najlepszy mnożnik wybrany **po fakcie** na prawdziwych wynikach, czyli na korzyść stałej. Jeśli C nie wygra z S\*, piszemy wprost, że samowiedza nie jest lepsza od dobrze dobranej stałej.

## Budżet
- 1000 interakcji na całe życie robota. Strojenie i nauka V: zero interakcji.
- W nowym świecie 5 pchnięć rozpoznawczych i najwyżej 15 ruchów na zadanie. **Ruch sprawdzający zużywa jeden z tych 15**, więc nic nie jest darmowe.

## Testy
| pytanie | porównanie | próg |
|---|---|---|
| Czy cały pomysł działa? | C − S | ≥ +0,05 i dolna granica > 0 |
| Czy pomaga sama ocena niepewności? | C − C0 | dolna granica > 0 |
| Czy opłaca się sprawdzać świat? | D − C | dolna granica > 0 |

**Potwierdzone**, gdy spełnione są dwa pierwsze. **Odrzucone**, gdy na pewno C − S < +0,05. Jakość oceny niepewności (korelacja, pokrycie 50/80/95%, przewidywanie naruszeń) podajemy w osobnej tabeli i nie mieszamy z sukcesem.

## Próba techniczna (4 życia, 72 zadania na planistę, bez wniosków)
Cały kod działa bez błędów, razem z kontrolą, wszystkimi stałymi ostrożnościami i górną granicą. Pełny bieg potrwa według szacunku **2–4 h na Macu, 0 USD**.

Dwie słabości widać już teraz:
- **Planista D bywa zbyt ciekawski.** W jednym z czterech żyć sprawdzał świat prawie 5 razy na zadanie.
- **Dostrajanie ostrożności na wyobrażonych zadaniach jest chwiejne.** Dlatego porównanie z S\* jest konieczne.

## Co mogłoby obalić pomysł
- C nie wygrywa z C0: cały zysk daje lepsza decyzja, a ocena własnej niepewności jest zbędna.
- C nie wygrywa z S\*: wystarczy dobrze dobrana stała.
- Kontrola z przestawioną niepewnością jest równie dobra: robot nie korzysta z wiedzy o sobie.
- D nigdy nie sprawdza świata albo na tym traci.

## Co jest znane, a co nasze
Niepewność w planowaniu, największa szansa celu i wartość informacji są znane (`E22_LITERATURA.md`). Nasz może być tylko pomiar: ile warta jest wiedza o własnych błędach po 1000 doświadczeń, osobno od jakości decyzji.
