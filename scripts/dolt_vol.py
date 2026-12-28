"""
DoltHub (post-no-preference/options, public) — volatility history — build 1.0 (2026-12-28).

Table volatility_history: one row per US stock/ETF per trading day since 2019-02: historical and implied volatility now, a week
ago, a month ago, and the 52-week high/low (with dates). Pulled for a fixed list of ETFs through DoltHub's public SQL API,
in the table's key order (date first), 7 days per query. Each run adds new dates only. Output: data/volatility_history.csv.gz.
"""
import os, time
from pathlib import Path
import pandas as pd, requests

API = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master"
OUT = Path(__file__).resolve().parent.parent / "data"; OUT.mkdir(parents=True, exist_ok=True); F = OUT / "volatility_history.csv.gz"
SYMS = sorted("""DBC DIA EEM EFA EWJ EWZ FXI GLD HYG IEF IWD IWF IWM KRE LQD MDY QQQ SHY SLV SMH SPY TIP TLT USO VNQ XBI XHB
XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY XRT""".split())
BUDGET = float(os.environ.get("DOLT_MINUTES", "330")) * 60; T0 = time.time()

def q(sql):
    msg = ""
    for i in range(3):
        try:
            j = requests.get(API, params={"q": sql}, timeout=150).json()
            if "rows" in j and j.get("query_execution_status", "Success") == "Success": return j["rows"] or []
            msg = j.get("query_execution_message", str(j)[:200])
        except Exception as e:
            msg = str(e)
        time.sleep(4 * (i + 1))
    raise RuntimeError(msg)

def save(have, new):
    if not new: return have
    df = pd.concat([have, pd.DataFrame(new)], ignore_index=True).drop_duplicates(["date", "act_symbol"], keep="last")
    df.sort_values(["act_symbol", "date"]).to_csv(F, index=False); new.clear(); return df

def main():
    have = pd.read_csv(F) if F.exists() else pd.DataFrame(columns=["date", "act_symbol"])
    d = pd.Timestamp(have.date.max()) + pd.Timedelta(days=1) if len(have) else pd.Timestamp("2019-02-01")
    syms = ",".join(f"'{x}'" for x in SYMS); new = []; errs = 0; k = 0; end = pd.Timestamp.now().normalize()
    while d <= end and time.time() - T0 < BUDGET and errs < 40:
        e = d + pd.Timedelta(days=6)
        try:
            new += q(f"SELECT * FROM volatility_history WHERE date BETWEEN '{d:%Y-%m-%d}' AND '{e:%Y-%m-%d}' AND act_symbol IN ({syms})")
            d = e + pd.Timedelta(days=1); k += 1
        except Exception as ex:
            errs += 1; print(f"{d:%Y-%m-%d}: {str(ex)[:120]}", flush=True); continue
        if k % 20 == 0: have = save(have, new)
    have = save(have, new)
    print(f"through {d.date()}, rows {len(have)}, errors {errs}", flush=True)

if __name__ == "__main__":
    main()
