from market_data import get_current_price


def cost_basis(shares, purchase_price) -> float:
    return round(float(shares) * float(purchase_price), 2)

    
def current_value(shares, ticker) -> float:
    return round(float(shares) * get_current_price(ticker), 2)

def return_(c_basis, value) -> float:
    return round(value - c_basis, 2)

def return_percent(c_basis, value) -> float:
    return round((value - c_basis)/c_basis * 100, 2)

def update_value(portfolio):
    
