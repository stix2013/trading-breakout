import pandas as pd
import pandas_ta as ta
import numpy as np
from scipy import stats
from backtesting import Backtest
import seaborn as sns
import matplotlib.pyplot as plt
from my_strategy import MyStrategy
from trading_utils.indicators import mark_pivots, pointpos, detect_structure
from trading_utils.plotting import plot_breakouts_with_candles  # noqa: F401


# Helper functions moved to trading_utils package


# Global df for Strategy to access (Backtesting.py limitation or usage pattern)
# df = None  <-- No longer needed as MyStrategy uses self.data

# def SIGNAL(): <-- No longer needed
#     return df.breakout_signal

# class MyStrat(Strategy): ... <-- Removed, moved to my_strategy.py

if __name__ == "__main__":
    # Load the data
    df = pd.read_csv("EURUSD_Candlestick_1_Hour_BID_04.05.2003-15.04.2023.csv")
    df = df[df["Volume"] != 0]
    df.reset_index(drop=True, inplace=True)

    df["RSI"] = ta.rsi(df.Close, length=12)
    df["EMA"] = ta.ema(df.Close, length=150)
    df["ATR"] = ta.atr(df.High, df.Low, df.Close, length=14)

    # Signal Logic
    backcandles = 15
    win = backcandles + 1

    above = (np.minimum(df["Open"], df["Close"]) > df["EMA"]).astype(int)
    below = (np.maximum(df["Open"], df["Close"]) < df["EMA"]).astype(int)

    # Rolling “all‑true” test with a fast sum
    upt = above.rolling(win, min_periods=win).sum() == win
    dnt = below.rolling(win, min_periods=win).sum() == win

    signal = np.zeros(len(df), dtype=int)
    signal[upt & dnt] = 3  # (theoretically rare / flat on EMA)
    signal[upt & ~dnt] = 2  # all‑above window
    signal[dnt & ~upt] = 1  # all‑below window

    df["EMASignal"] = signal

    # Pivots
    window = 7
    df["isPivot"] = mark_pivots(df, window)
    df["pointpos"] = df.apply(lambda row: pointpos(row), axis=1)

    # Plotting snippet from notebook (commented out or optional)
    # dfpl = df[300:450]
    # fig = go.Figure(...)
    # fig.show()

    # Breakout Signal Detection
    df["breakout_signal"] = 0
    df["pivot_ref_idx"] = None

    start_index = 0
    end_index = len(df)

    print("Detecting structure...")

    # Using tqdm for progress bar
    # for candle in tqdm(range(start_index, end_index)):
    for candle in range(start_index, end_index):
        # Note: detect_structure needs df passed to it or available globally.
        # I modified the function signature to accept df.
        signal_val, ref_idx = detect_structure(candle, backcandles=40, window=5, df=df)
        df.at[candle, "breakout_signal"] = signal_val
        df.at[candle, "pivot_ref_idx"] = ref_idx

    # Filter signals based on EMA alignment
    df["breakout_signal"] = df.apply(
        lambda row: row["breakout_signal"]
        if row["EMASignal"] == row["breakout_signal"]
        else 0,
        axis=1,
    )

    # Display some results
    print(df[df["breakout_signal"] != 0].head(50))

    # Plotting breakouts (optional, maybe interactive)
    # plot_breakouts_with_candles(df)

    # Backtesting
    print("Starting Backtest...")

    # Parse 'Gmt time' to datetime and set as index to avoid buffer errors in backtesting optimization
    # We do this HERE, after signal generation is done using integer index.
    df["Gmt time"] = pd.to_datetime(df["Gmt time"], format="%d.%m.%Y %H:%M:%S.%f")
    df.set_index("Gmt time", inplace=True)

    bt = Backtest(
        df,
        MyStrategy,
        cash=10000,
        margin=1 / 1,
        commission=0.000,
    )

    # Optimize
    print("Optimizing...")
    try:
        stats, heatmap = bt.optimize(
            atr_multiplier=np.arange(0.5, 5.1, 0.5).tolist(),
            tp_sl_ratio=np.arange(0.5, 5.1, 0.5).tolist(),
            maximize="Return [%]",
            return_heatmap=True,
        )
        print(stats)

        # Heatmap
        heatmap_df = heatmap.unstack()
        plt.figure(figsize=(10, 8))
        sns.heatmap(heatmap_df, annot=True, cmap="viridis", fmt=".0f")
        plt.show()

    except Exception as e:
        print(f"Optimization failed: {e}")
        print("Running single backtest instead...")
        stats = bt.run()
        print(stats)

    bt.plot()
