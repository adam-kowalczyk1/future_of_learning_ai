"""Analityczny bilans energii — MODEL, nie pomiar; każdy wynik to [INFERRED].

Stałe: Jouppi et al. 2021 (TPUv4i), Table 2, kolumna 7 nm, przepisane w
research_notes/.../fizyka_energia_niskobitowe.md [REPORTED]. Pamięć = pJ na dostęp 64-bitowy (DRAM: tylko I/O).
Założenie o pamięci: wagi do ~1 MB żyją w SRAM na chipie, większe w DRAM i są czytane raz na krok generacji,
współdzielone przez `batch` sekwencji. To zgrubne i zależne od sprzętu (M1 ma kilkanaście MB cache L2).
"""
PJ = {"add_i8": 0.007, "add_i32": 0.030, "mul_i8": 0.070, "add_fp16": 0.160, "mul_fp16": 0.340, "add_fp32": 0.380, "mul_fp32": 1.310,
      "sram_1mb_64b": 14.0, "hbm2_64b": 350.0, "ddr_64b": 1300.0}
MAC_FP16 = PJ["mul_fp16"] + PJ["add_fp16"]
MAC_FP32 = PJ["mul_fp32"] + PJ["add_fp32"]


def mem_pj_per_byte(mbytes: float) -> float:
    return (PJ["sram_1mb_64b"] if mbytes <= 1.1 else PJ["ddr_64b"]) / 8


def lm_infer_uj_per_token(d, layers, ctx, mbytes, ternary=False, batch=1, optimistic=False) -> dict:
    """µJ na token: arytmetyka (wagi×aktywacje, aktywacje×aktywacje w uwadze, głowica FP16) + pobranie wag."""
    w_macs, a_macs, head = layers * 12 * d * d, layers * 2 * ctx * d, 256 * d
    if ternary:  # wagi {-1,0,1}: samo dodawanie; akumulator 32-bit (ostrożnie) albo INT8 (jak w pracach BitNet)
        add = PJ["add_i8"] if optimistic else PJ["add_i32"]
        arith = w_macs * add + a_macs * (PJ["mul_i8"] + add) + head * MAC_FP16
    else:
        arith = (w_macs + a_macs + head) * MAC_FP16
    mem = mbytes * 1e6 * mem_pj_per_byte(mbytes) / batch
    return {"arith": arith / 1e6, "mem": mem / 1e6, "total": (arith + mem) / 1e6}


def table_lookup_uj_per_token(n_tables, d, bits=16, in_dram=True) -> float:
    """µJ na token za odczyt po jednym wierszu z każdej tablicy n-gramów (d·bits bitów na wiersz)."""
    words = -(-d * bits // 64)
    return n_tables * words * (PJ["ddr_64b"] if in_dram else PJ["sram_1mb_64b"]) / 1e6


def lm_train_joules(train_flops: float) -> float:
    """Sama arytmetyka FP32 treningu: FLOPs/2 mnożeń z dodawaniem."""
    return train_flops / 2 * MAC_FP32 / 1e12
