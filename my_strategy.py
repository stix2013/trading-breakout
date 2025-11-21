from backtesting import Strategy
import numpy as np

class MyStrategy(Strategy):
    mysize = 0.99
    
    atr_multiplier = 1.5  # Stop-loss distance = ATR * atr_multiplier.
    tp_sl_ratio    = 1  # Take profit = (ATR * atr_multiplier) * tp_sl_ratio.

    def init(self):
        # Access data columns directly from self.data
        # self.data is a wrapper, accessing attributes returns numpy arrays
        self.signal1 = self.I(lambda: self.data.breakout_signal)
        self.atr = self.I(lambda: self.data.ATR)
    
    def next(self):
        if self.position:
            return

        close_now = self.data.Close[-1]
        current_atr = self.atr[-1]

        if current_atr is None or np.isnan(current_atr):
            return

        sl_distance = current_atr * self.atr_multiplier
        tp_distance = sl_distance * self.tp_sl_ratio

        sig = self.signal1[-1]
        
        # Bullish breakout signal: enter a long trade.
        if sig == 2:
            entry_price = close_now
            sl_price = entry_price - sl_distance
            tp_price = entry_price + tp_distance
            self.buy(size=self.mysize, sl=sl_price, tp=tp_price)
        
        # Bearish breakout signal: enter a short trade.
        elif sig == 1:
            entry_price = close_now
            sl_price = entry_price + sl_distance
            tp_price = entry_price - tp_distance
            self.sell(size=self.mysize, sl=sl_price, tp=tp_price)
