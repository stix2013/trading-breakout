# Trading Breakout Strategy

This project implements a breakout trading strategy with liquidity sweeps, originally converted from a Jupyter Notebook.

## Features
- **Breakout Detection**: Identifies bullish and bearish breakouts based on pivot points and EMA alignment.
- **Backtesting**: Uses `backtesting.py` to simulate trades and optimize parameters.
- **Modular Design**: Strategy and helper functions are separated into distinct modules for better maintainability.

## Structure
- `BreakOut_Liquidity_Sweep.py`: Main entry point for running the strategy and backtest.
- `my_strategy.py`: Contains the `MyStrategy` class definition.
- `trading_utils/`: Package containing helper functions.
    - `indicators.py`: Technical indicators and pattern detection logic.
    - `plotting.py`: Visualization functions using Plotly.

## Usage

To run the backtest:

```bash
uv run BreakOut_Liquidity_Sweep.py
```

## Recent Changes
- Converted `BreakOut_Liquidity_Sweep.ipynb` to a Python script.
- Fixed `backtesting.py` buffer error by ensuring proper DatetimeIndex handling.
- Refactored `MyStrat` to `MyStrategy` in `my_strategy.py`.
- Moved helper functions to `trading_utils` package.

## Acknowledgements
- The original Jupyter Notebook for this strategy was sourced from this [YouTube video](https://youtu.be/lhrCz6t7rmQ?si=h7Wii1c1kVuYSJZ1).
