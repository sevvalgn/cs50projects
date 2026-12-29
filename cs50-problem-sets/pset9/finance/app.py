import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]
    sharesdb = db.execute("SELECT * FROM shares WHERE owner_id = ?", user_id)
    stocks = []
    shares = []
    currentprice = []
    totalValue = []
    for row in sharesdb:
        stocks.append(row["stock"])
        shares.append(row["share"])
        currentprice.append(lookup(row["symbol"])["price"])
        totalValue.append(lookup(row["symbol"])["price"] * row["share"])
    balance = db.execute("SELECT cash FROM users WHERE id = ?", user_id)[0]["cash"]
    assets = sum(totalValue) + balance
    return render_template("index.html", stocks=stocks, shares=shares,
                            currentprice=currentprice, totalValue=totalValue, balance=balance, assets=assets)

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "GET":
        return render_template("buy.html")
    else:
        stock = request.form.get("symbol")
        try:
            shares = int(request.form.get("shares"))
        except (ValueError, TypeError):
            return apology("Shares must ba a whole number")
        current = lookup(stock)
        user_id = session["user_id"]
        cash = db.execute("SELECT cash FROM users WHERE id =  ?", user_id)[0]["cash"]
        if not stock or not shares:
            return apology("You need to provide information")
        elif shares < 1 :
            return apology("The share can not be less than 1")
        elif not lookup(stock):
            return apology("There is no avaliable company.")
        elif (current["price"] * shares) > cash:
            return apology("insufficient balance")
        if not db.execute("SELECT id FROM shares WHERE owner_id = ? AND stock = ?", user_id, current["name"]):
            db.execute("INSERT INTO shares(owner_id, symbol, stock, share) VALUES(?, ?, ?, ?)",
                                user_id, current["symbol"], current["name"], shares)
        else:
            db.execute("UPDATE shares SET share = share + ? WHERE owner_id = ? AND stock = ?",
                       shares, user_id, current["name"])
    db.execute("UPDATE users SET cash = cash - ? WHERE id = ?", (current["price"] * shares), user_id)
    db.execute("INSERT INTO history(user_id, symbol, transaction_type, purchase_amount, shares, date_time) VALUES(?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
               user_id, stock, "bought", (current["price"] * shares), shares)
    return redirect("/")

@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    purchase_history = db.execute("SELECT * FROM history WHERE user_id = ?", session["user_id"])
    return render_template("history.html",histories=purchase_history)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "GET":
        return render_template("quote.html")
    else:
        symbol = request.form.get("symbol")
        if not symbol:
            return apology("Please enter a stock symbol")
        elif not lookup(symbol):
                    return apology("There is no avaliable company.")
        json = lookup(symbol)
        return render_template("quoted.html",name=json["name"], price=json["price"], symbol=json["symbol"])

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "GET":
        return render_template("register.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")
        passwordAgain = request.form.get("confirmation")
        if not username or not password or not passwordAgain:
            return apology("Please fill the requiered areas.")
        elif password != passwordAgain:
            return apology("The password doesn't match.")
        names = db.execute("SELECT username FROM users")
        for name in names:
            if name["username"] == username:
                return apology("The username is already exist.")
        db.execute("INSERT INTO users (username, hash) VALUES(?, ?)", username, generate_password_hash(password))
        return redirect("/")

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    if request.method == "GET":
        symbols = db.execute("SELECT symbol FROM shares WHERE owner_id = ?", session["user_id"])
        return render_template("sell.html", symbols=symbols)
    else:
        symbol = request.form.get("symbol")
        user_id = session["user_id"]
        isValid = False
        dbsymbols = db.execute("SELECT symbol FROM shares WHERE owner_id= ?", user_id)
        for dbsymbol in dbsymbols:
            if dbsymbol["symbol"] == symbol:
                isValid = True
        if not isValid:
            return apology("Please provide a company symbol")
        share = int(request.form.get("shares"))
        dbshare = db.execute("SELECT share FROM shares WHERE symbol = ? AND owner_id = ?", symbol, user_id)[0]["share"]
        if not symbol or not share:
            return apology("Please provide information")
        elif not lookup(symbol) or not db.execute("SELECT symbol FROM shares WHERE owner_id = ?", user_id):
            return apology("Invalid company")
        elif share < 1:
            return apology("The share can not be less than 1")
        elif share > dbshare:
            return apology("insufficient share")

        db.execute("UPDATE shares SET share = share - ? WHERE symbol = ? AND owner_id = ?", share, symbol, user_id)
        json = lookup(symbol)
        current_price = json["price"]
        db.execute("UPDATE users SET cash = cash + ? WHERE id = ?", (share * current_price), session["user_id"])
        if db.execute("SELECT share FROM shares WHERE symbol = ? AND owner_id = ?", symbol, user_id)[0]["share"] == 0:
            db.execute("DELETE FROM shares WHERE owner_id = ? AND symbol = ?", user_id, symbol)
    db.execute("INSERT INTO history(user_id, symbol, transaction_type, purchase_amount, shares, date_time) VALUES(?, ?, ?, ?, ?, CURRENT_TIMESTAMP)",
                    user_id, symbol, "sold", (lookup(symbol)["price"] * share), share)
    return redirect("/")
