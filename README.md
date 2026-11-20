# Statistical Arbitrage: Cointegration Pairs Trading

A rolling, look-ahead-free pairs trading backtest on 20 economically linked US stock/ETF pairs (KO/PEP, XOM/CVX, V/MA, GS/MS, EWA/EWC, GDX/GLD, ...), daily prices 2010–2026.

**Process (repeated every 6 months):**
1. **Formation (prior 2 years):** Engle-Granger cointegration test on log prices, OLS hedge ratio, Ornstein-Uhlenbeck half-life of the spread. Keep pairs with p < 0.05, half-life of 2–60 days and a positive hedge ratio.
2. **Trading (next 6 months)** with the formation parameters frozen: enter when the spread z-score passes ±2, exit inside ±0.5, stop out beyond ±4. Dollar-neutral legs, trades at the close and earns from the next day, 5bp per leg per trade.

```bash
pip install -r requirements.txt
python run.py     # writes output/pairs_results.xlsx and output/pairs.png
pytest -q         # 3 tests (OU half-life, cointegration screen on synthetic data, z-score trading rules)
```

## Results (Jan 2012 – Nov 2026)
| CAGR | Vol | Sharpe | Max DD | Beta to SPY | Pair-period win rate |
|---|---|---|---|---|---|
| −1.8% | 3.6% | −0.48 | −28% | −0.01 | 44% |

**What I found:** the strategy is genuinely market-neutral (beta −0.01, correlation −0.05) but it lost money after costs. Only ~11% of pair-windows passed the cointegration screen, and pairs that were cointegrated in formation often broke down when traded (the 2022 period lost 11% on one pair). That matches the academic evidence that simple distance/cointegration pairs profits have decayed since the early 2000s as the trade became crowded. The sanity check worked too: SPY/IVV (two S&P 500 ETFs) is the most cointegrated pair but is excluded because its half-life is under a day, so there's nothing to trade after costs.

**What I'd try next:** Kalman-filter time-varying hedge ratios, larger universes with sector-neutral baskets, and intraday data.
