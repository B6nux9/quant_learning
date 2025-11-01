"""
Quantitative Trading Backtesting System

Main entry point for running backtests on trading strategies.
"""

import argparse
from data import DataLoader
from strategies import SMAStrategy, MeanReversionStrategy
from backtesting import BacktestEngine
from utils import Visualizer
from config import DEFAULT_CONFIG, STRATEGY_CONFIGS


def run_single_backtest(
    symbol: str,
    strategy_name: str,
    config=DEFAULT_CONFIG,
    show_plot: bool = True
):
    """
    Run a backtest for a single strategy on a single symbol.

    Args:
        symbol: Ticker symbol (e.g., 'AAPL')
        strategy_name: Name of strategy from STRATEGY_CONFIGS
        config: BacktestConfig object
        show_plot: Whether to display plots

    Returns:
        Dictionary of backtest results
    """
    # Load data
    data_loader = DataLoader()
    data = data_loader.fetch_data(
        symbol=symbol,
        start_date=config.start_date,
        end_date=config.end_date,
        period=config.period,
        use_cache=config.use_cache
    )

    # Initialize strategy
    strategy_config = STRATEGY_CONFIGS[strategy_name]
    if strategy_config['name'] == 'SMA_Crossover':
        strategy = SMAStrategy(**strategy_config['params'])
    elif strategy_config['name'] == 'Mean_Reversion':
        strategy = MeanReversionStrategy(**strategy_config['params'])
    else:
        raise ValueError(f"Unknown strategy: {strategy_config['name']}")

    # Run backtest
    engine = BacktestEngine(
        strategy=strategy,
        initial_capital=config.initial_capital,
        commission=config.commission
    )

    results = engine.run(data)
    engine.print_results()

    # Visualize results
    if show_plot:
        Visualizer.plot_results(results)

    return results


def run_strategy_comparison(
    symbol: str,
    strategy_names: list,
    config=DEFAULT_CONFIG,
    show_plot: bool = True
):
    """
    Compare multiple strategies on the same symbol.

    Args:
        symbol: Ticker symbol
        strategy_names: List of strategy names from STRATEGY_CONFIGS
        config: BacktestConfig object
        show_plot: Whether to display comparison plots

    Returns:
        List of backtest results
    """
    # Load data once
    data_loader = DataLoader()
    data = data_loader.fetch_data(
        symbol=symbol,
        start_date=config.start_date,
        end_date=config.end_date,
        period=config.period,
        use_cache=config.use_cache
    )

    results_list = []

    # Run backtests for each strategy
    for strategy_name in strategy_names:
        print(f"\n{'='*60}")
        print(f"Testing strategy: {strategy_name}")
        print(f"{'='*60}")

        strategy_config = STRATEGY_CONFIGS[strategy_name]

        # Initialize strategy
        if strategy_config['name'] == 'SMA_Crossover':
            strategy = SMAStrategy(**strategy_config['params'])
        elif strategy_config['name'] == 'Mean_Reversion':
            strategy = MeanReversionStrategy(**strategy_config['params'])
        else:
            continue

        # Run backtest
        engine = BacktestEngine(
            strategy=strategy,
            initial_capital=config.initial_capital,
            commission=config.commission
        )

        results = engine.run(data)
        engine.print_results()
        results_list.append(results)

    # Show comparison
    if show_plot:
        Visualizer.plot_comparison(results_list)

    Visualizer.print_comparison_table(results_list)

    return results_list


def main():
    """Main function with command-line interface."""
    parser = argparse.ArgumentParser(
        description='Quantitative Trading Backtesting System'
    )

    parser.add_argument(
        '--symbol',
        type=str,
        default='AAPL',
        help='Stock ticker symbol (default: AAPL)'
    )

    parser.add_argument(
        '--strategy',
        type=str,
        default='sma_medium',
        choices=list(STRATEGY_CONFIGS.keys()),
        help='Strategy to backtest (default: sma_medium)'
    )

    parser.add_argument(
        '--compare',
        action='store_true',
        help='Compare multiple strategies'
    )

    parser.add_argument(
        '--strategies',
        type=str,
        nargs='+',
        default=['sma_medium', 'mean_reversion_tight'],
        help='Strategies to compare (default: sma_medium mean_reversion_tight)'
    )

    parser.add_argument(
        '--period',
        type=str,
        default='2y',
        help='Time period (e.g., 1y, 2y, 6mo) (default: 2y)'
    )

    parser.add_argument(
        '--capital',
        type=float,
        default=100000,
        help='Initial capital (default: 100000)'
    )

    parser.add_argument(
        '--no-plot',
        action='store_true',
        help='Disable plotting'
    )

    args = parser.parse_args()

    # Update config with command-line arguments
    config = DEFAULT_CONFIG
    config.period = args.period
    config.initial_capital = args.capital

    print("\n" + "="*60)
    print("QUANTITATIVE TRADING BACKTESTING SYSTEM")
    print("="*60)

    if args.compare:
        # Compare multiple strategies
        print(f"\nComparing strategies on {args.symbol}...")
        run_strategy_comparison(
            symbol=args.symbol,
            strategy_names=args.strategies,
            config=config,
            show_plot=not args.no_plot
        )
    else:
        # Run single strategy
        print(f"\nTesting {args.strategy} on {args.symbol}...")
        run_single_backtest(
            symbol=args.symbol,
            strategy_name=args.strategy,
            config=config,
            show_plot=not args.no_plot
        )


if __name__ == '__main__':
    main()
