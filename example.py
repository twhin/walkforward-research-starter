"""An intentionally small synthetic example, not performance evidence."""
from walkforward import folds, score_sma_fold

prices = [100 + i * 0.1 + ((i % 9) - 4) * 0.25 for i in range(180)]
print('Synthetic demonstration; no real market data')
for number, fold in enumerate(folds(len(prices), train=60, test=20), 1):
    result = score_sma_fold(prices, fold, window=30, cost_bps=5)
    print(f"Fold {number}: {result['sessions']} test sessions; "
          f"return {result['return_pct']:.2f}%; transitions {result['transitions']}")
