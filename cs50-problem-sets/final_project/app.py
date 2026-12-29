from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
import pandas as pd
import uuid
import os
import json

app = Flask(__name__)

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

db = SQL("sqlite:///predictiva.db")

@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "GET":
        return render_template("login.html")
    else:
         # Ensure username was submitted
        if not request.form.get("username").strip():
            return provide("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password").strip():
            return provide("must provide password", 403)

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return panic("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")


@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "GET":
        return render_template("register.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not username.strip() or not password.strip() or not confirmation.strip():
            return fill("Please fill the requiered areas.")
        elif password != confirmation:
            return panic("The password doesn't match")
        names = db.execute("SELECT username FROM users")
        for name in names:
            if name["username"] == username:
                return panic("The username is already exist.")
        db.execute("INSERT INTO users (username, hash) VALUES(?, ?)", username, generate_password_hash(password))
        return redirect("/")

@app.route("/")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")
    username = db.execute("SELECT username FROM users WHERE id = ?", session["user_id"])[0]["username"]
    datasetc = db.execute("SELECT COUNT(*) FROM datasets WHERE user_id = ?", session["user_id"])[0]["COUNT(*)"]
    forecastc = db.execute("SELECT COUNT(*) FROM forecasts WHERE user_id = ?", session["user_id"])[0]["COUNT(*)"]
    name = db.execute("SELECT name FROM forecasts WHERE user_id = ? ORDER BY id DESC LIMIT 1", session["user_id"])
    dates = db.execute("SELECT horizontal_dates FROM forecasts WHERE user_id = ? ORDER BY id DESC LIMIT 1", session["user_id"])
    chart_dataset = db.execute("SELECT chart_dataset FROM forecasts WHERE user_id = ? ORDER BY id DESC LIMIT 1", session["user_id"])

    if name and dates and chart_dataset:
        name = name[0]["name"]
        dates = json.loads(dates[0]["horizontal_dates"])
        chart_dataset = json.loads(chart_dataset[0]["chart_dataset"])

    return render_template("dashboard.html", username=username, datasetc=datasetc, forecastc=forecastc, name=name, dates=dates, chart_dataset=chart_dataset)


@app.route("/datasets", methods=["GET", "POST"])
def datasets():
    if request.method == "GET":
        files = db.execute("SELECT * FROM datasets WHERE user_id = ?", session["user_id"])
        csvdata = {}
        for file in files:
            # df is my Pandas DataFrame, which contains the CSV data.
            df = pd.read_csv(file["filepath"])
            #index=False tells Pandas not to include the index column in the HTML table.
            csvdata[file["id"]] = df.to_html(index=False)

        return render_template("datasets.html", files=files, csvdata=csvdata)
    else:
        dataset_id = request.form.get("dataset_id")
        if dataset_id:
            db.execute("DELETE FROM datasets WHERE id = ? AND user_id = ?", dataset_id, session["user_id"])
            return redirect("/datasets")
        else:
            file = request.files["csvfile"]
            if not file:
                return fill("Please upload a file")
            elif not file.filename.endswith(".csv"):
                return panic("You need to select a .csv file")
            filename = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{filename}"
            filepath = os.path.join("uploads", unique_name)
            file.save(filepath)

            db.execute("INSERT INTO datasets (user_id, filename, filepath, upload_date) VALUES(?, ? , ? , CURRENT_TIMESTAMP)",
                    session["user_id"], filename, filepath)
            files = db.execute("SELECT * FROM datasets WHERE user_id = ?", session["user_id"])
            # df is my Pandas DataFrame, which contains the CSV data.
            csvdata = {}
            for file in files:
                df = pd.read_csv(file["filepath"])
                csvdata[file["id"]] = df.to_html(index=False)

            return render_template("datasets.html", files=files, csvdata=csvdata)


@app.route("/forecasts", methods=["GET","POST"])
def forecasts():
    if request.method == "GET":
        files = db.execute("Select * FROM datasets WHERE user_id = ?", session["user_id"])
        return render_template("forecast.html",files=files)
    else:
        action = request.form.get("action")
        if action == "load":
            dataset = request.form.get("dataset")
            if not dataset:
                return panic("Must select a dataset")
            filepath = db.execute("SELECT filepath FROM datasets WHERE user_id = ? AND id = ?", session["user_id"], dataset)[0]["filepath"]
            if not filepath:
                return panic("Dataset not found")
            df = pd.read_csv(filepath)
            columns = df.columns.tolist()
            return render_template("forecast.html", columns=columns, dataset=dataset)
        elif action == "continue":
            date_column = request.form.get("columns")
            dataset = request.form.get("dataset")
            filepath = db.execute("SELECT filepath FROM datasets WHERE user_id = ? AND id = ?", session["user_id"], dataset)[0]["filepath"]
            if not filepath:
                return panic("Dataset not found")
            df = pd.read_csv(filepath)
            columns = df.columns.tolist()
            if date_column == "no-date":
                return render_template("generate.html", date_column=date_column, columns=columns, dataset=dataset)
            try:
                df[date_column] = pd.to_datetime(df[date_column], format="mixed", errors="raise")
            except(ValueError, TypeError):
                return render_template("askDate.html", date_column=date_column, columns=columns, dataset=dataset)
            return render_template("generate.html", date_column=date_column, columns=columns, dataset=dataset)
        elif action == "data_confirm":
            dataset = request.form.get("dataset")
            filepath = db.execute("SELECT filepath FROM datasets WHERE user_id = ? AND id = ?", session["user_id"], dataset)[0]["filepath"]
            if not filepath:
                return panic("Dataset not found")
            df = pd.read_csv(filepath)
            columns = df.columns.tolist()
            data_format = request.form.get("data_format")
            date_column = request.form.get("date_column")
            try:
                df[date_column] = pd.to_datetime(df[date_column], format=data_format, errors="raise")
            except(ValueError, TypeError):
                return unfortunately("We are not able to extract data from your file. Would you like generate a forecast graph without date information?")
            return render_template("generate.html", date_column=date_column, columns=columns, dataset=dataset)
        elif action == "generate":
            dataset = request.form.get("dataset")
            filepath = db.execute("SELECT filepath FROM datasets WHERE user_id = ? AND id = ?", session["user_id"], dataset)[0]["filepath"]
            if not filepath:
                return panic("Dataset not found")
            df = pd.read_csv(filepath)
            date_column = request.form.get("date_column")
            columns = request.form.getlist("columns")
            rows = request.form.get("rows")
            if date_column == "no-date":
                df = no_date(rows, df)
                if df.empty:
                    return fill("Please fill the required areas with valid inputs")
            else:
                df[date_column] = pd.to_datetime(df[date_column])
                df = date(rows, df, df[date_column])
                if df.empty:
                    return panic("Must give valid inputs")

                df = df.sort_values(by=date_column)
            horizon = request.form.get("horizon")
            if not horizon:
                return fill("Must select forecast horizon")
            if horizon == "custom":
                horizon = request.form.get("custom_horizon")
                if not horizon or not horizon.isnumeric() or int(horizon) < 1:
                    return panic("Must enter a valid horizon")

            horizon = int(horizon)

            forecast_name = request.form.get("forecast_name")
            if not forecast_name.strip():
                return fill("Please provide a name for the forecast graph")

            for column in columns:
                df[column] = pd.to_numeric(df[column], errors="coerce")

                if df[column].isna().any():
                    return panic(f"Column {column} contains missing or invalid values.")

            method = request.form.get("forcastingMethod")
            if not method:
                return provide("Please provide a forecasting method")

            if method == "Moving Average":
                value = request.form.get("movingWindow")
                if value and value.isnumeric() and int(value) > 0:
                    value = int(value)
                else:
                    value = 3
                forecasted = moving_average(df, columns, horizon, value)

            elif method == "Linear Regression":
                    if date_column == "no-date":
                        x = list(range(len(df)))
                        future_x = []
                        for i in range (1, horizon +1):
                            future_x.append(x[-1] + i)
                    else:
                        x = (df[date_column] - df[date_column].iloc[0]).dt.days.tolist()
                        frequency = pd.infer_freq(df[date_column])
                        future_dates = pd.date_range(start=df[date_column].iloc[-1], periods=horizon + 1, freq=frequency)[1:]
                        future_x = (future_dates - df[date_column].iloc[0]).days.tolist()
                    forecasted = linear_regression(x, future_x, df, horizon, columns)

            elif method == "Exponential Smoothing":
                value = request.form.get("movingWindow")
                if value and float(value) < 1 and float(value) > 0:
                    value = float(value)
                else:
                    value = 0.3

                forecasted = exponential_smoothing(df, columns, horizon, value)

            if len(forecasted) == 0:
                return unfortunately("The data couldn't forecasted.")

            # Information calculations to convert the data to chart
            if date_column == "no-date":
                # horizontal_rows
                horizontal_dates, chart_dataset = RowsToChart(df, columns, forecasted, horizon)
            else:
                horizontal_dates, chart_dataset = DateToChart(df[date_column], df, horizon, columns, forecasted)

            # json.dumbs() converts Python lists and dictionaries into strings and  I need strings to pass them to SQLite
            horizontal_dates_json = json.dumps(horizontal_dates)
            chart_dataset_json = json.dumps(chart_dataset)

            db.execute("INSERT INTO forecasts (user_id, dataset_id, name, method, horizon, horizontal_dates, chart_dataset) VALUES(?, ?, ?, ?, ?, ?, ?)",
                        session["user_id"], dataset, forecast_name, method, horizon, horizontal_dates_json, chart_dataset_json)

            return render_template("forecast_result.html", dates=horizontal_dates, chart_dataset=chart_dataset, name=forecast_name)

@app.route("/Forecast-Results", methods=["GET","POST"])
def results():

    if request.method == "GET":
        forecasts = db.execute("SELECT id, name, horizontal_dates, chart_dataset FROM forecasts WHERE user_id = ?", session["user_id"])

        # json.loads is the opposite of json.dumps. It converts json to python lists or dictionaries
        for forecast in forecasts:
            forecast["horizontal_dates"] = json.loads(forecast["horizontal_dates"])
            forecast["chart_dataset"] = json.loads(forecast["chart_dataset"])

        return render_template("result.html", forecasts=forecasts)

    else:
        forecast_id = request.form.get("forecast_id")
        if forecast_id:
            db.execute("DELETE FROM forecasts WHERE id = ?", forecast_id)

        return redirect("/Forecast-Results")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/login")

def no_date(rows, df):
    if rows == "custom":
        starting = request.form.get("start_row")
        ending = request.form.get("end_row")
        if not starting or not ending:
            return {}
        starting = int(starting)
        ending = int(ending)
        if starting < 1 or ending < 1 or ending > len(df) or starting > len(df):
            return {}
        df = df.iloc[starting-1:ending]
    else:
        if rows == None:
            return {}
        elif rows != "all-rows":
            rows = int(rows)
            df = df.iloc[len(df)-1-rows:len(df)]
    return df

def date(rows, df, date_column):
    if rows == "custom":
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")
        if not start_date or not end_date:
            return {}
        start_date = pd.to_datetime(start_date)
        end_date = pd.to_datetime(end_date)
        if start_date > date_column.iloc[-1] or end_date > date_column.iloc[-1] or start_date > end_date:
            return {}
        df = df[(date_column >= start_date) & (date_column <= end_date)]
    else:
        if not rows:
            return {}
        if rows != "all-data":
            rows = int(rows)
            end_date = date_column.max()
            df = df[(date_column >= (end_date - pd.DateOffset(months=rows))) & (date_column <= end_date)]

    return df
def RowsToChart(df ,columns, forecasted, horizon):

    # from 1 to length of the data frame + horizon
    horizontal_rows = list(range(1, len(df) + 1 + horizon))
    chart_dataset = []

    for column in columns:
        historical_chart = []
        forecast_chart = []
        for data in df[column]:
            historical_chart.append(float(data))
            forecast_chart.append(None)

        forecast_chart[-1] = float(df[column].iloc[-1])

        for data in forecasted[column]:
            historical_chart.append(None)
            forecast_chart.append(float(data))

        chart_dataset.append({"label": column + " (Historical)", # ** Sales historical
                                        "data": historical_chart,
                                        "type": "historical"})

        chart_dataset.append({"label": column + " (Forecast)", # -- Sales forecast
                                        "data": forecast_chart,
                                        "type": "forecast"})
    return horizontal_rows, chart_dataset

def DateToChart(date_column, df, horizon, columns, forecasted):
    # let panda to detect the frequency
    frequency = pd.infer_freq(date_column)
            # take median and assume that it is the frequency
    if frequency == None:
        # .diff() -> substracts each date from the prvious date and .dropna() -> removes the first empty result
        differences = date_column.diff().dropna()
        median_difference = differences.median()
        frequency = median_difference

    future_dates = pd.date_range(start=date_column.iloc[-1], periods=horizon + 1, freq=frequency)[1:]

    # ignore_index=True for removing the previous indexes and letting panda to create a new (proper) one
    horizontal_dates = pd.concat([date_column, pd.Series(future_dates)], ignore_index=True)

    # .astype(str) converts the data values to strings.
    horizontal_dates = horizontal_dates.astype(str).tolist()

    # A list that include dictionaries for the all charts that the user requested.
    chart_dataset = []

    for column in columns:
        historical_chart = []
        forecast_chart = []
        for data in df[column]:
            historical_chart.append(float(data))
            forecast_chart.append(None)
        forecast_chart[-1] = float(df[column].iloc[-1])
        for data in forecasted[column]:
            historical_chart.append(None)
            forecast_chart.append(float(data))

        chart_dataset.append({"label": column + " (Historical)", # ** Sales historical
                                "data": historical_chart,
                                "type": "historical"})

        chart_dataset.append({"label": column + " (Forecast)", # -- Sales forecast
                                "data": forecast_chart,
                                "type": "forecast"})
    return horizontal_dates, chart_dataset

def moving_average(df, columns, horizon, value):

    forecasted = {}
    for column in columns:
        forecasted[column] = list(df[column])
        for i in range(horizon):
            averages = sum(forecasted[column][-value:])/value
            forecasted[column].append(averages)
        forecasted[column] = forecasted[column][-horizon:]
    return forecasted

def linear_regression(x, future_x, df, horizon, columns):
    # forecast = ax + b
    forecasted = {}
    # slope(a) = (y2 - y1) / (x2 - x1)
    average_x = sum(x) / len(x)
    for column in columns:
        forecasted[column] = []
        average_y = sum(df[column]) / len(df[column])
        numerator = sum((x[i] - average_x) * (df[column].iloc[i] - average_y) for i in range(len(x)))
        denominator = sum((x[i] - average_x)*(x[i] - average_x) for i in range(len(x)))
        a = numerator / denominator
        if denominator == 0:
            return {}
        b =  average_y - a*average_x
        for i in range(horizon):
            forecasted[column].append((a * future_x[i]) + b)

    return forecasted

def exponential_smoothing(df, columns, horizon, value):
    forecasted ={}
    for column in columns:
        forecasted[column] = []
        smoothed_value = df[column].iloc[0]
        forecasted[column].append(smoothed_value)
        to = len(df[column])
        for i in range(1, to):
            current_value = df[column].iloc[i]
            smoothing = (value * current_value) + ((1 - value) * smoothed_value)
            smoothed_value = smoothing
            forecasted[column].append(smoothed_value)
        for i in range(horizon):
            forecasted[column].append(smoothed_value)

    return forecasted

def panic(message, code=400):
    return render_template("panic.html", top=code, bottom=message, code=code)

def fill(message, code=400):
    return render_template("fill.html", top=code, bottom=message, code=code)

def provide(message, code=400):
    return render_template("provide.html", top=code, bottom=message, code=code)

def unfortunately(message, code=400):
    return render_template("unfortunately.html", top=code, bottom=message, code=code)
