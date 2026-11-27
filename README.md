# Statistical Arbitrage: Cointegration Pairs Trading

A rolling, look-ahead-free pairs trading backtest on 20 economically linked US stock and ETF pairs (KO/PEP, XOM/CVX, V/MA, GS/MS, EWA/EWC, GDX/GLD, ...), using daily prices from 2010 to 2026.

## Why it matters
Pairs trading is the classic market-neutral statistical arbitrage strategy: buy the cheap leg, short the rich leg, and wait for the spread to revert. Hedge funds and prop desks still run versions of it. The hard part is not the math but avoiding look-ahead bias and finding out whether the edge survives costs and out-of-sample breakdowns. This backtest is built to answer that honestly.

## Key results (Jan 2012 – Nov 2026, run on 2026-11-27)
| CAGR | Vol | Sharpe | Max drawdown | Beta to SPY | Corr. to SPY | Pair-periods traded | Win rate |
|---|---|---|---|---|---|---|---|
| −1.8% | 3.6% | −0.48 | −28.2% | −0.01 | −0.05 | 64 | 43.8% |

- **The strategy is genuinely market-neutral but lost money after costs.** On average only 10.7% of pairs passed the cointegration screen in each formation window. Pairs that were cointegrated during formation often broke down when traded: the period starting January 2022 lost 11.0% on a single pair.
- Results by pair were mixed. KO/PEP won in 3 of 4 periods, while V/MA, the most frequently selected pair (10 times), averaged −1.2% per period.
- **The sanity check worked:** SPY/IVV (two S&P 500 ETFs) is the most cointegrated pair (t = −5.0), but it is excluded because its half-life is under one day. There is nothing to trade after costs.
- This matches academic evidence that simple pairs-trading profits have shrunk since the early 2000s as the trade became crowded.

![Pairs strategy vs SPY, and a spread z-score](output/pairs.png)

## Methodology
Repeated every 6 months:
1. **Formation (prior 2 years):** Engle-Granger cointegration test on log prices, an OLS hedge ratio, and the Ornstein-Uhlenbeck half-life of the spread. Keep pairs with p < 0.05, a half-life of 2–60 days and a positive hedge ratio.
2. **Trading (next 6 months)** with the formation parameters frozen: enter when the spread z-score passes ±2, exit inside ±0.5, stop out beyond ±4. The legs are dollar-neutral. Trades happen at the close and earn returns from the next day. Costs are 5bp per leg per trade.

**Data:** daily adjusted closes from Yahoo Finance via `yfinance`, cached in `data/daily_prices.csv`.

## Project structure
```
run.py              rolling formation/trading loop, performance stats, current screen, outputs
pairs/stat.py       cointegration screen, OU half-life, z-score trading rules
tests/test_pairs.py 3 tests (OU half-life, screen on synthetic cointegrated data, trading rules)
output/             pairs_results.xlsx and pairs.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run.py     # writes output/pairs_results.xlsx and output/pairs.png
pytest -q         # 3 tests
```

## Tech stack
Python 3.11+, pandas, NumPy, statsmodels (Engle-Granger, OLS), yfinance, matplotlib, openpyxl.

## Limitations and next steps
- The 20 pairs were chosen by hand for economic links. That is a small universe, and it carries some selection bias.
- No short-borrow costs, and capital is not reallocated across pairs within a period.
- Next steps: Kalman-filter hedge ratios that vary over time, larger sector-neutral baskets, and intraday data.
