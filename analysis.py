import pandas as pd

MA_DAYS = [20, 50, 200]  # lengths of the moving averages, in trading days


def load_clean_data():
    """Load the stock prices and return a cleaned table."""
    df = pd.read_csv("data/all_stocks_5yr.csv")

    # Give the ticker column a clearer name
    df = df.rename(columns={"Name": "ticker"})

    # Turn the dates from text into real dates
    df["date"] = pd.to_datetime(df["date"])

    # LNT's close on this day was halved by mistake (17.87 instead of 35.74).
    # Its lowest price that day was 35.085, so 17.87 is impossible.
    wrong_price = (df["ticker"] == "LNT") & (df["date"] == "2016-05-19")
    df.loc[wrong_price, "close"] = 35.74

    # Put each stock's rows together, oldest first
    df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

    return df


def add_metrics(df, ma_days=MA_DAYS):
    """Add daily return, moving average and volatility columns."""
    df["daily_return"] = df.groupby("ticker")["close"].pct_change()

    for days in ma_days:
        df[f"ma_{days}"] = df.groupby("ticker")["close"].transform(
            lambda prices: prices.rolling(days).mean()
        )

    df["volatility_30"] = df.groupby("ticker")["daily_return"].transform(
        lambda returns: returns.rolling(30).std()
    )

    return df


def compare_growth(df, tickers, start, end):
    """Return each stock's growth since the first day they all have prices."""
    chosen = df[
        df["ticker"].isin(tickers)
        & (df["date"] >= pd.Timestamp(start))
        & (df["date"] <= pd.Timestamp(end))
    ]

    # One row per day, one column per stock
    prices = chosen.pivot(index="date", columns="ticker", values="close")
    prices = prices.reindex(columns=tickers)

    # Keep only the days when every stock has a price, so the start is fair
    prices = prices.dropna()

    if prices.empty:
        return prices

    return prices / prices.iloc[0] - 1


if __name__ == "__main__":
    df = load_clean_data()
    df = add_metrics(df)
    apple = df[df["ticker"] == "AAPL"]
    print(apple[["date", "close", "daily_return", "ma_50", "volatility_30"]].tail())


    print(df.head())
    print()
    print("Rows and columns:", df.shape)
    print("Date type:", df["date"].dtype)
    print()
    print("Missing values:")
    print(df.isna().sum())


