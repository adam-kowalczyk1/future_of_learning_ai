# Ruch dopasowany do otoczenia: postacie i roboty, które omijają, przeskakują, siadają (stan na 2026-12-09)

Etykiety: [PEŁNY] = przeczytany pełny tekst (HTML arXiv / strona projektu), [ABS] = tylko streszczenie (arXiv API), [SNIPPET] = tylko fragment z wyszukiwarki. [WNIOSEK] = moje wnioskowanie. „NIE ZNALAZŁEM” = szukałem, nie ma.
Pliki robocze w toku — uzupełniane przyrostowo.

## 0. ARDY — czy ma jakiekolwiek wejście sceny?

### Takeaway
Nie. ARDY (arXiv 2607.08741) przyjmuje tylko tekst, historię ruchu i ograniczenia przestrzenne (tor/punkty miednicy, pozy kluczowe, pozycje końcówek, kontakty stóp). Nie ma chmury punktów, mapy wysokości ani przeszkód.

### Cited Findings
- Wejścia modelu: tekst (koder LLM2Vec na Llama-3-8B-Instruct), historia ruchu (do 8 s w demo), cele przestrzenne z maską binarną: klatki kluczowe i tor miednicy 2D, pozy całego ciała, rzadkie pozycje/obroty końcówek, klatki kontaktu stóp; brak wejścia sceny (chmura punktów, mapa wysokości, przeszkody, obiekty) [PEŁNY] — [arXiv 2607.08741 HTML](https://arxiv.org/html/2607.08741v1)
- „Scena” pojawia się tylko jako układ współrzędnych („constraints defined within the global scene space”) i jako etykieta kontaktu stopy z podłogą, którą model sam generuje (to cecha ruchu, nie wejście terenu) [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1)
- Ograniczenia wg autorów: „ARDY is a purely kinematic model and lacks awareness of physical dynamics”; ślizganie stóp i drgania; przyszły kierunek: zintegrować fizykę [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1)
- Praca nie opisuje własnego wdrożenia na Unitree G1 ani regulatora śledzącego; w bibliografii cytuje BeyondMimic, SONIC i ResMimic (regulatory śledzące) oraz prace o interakcji ze sceną (LINGO = Jiang i in. 2024b; Zhao i in. 2023) tylko jako prace pokrewne [PEŁNY] — [arXiv 2607.08741](https://arxiv.org/html/2607.08741v1). Wariant G1 istnieje jako karta modelu (szkielet G1, 34 stawy, 25 kl./s) — [HF ARDY-G1](https://huggingface.co/nvidia/ARDY-G1-RP-25FPS-Horizon52) (wg notatki ardy_nvidia.md).

