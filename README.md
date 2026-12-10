# Inflation Nowcasting (Nigeria)

This project tests whether FX, fuel (Brent) prices, money supply, and policy rate improve a **3-month-ahead Nigeria inflation nowcast** versus a univariate baseline, and presents scenario paths under stable vs depreciating FX.

**Result (backtest, 11 rolling origins, 33 eval observations):** on the common sample, SARIMAX with FX/Brent/M2/MPR performs similarly to (slightly worse than) a simple SARIMA baseline overall (MAE 0.810 pp vs 0.784 pp). The 1–2 month edge is negligible; at 3 months the baseline is better (1.233 vs 1.311 pp). The model is more useful for **conditional scenario analysis** than for unconditional point accuracy: a stronger FX-depreciation path maps to higher projected inflation (stable 28.18% vs severe depreciation 28.45% at +3m from the 2023-10 origin).

![Backtest actual vs predicted](figures/backtest_actual_vs_pred.png)

## Question

Do FX, fuel prices, and money supply improve a three-month inflation forecast?

## Data (monthly panel)

| Series | Source | Coverage used |
|---|---|---|
| CPI index (NGN) / YoY inflation | IMF CPI (DBnomics, `M.NG.PCPI_IX`; public proxy for headline CPI) | 2005-01 – 2024-12 |
| Official FX (NGN/USD) | CBN central rate (daily → monthly mean) | 2001-12 – 2026-12 |
| Brent crude (USD/bbl) | FRED `DCOILBRENTEU` (daily → monthly mean) | 1987-05 – 2026-12 |
| Broad money M2 (NGN) | IMF IFS (DBnomics, `M.NG.FMB_XDC`) | 2001-12 – 2023-09 |
| Monetary policy rate (MPR) | IMF IFS (DBnomics, `M.NG.FPOLM_PA`) | 2007-01 – 2024-08 |

Exogenous features are lagged YoY/12m-change transforms (`*_l1`) to respect publication lags. The common exogenous sample (all series present) is **2008-02 to 2023-10** (constrained by M2/MPR availability).

> **Data note:** real public sources (IMF/CBN/FRED via DBnomics/CBN API). IMF CPI is used as a transparent public proxy (NBS is the primary national source). Petrol pump-price series was not included as a clean, consistently sourced monthly input. M2 ends 2023-09, so the exogenous backtest cannot cover the very latest inflation surge.

## Method

- **Baseline:** SARIMA(1,1,1) on YoY inflation.
- **Model:** SARIMAX(1,1,1) + lagged FX YoY, Brent YoY, M2 YoY, MPR 12m change.
- **Validation:** rolling-origin backtest, 3-month horizon, step 3 months, 11 folds (last 36 months of common sample).
- **Scenarios:** 3-month fan chart from 2023-10 origin under stable / mild (+15pp FX YoY) / severe (+30pp FX YoY) depreciation (50%/80% interval shown for stable path).
- **Diagnostics:** residual ACF + Ljung-Box test (`src/diagnostics.py`).

## Dashboard

Open `dashboard.html` for a static summary (KPIs, backtest table, fan chart, scenarios, diagnostics).

## Results

### Backtest (3-month horizon)

| Model | MAE (pp) | RMSE (pp) | MAPE |
|---|---:|---:|---:|
| SARIMA baseline | 0.784 | 1.103 | 4.21% |
| SARIMAX + FX/Brent/M2/MPR | 0.810 | 1.153 | 4.35% |

By horizon (MAE, pp):

| Horizon | SARIMA | SARIMAX + exog |
|---:|---:|---:|
| 1 month | 0.364 | 0.366 |
| 2 months | 0.754 | 0.754 |
| 3 months | 1.233 | 1.311 |

![MAE by horizon](figures/mae_by_horizon.png)

**Read:** exogenous drivers do not deliver a clear 1–3 month point-forecast gain over a simple univariate baseline on this short, regime-shifting sample. Value is stronger for conditional scenario analysis than unconditional accuracy.

### Scenario analysis (from 2023-10 origin)

| FX path | Projected YoY inflation at +3 months |
|---|---:|
| Stable FX | 28.18% |
| Mild depreciation (+15pp FX YoY) | 28.32% |
| Severe depreciation (+30pp FX YoY) | 28.45% |

![Inflation fan chart](figures/inflation_fan_chart.png)

![FX scenarios](figures/fx_scenarios.png)

### Diagnostics (in-sample SARIMAX)
- AIC 421.6 / BIC 444.2 (nobs 189). Ljung-Box lag-12 p=0.006 indicates residual autocorrelation remains — model is illustrative, not fully specified.

![Residuals](figures/residuals.png)

## Caveats

- M2 ends 2023-09 and MPR 2024-08 (exogenous sample constraint); petrol pump-price series not included as a clean monthly input.
- Publication lags/revisions approximated by 1-month lagging, not true real-time vintages.
- Short, volatile sample with structural breaks (FX unification, subsidy removal) → overfitting/instability risk.
- Linear SARIMAX; pass-through may be nonlinear/state-dependent.
- Residual autocorrelation remains (Ljung-Box p<0.05); scenarios are conditional illustrations, not probability forecasts.

## Repository structure

```text
Inflation-Nowcasting/
├── data/
│   ├── nigeria_cpi_index_imf.csv
│   ├── nigeria_m2_imf.csv
│   ├── nigeria_mpr_imf.csv
│   ├── cbn_usd_ngn_daily.csv
│   ├── brent_daily_fred.csv
│   └── monthly_nowcasting_panel.csv
├── src/
│   ├── fetch_data.py
│   ├── prepare_data.py
│   ├── validate_data.py
│   ├── nowcast.py
│   └── diagnostics.py
├── outputs/
│   ├── backtest_predictions.csv
│   ├── evaluation_summary.md
│   ├── metrics_summary.json
│   └── diagnostics.json
├── figures/
│   ├── backtest_actual_vs_pred.png
│   ├── mae_by_horizon.png
│   ├── inflation_fan_chart.png
│   ├── fx_scenarios.png
│   ├── residuals.png
│   └── residual_acf.png
├── docs/
│   ├── methodology.md
│   └── data_dictionary.md
├── reports/
│   └── model_card.md
├── Makefile
├── .editorconfig
├── .gitattributes
├── LICENSE
├── requirements.txt
└── README.md
```

## Reproduce

```bash
py -3 -m pip install -r requirements.txt
py -3 src/fetch_data.py      # refresh source series (IMF/CBN/FRED)
py -3 src/prepare_data.py    # build monthly panel
py -3 src/validate_data.py   # sanity checks
py -3 src/nowcast.py         # backtest + scenarios + figures
py -3 src/diagnostics.py     # residual diagnostics
```

> **Data note:** built from public IMF/CBN/FRED sources. Exogenous backtest is limited by M2/MPR availability and regime breaks; interpret as an analytical demonstration, not a production nowcast.
