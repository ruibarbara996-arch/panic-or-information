The Panic or Information program is a live US-market tool that checks if stock spikes or drops are overreactions when correlated with market news and overall sentiment.

This aplication wa built with the intention to act place longs or shorts in intraday movements.

The pool of tickers is compose of the 100 large US companies across different sectors of the USA economy

Note: On retrieving data from Alpaca API, there weren't any news coming out from GOOGL, therefore we tested for GOOG and retrive news data from Alphabet

news only from 29 April 2026, GOOGL excluded in favour of GOOG, five tickers with late 8-K coverage (BLK, XOM, AVGO, LIN, DIS), survivorship bias, and "no news" or "no filing" as a noisy label

## Definitions (fixed before looking at results)

- **Abnormal return:** stock log return minus beta × SPY log return, with beta estimated over the previous 60 trading days, ending the day before the day tested.
- **Shock:** |z-score of the abnormal return| ≥ 3, both directions, reported separately.
- **Market-wide day:** SPY's return beyond ±2 standard deviations of its previous 60 days; shocks on these days are excluded.
- **Reverted:** at least 25% of the shock's cumulative abnormal log return is recovered within 10 trading days.

- **Information (8-K label):** an 8-K whose event day (after-close filings count for the next trading day) is the shock day, and which has at least one item that is not routine. Routine items: 9.01 (exhibits only), 5.07 (shareholder vote results), 5.03 (bylaw amendments). Sensitivity checks later: a window of ±1 trading day, and a stricter list of items.

46% of the 3,485 labellable shocks (3,539 kept) have a same-day informative 8-K; 54% do not. 54 shocks fall before their ticker's 8-K coverage starts.

	drops	spikes
no 8-K (f)	66.2%	61.9%
8-K (t)	49.9%	55.4%

- **Primary question:** is the share of reverted shocks (see "Reverted" above) different between shocks with an informative 8-K (`info_8k = true`) and without (`false`)? All kept shocks pooled, drops and spikes together. Everything else (drops vs spikes, 1/5/10/20-day averages) is secondary.
- **Limit of the t-test:** it treats every shock as independent, but they are not. Shocks cluster on the same dates and in the same stocks, so the t-test looks more confident than it should. The bootstrap by date (Task 2.7, next step) corrects this, so the t-test p-value is not final.

## Results so far (primary question)

Among 3,478 kept shocks (|z| >= 3, market-wide days removed, 8-K label known, full 10-day window), 64.4% of shocks without an informative same-day 8-K reverted (25% of the shock recovered within 10 trading days), against 52.7% with one. 8-K shocks are larger (average |z| about 5.6 vs 3.9), and larger shocks revert less, so the fair comparison is within size buckets: the size-adjusted gap is 7.2 percentage points (95% interval 3.4 to 10.9, resampling whole dates).

Caveats: "no 8-K" is a noisy label for "no information"; there is no baseline from ordinary days yet; average cumulative abnormal returns show continuation, not reversal, in every group.

The gap is robust to the recovery threshold: 7.2 points at 25%, 8.0 at 50% and 7.4 at 75% (all intervals above zero). These are the same price paths checked three ways, not independent confirmations.


![Share of shocks that reverted, by size and 8-K status](results/reverted_by_size.png)
At every shock size, shocks without an informative same-day 8-K were more likely to recover at least a quarter of their move within 10 days than shocks with one (about 7 percentage points, 95% interval 3 to 11). Both kinds often touched that level and on average neither had moved back by day 10, so this is a difference in degree, not reversal versus no reversal.

### Baseline: is reversal above chance?

For each shock we asked how often an ordinary 10-day path reaches the same recovery bar (231,488 ordinary days with |z| < 2 and no market-wide move, measured in units of that day's sigma), then compared. At the 25% bar, shocks without an informative 8-K reverted 64.4% against 58.4% expected by chance (excess 6.0 points, 95% interval 3.6 to 8.5); shocks with an informative 8-K reverted 52.7% against 50.2% (excess 2.5 points, interval 0.1 to 5.0). The excess for no-8-K shocks grows with the bar (8.9 points at 50%, 10.1 at 75%); for 8-K shocks it stays at 2 to 3 points.

Caveat: volatility is higher after a shock than on ordinary days, so chance is probably understated and the excess overstated. The intervals reflect sampling only.

**Harsher baseline.** Using near-shock days (2 <= |z| < 3, 8,616 days, higher volatility) as the baseline, the excess for no-8-K shocks falls to 2.5 points at the 25% bar (95% interval 0.0 to 4.9), 3.1 at 50% (0.7 to 5.7) and 4.3 at 75% (1.9 to 6.7); for 8-K shocks it is slightly negative (-2.0, -2.5, -2.2). Reading: the true chance level lies between the two baselines. The difference between the two groups is robust; the claim that no-8-K shocks revert more than chance is modest and depends on the baseline, and is clearest at larger recoveries.

### Average reversal after a shock (percentage points, positive = price moved back)

| group | n | 1 day | 5 days | 10 days | 20 days |
|---|---|---|---|---|---|
| no 8-K, drop | 1,083 | -0.20 | -0.34 | -0.13 | -0.16 |
| no 8-K, spike | 781 | -0.13 | -0.19 | -0.13 | -0.27 |
| 8-K, drop | 782 | -0.20 | -0.35 | -0.35 | -0.48 |
| 8-K, spike | 826 | -0.07 | -0.18 | -0.22 | -0.34 |

On average there is continuation, not reversal, in every group; the reversal result above is about how often a recovery level is touched, not where the price ends.

### Deviations and limits

- Beta uses a 60-day window (the roadmap suggests 250). It is noisy (AAPL ranged from 0.24 to 1.7); a 120-day window is a planned sensitivity check.
- The news label is not attached to shocks: the Alpaca news archive starts 2026-04-29, so almost no shocks could use it. The 8-K label is the main label.

**March 2020.** Between 2020-02-20 and 2020-04-30 the |z| >= 3 rule produced 406 candidate shocks. 361 (89%) were removed as market-wide (270 because SPY itself moved by more than 2 standard deviations, 91 because more than 10% of the 100 stocks were shocked on the same day) and 45 were kept.