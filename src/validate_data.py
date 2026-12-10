from __future__ import annotations

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def main() -> None:
    panel = pd.read_csv(DATA / "monthly_nowcasting_panel.csv", parse_dates=["date"])
    required = {"date", "inflation_yoy", "fx_ngn_usd", "brent_usd", "m2_yoy", "mpr_pct"}
    missing = required - set(panel.columns)
    assert not missing, f"missing columns: {missing}"
    assert panel["date"].is_monotonic_increasing, "dates not sorted"
    assert panel["date"].duplicated().sum() == 0, "duplicate dates"
    assert panel["inflation_yoy"].notna().sum() > 200, "inflation series too short"
    assert panel["fx_ngn_usd"].notna().sum() > 200, "fx series too short"
    assert panel["brent_usd"].notna().sum() > 200, "brent series too short"
    assert panel["m2_yoy"].notna().sum() > 150, "m2 series too short"
    assert panel["mpr_pct"].notna().sum() > 150, "mpr series too short"
    # basic sanity ranges
    assert panel["inflation_yoy"].dropna().between(-10, 100).all(), "inflation out of range"
    assert panel["fx_ngn_usd"].dropna().between(50, 3000).all(), "fx out of range"
    print(f"ok rows={len(panel)} range={panel['date'].min().date()}..{panel['date'].max().date()}")


if __name__ == "__main__":
    main()
