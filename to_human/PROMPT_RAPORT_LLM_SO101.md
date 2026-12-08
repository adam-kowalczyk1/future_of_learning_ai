<!--
JAK UŻYĆ: wklej wszystko poniżej linii agentowi, który prowadził test LLM-ów sterujących SO-101.
Gdy wypchnie raport, napisz w tej sesji „sprawdź raport LLM”.
-->

Potrzebuję raportu z testu, w którym modele językowe (Fable 5.2 i Opus 5.5) sterowały ramieniem SO-101 z trzema kamerami. Raport przeczyta druga sesja, która na jego podstawie zrobi przegląd literatury i porówna modele. **Nic nowego nie uruchamiaj i nie wysyłaj żadnych komend do ramienia ani do portów szeregowych/USB.** Opisz tylko to, co już się wydarzyło. Liczby bierz z logów, nie z pamięci. Jeśli czegoś nie mierzyłeś, napisz „nie mierzone”. Wrażenia oznacz jako wrażenia.

Zapisz raport w pliku `to_human/RAPORT_LLM_SO101.md` w repozytorium `future_of_learning_ai`, na nowej gałęzi `raport-llm-so101` utworzonej z `origin/main-h49min`. Jeśli test był w innym katalogu lub repozytorium, skopiuj tam raport i małą próbkę danych. Commit „Raport: LLM sterujące SO-101”, push na `raport-llm-so101`. Usuń z logów klucze API, tokeny i dane osobowe. Nie dodawaj dużych plików: filmy pomiń, wystarczy kilka klatek PNG z porażek i sukcesów (razem do ok. 10 MB) w `to_human/llm_so101/`.

**1. Układ testu**
- Ramię: model, serwa, limity kątów/prędkości/momentu, czy był lider, czy LeRobot, częstotliwość sterowania.
- Kamery: gdzie stały (bok / góra / nadgarstek), rozdzielczość, kl./s; w jakiej rozdzielczości i jak często obrazy trafiały do modelu, czy z nakładkami (siatka, osie, znaczniki).
- Interfejs akcji: co dokładnie zwracał model (kąty stawów bezwzględne czy przyrosty, pozycja chwytaka xyz przez odwrotną kinematykę, gotowe funkcje typu `move_to` / `grip`, kod?). Załącz definicje narzędzi i pełny prompt systemowy (bez sekretów).
- Pętla: jedno wywołanie na krok czy plan na kilka kroków; kiedy model widział nowy obraz; co liczyło się bez modelu (kalibracja, detektor, odwrotna kinematyka, regulator).

**2. Modele**
Dokładne identyfikatory modeli, ustawienia (myślenie/wysiłek, temperatura, limit tokenów), wersja API, data testu.

**3. Zadania i wyniki** — tabela: zadanie × model →
- liczba prób, sukcesy (kryterium sukcesu),
- czas na epizod, liczba wywołań modelu, opóźnienie jednego wywołania (mediana, maks.),
- tokeny i koszt na epizod,
- dokładność, np. błąd położenia chwytaka w cm, jeśli mierzona.

**4. Co nie zadziałało** — każdą porażkę przypisz do jednej kategorii (lub kilku), z liczbą przypadków i przykładem (klatka + fragment odpowiedzi modelu):
- widzenie: zły obiekt, złe położenie, mylenie lewo/prawo, głębia;
- przeliczenie obrazu na ruch: zły kierunek, skala, układ współrzędnych;
- wykonanie: przestrzelenie, kolizja, chwyt;
- czas: model za wolny względem ruchu;
- plan i rozumowanie;
- format odpowiedzi i narzędzia;
- inne.

**5. Co zadziałało i co pomogło** — zmiany, które poprawiły wynik (np. nakładki, mniej kamer, inny interfejs akcji, podpowiedzi w prompcie), z liczbami przed i po, jeśli są.

**6. Twoja ocena** — w jakiej skali te modele potrafią dziś sterować SO-101 (jakie zadania, jaka precyzja, jak szybko) i co według Ciebie jest głównym wąskim gardłem. Oddziel ocenę od pomiarów.

**7. Spis danych** — ścieżki do logów, nagrań i skryptów, ze zdaniem, co w każdym jest.

Na koniec odpisz mi 5–8 zdaniami po polsku, prosto: co wyszło, co nie wyszło i gdzie jest raport.
