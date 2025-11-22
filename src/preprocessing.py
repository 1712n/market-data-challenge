"""
Data preprocessing module for cleaning and normalizing market data.
"""

import pandas as pd
import numpy as np
from typing import Tuple


def clean_timestamps(df: pd.DataFrame, timestamp_col: str = 'timestamp') -> pd.DataFrame:
    """
    Clean and standardize timestamp column.
    
    Args:
        df: DataFrame with timestamp column
        timestamp_col: Name of timestamp column
        
    Returns:
        DataFrame with cleaned timestamps
    """
    df = df.copy()
    
    if timestamp_col in df.columns:
        df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors='coerce')
        # Remove rows with invalid timestamps
        df = df.dropna(subset=[timestamp_col])
        # Sort by timestamp
        df = df.sort_values(by=timestamp_col).reset_index(drop=True)
    
    return df


def fill_missing_values(df: pd.DataFrame, strategy: str = 'forward') -> pd.DataFrame:
    """
    Fill missing values in numeric columns.
    
    Args:
        df: DataFrame to process
        strategy: 'forward', 'backward', 'mean', or 'zero'
        
    Returns:
        DataFrame with filled missing values
    """
    df = df.copy()
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_cols:
        if df[col].isna().any():
            if strategy == 'forward':
                df[col] = df[col].ffill()
            elif strategy == 'backward':
                df[col] = df[col].bfill()
            elif strategy == 'mean':
                df[col] = df[col].fillna(df[col].mean())
            elif strategy == 'zero':
                df[col] = df[col].fillna(0)
            else:
                # Default: forward fill then backward fill
                df[col] = df[col].ffill().bfill()
    
    return df


def normalize_features(df: pd.DataFrame, columns: list, method: str = 'standardize') -> Tuple[pd.DataFrame, dict]:
    """
    Normalize numeric features.
    
    Args:
        df: DataFrame to normalize
        columns: List of column names to normalize
        method: 'standardize' (z-score) or 'minmax'
        
    Returns:
        Tuple of (normalized_df, normalization_params)
    """
    df = df.copy()
    params = {}
    
    for col in columns:
        if col in df.columns and df[col].dtype in [np.float64, np.int64]:
            if method == 'standardize':
                mean = df[col].mean()
                std = df[col].std()
                if std > 0:
                    df[col] = (df[col] - mean) / std
                params[col] = {'method': 'standardize', 'mean': mean, 'std': std}
            elif method == 'minmax':
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val > min_val:
                    df[col] = (df[col] - min_val) / (max_val - min_val)
                params[col] = {'method': 'minmax', 'min': min_val, 'max': max_val}
    
    return df, params


def remove_outliers_iqr(df: pd.DataFrame, columns: list, factor: float = 1.5) -> pd.DataFrame:
    """
    Remove outliers using Interquartile Range (IQR) method.
    
    Args:
        df: DataFrame to process
        columns: List of columns to check for outliers
        factor: IQR factor (default 1.5)
        
    Returns:
        DataFrame with outliers removed
    """
    df = df.copy()
    
    for col in columns:
        if col in df.columns:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - factor * IQR
            upper_bound = Q3 + factor * IQR
            
            # Mark outliers but don't remove (useful for anomaly detection)
            df[f'{col}_is_outlier'] = (df[col] < lower_bound) | (df[col] > upper_bound)
    
    return df


def preprocess_trades(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocess trades data.
    
    Args:
        df: Raw trades DataFrame
        
    Returns:
        Preprocessed trades DataFrame
    """
    df = clean_timestamps(df)
    df = fill_missing_values(df, strategy='forward')
    
    # Calculate additional features
    if 'price' in df.columns and 'size' in df.columns:
        df['trade_value'] = df['price'] * df['size']
    
    # Calculate price changes
    if 'price' in df.columns:
        df['price_change'] = df['price'].diff()
        df['price_change_pct'] = df['price'].pct_change()
    
    # Calculate rolling statistics
    if 'price' in df.columns:
        df['price_rolling_mean_10'] = df['price'].rolling(window=10, min_periods=1).mean()
        df['price_rolling_std_10'] = df['price'].rolling(window=10, min_periods=1).std()
    
    if 'size' in df.columns:
        df['volume_rolling_mean_10'] = df['size'].rolling(window=10, min_periods=1).mean()
        df['volume_rolling_std_10'] = df['size'].rolling(window=10, min_periods=1).std()
    
    return df


def preprocess_orderbook_metrics(df: pd.DataFrame) -> pd.DataFrame:
    """
    Preprocess orderbook metrics data.
    
    Args:
        df: Raw orderbook metrics DataFrame
        
    Returns:
        Preprocessed orderbook metrics DataFrame
    """
    df = clean_timestamps(df)
    df = fill_missing_values(df, strategy='forward')
    
    # Calculate spread changes
    if 'spread' in df.columns:
        df['spread_change'] = df['spread'].diff()
        df['spread_change_pct'] = df['spread'].pct_change()
    
    # Calculate mid price changes
    if 'mid_price' in df.columns:
        df['mid_price_change'] = df['mid_price'].diff()
        df['mid_price_change_pct'] = df['mid_price'].pct_change()
    
    # Calculate rolling statistics
    if 'spread' in df.columns:
        df['spread_rolling_mean_10'] = df['spread'].rolling(window=10, min_periods=1).mean()
        df['spread_rolling_std_10'] = df['spread'].rolling(window=10, min_periods=1).std()
    
    if 'total_volume' in df.columns:
        df['volume_rolling_mean_10'] = df['total_volume'].rolling(window=10, min_periods=1).mean()
        df['volume_rolling_std_10'] = df['total_volume'].rolling(window=10, min_periods=1).std()
    
    return df

