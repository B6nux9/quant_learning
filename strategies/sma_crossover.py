"""
Simple Moving Average (SMA) Crossover Strategy

This strategy generates buy signals when a fast SMA crosses above a slow SMA,
and sell signals when the fast SMA crosses below the slow SMA.
"""

import pandas as pd
import numpy as np
from .base import BaseStrategy


class SMAStrategy(BaseStrategy):
    """
    SMA Crossover Strategy

    Generates signals based on the crossover of two simple moving averages.

    Parameters:
        fast_period: Period for the fast moving average (default: 20)
        slow_period: Period for the slow moving average (default: 50)
    """

    def __init__(self, fast_period: int = 20, slow_period: int = 50):
        """
        Initialize the SMA Crossover Strategy.

        Args:
            fast_period: Number of periods for fast SMA
            slow_period: Number of periods for slow SMA
        """
        params = {
            'fast_period': fast_period,
            'slow_period': slow_period
        }
        super().__init__(name='SMA_Crossover', params=params)
        self.fast_period = fast_period
        self.slow_period = slow_period

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on SMA crossover.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            DataFrame with signals and additional columns:
                - fast_sma: Fast moving average
                - slow_sma: Slow moving average
                - signal: Trading signal (1=buy, -1=sell, 0=hold)
                - position: Current position (1=long, 0=no position)
        """
        df = data.copy()

        # Calculate moving averages
        df['fast_sma'] = df['Close'].rolling(window=self.fast_period).mean()
        df['slow_sma'] = df['Close'].rolling(window=self.slow_period).mean()

        # Generate signals
        df['signal'] = 0
        mask = df.index >= df.index[self.fast_period]
        df.loc[mask, 'signal'] = np.where(
            df.loc[mask, 'fast_sma'] > df.loc[mask, 'slow_sma'],
            1, 0
        )

        # Generate trading orders (difference in positions)
        df['position'] = df['signal'].diff()

        return df
