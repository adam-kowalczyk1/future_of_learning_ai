# E14 „uczenie się uczenia” — karta tezy i bramka nowości (2026-12-11)

**Pytanie.** Czy mała sieć (0,8 mln parametrów) sama odkrywa nieznaną zasadę świata, eksperymentując, i czy **uczy się uczyć**: czy po poznaniu N światów (praw Pracowni) potrzebuje mniej prób na świecie N+1 z rodziny, której nie widziała (T4) albo jakościowo innej (G⁺)?

**Ramiona przy tym samym budżecie ruchów w świecie i tych samych krokach gradientu:** A własne eksperymenty (gra sama, uczy się na swoich zapisach, ruchy ważone wynikiem całego epizodu), B losowe eksperymenty, C eksperymenty gracza bayesowskiego (naśladowanie), D jak A z przemieszaną lampą (kontrola).

## Najbliższe prace (Lacuna, 2026-12-11) i różnica

| Praca | Co już pokazano | Czego tam nie ma, a jest tu |
|---|---|---|
| Duan i in. 2016, RL² | sieć rekurencyjna uczona RL na wielu zadaniach adaptuje się w kontekście | brak porównania źródeł doświadczeń przy równym budżecie; rodziny zadań bez odłożonych rodzin jakościowo innych |
| Dasgupta i in. 2019, *Causal reasoning from meta-RL* | agent meta-RL robi interwencje i wnioskuje o przyczynach w małych grafach | jeden typ świata (grafy przyczynowe), brak krzywej „próby na świecie N+1 od N” |
| Wang i in. 2021, *Alchemy* | środowisko do meta-RL z ukrytą strukturą; agenci słabo ją wykorzystują | to samo pytanie, ale bez ramion B/C/D i bez rodzin odłożonych |
| ICPE, *In-Context Learning for Pure Exploration*, ICLR 2026 ([Lacuna](https://lacuna.tiptreesystems.com/work/in-context-learning-for-pure-exploration-7hux/version/art_73cab7f681064950b7b27c47df15f4f3)) | transformer uczony meta-RL sam projektuje eksperymenty i dorównuje optymalnym metodom **wewnątrz rodziny zadań** | uogólnienie na nowe rodziny nie jest badane; brak kontroli z przemieszanymi odpowiedziami |
| Raventós i in. 2023, *Pretraining task diversity…* (NeurIPS; [Lacuna](https://lacuna.tiptreesystems.com/work/pretraining-task-diversity-and-the-emergence/version/art_4a8d9672376b4b329b09ddb55d6a54bb)) | poniżej progu liczby zadań sieć jest bayesowska na zadaniach treningowych, powyżej przechodzi w ogólny algorytm (regresja liniowa, dane bierne) | dane bierne; tu sieć sama wybiera eksperymenty, świat dyskretnych praw, rodziny odłożone |
| Lake i Baroni 2023, MLC | meta-uczenie złożeń daje ludzkie uogólnianie systematyczne | uczenie z gotowych przykładów, bez eksperymentowania |

**Różnica (do sprawdzenia, nie twierdzenie):** to samo zestawienie — własne eksperymenty vs losowe vs naśladowanie Bayesa vs przemieszana lampa przy równym budżecie — z krzywą „próby do kryterium na świecie N+1 od liczby poznanych światów” na rodzinach odłożonych w całości. Nie znalazłem pracy, która mierzy to wszystko naraz. [INFERRED: przeszukanie Lacuna, 3 zapytania; mogłem coś przeoczyć.]

**Czego się spodziewam (z Raventós):** przy N ≤ 100 sieć zachowa się jak gracz znający tylko prawa treningowe — dobra na T0, słaba na T4 — a krzywa dla rodzin odłożonych może być płaska. Wynik „nie uczy się uczyć” zapisuję tak samo starannie jak każdy inny.
