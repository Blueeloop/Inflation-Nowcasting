# Model card

## Task
Nowcast Nigeria headline YoY inflation 1–3 months ahead and illustrate FX-depreciation scenarios.

## Models
- **Baseline:** SARIMA(1,1,1) on YoY inflation.
- **Model:** SARIMAX(1,1,1) with lagged exogenous drivers: FX NGN/USD YoY (`fx_yoy_l1`), Brent YoY (`brent_yoy_l1`), M2 YoY (`m2_yoy_l1`), MPR 12m change (`mpr_change_12m_l1`).

## Data
- IMF CPI index (Nigeria, DBnomics), CBN official USD/NGN, FRED Brent, IMF M2, IMF MPR (monthly panel, 2005-01–2024-12; exog common sample to 2023-10).
- Real-time proxy: exogenous inputs lagged 1 month (not true revision vintages).

## Backtest (rolling-origin, 3-month horizon, 11 folds, 33 obs)
| Model | MAE (pp) | RMSE (pp) | MAPE |
|---|---:|---:|---:|
| SARIMA | 0.784 | 1.103 | 4.21% |
| SARIMAX + FX/Brent/M2/MPR | 0.810 | 1.153 | 4.35% |

By horizon MAE (pp): 1m 0.364 vs 0.366, 2m 0.754 vs 0.754, 3m 1.233 vs 1.311 (baseline vs SARIMAX).

## Diagnostics (in-sample SARIMAX)
- AIC 421.6, BIC 444.2, nobs 189.
- Ljung-Box (lag 12): stat 27.88, p=0.006 (residual autocorrelation remains) → model is illustrative, not fully specified.

## Scenario (origin 2023-10, +3m)
Stable FX 28.18%, mild depreciation (+15pp FX YoY path) 28.32%, severe (+30pp) 28.45% projected YoY inflation.

## Intended use / limits
- Analytical demonstration / scenario illustration, not a production nowcast.
- Regime breaks (FX unification, subsidy removal), short sample, M2/MPR availability limits, no petrol pump-price series, lag proxy not true vintages, linear pass-through assumption, residual autocorrelation.
