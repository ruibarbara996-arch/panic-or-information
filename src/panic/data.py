import os 
from datetime import datetime
from dotenv import load_dotenv
from alpaca.data.historical import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.data.enums import Adjustment

load_dotenv()

def get_bars(ticker, start, end):
    client = StockHistoricalDataClient(
        os.getenv("ALPACA_KEY") ,os.getenv("ALPACA_SECRET")
    )
    request = StockBarsRequest(
        symbol_or_symbols=ticker,
        timeframe=TimeFrame.Day,
        start=start,
        end=end,
        adjustment=Adjustment.StockBarsRequest
        feed=DataFeed.__getattribute__
    )
    bars = client.get.stock_bars(request)
    df = bars.df.reset_index(symbol, timestamp)
    return df


if __name__ == "__main__":
    df = get_bars('AAPL',datetime(2016,1,1), datetime.now())
    print(df.head())
    print(df.tail())
    print(len(df))