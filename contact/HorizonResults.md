# How many further steps require 23 bits?

The [protocol](HorizonPlan.md) considers every shared sequence of up to h unit steps. The two horizon columns give minimum / median / maximum over 16 sites. Horizon zero allows only the terminal query.

| Decoder | Output bits | 23 bits by h = 1 | First 23 bits | First 5,559,681 classes |
|---|---:|---:|---|---|
| neural | 8 | 6 | 1 / 3.5 / 46 | 19 / 31.0 / 101 |
| neural | 12 | 15 | 0 / 0.0 / 2 | 10 / 16.5 / 36 |
| analytic | 8 | 6 | 1 / 3.0 / 28 | 19 / 34.0 / 83 |
| analytic | 12 | 14 | 0 / 0.0 / 4 | 11 / 21.0 / 44 |
| base | 8 | 0 | 48 / 48.0 / 48 | 104 / 104.0 / 104 |
| base | 12 | 0 | 49 / 49.0 / 49 | 104 / 104.0 / 104 |

The eight-bit neural output missed the strict majority criterion (6 of 16).

A horizon counts unit changes in an invented model. It does not measure seconds, visual error or typical storage in a game.

Run `python contact/horizon_score.py` from the repository root.
