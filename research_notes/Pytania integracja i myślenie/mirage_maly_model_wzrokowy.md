# Mirage (Cactus Compute) — mały model wzrokowy z filmu użytkownika (2026-12-06 16:13 UTC)

Źródło od użytkownika: film „This 22 MB AI Can See Everything! (Mirage)”, kanał Better Stack (https://www.youtube.com/watch?v=XkRKOwDfSZE; tytuł i kanał z oEmbed YouTube; transkrypcji nie udało się pobrać — puste napisy).

## Co sprawdzone u źródła
- **Karta modelu** (https://huggingface.co/Cactus-Compute/mirage, README) [PEŁNY]: „A vision model for image understanding and structured extraction”; licencja Apache-2.0; języki m.in. pl; zadania w tagach: opis obrazu, wykrywanie obiektów (także zero-shot), segmentacja, klasyfikacja, pytania o obraz i dokument; działa przez własny silnik `cactus-compute` (pliki `mirage.cact`, `mirage.safetensors`), ostatnia zmiana 2026-11-06.
- **config.json** (https://huggingface.co/Cactus-Compute/mirage/raw/main/config.json) [PEŁNY]:
  - wejście: `canvas`: 512 (obraz 512 px), `stride`: 8 (gęste cechy co 8 px → siatka 64×64), `dense_dim`: 128;
  - koder obrazu: `stem`: [32, 64, 128, 256, 512] (kanały — wygląda na splotowy „pień”, nie krojenie na łatki), `body_layers`: 16 z `hconv_kernel`: 65 i `mix_kernel`: 3, potem `attn_layers`: 12 (4 głowy, 1 głowa kluczy), `registers`: 4;
  - głowice: `detections`: 64, `regions`: 32, `reads`: 8 (`reader_dim` 384, `reader_blocks` 4), `heat_alpha`: 0,54;
  - dekoder tekstu: `dec_layers`: 8, `dim`: 512, słownik `text`: 8192, `max_tokens`: 1536;
  - kwantyzacja: `cact_bits`: 2 (osadzenia 4 bity); `training_step`: 1 100 000.
- Nazwy pól nie mają opisu; ich znaczenie (np. „hconv” = długi splot, „heat” = mapa cieplna położeń) to [INFERRED].

## Tylko z fragmentów wyszukiwarki [SNIPPET]
- 51,3 mln parametrów przy 2 bitach, plik ok. 22 MB (inne źródło: 21,6 MB).
- Jedno przejście daje: opis sceny, wykrycia obiektów, OCR, maski, relacje przestrzenne i „decyzje” w formie strukturalnej.
- 74 ms na NPU Samsung Galaxy S26, 107 ms na CPU — liczby firmy; agregator: „We have not measured it”.
- Jedyna liczba jakości: VQAv2 31,3 — ale mierzy mały model tekstowy czytający wyjście Mirage, nie sam Mirage.

## NIE ZNALAZŁEM
- Dokładności położeń (ramek, masek, relacji przestrzennych) w liczbach; testów na obrazach z robotów; użycia w pętli sterowania; danych treningowych i nauczyciela (destylacja?). Strona firmy (cactuscompute.com), alphasignal.ai, mixpeek.com i betterstack.com są zablokowane w sieci tej sesji; kodu na GitHubie nie czytałem (poza zakresem repozytoriów sesji).

## Co to znaczy dla projektu [INFERRED]
- Odpowiada na niechęć do „obrazu jako tokenów”: Mirage zaczyna od splotów i długich splotów, a uwagę dokłada dopiero później; wyjście przestrzenne (ramki, maski, mapy) idzie wprost z głowic, nie przez tekst.
- 74 ms (ok. 13 Hz) to rytm **wolnej drogi** z E6 (wybór, który obiekt i gdzie mniej więcej), nie szybkiej pętli przy napędzie. Pasuje do wzoru DexGraspVLA: wolny model daje ramkę/maskę celu, szybka pętla co krok liczy błąd cel − chwytak.
- Test zgodny z zasadami (tylko symulacja, za zgodą użytkownika): czy Mirage znajduje chwytak i cel na renderach SO-ARM100 z MuJoCo i jak bardzo jego ramki przesuwają się po przestawieniu kamery (E7) — liczone jako błąd położenia w pikselach i czas na klatkę na komputerze użytkownika.
