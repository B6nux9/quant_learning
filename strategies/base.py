"""
Base Strategy Class

All trading strategies should inherit from this base class and implement
the generate_signals method.
"""

from abc import ABC, abstractmethod
import pandas as pd
from typing import Dict, Any


class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.

    Attributes:
        name: Strategy name
        params: Strategy parameters
    """

    def __init__(self, name: str, params: Dict[str, Any] = None):
        """
        Initialize the strategy.

        Args:
            name: Name of the strategy
            params: Dictionary of strategy parameters
        """
        self.name = name
        self.params = params or {}

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals based on the strategy logic.

        Args:
            data: DataFrame with OHLCV data (columns: Open, High, Low, Close, Volume)

        Returns:
            DataFrame with added 'signal' column where:
                1 = Buy signal
                -1 = Sell signal
                0 = Hold/No position
        """
        pass

    def __str__(self):
        return f"{self.name}({self.params})"
