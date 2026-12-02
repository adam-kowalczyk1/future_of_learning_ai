"""Audyt energii treningu i wnioskowania potwierdzonych przepisów — MODEL ANALITYCZNY, nie pomiar ([INFERRED]).
Dokłada do arytmetyki to, co pomijały wcześniejsze wpisy: ruch pamięci optymalizatora (gęsty AdamW przepisuje całe
tablice n-gramów w każdym kroku) i odczyt wierszy tablic. Wynik: logs/energy_audit.json + tabela na stdout.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.learning.muon import ns_flops
from src.models.lm import ByteLM, LMConfig, cost
from src.profile.energy import MAC_FP16, PJ, lm_train_uj_per_token, table_lookup_uj_per_token

ROWS, TOK = 65536, 8192
# (nazwa, d, warstwy, tablice, muon, kroki do jakości baseline'u po 2000 krokach [źródło], val bpb po 2000 krokach)
ARMS = [("baseline fp96 4 warstwy", 96, 4, 0, False, 2000, 2.1225), ("4 warstwy + tablice + Muon", 96, 4, 4, True, 400, 1.8186),
        ("1 warstwa d=96 + tablice + Muon", 96, 1, 4, True, None, 1.8580), ("1 warstwa d=32 + tablice + Muon", 32, 1, 4, True, None, 1.9498),
        ("0 warstw d=96 + tablice", 96, 0, 4, False, None, 2.0804)]
out = {"stale_pJ": PJ, "tokeny_na_krok": TOK, "ramiona": []}
for name, d, L, nt, muon, steps_eq, bpb in ARMS:
    c = cost(ByteLM(LMConfig(d, L, 4, 128, "fp", 0, nt, ROWS if nt else 0)))
    trunk = c["n_mat"] + c["n_other"] - nt * (ROWS + 1) * d  # wszystko poza tablicami (gęsty AdamW/Muon)
    ns = L * (2 * ns_flops((4 * d, d)) + ns_flops((3 * d, d)) + ns_flops((d, d))) if muon else 0
    r = {"nazwa": name, "val_bpb_2000": bpb, "flops_train_tok": c["flops_train_tok"], "flops_fwd_tok": c["flops_fwd_tok"]}
    for mem_name, mem in (("ddr", PJ["ddr_64b"]), ("hbm2", PJ["hbm2_64b"])):
        dense = lm_train_uj_per_token(c["flops_train_tok"], trunk + nt * (ROWS + 1) * d, 0, TOK, ns, mem)
        sparse = lm_train_uj_per_token(c["flops_train_tok"], trunk, nt * d, TOK, ns, mem)  # górne ograniczenie: każdy token dotyka własnych wierszy
        r[f"trening_uJ_tok_geste_{mem_name}"], r[f"trening_uJ_tok_rzadkie_{mem_name}"] = dense, sparse
    words = lambda bits: -(-d * bits // 64)
    arith_inf = (L * 12 * d * d + L * 2 * 128 * d + 256 * d) * MAC_FP16 / 1e6
    r["wnioskowanie_uJ_tok"] = {"arytmetyka": arith_inf, "odczyt_tablic_4bit": table_lookup_uj_per_token(nt, d, 4) if nt else 0.0}
    r["kroki_do_jakosci_baseline"] = steps_eq
    out["ramiona"].append(r)
base = out["ramiona"][0]
print(f"{'ramię':34s} {'FLOPs/tok':>10s} | trening µJ/token (DDR): {'arytm.':>7s} {'pamięć gęsto':>13s} {'razem gęsto':>12s} {'razem rzadko':>13s} | × baseline gęsto / rzadko")
for r in out["ramiona"]:
    g, s, b = r["trening_uJ_tok_geste_ddr"], r["trening_uJ_tok_rzadkie_ddr"], base["trening_uJ_tok_geste_ddr"]["total"]
    r["stosunek_do_baseline_ddr"] = {"geste": g["total"] / b, "rzadkie": s["total"] / b}
    gh, sh, bh = r["trening_uJ_tok_geste_hbm2"], r["trening_uJ_tok_rzadkie_hbm2"], base["trening_uJ_tok_geste_hbm2"]["total"]
    r["stosunek_do_baseline_hbm2"] = {"geste": gh["total"] / bh, "rzadkie": sh["total"] / bh}
    print(f"{r['nazwa']:34s} {r['flops_train_tok']:10.3g} | {'':24s}{g['arith']:7.3f} {g['mem']:13.3f} {g['total']:12.3f} {s['total']:13.3f} | {g['total']/b:6.2f} / {s['total']/b:5.2f}   (HBM2: {gh['total']/bh:5.2f} / {sh['total']/bh:5.2f})")
c4 = out["ramiona"][1]
for mem_name in ("ddr", "hbm2"):
    eb = base[f"trening_uJ_tok_geste_{mem_name}"]["total"] * 2000 * TOK / 1e6
    out[f"energia_do_jakosci_baseline_J_{mem_name}"] = {"baseline_2000_krokow": eb, "polaczenie_400_krokow_geste": c4[f"trening_uJ_tok_geste_{mem_name}"]["total"] * 400 * TOK / 1e6,
                                                         "polaczenie_400_krokow_rzadkie": c4[f"trening_uJ_tok_rzadkie_{mem_name}"]["total"] * 400 * TOK / 1e6}
    print(mem_name, "energia do jakości baseline'u [J]:", {k: round(v, 2) for k, v in out[f"energia_do_jakosci_baseline_J_{mem_name}"].items()})
print("wnioskowanie µJ/token (arytmetyka FP16, odczyt 4 wierszy tablic 4-bit z DRAM):", [(r["nazwa"], round(r["wnioskowanie_uJ_tok"]["arytmetyka"], 4), round(r["wnioskowanie_uJ_tok"]["odczyt_tablic_4bit"], 4)) for r in out["ramiona"]])
json.dump(out, open("logs/energy_audit.json", "w"), indent=1, ensure_ascii=False)
