"""
Data Loader Module

Handles fetching and caching of historical market data.
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
from pathlib import Path
import os


class DataLoader:
    """
    Fetches and caches historical market data using yfinance.

    Attributes:
        cache_dir: Directory for caching downloaded data
    """

    def __init__(self, cache_dir: str = 'data/cache'):
        """
        Initialize the DataLoader.

        Args:
            cache_dir: Directory path for caching data
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def fetch_data(
        self,
        symbol: str,
        start_date: str = None,
        end_date: str = None,
        period: str = '1y',
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data for a given symbol.

        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'MSFT')
            start_date: Start date in 'YYYY-MM-DD' format (optional)
            end_date: End date in 'YYYY-MM-DD' format (optional)
            period: Time period if dates not specified (e.g., '1y', '6mo', '1mo')
            use_cache: Whether to use cached data if available

        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume, Adj Close

        Raises:
            ValueError: If no data is retrieved
        """
        # Generate cache filename
        cache_file = self._get_cache_filename(symbol, start_date, end_date, period)

        # Check cache
        if use_cache and cache_file.exists():
            print(f"Loading cached data for {symbol}...")
            df = pd.read_csv(cache_file, index_col=0, parse_dates=True)
            return df

        # Fetch from yfinance
        print(f"Downloading data for {symbol}...")
        ticker = yf.Ticker(symbol)

        if start_date and end_date:
            df = ticker.history(start=start_date, end=end_date)
        else:
            df = ticker.history(period=period)

        if df.empty:
            raise ValueError(f"No data retrieved for {symbol}")

        # Save to cache
        df.to_csv(cache_file)
        print(f"Data cached to {cache_file}")

        return df

    def fetch_multiple(
        self,
        symbols: list,
        start_date: str = None,
        end_date: str = None,
        period: str = '1y',
        use_cache: bool = True
    ) -> dict:
        """
        Fetch data for multiple symbols.

        Args:
            symbols: List of ticker symbols
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            period: Time period if dates not specified
            use_cache: Whether to use cached data

        Returns:
            Dictionary mapping symbols to DataFrames
        """
        data = {}
        for symbol in symbols:
            try:
                data[symbol] = self.fetch_data(
                    symbol,
                    start_date,
                    end_date,
                    period,
                    use_cache
                )
            except Exception as e:
                print(f"Error fetching {symbol}: {e}")

        return data

    def _get_cache_filename(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        period: str
    ) -> Path:
        """Generate cache filename based on parameters."""
        if start_date and end_date:
            filename = f"{symbol}_{start_date}_{end_date}.csv"
        else:
            filename = f"{symbol}_{period}.csv"

        return self.cache_dir / filename

    def clear_cache(self, symbol: str = None):
        """
        Clear cached data.

        Args:
            symbol: Specific symbol to clear, or None to clear all
        """
        if symbol:
            pattern = f"{symbol}_*.csv"
            files = list(self.cache_dir.glob(pattern))
        else:
            files = list(self.cache_dir.glob("*.csv"))

        for file in files:
            file.unlink()
            print(f"Deleted {file}")

        print(f"Cleared {len(files)} cached file(s)")
