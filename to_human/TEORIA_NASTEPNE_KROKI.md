# Dwa projekty teoretyczne: robot projektujący eksperymenty i wyłanianie się nowych pojęć (E21)

Stan na noc 15/16.12.2026. **Nic z tego nie jest zaimplementowane.** Liczby pochodzą z E16–E19; źródła zewnętrzne podlinkowane.

## Co już wiemy i co ogranicza oba pomysły
- **Jedna ukryta liczba działa bez etykiet** (ODKRYTY, 24 ziarna): odzyskuje 0,72 [0,69; 0,75] przewagi modelu znającego świat po 5 pchnięciach.
- **Ta liczba opisuje dryf klocka, nie kąt stołu.** Przy 14° i dużym tarciu pokazuje łagodniejszy stół i wtedy szkodzi (szczegóły w `RAPORT_E17_4.md`). Robot znalazł to, co było potrzebne do przewidywania w jego dzieciństwie, i nic więcej.
- **Wyuczona „wartość doświadczenia” nie zadziałała** (E16: −0,009 [−0,021; +0,003]). Każda propozycja aktywnego wyboru musi wyjaśnić, dlaczego tym razem będzie inaczej.

---

# Część I. Robot, który sam projektuje eksperymenty

## Pętla
1. **Wykrycie braku wiedzy.** Seria zaskoczeń (niskie prawdopodobieństwo skutków) większa, niż tłumaczy szum modelu.
2. **Kilka wyjaśnień zamiast jednego.** Cztery rodzaje, każde z własną konsekwencją:

| hipoteza | co przewiduje | co robić |
|---|---|---|
| H1: świat jest inny, ale znanego typu | istnieje wartość c, przy której zaskoczenie znika | zmienić kontekst, nie wagi |
| H2: brakuje zmiennej | żadne c nie pomaga, a reszty są powtarzalne | dodać wymiar (Część II) |
| H3: model jest zły tylko w jakimś rejonie | zaskoczenia skupione w części przestrzeni pchnięć | uczyć wagi na tym rejonie |
| H4: to szum | te same pchnięcia dają różne skutki | nic; przestać pytać |

3. **Wybór działania rozróżniającego.** Pchnięcie, dla którego hipotezy przewidują **najbardziej różne** skutki względem szumu (oczekiwany spadek niepewności co do hipotezy). Dla H4 kluczowe jest **powtórzenie** tego samego pchnięcia.
4. **Obserwacja i aktualizacja** rozkładu po hipotezach.
5. **Sprawdzian użyteczności.** Nowa wiedza zostaje tylko wtedy, gdy zmniejsza błąd na odłożonych pchnięciach **i** poprawia zadanie, którego nie użyto do jej zdobycia (zadania E19).

**Czym różni się od nieudanego E16:** tam sieć zgadywała ogólną wartość pchnięcia z jego cech. Tu wartość wynika z jawnych hipotez i można ją policzyć bez uczenia osobnej sieci.

## Krytyka
- **W obecnym świecie prawie nie ma czego zyskać.** Losowe pchnięcia rozpoznają świat po 2–3 próbach. Idealny wybór oszczędziłby 1–2 pchnięcia. Sens pojawia się dopiero przy kilku zmiennych naraz, z których część ujawnia tylko rzadkie pchnięcie.
- **To nie jest nowe.** [ASID](https://arxiv.org/abs/2404.12308) wybiera ruchy maksymalizujące informację o parametrach i działa na prawdziwym robocie. [EmbodiedRSI](https://arxiv.org/abs/2610.10498) ma graf hipotez i wybór eksperymentów według wartości informacji, także na SO-101 (46% → 71,3%), ale korzysta z gotowych dużych modeli. [Causal Curiosity](http://proceedings.mlr.press/v139/sontakke21a.html) uczy robota samodzielnych eksperymentów. Nasza nisza to wersja **bez gotowych modeli i przy ~1000 interakcji**.
- **Ryzyko samooszukiwania:** hipotezy testuje ten sam model, który je postawił. Dlatego krok 5 musi używać innego zadania.

## Najtańszy test, który może ten pomysł zabić
Świat z dwiema ukrytymi zmiennymi (tarcie i położenie środka masy). Cztery ramiona: pchnięcia losowe, rozróżniające hipotezy, „największa niezgoda sieci”, najlepsze możliwe pchnięcie (liczone w symulatorze). Miara: liczba pchnięć do ustalonej jakości przewidywania. **Jeśli najlepsze możliwe pchnięcie oszczędza mniej niż 2 pchnięcia wobec losowych, kończymy ten kierunek.** Ten krok nie wymaga uczenia niczego nowego.

---

# Część II. E21: czy system sam zdecyduje, ilu zmiennych potrzebuje?

## Co ODKRYTY naprawdę potrafi, a co podaliśmy mu z góry
| element | kto go dostarczył |
|---|---|
| istnieje dokładnie jedna ukryta zmienna | my |
| jest liczbą od −1 do +1 na siatce 9 wartości | my |
| zmienia się rzadko (ok. raz na 40 pchnięć) | my |
| reszty zapisane w układzie stołu, więc „w dół” jest jednym kierunkiem | my |
| dzieciństwo zawiera tylko jeden rodzaj zmiany | my (dobór światów) |
| które chwile należą do którego świata | **robot** |
| co ta liczba znaczy i jak zmienia skutki pchnięć | **robot** |
| ustawienie w kolejności, także dla kątów niewidzianych | **robot** |

Uczciwie: robot wypełnił treścią zmienną, którą dla niego zarezerwowaliśmy. **Nie odkrył, że zmienna jest potrzebna.** To dopiero pytanie E21.

## Mechanizmy i ich słabe strony
1. **Wykrycie brakującej zmiennej.** Sygnał: reszty przewidywalne z niedawnej historii, choć najlepsze c już wybrano. Taki przypadek widać przy krótszym ruchu napędu: najlepsze c zmniejsza błąd tylko o 2–9% (12 ziaren). *Słabość:* brak zmiennej i za mała sieć dają podobny objaw. Rozróżnia je test: czy pomaga historia, czy tylko więcej wag.
2. **Tworzenie zmiennej.** Dodać drugi wymiar c i zostawić go tylko, gdy zmniejsza błąd na **odłożonych blokach** dzieciństwa o więcej niż koszt (kryterium długości opisu albo wiarygodność brzegowa). *Znane:* nieskończone mieszaniny modeli świata ([Xu i in. 2020](https://lacuna.tiptreesystems.com/work/task-agnostic-online-reinforcement-learning-with-an-infinite/version/art_03fce3a23b844d87be09780b9162fbb5)), które same dodają światy. Dodają jednak **przypadki**, a nie **osie**, więc nie składają „stromo” ze „ślisko”.
3. **Rozdzielanie pomieszanych właściwości.** Nachylenie i tarcie dają ten sam dryf. [Locatello i in. 2019](http://proceedings.mlr.press/v97/locatello19a.html) dowodzą, że bez dodatkowych założeń rozdzielenie czynników z samych obserwacji jest niemożliwe. **Robot ma jednak działanie.** Może pchnąć w górę i w dół stołu albo zmienić przedmiot przy tym samym stole. Rozdzielenie jest więc możliwe tylko przez eksperyment, co łączy E21 z Częścią I.
4. **Łączenie powtarzających się zależności.** Dwie zmienne zawsze zmieniające się razem zastąpić jedną. *Słabość:* to samo zjawisko, które w naszym dzieciństwie skleiło kąt z dryfem. Łączenie jest bezpieczne tylko odwracalnie.
5. **Usuwanie zbędnej wiedzy.** Usunąć wymiar i sprawdzić błąd **oraz** zadania. W E17-4 sam sukces zadania kazałby usunąć także użyteczną zmienną, bo jej brak nie obniżał sukcesu. Kryterium musi więc obejmować trudniejsze zadania.
6. **Składanie w nowe prawa.** Najtrudniejsze. Nic w naszych wynikach na to nie wskazuje, a w Pracowni (gra w odkrywanie praw) modele językowe nie odkryły żadnego prawa spoza podanej gramatyki (0 z 12). Duże modele wideo też zawodzą poza zakresem danych i raczej naśladują najbliższy przypadek ([Kang i in. 2025](https://openreview.net/forum?id=DLlVjZQ7vD)).

## Minimalny eksperyment E21-0 (tylko projekt)
- **Dzieciństwo:** trzy ukryte przyczyny zmieniają się niezależnie: nachylenie, tarcie, środek masy. Robot nie wie, ile ich jest.
- **Ramiona:** 1, 2, 3 i 5 wymiarów na sztywno; liczba wymiarów wybierana samodzielnie; wersja znająca prawdę.
- **Pytania:** czy wybrana liczba jest bliska 3; czy nieużywane wymiary gasną; czy **nowa kombinacja** znanych przyczyn jest przewidywana tak dobrze jak znane kombinacje.
- **Co zabija pomysł:** jeśli wersja z 5 wymiarami na sztywno jest równie dobra, samodzielny wybór liczby pojęć niczego nie wnosi poza elegancją.
- **Największe ryzyko:** 1000 interakcji może nie wystarczyć do rozdzielenia trzech przyczyn. Trzeba to policzyć górną granicą, zanim powstanie mechanizm.

## Ocena
Część II ma większą szansę na oryginalny wkład niż Część I, ale tylko w wąskim sformułowaniu: **robot dodaje oś kontekstu wtedy, gdy sam wykryje jej brak, i rozdziela przyczyny własnym działaniem, przy budżecie rzędu 1000 interakcji.** Szacuję szansę, że to zadziała w pchaniu klocka, na ok. 1 do 3. Obie części mają sens dopiero, gdy kontekst poprawia działanie, a nie tylko przewidywanie. **E19-R pokazało to w dwóch znanych światach** (+0,05…+0,07 sukcesu nowych zadań). Czy działa to w nieznanych warunkach, sprawdza E20.
