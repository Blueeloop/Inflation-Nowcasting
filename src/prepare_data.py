from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main() -> None:
    cpi = pd.read_csv(DATA / "nigeria_cpi_index_imf.csv")
    cpi["date"] = pd.to_datetime(cpi["period"] + "-01")
    cpi = cpi.rename(columns={"value": "cpi_index"})[["date", "cpi_index"]].dropna()
    cpi = cpi.sort_values("date")
    cpi["inflation_yoy"] = cpi["cpi_index"].pct_change(12) * 100
    cpi["inflation_mom"] = cpi["cpi_index"].pct_change(1) * 100

    fx = pd.read_csv(DATA / "cbn_usd_ngn_daily.csv", parse_dates=["date"])
    fx_m = fx.set_index("date")["central_rate"].resample("MS").mean().rename("fx_ngn_usd").reset_index()

    br = pd.read_csv(DATA / "brent_daily_fred.csv")
    br.columns = ["date", "brent_usd"]
    br["date"] = pd.to_datetime(br["date"])
    br["brent_usd"] = pd.to_numeric(br["brent_usd"], errors="coerce")
    br_m = br.set_index("date")["brent_usd"].resample("MS").mean().rename("brent_usd").reset_index()

    m2 = pd.read_csv(DATA / "nigeria_m2_imf.csv")
    m2["date"] = pd.to_datetime(m2["period"] + "-01")
    m2 = m2.rename(columns={"value": "m2_xdc"})[["date", "m2_xdc"]].dropna().sort_values("date")
    m2["m2_yoy"] = m2["m2_xdc"].pct_change(12) * 100

    mpr = pd.read_csv(DATA / "nigeria_mpr_imf.csv")
    mpr["date"] = pd.to_datetime(mpr["period"] + "-01")
    mpr = mpr.rename(columns={"value": "mpr_pct"})[["date", "mpr_pct"]].dropna().sort_values("date")
    mpr["mpr_change_12m"] = mpr["mpr_pct"].diff(12)

    df = cpi.merge(fx_m, on="date", how="left").merge(br_m, on="date", how="left").merge(m2, on="date", how="left").merge(mpr, on="date", how="left")
    df = df.sort_values("date").reset_index(drop=True)

    df["fx_yoy"] = df["fx_ngn_usd"].pct_change(12) * 100
    df["fx_mom"] = df["fx_ngn_usd"].pct_change(1) * 100
    df["brent_yoy"] = df["brent_usd"].pct_change(12) * 100
    df["brent_mom"] = df["brent_usd"].pct_change(1) * 100

    # real-time availability proxy: publish lag of 1 month for exog (use lagged exog)
    for col in ["fx_yoy", "fx_mom", "brent_yoy", "brent_mom", "m2_yoy", "mpr_pct", "mpr_change_12m"]:
        df[f"{col}_l1"] = df[col].shift(1)

    out = DATA / "monthly_nowcasting_panel.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out} rows={len(df)} range={df['date'].min().date()}..{df['date'].max().date()}")
    print(df[["date", "inflation_yoy", "fx_yoy", "brent_yoy", "m2_yoy", "mpr_pct"]].tail().to_string())


if __name__ == "__main__":
    main()
