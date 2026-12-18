# Panic or Information?

Do big one-day stock moves reflect new information, or panic that partly reverses? This project tests it on about 100 large US stocks from 2016 to 2026, using SEC 8-K filings as the "information" signal.

## Result

- **Shocks with no 8-K reverted more often than shocks with an 8-K.** Reversion is defined below. Within size buckets, the gap (no 8-K minus 8-K) is **7.2 points** (95% interval 3.4 to 10.9) at the main threshold, and 8.0 and 7.4 at the stricter ones.
- **It holds over time.** Both halves of the sample are positive (8.3 and 5.6 points), and 10 of 11 calendar years have a positive estimate. Yearly intervals alone all include zero.
- **The edge over chance is modest and depends on the baseline.** Against ordinary calm days, no-8-K shocks reverted 6.0 points more than chance and 8-K shocks 2.5 more. Against the harsher baseline of near-shock days, that falls to 2.5 and -2.0.
- **This is not a trading edge.** Average returns after a shock *continue* in the shock's direction in every group (for example, -0.20, -0.34, -0.13 and -0.16 percentage points at 1, 5, 10 and 20 days for no-8-K drops). Reverting often is not the same as making money.
- **The model adds little.** A Bayesian "informed vs noise" model ranks shocks with an AUC of 0.559, a size-only model 0.576, and a logistic regression on all inputs 0.592. Size explains most of what the model captures. My two pre-written predictions (high volume reverts less; earnings reverts less) were not supported.

## Definitions

- **Abnormal return:** a stock's daily log return minus its beta times SPY's return. Beta is estimated on the previous 60 trading days only.
- **Shock:** a day with |z| >= 3, where z is the abnormal return divided by the stock's own prior volatility (rolling standard deviation of abnormal returns, using earlier days only).
- **Market-wide days are removed:** days when SPY moved 2 sigma or more, or when more than 10% of the 100 stocks were shocked on the same date. In March 2020, 45 of 406 candidates were kept.
- **8-K label:** an informative 8-K accepted before 16:00 New York time counts for that day; accepted at or after 16:00 counts for the next trading day. Routine items (9.01, 5.07, 5.03) don't count as informative.
- **Reverted:** within 10 trading days, the shock is reversed by at least 25% of its size at some point. 50% and 75% are reported as checks.

## Data

Free sources only: daily prices (Alpaca, split- and dividend-adjusted), SEC EDGAR 8-K filings, stored in Postgres (Docker). After exclusions the main sample is 3,478 shocks on 1,503 dates: 1,868 with no 8-K, 1,610 with one. Of the 1,610, 1,445 (90%) are earnings releases, so the "information" group is mostly earnings.

## Method

1. **Event study** (`src/panic/events.py`, `shocks.py`): shocks, exclusions, forward cumulative abnormal returns, maximum reversal.
2. **Comparison** (`analysis.py`): size-adjusted gap between no-8-K and 8-K shocks, with intervals from resampling whole dates (shocks cluster in time, so a plain t-test overstates precision).
3. **Baseline** (`baseline.py`): what share of ordinary calm days would "revert" by the same bar.
4. **Model** (`model.py`, `priors.py`, `docs/model.md`): informed vs noise posterior, estimated from the past only.
5. **Features and walk-forward test** (`features.py`, `walk_forward.py`): each year scored by a model trained on earlier years only.
6. **Forward log** (`freeze.py`, `forward.py`): the model was frozen (git tag `model-v1`) and new shocks are logged with its predictions, outcomes filled in after 10 trading days.

## Forward log

Only shocks dated 14 Dec 2026 or later are logged, and only while their next-day return doesn't exist yet. If a day is missed, those shocks are skipped, not logged late. At about 320 shocks a year, the log needs roughly a year before it can say anything. The rule for "useful" was fixed in advance: after 300 completed shocks, the full model's AUC minus the size-only AUC must have a 95% interval above zero.

## Limits

- "No 8-K" is a noisy label for "no information": news, analyst notes or macro events can move a stock without an 8-K.
- The stock list is fixed, so survivorship bias is possible and untested.
- Deviations from the original plan: a 60-day beta, and news headlines are not used in the label.
- Not done: AWS deployment, Streamlit dashboard, 120-day beta check, alternative 8-K windows.
- Adjusted prices can shift slightly after dividends, so the forward log's stored values can differ marginally from recomputed ones.

## How to run

Needs Docker Desktop, Python 3.9+, and a free Alpaca **paper** account. Put the keys in `.env` (it is gitignored).

```bash
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
docker compose up -d
PYTHONPATH=src/panic python -c "from db import init_db; init_db()"
PYTHONPATH=src/panic python src/panic/run_all.py        # load data and compute shocks
PYTHONPATH=src/panic python src/panic/analysis.py       # main comparison
PYTHONPATH=src/panic python src/panic/walk_forward.py   # model comparison
python -m pytest -q --ignore=tests/test_filings.py      # test_filings needs the database
```