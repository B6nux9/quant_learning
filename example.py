"""
Example Script for Programmatic Usage

This script demonstrates how to use the backtesting framework programmatically.
"""

from data import DataLoader
from strategies import SMAStrategy, MeanReversionStrategy
from backtesting import BacktestEngine
from utils import Visualizer


def example_single_strategy():
    """Example: Run a single strategy backtest."""
    print("\n" + "="*60)
    print("EXAMPLE 1: Single Strategy Backtest")
    print("="*60)

    # Load data
    loader = DataLoader()
    data = loader.fetch_data('AAPL', period='2y')

    # Initialize strategy
    strategy = SMAStrategy(fast_period=20, slow_period=50)

    # Run backtest
    engine = BacktestEngine(
        strategy=strategy,
        initial_capital=100000,
        commission=0.001
    )
    results = engine.run(data)

    # Display results
    engine.print_results()

    # Uncomment to show plots:
    # Visualizer.plot_results(results)

    return results


def example_custom_strategy():
    """Example: Create and test a custom strategy."""
    print("\n" + "="*60)
    print("EXAMPLE 2: Custom Strategy Parameters")
    print("="*60)

    # Load data
    loader = DataLoader()
    data = loader.fetch_data('GOOGL', period='1y')

    # Test different parameter combinations
    strategies = [
        SMAStrategy(fast_period=10, slow_period=30),
        SMAStrategy(fast_period=20, slow_period=50),
        SMAStrategy(fast_period=50, slow_period=200),
    ]

    results_list = []
    for strategy in strategies:
        engine = BacktestEngine(strategy)
        results = engine.run(data)
        engine.print_results()
        results_list.append(results)

    # Compare strategies
    Visualizer.print_comparison_table(results_list)

    # Uncomment to show comparison plots:
    # Visualizer.plot_comparison(results_list)

    return results_list


def example_mean_reversion():
    """Example: Test mean reversion strategy."""
    print("\n" + "="*60)
    print("EXAMPLE 3: Mean Reversion Strategy")
    print("="*60)

    # Load data
    loader = DataLoader()
    data = loader.fetch_data('TSLA', period='1y')

    # Test mean reversion with different parameters
    strategy = MeanReversionStrategy(period=20, std_dev=2.0)

    # Run backtest
    engine = BacktestEngine(strategy, initial_capital=50000)
    results = engine.run(data)
    engine.print_results()

    # Uncomment to show plots:
    # Visualizer.plot_results(results)

    return results


def example_multiple_symbols():
    """Example: Test the same strategy on multiple symbols."""
    print("\n" + "="*60)
    print("EXAMPLE 4: Testing Across Multiple Symbols")
    print("="*60)

    symbols = ['AAPL', 'MSFT', 'GOOGL']
    strategy = SMAStrategy(fast_period=20, slow_period=50)
    loader = DataLoader()

    all_results = []

    for symbol in symbols:
        print(f"\n--- Testing {symbol} ---")
        data = loader.fetch_data(symbol, period='1y')

        engine = BacktestEngine(strategy, initial_capital=100000)
        results = engine.run(data)

        # Add symbol to results for comparison
        results['symbol'] = symbol

        engine.print_results()
        all_results.append(results)

    # Print summary comparison
    print("\n" + "="*60)
    print("SUMMARY: Performance Across Symbols")
    print("="*60)
    for result in all_results:
        print(f"{result['symbol']:6} - Return: {result['total_return_pct']:>7.2f}% | "
              f"Sharpe: {result['sharpe_ratio']:>6.2f} | "
              f"Max DD: {result['max_drawdown_pct']:>7.2f}%")

    return all_results


if __name__ == '__main__':
    print("\n" + "="*60)
    print("QUANTITATIVE TRADING - PROGRAMMATIC EXAMPLES")
    print("="*60)

    # Run examples
    example_single_strategy()
    example_custom_strategy()
    example_mean_reversion()
    example_multiple_symbols()

    print("\n" + "="*60)
    print("All examples completed!")
    print("="*60)
