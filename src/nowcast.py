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

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "monthly_nowcasting_panel.csv"
OUT = ROOT / "outputs"
FIG = ROOT / "figures"
HORIZON = 3


def load_panel() -> pd.DataFrame:
    return pd.read_csv(DATA, parse_dates=["date"]).sort_values("date").reset_index(drop=True)


def evaluate(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    d = df.dropna(subset=["inflation_yoy", "fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]).copy().reset_index(drop=True)
    exog_cols = ["fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]
    origins = list(range(len(d) - 36, len(d) - HORIZON, 3))
    rows = []
    for fold, origin in enumerate(origins, 1):
        train = d.iloc[:origin + 1]
        test = d.iloc[origin + 1: origin + 1 + HORIZON]
        if len(test) < HORIZON:
            continue
        y_train = train["inflation_yoy"].astype(float)
        y_test = test["inflation_yoy"].astype(float).values
        ex_train = train[exog_cols].astype(float)
        ex_test = test[exog_cols].astype(float)

        base_pred = np.full(HORIZON, y_train.iloc[-1])
        try:
            m0 = SARIMAX(y_train, order=(1, 1, 1), enforce_stationarity=False, enforce_invertibility=False)
            r0 = m0.fit(disp=False, maxiter=200)
            base_pred = np.asarray(r0.get_forecast(steps=HORIZON).predicted_mean).astype(float)
        except Exception:
            pass

        x_pred = base_pred.copy()
        try:
            m1 = SARIMAX(y_train, exog=ex_train, order=(1, 1, 1), enforce_stationarity=False, enforce_invertibility=False)
            r1 = m1.fit(disp=False, maxiter=200)
            x_pred = np.asarray(r1.get_forecast(steps=HORIZON, exog=ex_test).predicted_mean).astype(float)
        except Exception:
            pass

        for i in range(HORIZON):
            rows.append({
                "fold": fold,
                "origin_date": str(train["date"].iloc[-1].date()),
                "date": str(test["date"].iloc[i].date()),
                "h": i + 1,
                "actual": float(y_test[i]),
                "baseline_pred": float(base_pred[i]),
                "sarimax_pred": float(x_pred[i]),
            })

    res = pd.DataFrame(rows)

    def mape(a, p):
        a = np.asarray(a, dtype=float)
        p = np.asarray(p, dtype=float)
        return float(np.mean(np.abs((a - p) / np.where(a == 0, np.nan, a))) * 100)

    summary = {}
    for name, col in [("baseline_sarima", "baseline_pred"), ("sarimax_exog", "sarimax_pred")]:
        err = res[col] - res["actual"]
        summary[name] = {"mae": float(np.mean(np.abs(err))), "rmse": float(np.sqrt(np.mean(err ** 2))), "mape": mape(res["actual"], res[col])}

    by_h = []
    for h in sorted(res["h"].unique()):
        rh = res[res["h"] == h]
        row = {"horizon_months": int(h)}
        for name, col in [("baseline_sarima", "baseline_pred"), ("sarimax_exog", "sarimax_pred")]:
            err = rh[col] - rh["actual"]
            row[f"{name}_mae"] = float(np.mean(np.abs(err)))
        by_h.append(row)
    summary["by_horizon"] = by_h
    summary["folds"] = int(res["fold"].nunique())
    summary["eval_obs"] = int(len(res))
    return res, summary


def scenario_fan_chart(df: pd.DataFrame) -> dict:
    d = df.dropna(subset=["inflation_yoy", "fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]).copy().reset_index(drop=True)
    exog_cols = ["fx_yoy_l1", "brent_yoy_l1", "m2_yoy_l1", "mpr_change_12m_l1"]
    y_train = d["inflation_yoy"].astype(float)
    ex_train = d[exog_cols].astype(float)
    model = SARIMAX(y_train, exog=ex_train, order=(1, 1, 1), enforce_stationarity=False, enforce_invertibility=False)
    res_fit = model.fit(disp=False, maxiter=200)

    last = d.iloc[-1]
    base_fx = float(last["fx_yoy_l1"])
    base_brent = float(last["brent_yoy_l1"])
    base_m2 = float(last["m2_yoy_l1"])
    base_mpr = float(last["mpr_change_12m_l1"])

    def make_exog(fx_path):
        return pd.DataFrame({"fx_yoy_l1": fx_path, "brent_yoy_l1": [base_brent] * HORIZON, "m2_yoy_l1": [base_m2] * HORIZON, "mpr_change_12m_l1": [base_mpr] * HORIZON})

    stable = make_exog([base_fx, base_fx, base_fx])
    mild = make_exog([base_fx + 5, base_fx + 10, base_fx + 15])
    severe = make_exog([base_fx + 10, base_fx + 20, base_fx + 30])
    future_dates = pd.date_range(d["date"].iloc[-1] + pd.offsets.MonthBegin(1), periods=HORIZON, freq="MS")

    scen = {}
    for name, ex in [("stable_fx", stable), ("mild_depreciation", mild), ("severe_depreciation", severe)]:
        fc = res_fit.get_forecast(steps=HORIZON, exog=ex)
        mean = np.asarray(fc.predicted_mean).astype(float)
        ci = np.asarray(fc.conf_int(alpha=0.2))
        ci_w = np.asarray(fc.conf_int(alpha=0.5))
        scen[name] = {"dates": [str(x.date()) for x in future_dates], "mean": mean.tolist(), "lo80": ci[:, 0].tolist(), "hi80": ci[:, 1].tolist(), "lo50": ci_w[:, 0].tolist(), "hi50": ci_w[:, 1].tolist()}

    FIG.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5))
    hist = d[d["date"] >= "2019-01-01"]
    ax.plot(hist["date"], hist["inflation_yoy"], color="#1f2933", linewidth=1.6, label="Actual YoY inflation")
    colors = {"stable_fx": "#1f6f78", "mild_depreciation": "#b7791f", "severe_depreciation": "#c2410c"}
    labels = {"stable_fx": "Stable FX scenario", "mild_depreciation": "Mild depreciation (+15pp FX YoY)", "severe_depreciation": "Severe depreciation (+30pp FX YoY)"}
    for name in ["stable_fx", "mild_depreciation", "severe_depreciation"]:
        s = scen[name]
        ds = pd.to_datetime(s["dates"])
        ax.plot(ds, s["mean"], color=colors[name], linewidth=1.8, label=labels[name])
    ds = pd.to_datetime(scen["stable_fx"]["dates"])
    ax.fill_between(ds, scen["stable_fx"]["lo80"], scen["stable_fx"]["hi80"], color="#1f6f78", alpha=0.10, label="80% interval (stable)")
    ax.fill_between(ds, scen["stable_fx"]["lo50"], scen["stable_fx"]["hi50"], color="#1f6f78", alpha=0.18, label="50% interval (stable)")
    ax.axvline(d["date"].iloc[-1], color="#7b8794", linestyle="--", linewidth=1)
    ax.set_title("Nigeria inflation nowcast: 3-month fan chart and FX scenarios")
    ax.set_ylabel("YoY inflation (%)")
    ax.legend(frameon=False, fontsize=7, ncol=2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "inflation_fan_chart.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for name in ["stable_fx", "mild_depreciation", "severe_depreciation"]:
        s = scen[name]
        ax.plot(pd.to_datetime(s["dates"]), s["mean"], marker="o", color=colors[name], linewidth=1.8, label=labels[name])
    ax.set_title("3-month inflation scenarios by FX path")
    ax.set_ylabel("Projected YoY inflation (%)")
    ax.legend(frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "fx_scenarios.png", dpi=160)
    plt.close(fig)

    return {"origin_date": str(d["date"].iloc[-1].date()), "scenarios": {k: {"end_mean": v["mean"][-1]} for k, v in scen.items()}}


def make_eval_figure(res: pd.DataFrame, summary: dict) -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    h1 = res[res["h"] == 1].sort_values("date")
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(pd.to_datetime(h1["date"]), h1["actual"], color="#1f2933", linewidth=1.6, label="Actual (YoY)")
    ax.plot(pd.to_datetime(h1["date"]), h1["baseline_pred"], color="#b7791f", linewidth=1.2, linestyle="--", label="SARIMA baseline (1m ahead)")
    ax.plot(pd.to_datetime(h1["date"]), h1["sarimax_pred"], color="#1f6f78", linewidth=1.4, label="SARIMAX + FX/Brent/M2 (1m ahead)")
    ax.set_title("Backtest: 1-month-ahead inflation nowcast vs actual")
    ax.set_ylabel("YoY inflation (%)")
    ax.legend(frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "backtest_actual_vs_pred.png", dpi=160)
    plt.close(fig)

    bh = pd.DataFrame(summary["by_horizon"])
    fig, ax = plt.subplots(figsize=(7, 4.2))
    x = np.arange(len(bh))
    w = 0.35
    ax.bar(x - w / 2, bh["baseline_sarima_mae"], width=w, label="SARIMA baseline", color="#c7d2d8")
    ax.bar(x + w / 2, bh["sarimax_exog_mae"], width=w, label="SARIMAX + exog", color="#1f6f78")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{int(h)}-month ahead" for h in bh["horizon_months"]])
    ax.set_ylabel("MAE (percentage points)")
    ax.set_title("Forecast error by horizon (lower is better)")
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG / "mae_by_horizon.png", dpi=160)
    plt.close(fig)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FIG.mkdir(parents=True, exist_ok=True)
    df = load_panel()
    res, summary = evaluate(df)
    res.to_csv(OUT / "backtest_predictions.csv", index=False)
    scen_summary = scenario_fan_chart(df)
    make_eval_figure(res, summary)
    summary["scenario"] = scen_summary
    (OUT / "metrics_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    lines = [
        "# Inflation nowcast evaluation (3-month horizon)",
        "",
        f"- Backtest folds: {summary['folds']} (rolling origins, step 3 months)",
        f"- Evaluation observations: {summary['eval_obs']}",
        f"- Baseline SARIMA MAE: {summary['baseline_sarima']['mae']:.3f} pp (RMSE {summary['baseline_sarima']['rmse']:.3f}, MAPE {summary['baseline_sarima']['mape']:.2f}%)",
        f"- SARIMAX + FX/Brent/M2/MPR MAE: {summary['sarimax_exog']['mae']:.3f} pp (RMSE {summary['sarimax_exog']['rmse']:.3f}, MAPE {summary['sarimax_exog']['mape']:.2f}%)",
        f"- Scenario origin: {scen_summary['origin_date']}",
    ]
    for k, v in scen_summary["scenarios"].items():
        lines.append(f"- {k}: projected YoY inflation at +3m = {v['end_mean']:.2f}%")
    (OUT / "evaluation_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
