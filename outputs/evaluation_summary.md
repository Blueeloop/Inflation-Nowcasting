# Inflation nowcast evaluation (3-month horizon)

- Backtest folds: 11 (rolling origins, step 3 months)
- Evaluation observations: 33
- Baseline SARIMA MAE: 0.784 pp (RMSE 1.103, MAPE 4.21%)
- SARIMAX + FX/Brent/M2/MPR MAE: 0.810 pp (RMSE 1.153, MAPE 4.35%)
- Scenario origin: 2023-10-01
- stable_fx: projected YoY inflation at +3m = 28.18%
- mild_depreciation: projected YoY inflation at +3m = 28.32%
- severe_depreciation: projected YoY inflation at +3m = 28.45%
