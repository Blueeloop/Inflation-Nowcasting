# Inflation Nowcasting (Nigeria)

This project tests whether FX, fuel (Brent) prices, and money supply improve a **3-month-ahead Nigeria inflation nowcast** versus a univariate baseline, and presents scenario paths under stable vs depreciating FX.

**Result (backtest, 11 rolling origins, 33 eval observations):** on the common sample, the SARIMAX model with FX/Brent/M2 is roughly on par with (slightly worse than) a simple SARIMA baseline at 2–3 months ahead (MAE 0.88 pp vs 0.84 pp overall), with a small 1-month edge (0.37 vs 0.42 pp). The practical value shows up in **scenario analysis**: the model translates FX-depreciation paths into higher projected inflation (stable 27.6% vs severe depreciation 27.9% at +3m from the 2023-10 origin).

![Backtest actual vs predicted](figures/backtest_actual_vs_pred.png)

## Question

Do FX, fuel prices, and money supply improve a three-month inflation forecast?

## Data (monthly panel)

| Series | Source | Coverage used |
|---|---|---|
| CPI index (NGN) / YoY inflation | IMF CPI (DBnomics, `M.NG.PCPI_IX`) | 2005-01 – 2024-12 |
| Official FX (NGN/USD) | CBN central rate (daily → monthly mean) | 2001-12 – 2026-12 |
| Brent crude (USD/bbl) | FRED `DCOILBRENTEU` (daily → monthly mean) | 1987-05 – 2026-12 |
| Broad money M2 (NGN) | IMF IFS (DBnomics, `M.NG.FMB_XDC`) | 2001-12 – 2023-09 |

Exogenous features are lagged YoY transforms (`*_l1`) to respect publication lags. The common exogenous sample (all series present) is **2006-02 to 2023-10** (constrained by M2).

> **Data note:** real public sources (IMF/CBN/FRED via DBnomics/CBN API). M2 availability ends 2023-09, so the exogenous backtest cannot cover the very latest inflation surge; this is reported as a limitation.

## Method

- **Baseline:** SARIMA(1,1,1) on YoY inflation.
- **Model:** SARIMAX(1,1,1) + lagged FX YoY, Brent YoY, M2 YoY.
- **Validation:** rolling-origin backtest, 3-month horizon, step 3 months, 11 folds (last 36 months of common sample).
- **Scenarios:** 3-month fan chart from 2023-10 origin under stable / mild (+15pp FX YoY) / severe (+30pp FX YoY) depreciation.

## Results

### Backtest (3-month horizon)

| Model | MAE (pp) | RMSE (pp) | MAPE |
|---|---:|---:|---:|
| SARIMA baseline | 0.842 | 1.313 | 4.93% |
| SARIMAX + FX/Brent/M2 | 0.876 | 1.269 | 5.13% |

By horizon (MAE, pp):

| Horizon | SARIMA | SARIMAX + exog |
|---:|---:|---:|
| 1 month | 0.417 | **0.373** |
| 2 months | **0.813** | 0.849 |
| 3 months | **1.341** | 1.407 |

![MAE by horizon](figures/mae_by_horizon.png)

**Read:** exogenous variables give a small 1-month nowcast lift but do not beat the univariate baseline at 2–3 months on this short, regime-shifting sample. The exog model’s value is more credible for conditional scenario analysis than for unconditional point accuracy.

### Scenario analysis (from 2023-10 origin)

| FX path | Projected YoY inflation at +3 months |
|---|---:|
| Stable FX | 27.59% |
| Mild depreciation (+15pp FX YoY) | 27.73% |
| Severe depreciation (+30pp FX YoY) | 27.86% |

![Inflation fan chart](figures/inflation_fan_chart.png)

![FX scenarios](figures/fx_scenarios.png)

## Caveats

- M2 ends 2023-09 (exogenous sample constraint); petrol pump-price series not included as a clean monthly input.
- Publication lags/revisions approximated by 1-month lagging, not true real-time vintages.
- Short, volatile sample with structural breaks (FX unification, subsidy removal) → overfitting/instability risk.
- Linear SARIMAX; pass-through may be nonlinear/state-dependent.
- Scenarios are conditional illustrations, not probability forecasts.

## Repository structure

```text
Inflation-Nowcasting/
├── data/
│   ├── nigeria_cpi_index_imf.csv
│   ├── nigeria_m2_imf.csv
│   ├── cbn_usd_ngn_daily.csv
│   ├── brent_daily_fred.csv
│   └── monthly_nowcasting_panel.csv
├── src/
│   ├── prepare_data.py
│   └── nowcast.py
├── outputs/
│   ├── backtest_predictions.csv
│   ├── evaluation_summary.md
│   └── metrics_summary.json
├── figures/
│   ├── backtest_actual_vs_pred.png
│   ├── mae_by_horizon.png
│   ├── inflation_fan_chart.png
│   └── fx_scenarios.png
├── docs/
│   └── methodology.md
├── requirements.txt
└── README.md
```

## Reproduce

```bash
py -3 -m pip install -r requirements.txt
py -3 src/prepare_data.py
py -3 src/nowcast.py
```

> **Data note:** built from public IMF/CBN/FRED sources. Exogenous backtest is limited by M2 availability and regime breaks; interpret as an analytical demonstration, not a production nowcast.
