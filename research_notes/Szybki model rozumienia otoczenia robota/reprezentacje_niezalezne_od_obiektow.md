# Reprezentacje pośrednie niezależne od obiektów dla szybkiej pętli SO-101 (stan na 2026-12-09)

Status: W TOKU (zapis przyrostowy). Tylko literatura; nic nie uruchamiano.

Kontekst: rozszerza `research_notes/Pytania integracja i myślenie/wizja_bez_tokenow.md` (tam: tokeny vs keypointy/chmury/serwo, ATM, DP3, Burns, Hansen, DexGraspVLA, sloty). Tu NIE powtarzam tamtych liczb, tylko dopisuję: (1) badania porównujące reprezentacje pośrednie (Sax, Chen, Zhou), (2) polityki na śladach/przepływie/keypointach/afordancjach z liczbami, (3) chwyt bez kamery głębi, (4) opóźnienia modeli percepcji na laptopie/Macu/GPU, (5) odporność na ruch kamery i światło.

## Zebrane abstrakty (partia 1, [ABS], export.arxiv.org)
- Sax i in. 2018, arXiv 1812.11971 — mid-level perception (odległość, krawędzie itd.) vs od zera w RL nawigacji: lepsze uogólnienie i próbkowanie, ALE „requires careful selection"; zestaw „max-coverage".
- Chen, Sax i in. 2020, arXiv 2011.06698 — manipulacja + nawigacja; mid-level > domain randomization przy większych przesunięciach domeny.
- Zhou, Krähenbühl, Koltun 2019, arXiv 1905.12887 — „computer vision does matter": reprezentacje pośrednie → szybszy trening, wyższy wynik, lepsze uogólnienie (jazda, symulacja).
- General Flow 2401.11439 — 81% zero-shot, 18 zadań, 6 scen (3D flow z RGBD wideo ludzi).
- MT-π 2501.06994 — 86,5% na 4 zadaniach real, +40% nad IL bez danych ludzi.
- Point Policy 2502.20391 — tylko wideo ludzi; +75% abs.; +74% dla nowych egzemplarzy.
- P3-PO 2412.06784 — punkty wskazane raz przez człowieka; +43% abs., +58% nowe egzemplarze, +80% bałagan.
- Robo-ABC 2401.07487 — 85,7% chwytów międzykategoriowych; +31,6% trafności afordancji.
- HRP 2407.18911 — afordancje z wideo ludzi jako pretrening: ≥15% na 5 zadaniach, 3000+ prób, 3 widoki kamery.
- FabricFlowNet 2111.05623 — przepływ optyczny jako wejście i akcja dla tkaniny; uogólnia z kwadratu na T-shirt.
