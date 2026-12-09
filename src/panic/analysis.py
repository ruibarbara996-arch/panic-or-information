import numpy as np
import pandas as pd
from db import get_connection

def load_study():
    sql ="""
        SELECT ticker, date, z, abnormal, car_10, max_rev_10, info_8k
        FROM shocks
        WHERE excluded_reason IS NULL AND info_8k IS NOT NULL AND max_rev_10 IS NOT NULL
        ORDER BY date, ticker
"""
    with get_connection()as conn:
        rows= conn.execute(sql).fetchall()
    df = pd.DataFrame(rows, columns=['ticker', 'date', 'z','abnormal','car_10','max_rev_10','info_8k'])
    df['info_8k']=df['info_8k'].astype(bool)
    df['direction']=np.where(df['z']<0, 'drop','spike')
    df['abs_z']=df['z'].abs()
    df['reverted']=df['max_rev_10']>= 0.25 * df['abnormal'].abs()
    df['rev_10']= -np.sign(df['z'])*df['car_10']
    return df

if __name__=='__main__':
    from scipy import stats

    df=load_study()
    print('shocks:', len(df))

    df['abs_move_pct']=df['abnormal'].abs()*100
    print(df.groupby(['info_8k','direction'])[['abs_z','abs_move_pct']].mean().round(2))

    f = df.loc[~df['info_8k'], 'reverted'].astype(float)
    t = df.loc[df['info_8k'], 'reverted'].astype(float)
    print('share reverted: no 8-k', round(f.mean(), 3), '8-K', round(t.mean(),3))
    print(stats.ttest_ind(f,t,equal_var=False))

    df['size_bucket']= pd.cut(df['abs_z'], bins=[3,4,5,7,np.inf], right=False)
    by_size = df.groupby(['size_bucket','info_8k'], observed=True)['reverted'].agg(['count','mean'])
    print(by_size.round(3).unstack('info_8k'))