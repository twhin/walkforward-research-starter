import unittest
from datetime import date
from walkforward import folds, validate_closes, score_sma_fold


class ResearchChecks(unittest.TestCase):
    def test_complete_windows_are_adjacent_and_bounded(self):
        result = list(folds(12, 5, 3))
        self.assertEqual([(x.train_start, x.train_end, x.test_start, x.test_end) for x in result],
                         [(0, 5, 5, 8), (3, 8, 8, 11)])

    def test_rejects_invalid_windows(self):
        for value in (0, -1, True):
            with self.assertRaises(ValueError):
                list(folds(12, 5, 3, value))

    def test_bad_prices_and_duplicate_dates_are_visible(self):
        issues = validate_closes([date(2026, 1, 2)] * 2, [100, float('nan')])
        self.assertEqual(len(issues), 2)
        self.assertEqual(validate_closes([date(2026, 1, 2)], [100]), [])

    def test_signal_is_from_previous_close_and_costs_are_charged(self):
        f = next(folds(5, 3, 2))
        result = score_sma_fold([1, 2, 3, 6, 12], f, 2, 100)
        self.assertAlmostEqual(result['ending_equity'], 4 * 0.99 * 0.99)
        self.assertEqual(result['transitions'], 2)
        self.assertEqual(result['sessions'], 2)

    def test_warmup_and_bad_prices_fail_closed(self):
        f = next(folds(5, 3, 2))
        with self.assertRaises(ValueError):
            score_sma_fold([1, 2, 3, 4, 5], f, 3)
        with self.assertRaises(ValueError):
            score_sma_fold([1, 2, 0, 4, 5], f, 2)

    def test_future_prices_do_not_change_completed_fold(self):
        f = next(folds(8, 3, 2))
        original = score_sma_fold([1, 2, 3, 4, 5, 6, 7, 8], f, 2)
        revised = score_sma_fold([1, 2, 3, 4, 5, 600, 700, 800], f, 2)
        self.assertEqual(original, revised)


if __name__ == '__main__':
    unittest.main()
