# opthist — option-chain history for research

Public data only: SPY put chains (7-70 days to expiry, delta -0.60 to -0.02) on Mondays, Wednesdays and Fridays since mid-2019
(the only coverage the source has; QQQ/IWM are not in it),
pulled from DoltHub's public `post-no-preference/options` database by `scripts/dolt_puts.py` (build 1.1) on GitHub Actions.
Used for put-selling backtests.

Also `scripts/dolt_vol.py` (build 1.0): daily implied/historical volatility since 2019-02 for 39 ETFs (`data/volatility_history.csv.gz`).
