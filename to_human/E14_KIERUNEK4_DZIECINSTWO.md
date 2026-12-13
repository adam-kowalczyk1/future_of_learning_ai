# Kierunek 4 „dzieciństwo inteligencji” — krytyczna analiza (bez implementacji)

**Pytanie:** czy swobodne poznawanie świata przed pojawieniem się celu daje zdolności, które później przyspieszają rozwiązywanie nieznanych problemów? Porównanie przy równym łącznym budżecie doświadczeń i obliczeń.

## Co już wiadomo (literatura)
- To jest **znany obszar** pod nazwami *reward-free / unsupervised RL pretraining* i *intrinsic motivation*. Przegląd: [Xie i in. 2022, *Pretraining in Deep RL: A Survey*](https://lacuna.tiptreesystems.com/work/pretraining-in-deep-reinforcement-learning-a-survey/version/art_ab032f6d91ac441fa6e2b5e819a078b8). Typowe metody to Plan2Explore (ciekawość z modelu świata), ICM/RND (nagroda za błąd przewidywania), Learning from Play i IMGEP (cele stawiane samemu sobie).
- Najbliższe świeże prace:
  - [*Unsupervised Learning of Efficient Exploration: Pre-training Adaptive Policies via Self-Imposed Goals*, ICLR 2026](https://lacuna.tiptreesystems.com/work/unsupervised-learning-of-efficient-exploration-pre-training/version/art_27d3579b82364cf3b043b304406d5661) — w zasadzie Twój pomysł z celami stawianymi sobie samemu;
  - [*Unsupervised-to-Online RL*, 2024](https://lacuna.tiptreesystems.com/work/unsupervised-to-online-reinforcement-learning/version/art_94d055bac9794ba783e01ef310c01dd2).
- **Typowy wynik:** przyspieszenie bywa wyraźne, gdy rozkład swobodnej eksploracji pasuje do późniejszych zadań. Gdy nie pasuje, jest małe albo żadne. Rzadko mierzy się to na **jakościowo nowych rodzinach reguł** przy uczciwie wliczonym koszcie fazy swobodnej. Tu widzę możliwy nasz wkład. [INFERRED z 1 przeszukania; mogłem coś przeoczyć.]

## Uwagi krytyczne wobec naszego układu
1. **„Dzieciństwo” już częściowo mamy.** Ramię B to swobodna eksploracja (losowe ruchy) bez nagrody zadaniowej, z nauką przewidywania konsekwencji, czyli lampy. Faza swobodna bez nowego modułu oznacza więc po prostu **B, a potem A**. Prawdziwe dzieciństwo wymaga **ciekawości**, czyli wyboru ruchów wg własnej niepewności albo postępu w przewidywaniu. Ciekawość zamroziłeś wcześniej („dodatki do ciekawości”), więc to Twoja decyzja.
2. **W Pracowni eksploracja i zadanie to prawie ta sama czynność.** Pytanie jest jednocześnie poznawaniem i częścią gry. Dzieciństwo ma więcej sensu w świecie, gdzie działania pozwalają poznać mechanikę bez celu, a cel przychodzi później, np. Lampa przyczyn albo ramię w MuJoCo. W Pracowni efekt może być mały z samej budowy gry.
3. **Uczciwy budżet:** faza swobodna zużywa część z tych samych 240 tys. interakcji i 8000 kroków. Porównanie musi wliczać ją do budżetu, inaczej dziecko po prostu dostaje więcej doświadczenia.
4. **Nasze dotychczasowe wyniki studzą oczekiwania:**
   - B uczy się przewidywać lampę, a mimo to gra słabo: model świata bez polityki nie wystarcza.
   - Sieci nie korzystają nawet z pojedynczej odpowiedzi czy wyniku próby (testy 107q, 107r), a kontrola C korzysta z wyniku próby.
   - Jeśli brakuje mechanizmu wykorzystania odpowiedzi, dzieciństwo może dać lepszy model świata, ale nie lepsze eksperymentowanie.
5. **Co mierzyć, żeby nie pomylić „uczy się szybciej” z „wie więcej na starcie”:**
   - krzywą uczenia po wprowadzeniu celu, czyli wynik po każdej rundzie;
   - wynik na T1–T4 wobec gracza ignorującego lampę;
   - testy kontrfaktyczne (czy korzysta z odpowiedzi);
   - zmianę strategii pytań.

## Najprostsza wersja, gdybyś chciał (bez nowych modułów)
- **Trzy ramiona przy tym samym łącznym budżecie:**
  - **dziecko:** 50% budżetu swobodnie, czyli losowe eksperymenty i przewidywanie lampy bez nagrody, potem 50% jak P1a;
  - **od początku zadaniowo:** 100% jak P1a;
  - **losowo:** 100% jak B.
- **Pomiar:** wynik po każdej rundzie fazy z celem (szybkość) i na koniec na T1–T4.
- **Wariant z ciekawością** (wybór ruchów wg własnej niepewności) dopiero po Twojej decyzji, bo to rozmraża ciekawość.

**Moje zdanie:** pomysł jest dobry, ale w Pracowni wyjdzie najpewniej słaby efekt, z powodu punktów 2 i 4. Najpierw zobaczmy kierunek 3. Jeśli tańsze pytania nie nauczą sieci korzystać z odpowiedzi, to dzieciństwo w tej samej architekturze raczej też nie pomoże, a lepiej przemyśleć budowę sieci albo świat z bogatszymi działaniami.
