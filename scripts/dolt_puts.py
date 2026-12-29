"""
DoltHub option chains (post-no-preference/options, public) — PUT slices for put-selling research — build 1.1 (2026-12-29).

1.1: coverage probe (tools/out/probe.txt): the database has SPY chains only (no QQQ/IWM), on Mondays, Wednesdays and Fridays,
     with 3-4 expiries (~2 weeks, ~1 month, ~2 months) and ~27 strikes each; little or nothing before mid-2019. So: SPY only,
     Mon/Wed/Fri only (3x fewer, empty queries saved).

For SPY (the only one of the three in the database), Mon/Wed/Fri since 2019-02: puts expiring 7-70 days out with delta between -0.60 and -0.02 (bid, ask,
implied vol, Greeks). Enough to enter any 20-60 DTE / 5-50 delta put sale and mark it daily until expiry.
DoltHub's public SQL API answers one day per query in ~30-60 s, so the backfill runs in long jobs. Resumable; time-boxed
(DOLT_MINUTES). Output: data/puts_<SYMBOL>_<YYYY>.csv.gz, progress in data/_done.txt.
"""
import os, time
from pathlib import Path
import pandas as pd, requests

API = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master"
OUT = Path(__file__).resolve().parent.parent / "data"; OUT.mkdir(parents=True, exist_ok=True)
SYMS = ["SPY"]; BUDGET = float(os.environ.get("DOLT_MINUTES", "330")) * 60; T0 = time.time()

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

def flush(buf):
    for (s, y), rows in buf.items():
        if not rows: continue
        f = OUT / f"puts_{s}_{y}.csv.gz"; df = pd.DataFrame(rows)
        if f.exists(): df = pd.concat([pd.read_csv(f), df]).drop_duplicates(["date", "expiration", "strike"], keep="last")
        df.sort_values(["date", "expiration", "strike"]).to_csv(f, index=False)
    buf.clear()

def main():
    done_f = OUT / "_done.txt"; done = set(done_f.read_text().split()) if done_f.exists() else set()
    days = pd.bdate_range("2019-02-01", pd.Timestamp.now().normalize() - pd.Timedelta(days=1))
    days = days[days.dayofweek.isin([0, 2, 4])]                       # 1.1: chains exist Mon/Wed/Fri only
    errs = 0; buf = {}; n = 0
    for d in days:
        if time.time() - T0 > BUDGET or errs > 40: break
        for s in SYMS:
            key = f"{s}:{d:%Y-%m-%d}"
            if key in done: continue
            lo, hi = d + pd.Timedelta(days=7), d + pd.Timedelta(days=70)
            try:
                rows = q(f"SELECT * FROM option_chain WHERE date = '{d:%Y-%m-%d}' AND act_symbol = '{s}' AND expiration BETWEEN "
                         f"'{lo:%Y-%m-%d}' AND '{hi:%Y-%m-%d}' AND call_put = 'Put' AND delta BETWEEN -0.60 AND -0.02")
            except Exception as e:
                errs += 1; print(f"{key}: {str(e)[:100]}", flush=True); continue
            buf.setdefault((s, d.year), []).extend(rows); done.add(key); n += 1
        if n and n % 150 == 0:                                         # save progress every ~50 days
            flush(buf); done_f.write_text("\n".join(sorted(done)))
    flush(buf); done_f.write_text("\n".join(sorted(done)))
    print(f"symbol-days done {len(done)} (+{n} this run), errors {errs}", flush=True)

if __name__ == "__main__":
    main()
