import pandas as pd
from db import get_connection
from shocks import abnormal_returns, market_wide

def load_returns(ticker):
    with get_connection() as conn:
        rows= conn.execute (
            'SELECT date, log_return FROM returns '
            'WHERE ticker = %s AND log_return IS NOT NULL ORDER BY date',
            (ticker,),
        ).fetchall()
        df = pd.DataFrame(rows, columns=['date', 'r'])
        df['r']=df['r'].astype(float)
        return df


stock = load_returns('AAPL')
spy = load_returns('SPY').rename(columns={'r': 'm'})
df = stock.merge(spy, on='date')
out = abnormal_returns(df)
out['market_wide']= market_wide(out['m'])
shocks = out[(out['z'].abs() >=3) & (~out['market_wide'])]

shocks = out [out['z'].abs()>=3]
print('days:', len(out), 'shocks:', len(shocks))
print(shocks[['date', 'r', 'beta', 'z']].sort_values('z').to_string())