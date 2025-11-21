import plotly.graph_objects as go


def plot_breakouts_with_candles(df, start_idx=None, end_idx=None):
    """
    Plots candlestick chart with breakout markers and pivot reference lines.

    Requirements in df:
    - 'Open', 'High', 'Low', 'Close'
    - 'breakout_signal' column (2 = bullish, 1 = bearish, 0 = no signal)
    - 'pivot_ref_idx' column (index of the pivot candle used for the breakout)
    """

    # Slice the DataFrame
    if start_idx is None:
        start_idx = df.index[0]
    if end_idx is None:
        end_idx = df.index[-1]
    dfpl = df.loc[start_idx:end_idx].copy()

    # Create figure
    fig = go.Figure()

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=dfpl.index,
            open=dfpl["Open"],
            high=dfpl["High"],
            low=dfpl["Low"],
            close=dfpl["Close"],
            name="Candles",
        )
    )

    # Loop through breakout signals
    for idx, row in dfpl.iterrows():
        signal = row.get("breakout_signal", 0)
        pivot_idx = row.get("pivot_ref_idx", None)

        if signal == 2 and pivot_idx in df.index:
            # Bullish breakout
            y_marker = row["Low"] - (row["High"] - row["Low"]) * 0.02
            fig.add_trace(
                go.Scatter(
                    x=[idx],
                    y=[y_marker],
                    mode="markers",
                    marker=dict(symbol="triangle-up", color="white", size=20),
                    name="Bullish Breakout",
                )
            )
            # Reference line from pivot high to current candle
            pivot_high = df.loc[pivot_idx, "High"]
            fig.add_shape(
                type="line",
                x0=pivot_idx,
                x1=idx,
                y0=pivot_high,
                y1=pivot_high,
                line=dict(color="purple", dash="dash"),
            )

        elif signal == 1 and pivot_idx in df.index:
            # Bearish breakout
            y_marker = row["High"] + (row["High"] - row["Low"]) * 0.02
            fig.add_trace(
                go.Scatter(
                    x=[idx],
                    y=[y_marker],
                    mode="markers",
                    marker=dict(symbol="triangle-down", color="white", size=20),
                    name="Bearish Breakout",
                )
            )
            # Reference line from pivot low to current candle
            pivot_low = df.loc[pivot_idx, "Low"]
            fig.add_shape(
                type="line",
                x0=pivot_idx,
                x1=idx,
                y0=pivot_low,
                y1=pivot_low,
                line=dict(color="purple", dash="dash"),
            )

    # Layout styling
    fig.update_layout(
        title="Candlestick Chart with Breakout Signals",
        width=1200,
        height=800,
        plot_bgcolor="black",
        paper_bgcolor="black",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=False),
    )

    fig.show()
