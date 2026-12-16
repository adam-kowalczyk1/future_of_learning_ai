
## Iteracja 122 — E21: czy robot sam wykryje, że w jego opisie świata brakuje zmiennej, i doda użyteczną? (tylko symulacja, Mac, 0 USD; PROJEKT I PREREJESTRACJA; zapisane 2026-12-16 ZEGAR, zegar systemowy; **uczenie wymaga osobnej zgody użytkownika**)

**Skąd:** polecenie użytkownika (2026-12-16). Plan: `plans/E21.json`, opis: `to_human/E21_PROJEKT.md`, reguła: `src/analysis/nowa_os.py`. Dotąd wykonano tylko pomiary w symulatorze bez uczenia reprezentacji.
**Nowość (bramka):** CZĘŚCIOWO ZNANE. Samo pytanie jest znane: HiP-MDP (Doshi-Velez i Konidaris 2013, arXiv 1308.3513) dobiera liczbę ukrytych parametrów dynamiki z danych (Indian Buffet Process), ale wie, kiedy świat się zmienił, i zakłada sumę wpływów. Do zbadania zostaje wersja bez zapowiedzi zmian, z kontrolą fałszywych zmiennych przy złym modelu i anomaliach oraz z osobnym sprawdzianem w działaniu.

**Świat.** Cztery właściwości zmieniają się niezależnie: nachylenie 0–12°, tarcie 0,26–0,60, masa ×0,5–3 (log), droga napędu 0,85–1,0. Odcinek = 40 pchnięć; na granicy każda właściwość zmienia się z prawdopodobieństwem 1/2. Robot nie dostaje granic, wartości ani liczby właściwości.
**Dzieciństwo:** 4000 pchnięć (główne), 1000 (drugorzędne). Powód wyboru 4000: 1000 pchnięć to tylko 25 odcinków, czyli 25 próbek czterowymiarowego świata.

**Reguła (minimalna).**
1. *Alarm:* r'_t = r_t − b̂(x_t), g_t = Σ_φ⁻¹φ(x_t) ⊗ r'_t, Ω = sym E[g_s g_tᵀ | 2 ≤ |s−t| ≤ 12]. Alarm, gdy λ_max(Ω) przekracza 95. centyl rozkładu przy losowych znakach r'. Sens: błędy bliskich w czasie pchnięć mają wspólną przyczynę.
2. *Nowa oś:* K → K+1, start c_t od pierwszego kierunku Ω, dalej EM jak w ODKRYTY.
3. *Decyzja:* D_b = błąd(K) − błąd(K+1) na przyszłych pchnięciach odłożonego odcinka b, gdy oba modele znają tylko jego przeszłość (10 pchnięć). Oś zostaje, gdy średnie D_b > 0 (α = 0,05, jednostronnie) i zysk ≥ 2%. Pierwsze „nie” kończy dodawanie, więc prawdopodobieństwo zbędnej osi ≤ α, o ile odcinki są niezależne.
4. *Usuwanie:* co rundę to samo porównanie w drugą stronę: oś, której wyzerowanie nie zwiększa błędu o ≥ 2%, znika.

**Kolejność i bramki.**
- **E21-0 (bramka, bez nowego mechanizmu; 12 ziaren 480–491):** WZORZEC (cztery prawdziwe parametry) wobec K1. Dalej tylko, gdy błąd WZORCA jest niższy o ≥ 10% z dolną granicą 95% > 0 **oraz** któreś z K2–K4 jest lepsze od K1 o ≥ 5%. Inaczej STOP i werdykt: „w tym świecie jedna zmienna wystarcza”.
- **E21-1 (główny; 24 ziarna 480–503):** wszystkie ramiona.

**Ramiona:** K0 (też w wersji poszerzonej do liczby wag K4), **K1** (= ODKRYTY), K2, K3, K4, K6, **DYN**, K6-PRZYCINANIE (start od 6 osi i usuwanie; odpowiednik znanych metod), REG (liniowy model czynnikowy, klasyka), DYN-POMIESZANE (tyle osi co DYN, przestawiony czas odcinków; kontrola pojemności), WZORZEC. Równa liczba pchnięć i prezentacji przykładu; tempo uczenia strojone osobno na ziarnach pilotowych 130–131, optimum wewnątrz siatki.
**Światy kontrolne dla reguły (nowa oś jest tu błędem):** brak zmian; szum kamery ×3; 3% odczytów odstających; jednorazowa anomalia (jeden odcinek); za mała sieć (8 neuronów) w stałym świecie. **Światy z jedną zmianą** (samo nachylenie, samo tarcie) i dwiema.

**Testy (przedziały 98,3%, jednostka = ziarno).**
- **T1, przewidywanie:** błąd na przyszłych pchnięciach w 12 nowych kombinacjach po 10 pchnięciach: DYN niższy od K1 o ≥ 5%, dolna granica > 0.
- **T2, wybór liczby:** DYN nie gorszy od najlepszego stałego K (K0–K6) o więcej niż 3%.
- **T3, powściągliwość:** udział biegów w światach kontrolnych z choć jedną zbędną osią ≤ 10%.
- **T4, działanie (osobny werdykt):** sukces pierwszej próby w zadaniach E19 w nowych kombinacjach: DYN − K1 ≥ +0,05, dolna granica > 0.
**POTWIERDZONE (reprezentacja):** T1, T2 i T3. **POTWIERDZONE (działanie):** T4. Werdykty nie łączą się: oś poprawiająca tylko przewidywanie to wynik o przewidywaniu.
**Falsyfikacja (ODRZUCONE), wystarczy jedno:** (a) górna granica zysku DYN nad K1 < 5%; (b) fałszywe osie > 20%; (c) K6 nie jest gorszy od DYN o więcej niż 3% ani w nowych kombinacjach, ani w światach kontrolnych: wtedy samodzielny wybór liczby zmiennych jest zbędny; (d) DYN-POMIESZANE daje co najmniej połowę zysku DYN: wtedy zysk to pojemność sieci. **NIEROZSTRZYGNIĘTE:** reszta.
**Czego NIE wolno wnioskować:** liczba osi równa 4 nie jest celem. Oś nie musi odpowiadać nazwanej właściwości; rozdzielenie czynników z samych obserwacji nie jest gwarantowane (Locatello i in. 2019). Związek osi z prawdziwymi parametrami podaję tylko opisowo.
**Przewidywania:** bramka przejdzie 0,6; w E21-1 (po bramce) T1 0,5, T2 0,6, T3 0,7, T4 0,15; całość reprezentacji 0,2; (c) zajdzie 0,35. DYN wybierze 2–3 osie: 0,6.
