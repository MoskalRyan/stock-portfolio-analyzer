import numpy as np
import pandas as pd
from market_data import get_current_price, get_historical_prices


def cost_basis(shares, purchase_price) -> float:
    return round(float(shares) * float(purchase_price), 2)

    
def current_value(shares, ticker) -> float:
    return round(float(shares) * get_current_price(ticker), 2)

def return_(c_basis, value) -> float:
    return round(value - c_basis, 2)

def return_percent(c_basis, value) -> float:
    return round((value - c_basis)/c_basis * 100, 2)

def annualized_volatility(stocks):
    holdings = {}
    for stock in stocks:
        ticker = stock[1].strip().upper()
        shares = float(stock[2])

        if ticker in holdings:
            holdings[ticker] += shares
        else:
            holdings[ticker] = shares

    tickers = list(holdings.keys())
    prices = get_historical_prices(tickers)

    if prices.empty:
        raise ValueError("No historical prices")
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])
    prices = prices.reindex(columns=tickers).dropna()

    if len(prices) < 3:
        raise ValueError("Insufficient historical price data")

    daily_returns = prices.pct_change().dropna()
    shares = pd.Series(holdings)
    stock_values = prices.iloc[-1] * shares
    total_value = stock_values.sum()

    if total_value <= 0:
        raise ValueError("Invalid portfolio value")

    weights = stock_values / total_value
    portfolio_returns = daily_returns.dot(weights)
    daily_volatitliy = portfolio_returns.std()
    annual_volatility = daily_volatitliy * np.sqrt(252)
    
    return float(annual_volatility)

def historical_portfolio_value(stocks, period, interval):
    holdings = {}
    for stock in stocks:
        ticker = stock[1].strip().upper()
        shares = float(stock[2])

        if ticker in holdings:
            holdings[ticker] += shares
        else:
            holdings[ticker] = shares

    tickers = list(holdings.keys())
    prices = get_historical_prices(tickers, period=period, interval=interval)

    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    if prices.empty:
        raise ValueError("No Historical Prices")

    shares = pd.Series(holdings)
    stock_values = prices * shares
    portfolio_values = stock_values.sum(axis=1)
    return portfolio_values