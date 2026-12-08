from bisect import bisect_left, bisect_right
from zoneinfo import ZoneInfo

def event_day(accepted_at, trading_days):
    """accepted_at: timezone-aware datetime. trading_days: sorted list of dates"""
    local = accepted_at.astimezone(ZoneInfo('America/New_York'))
    day = local.date()
    if local.hour >= 16:
        i = bisect_right(trading_days, day)
    else:
        i = bisect_left(trading_days, day)
    return trading_days[i] if i < len(trading_days) else None

ROUTINE_ITEMS = {'9.01','5.07','5.03'}

def is_informative(items):
    if not items:
        return False
    found ={i.strip() for i in items.split(',')}
    return bool(found-ROUTINE_ITEMS)