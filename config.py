"""
Configuration Module

Central configuration for backtesting parameters and settings.
"""

from dataclasses import dataclass
from typing import List, Dict, Any


@dataclass
class BacktestConfig:
    """
    Configuration for backtesting.

    Attributes:
        symbols: List of ticker symbols to test
        start_date: Start date for backtesting (YYYY-MM-DD)
        end_date: End date for backtesting (YYYY-MM-DD)
        period: Period string if dates not specified (e.g., '1y', '2y', '6mo')
        initial_capital: Starting capital for backtesting
        commission: Commission rate per trade
        use_cache: Whether to use cached data
    """
    symbols: List[str]
    start_date: str = None
    end_date: str = None
    period: str = '2y'
    initial_capital: float = 100000
    commission: float = 0.001
    use_cache: bool = True


# Default configuration
DEFAULT_CONFIG = BacktestConfig(
    symbols=['AAPL', 'MSFT', 'GOOGL'],
    period='2y',
    initial_capital=100000,
    commission=0.001,
    use_cache=True
)


# Strategy configurations
STRATEGY_CONFIGS = {
    'sma_fast': {
        'name': 'SMA_Crossover',
        'params': {
            'fast_period': 10,
            'slow_period': 30
        }
    },
    'sma_medium': {
        'name': 'SMA_Crossover',
        'params': {
            'fast_period': 20,
            'slow_period': 50
        }
    },
    'sma_slow': {
        'name': 'SMA_Crossover',
        'params': {
            'fast_period': 50,
            'slow_period': 200
        }
    },
    'mean_reversion_tight': {
        'name': 'Mean_Reversion',
        'params': {
            'period': 20,
            'std_dev': 1.5
        }
    },
    'mean_reversion_wide': {
        'name': 'Mean_Reversion',
        'params': {
            'period': 20,
            'std_dev': 2.5
        }
    }
}
