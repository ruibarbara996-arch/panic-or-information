import os
from dotenv import load_dotenv
from alpaca.trading.client import TradingClient

load_dotenv()

api_key = os.getenv("ALPACA_KEY")
api_secret = os.getenv("ALPACA_SECRET")

client = TradingClient(api_key, api_secret, paper=True)
account = client.get_account()

print(account.status)
print(account.buying_power)