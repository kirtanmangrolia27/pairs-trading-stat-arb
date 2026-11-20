import numpy as np
import pandas as pd
from pairs.stat import half_life, screen, trade_pair, hedge_ratio

rng = np.random.default_rng(0)
IDX = pd.bdate_range("2015-01-01", periods=1000)


def _ou(k=-0.05, n=1000):
    s = np.zeros(n)
    for i in range(1, n):
        s[i] = s[i - 1] * (1 + k) + rng.normal(0, 0.01)
    return s


def test_half_life_of_ou():
    hl = half_life(pd.Series(_ou(-0.05)))
    assert abs(hl - np.log(2) / 0.05) < 5


def test_screen_finds_cointegrated_and_rejects_independent():
    x = np.cumsum(rng.normal(0, 0.01, 1000)) + 4
    y = 0.5 + 1.3 * x + _ou(-0.1)
    z = np.cumsum(rng.normal(0, 0.01, 1000)) + 4
    lp = pd.DataFrame({"Y": y, "X": x, "Z": z}, index=IDX)
    sc = screen(lp, [("Y", "X"), ("Z", "X")])
    assert sc.loc["Y/X", "selected"] and not sc.loc["Z/X", "selected"]
    assert abs(hedge_ratio(lp["Y"], lp["X"])[1] - 1.3) < 0.05


def test_positions_follow_z_rules_and_lag():
    x = np.full(10, 4.0)
    y = 4.0 + np.array([0, 0.03, 0.01, 0.0, -0.03, -0.01, 0, 0.05, 0.0, 0.0])
    lp = pd.DataFrame({"Y": y, "X": x}, index=IDX[:10])
    res = trade_pair(lp, "Y", "X", 0.0, 1.0, 0.0, 0.01, entry=2, exit=0.5, stop=4, cost_bps=0)
    assert list(res["position"]) == [0, -1, -1, 0, 1, 1, 0, 0, 0, 0]   # z=5 at day 7 is past the stop: no entry
