"""Cointegration, hedge ratios, mean-reversion half-life, and a z-score pairs trading backtest."""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint


def hedge_ratio(y: pd.Series, x: pd.Series):
    """OLS of log price y on log price x: y = a + b x + e. Returns (a, b)."""
    m = sm.OLS(y.values, sm.add_constant(x.values)).fit()
    return float(m.params[0]), float(m.params[1])


def half_life(spread: pd.Series) -> float:
    """Ornstein-Uhlenbeck half-life from AR(1): d(s_t) = k * s_{t-1} + e  ->  HL = -ln2 / k (in days)."""
    s = spread.dropna()
    ds, lag = s.diff().dropna(), s.shift(1).dropna().loc[s.diff().dropna().index]
    k = sm.OLS(ds.values, sm.add_constant(lag.values)).fit().params[1]
    return float(-np.log(2) / k) if k < 0 else np.inf


def screen(logpx: pd.DataFrame, pairs, pmax=0.05, hl_range=(2, 60)):
    rows = []
    for a, b in pairs:
        y, x = logpx[a], logpx[b]
        t, p, _ = coint(y, x)
        alpha, beta = hedge_ratio(y, x)
        hl = half_life(y - alpha - beta * x)
        rows.append({"pair": f"{a}/{b}", "y": a, "x": b, "coint t": t, "p-value": p, "beta": beta, "alpha": alpha,
                     "half-life (days)": hl, "corr of returns": logpx[[a, b]].diff().corr().iloc[0, 1]})
    df = pd.DataFrame(rows).set_index("pair")
    df["selected"] = (df["p-value"] < pmax) & df["half-life (days)"].between(*hl_range) & (df["beta"] > 0)
    return df


def trade_pair(logpx_trade: pd.DataFrame, y, x, alpha, beta, mu, sd, entry=2.0, exit=0.5, stop=4.0, cost_bps=5.0):
    """Trade with formation-period parameters only (no peeking). Position +1 = long spread (long y, short beta*x).
    Dollar exposure: $1 gross split |1| : |beta| across legs. Daily P&L as a return on $1 gross capital."""
    s = logpx_trade[y] - alpha - beta * logpx_trade[x]
    z = (s - mu) / sd
    ry, rx = np.exp(logpx_trade[y]).pct_change().fillna(0), np.exp(logpx_trade[x]).pct_change().fillna(0)
    wy, wx = 1 / (1 + beta), beta / (1 + beta)
    pos = np.zeros(len(z)); cur = 0
    for i, zi in enumerate(z.values):
        if cur == 0:
            if zi > entry and zi < stop: cur = -1
            elif zi < -entry and zi > -stop: cur = 1
        elif cur == 1 and (zi > -exit or zi < -stop): cur = 0
        elif cur == -1 and (zi < exit or zi > stop): cur = 0
        pos[i] = cur
    pos = pd.Series(pos, index=z.index)
    held = pos.shift(1).fillna(0)                          # trade on today's close, earn from tomorrow
    gross = held * (wy * ry - wx * rx)
    trades = pos.diff().abs().fillna(pos.abs())
    cost = trades.shift(1).fillna(0) * 2 * cost_bps / 1e4   # both legs
    return pd.DataFrame({"z": z, "position": pos, "ret": gross - cost, "trades": trades})
