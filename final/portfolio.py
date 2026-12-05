from market_data import get_current_price
from database import get_stock

def cost_basis():
    ...

def current_value(shares, ticker) -> float:
    value = round(float(shares) * get_current_price(ticker), 2)
    return value

def return_percent():
    ...

print(current_value(12, "AAPL"))