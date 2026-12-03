"""Pętla treningu bajtowego LM: budżet kroków, rozgrzewka + kosinus po krokach, osobny mnożnik lr dla pnia
(wszystko poza tablicami n-gramów). Zwraca krzywą (krok, tokeny, FLOPs, czas, val bpb)."""
import math
import time

import torch
import torch.nn.functional as F

from src.data.corpus import Corpus, windows
from src.eval.lm_eval import val_bpb
from src.kernels.sparse_rows import LazyRowAdam
from src.learning.bop import BitFlip
from src.learning.muon import Muon
from src.models.lm import ByteLM, cost


def train_lm(model: ByteLM, corpus: Corpus, steps=2000, lr=2e-3, bs=64, eval_every=250, trunk_lr_mult=1.0, name="", log=print, opt_name="adamw", muon_lr=0.02,
             table_opt="dense", table_lr_mult=1.0, time_budget_s=None, flip_frac=1e-3, flip_gamma=0.1, prior_ramp=None, reader_ramp=None, bag=None):
    """table_opt="rows": tablice n-gramów aktualizuje LazyRowAdam (tylko użyte wiersze) zamiast gęstego AdamW.
    table_lr_mult: mnożnik lr samych tablic (domyślnie 1 = to samo lr co pozostałe parametry AdamW).
    time_budget_s: budżetem jest CZAS treningu (suma czasów kroków z synchronizacją, bez ewaluacji) — trening kończy się,
    gdy czas osiągnie budżet, a kosinusowy harmonogram lr zależy od ułamka zużytego czasu; `steps` jest wtedy ignorowane.
    bag=(s, r, tryb) — Iteracja 71, faza superpozycji przez pierwsze r budżetu: tryb "io" = wejściem pozycji jest średnia s kolejnych bajtów
    (okno ctx·s bajtów, ta sama długość ciągu w pniu), celem KAŻDY z s bajtów następnego worka (średnia entropii krzyżowej);
    tryb "o" = wejście zwykłe, celem s kolejnych bajtów. Potem zwykły trening; ocena zawsze zwykła."""
    dev, ctx = corpus.full.device, model.cfg.ctx
    ng_params = list(model.ng.parameters())
    trunk = [p for p in model.parameters() if all(p is not q for q in ng_params)]
    row_opt = None
    if table_opt == "rows" and ng_params:  # gęsty gradient tablic w ogóle nie powstaje
        for p in ng_params:
            p.requires_grad_(False)
        row_opt = LazyRowAdam([p.data for p in ng_params])
    ng_group = [{"params": ng_params, "mult": table_lr_mult}] if ng_params and row_opt is None else []
    groups = [{"params": trunk, "mult": trunk_lr_mult}, *ng_group]
    opts = [torch.optim.AdamW(groups, lr=lr, betas=(0.9, 0.95), weight_decay=0.0)]
    if opt_name == "muon":  # Muon dla macierzy wag w blokach; osadzenia, głowica, normy i tablice zostają przy AdamW
        hidden = [p for n, p in model.named_parameters() if n.startswith("blocks.") and p.ndim == 2]
        rest = [p for p in trunk if all(p is not h for h in hidden)]
        groups = [{"params": rest, "mult": trunk_lr_mult}, *ng_group]
        opts = [torch.optim.AdamW(groups, lr=lr, betas=(0.9, 0.95), weight_decay=0.0), Muon(hidden, lr=muon_lr)]
        for gp in opts[1].param_groups:
            gp["mult"], gp["base"] = trunk_lr_mult, muon_lr
    binopt = None
    if opt_name in ("bop", "bopc"):  # macierze bloków to bity bez wag ukrytych; reszta parametrów zostaje przy AdamW
        hidden = [p for n, p in model.named_parameters() if n.startswith("blocks.") and p.ndim == 2]
        rest = [p for p in trunk if all(p is not h for h in hidden)]
        opts = [torch.optim.AdamW([{"params": rest, "mult": trunk_lr_mult}, *ng_group], lr=lr, betas=(0.9, 0.95), weight_decay=0.0)]
        binopt = BitFlip(hidden, flip_gamma)
        model.bitflip = binopt
    assert bag is None or (row_opt is None and binopt is None and not model.cnt and not model.cfg.sorted_k), "faza superpozycji: tylko gęsty optymalizator, bez zliczeń i czytników"
    flops_tok = cost(model)["flops_train_tok"]
    t_train, step, curve = 0.0, 0, []
    while True:
        done = step >= steps if time_budget_s is None else t_train >= time_budget_s
        if step % eval_every == 0 or done:
            model.prior_scale = model.reader_scale = 1.0  # ocena zawsze z pełnym priorytetem i pełnym czytnikiem
            model.bag = 1
            bpb = val_bpb(model, corpus)
            tok = step * bs * ctx
            curve.append({"step": step, "tokens": tok, "train_flops": tok * flops_tok, "t_train_s": round(t_train, 1), "val_bpb": round(bpb, 4)})
            if model.mix is not None:  # średnia waga mieszania priorytetu zliczeń: jak szybko model „włącza” podpowiedź (Iteracja 63)
                curve[-1]["mix_bias"] = round((model.palpha if model.count_interp else model.mix.bias.mean()).item(), 4)
            log(f"{name} step {step} tok {tok/1e6:.1f}M t {t_train:.0f}s val_bpb {bpb:.4f}")
            if done:
                if row_opt is not None:
                    model.row_grads, model.table_bytes_per_step = None, row_opt.bytes_per_step()
                    for p in ng_params:
                        p.requires_grad_(True)
                return curve
        if callable(prior_ramp):  # dowolny harmonogram wagi priorytetu: krok → waga (kontrole Iteracji 59)
            model.prior_scale = prior_ramp(step)
        elif prior_ramp is not None and prior_ramp[1] <= 1:  # okno podane jako UŁAMKI budżetu (czasu albo kroków) — do biegów z budżetem czasu
            pr_ = step / steps if time_budget_s is None else min(t_train / time_budget_s, 1.0)
            model.prior_scale = min(1.0, max(0.0, (pr_ - prior_ramp[0]) / max(prior_ramp[1] - prior_ramp[0], 1e-9)))
        elif prior_ramp is not None:  # priorytet ze zliczeń włączany liniowo między krokami a i b
            model.prior_scale = min(1.0, max(0.0, (step - prior_ramp[0]) / max(prior_ramp[1] - prior_ramp[0], 1)))
        t0 = time.perf_counter()
        prog = step / steps if time_budget_s is None else min(t_train / time_budget_s, 1.0)
        if reader_ramp is not None:  # czytnik pamięci włączany liniowo między ułamkami a i b budżetu (kroków albo czasu)
            model.reader_scale = min(1.0, max(0.0, (prog - reader_ramp[0]) / max(reader_ramp[1] - reader_ramp[0], 1e-9)))
        cur = lr * min(1.0, (step + 1) / 100) * (0.1 + 0.45 * (1 + math.cos(math.pi * prog)))
        for o in opts:
            for gp in o.param_groups:
                gp["lr"] = cur / lr * gp["base"] * gp["mult"] if "base" in gp else cur * gp["mult"]
        sb = bag[0] if bag is not None and prog < bag[1] else 1
        if sb > 1:  # faza superpozycji: cele = s bajtów (następnego worka albo kolejnych), jedna głowica, średnia strat
            io = bag[2] == "io"
            L = (ctx + 1) * sb if io else ctx + sb - 1
            x, y, ng = windows(corpus, 0, torch.randint(corpus.train_lo, corpus.split - L - 1, (bs,), device=dev), L)
            model.bag = sb if io else 1
            n_in = ctx * sb if io else ctx
            tgt = x[:, sb:].reshape(bs, ctx, sb) if io else y.unfold(1, sb, 1)
            loss = -F.log_softmax(model(x[:, :n_in], [i[:, :n_in] for i in ng]), -1).gather(-1, tgt).mean()
            model.bag = 1
        else:
            x, y, ng = windows(corpus, 0, torch.randint(corpus.train_lo, corpus.split - ctx - 1, (bs,), device=dev), ctx)
            if row_opt is not None:
                model.row_grads = []
            loss = F.cross_entropy(model(x, ng, y if model.cnt else None).view(-1, 256), y.reshape(-1))
        if not torch.isfinite(loss):
            raise FloatingPointError(f"{name}: strata nieskończona w kroku {step}")
        for o in opts:
            o.zero_grad(set_to_none=True)
        loss.backward()
        if binopt is not None:
            def again():  # ten sam wsad, wagi z przerzuconymi kandydatami; gradienty parametrów FP zostają z pierwszego przejścia
                keep = [(p, p.grad.clone()) for o in opts for g_ in o.param_groups for p in g_["params"] if p.grad is not None]
                for p in binopt.params:
                    p.grad = None
                l2 = F.cross_entropy(model(x, ng).view(-1, 256), y.reshape(-1))
                l2.backward()
                for p, g_ in keep:
                    p.grad = g_
                return l2

            binopt.step(flip_frac * cur / lr, loss, again if opt_name == "bopc" else None)
        for o in opts:
            o.step()
        if row_opt is not None:
            row_opt.step([(i, r.grad) for i, r in model.row_grads], cur * table_lr_mult)
            model.row_grads = None  # ewaluacja i kolejne wywołania modelu bez zbierania wierszy
        if dev.type == "mps":
            torch.mps.synchronize()
        step += 1
        t_train += time.perf_counter() - t0
