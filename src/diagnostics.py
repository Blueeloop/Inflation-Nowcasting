from __future__ import annotations

from pathlib import Path
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.stats.diagnostic import acorr_ljungbox

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "monthly_nowcasting_panel.csv"
OUT = ROOT / "outputs"
FIG = ROOT / "figures"


def main() -> None:
    df = pd.read_csv(DATA, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    d = df.dropna(subset=["inflation_yoy", "fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]).copy().reset_index(drop=True)
    exog_cols = ["fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]
    model = SARIMAX(d["inflation_yoy"].astype(float), exog=d[exog_cols].astype(float), order=(1, 1, 1),
                    enforce_stationarity=False, enforce_invertibility=False)
    res = model.fit(disp=False, maxiter=200)
    resid = pd.Series(res.resid).dropna()

    lb = acorr_ljungbox(resid, lags=[12], return_df=True)
    lb_row = lb.iloc[0]
    diag = {
        "nobs": int(res.nobs),
        "aic": float(res.aic),
        "bic": float(res.bic),
        "ljung_box_lag12_stat": float(lb_row["lb_stat"]),
        "ljung_box_lag12_pvalue": float(lb_row["lb_pvalue"]),
    }
    (OUT / "diagnostics.json").write_text(json.dumps(diag, indent=2), encoding="utf-8")

    FIG.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(d["date"].iloc[-len(resid):], resid.values, color="#1f6f78", linewidth=1)
    ax.axhline(0, color="#7b8794", linewidth=1)
    ax.set_title("SARIMAX residuals (in-sample)")
    ax.set_ylabel("Residual (pp)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "residuals.png", dpi=160)
    plt.close(fig)

    # ACF-like bar (manual simple)
    lags = range(1, 13)
    acf_vals = [resid.autocorr(lag=l) for l in lags]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(list(lags), acf_vals, color="#1f6f78")
    conf = 1.96 / np.sqrt(len(resid))
    ax.axhline(conf, color="#b7791f", linestyle="--", linewidth=1)
    ax.axhline(-conf, color="#b7791f", linestyle="--", linewidth=1)
    ax.axhline(0, color="#7b8794", linewidth=0.8)
    ax.set_title("Residual autocorrelation (lags 1-12)")
    ax.set_xlabel("Lag (months)")
    ax.set_ylabel("Autocorrelation")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "residual_acf.png", dpi=160)
    plt.close(fig)

    print(json.dumps(diag, indent=2))


if __name__ == "__main__":
    main()
