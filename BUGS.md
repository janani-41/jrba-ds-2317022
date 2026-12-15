# Bugs Fixed in `stats_utils.py`

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `pct_change` | Returns 20.0 instead of 25.0 for `pct_change(200, 250)` | Divided `(new - old)` by `new` instead of `old` | Changed `/ new` to `/ old` | Starter test `test_pct_change_uses_old_value` failed with 20.0 |
| 2 | `sample_std` | Returns population standard deviation (2.0) instead of sample standard deviation (2.138) | Divided variance sum by `len(values)` (`n`) instead of `len(values) - 1` (`n - 1`) | Changed denominator to `(len(values) - 1)` | Compared output against `numpy.std(values, ddof=1)` in pytest |
| 3 | `proportion_ci` | Lower confidence bound is negative (`-0.0111`) instead of `0.0289` | Computed `round(-z * se, 4)` without adding `p` | Changed `-z * se` to `p - z * se` | Checked `proportion_ci(48, 1200)` and saw lower bound `< 0` |
| 4 | `two_sided_p` | Returns one-sided p-value (`0.025` for `z=1.96`) and `0.9981` for negative `z=-2.896` | Computed `1 - NormalDist().cdf(z)` without `abs(z)` or multiplying by 2 | Changed formula to `2 * (1 - NormalDist().cdf(abs(z)))` | Tested `z=1.96` (expected `0.05`) and negative `z=-2.896` |
| 5 | `bonferroni` | Shrinks p-values (`p / k`) instead of adjusting upward, and never caps at 1.0 | Divided `p / k` instead of multiplying `p * k` | Changed to `min(1.0, p * k)` | Checked against `abtest.segment_report` Bonferroni values |
| 6 | `mape` | Raises `ZeroDivisionError` when any actual value is `0` | List comprehension divided by `abs(a)` without filtering `a != 0` | Added `if a != 0` filter in list comprehension | Tested `[100, 0, 200]` and hit traceback `ZeroDivisionError` |