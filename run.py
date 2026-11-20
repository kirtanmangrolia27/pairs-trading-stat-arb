"""Rolling pairs trading: every 6 months, re-screen candidate pairs for cointegration on the prior 2 years,
then trade the survivors for the next 6 months with frozen parameters.   python run.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yfinance as yf

from pairs.stat import screen, trade_pair

PAIRS = [("KO", "PEP"), ("XOM", "CVX"), ("HD", "LOW"), ("V", "MA"), ("GS", "MS"), ("JPM", "BAC"), ("UNP", "CSX"),
         ("WMT", "TGT"), ("PG", "CL"), ("MCD", "YUM"), ("UPS", "FDX"), ("DUK", "SO"), ("EWA", "EWC"), ("GDX", "GLD"),
         ("SPY", "IVV"), ("MRK", "PFE"), ("COP", "EOG"), ("LMT", "NOC"), ("T", "VZ"), ("NUE", "STLD")]
TICK = sorted({t for p in PAIRS for t in p})
cache = Path("data/daily_prices.csv")
if not cache.exists():
    yf.download(TICK, start="2010-01-01", auto_adjust=True, progress=False)["Close"].to_csv(cache)
px = pd.read_csv(cache, index_col=0, parse_dates=True)[TICK].dropna()
lp = np.log(px)

FORM, TRADE = 504, 126       # 2-year formation, 6-month trading windows
periods, all_rets, picks = [], [], []
for start in range(0, len(lp) - FORM - 1, TRADE):
    f = lp.iloc[start:start + FORM]
    t = lp.iloc[start + FORM:start + FORM + TRADE]
    if len(t) < 20:
        break
    sc = screen(f, PAIRS)
    sel = sc[sc["selected"]]
    rets = {}
    for pair, r in sel.iterrows():
        sp = f[r["y"]] - r["alpha"] - r["beta"] * f[r["x"]]
        res = trade_pair(t, r["y"], r["x"], r["alpha"], r["beta"], sp.mean(), sp.std())
        rets[pair] = res["ret"]
        picks.append({"trade start": t.index[0].date(), "pair": pair, "p-value": r["p-value"], "beta": r["beta"],
                      "half-life": r["half-life (days)"], "round trips": res["trades"].sum() / 2,
                      "period return": (1 + res["ret"]).prod() - 1})
    port = pd.DataFrame(rets).mean(axis=1) if rets else pd.Series(0.0, index=t.index)
    all_rets.append(port.reindex(t.index).fillna(0))
    periods.append({"trade start": t.index[0].date(), "pairs tested": len(sc), "pairs traded": len(sel),
                    "period return": (1 + port).prod() - 1})

R = pd.concat(all_rets)
P = pd.DataFrame(periods).set_index("trade start")
K = pd.DataFrame(picks)
spy = px["SPY"].pct_change().reindex(R.index).fillna(0)
eq = (1 + R).cumprod()
yrs = len(R) / 252
stats = {"Period": f"{R.index[0].date()} to {R.index[-1].date()}", "CAGR": eq.iloc[-1] ** (1 / yrs) - 1,
         "Volatility": R.std() * np.sqrt(252), "Sharpe (rf=0)": R.mean() / R.std() * np.sqrt(252),
         "Max drawdown": (eq / eq.cummax() - 1).min(), "Correlation with SPY": R.corr(spy),
         "Beta to SPY": np.cov(R, spy)[0, 1] / spy.var(), "Pair-periods traded": len(K),
         "Pair-period win rate": (K["period return"] > 0).mean() if len(K) else np.nan,
         "Avg selection rate": P["pairs traded"].sum() / P["pairs tested"].sum()}
print("Rolling cointegration pairs strategy (2y formation, 6m trading, entry |z|>2, exit |z|<0.5, stop |z|>4, 5bp/leg)\n")
for k, v in stats.items():
    print(f"  {k:24s} {v:.3f}" if isinstance(v, float) else f"  {k:24s} {v}")
print("\nBy period\n" + P.round(4).to_string())
by_pair = K.groupby("pair").agg(times_selected=("pair", "size"), avg_period_return=("period return", "mean"),
                                win_rate=("period return", lambda s: (s > 0).mean())).sort_values("times_selected", ascending=False)
print("\nBy pair\n" + by_pair.round(4).to_string())
latest = screen(lp.iloc[-FORM:], PAIRS).sort_values("p-value")
print("\nCurrent screen (last 2 years)\n" + latest[["coint t", "p-value", "beta", "half-life (days)", "corr of returns", "selected"]].round(3).to_string())

with pd.ExcelWriter("output/pairs_results.xlsx", engine="openpyxl") as xw:
    pd.Series(stats).to_frame("value").to_excel(xw, sheet_name="Summary"); P.to_excel(xw, sheet_name="Periods")
    K.to_excel(xw, sheet_name="Pair trades", index=False); by_pair.to_excel(xw, sheet_name="By pair")
    latest.to_excel(xw, sheet_name="Current screen"); R.to_frame("daily return").to_excel(xw, sheet_name="Daily returns")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(eq, color="#1F3864", label="Pairs portfolio"); ax[0].plot((1 + spy).cumprod(), color="grey", lw=0.7, label="SPY")
ax[0].set_yscale("log"); ax[0].legend(); ax[0].set_title("Growth of $1")
best = latest.index[0]; yv, xv = latest.loc[best, ["alpha", "beta"]]
a_, b_ = best.split("/")
sp = lp[a_].iloc[-FORM:] - yv - xv * lp[b_].iloc[-FORM:]
zz = (sp - sp.mean()) / sp.std()
ax[1].plot(zz, lw=0.8); [ax[1].axhline(h, ls="--", lw=0.6, color=c) for h, c in [(2, "r"), (-2, "r"), (0, "k")]]
ax[1].set_title(f"{best} spread z-score, last 2 years"); fig.tight_layout(); fig.savefig("output/pairs.png", dpi=150)
print("\nWrote output/pairs_results.xlsx and output/pairs.png")
