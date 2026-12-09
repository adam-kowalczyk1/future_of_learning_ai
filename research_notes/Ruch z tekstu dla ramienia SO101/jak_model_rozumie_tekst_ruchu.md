# Jak modele „tekst → ruch” (ARDY i rodzina) uczą się znaczenia słów typu „pomachaj” / „idź do przodu” i jak są trenowane (stan: grudzień 2026)

Etykiety: [PEŁNY] = przeczytany pełny tekst źródła; [ABS] = tylko streszczenie (abstrakt); [SNIPPET] = tylko fragment z wyszukiwarki. [WNIOSEK] = mój wniosek, nie fakt ze źródła. „NIE ZNALAZŁEM” = szukałem, nie ma.

(Zapis roboczy — uzupełniany w trakcie.)

## 1. Przepis treningowy ARDY (liczby)

### Takeaway
ARDY uczy się z ~315 tys. par „klip mocap ↔ opis tekstowy” (Bones Rigplay, ~630 h treningu), w dwóch etapach: najpierw tokenizer ruchu (4 mln kroków, 1×A100 80 GB), potem odszumiacz dyfuzyjny (1 mln kroków, 4×A100 80 GB, batch 512). Tekst czyta gotowy, zamrożony koder LLM2Vec (na bazie Llama-3-8B-Instruct).

### Cited Findings
- Dane: zbiór Bones Rigplay ~700 h ruchu studyjnego z opisami, >150 uczestników, szkielet 27 stawów, klipy przycięte do max 10 s, 20 kl./s [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- Podział: klipy grupowane wg treści (np. „eating_apple_right”), całe grupy idą do jednej części ~90/10 → ~315 tys. klipów trening, ~35 tys. test; „test zawiera kategorie ruchu w całości niewidziane w treningu” [PEŁNY] — [ARDY, sek. 5.1](https://arxiv.org/html/2607.08741v1)
- Karta modelu: 630 h mocap w treningu, 70 h odłożone do testu z kategoriami spoza treningu; tekst „mniej niż miliard tokenów”; etykiety „hybrydowo: automatycznie/człowiek”; LLM tworzy parafrazy etykiet [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Koder tekstu: LLM2Vec, model osadzeń zbudowany na Llama-3-8B-Instruct [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1); karta: 192 mln parametrów = odszumiacz 157 mln + tokenizer 36 mln, „text encoder not included” [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Tokenizer ruchu: transformery 8 warstw, wymiar 512, łata (patch) 4 klatki; warianty: zwykły autoenkoder, VAE, FSQ (64 poziomy × 128 wymiarów); strata rekonstrukcji + kara za ślizganie stóp (waga 0,01); AdamAtan2, **4 mln kroków**, batch 128, **1× NVIDIA A100-SXM4-80GB** [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Odszumiacz: dwa transformery (tor miednicy, potem ciało), każdy 8 warstw, 8 głów, wymiar 1024, łącznie ~156 mln parametrów; DDPM; straty: hybrydowa (smooth L1), ciała po dekodowaniu, „celu” (trafianie w ograniczenia), zgodności kinematyki prostej; **batch 512, 4× A100-SXM4-80GB, 1 mln kroków**; 10 kroków dyfuzji domyślnie, działa też przy 4 [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Classifier-free guidance: w treningu losowo usuwany tekst i ograniczenia z prawdopodobieństwem 10% [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)
- Ograniczenia w treningu losowane z prawdziwego ruchu: punkty 2D miednicy, trajektorie 2D, pozy kluczowe całego ciała, bloki póz, punkty dłoni/stóp, kontakty stóp [PEŁNY] — [ARDY, sek. 3.5](https://arxiv.org/html/2607.08741v1)

## 2. Czy ARDY widzi otoczenie?

### Takeaway
Nie. Wejścia to tylko: tekst, ograniczenia kinematyczne (punkty, ścieżki, pozy) i historia ruchu (do 8 s). Karta modelu wprost: „model nie jest świadomy obiektów w scenie wokół postaci”.

### Cited Findings
- Wejścia: „Text, Other: Pose Constraints, History Poses”; historia max 8 s; wyjście: sekwencja póz max 8 s [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- „The model is not aware of objects in the scene around a character.” [PEŁNY] — [karta HF](https://huggingface.co/nvidia/ARDY-Core-RP-20FPS-Horizon40)
- Demo: ścieżki z kliknięć myszy (interpolacja liniowa między punktami + wygładzenie) lub prędkość z klawiatury; ograniczenia rysowane na czerwono w scenie 3D [PEŁNY] — [ARDY, sek. 4](https://arxiv.org/html/2607.08741v1)
- „Purely kinematic model” — brak fizyki, możliwe ślizganie stóp i drgania [PEŁNY] — [ARDY, sek. 7](https://arxiv.org/html/2607.08741v1)

## 3. Liczby z oceny ARDY (rozumienie tekstu)
- Rigplay, test z niewidzianymi kategoriami, Top-3 R-precision liczona na ~5 tys. próbek: prawdziwe dane 76,56%, ARDY 65,47%, FID 0,027 [PEŁNY] — [ARDY, Tab. 2](https://arxiv.org/html/2607.08741v1)
- HumanML3D (offline + punkty stawów): dane 0,739 / 0,732; ARDY 0,729; MaskControl 0,760 (wyżej niż prawdziwe dane — objaw „nasycenia”) [PEŁNY] — [ARDY, Tab. 4](https://arxiv.org/html/2607.08741v1)
- HumanML3D autoregresyjnie: ARDY 0,690 (cel w oknie) / 0,684 (cel poza oknem) vs DiP 0,609 / 0,599; dane 0,711 [PEŁNY] — [ARDY, Tab. 5](https://arxiv.org/html/2607.08741v1)
