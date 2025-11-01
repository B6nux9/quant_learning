"""
Visualization Tools

Provides plotting functions for backtesting results and strategy analysis.
"""

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from typing import Dict, Any


class Visualizer:
    """
    Visualization tools for backtesting results.
    """

    @staticmethod
    def plot_results(results: Dict[str, Any], save_path: str = None):
        """
        Create comprehensive visualization of backtest results.

        Args:
            results: Results dictionary from BacktestEngine
            save_path: Optional path to save the figure
        """
        portfolio_df = results['portfolio_df']
        signals_df = results['signals_df']
        trades_df = results['trades_df']

        # Create figure with subplots
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        fig.suptitle(f"Backtest Results: {results['strategy']}", fontsize=16, fontweight='bold')

        # Plot 1: Price and Trading Signals
        ax1 = axes[0]
        ax1.plot(signals_df.index, signals_df['Close'], label='Close Price', linewidth=1.5)

        # Plot buy signals
        if not trades_df.empty:
            buy_trades = trades_df[trades_df['type'] == 'BUY']
            sell_trades = trades_df[trades_df['type'] == 'SELL']

            if not buy_trades.empty:
                ax1.scatter(buy_trades['date'], buy_trades['price'],
                           color='green', marker='^', s=100, label='Buy', zorder=5)

            if not sell_trades.empty:
                ax1.scatter(sell_trades['date'], sell_trades['price'],
                           color='red', marker='v', s=100, label='Sell', zindex=5)

        # Add strategy-specific indicators
        if 'fast_sma' in signals_df.columns:
            ax1.plot(signals_df.index, signals_df['fast_sma'],
                    label='Fast SMA', alpha=0.7, linewidth=1)
            ax1.plot(signals_df.index, signals_df['slow_sma'],
                    label='Slow SMA', alpha=0.7, linewidth=1)
        elif 'upper_band' in signals_df.columns:
            ax1.plot(signals_df.index, signals_df['middle_band'],
                    label='Middle Band', alpha=0.7, linewidth=1)
            ax1.fill_between(signals_df.index,
                           signals_df['lower_band'],
                           signals_df['upper_band'],
                           alpha=0.2, label='Bollinger Bands')

        ax1.set_ylabel('Price ($)', fontsize=11)
        ax1.set_title('Price Chart with Trading Signals', fontsize=12)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)

        # Plot 2: Portfolio Value
        ax2 = axes[1]
        ax2.plot(portfolio_df.index, portfolio_df['total_value'],
                label='Portfolio Value', linewidth=2, color='blue')
        ax2.axhline(y=results['initial_capital'], color='gray',
                   linestyle='--', label='Initial Capital', alpha=0.7)

        # Calculate and plot buy & hold
        buy_hold_values = (signals_df['Close'] / signals_df.iloc[0]['Close']) * results['initial_capital']
        ax2.plot(signals_df.index, buy_hold_values,
                label='Buy & Hold', linewidth=1.5, color='orange', alpha=0.7)

        ax2.set_ylabel('Portfolio Value ($)', fontsize=11)
        ax2.set_title('Portfolio Value Over Time', fontsize=12)
        ax2.legend(loc='best')
        ax2.grid(True, alpha=0.3)
        ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

        # Plot 3: Drawdown
        ax3 = axes[2]
        cumulative = portfolio_df['total_value']
        running_max = cumulative.expanding().max()
        drawdown = ((cumulative - running_max) / running_max) * 100

        ax3.fill_between(drawdown.index, drawdown, 0, color='red', alpha=0.3)
        ax3.plot(drawdown.index, drawdown, color='red', linewidth=1)
        ax3.set_ylabel('Drawdown (%)', fontsize=11)
        ax3.set_xlabel('Date', fontsize=11)
        ax3.set_title('Drawdown', fontsize=12)
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Plot saved to {save_path}")

        plt.show()

    @staticmethod
    def plot_comparison(results_list: list, save_path: str = None):
        """
        Compare multiple strategy results.

        Args:
            results_list: List of results dictionaries from multiple backtests
            save_path: Optional path to save the figure
        """
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Strategy Comparison', fontsize=16, fontweight='bold')

        # Plot 1: Portfolio Value Comparison
        ax1 = axes[0, 0]
        for results in results_list:
            portfolio_df = results['portfolio_df']
            label = results['strategy']
            ax1.plot(portfolio_df.index, portfolio_df['total_value'],
                    label=label, linewidth=2)

        ax1.set_ylabel('Portfolio Value ($)', fontsize=11)
        ax1.set_title('Portfolio Value Over Time', fontsize=12)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

        # Plot 2: Returns Comparison
        ax2 = axes[0, 1]
        strategies = [r['strategy'] for r in results_list]
        returns = [r['total_return_pct'] for r in results_list]
        colors = ['green' if r > 0 else 'red' for r in returns]

        ax2.bar(range(len(strategies)), returns, color=colors, alpha=0.7)
        ax2.set_xticks(range(len(strategies)))
        ax2.set_xticklabels(strategies, rotation=45, ha='right')
        ax2.set_ylabel('Return (%)', fontsize=11)
        ax2.set_title('Total Return Comparison', fontsize=12)
        ax2.grid(True, alpha=0.3, axis='y')
        ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)

        # Plot 3: Sharpe Ratio Comparison
        ax3 = axes[1, 0]
        sharpe_ratios = [r['sharpe_ratio'] for r in results_list]
        ax3.bar(range(len(strategies)), sharpe_ratios, color='steelblue', alpha=0.7)
        ax3.set_xticks(range(len(strategies)))
        ax3.set_xticklabels(strategies, rotation=45, ha='right')
        ax3.set_ylabel('Sharpe Ratio', fontsize=11)
        ax3.set_title('Risk-Adjusted Return (Sharpe Ratio)', fontsize=12)
        ax3.grid(True, alpha=0.3, axis='y')

        # Plot 4: Max Drawdown Comparison
        ax4 = axes[1, 1]
        drawdowns = [r['max_drawdown_pct'] for r in results_list]
        ax4.bar(range(len(strategies)), drawdowns, color='crimson', alpha=0.7)
        ax4.set_xticks(range(len(strategies)))
        ax4.set_xticklabels(strategies, rotation=45, ha='right')
        ax4.set_ylabel('Max Drawdown (%)', fontsize=11)
        ax4.set_title('Maximum Drawdown', fontsize=12)
        ax4.grid(True, alpha=0.3, axis='y')

        plt.tight_layout()

        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Comparison plot saved to {save_path}")

        plt.show()

    @staticmethod
    def print_comparison_table(results_list: list):
        """
        Print a comparison table of multiple strategies.

        Args:
            results_list: List of results dictionaries
        """
        print("\n" + "="*100)
        print("STRATEGY COMPARISON")
        print("="*100)

        # Create comparison DataFrame
        comparison_data = []
        for results in results_list:
            comparison_data.append({
                'Strategy': results['strategy'],
                'Return (%)': f"{results['total_return_pct']:.2f}",
                'Buy&Hold (%)': f"{results['buy_hold_return_pct']:.2f}",
                'Sharpe': f"{results['sharpe_ratio']:.2f}",
                'Max DD (%)': f"{results['max_drawdown_pct']:.2f}",
                'Trades': results['number_of_trades'],
                'Win Rate (%)': f"{results['win_rate_pct']:.2f}"
            })

        df = pd.DataFrame(comparison_data)
        print(df.to_string(index=False))
        print("="*100 + "\n")
