# Następny kierunek

Szkic z 18 grudnia ok. 0:45; uzupełniony po wynikach robota (część „Robot”).

## Jedno zdanie

**Dać robotowi z E26 to, co we FLOWER okazało się konieczne: wybieranie następnego ruchu przez wyobrażenie jego skutku i porównanie go z zamiarem, w sytuacji, którą da się powtórzyć.** Nie dokładać warstw do modelu świata i nie zwiększać ciekawości.

## Dlaczego to, a nie co innego

1. We FLOWER zamiar osiągali tylko uczniowie, którzy planowali próby modelem uczonym na własnych porażkach (13 z 24 światów; inni 0).
2. Robot E26 miał model świata, ale wybierał ruchy ciekawością, a ta we FLOWER daje wiedzę, nie umiejętność.
3. Modele robota nie wyobrażają sobie uniesienia (najwyżej 24 mm). Planowanie zadziała więc dopiero wtedy, gdy model zobaczy pierwsze częściowe uniesienia. To jest główne ryzyko: tryb H we FLOWER pokazał, że bez nich nic nie działa.

## Co usunąć albo zamrozić

- **Ciekawość przez niezgodę modeli jako jedyny wybór ruchów.** Zostawić tylko jako źródło ogólnej wiedzy, nie jako drogę do umiejętności.
- **Modele „składające dotyki”** (E26.1B): bez zysku.
- **Pamięć porażek jako osobny spis.** We FLOWER wystarczyła wiedza w modelu; spis nie był potrzebny.
- **„Kamienie milowe” i postęp kompetencji** w obecnej postaci: nic nie dały.

## Czego nie wiadomo i jak to sprawdzić tanio

- **Hipoteza L (model lokalny):** potwierdzona w trybie S, nie w H. Model lokalny pomaga po pierwszym częściowym sukcesie, nie przed nim.
- **Czy brak uniesień to brak doświadczenia:** E26.1C mówi, że głównie tak: z 101 własnymi uniesieniami model zauważa 36% uniesień zamiast 0%.

## Robot: plan E27

Robot wybiera ruch, wyobrażając sobie jego skutek modelem świata, pod zamiar „utrzymany wysoko na końcu” (nie chwilowa wysokość, bo to prowadzi do podrzucania). Model douczany na bieżąco, głównie z ostatnich prób. Powtarzalna sytuacja: jeden przedmiot na kilkaset ruchów, potem nowy. 16 żyć. Rywale: zamiar bez modelu, ślepy, ciekawość z E26. Dodatkowo sprawdzić przeniesienie na nowe przedmioty. **Porzucić model świata jako drogę do umiejętności**, jeśli nie da więcej żyć z uniesieniem niż zamiar bez modelu.
- **Skąd zamiar:** u nas zawsze od człowieka. Własne cele (E) nic nie dały. To osobne, trudne pytanie na później.
