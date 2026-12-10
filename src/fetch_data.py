from __future__ import annotations

import json
from pathlib import Path
import urllib.request
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_json(url: str):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_csv(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def fetch_dbnomics(series: str, out_name: str) -> Path:
    url = f"https://api.db.nomics.world/v22/series/{series}?observations=1&format=json"
    data = fetch_json(url)
    s = data["series"]["docs"][0]
    df = pd.DataFrame({"period": s["period"], "value": s["value"]})
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    out = DATA / out_name
    df.to_csv(out, index=False)
    print(f"wrote {out} rows={len(df)} {df['period'].iloc[0]}..{df['period'].iloc[-1]}")
    return out


def fetch_cbn_usd() -> Path:
    url = "https://www.cbn.gov.ng/api/GetAllExchangeRates"
    data = fetch_json(url)
    df = pd.DataFrame(data)
    df = df[df["currency"].astype(str).str.upper().str.strip() == "US DOLLAR"].copy()
    df["date"] = pd.to_datetime(df["ratedate"])
    df["buying_rate"] = pd.to_numeric(df["buyingrate"], errors="coerce")
    df["central_rate"] = pd.to_numeric(df["centralrate"], errors="coerce")
    df["selling_rate"] = pd.to_numeric(df["sellingrate"], errors="coerce")
    df = (df[["date", "currency", "buying_rate", "central_rate", "selling_rate"]]
          .dropna(subset=["date", "central_rate"])
          .sort_values("date")
          .drop_duplicates(subset=["date"], keep="last")
          .reset_index(drop=True))
    out = DATA / "cbn_usd_ngn_daily.csv"
    df.to_csv(out, index=False)
    print(f"wrote {out} rows={len(df)} {df['date'].min().date()}..{df['date'].max().date()}")
    return out


def fetch_brent() -> Path:
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DCOILBRENTEU"
    text = fetch_csv(url)
    out = DATA / "brent_daily_fred.csv"
    out.write_text(text, encoding="utf-8")
    df = pd.read_csv(out)
    print(f"wrote {out} rows={len(df)}")
    return out


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    fetch_dbnomics("IMF/CPI/M.NG.PCPI_IX", "nigeria_cpi_index_imf.csv")
    fetch_dbnomics("IMF/IFS/M.NG.FMB_XDC", "nigeria_m2_imf.csv")
    fetch_dbnomics("IMF/IFS/M.NG.FPOLM_PA", "nigeria_mpr_imf.csv")
    fetch_cbn_usd()
    fetch_brent()


if __name__ == "__main__":
    main()
