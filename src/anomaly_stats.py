"""
Statistical anomaly detection module using Z-scores and rolling windows.
"""

import pandas as pd
import numpy as np
from typing import List, Dict


def detect_zscore_anomalies(df: pd.DataFrame, columns: List[str], threshold: float = 3.0) -> pd.DataFrame:
    """
    Detect anomalies using Z-score method.
    
    Args:
        df: DataFrame to analyze
        columns: List of column names to check
        threshold: Z-score threshold (default 3.0)
        
    Returns:
        DataFrame with anomaly flags added
    """
    df = df.copy()
    
    for col in columns:
        if col in df.columns:
            mean = df[col].mean()
            std = df[col].std()
            
            if std > 0:
                z_scores = np.abs((df[col] - mean) / std)
                df[f'{col}_zscore'] = z_scores
                df[f'{col}_zscore_anomaly'] = z_scores > threshold
            else:
                df[f'{col}_zscore'] = 0
                df[f'{col}_zscore_anomaly'] = False
    
    return df


def detect_rolling_volatility_anomalies(df: pd.DataFrame, price_col: str = 'price', 
                                       window: int = 20, threshold_multiplier: float = 2.0) -> pd.DataFrame:
    """
    Detect anomalies based on rolling volatility.
    
    Args:
        df: DataFrame with price data
        price_col: Name of price column
        window: Rolling window size
        threshold_multiplier: Multiplier for volatility threshold
        
    Returns:
        DataFrame with volatility anomaly flags
    """
    df = df.copy()
    
    if price_col not in df.columns:
        return df
    
    # Calculate rolling volatility
    rolling_std = df[price_col].rolling(window=window, min_periods=1).std()
    rolling_mean_vol = rolling_std.rolling(window=window, min_periods=1).mean()
    
    df['rolling_volatility'] = rolling_std
    df['volatility_threshold'] = rolling_mean_vol * threshold_multiplier
    df['volatility_anomaly'] = rolling_std > df['volatility_threshold']
    
    return df


def detect_rolling_volume_spikes(df: pd.DataFrame, volume_col: str = 'size',
                                window: int = 20, threshold_multiplier: float = 3.0) -> pd.DataFrame:
    """
    Detect volume spikes using rolling windows.
    
    Args:
        df: DataFrame with volume data
        volume_col: Name of volume column
        window: Rolling window size
        threshold_multiplier: Multiplier for volume threshold
        
    Returns:
        DataFrame with volume spike flags
    """
    df = df.copy()
    
    if volume_col not in df.columns:
        return df
    
    # Calculate rolling statistics
    rolling_mean = df[volume_col].rolling(window=window, min_periods=1).mean()
    rolling_std = df[volume_col].rolling(window=window, min_periods=1).std()
    
    threshold = rolling_mean + (threshold_multiplier * rolling_std)
    
    df['volume_rolling_mean'] = rolling_mean
    df['volume_rolling_std'] = rolling_std
    df['volume_threshold'] = threshold
    df['volume_spike_anomaly'] = df[volume_col] > threshold
    
    return df


def detect_price_deviation_anomalies(df: pd.DataFrame, price_col: str = 'price',
                                    window: int = 20, threshold_std: float = 2.5) -> pd.DataFrame:
    """
    Detect price deviations from rolling mean.
    
    Args:
        df: DataFrame with price data
        price_col: Name of price column
        window: Rolling window size
        threshold_std: Standard deviation threshold
        
    Returns:
        DataFrame with price deviation flags
    """
    df = df.copy()
    
    if price_col not in df.columns:
        return df
    
    rolling_mean = df[price_col].rolling(window=window, min_periods=1).mean()
    rolling_std = df[price_col].rolling(window=window, min_periods=1).std()
    
    deviation = np.abs(df[price_col] - rolling_mean)
    threshold = threshold_std * rolling_std
    
    df['price_deviation'] = deviation
    df['price_deviation_threshold'] = threshold
    df['price_deviation_anomaly'] = deviation > threshold
    
    return df


def run_statistical_anomaly_detection(df: pd.DataFrame, 
                                      price_col: str = 'price',
                                      volume_col: str = 'size') -> pd.DataFrame:
    """
    Run all statistical anomaly detection methods.
    
    Args:
        df: DataFrame to analyze
        price_col: Name of price column
        volume_col: Name of volume column
        
    Returns:
        DataFrame with all statistical anomaly flags
    """
    df = detect_zscore_anomalies(df, [price_col, volume_col], threshold=3.0)
    df = detect_rolling_volatility_anomalies(df, price_col, window=20, threshold_multiplier=2.0)
    df = detect_rolling_volume_spikes(df, volume_col, window=20, threshold_multiplier=3.0)
    df = detect_price_deviation_anomalies(df, price_col, window=20, threshold_std=2.5)
    
    # Create combined anomaly flag
    anomaly_cols = [col for col in df.columns if col.endswith('_anomaly')]
    if anomaly_cols:
        df['statistical_anomaly'] = df[anomaly_cols].any(axis=1)
    
    return df


def get_statistical_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract statistical anomalies as a summary DataFrame.
    
    Args:
        df: DataFrame with anomaly flags
        
    Returns:
        DataFrame with timestamp and anomaly types
    """
    anomalies = []
    
    if 'timestamp' not in df.columns:
        return pd.DataFrame()
    
    anomaly_cols = [col for col in df.columns if col.endswith('_anomaly')]
    
    for idx, row in df.iterrows():
        if row.get('statistical_anomaly', False):
            anomaly_types = []
            for col in anomaly_cols:
                if row.get(col, False):
                    # Extract anomaly type from column name
                    anomaly_type = col.replace('_anomaly', '').replace('_', ' ').title()
                    anomaly_types.append(anomaly_type)
            
            anomalies.append({
                'timestamp': row['timestamp'],
                'anomaly_type': 'Statistical',
                'sub_types': ', '.join(anomaly_types) if anomaly_types else 'General',
                'price': row.get('price', None),
                'size': row.get('size', None)
            })
    
    return pd.DataFrame(anomalies)

