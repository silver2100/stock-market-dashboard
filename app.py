# The dashboard: charts, dropdowns and everything the user sees.
# Calculations belong in analysis.py, not here.
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from analysis import MA_DAYS, add_metrics, compare_growth, load_clean_data

COLORS = ["#2a78d6", "#eb6834", "#199e70"]  # blue, orange, green
MA_COLORS = {20: "#199e70", 50: "#eb6834", 200: "#c2408f"}  # green, orange, pink
DOWN_COLOR = "#8a8a85"  # gray, for days when the price fell
CHART_HEIGHT = 450

# Period buttons, and how many months each one goes back
PERIODS = {"1M": 1, "6M": 6, "1Y": 12, "2Y": 24, "3Y": 36, "All": None}

# Use the full browser width, so two charts fit next to each other
st.set_page_config(page_title="Stock Market Dashboard", layout="wide")


@st.cache_data
def get_data(ma_days):
    # ma_days is an input so that changing the list also refreshes the cache
    return add_metrics(load_clean_data(), ma_days)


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

    # Chart controls
    style_col, average_col = st.columns(2)
    style = style_col.segmented_control(
        "Price chart style", ["Line", "Candlestick"], default="Line"
    )
    averages = average_col.pills(
        "Moving averages",
        MA_DAYS,
        default=[50],
        selection_mode="multi",
        format_func=lambda days: f"{days}-day",
    )

    # Price on the left, volume on the right
    price_col, volume_col = st.columns(2)

    fig = go.Figure()
    if style == "Candlestick":
        fig.add_trace(go.Candlestick(
            x=stock["date"],
            open=stock["open"], high=stock["high"],
            low=stock["low"], close=stock["close"],
            name="Price",
            increasing=dict(line=dict(color=COLORS[0], width=1)),
            decreasing=dict(line=dict(color=DOWN_COLOR, width=1)),
        ))
    else:
        fig.add_trace(go.Scatter(
            x=stock["date"], y=stock["close"],
            name="Closing price", line=dict(color=COLORS[0], width=2),
        ))
    for days in averages:
        fig.add_trace(go.Scatter(
            x=stock["date"], y=stock[f"ma_{days}"],
            name=f"{days}-day average",
            line=dict(
                color=MA_COLORS[days], width=2,
                dash="dash" if days == 200 else "solid",
            ),
        ))
    fig.update_layout(
        title=f"{ticker} price" if style == "Candlestick" else f"{ticker} closing price",
        yaxis_title="Price (US dollars)",
        yaxis_tickprefix="$",
        yaxis_hoverformat=",.2f",
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        height=CHART_HEIGHT,
        showlegend=True,
        legend=dict(orientation="h", yanchor="top", y=-0.12, x=0),
    )
    price_col.plotly_chart(fig)
    if style == "Candlestick":
        price_col.caption("Blue: closed higher than it opened. Gray: closed lower.")

    volume_fig = go.Figure()
    volume_fig.add_trace(go.Bar(
        x=stock["date"], y=stock["volume"],
        name="Volume", marker=dict(color=COLORS[0], line=dict(width=0)),
    ))
    volume_fig.update_layout(
        title=f"{ticker} shares traded per day",
        yaxis_title="Shares",
        hovermode="x unified",
        height=CHART_HEIGHT,
    )
    volume_col.plotly_chart(volume_fig)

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

df = get_data(MA_DAYS)

tickers = df["ticker"].unique().tolist()
first_day = df["date"].min().date()
last_day = df["date"].max().date()

# This period applies to both tabs
period = st.segmented_control("Choose a period", [*PERIODS, "Custom"], default="All")

if period == "Custom":
    dates = st.date_input(
        "Choose the dates",
        value=(first_day, last_day),
        min_value=first_day,
        max_value=last_day,
    )

    # While someone is still picking, there is only one date. Wait for the second.
    if len(dates) != 2:
        st.info("Now choose an end date.")
        st.stop()

    start, end = dates
else:
    # Count back from the last day in the data. Nothing selected means "All".
    months = PERIODS.get(period)
    end = last_day
    start = first_day
    if months:
        start = (pd.Timestamp(last_day) - pd.DateOffset(months=months)).date()

one_stock_tab, compare_tab = st.tabs(["One stock", "Compare stocks"])

with one_stock_tab:
    show_one_stock(df, tickers, start, end)

with compare_tab:
    show_comparison(df, tickers, start, end)
