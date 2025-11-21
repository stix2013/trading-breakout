import pandas as pd
import numpy as np


def mark_pivots(
    df: pd.DataFrame, window: int, high_col="High", low_col="Low"
) -> pd.Series:
    """
    Vectorized replacement for `isPivot()`.

    Parameters
    ----------
    df        : DataFrame that contains OHLC columns.
    window    : int
        Number of bars to look *before* and *after* a candle.
        (Total span = 2*window + 1)
    high_col  : str, default 'High'
    low_col   : str,  default 'Low'

    Returns
    -------
    pd.Series (dtype=int)
        0 = not a pivot
        1 = pivot high
        2 = pivot low
        3 = both high & low  (flat bar inside a very tight range)
    """
    span = 2 * window + 1  # total length of the centred window

    # Rolling extrema, centred on each bar
    roll_max = df[high_col].rolling(span, center=True).max()
    roll_min = df[low_col].rolling(span, center=True).min()

    # Boolean masks (NaNs on the edges stay False)
    pivot_high = (df[high_col] >= roll_max) & roll_max.notna()
    pivot_low = (df[low_col] <= roll_min) & roll_min.notna()

    # Encode: 1 = high, 2 = low, 3 = both
    pivots = np.zeros(len(df), dtype=int)
    pivots[pivot_high] += 1
    pivots[pivot_low] += 2

    return pd.Series(pivots, index=df.index, name="isPivot")


def pointpos(x):
    if x["isPivot"] == 2:
        return x["Low"] - 1e-3
    elif x["isPivot"] == 1:
        return x["High"] + 1e-3
    else:
        return np.nan


def detect_structure(
    candle: int, backcandles: int, window: int, df: pd.DataFrame
) -> tuple[int, int | None]:
    """
    Return a signal only on the *first* candle that breaks the key level.

    2  -> bullish breakout (PH → PL₂ < PL₁ → first close > PH.High)
    1  -> bearish breakout (PL → PH₂ > PH₁ → first close < PL.Low)
    0  -> no pattern
    """
    # ----------------------------------------------------------- #
    # 0) History guard
    # ----------------------------------------------------------- #
    if candle - backcandles < 0:
        return 0, None

    prev_bar = candle - 1
    if prev_bar < 0:  # no previous bar to compare
        return 0, None

    # ----------------------------------------------------------- #
    # 1) Data slices
    # ----------------------------------------------------------- #
    # price_df = df.iloc[candle - backcandles : candle]        # exclude current
    close_now = df.loc[candle, "Close"]
    close_prev = df.loc[prev_bar, "Close"]

    # confirmed pivots: idx ≤ candle - window
    piv_df = df.iloc[candle - backcandles : candle - window + 1]

    # ----------------------------------------------------------- #
    # 2) Bullish side (PH → PL₂ → first break up)
    # ----------------------------------------------------------- #
    ph_df = piv_df[piv_df["isPivot"] == 1]
    if not ph_df.empty:
        ph_idx = ph_df.index[-1]
        ph_val = ph_df.loc[ph_idx, "High"]

        # ensure previous candle did NOT already break the level
        if close_now > ph_val and close_prev <= ph_val:
            pl_before = piv_df.loc[: ph_idx - 1]
            pl_before = pl_before[pl_before["isPivot"] == 2]

            pl_after = piv_df.loc[ph_idx + 1 :]
            pl_after = pl_after[pl_after["isPivot"] == 2]

            if not pl_before.empty and not pl_after.empty:
                pl1_val = pl_before.iloc[-1]["Low"]  # last PL before PH
                pl2_val = pl_after["Low"].min()  # any PL after PH

                if pl2_val < pl1_val:  # sweep condition
                    return 2, ph_idx

    # ----------------------------------------------------------- #
    # 3) Bearish side (PL → PH₂ → first break down)
    # ----------------------------------------------------------- #
    pl_df = piv_df[piv_df["isPivot"] == 2]
    if not pl_df.empty:
        pl_idx = pl_df.index[-1]
        pl_val = pl_df.loc[pl_idx, "Low"]

        if close_now < pl_val and close_prev >= pl_val:
            ph_before = piv_df.loc[: pl_idx - 1]
            ph_before = ph_before[ph_before["isPivot"] == 1]

            ph_after = piv_df.loc[pl_idx + 1 :]
            ph_after = ph_after[ph_after["isPivot"] == 1]

            if not ph_before.empty and not ph_after.empty:
                ph1_val = ph_before.iloc[-1]["High"]  # last PH before PL
                ph2_val = ph_after["High"].max()  # any PH after PL

                if ph2_val > ph1_val:
                    return 1, pl_idx

    # ----------------------------------------------------------- #
    return 0, None
