# PredictivA – Time-Series Forecasting Web Application

#### Video Demo: https://youtu.be/vTJ5Xb57VmA

## Description

PredictivA is a web-based time-series forecasting application developed as my CS50 final project.

It allows users to upload CSV files containing historical data, select the data they want to analyze, choose a forecasting method, and generate visual predictions for future values.

The goal of PredictivA is to make time-series forecasting accessible through a simple and user-friendly interface.

## Features

### 1. User Authentication
- User registration and login.
- Secure password hashing.
- Individual user accounts and data.

### 2. Dataset Management
- Upload CSV files.
- Preview uploaded datasets.
- Manage and delete datasets.

### 3. Forecast Generation

Users can:
- Select a dataset and numerical columns.
- Choose a date range or row range.
- Work with datasets that have or do not have date columns.
- Specify the forecast horizon.
- Select a forecasting method.

### 4. Forecasting Methods

PredictivA implements three forecasting methods:

#### Moving Average

Calculates the average of the most recent observations.

$$
\hat{Y}{t+1} = \frac{1}{n}\sum{i=0}^{n-1}Y_{t-i}
$$

#### Linear Regression

Uses a linear trend to predict future values.

Slope:

$$
a=\frac^(x_i-\bar)(y_i-\bar)}
^(x_i-\bar)^2}
$$

Prediction:

$$
\hat=\bar+a(x-\bar)
$$

#### Simple Exponential Smoothing

Assigns greater weight to more recent observations.

$$
S_t = \alpha Y_t + (1-\alpha)S_{t-1}
$$

The future forecast is:

hat{Y}_{t+h}=S_t

### 5. Data Visualization
- Interactive line charts using Chart.js.
- Historical and forecasted values displayed together.
- Multiple numerical columns displayed in one graph.

### 6. Forecast Management
- Save generated forecasts.
- View previously generated forecasts.
- Delete saved forecasts.

## Technologies Used

- **Python** – Main programming language and forecasting calculations.
- **Flask** – Backend web framework.
- **SQLite** – Database management.
- **CS50 SQL** – Database interaction.
- **Pandas** – CSV processing and data manipulation.
- **HTML and CSS** – Web page structure and styling.
- **Bootstrap** – Interface layout and components.
- **JavaScript** – Frontend functionality.
- **Chart.js** – Data visualization.
- **Werkzeug** – Password hashing and filename security.

## Project Structure

```text
final_project/
│
├── app.py
├── predictiva.db
├── requirements.txt
│
├── templates/
│   └── HTML templates
│
├── static/
│   ├── styles.css
│   └── images/
│
└── uploads/
    └── Uploaded CSV files
```

## Future Improvements

- Integration with external APIs to retrieve real-time datasets.
- Additional forecasting algorithms.
- More advanced forecasting evaluation and comparison.
- Additional data visualization options.

## Author

Developed as the final project for Harvard University's CS50x – Introduction to Computer Science.
Şevval Gündoğdu
