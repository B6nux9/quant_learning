"""
Mean Reversion Strategy

This strategy assumes that prices will revert to their mean over time.
It generates buy signals when price is below a lower band (oversold)
and sell signals when price is above an upper band (overbought).
"""

import pandas as pd
import numpy as np
from .base import BaseStrategy


class MeanReversionStrategy(BaseStrategy):
    """
    Mean Reversion Strategy using Bollinger Bands

    Generates signals when price crosses Bollinger Bands, indicating
    potential mean reversion opportunities.

    Parameters:
        period: Period for moving average (default: 20)
        std_dev: Number of standard deviations for bands (default: 2)
    """

    def __init__(self, period: int = 20, std_dev: float = 2.0):
        """
        Initialize the Mean Reversion Strategy.

        Args:
            period: Number of periods for moving average
            std_dev: Number of standard deviations for bands
        """
        params = {
            'period': period,
            'std_dev': std_dev
        }
        super().__init__(name='Mean_Reversion', params=params)
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on Bollinger Bands.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            DataFrame with signals and additional columns:
                - middle_band: Moving average
                - upper_band: Upper Bollinger Band
                - lower_band: Lower Bollinger Band
                - signal: Trading signal (1=buy when oversold, -1=sell when overbought, 0=hold)
                - position: Current position
        """
        df = data.copy()

        # Calculate Bollinger Bands
        df['middle_band'] = df['Close'].rolling(window=self.period).mean()
        df['std'] = df['Close'].rolling(window=self.period).std()
        df['upper_band'] = df['middle_band'] + (self.std_dev * df['std'])
        df['lower_band'] = df['middle_band'] - (self.std_dev * df['std'])

        # Generate signals
        # Buy when price crosses below lower band (oversold)
        # Sell when price crosses above upper band (overbought)
        df['signal'] = 0

        # Buy signal: price below lower band
        df.loc[df['Close'] < df['lower_band'], 'signal'] = 1

        # Sell signal: price above upper band
        df.loc[df['Close'] > df['upper_band'], 'signal'] = -1

        # Hold when between bands (use previous signal)
        df['signal'] = df['signal'].replace(0, np.nan).ffill().fillna(0)

        # Generate position changes
        df['position'] = df['signal'].diff()

        # Clean up
        df.drop('std', axis=1, inplace=True)

        return df
