"""
Data loader module for loading and parsing market data CSV files.
"""

import pandas as pd
import ast
import os
from pathlib import Path
from typing import Tuple, Optional


def get_data_path() -> Path:
    """Get the path to the data directory."""
    current_dir = Path(__file__).parent.parent
    data_dir = current_dir / "data"
    return data_dir


def load_trades_data(data_path: Optional[Path] = None) -> pd.DataFrame:
    """
    Load trades data from CSV file.
    
    Args:
        data_path: Optional path to data directory. If None, uses default.
        
    Returns:
        DataFrame with trades data (timestamp, price, size, side)
    """
    if data_path is None:
        data_path = get_data_path()
    
    trades_file = data_path / "eth-btc-trades.csv"
    
    if not trades_file.exists():
        raise FileNotFoundError(f"Trades file not found: {trades_file}")
    
    df = pd.read_csv(trades_file)
    
    # Convert timestamp to datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Ensure numeric columns are numeric
    if 'price' in df.columns:
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
    if 'size' in df.columns:
        df['size'] = pd.to_numeric(df['size'], errors='coerce')
    
    return df


def parse_orderbook_entry(entry_str: str) -> list:
    """
    Parse a single orderbook entry string (asks or bids).
    
    Args:
        entry_str: String representation of list of dicts
        
    Returns:
        List of dictionaries with price and size
    """
    try:
        # Try to parse as Python literal
        return ast.literal_eval(entry_str)
    except (ValueError, SyntaxError):
        # Fallback: try JSON parsing
        import json
        try:
            return json.loads(entry_str)
        except json.JSONDecodeError:
            return []


def load_orderbooks_data(data_path: Optional[Path] = None) -> pd.DataFrame:
    """
    Load orderbooks data from CSV file.
    
    Args:
        data_path: Optional path to data directory. If None, uses default.
        
    Returns:
        DataFrame with orderbooks data (timestamp, asks, bids)
    """
    if data_path is None:
        data_path = get_data_path()
    
    orderbooks_file = data_path / "eth-btc-orderbooks.csv"
    
    if not orderbooks_file.exists():
        raise FileNotFoundError(f"Orderbooks file not found: {orderbooks_file}")
    
    df = pd.read_csv(orderbooks_file)
    
    # Convert timestamp to datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Parse asks and bids columns
    if 'asks' in df.columns:
        df['asks'] = df['asks'].apply(parse_orderbook_entry)
    if 'bids' in df.columns:
        df['bids'] = df['bids'].apply(parse_orderbook_entry)
    
    return df


def extract_orderbook_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract useful metrics from orderbook data.
    
    Args:
        df: DataFrame with asks and bids columns
        
    Returns:
        DataFrame with extracted metrics (best_bid, best_ask, spread, etc.)
    """
    metrics = []
    
    for idx, row in df.iterrows():
        asks = row.get('asks', [])
        bids = row.get('bids', [])
        
        best_ask = asks[0]['price'] if asks else None
        best_bid = bids[0]['price'] if bids else None
        
        ask_volume = sum(entry.get('size', 0) for entry in asks[:10])  # Top 10 levels
        bid_volume = sum(entry.get('size', 0) for entry in bids[:10])
        
        spread = best_ask - best_bid if (best_ask and best_bid) else None
        spread_pct = (spread / best_bid * 100) if (spread and best_bid) else None
        
        metrics.append({
            'timestamp': row['timestamp'],
            'best_ask': best_ask,
            'best_bid': best_bid,
            'mid_price': (best_ask + best_bid) / 2 if (best_ask and best_bid) else None,
            'spread': spread,
            'spread_pct': spread_pct,
            'ask_volume': ask_volume,
            'bid_volume': bid_volume,
            'total_volume': ask_volume + bid_volume
        })
    
    return pd.DataFrame(metrics)


def load_all_data(data_path: Optional[Path] = None) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Load all market data files.
    
    Args:
        data_path: Optional path to data directory.
        
    Returns:
        Tuple of (trades_df, orderbooks_df, orderbook_metrics_df)
    """
    trades_df = load_trades_data(data_path)
    orderbooks_df = load_orderbooks_data(data_path)
    orderbook_metrics_df = extract_orderbook_metrics(orderbooks_df)
    
    return trades_df, orderbooks_df, orderbook_metrics_df

