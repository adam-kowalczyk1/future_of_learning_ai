"""CLI: trening i ocena bajtowego LM na zamrożonym ewaluatorze. Wynik: logs/<name>.json.
Przykład: .venv/bin/python scripts/lm.py --name fp96_s0 --seed 0
          .venv/bin/python scripts/lm.py --name ng16_s0 --ngram_orders 2,3,4,6 --ng_ptq_bits 4,2
"""
import argparse
import json
import math
import signal
import sys
import time
from dataclasses import asdict
from pathlib import Path

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.corpus import VAL_CTX, VAL_WINDOWS, load_corpus, windows
from src.data.counts import build_counts, topk_counts, topk_mbytes
from src.eval.lm_eval import val_bpb
from src.eval.lm_novel import novel_mask, val_bpb_by_novelty
from src.learning.quant import quant_rows, table_mbytes
from src.learning.train_lm import train_lm
from src.models.lm import ByteLM, LMConfig, cost
from src.profile.profiler import Profile

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--d", type=int, default=96)
ap.add_argument("--layers", type=int, default=4)
ap.add_argument("--heads", type=int, default=4)
ap.add_argument("--ctx", type=int, default=128)
ap.add_argument("--bs", type=int, default=64)
ap.add_argument("--steps", type=int, default=2000)
ap.add_argument("--eval_every", type=int, default=250)
ap.add_argument("--timeout_s", type=int, default=900, help="twardy limit czasu ściennego; przekroczenie zabija proces")
ap.add_argument("--lr", type=float, default=2e-3)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--wq", choices=["fp", "ternary", "bin", "binste"], default="fp")
ap.add_argument("--prior_ramp", default="", help="a,b: waga priorytetu ze zliczeń rośnie liniowo od 0 do 1 między krokami a i b (Iteracja 59)")
ap.add_argument("--reader_ramp", default="", help="a,b: wkład czytników pamięci rośnie liniowo od 0 do 1 między ułamkami a i b budżetu treningu (Iteracja 60)")
ap.add_argument("--count_interp", type=float, default=0.0, help="> 0: priorytet zliczeń z wygładzaniem interpolowanym (tyle pseudoobserwacji z rzędu niższego) i jednym uczonym skalarem zamiast wag mieszania (Iteracja 66)")
ap.add_argument("--probe_steps", type=int, default=0, help="> 0 (z --load): sonda liniowa — zamroź cały model, wyucz nową głowicę przez tyle kroków BEZ priorytetu, podaj val bpb sondy i zakończ (Iteracja 68)")
ap.add_argument("--mix_fixed", type=float, default=0.0, help="> 0: STAŁA łączna waga priorytetu zliczeń (rozłożona równo na rzędy), bez uczenia wag mieszania (Iteracja 67)")
ap.add_argument("--prior_floor", type=float, default=0.0, help="> 0: log-prawdopodobieństwo pojedynczego rzędu w priorytecie nie niższe niż −wartość (Iteracja 66)")
ap.add_argument("--mix_zero", type=int, default=0, help="1 = wagi mieszania priorytetu zliczeń startują od zera (podpowiedź wyłączona na starcie, model sam ją włącza; Iteracja 63)")
ap.add_argument("--prior_drop", type=float, default=0.0, help="kontrola: w każdym kroku priorytet wyłączony z tym prawdopodobieństwem (bez kolejności)")
ap.add_argument("--prior_onoff", default="", help="kontrola odwrotnej kolejności a,b,c: priorytet włączony do kroku a, wyłączony do b, włączany liniowo do c")
ap.add_argument("--flip_frac", type=float, default=1e-3, help="opt bop/bopc: ułamek bitów przerzucanych na krok (na szczycie harmonogramu)")
ap.add_argument("--flip_gamma", type=float, default=0.1, help="opt bop/bopc: współczynnik średniej kroczącej gradientu")
ap.add_argument("--aq", type=int, default=0)
ap.add_argument("--ngram_orders", default="", help="np. 2,3,4,6")
ap.add_argument("--ngram_rows_log2", type=int, default=16)
ap.add_argument("--ngram_shift", type=int, default=0, help="kontrola negatywna: przesunięcie indeksów n-gramów")
ap.add_argument("--ng_ptq_bits", default="", help="np. 8,4,2,1: ocena z tablicami skwantyzowanymi po treningu")
ap.add_argument("--tables", choices=["learned", "counts", "both"], default="learned", help="co robić z rzędami --ngram_orders: tablice uczone, tablice zliczeń (późna fuzja) albo jedno i drugie")
ap.add_argument("--count_topk", default="", help="np. 8,4: ocena z tablicami zliczeń obciętymi do k największych zliczeń w wierszu")
ap.add_argument("--corpus", default="data/corpus.bin")
ap.add_argument("--eval_also", default="", help="drugi korpus: val bpb przed i po treningu (test zapominania)")
ap.add_argument("--load", default="")
ap.add_argument("--save", default="")
ap.add_argument("--trunk_lr_mult", type=float, default=1.0)
ap.add_argument("--reset_tables", type=int, default=0, help="1 = po wczytaniu wag wyzeruj tablice n-gramów (świeża strona pamięci dla nowej domeny)")
ap.add_argument("--novel", type=int, default=1, help="1 = podaj też val bpb na oknach bez dosłownych powtórzeń z treningu")
ap.add_argument("--opt", choices=["adamw", "muon", "bop", "bopc"], default="adamw", help="bop = przerzucanie bitów bez wag ukrytych (wymaga --wq bin); bopc = z poprawką krzywizną")
ap.add_argument("--muon_lr", type=float, default=0.02)
ap.add_argument("--table_opt", choices=["dense", "rows"], default="dense", help="rows = tablice n-gramów aktualizuje optymalizator wierszowy (tylko użyte wiersze)")
ap.add_argument("--table_lr_mult", type=float, default=1.0, help="mnożnik lr samych tablic n-gramów")
ap.add_argument("--time_budget_s", type=float, default=0.0, help="> 0: trening kończy się po tylu sekundach czasu treningu (harmonogram lr od ułamka czasu); --steps ignorowane")
ap.add_argument("--sorted_k", type=int, default=0, help="> 0: czytnik posortowanych kontekstów, tylu sąsiadów na stronę (Iteracja 54)")
ap.add_argument("--sorted2", choices=["none", "kmeans", "hand", "random"], default="none", help="drugi magazyn strumieniowy posortowany po klasach bajtów (Iteracja 57)")
ap.add_argument("--sorted2_k", type=int, default=24, help="liczba klas dla kmeans / random")
ap.add_argument("--sorted_out", type=int, default=0, help="1 = czytnik pamięci głosuje w logitach zamiast na wejściu (Iteracja 70)")
ap.add_argument("--sorted_c", type=int, default=0, help="> 0: czytnik sfaktoryzowany o tylu kanałach (szybszy krok)")
ap.add_argument("--sorted_m", type=int, default=21, help="maksymalna liczona długość dopasowania")
ap.add_argument("--sorted_mode", choices=["static", "stream"], default="static", help="stream = magazyn ze wszystkich kontekstów, sąsiedzi tylko z przeszłości zapytania (arena strumieniowa, Iteracja 55)")
ap.add_argument("--train_from", type=float, default=0.0, help="okna treningowe losowane od tego ułamka części treningowej (tryb stream: żeby magazyn przeszłości nie był pusty)")
ap.add_argument("--sorted_shift", type=int, default=0, help="kontrola negatywna: sąsiedzi pobierani dla pozycji przesuniętej o tyle bajtów")
ap.add_argument("--sorted_excl", type=int, default=100000, help="trening: pomijaj sąsiadów bliżej niż tyle bajtów od zapytania")
ap.add_argument("--bag", default="", help="s,r,tryb: faza superpozycji przez pierwsze r budżetu, worki po s bajtów; tryb io (wejście i cel) albo o (tylko cel) (Iteracja 71)")
ap.add_argument("--blimp", default="", help="katalog z parami minimalnymi BLiMP (parquet): po treningu trafność gramatyczna (src/eval/blimp_eval.py; Iteracja 72)")
ap.add_argument("--blimp_per_set", type=int, default=0, help="> 0: tylko tyle pierwszych par z każdego zestawu")
ap.add_argument("--word_tables", default="", help="np. w1,c1,c2,c3: dodatkowe tablice kluczowane słowami (wN) i klasami dystrybucyjnymi słów (cN) (src/data/words.py; Iteracja 73)")
ap.add_argument("--word_k", type=int, default=128, help="liczba klas słów")
ap.add_argument("--word_kind", choices=["kmeans", "random"], default="kmeans", help="random = kontrola: losowe przypisanie słów do klas")
ap.add_argument("--charge_prep", type=int, default=0, help="1 = budżet czasu treningu pomniejszony o czas przygotowania kluczy słów")
ap.add_argument("--cls_blimp", default="", help="katalog BLiMP: ocena modelu uczonego na ciągu KLAS słów — log p(klasy) z modelu + log p(słowo | klasa) ze zliczeń (Iteracja 75)")
ap.add_argument("--cls_meta", default="data/babylm10m/cls254_meta.npz", help="słownik i klasy z scripts/build_class_corpus.py")
ap.add_argument("--device", default="mps")
a = ap.parse_args()
signal.alarm(a.timeout_s)
torch.manual_seed(a.seed)
orders = tuple(int(k) for k in a.ngram_orders.split(",") if k)

with Profile() as prof:
    C = load_corpus(a.corpus, orders, a.ngram_rows_log2, a.ngram_shift, a.device)
    C2 = load_corpus(a.eval_also, orders, a.ngram_rows_log2, a.ngram_shift, a.device) if a.eval_also else None
    n_learned, n_counts = (len(orders) if a.tables != "counts" else 0), (len(orders) if a.tables != "learned" else 0)
    sort_s = 0.0
    if a.sorted_k:  # magazyn posortowanych kontekstów: jedno sortowanie korpusu, zero uczonych tablic
        import time as _t

        from src.data.sorted_ctx import SortedAll, SortedCtx

        _t0 = _t.perf_counter()
        for c_ in (C, C2):
            if c_ is not None and a.sorted_mode == "stream":
                c_.sorted, c_.sorted_k, c_.sorted_m, c_.sorted_limit, c_.sorted_shift = SortedAll(c_.full.cpu().numpy(), a.device), a.sorted_k, a.sorted_m, 0, a.sorted_shift
            elif c_ is not None:
                c_.sorted, c_.sorted_k, c_.sorted_m, c_.sorted_excl, c_.sorted_shift = SortedCtx(c_.full.cpu().numpy(), c_.split, a.device), a.sorted_k, a.sorted_m, a.sorted_excl, a.sorted_shift
        if a.sorted2 != "none":
            from src.data.classes import byte_classes

            d_ = C.full.cpu().numpy()
            cmap = byte_classes(d_, C.split, a.sorted2, a.sorted2_k, a.seed)
            C.sorted2 = SortedAll(cmap[d_], a.device)
            print(f"klasy bajtów ({a.sorted2}): {len(set(cmap.tolist()))} klas", flush=True)
        sort_s = round(_t.perf_counter() - _t0, 2)
        print(f"sortowanie kontekstów: {sort_s} s", flush=True)
    wspecs, word_prep_s, wk = [w for w in a.word_tables.split(",") if w], 0.0, None
    if wspecs:  # słownik i klasy z części treningowej; klucze dla całego korpusu (i potem dla zdań BLiMP) tą samą funkcją
        import time as _t

        from src.data.words import WordKeys

        _t0 = _t.perf_counter()
        d_ = C.full.cpu().numpy()
        wk = WordKeys(d_[: C.split], a.word_k, a.word_kind, a.seed)
        word_prep_s = round(_t.perf_counter() - _t0, 2)
        print(f"klucze słów {wspecs} ({a.word_kind}, k = {a.word_k}): słownik {len(wk.uh)}, przygotowanie {word_prep_s} s", flush=True)
        if a.charge_prep and a.time_budget_s:
            a.time_budget_s = max(a.time_budget_s - word_prep_s, 1.0)
    cfg = LMConfig(a.d, a.layers, a.heads, a.ctx, a.wq, a.aq, n_learned + len(wspecs), C.rows if (orders or wspecs) else 0, n_counts, a.sorted_k, a.sorted_m, sorted_c=a.sorted_c, sorted2_c=a.sorted_c if a.sorted2 != "none" else 0, sorted_out=bool(a.sorted_out))
    C.train_lo = int(a.train_from * C.split)
    m = ByteLM(cfg).to(a.device)
    if wspecs:  # klucze słów liczone z bajtów okna po stronie modelu (zamrożone ewaluatory bez zmian)
        assert not a.sorted_k and not a.bag, "klucze słów: bez czytników pamięci i bez fazy worków"
        m.wordkeys = lambda x: [torch.from_numpy(k_).to(x.device) for k_ in wk.window_keys(x.cpu().numpy().astype("uint8"), wspecs, a.ngram_rows_log2)]
    if a.mix_zero and m.mix is not None:
        torch.nn.init.zeros_(m.mix.bias)
    if a.prior_floor:
        m.prior_floor = a.prior_floor
    if a.mix_fixed and m.mix is not None:
        m.mix.weight.data.zero_()
        m.mix.bias.data.fill_(a.mix_fixed / n_counts)
        for p_ in m.mix.parameters():
            p_.requires_grad_(False)
    if a.count_interp and m.mix is not None:
        m.count_interp, m.count_mu = True, a.count_interp
        m.palpha = torch.nn.Parameter(torch.ones((), device=a.device))
    count_build_s = 0.0
    if n_counts:
        t0 = time.perf_counter()
        m.cnt = build_counts(C)
        count_build_s = round(time.perf_counter() - t0, 1)
        print(f"{a.name} tablice zliczeń: {n_counts} rzędy, {count_build_s} s (jeden przebieg po części treningowej)", flush=True)
    if a.load:
        m.load_state_dict(torch.load(a.load, map_location=a.device))
        if a.reset_tables:
            for e in m.ng:
                torch.nn.init.zeros_(e.weight)
    if a.probe_steps:  # ile informacji o następnym bajcie jest liniowo dostępne w stanach zamrożonego pnia
        for p_ in m.parameters():
            p_.requires_grad_(False)
        own = round(val_bpb(m, C), 4)  # model taki, jak został wytrenowany (z priorytetem, jeśli go ma)
        m.head = torch.nn.Linear(a.d, 256, bias=False).to(a.device)
        m.prior_scale, opt_ = 0.0, torch.optim.AdamW(m.head.parameters(), lr=a.lr, weight_decay=0.0)
        for _ in range(a.probe_steps):
            x_, y_, ng_ = windows(C, 0, torch.randint(0, C.split - a.ctx - 1, (a.bs,), device=a.device), a.ctx)
            loss_ = F.cross_entropy(m(x_, ng_).view(-1, 256), y_.reshape(-1))
            opt_.zero_grad()
            loss_.backward()
            opt_.step()
        probe = round(val_bpb(m, C), 4)
        print("SONDA", json.dumps({"name": a.name, "own_val_bpb": own, "probe_bpb": probe, "probe_steps": a.probe_steps}), flush=True)
        json.dump({"name": a.name, "own_val_bpb": own, "probe_bpb": probe, "cfg": vars(a)}, open(f"logs/{a.name}.json", "w"))
        sys.exit(0)
    trunk0 = {n: p.detach().clone() for n, p in m.named_parameters() if not n.startswith("ng.")} if a.trunk_lr_mult == 0 else None
    also = {"start": round(val_bpb(m, C2), 4)} if C2 else {}
    prior_sched = tuple(float(v) if "." in v else int(v) for v in a.prior_ramp.split(",")) if a.prior_ramp else None  # ułamki (0.3,0.5) albo kroki (600,1000)
    if a.prior_drop:
        _g = torch.Generator().manual_seed(1000 + a.seed)
        prior_sched = lambda step: float(torch.rand((), generator=_g) >= a.prior_drop)
    if a.prior_onoff:
        _a, _b, _c = (int(v) for v in a.prior_onoff.split(","))
        prior_sched = lambda step: 1.0 if step < _a else min(1.0, max(0.0, (step - _b) / max(_c - _b, 1)))
    curve = train_lm(m, C, a.steps, a.lr, a.bs, a.eval_every, a.trunk_lr_mult, a.name, lambda s: print(s, flush=True), a.opt, a.muon_lr, a.table_opt, a.table_lr_mult, a.time_budget_s or None, a.flip_frac, a.flip_gamma, prior_sched, tuple(float(v) for v in a.reader_ramp.split(",")) if a.reader_ramp else None, (int(a.bag.split(",")[0]), float(a.bag.split(",")[1]), a.bag.split(",")[2]) if a.bag else None)
    c, ptq = cost(m), {}
    trunk_unchanged = all(torch.equal(p, trunk0[n]) for n, p in m.named_parameters() if n in trunk0) if trunk0 else None
    if n_learned and a.ng_ptq_bits:
        W0 = [e.weight.data.clone() for e in m.ng]
        base_mb = (c["bits"] - 16 * n_learned * (C.rows + 1) * a.d) / 8e6
        for b in (int(x) for x in a.ng_ptq_bits.split(",")):
            for e, w in zip(m.ng, W0):
                e.weight.data.copy_(quant_rows(w, b))
            ptq[b] = {"val_bpb": round(val_bpb(m, C), 4), "mbytes": round(base_mb + table_mbytes(n_learned, C.rows, a.d, b), 3)}
            print(f"{a.name} PTQ tablic {b} bit: val_bpb {ptq[b]['val_bpb']} pamięć {ptq[b]['mbytes']} MB", flush=True)
        for e, w in zip(m.ng, W0):
            e.weight.data.copy_(w)
    topk = {}
    if n_counts and a.count_topk:
        full_cnt = m.cnt
        for k in (int(x) for x in a.count_topk.split(",")):
            m.cnt = [topk_counts(t, k) for t in full_cnt]
            topk[k] = {"val_bpb": round(val_bpb(m, C), 4), "count_mbytes": round(topk_mbytes(n_counts, C.rows, k), 3)}
            print(f"{a.name} zliczenia top-{k}: val_bpb {topk[k]['val_bpb']} pamięć zliczeń {topk[k]['count_mbytes']} MB", flush=True)
        m.cnt = full_cnt
    if C2:
        also["end"] = round(val_bpb(m, C2), 4)
        print(f"{a.name} drugi korpus ({a.eval_also}): val_bpb przed {also['start']} po {also['end']}", flush=True)
    if a.save:
        torch.save(m.state_dict(), a.save)
    by_novelty = val_bpb_by_novelty(m, C, novel_mask(C)) if a.novel else {}
    if by_novelty:
        print(f"{a.name} okna nowe ({by_novelty['n_novel']}): val_bpb {by_novelty['novel']} | wszystkie {by_novelty['all']}", flush=True)

    # diagnostyka poza zamrożonym ewaluatorem: val bpb wg pozycji w oknie i strata na próbce okien treningowych
    def pos_bpb(bsz=400):
        tot = torch.zeros(VAL_CTX, device=a.device)
        for i in range(0, VAL_WINDOWS, bsz):
            x_, y_, ng_ = windows(C, C.split, C.val_pos[i : i + bsz], VAL_CTX)
            tot += F.cross_entropy(m(x_, ng_).view(-1, 256), y_.reshape(-1), reduction="none").view(-1, VAL_CTX).sum(0)
            if a.device == "mps":  # bez tego pamięć podręczna MPS rosła do 27 GiB i spowalniała kolejne biegi (Iteracja 57, przebieg unieważniony)
                torch.mps.empty_cache()
        tot = (tot / VAL_WINDOWS / math.log(2)).cpu()
        return {"all": round(tot.mean().item(), 4), "0-15": round(tot[:16].mean().item(), 4), "16-63": round(tot[16:64].mean().item(), 4), "64-127": round(tot[64:].mean().item(), 4)}

    with torch.no_grad():
        m.eval()
        by_pos, by_pos_static, by_pos_exact, train_bpb = pos_bpb(), None, None, None
        if a.sorted_k and a.sorted_mode == "stream":  # ten sam model, magazyn zamrożony na końcu części treningowej
            C.sorted_limit = C.split
            by_pos_static = pos_bpb()
            C.sorted_limit, C.sorted_cand = 0, 512  # audyt: szerokie okno kandydatów — cechy zależne tylko od przeszłości
            by_pos_exact = pos_bpb(40 if C.sorted2 is not None else 100)  # dwa magazyny: mniejszy wsad, żeby zmieścić się w limicie pamięci
            C.sorted_cand = 0
        if not n_counts:
            tp = torch.randint(C.train_lo, C.split - VAL_CTX - 1, (1600,), generator=torch.Generator().manual_seed(4321)).to(a.device)
            tl = 0.0
            for i in range(0, 1600, 400):
                x_, y_, ng_ = windows(C, 0, tp[i : i + 400], VAL_CTX)
                tl += F.cross_entropy(m(x_, ng_).view(-1, 256), y_.reshape(-1), reduction="sum").item()
            train_bpb = round(tl / (1600 * VAL_CTX) / math.log(2), 4)
        m.train()
    print(f"{a.name} val bpb wg pozycji w oknie {by_pos} | magazyn zamrożony {by_pos_static} | tylko przeszłość (512 kandydatów) {by_pos_exact} | próbka treningowa {train_bpb}", flush=True)

trunk_only = None
if n_counts:  # diagnostyka: ile umie sam pień, gdy priorytet ze zliczeń zostanie wyłączony przy ocenie
    m.prior_scale = 0.0
    trunk_only = round(val_bpb(m, C), 4)
    m.prior_scale = 1.0
    print(f"{a.name} sam pień (bez priorytetu): val_bpb {trunk_only}", flush=True)
bf = getattr(m, "bitflip", None)
flip = None
if bf is not None:
    nbits = sum(p.numel() for p in bf.params)
    flip = {"flips_per_step_frac": round(bf.flips / max(curve[-1]["step"], 1) / nbits, 6), "n_bits": nbits, "pred": bf.log}
blimp = None
if a.blimp:  # trafność gramatyczna na parach minimalnych (tylko modele bez pamięci zewnętrznych)
    from src.eval.blimp_eval import blimp_accuracy, load_blimp
    _t = time.perf_counter()
    blimp = blimp_accuracy(m, load_blimp(a.blimp, a.blimp_per_set), orders if n_learned else (), a.ngram_rows_log2, a.device)
    blimp["eval_s"] = round(time.perf_counter() - _t, 1)
    print(f"{a.name} BLiMP makro {blimp['blimp_macro']} mikro {blimp['blimp_micro']} dziedziny {blimp['by_field']} ({blimp['eval_s']} s)", flush=True)
cls_blimp = None
if a.cls_blimp:  # zdanie → klasy jego tokenów (po jednym bajcie); reguła pary ta sama co w src/eval/blimp_eval.py
    import numpy as np

    from src.data.words import tokenize
    from src.eval.blimp_eval import load_blimp, sentence_logprob

    meta = np.load(a.cls_meta)
    uh, vcls, lpw, eos = meta["uh"], meta["cls"], meta["logpwc"], int(meta["eos"])
    assert eos == 10, "prefiks ewaluatora (bajt 10) musi być klasą znaku nowej linii"
    prs = load_blimp(a.cls_blimp, a.blimp_per_set)
    rows, lex = [], []
    for s_ in [p_[2] for p_ in prs] + [p_[3] for p_ in prs]:
        h_ = tokenize(np.frombuffer(s_, dtype=np.uint8))[1]
        i_ = np.searchsorted(uh, h_).clip(max=len(uh) - 1)
        vid = np.where(uh[i_] == h_, i_ + 1, 0)
        rows.append(bytes(vcls[vid].astype(np.uint8)) + bytes([eos]))
        lex.append(float(lpw[vid].sum()))
    lp_, cut_ = sentence_logprob(m, rows, orders if n_learned else (), a.ngram_rows_log2, a.device)

    def _acc(v, part=None):
        ok = (v[: len(prs)] > v[len(prs) :]).double()
        by = {}
        for j_, (p_, o_) in enumerate(zip(prs, ok.tolist())):
            if part is None or j_ % 2 == part:
                by.setdefault(p_[0], []).append(o_)
        return {u_: sum(x_) / len(x_) for u_, x_ in by.items()}

    tot_ = lp_ + torch.tensor(lex, dtype=torch.float64)
    mac = lambda d_: round(sum(d_.values()) / len(d_), 4)
    full_ = _acc(tot_)
    cls_blimp = {"macro": mac(full_), "macro_dev": mac(_acc(tot_, 0)), "macro_test": mac(_acc(tot_, 1)), "macro_classes_only": mac(_acc(lp_)), "truncated": cut_, "n_pairs": len(prs), "by_uid": {u_: round(x_, 4) for u_, x_ in sorted(full_.items())}}
    print(f"{a.name} BLiMP (model na klasach) makro {cls_blimp['macro']} | część do wyboru {cls_blimp['macro_dev']} | testowa {cls_blimp['macro_test']} | same klasy {cls_blimp['macro_classes_only']}", flush=True)
out = {"name": a.name, "blimp": blimp, "cls_blimp": cls_blimp, "word_prep_s": word_prep_s, "trunk_only_bpb": trunk_only, "bitflip": flip, "by_pos": by_pos, "by_pos_static": by_pos_static, "by_pos_exact": by_pos_exact, "train_bpb_sample": train_bpb, "cfg": vars(a), "model": asdict(cfg), **c, "ptq": ptq, "count_topk": topk, "count_build_s": count_build_s, "sort_s": sort_s, "table_bytes_per_step": getattr(m, "table_bytes_per_step", n_learned * (C.rows + 1) * a.d * 28), "also": also, "by_novelty": by_novelty, "trunk_unchanged": trunk_unchanged, "steps": curve[-1]["step"], "tokens": curve[-1]["tokens"],
       "final_val_bpb": curve[-1]["val_bpb"], "curve": curve, "profile": prof.report()}
json.dump(out, open(f"logs/{a.name}.json", "w"))
print("WYNIK", json.dumps({k: out[k] for k in ("name", "mbytes", "steps", "tokens", "final_val_bpb", "profile")} | ({"blimp_macro": blimp["blimp_macro"]} if blimp else {}) | ({"cls_blimp_macro": cls_blimp["macro"]} if cls_blimp else {})), flush=True)
