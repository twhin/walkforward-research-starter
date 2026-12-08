# Walk-forward research starter

A small, dependency-free Python starter for testing chronological research windows. It demonstrates how a moving-average rule can use earlier prices for warm-up while scoring only later sessions, with a delayed execution assumption and explicit trading costs.

**Status: early educational prototype.** The example uses synthetic data. It is not a trading system, investment recommendation, or proof of strategy performance.

## What it does

- Splits a sequence into adjacent training and test windows.
- Checks daily closes for missing or mismatched input, invalid prices and dates that do not strictly increase.
- Runs a fixed long/cash moving-average example with one-session delayed execution and one-way costs.
- Includes offline unit tests, including a check that future price changes do not alter a completed fold.

## Quick start

Python 3.10 or later is required. No third-party packages or accounts are needed.

```bash
git clone https://github.com/twhin/walkforward-research-starter.git
cd walkforward-research-starter
python -m unittest -v
python example.py
```

On Windows, use `py` in place of `python` if needed. The example prints six 20-session folds using generated prices. Those returns are demonstrations, not real results.

## How the example works

Each fold starts with 60 training sessions and evaluates the following 20. The 30-session moving average is warmed up on earlier data. A signal calculated at a close is assumed to trade at the following close. Each fold starts and finishes in cash; the example charges 5 basis points on each position change.

This is a fixed-rule example: the training period does not select parameters. Folds are reported separately and are not stitched into a portfolio equity curve.

```python
from walkforward import folds, score_sma_fold

prices = [100.0 + i for i in range(100)]  # synthetic
fold = next(folds(len(prices), train=60, test=20))
result = score_sma_fold(prices, fold, window=30, cost_bps=5)
print(result["sessions"], result["return_pct"])
```

Ranges use zero-based, half-open indexes. Incomplete final windows are omitted. If `step < test`, test windows overlap; their results should not be treated as independent.

## Data and execution limitations

`validate_closes` checks basic shape, chronological order and positive finite prices. It does **not** verify exchange calendars, missing sessions, splits or dividends, data-source provenance or timestamp freshness. The scorer assumes execution at a closing price and does not model bid/ask spreads, liquidity, market impact, financing, taxes or broker fills. Realistic execution and independent data validation are required before using the method for real decisions.

## Ideas for contributors

- Add exchange-calendar-aware missing-session checks.
- Add a documented buy-and-hold benchmark with matching cost and timing assumptions.
- Add realistic execution models and tests for data revisions and corporate actions.

Please open an issue to discuss a change. See [CONTRIBUTING.md](CONTRIBUTING.md); use synthetic fixtures and do not share account data or credentials.

## Licence

[MIT](LICENSE).
