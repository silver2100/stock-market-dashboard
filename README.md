# Stock Market Analytics Dashboard

A beginner project that explores US stock prices using Python, pandas,
Plotly and Streamlit.

**[Open the live dashboard](https://stock-market-dashboard-lxwehpospqpwdyralaberv.streamlit.app)**

## What it does

- **One stock:** shows the price and daily volume side by side, with the last
  price, change over the period and daily volatility
- **Chart controls:** switch between a line and candlesticks, and turn the 20,
  50 and 200-day averages on or off
- **Compare stocks:** shows the percentage growth of two or three stocks from
  the same starting day
- **Period picker:** limits both views to the last 1 month, 6 months, 1 year or
  3 years of the data, or to dates you choose

## Run it

From the project folder, install the libraries (first time only):

    python -m pip install -r requirements.txt

Then start the dashboard:

    python -m streamlit run app.py

It opens at http://localhost:8501. Press Ctrl + C in the terminal to stop it.

## Files

- `app.py`: displays the dashboard
- `analysis.py`: loads, cleans and calculates
- `requirements.txt`: the libraries this project uses
- `data/all_stocks_5yr.csv`: the original data, never edited

## Data

Daily prices for 505 US stocks, from 8 February 2013 to 7 February 2018.

- One price is corrected when the data loads: LNT's close on 19 May 2016 is
  changed from 17.87 to 35.74. The original was below that day's lowest price
  and looks like it was halved by mistake.
- 11 rows have missing open, high or low prices. They are kept because their
  closing prices are present.
- 35 stocks have a shorter history than the others.

## Limitations

- The data is historical and does not update.
- Growth is based on price only and does not include dividends.
- Company splits, such as eBay and PayPal in July 2015, can look like losses.
- This is a learning project, not financial advice.
