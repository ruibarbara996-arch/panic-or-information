# Model: informed versus noise shocks (written before testing)

## 1. What is hidden, what is observed

- **Hidden:** whether a shock is *informed* (the price move reflects real new information about the company and should stick) or *noise* (panic or overreaction with no new information, which should partly come back).
- **Observed for each shock:** its size (z-score and percent move), whether an informative 8-K was filed on the event day, the shock-day volume, and later, whether the price reverted (25% of the move recovered within 10 trading days).

## 2. The three numbers

| Symbol | Meaning | Value | Status |
|---|---|---|---|
| pi | Prior: share of shocks that are informed | 0.60 | Assumption |
| a | P(8-K \| informed) | 0.70 | Assumption |
| b | P(8-K \| noise) | 0.10 | Assumption, to be replaced by the measured rate of informative 8-Ks on ordinary days |

Check against the data: 46% of kept shocks have an informative 8-K. The model gives pi x a + (1 - pi) x b = 0.60 x 0.70 + 0.40 x 0.10 = 0.46. This is the only thing the three numbers must match. The data cannot pin down pi and a separately: other pairs fit the 46% equally well. This is stated as a limit, not hidden.

## 3. The posterior

By Bayes' rule: P(informed | evidence) = P(evidence | informed) x P(informed) / P(evidence), where P(evidence) adds up the two ways the evidence can happen.

Out of 1,000 imaginary shocks:

| | with 8-K | without 8-K | total |
|---|---|---|---|
| informed | 420 | 180 | 600 |
| noise | 40 | 360 | 400 |
| total | 460 | 540 | 1,000 |

- P(informed | 8-K) = 420 / 460 = **91.3%**
- P(informed | no 8-K) = 180 / 540 = **33.3%**

An 8-K moves the belief from 60% to 91%; no 8-K moves it down to 33%.

## 4. Expected reversal

Expected reversal = (1 - posterior) x size of the move. Only the noise part of a move is expected to come back, and the informed part is expected to stay. Example: for a 6% shock, an 8-K shock has an expected reversal of (1 - 0.913) x 6% = 0.5%, and a no-8-K shock (1 - 0.333) x 6% = 4.0%.

This is a simplification: it treats noise as fully reverting and informed moves as never reverting. Average cumulative returns in the event study showed continuation in every group, so the *levels* this formula gives are expected to overstate real reversal. The model is therefore judged on **ordering and on excess over chance**, not on predicted percentages.

## 5. Two predictions, written before testing

The finding that no-8-K shocks revert more than 8-K shocks was already seen in the event study, so it motivates the model but does not count as a prediction. The two predictions below use inputs not yet tested.

1. **Volume.** Among shocks without an informative 8-K, shocks with unusually high volume on the shock day (volume above 1.5 times its 20-day average) revert less often at the 25% bar than shocks with ordinary volume. Reason: heavy trading suggests information is being absorbed.
   - The model is wrong on this point if the size-adjusted gap (ordinary volume minus high volume) has a 95% interval, resampling dates, that includes zero or is negative, with at least 100 shocks in each group.
2. **Earnings.** Among shocks with an informative 8-K, those whose 8-K includes item 2.02 (results of operations, an earnings release) revert less often than those with other informative items. Reason: earnings are hard information.
   - The model is wrong on this point if the same interval includes zero or is negative, with at least 100 shocks in each group.

## 6. Known limits

- Two types only; real shocks are mixtures.
- The 8-K flag is a noisy proxy for information (news can arrive through other channels).
- Parameters are assumptions, not estimates; Task 3.2 replaces them with values estimated from the past only, at each date.