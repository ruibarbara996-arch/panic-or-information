def daily_returns (closes):
    return [today/yesterday-1 for yesterday, today in zip(closes, closes[1:])]