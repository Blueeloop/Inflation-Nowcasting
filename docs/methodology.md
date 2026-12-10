# Methodology

## Question
Do FX, fuel prices, and money supply improve a three-month inflation nowcast?

## Data (monthly panel)
- Nigeria CPI index: IMF CPI (M.NG.PCPI_IX via DBnomics), 2005-01 to 2024-12. YoY inflation computed as 12-month % change.
- Official FX (NGN/USD): CBN central rate, daily series aggregated to monthly mean.
- Brent crude (USD/bbl): FRED `DCOILBRENTEU`, daily series aggregated to monthly mean.
- Broad money (M2, NGN): IMF IFS (M.NG.FMB_XDC via DBnomics), 2001-12 to 2023-09.

All exogenous variables enter as lagged YoY (and level-change) transforms (`*_l1`) to respect publication lags / avoid same-month leakage.

## Models
- **Baseline:** SARIMA(1,1,1) on YoY inflation (no exogenous variables).
- **SARIMAX:** SARIMA(1,1,1) + exogenous FX YoY (lag 1), Brent YoY (lag 1), M2 YoY (lag 1).

## Validation
- Rolling-origin backtest, 3-month horizon, step 3 months, 11 folds (last 36 months of the common sample).
- Common sample requires all exog present: 2006-02 to 2023-10 (213 months) — constrained by M2 availability.
- Metrics: MAE (pp), RMSE (pp), MAPE (%).

## Scenario analysis
- 3-month-ahead fan chart from the last common-sample origin (2023-10-01) using SARIMAX.
- Scenarios: stable FX, mild depreciation (+15pp FX YoY over 3 months), severe depreciation (+30pp FX YoY).
- Fan shows 50%/80% intervals for the stable path.

## Limitations
- M2 series ends 2023-09, shortening the exogenous sample and excluding the latest inflation regime.
- Publication lags/revisions not fully modeled (lag proxy used).
- Small effective sample for a volatile regime; risk of overfitting and unstable coefficients.
- SARIMAX assumes linear exog transmission; structural breaks (FX unification, subsidy removal) violate stability.
