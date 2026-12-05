import yfinance as yf
from datetime import timedelta, datetime
import requests


def verify_valid_stock_ticker(ticker):
    try:
        stock = yf.Ticker(ticker)
        stock_history = stock.history(period="1d")
        if stock_history.empty:
            return "Invalid Stock Ticker"
        return "Success"
    except Exception:
        return "Invalid Stock Ticker"
    

def get_current_price(ticker):
    stock = yf.Ticker(ticker)
    data = stock.info.get("regularMarketPrice")
    return data

print(verify_valid_stock_ticker("AAPL"))
print(verify_valid_stock_ticker("asfjklasdfkl"))
