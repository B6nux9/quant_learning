"""
Portfolio Management

Tracks positions, cash, and calculates portfolio value over time.
"""

import pandas as pd
import numpy as np
from typing import List, Dict


class Portfolio:
    """
    Manages portfolio positions and tracks performance.

    Attributes:
        initial_capital: Starting capital
        commission: Trading commission as a percentage (e.g., 0.001 for 0.1%)
        cash: Current cash available
        positions: Current number of shares held
        trades: List of executed trades
        portfolio_values: Historical portfolio values
    """

    def __init__(self, initial_capital: float = 100000, commission: float = 0.001):
        """
        Initialize the portfolio.

        Args:
            initial_capital: Starting capital amount
            commission: Commission rate per trade (default 0.1%)
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.cash = initial_capital
        self.positions = 0
        self.trades: List[Dict] = []
        self.portfolio_values: List[Dict] = []

    def execute_trade(self, date, price: float, signal: int, size: int = None):
        """
        Execute a trade based on the signal.

        Args:
            date: Trade date
            price: Current price
            signal: Trading signal (1=buy, -1=sell, 0=hold)
            size: Number of shares to trade (if None, buy as many as possible)
        """
        if signal == 1 and self.positions == 0:  # Buy signal
            if size is None:
                # Buy as many shares as possible with available cash
                size = int((self.cash * (1 - self.commission)) / price)

            if size > 0:
                cost = size * price
                commission_cost = cost * self.commission
                total_cost = cost + commission_cost

                if self.cash >= total_cost:
                    self.cash -= total_cost
                    self.positions += size

                    self.trades.append({
                        'date': date,
                        'type': 'BUY',
                        'price': price,
                        'shares': size,
                        'commission': commission_cost,
                        'total': total_cost
                    })

        elif signal == -1 and self.positions > 0:  # Sell signal
            if size is None:
                size = self.positions

            revenue = size * price
            commission_cost = revenue * self.commission
            net_revenue = revenue - commission_cost

            self.cash += net_revenue
            self.positions -= size

            self.trades.append({
                'date': date,
                'type': 'SELL',
                'price': price,
                'shares': size,
                'commission': commission_cost,
                'total': net_revenue
            })

    def get_total_value(self, current_price: float) -> float:
        """
        Calculate total portfolio value.

        Args:
            current_price: Current asset price

        Returns:
            Total portfolio value (cash + positions value)
        """
        return self.cash + (self.positions * current_price)

    def record_value(self, date, price: float):
        """
        Record portfolio value at a specific date.

        Args:
            date: Date
            price: Current price
        """
        total_value = self.get_total_value(price)
        self.portfolio_values.append({
            'date': date,
            'cash': self.cash,
            'positions': self.positions,
            'price': price,
            'total_value': total_value
        })

    def get_trades_df(self) -> pd.DataFrame:
        """Get trades as a DataFrame."""
        if not self.trades:
            return pd.DataFrame()
        return pd.DataFrame(self.trades)

    def get_portfolio_values_df(self) -> pd.DataFrame:
        """Get portfolio values as a DataFrame."""
        if not self.portfolio_values:
            return pd.DataFrame()
        df = pd.DataFrame(self.portfolio_values)
        df.set_index('date', inplace=True)
        return df

    def reset(self):
        """Reset portfolio to initial state."""
        self.cash = self.initial_capital
        self.positions = 0
        self.trades = []
        self.portfolio_values = []
