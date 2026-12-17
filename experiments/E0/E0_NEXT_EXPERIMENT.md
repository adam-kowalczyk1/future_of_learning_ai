# E1: kiedy ufać pamięci? (protokół, NIEURUCHOMIONY)

**Pytanie:** czy model nauczy się sam decydować, kiedy stary pomiar jest jeszcze ważny, a kiedy warto zapłacić za nowy?

W E0 pamięć była zawsze prawdziwa, a model ufał jej bezwarunkowo. Tu doświadczenie może się zestarzeć.

## Zadanie
- Ten sam suwak. Tłumienie losowane z ciągłego zakresu 1–4, żeby nie wystarczał jeden próg.
- Życie to 20 zadań. Między zadaniami świat zmienia się z prawdopodobieństwem p, którego model nie zna. Zmiana nie jest zapowiadana.
- Cel losowy w zasięgu. Siła ciągła od 0,1 do 1,0.
- Przed każdym zadaniem model wybiera: **działaj z pamięci** albo **zmierz od nowa** (koszt c).
- Wynik zadania też jest obserwacją: duża pomyłka to znak, że świat się zmienił.

## Co odróżni mądre zaufanie od reguły
- p jest stałe w życiu, ale różne między życiami (0; 0,05; 0,2; 0,5).
- Koszt c jest podany i zmienny (0; 0,1; 0,3; 1,0 wartości trafienia).
- Dobra polityka mierzy częściej, gdy świat zmienia się często, a pomiar jest tani, i przestaje mierzyć w stabilnym świecie.

## Porównania
Zawsze mierz. Nigdy nie mierz po pierwszym razie. Mierz co k zadań (najlepsze k). Mierz po dużej pomyłce (najlepszy próg). Filtr Bayesa znający model świata jako górna granica. Model uczony. Model uczony z przemieszaną historią.

## Interwencje
1. Podmieniony stary zapis: im starszy i mniej pewny, tym słabszy powinien być wpływ.
2. Sztuczna pomyłka w poprzednim zadaniu: model powinien częściej mierzyć.
3. Zmieniony koszt przy tej samej historii: model powinien mierzyć rzadziej, gdy jest drożej.

## Wartość i ryzyko
Jeśli model nie pobije najlepszego „mierz po dużej pomyłce”, to znów mamy klasyczną automatykę. To jest najbardziej prawdopodobny sposób porażki (HIPOTEZA).

Kryteria: [E1_PREREGISTRATION.md](E1_PREREGISTRATION.md).
