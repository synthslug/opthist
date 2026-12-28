# opthist — option-chain history for research

Public data only: SPY / QQQ / IWM put chains (7-70 days to expiry, delta -0.60 to -0.02) for every trading day since 2019-02,
pulled from DoltHub's public `post-no-preference/options` database by `scripts/dolt_puts.py` (build 1.0) on GitHub Actions.
Used for put-selling backtests.

Also `scripts/dolt_vol.py` (build 1.0): daily implied/historical volatility since 2019-02 for 39 ETFs (`data/volatility_history.csv.gz`).
