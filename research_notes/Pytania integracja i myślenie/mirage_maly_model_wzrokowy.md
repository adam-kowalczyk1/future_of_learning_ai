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

## Rozbiór wag (2026-12-06 16:18 UTC)
Metoda: z pliku `mirage.safetensors` pobrano tylko nagłówek (55 280 bajtów, zapytanie o zakres bajtów); nagłówek zawiera nazwy i kształty 583 tensorów oraz konfigurację. Wag nie pobierano, kodu silnika nie czytano. Nazwy i kształty = [PEŁNY]; co robi każdy blok = [WNIOSEK] z nazw i kształtów, do potwierdzenia w kodzie.

Łącznie 54 078 804 parametrów (w tym 51,3 mln z opisów prawdopodobnie bez części pomocniczych — niesprawdzone).

| Blok | Parametry | Kształty (sprawdzone) | Co robi [WNIOSEK] |
|---|---|---|---|
| stem | 0,18 mln | splot 3×3 RGB→32, potem 4 × (splot 3×3 po kanale + 1×1): 32→64→128→256→512 | piramida splotowa; przy obrazie 512 px najpewniej poziomy co 2, 4, 8, 16, 32 px → ostatni 16×16 pól po 512 liczb |
| body × 16 | 1,9 mln | `hconv`: gate/value/out [512, 65]; `mix`: sploty 3×3 po kanale; GRN | mieszanie bez uwagi: bramkowany długi splot 1D (65) po spłaszczonej siatce + lokalny splot 3×3 2D |
| top × 12 | 5,7 mln | `hconv` + uwaga: q 512→128 (4 głowy × 32), k 512→32 (1 głowa), v 512→64; `registers` [4, 512] | dopiero tu globalna uwaga (wiele głów zapytań, jedna kluczy) + 4 „rejestry” |
| level_gates/level_norm × 12 | 0,01 mln | [12, 512] | pamięć z wyjść wszystkich 12 warstw „top”, ważona bramkami |
| dense (głowica gęsta) | 0,27 mln | wejścia z poziomów 64/128/256/512 kanałów; `protos` [128, 32], `coef` [128, 32], `out` [128, 10] | mapa co 8 px: mapa cieplna środków + ramki (jak CenterNet), 32 maski-prototypy + współczynniki (jak YOLACT); 64 wykrycia |
| reader | 2,0 mln | osobna mała sieć splotowa 3→32→64→128→384, `out` 307 | czytanie tekstu (OCR) z wyciętych fragmentów szerokości 320 px; 307 znaków |
| slot_proj / slot_pool / name_head | 0,6 mln | [192, 512], [512, 512], [512, 512] | cechy wykrytych obiektów → „sloty” podawane dekoderowi; nazwy obiektów w przestrzeni słów |
| stack (dekoder tekstu) × 8 | 16,7 mln | uwaga do siebie: q 8 głów × 48, k/v 2 głowy; krótkie sploty „taps” 3 na q, k, v; uwaga krzyżowa do obrazu; `hadamard_mlp` z czynnikami 16×16 i 32×32; `mhc_*` z 4 pasami | dekoder tekstu (opis, JSON); oszczędna warstwa MLP z iloczynu Kroneckera; 4 równoległe strumienie resztkowe (przypomina „mHC” DeepSeek) |
| engrams × 2 | 19,9 mln | tablice [4, 18432, 128], `orders` [2, 3], `hashes` 2, w warstwach 3 i 7 | pamięć-tablica n-gramów tekstu wybierana haszowaniem (przypomina „Engram” DeepSeek): dużo parametrów, prawie zero obliczeń |
| embedding | 4,2 mln | [8299, 512] = 8192 słowa + 107 dodatkowych | słownik tekstu + 107 tokenów specjalnych (może współrzędne — niesprawdzone) |
| mtp | 2,6 mln | jeden blok dekodera + combine [1024, 512] | przewidywanie kolejnego tokenu naprzód (szybsze generowanie) |

Wnioski [WNIOSEK]:
- Część „widząca” (stem + body + top) to ok. 7,8 mln parametrów, ok. 14% modelu. Reszta to tekst i pamięć-tablice (ok. 37% to same engramy).
- Obraz nie jest krojony na łatki: piramida splotowa → siatka ok. 16×16 wektorów; przez 16 warstw mieszana długimi splotami, uwaga dopiero w 12 ostatnich.
- Położenia obiektów wychodzą z głowicy gęstej (co 8 px), nie z tekstu — to jest użyteczna część dla robota.
- Mała i szybka, bo: małe sploty zamiast uwagi na początku, jedna głowa kluczy, oszczędne MLP, tablice zamiast obliczeń, wagi 2-bitowe.
