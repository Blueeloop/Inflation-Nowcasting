# Methodology

## Question
Do FX, fuel prices, money supply, and policy rate improve a three-month inflation nowcast?

## Data (monthly panel)
- Nigeria CPI index: IMF CPI (M.NG.PCPI_IX via DBnomics), 2005-01 to 2024-12. YoY inflation computed as 12-month % change. (Public proxy; NBS is the primary national source.)
- Official FX (NGN/USD): CBN central rate, daily series aggregated to monthly mean.
- Brent crude (USD/bbl): FRED `DCOILBRENTEU`, daily series aggregated to monthly mean (fuel-price proxy).
- Broad money (M2, NGN): IMF IFS (M.NG.FMB_XDC via DBnomics), 2001-12 to 2023-09.
- Monetary policy rate (MPR, %): IMF IFS (M.NG.FPOLM_PA via DBnomics), 2007-01 to 2024-08.

All exogenous variables enter as lagged YoY / 12m-change transforms (`*_l1`) to respect publication lags / avoid same-month leakage.

## Models
- **Baseline:** SARIMA(1,1,1) on YoY inflation (no exogenous variables).
- **SARIMAX:** SARIMA(1,1,1) + exogenous FX YoY (lag 1), Brent YoY (lag 1), M2 YoY (lag 1), MPR 12m change (lag 1).

## Validation
- Rolling-origin backtest, 3-month horizon, step 3 months, 11 folds (last 36 months of the common sample).
- Common sample requires all exog present: 2008-02 to 2023-10 (constrained by M2/MPR availability).
- Metrics: MAE (pp), RMSE (pp), MAPE (%).

## Scenario analysis
- 3-month-ahead fan chart from the last common-sample origin (2023-10-01) using SARIMAX.
- Scenarios: stable FX, mild depreciation (+15pp FX YoY over 3 months), severe depreciation (+30pp FX YoY).
- Fan shows 50%/80% intervals for the stable path.

## Diagnostics
- In-sample residual ACF and Ljung-Box (lag 12) reported (`src/diagnostics.py`).

## Limitations
- M2 ends 2023-09 and MPR ends 2024-08, shortening the exogenous sample and excluding the latest inflation regime.
- Petrol pump-price series not included as a clean, consistently sourced monthly input (Brent used as fuel proxy).
- Publication lags/revisions not fully modeled (lag proxy used; not true real-time vintages).
- Short, volatile sample with structural breaks (FX unification, subsidy removal) → overfitting/instability risk.
- Linear SARIMAX; residual autocorrelation remains (Ljung-Box p<0.05). Scenarios are conditional illustrations, not probability forecasts.
