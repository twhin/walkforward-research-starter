"""Small, dependency-free helpers for chronological research experiments."""
from dataclasses import dataclass
from datetime import date
from math import isfinite
from typing import Sequence


@dataclass(frozen=True)
class Fold:
    train_start: int
    train_end: int
    test_start: int
    test_end: int


def folds(length: int, train: int, test: int, step: int | None = None):
    """Yield half-open, adjacent train/test ranges; no future bars are included."""
    step = test if step is None else step
    if any(type(v) is not int or v <= 0 for v in (length, train, test, step)):
        raise ValueError('length, train, test and step must be positive integers')
    for start in range(0, length - train - test + 1, step):
        end = start + train
        yield Fold(start, end, end, end + test)


def validate_closes(dates: Sequence[date], closes: Sequence[float]) -> list[str]:
    """Find basic data defects; this does not check exchange calendars or adjustments."""
    errors = []
    if len(dates) != len(closes) or not dates:
        return ['dates and closes must be nonempty and equal in length']
    for i, (day, price) in enumerate(zip(dates, closes)):
        if not isinstance(day, date):
            errors.append(f'row {i}: date required')
        elif i and isinstance(dates[i - 1], date) and day <= dates[i - 1]:
            errors.append(f'row {i}: dates must strictly increase')
        if isinstance(price, bool) or not isinstance(price, (float, int)) or not isfinite(price) or price <= 0:
            errors.append(f'row {i}: close must be finite and positive')
    return errors


def score_sma_fold(closes: Sequence[float], fold: Fold, window: int, cost_bps: float = 0.0) -> dict:
    """Score a long/cash SMA rule on a test window using previous-close signals.

    A signal after close i-2 is assumed executed at close i-1 and earns the
    close-to-close return to i. One-way
    transaction costs apply when exposure changes, including forced liquidation
    at the final close. Each fold starts and ends in cash.
    """
    if type(window) is not int or window <= 0:
        raise ValueError('window must be a positive integer')
    if not isinstance(cost_bps, (int, float)) or isinstance(cost_bps, bool) or not isfinite(cost_bps) or not 0 <= cost_bps < 10000:
        raise ValueError('cost_bps must be finite and between 0 and 10000')
    if not (0 <= fold.train_start < fold.train_end == fold.test_start < fold.test_end <= len(closes)):
        raise ValueError('invalid fold boundaries')
    if fold.train_end - fold.train_start < window + 1:
        raise ValueError('training window is too short for indicator warm-up')
    history = closes[fold.train_start:fold.test_end]
    if any(isinstance(p, bool) or not isinstance(p, (int, float)) or not isfinite(p) or p <= 0 for p in history):
        raise ValueError('prices must be finite positive numbers')
    equity = 1.0
    position = 0
    trades = 0
    cost = cost_bps / 10000
    for i in range(fold.test_start, fold.test_end):
        previous = closes[i - 1]
        signal_close = closes[i - 2]
        average = sum(closes[i-window-1:i-1]) / window
        new_position = int(signal_close > average)
        if new_position != position:
            equity *= 1 - cost
            trades += 1
        equity *= (closes[i] / previous) if new_position else 1
        position = new_position
    if position:
        equity *= 1 - cost
        trades += 1
    return {'sessions': fold.test_end - fold.test_start, 'ending_equity': equity,
            'return_pct': 100 * (equity - 1), 'transitions': trades}
