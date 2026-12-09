import os 
from datetime import datetime, timezone
from dotenv import load_dotenv
from alpaca.data.historical.news import NewsClient
from alpaca.data.requests import NewsRequest

load_dotenv()

client = NewsClient(os.getenv("ALPACA_KEY"), os.getenv("ALPACA_SECRET"))

months = [datetime(2026, m, 1, tzinfo=timezone.utc) for m in range (1,12)]
months.append(datetime(2026, 12,3, tzinfo=timezone.utc))

for month in (5,6):
    start=datetime(2026,month,1, tzinfo=timezone.utc)
    end=datetime(2026, month+1,1, tzinfo=timezone.utc )
    request= NewsRequest(symbols='AAPL', start=start, end=end)
    news = client.get_news(request)                     
    print(start.date(), '->', len(news.data['news']), 'articles', '| next page:', news.next_page_token)
    