"""Zakres treningowy i pasmo poza zakresem dla fizyki ramienia (src/sim/arm_dr.py)."""
from src.sim.arm_dr import sample_arms


def test_training_range_and_out_of_range_band_do_not_overlap():
    inside, outside = sample_arms(40, 1), sample_arms(40, 2, ood=True)
    for a in inside:
        p = a.p
        assert 0.8 <= p.m1 / 0.25 <= 1.2 and 0.8 <= p.m2 / 0.20 <= 1.2 and 0.7 <= p.bv / 0.2 <= 1.3 and 0.7 <= p.tc / 0.03 <= 1.3 and p.delay in (4, 5, 6)
    for a in outside:
        p = a.p
        for v, lo, hi, olo, ohi in ((p.m1 / 0.25, 0.8, 1.2, 0.6, 1.5), (p.m2 / 0.20, 0.8, 1.2, 0.6, 1.5), (p.bv / 0.2, 0.7, 1.3, 0.4, 2.0), (p.tc / 0.03, 0.7, 1.3, 0.4, 2.0)):
            assert (olo <= v <= lo) or (hi <= v <= ohi)
        assert p.delay in (2, 3, 7, 8, 9)
    assert [a.p.m1 for a in sample_arms(5, 7)] == [a.p.m1 for a in sample_arms(5, 7)]  # deterministyczne
