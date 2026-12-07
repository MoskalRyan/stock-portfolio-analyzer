import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from matplotlib.figure import Figure
from datetime import datetime
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from database import add_stock, get_stock, get_stocks, remove_stock, update_stock
from market_data import verify_valid_stock_ticker
from portfolio import current_value, return_percent, cost_basis, return_, annualized_volatility, historical_portfolio_value, daily_portfolio_returns, sharpe_ratio, max_drwdown, portfolio_beta, portfolio_allocation

def validate_stock_entry(ticker, shares, date_purchased) -> str | None:
    cleaned_ticker = ticker.strip()
    cleaned_shares = shares.strip()
    cleaned_date_purchased = date_purchased.strip()

    result = verify_valid_stock_ticker(cleaned_ticker)
    if result == "Invalid Stock Ticker":
        return result

    try:
        float(cleaned_shares)
    except ValueError:
        return "Enter a valid amount of Shares"

    try:
        date = datetime.strptime(cleaned_date_purchased, "%m/%d/%Y")
    except ValueError:
        return "Enter a valid date"

    if len(cleaned_ticker) == 0 or not cleaned_ticker.isalpha():
        return "Enter a valid ticker"
    elif len(cleaned_shares) == 0:
        return "Shares are required"
    elif date.date() > datetime.today().date():
        return "Enter a valid date"
    else:
        return None

class Application:
    def __init__(self, root):
        self.root = root
        root.title("Stock Portfolio Tracker")
        root.geometry("700x500")
        root.update_idletasks()
        root.geometry(
            f"+{(root.winfo_screenwidth() - 700) // 2}"
            f"+{(root.winfo_screenheight() - 500) // 2}"
        )

        self.op_dataselecter_var = tk.StringVar()
        self.op_dataselecter_var.set("1D")

        self.lb_portolio_value = tk.Label(root, text="Portfolio Value", font=("Helvetica", 8, "underline"))
        self.lb_portolio_value.place(x=80, y=25, width=150, height=20)

        self.lb_annualized_volatility = tk.Label(root, text="Annualized Volatility", font=("Helvetica", 8, "underline"))
        self.lb_annualized_volatility.place(x=470, y=25, width=150, height=20)

        self.lb_total_return = tk.Label(root, text="Total Return", font=("Helvetica", 8, "underline"))
        self.lb_total_return.place(x=275, y=25, width=150, height=20)

        self.lb_value = tk.Label(root, text="$0.00", font=("Helvetica", 12, "bold"))
        self.lb_value.place(x=80, y=45, width=150, height=20)

        self.lb_return = tk.Label(root, text="$0.00", font=("Helvetica", 12, "bold"))
        self.lb_return.place(x=275, y=45, width=150, height=20)

        self.lb_volatility = tk.Label(root, text="0.00%", font=("Helvetica", 12, "bold"))
        self.lb_volatility.place(x=470, y=45, width=150, height=20)

        self.ch_portfolio = FigureCanvasTkAgg(Figure(figsize=(4.90, 1.60), dpi=100, layout="constrained"), master=root)
        self.ch_portfolio_axes = self.ch_portfolio.figure.add_subplot(111)
        self.ch_portfolio_axes.set_title("Portfolio Value Over Time")
        self.ch_portfolio.draw()
        self.ch_portfolio.get_tk_widget().place(x=10, y=80, width=680, height=160)

        self.bt_add = tk.Button(root, text="Add Stock", command=self.on_bt_add)
        self.bt_add.place(x=129, y=249, width=68, height=30)

        self.bt_risk = tk.Button(root, text="Analyze Risk", command=self.on_bt_risk)
        self.bt_risk.place(x=310, y=450, width=110, height=30)

        self.tr_Holdings = ttk.Treeview(root, columns=("col1", "col2", "col3", "col4", "col5"), show="headings")
        self.tr_Holdings.column("col1", width=5, minwidth=5, stretch=True)
        self.tr_Holdings.column("col2", width=5, minwidth=5, stretch=True)
        self.tr_Holdings.column("col3", width=5, minwidth=5, stretch=True)
        self.tr_Holdings.column("col4", width=5, minwidth=5, stretch=True)
        self.tr_Holdings.column("col5", width=5, minwidth=5, stretch=True)
        self.tr_Holdings.heading("col1", text="Stock")
        self.tr_Holdings.heading("col2", text="Shares")
        self.tr_Holdings.heading("col3", text="Value")
        self.tr_Holdings.heading("col4", text="Return")
        self.tr_Holdings.heading("col5", text="Return %")
        self.tr_Holdings.place(x=129, y=290, width=460, height=150)

        self.sb_holdings = tk.Scrollbar(root, orient="vertical")
        self.sb_holdings.place(x=589, y=290, width=20, height=150)

        self.bt_remove = tk.Button(root, text="Remove Stock", command=self.on_bt_remove)
        self.bt_remove.place(x=210, y=249, width=100, height=30)

        self.op_dataselecter = tk.OptionMenu(root, self.op_dataselecter_var, "1D", "5D", "1M", "6M", "YTD", "1Y", "5Y", "Max", command=lambda selection: self.update_chart())
        self.op_dataselecter.place(x=534, y=250, width=70, height=30)

        self.sb_holdings.config(command=self.tr_Holdings.yview)
        self.tr_Holdings.config(yscrollcommand=self.sb_holdings.set)
        self.load_stocks()
        self.auto_update()
        self.update_volatitlity()
        self.update_chart()

    def load_stocks(self):
        stocks = get_stocks()
        
        for stock in stocks:
            stock_id = stock[0]
            self.tr_Holdings.insert("", "end",iid=str(stock_id), values=stock[1:3:1])

    def on_bt_add(self):
        new_window = tk.Tk()
        new_window.title("Stock Entry")
        new_window.geometry("300x241")

        lb_ticker = tk.Label(new_window, text="Ticker:")
        lb_ticker.place(x=60, y=16, width=90, height=26)

        lb_shares = tk.Label(new_window, text="Shares:")
        lb_shares.place(x=60, y=68, width=90, height=26)

        lb_purchase_price = tk.Label(new_window, text="Purchase Price:")
        lb_purchase_price.place(x=20, y=117, width=110, height=30)

        lb_date_purchased = tk.Label(new_window, text="Date Purchased:")
        lb_date_purchased.place(x=20, y=167, width=110, height=30)


        en_ticker = tk.Entry(new_window)
        en_ticker.place(x=130, y=14, width=150, height=28)

        en_shares = tk.Entry(new_window)
        en_shares.place(x=130, y=67, width=150, height=28)

        en_purchase_price = tk.Entry(new_window)
        en_purchase_price.place(x=130, y=117, width=150, height=28)

        en_date_purchased = tk.Entry(new_window)
        en_date_purchased.place(x=130, y=167, width=150, height=28)

        def on_bt_enter():
            ticker = en_ticker.get()
            shares = en_shares.get()
            purchase_price = en_purchase_price.get()
            date_purchased = en_date_purchased.get()

            if validate_stock_entry(ticker, shares, date_purchased) is not None:
                return messagebox.showerror("Invalid Ticket", validate_stock_entry(ticker, shares, date_purchased))
            stock_id = add_stock(ticker, shares, purchase_price, date_purchased)
            

            value = current_value(shares, ticker)
            c_basis = cost_basis(shares, purchase_price)
            total_return = return_(c_basis, value)
            r_percent = return_percent(c_basis, value)
            self.tr_Holdings.insert("", "end", iid=str(stock_id), text=ticker, values=(ticker, shares, value, total_return, r_percent))
            self.update_valuation()
            self.update_volatitlity()
            self.update_chart()

            new_window.destroy()


        bt_enter = tk.Button(new_window, text="Enter", command=on_bt_enter)
        bt_enter.place(x=102, y=200, width=95, height=32)

    def update_valuation(self):
        stocks = get_stocks()
        portfolio_value = 0
        portfolio_cost_basis = 0


        for stock in stocks:
            stock_id, ticker, shares, purchase_price, purchase_date = stock
            value = current_value(shares, ticker)
            c_basis = cost_basis(shares, purchase_price)
            total_return = return_(c_basis, value)
            r_percent = return_percent(c_basis, value)

            self.tr_Holdings.item(str(stock_id), values=(ticker, shares, f"${value:,.2f}", f"${total_return:,.2f}", f"{r_percent}%"))
            portfolio_value += value
            portfolio_cost_basis += c_basis
        
        portfolio_return = portfolio_value - portfolio_cost_basis

        self.lb_value.config(text=f"${portfolio_value:,.2f}")
        self.lb_return.config(text=f"${portfolio_return:,.2f}")

    def auto_update(self):
        self.update_valuation()
        self.root.after(60000, self.auto_update)

    def update_volatitlity(self):
        stocks = get_stocks()

        try:
            volatility = annualized_volatility(stocks)
            self.lb_volatility.config(text=f"{volatility:.2%}")
        except Exception:
            self.lb_volatility.config(text="N/A")

    def update_chart(self):
        time_range = self.op_dataselecter_var.get()
        periods = {
            "1D": ("1d", "5m"),
            "5D": ("5d", "15m"),
            "1M": ("1mo", "1d"),
            "6M": ("6mo", "1d"),
            "YTD": ("ytd", "1d"),
            "1Y": ("1y", "1d"),
            "5Y": ("5y", "1wk"),
            "Max": ("max", "1mo")
        }

        period, interval = periods[time_range]
        stocks = get_stocks()

        try:
            values = historical_portfolio_value(stocks, period, interval)
            self.plot_ch_portfolio(values.index, values.values)
        except Exception:
            self.ch_portfolio_axes.clear()
            self.ch_portfolio_axes.set_title("Historical Data Unavailable")
            self.ch_portfolio.draw()

    def on_bt_risk(self):
        stocks = get_stocks()
        if not stocks:
            messagebox.showerror("Add stocks before analyzing risk.")
            return

        try:
            returns = daily_portfolio_returns(stocks)
            volatility = returns.std() * (252 ** 0.5)
            sharpe = sharpe_ratio(returns)
            drawdown = max_drwdown(returns)
            beta = portfolio_beta(returns)
        except Exception as e:
            messagebox.showerror("Risk Analysis Error", str(e))
            return

        risk_window = tk.Toplevel(self.root)
        risk_window.title("Portfolio Risk Analysis")
        risk_window.geometry("500x500")

        risk_window.transient(self.root)

        tk.Label(risk_window, text="Annulized Volatility").place(x=25, y=20, width=200)
        tk.Label(risk_window, text=f"{volatility:.2%}", font=("Helvetica", 14, "bold")).place(x=25, y=45, width=200)

        tk.Label(risk_window, text="Sharpe Ratio").place(x=275, y=20, width=200)
        tk.Label(risk_window, text=f"{sharpe:.2f}", font=("Helvetica", 14, "bold")).place(x=275, y=45, width=200)
        
        tk.Label(risk_window, text="Maximum Drawdown").place(x=25, y=85, width=200)
        tk.Label(risk_window, text=f"{drawdown:.2%}", font=("Helvetica", 14, "bold")).place(x=25, y=110, width=200)

        tk.Label(risk_window, text="Portfolio Beta").place(x=275, y=85, width=200)
        tk.Label(risk_window, text=f"{beta:.2f}", font=("Helvetica", 14, "bold")).place(x=275, y=110, width=200)

        allocation = portfolio_allocation(stocks)
        figure = Figure(figsize=(4.5,3), dpi=100, layout="constrained")
        pie_chart = figure.add_subplot(111)

        pie_chart.pie(allocation.values(), labels=allocation.keys(), autopct="%1.1f%%", startangle=90)
        pie_chart.set_title("Portfolio Allocation")

        canvas = FigureCanvasTkAgg(figure, master=risk_window)
        canvas.draw()
        canvas.get_tk_widget().place(x=25, y=150, width=450, height=300)

        tk.Button(risk_window, text="Close", command=risk_window.destroy).place(x=200, y=460, width=100, height=30)



    def on_bt_remove(self):
        selected_stock = self.tr_Holdings.selection()
        if selected_stock:
            stock_id = int(selected_stock[0])
            self.tr_Holdings.delete(selected_stock[0])
            remove_stock(stock_id)

            self.update_valuation()
            self.update_volatitlity()
            self.update_chart()


    def plot_ch_portfolio(self, x, y):
        """Redraw the chart from two equal-length sequences."""
        self.ch_portfolio_axes.clear()
        if self.op_dataselecter_var.get() == "5D":
            self.ch_portfolio_axes.plot(range(len(x)), y)

            ticks = []
            labels = []
            for i in range(len(x)):
                if i == 0 or x[i].date() != x[i-1].date():
                    ticks.append(i)
                    labels.append(x[i].strftime("%m/%d"))
            self.ch_portfolio_axes.set_xticks(ticks)
            self.ch_portfolio_axes.set_xticklabels(labels)
        elif self.op_dataselecter_var.get() == "1D":
            self.ch_portfolio_axes.plot(x, y)
            step = (len(x)-1) // 5
            ticks = x[::step][:6]
            self.ch_portfolio_axes.set_xticks(ticks)
            self.ch_portfolio_axes.set_xticklabels([date.strftime("%I:%M %p") for date  in ticks])
        else:
            self.ch_portfolio_axes.plot(x, y)
            if len(x) > 6:
                step = (len(x)-1) // 5
                self.ch_portfolio_axes.set_xticks(x[::step][:6])
        
        self.ch_portfolio_axes.tick_params(axis="x", labelsize=8)
        self.ch_portfolio_axes.set_title("Historical Value of Current Holdings")
        
        self.ch_portfolio.draw()