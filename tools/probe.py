# probe.py — build 1.0 (2026-12-29): one-off. Coverage of DoltHub post-no-preference/options for SPY/QQQ/IWM chains and our ETFs.
import requests, json
API = "https://www.dolthub.com/api/v1alpha1/post-no-preference/options/master"
def q(sql):
    try:
        j = requests.get(API, params={"q": sql}, timeout=150).json(); return j.get("rows") if "rows" in j else j.get("query_execution_message")
    except Exception as e: return str(e)
for d in ("2019-03-04", "2019-03-05", "2019-03-06", "2019-03-07", "2019-03-08", "2023-03-13", "2023-03-14", "2023-03-15", "2023-03-16", "2023-03-17", "2026-12-22", "2026-12-23"):
    for s in ("SPY", "QQQ", "IWM"):
        print(d, s, q(f"SELECT COUNT(*) n, COUNT(DISTINCT expiration) ne, MIN(expiration) e0, MAX(expiration) e1 FROM option_chain WHERE date='{d}' AND act_symbol='{s}'"), flush=True)
print("SPY 2023-03-15 expirations:", q("SELECT expiration, COUNT(*) n, SUM(call_put='Put') puts FROM option_chain WHERE date='2023-03-15' AND act_symbol='SPY' GROUP BY expiration"))
print("SPY 2023-03-15 sample puts:", q("SELECT * FROM option_chain WHERE date='2023-03-15' AND act_symbol='SPY' AND call_put='Put' LIMIT 5"))
etfs = "'QQQ','IWM','GLD','TLT','EEM','EFA','SMH','HYG','LQD','SLV','USO','IEF','TIP','VNQ','DBC','EWJ','EWZ','FXI','IWD','IWF','SHY'"
print("vol ETFs on 2024-11-11:", q(f"SELECT act_symbol FROM volatility_history WHERE date='2024-11-11' AND act_symbol IN ({etfs})"))
print("vol dates Mar 2023 SPY:", q("SELECT date FROM volatility_history WHERE date BETWEEN '2023-03-01' AND '2023-03-31' AND act_symbol='SPY'"))
print("chain dates Mar 2023 for SPY (per day):", [ (d, q(f"SELECT COUNT(*) n FROM option_chain WHERE date='{d}' AND act_symbol='SPY'")) for d in ("2023-03-20","2023-03-21","2023-03-22","2023-03-23","2023-03-24")])
