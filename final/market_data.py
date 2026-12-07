import yfinance as yf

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

def get_historical_prices(tickers, period="1y", interval="1d"):
    data = yf.download(tickers=tickers, period=period, interval=interval, auto_adjust=True, progress=False)
    return data["Close"]


