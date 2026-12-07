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

def daily_portfolio_returns(stocks):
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
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=tickers[0])

    prices = prices.reindex(columns=tickers).dropna()

    if len(prices) < 3:
        raise ValueError("Insufficient Data")

    daily_returns = prices.pct_change().dropna()
    shares = pd.Series(holdings)
    stock_values = prices.iloc[-1] * shares
    weights = stock_values / stock_values.sum()
    portfolio_returns = daily_returns.dot(weights)
    return portfolio_returns

def annualized_volatility(stocks):
    portfolio_returns = daily_portfolio_returns(stocks)
    return portfolio_returns.std() * np.sqrt(252)
    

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

def sharpe_ratio(portfolio_returns, risk_free_rate=0.04):
    annual_return = portfolio_returns.mean() * 252
    annual_volatitliy = portfolio_returns.std() * np.sqrt(252)

    if annual_volatitliy == 0:
        return float("nan")

    sharpe = (annual_return - risk_free_rate) / annual_volatitliy
    return sharpe

def max_drawdown(portfolio_returns):
    cumulative_returns = (1 + portfolio_returns).cumprod()
    cumulative_returns = pd.concat([pd.Series([1.0]), cumulative_returns], ignore_index=True)

    running_max = cumulative_returns.cummax()
    drawdowns = (cumulative_returns - running_max) / running_max
    return drawdowns.min()

def portfolio_beta(porfolio_returns):
    market_prices = get_historical_prices(["SPY"])

    if isinstance(market_prices, pd.DataFrame):
        market_prices = market_prices["SPY"]

    market_returns = market_prices.pct_change().dropna()
    combined_returns = pd.concat([porfolio_returns, market_returns], axis=1, join="inner").dropna()
    combined_returns.columns = ["Portfolio", "Market"]

    if len(combined_returns) < 2:
        raise ValueError("Overlapping market data")

    covariance = combined_returns["Portfolio"].cov(combined_returns["Market"])
    market_variance = combined_returns["Market"].var()

    if market_variance == 0:
        return float("nan")

    return covariance/market_variance

def portfolio_allocation(stocks):
    allocation = {}

    for stock in stocks:
        ticker = stock[1].strip().upper()
        shares = stock[2]
        value = current_value(shares, ticker)

        if ticker in allocation:
            allocation[ticker] += value
        else:
            allocation[ticker] = value

    return allocation