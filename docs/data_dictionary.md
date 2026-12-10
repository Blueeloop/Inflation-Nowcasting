# Data dictionary

## `data/monthly_nowcasting_panel.csv` (model panel)

| Column | Type | Description |
|---|---|---|
| `date` | date | Month start (MS) |
| `cpi_index` | number | Nigeria CPI index (IMF CPI, M.NG.PCPI_IX) |
| `inflation_yoy` | % | YoY CPI inflation (`pct_change(12)*100`) |
| `inflation_mom` | % | MoM CPI inflation |
| `fx_ngn_usd` | NGN/USD | Official CBN central rate (monthly mean of daily) |
| `brent_usd` | USD/bbl | Brent crude (FRED DCOILBRENTEU, monthly mean) |
| `m2_xdc` | NGN | Broad money M2 (IMF IFS) |
| `m2_yoy` | % | M2 YoY growth |
| `mpr_pct` | % | CBN monetary policy rate (MPR, IMF IFS) |
| `mpr_change_12m` | pp | 12-month change in MPR |
| `fx_yoy`, `fx_mom`, `brent_yoy`, `brent_mom` | % | FX/Brent transforms |
| `*_l1` | mixed | 1-month lag of exogenous features (publication-lag proxy) |

## Source files
- `nigeria_cpi_index_imf.csv` — IMF CPI index via DBnomics (`IMF/CPI/M.NG.PCPI_IX`)
- `nigeria_m2_imf.csv` — IMF M2 via DBnomics (`IMF/IFS/M.NG.FMB_XDC`)
- `nigeria_mpr_imf.csv` — IMF policy rate via DBnomics (`IMF/IFS/M.NG.FPOLM_PA`)
- `cbn_usd_ngn_daily.csv` — CBN official USD/NGN daily rates
- `brent_daily_fred.csv` — FRED Brent crude daily

## Notes
- Official series only (no parallel FX mixed in). M2 ends 2023-09; MPR ends 2024-08; CPI ends 2024-12 in this snapshot.
- Petrol pump-price monthly series was not included as a clean, consistently-sourced monthly input (noted as limitation).
