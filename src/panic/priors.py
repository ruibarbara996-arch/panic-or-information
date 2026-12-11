import bisect

import numpy as np
import pandas as pd
from events import load_filings, load_trading_days
from labels import event_day, is_informative
from model import posterior


def ordinary_8k_rate(filings, trading_days):
    """For each trading day: the share of covered ticker-days strictly BEFORE that day
    that had an informative 8-K. A ticker counts as covered from its first filing on."""
    informative = filings[filings['items'].apply(is_informative)]
    event_days = [event_day(x, trading_days) for x in informative['accepted_at']]
    hits = pd.DataFrame({'ticker': informative['ticker'].to_numpy(), 'date': event_days}).drop_duplicates()
    events_per_day = hits['date'].value_counts().reindex(trading_days, fill_value=0)

    first = filings.groupby('ticker')['accepted_at'].min().dt.date
    starts = np.zeros(len(trading_days) + 1)
    for f in first:
        starts[bisect.bisect_left(trading_days, f)] += 1
    covered_per_day = pd.Series(np.cumsum(starts[:-1]), index=trading_days)

    past_events = events_per_day.cumsum().shift(1)
    past_covered = covered_per_day.cumsum().shift(1)
    return past_events / past_covered


def prior_from_past(share_with_8k, ordinary_rate, p_given_informed=0.70, low=0.05, high=0.95):
    """Prior probability that a shock is informed, solving
    share = prior * p_given_informed + (1 - prior) * ordinary_rate. Kept between low and high."""
    raw = (share_with_8k - ordinary_rate) / (p_given_informed - ordinary_rate)
    return np.clip(raw, low, high)


def add_posterior(df, rate, p_given_informed=0.70, default_noise_rate=0.10,
                  default_prior=0.50, min_past=50):
    """df: kept, labelled shocks with columns date and info_8k.
    Every value uses only information from before the shock's date."""
    df = df.sort_values('date').copy()
    daily = df.groupby('date')['info_8k'].agg(['sum', 'count'])
    past_hits = daily['sum'].cumsum().shift(1)
    past_n = daily['count'].cumsum().shift(1)
    share = past_hits / past_n

    noise_rate = rate.reindex(daily.index).fillna(default_noise_rate)
    prior = prior_from_past(share, noise_rate, p_given_informed)
    prior = prior.where(past_n >= min_past, default_prior).fillna(default_prior)

    df['prior'] = df['date'].map(prior)
    df['noise_rate'] = df['date'].map(noise_rate)
    df['posterior'] = posterior(df['prior'].to_numpy(), p_given_informed,
                                df['noise_rate'].to_numpy(), df['info_8k'].to_numpy())
    return df


if __name__ == '__main__':
    from analysis import load_study

    rate = ordinary_8k_rate(load_filings(), load_trading_days())
    print('ordinary-day informative 8-K rate, latest:', round(rate.dropna().iloc[-1], 4))
    df = add_posterior(load_study(), rate)
    df['year'] = df['date'].map(lambda d: d.year)
    print(df.groupby(['year', 'info_8k'])['posterior'].mean().unstack().round(2))
    print(df[['prior', 'noise_rate', 'posterior']].describe().round(3))