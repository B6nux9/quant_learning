"""
Backtesting Engine

Runs backtests on trading strategies with historical data.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any
from strategies.base import BaseStrategy
from .portfolio import Portfolio


class BacktestEngine:
    """
    Backtesting engine for evaluating trading strategies.

    Attributes:
        strategy: Trading strategy to backtest
        initial_capital: Starting capital
        commission: Trading commission rate
    """

    def __init__(
        self,
        strategy: BaseStrategy,
        initial_capital: float = 100000,
        commission: float = 0.001
    ):
        """
        Initialize the backtesting engine.

        Args:
            strategy: Strategy instance to backtest
            initial_capital: Starting capital
            commission: Commission rate per trade
        """
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.commission = commission
        self.portfolio = Portfolio(initial_capital, commission)
        self.results: Dict[str, Any] = {}

    def run(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Run backtest on historical data.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            Dictionary containing backtest results and metrics
        """
        print(f"\nRunning backtest for {self.strategy.name}...")
        print(f"Period: {data.index[0]} to {data.index[-1]}")
        print(f"Initial Capital: ${self.initial_capital:,.2f}")

        # Reset portfolio
        self.portfolio.reset()

        # Generate signals using the strategy
        signals_df = self.strategy.generate_signals(data)

        # Iterate through data and execute trades
        for date, row in signals_df.iterrows():
            price = row['Close']

            # Check for position changes (actual trade signals)
            if 'position' in row and row['position'] != 0:
                signal = 1 if row['position'] > 0 else -1
                self.portfolio.execute_trade(date, price, signal)

            # Record portfolio value
            self.portfolio.record_value(date, price)

        # Close any remaining positions at the end
        if self.portfolio.positions > 0:
            last_date = signals_df.index[-1]
            last_price = signals_df.iloc[-1]['Close']
            self.portfolio.execute_trade(last_date, last_price, signal=-1)

        # Calculate performance metrics
        self.results = self._calculate_metrics(signals_df)

        return self.results

    def _calculate_metrics(self, signals_df: pd.DataFrame) -> Dict[str, Any]:
        """
        Calculate performance metrics.

        Args:
            signals_df: DataFrame with signals and price data

        Returns:
            Dictionary of performance metrics
        """
        portfolio_df = self.portfolio.get_portfolio_values_df()
        trades_df = self.portfolio.get_trades_df()

        # Calculate returns
        portfolio_df['returns'] = portfolio_df['total_value'].pct_change()
        portfolio_df['cumulative_returns'] = (1 + portfolio_df['returns']).cumprod()

        # Calculate buy and hold benchmark
        initial_price = signals_df.iloc[0]['Close']
        final_price = signals_df.iloc[-1]['Close']
        buy_hold_return = (final_price - initial_price) / initial_price

        # Strategy metrics
        final_value = portfolio_df.iloc[-1]['total_value']
        total_return = (final_value - self.initial_capital) / self.initial_capital

        # Calculate Sharpe ratio (annualized, assuming 252 trading days)
        returns = portfolio_df['returns'].dropna()
        sharpe_ratio = np.sqrt(252) * (returns.mean() / returns.std()) if returns.std() > 0 else 0

        # Calculate maximum drawdown
        cumulative = portfolio_df['total_value']
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()

        # Win rate
        if not trades_df.empty:
            buy_trades = trades_df[trades_df['type'] == 'BUY']
            sell_trades = trades_df[trades_df['type'] == 'SELL']

            if len(buy_trades) > 0 and len(sell_trades) > 0:
                # Match buy and sell trades
                wins = 0
                total_trades = min(len(buy_trades), len(sell_trades))

                for i in range(total_trades):
                    buy_price = buy_trades.iloc[i]['price']
                    sell_price = sell_trades.iloc[i]['price']
                    if sell_price > buy_price:
                        wins += 1

                win_rate = wins / total_trades if total_trades > 0 else 0
            else:
                win_rate = 0
        else:
            win_rate = 0

        results = {
            'strategy': str(self.strategy),
            'initial_capital': self.initial_capital,
            'final_value': final_value,
            'total_return': total_return,
            'total_return_pct': total_return * 100,
            'buy_hold_return': buy_hold_return,
            'buy_hold_return_pct': buy_hold_return * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'max_drawdown_pct': max_drawdown * 100,
            'number_of_trades': len(trades_df),
            'win_rate': win_rate,
            'win_rate_pct': win_rate * 100,
            'portfolio_df': portfolio_df,
            'trades_df': trades_df,
            'signals_df': signals_df
        }

        return results

    def print_results(self):
        """Print backtest results in a formatted way."""
        if not self.results:
            print("No results available. Run backtest first.")
            return

        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        print(f"Strategy: {self.results['strategy']}")
        print(f"\nPerformance:")
        print(f"  Initial Capital:    ${self.results['initial_capital']:>15,.2f}")
        print(f"  Final Value:        ${self.results['final_value']:>15,.2f}")
        print(f"  Total Return:       {self.results['total_return_pct']:>15.2f}%")
        print(f"  Buy & Hold Return:  {self.results['buy_hold_return_pct']:>15.2f}%")
        print(f"\nRisk Metrics:")
        print(f"  Sharpe Ratio:       {self.results['sharpe_ratio']:>15.2f}")
        print(f"  Max Drawdown:       {self.results['max_drawdown_pct']:>15.2f}%")
        print(f"\nTrading Activity:")
        print(f"  Number of Trades:   {self.results['number_of_trades']:>15}")
        print(f"  Win Rate:           {self.results['win_rate_pct']:>15.2f}%")
        print("="*60 + "\n")
