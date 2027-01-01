# The dashboard: charts, dropdowns and everything the user sees.
# Calculations belong in analysis.py, not here.
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analysis import add_metrics, compare_growth, load_clean_data

COLORS = ["#2a78d6", "#eb6834", "#199e70"]  # blue, orange, green


@st.cache_data
def get_data():
    return add_metrics(load_clean_data())


def show_one_stock(df, tickers, start, end):
    """Show the price chart and summary numbers for one stock."""
    ticker = st.selectbox("Choose a stock", tickers, index=tickers.index("AAPL"))

    stock = df[
        (df["ticker"] == ticker)
        & (df["date"] >= pd.Timestamp(start))
        & (df["date"] <= pd.Timestamp(end))
    ]

    if len(stock) < 3:
        st.warning(f"Not enough data for {ticker} in this period. Try a longer one.")
        return

    # Summary numbers for the chosen period
    first_close = stock["close"].iloc[0]
    last_close = stock["close"].iloc[-1]
    change = last_close / first_close - 1
    volatility = stock["daily_return"].std()

    col1, col2, col3 = st.columns(3)
    col1.metric("Last closing price", f"${last_close:,.2f}")
    col2.metric("Change over period", f"{change:+.1%}")
    col3.metric("Daily volatility", f"{volatility:.2%}")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=stock["date"], y=stock["close"],
        name="Closing price", line=dict(color=COLORS[0], width=2),
    ))
    fig.add_trace(go.Scatter(
        x=stock["date"], y=stock["ma_50"],
        name="50-day average", line=dict(color=COLORS[1], width=2),
    ))
    fig.update_layout(
        title=f"{ticker} closing price",
        yaxis_title="Price (US dollars)",
        yaxis_tickprefix="$",
        hovermode="x unified",
    )
    st.plotly_chart(fig)

    volume_fig = go.Figure()
    volume_fig.add_trace(go.Bar(
        x=stock["date"], y=stock["volume"],
        name="Volume", marker=dict(color=COLORS[0], line=dict(width=0)),
    ))
    volume_fig.update_layout(
        title=f"{ticker} shares traded per day",
        yaxis_title="Shares",
        hovermode="x unified",
        height=300,
    )
    st.plotly_chart(volume_fig)


    with st.expander("See the data"):
        st.dataframe(stock)


def show_comparison(df, tickers, start, end):
    """Show the percentage growth of up to three stocks."""
    chosen = st.multiselect(
        "Choose up to 3 stocks",
        tickers,
        default=["AAPL", "AMZN", "MSFT"],
        max_selections=3,
    )

    if len(chosen) < 2:
        st.info("Choose at least 2 stocks to compare.")
        return

    growth = compare_growth(df, chosen, start, end)

    if len(growth) < 2:
        st.warning("These stocks don't share enough days in this period.")
        return

    first_shared = growth.index[0]
    last_shared = growth.index[-1]
    st.caption(f"Growth from {first_shared:%d %b %Y} to {last_shared:%d %b %Y}")

    # One summary number per stock
    for column, ticker in zip(st.columns(len(chosen)), chosen):
        column.metric(ticker, f"{growth[ticker].iloc[-1]:+.1%}")

    fig = go.Figure()
    for ticker, color in zip(chosen, COLORS):
        fig.add_trace(go.Scatter(
            x=growth.index, y=growth[ticker],
            name=ticker, line=dict(color=color, width=2),
        ))
    fig.update_layout(
        title="Growth compared",
        yaxis_title="Change since the start",
        yaxis_tickformat="+.0%",
        hovermode="x unified",
        showlegend=True,
    )
    fig.update_yaxes(hoverformat="+.1%")
    st.plotly_chart(fig)

    with st.expander("See the data"):
        st.dataframe(growth.style.format("{:+.1%}"))


st.title("Stock Market Dashboard")

df = get_data()

tickers = df["ticker"].unique().tolist()
first_day = df["date"].min().date()
last_day = df["date"].max().date()

# This period applies to both tabs
dates = st.date_input(
    "Choose a period",
    value=(first_day, last_day),
    min_value=first_day,
    max_value=last_day,
)

# While someone is still picking, there is only one date. Wait for the second.
if len(dates) != 2:
    st.info("Now choose an end date.")
    st.stop()

start, end = dates

one_stock_tab, compare_tab = st.tabs(["One stock", "Compare stocks"])

with one_stock_tab:
    show_one_stock(df, tickers, start, end)

with compare_tab:
    show_comparison(df, tickers, start, end)
