# Pairs trading – study guide

**Idea:** two stocks driven by the same economics (KO and PEP) drift apart temporarily, then come back. Short the expensive one, buy the cheap one, profit when the gap closes. You're betting on the *spread*, not the market, so it's market-neutral.

**Correlation vs cointegration (common question).** Correlation is about returns moving together day to day. Cointegration means a combination of the *prices* is stationary (mean-reverting). Two stocks can be highly correlated and still drift apart forever (V/MA: 0.90 correlation, not cointegrated in the latest window). Pairs trading needs cointegration.

**Steps**
1. *Hedge ratio:* regress log(Y) on log(X); spread = log Y − α − β log X.
2. *Engle-Granger test:* is the spread stationary (ADF test on residuals)? p < 0.05.
3. *Half-life:* fit Δs = k·s(t−1); half-life = −ln2/k. Too short (< 2 days) can't be traded after costs, too long ties up capital.
4. *Signals:* z = (s − mean)/sd. Enter at |z| > 2, exit near 0, stop at |z| > 4 (the relationship may have broken).

**Backtest hygiene:** parameters come only from the formation window, positions are lagged one day, costs on both legs, and pairs are re-selected every 6 months.

**Talking points**
- The honest result is negative: −1.8% CAGR after costs, though it really was market-neutral (beta ≈ 0). I'd explain why (alpha decay, regime breaks like 2022 rates) rather than tweak parameters until it looks good, because that's overfitting.
- Structural breaks are the main risk: a merger, a regulation change or a sector shock can make a spread never come back.

**Likely questions**
- *What's the risk in pairs trading?* The relationship breaks; crowding (Aug 2007 quant crisis); short squeezes; borrow costs.
- *How do you size the legs?* Dollar-neutral or beta-neutral using the hedge ratio.
- *What's an ADF test?* Tests for a unit root; rejecting it means the series is stationary.
