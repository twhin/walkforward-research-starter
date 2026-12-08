# Walk-forward research starter

An early offline prototype for checking chronological research windows and basic daily-close data quality. No broker credentials, orders or strategy recommendations are involved.

## Run

Requires Python 3.10 or newer. From this folder:

```sh
python -m unittest -v
python example.py
```

Windows are half-open indexes. Each test window immediately follows its training window; the last incomplete window is omitted. Overlapping test windows are possible if `step < test` and should not be treated as independent results. The demonstration uses a fixed moving-average rule with training history for warm-up. A signal at one close is assumed executed at the following close, with an explicit one-way cost and cash at the start and end of each fold. It does not select parameters or stitch fold equity curves. The assumed closing execution needs independent execution-price validation before any real application.

`validate_closes` detects non-positive or non-finite prices and non-increasing dates. It does not verify market calendars, missing sessions, corporate actions, source provenance, execution timing or costs. Passing these checks does not establish that a backtest is valid or profitable.

This prototype uses no real market or account data. Results from synthetic data are not investment performance. See [CONTRIBUTING.md](CONTRIBUTING.md) and the MIT [licence](LICENSE).
