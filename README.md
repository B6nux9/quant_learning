# Quantitative Trading Backtesting System

A comprehensive, extensible Python framework for developing and backtesting quantitative trading strategies.

## Features

- **Modular Architecture**: Easy-to-extend strategy framework
- **Multiple Strategies**: Pre-built SMA crossover and mean reversion strategies
- **Comprehensive Backtesting**: Full backtesting engine with portfolio management
- **Performance Metrics**: Sharpe ratio, max drawdown, win rate, and more
- **Visualization**: Beautiful charts for analyzing strategy performance
- **Data Management**: Automatic data fetching and caching with yfinance
- **Strategy Comparison**: Compare multiple strategies side-by-side

## Project Structure

```
quant_learning/
├── strategies/           # Trading strategies
│   ├── base.py          # Base strategy class
│   ├── sma_crossover.py # SMA crossover strategy
│   └── mean_reversion.py # Mean reversion strategy
├── backtesting/         # Backtesting engine
│   ├── engine.py        # Main backtesting engine
│   └── portfolio.py     # Portfolio management
├── data/                # Data management
│   ├── data_loader.py   # Data fetching and caching
│   └── cache/           # Cached historical data
├── utils/               # Utility functions
│   └── visualizer.py    # Plotting and visualization
├── config.py            # Configuration settings
├── main.py              # Main entry point
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Installation

1. Install required dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

### Run a Single Strategy

Test the SMA crossover strategy on Apple stock:

```bash
python main.py --symbol AAPL --strategy sma_medium
```

### Compare Multiple Strategies

Compare different strategies on the same stock:

```bash
python main.py --symbol MSFT --compare --strategies sma_medium mean_reversion_tight
```

### Custom Parameters

Adjust initial capital and time period:

```bash
python main.py --symbol GOOGL --strategy sma_fast --capital 50000 --period 1y
```

## Command-Line Arguments

- `--symbol`: Stock ticker symbol (default: AAPL)
- `--strategy`: Strategy to backtest (default: sma_medium)
- `--compare`: Enable comparison mode
- `--strategies`: List of strategies to compare
- `--period`: Time period (e.g., 1y, 2y, 6mo) (default: 2y)
- `--capital`: Initial capital (default: 100000)
- `--no-plot`: Disable plotting

## Available Strategies

### Pre-configured Strategies

1. **sma_fast**: Fast SMA crossover (10/30 periods)
2. **sma_medium**: Medium SMA crossover (20/50 periods)
3. **sma_slow**: Slow SMA crossover (50/200 periods)
4. **mean_reversion_tight**: Tight Bollinger Bands (20 period, 1.5 std dev)
5. **mean_reversion_wide**: Wide Bollinger Bands (20 period, 2.5 std dev)

## Creating Your Own Strategy

The framework is designed for easy extensibility. To create a new strategy:

### Step 1: Create Strategy Class

Create a new file in `strategies/` directory:

```python
# strategies/my_strategy.py

from .base import BaseStrategy
import pandas as pd
import numpy as np

class MyStrategy(BaseStrategy):
    """Your custom strategy description."""

    def __init__(self, param1=10, param2=20):
        params = {
            'param1': param1,
            'param2': param2
        }
        super().__init__(name='My_Strategy', params=params)
        self.param1 = param1
        self.param2 = param2

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            DataFrame with 'signal' and 'position' columns
        """
        df = data.copy()

        # Your strategy logic here
        # Calculate indicators
        # ...

        # Generate signals (1=long, 0=no position)
        df['signal'] = 0
        # Your buy/sell logic

        # Calculate position changes
        df['position'] = df['signal'].diff()

        return df
```

### Step 2: Register Strategy

Add your strategy to `strategies/__init__.py`:

```python
from .my_strategy import MyStrategy

__all__ = [..., 'MyStrategy']
```

### Step 3: Add Configuration

Add configuration to `config.py`:

```python
STRATEGY_CONFIGS = {
    ...
    'my_strategy': {
        'name': 'My_Strategy',
        'params': {
            'param1': 10,
            'param2': 20
        }
    }
}
```

### Step 4: Update Main Runner

Import and use in `main.py`:

```python
from strategies import MyStrategy

# In the strategy initialization section:
elif strategy_config['name'] == 'My_Strategy':
    strategy = MyStrategy(**strategy_config['params'])
```

## Strategy Examples

### Example 1: RSI Strategy

```python
class RSIStrategy(BaseStrategy):
    """RSI-based mean reversion strategy."""

    def __init__(self, period=14, oversold=30, overbought=70):
        params = {
            'period': period,
            'oversold': oversold,
            'overbought': overbought
        }
        super().__init__(name='RSI_Strategy', params=params)
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()

        # Calculate RSI
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=self.period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=self.period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        # Generate signals
        df['signal'] = 0
        df.loc[df['rsi'] < self.oversold, 'signal'] = 1  # Buy when oversold
        df.loc[df['rsi'] > self.overbought, 'signal'] = -1  # Sell when overbought

        df['signal'] = df['signal'].replace(0, np.nan).fillna(method='ffill').fillna(0)
        df['position'] = df['signal'].diff()

        return df
```

### Example 2: MACD Strategy

```python
class MACDStrategy(BaseStrategy):
    """MACD crossover strategy."""

    def __init__(self, fast=12, slow=26, signal=9):
        params = {'fast': fast, 'slow': slow, 'signal': signal}
        super().__init__(name='MACD_Strategy', params=params)
        self.fast = fast
        self.slow = slow
        self.signal_period = signal

    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        df = data.copy()

        # Calculate MACD
        ema_fast = df['Close'].ewm(span=self.fast).mean()
        ema_slow = df['Close'].ewm(span=self.slow).mean()
        df['macd'] = ema_fast - ema_slow
        df['signal_line'] = df['macd'].ewm(span=self.signal_period).mean()

        # Generate signals
        df['signal'] = 0
        df['signal'] = np.where(df['macd'] > df['signal_line'], 1, 0)
        df['position'] = df['signal'].diff()

        return df
```

## Performance Metrics

The backtesting engine calculates the following metrics:

- **Total Return**: Overall percentage return
- **Buy & Hold Return**: Benchmark comparison
- **Sharpe Ratio**: Risk-adjusted return (annualized)
- **Maximum Drawdown**: Largest peak-to-trough decline
- **Number of Trades**: Total trades executed
- **Win Rate**: Percentage of profitable trades

## Visualization

The system generates three plots:

1. **Price Chart with Signals**: Shows entry/exit points and strategy indicators
2. **Portfolio Value**: Tracks portfolio growth vs buy-and-hold
3. **Drawdown**: Visualizes portfolio drawdowns over time

## Advanced Usage

### Programmatic Usage

You can also use the framework programmatically:

```python
from data import DataLoader
from strategies import SMAStrategy
from backtesting import BacktestEngine
from utils import Visualizer

# Load data
loader = DataLoader()
data = loader.fetch_data('AAPL', period='2y')

# Initialize strategy
strategy = SMAStrategy(fast_period=20, slow_period=50)

# Run backtest
engine = BacktestEngine(strategy, initial_capital=100000, commission=0.001)
results = engine.run(data)

# Display results
engine.print_results()
Visualizer.plot_results(results)
```

### Batch Testing

Test multiple symbols:

```python
symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN']
strategy = SMAStrategy(fast_period=20, slow_period=50)

for symbol in symbols:
    data = loader.fetch_data(symbol, period='1y')
    engine = BacktestEngine(strategy)
    results = engine.run(data)
    engine.print_results()
```

## Tips for Strategy Development

1. **Start Simple**: Begin with basic strategies and gradually add complexity
2. **Avoid Overfitting**: Test on out-of-sample data
3. **Consider Transaction Costs**: The framework includes commission modeling
4. **Risk Management**: Implement position sizing and stop-losses
5. **Walk-Forward Testing**: Periodically re-optimize parameters
6. **Multiple Timeframes**: Test strategies across different time periods
7. **Multiple Assets**: Validate strategies on various stocks/sectors

## Limitations

- Single-asset strategies only (no portfolio optimization)
- Daily timeframe (no intraday data)
- Long-only strategies (no short selling in current implementation)
- Basic position sizing (full capital allocation)

## Future Enhancements

Potential additions to extend the framework:

- [ ] Multi-asset portfolio strategies
- [ ] Intraday (minute/hourly) data support
- [ ] Short selling capabilities
- [ ] Advanced position sizing (Kelly criterion, risk parity)
- [ ] Stop-loss and take-profit orders
- [ ] Walk-forward optimization
- [ ] Machine learning strategies
- [ ] Options strategies
- [ ] Live trading integration

## Contributing

Feel free to extend this framework with your own strategies and improvements!

## Resources

- [Quantitative Trading Books](https://www.quantstart.com/articles/Quantitative-Trading-Books/)
- [Algorithmic Trading Strategies](https://www.investopedia.com/articles/active-trading/101014/basics-algorithmic-trading-concepts-and-examples.asp)
- [Backtesting Pitfalls](https://www.quantstart.com/articles/Successful-Backtesting-of-Algorithmic-Trading-Strategies-Part-I/)

## License

This project is for educational purposes. Use at your own risk. Past performance does not guarantee future results.
