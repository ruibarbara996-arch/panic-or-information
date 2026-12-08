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