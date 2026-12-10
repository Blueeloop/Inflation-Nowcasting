# Inflation nowcast evaluation (3-month horizon)

- Backtest folds: 11 (rolling origins, step 3 months)
- Evaluation observations: 33
- Baseline SARIMA MAE: 0.834 pp (RMSE 1.143, MAPE 4.42%)
- SARIMAX + FX/Brent/M2 MAE: 0.876 pp (RMSE 1.174, MAPE 4.64%)
- Scenario origin: 2023-10-01
- stable_fx: projected YoY inflation at +3m = 27.59%
- mild_depreciation: projected YoY inflation at +3m = 27.73%
- severe_depreciation: projected YoY inflation at +3m = 27.86%
