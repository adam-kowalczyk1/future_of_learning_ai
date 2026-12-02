# Kolejka hipotez (min. 5; poniżej 3 → uzupełnić)

Kolejność = priorytet (nowość × potencjał × koszt testu). Po użyciu przenieść do `findings.md` albo `DEAD_ENDS.md`.
Ostatnia aktualizacja: 2026-12-02 17:50 (cel v4: priorytet nowości). Zakończone: 1–55. Pozycja 2 („magazyn dynamiczny”) zrobiona jako Iteracja 55 — potwierdzona.

Warunki stałe: (a) bramka nowości PRZED prerejestracją — `ZNANE` / `CZĘŚCIOWO ZNANE` / `NIE ZNALAZŁEM`; `ZNANE` tylko jako kontrola; (b) punkt odniesienia obejmuje klasyczne kompresory (PPMd, xz) i dostrojoną sieć; (c) każda strona strojona z optimum wewnątrz siatki; (d) ENERGIA ≠ FLOPs; (e) czas zmierzony zegarem; (f) pierwszy test ≤ 10 min i zabójczy.

## W toku / prerejestrowane (kryteria w `PREREG.md`)
- **Iteracja 56 [LLM | CZĘŚCIOWO ZNANE]** przeniesienie w arenie strumieniowej: model z enwik8 na kodzie po samym sortowaniu, wobec PPMd na kodzie.

## Następne (po bramce nowości)
0. **[LLM | bramka do zrobienia; pomysł własny z 2026-12-02 17:30]** Sortowanie na poziomie abstrakcyjnych stanów: drugi posortowany magazyn zbudowany nie na bajtach, tylko na ciągu dyskretnych kodów (np. klasy bajtów albo skupienia przewidywań czytnika — przybliżone „stany przyczynowe”). Sąsiedzi w takim porządku dzielą długą historię stanów mimo różnych bajtów, więc dają uogólnienie, którego dosłowne dopasowania (PPM) nie mają. Sąsiedzi w literaturze: modele klasowe n-gramów (1992), N-Grammer (n-gramy po kodach utajonych), mechanika obliczeniowa. Test zabójczy: zysk w arenie strumieniowej ponad 1,476 przy tym samym budżecie; kontrola: kody losowe.
1. **[LLM | CZĘŚCIOWO ZNANE → sprawdzić głębiej]** Czytnik niezależny od alfabetu: widzi tylko strukturę dopasowań (długości, zgodność następnych bajtów sąsiadów) i rozdziela wagi między sąsiadów (wyjście wskaźnikowe + rezerwa), bez żadnego parametru związanego z tożsamością bajtu. Jeśli działa, ten sam czytnik obsługuje dowolny korpus i alfabet (inny język, kod, tokeny robota) po samym sortowaniu. Sąsiedzi (bramka 2026-12-02 16:05): Learning Universal Predictors (ICML 2024), uczenie łańcuchów Markowa w kontekście (2024–2026), klasyczna predykcja Lempela–Ziva na RLBWT (arXiv 2611.01874), sieci wskaźnikowe; samego połączenia „posortowane sąsiedztwo + czytnik bez tożsamości symboli, uczony raz” nie znalazłem. Test zabójczy: wytrenować na enwik8, ocenić na kodzie i na tekście z przestawionym alfabetem.
2. **[LLM | CZĘŚCIOWO ZNANE]** Magazyn dynamiczny: konteksty dopisywane w trakcie czytania (uczenie ciągłe bez gradientu). W pracy COUNT wskazane jako przyszłość; sąsiedzi: pamięć podręczna neuronowa, ewaluacja dynamiczna. Test: walidacja strumieniowa z dopisywaniem przeczytanych bajtów wobec magazynu statycznego i wobec PPMd.
3. **[LLM | cel liczbowy]** Nowy punkt na granicy jakość–czas na tej maszynie: enwik8 val ≤ 1,50 bpb przy ≤ 104 s treningu + sortowanie, czyli lepiej od PPMd i od małych Transformerów naraz. Sens dopiero po wyniku Iteracji 54.
4. **[LLM | hipoteza z bazy Alien 51d417427d9a1de7, nietestowana]** Pamięć kubełkowa adresowana haszem stanu ukrytego (zliczenia następnych bajtów w kubełkach) wobec adresowania n-gramem i wobec posortowanych kontekstów — ich własna ablacja dopuszcza, że n-gram wystarczy.
5. **[LLM | hipoteza z bazy Alien 65b72f510632b2c8, nietestowana; wyjaśnia Iterację 31]** Czy „łatwe” tokeny są rusztowaniem uczenia reprezentacji: podanie sieci gotowej odpowiedzi statystycznej zabiera sygnał, na którym pień buduje cechy. Test: ułamek straty wyjaśniany przez zliczenia jako zmienna sterowana.
6. **[Energia | hipoteza z bazy Alien def3488f45a89eab, do przeczytania]** Trening wag binarnych/ternarnych bez wag ukrytych (kroki „przerzucenia bitu” z poprawką krzywizny): ruch pamięci optymalizatora spada z 28 B na parametr do kilku bitów.
7. **[Robotyka | bramka do zrobienia]** Posortowane konteksty ruchu jako nieparametryczna reszta na wierzchu identyfikacji (obiekt D ze sprzężeniem stawów, poza klasą modelu). Sąsiedzi: regresja lokalnie ważona (lata 90.) — prawdopodobnie `ZNANE` co do zasady.
8. **[Optymalizacja | hipoteza z bazy Alien 54b5f1f4efd77957, nietestowana]** Trening od zera w postaci sfaktoryzowanej z równoważeniem czynników i przenoszeniem pędu; przewidywanie: pod Muonem równoważenie prawie darmowe. Sens przy d ≥ 240.

## Odłożone (znane — tylko jako kontrole)
- Strojenie przepisu z tablicami (wsad, rozmiar tablic, głębokość, budżet): zamknięte Iteracją 53.
- Zliczenia jako osadzenie wejściowe w bazie macierzy wyjściowej: opublikowane (COUNT, X 2026).
- Uwaga adresowana haszem znaków: opublikowana (Direct access attention, XI 2026).

## Zasady
- Pełny przegląd literatury (deep-research, kilka wątków) tylko w Pętli Zewnętrznej albo gdy kolejka spadnie poniżej 3 pozycji.
- Każdy wynik LLM podawać też na oknach „nowych” i obok klasycznego kompresora.
- Kluczowe twierdzenia: ≥ 3 seedy; kryteria commitowane jako `research(protocol): ...` przed pomiarem.
- Testy z założoną strukturą zawsze mają warunek na danych spoza założonej klasy.
- Pętle w powłoce: argumenty jawnie, bez zmiennych z kilkoma słowami (zsh ich nie rozdziela).
