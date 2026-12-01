"""Analityczny bilans energii (NIE pomiar). Stałe: Jouppi et al. 2021 (TPUv4i), Table 2, kolumna 7 nm,
przepisane w research_notes/.../fizyka_energia_niskobitowe.md [REPORTED]. Pamięć = pJ na dostęp 64-bitowy.
Model: wnioskowanie autoregresyjne z batchem B (wagi czytane raz na krok, współdzielone przez B sekwencji).
Uruchamiać z katalogu projektu: python3 experiments/energy_model.py
"""
PJ = {"add_i8": 0.007, "add_i32": 0.030, "mul_i8": 0.070, "add_fp16": 0.160, "mul_fp16": 0.340, "add_fp32": 0.380, "mul_fp32": 1.310,
      "sram_1mb_64b": 14.0, "hbm2_64b": 350.0, "ddr_64b": 1300.0}
L, CTX = 4, 128


def mem_pj_per_byte(mbytes):  # wagi do ~1 MB w SRAM na chipie, większe w DRAM (tylko I/O)
    return (PJ["sram_1mb_64b"] if mbytes <= 1.1 else PJ["ddr_64b"]) / 8


def transformer(d, ternary, mbytes, batch=1):
    w_macs, a_macs, head = L * 12 * d * d, L * 2 * CTX * d, 256 * d  # wagi×aktywacje, aktywacje×aktywacje (QK, AV), głowica FP16
    fp_mac = PJ["mul_fp16"] + PJ["add_fp16"]
    if ternary:  # wagi {-1,0,1}: samo dodawanie; akumulator 32-bit (wariant ostrożny), uwaga INT8
        arith = w_macs * PJ["add_i32"] + a_macs * (PJ["mul_i8"] + PJ["add_i32"]) + head * fp_mac
        arith_opt = w_macs * PJ["add_i8"] + a_macs * (PJ["mul_i8"] + PJ["add_i8"]) + head * fp_mac  # jak w pracach BitNet
    else:
        arith = arith_opt = (w_macs + a_macs + head) * fp_mac
    mem = mbytes * 1e6 * mem_pj_per_byte(mbytes) / batch
    return arith / 1e6, arith_opt / 1e6, mem / 1e6  # µJ na token


def ngram(orders, mbytes):
    look = 8 * orders  # odczytów (n0, n1) na bajt
    acc = PJ["sram_1mb_64b"] if mbytes <= 1.1 else PJ["ddr_64b"]
    arith = look * (2 * PJ["add_fp32"] + 2 * PJ["mul_fp32"])  # (n1 + a*p) / (n0 + n1 + a): 2 add, 1 mul, 1 dzielenie ~ mul
    return arith / 1e6, look * acc / 1e6  # µJ na bajt


if __name__ == "__main__":
    print("WNIOSKOWANIE, µJ na token (7 nm, model analityczny)")
    print(f"{'model':28s} {'arytm.':>9s} {'arytm.opt':>9s} {'pamięć B=1':>11s} {'razem B=1':>10s} {'razem B=64':>11s}")
    for name, d, t, mb in [("fp96 FP16 (1,009 MB)", 96, False, 1.009), ("tern240 W1.58 A8 (1,016 MB)", 240, True, 1.016), ("fp240 FP16 (5,841 MB)", 240, False, 5.841)]:
        ar, ao, m1 = transformer(d, t, mb)
        m64 = transformer(d, t, mb, 64)[2]
        print(f"{name:28s} {ar:9.4f} {ao:9.4f} {m1:11.3f} {ar+m1:10.3f} {ar+m64:11.4f}")
    for mb in (1.049, 8.389, 67.109, 536.871):
        ar, m = ngram(8, mb)
        print(f"{'ngram 8 rzędów (%.1f MB)' % mb:28s} {ar:9.5f} {ar:9.5f} {m:11.4f} {ar+m:10.4f} {ar+m:11.4f}")
    print("\nTRENING, J (sama arytmetyka FP32 dla Transformera; odczyt+zapis licznika dla n-gramów)")
    mac32 = PJ["mul_fp32"] + PJ["add_fp32"]
    for name, d, tok in [("fp96, 16,4 M tokenów", 96, 16.384e6), ("fp240 / tern240 (QAT), 16,4 M tokenów", 240, 16.384e6), ("fp96, 89 M tokenów", 96, 89.05e6)]:
        macs = tok * 3 * (L * (12 * d * d + 2 * CTX * d) + 256 * d)
        print(f"{name:40s} {macs:.2e} MAC  ->  {macs*mac32/1e12:8.1f} J")
    inc = 8 * 8 * 22.86e6
    for mb in (1.049, 536.871):
        acc = PJ["sram_1mb_64b"] if mb <= 1.1 else PJ["ddr_64b"]
        print(f"{'ngram (%.1f MB), 22,9 M bajtów' % mb:40s} {inc:.2e} inkr. ->  {inc*(2*acc+PJ['add_i32'])/1e12:8.3f} J")
