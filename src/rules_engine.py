"""
Rule-based anomaly detection engine.
"""

import pandas as pd
import numpy as np
from typing import Dict, List
from collections import Counter


def detect_sudden_price_jumps(df: pd.DataFrame, price_col: str = 'price',
                             threshold_pct: float = 5.0, window: int = 5) -> pd.DataFrame:
    """
    Detect sudden price jumps.
    
    Args:
        df: DataFrame with price data
        price_col: Name of price column
        threshold_pct: Percentage threshold for price jump
        window: Window size for comparison
        
    Returns:
        DataFrame with price jump flags
    """
    df = df.copy()
    
    if price_col not in df.columns:
        return df
    
    # Calculate price change percentage
    df['price_change_pct'] = df[price_col].pct_change() * 100
    
    # Detect sudden jumps (positive or negative)
    df['price_jump_up'] = df['price_change_pct'] > threshold_pct
    df['price_jump_down'] = df['price_change_pct'] < -threshold_pct
    df['price_jump_anomaly'] = df['price_jump_up'] | df['price_jump_down']
    
    # Also check rolling window for sustained jumps
    rolling_mean = df[price_col].rolling(window=window, min_periods=1).mean()
    rolling_pct_change = ((df[price_col] - rolling_mean) / rolling_mean) * 100
    
    df['price_deviation_from_rolling'] = rolling_pct_change
    df['sustained_price_jump'] = np.abs(rolling_pct_change) > threshold_pct
    df['price_jump_anomaly'] = df['price_jump_anomaly'] | df['sustained_price_jump']
    
    return df


def detect_repeated_identical_trades(df: pd.DataFrame, 
                                    price_col: str = 'price',
                                    size_col: str = 'size',
                                    min_repeats: int = 3,
                                    time_window_seconds: int = 60) -> pd.DataFrame:
    """
    Detect repeated identical trades (potential wash trading).
    
    Args:
        df: DataFrame with trade data
        price_col: Name of price column
        size_col: Name of size column
        min_repeats: Minimum number of identical trades to flag
        time_window_seconds: Time window in seconds to check for repeats
        
    Returns:
        DataFrame with repeated trade flags
    """
    df = df.copy()
    
    if 'timestamp' not in df.columns or price_col not in df.columns or size_col not in df.columns:
        return df
    
    df['repeated_trade_anomaly'] = False
    
    # Group by price and size, check for repeats within time window
    df_sorted = df.sort_values('timestamp').reset_index(drop=True)
    
    for i in range(len(df_sorted)):
        current_time = df_sorted.loc[i, 'timestamp']
        current_price = df_sorted.loc[i, price_col]
        current_size = df_sorted.loc[i, size_col]
        
        # Find trades within time window with same price and size
        time_mask = (df_sorted['timestamp'] >= current_time) & \
                   (df_sorted['timestamp'] <= current_time + pd.Timedelta(seconds=time_window_seconds))
        
        matching_trades = df_sorted[time_mask & 
                                   (df_sorted[price_col] == current_price) & 
                                   (df_sorted[size_col] == current_size)]
        
        if len(matching_trades) >= min_repeats:
            df.loc[df.index[i], 'repeated_trade_anomaly'] = True
    
    return df


def detect_abnormal_spread_widening(df: pd.DataFrame, spread_col: str = 'spread',
                                   threshold_multiplier: float = 3.0,
                                   window: int = 20) -> pd.DataFrame:
    """
    Detect abnormal spread widening (potential spoofing).
    
    Args:
        df: DataFrame with spread data
        spread_col: Name of spread column
        threshold_multiplier: Multiplier for spread threshold
        window: Rolling window size
        
    Returns:
        DataFrame with spread widening flags
    """
    df = df.copy()
    
    if spread_col not in df.columns:
        return df
    
    # Calculate rolling statistics
    rolling_mean = df[spread_col].rolling(window=window, min_periods=1).mean()
    rolling_std = df[spread_col].rolling(window=window, min_periods=1).std()
    
    threshold = rolling_mean + (threshold_multiplier * rolling_std)
    
    df['spread_rolling_mean'] = rolling_mean
    df['spread_threshold'] = threshold
    df['spread_widening_anomaly'] = df[spread_col] > threshold
    
    return df


def detect_volume_spikes(df: pd.DataFrame, volume_col: str = 'size',
                        threshold_multiplier: float = 5.0,
                        window: int = 20) -> pd.DataFrame:
    """
    Detect abnormal volume spikes.
    
    Args:
        df: DataFrame with volume data
        volume_col: Name of volume column
        threshold_multiplier: Multiplier for volume threshold
        window: Rolling window size
        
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
    
    df['volume_spike_threshold'] = threshold
    df['volume_spike_anomaly'] = df[volume_col] > threshold
    
    return df


def detect_liquidity_spikes(df: pd.DataFrame, 
                           volume_col: str = 'total_volume',
                           threshold_multiplier: float = 4.0,
                           window: int = 20) -> pd.DataFrame:
    """
    Detect liquidity spikes in orderbook.
    
    Args:
        df: DataFrame with volume data
        volume_col: Name of volume column
        threshold_multiplier: Multiplier for liquidity threshold
        window: Rolling window size
        
    Returns:
        DataFrame with liquidity spike flags
    """
    df = df.copy()
    
    if volume_col not in df.columns:
        return df
    
    # Calculate rolling statistics
    rolling_mean = df[volume_col].rolling(window=window, min_periods=1).mean()
    rolling_std = df[volume_col].rolling(window=window, min_periods=1).std()
    
    threshold = rolling_mean + (threshold_multiplier * rolling_std)
    
    df['liquidity_spike_threshold'] = threshold
    df['liquidity_spike_anomaly'] = df[volume_col] > threshold
    
    return df


def detect_pattern_repetition(df: pd.DataFrame, 
                             price_col: str = 'price',
                             size_col: str = 'size',
                             pattern_length: int = 5,
                             min_occurrences: int = 2) -> pd.DataFrame:
    """
    Detect repeated patterns in price/size sequences.
    
    Args:
        df: DataFrame with trade data
        price_col: Name of price column
        size_col: Name of size column
        pattern_length: Length of pattern to detect
        min_occurrences: Minimum occurrences to flag
        
    Returns:
        DataFrame with pattern repetition flags
    """
    df = df.copy()
    
    if price_col not in df.columns or size_col not in df.columns:
        return df
    
    df['pattern_repetition_anomaly'] = False
    
    # Create sequences
    sequences = []
    for i in range(len(df) - pattern_length + 1):
        seq = tuple(zip(df[price_col].iloc[i:i+pattern_length].values,
                       df[size_col].iloc[i:i+pattern_length].values))
        sequences.append(seq)
    
    # Count pattern occurrences
    pattern_counts = Counter(sequences)
    
    # Flag repeated patterns
    repeated_patterns = {pattern: count for pattern, count in pattern_counts.items() 
                       if count >= min_occurrences}
    
    for i, seq in enumerate(sequences):
        if seq in repeated_patterns:
            # Mark all positions in this pattern
            for j in range(pattern_length):
                if i + j < len(df):
                    df.loc[df.index[i + j], 'pattern_repetition_anomaly'] = True
    
    return df


def run_rule_based_detection(df: pd.DataFrame, 
                             has_orderbook: bool = False) -> pd.DataFrame:
    """
    Run all rule-based anomaly detection methods.
    
    Args:
        df: DataFrame to analyze
        has_orderbook: Whether orderbook metrics are available
        
    Returns:
        DataFrame with all rule-based anomaly flags
    """
    # Price-based rules
    df = detect_sudden_price_jumps(df, threshold_pct=5.0, window=5)
    df = detect_repeated_identical_trades(df, min_repeats=3, time_window_seconds=60)
    df = detect_volume_spikes(df, threshold_multiplier=5.0, window=20)
    
    # Orderbook-based rules (if available)
    if has_orderbook:
        if 'spread' in df.columns:
            df = detect_abnormal_spread_widening(df, threshold_multiplier=3.0, window=20)
        if 'total_volume' in df.columns:
            df = detect_liquidity_spikes(df, threshold_multiplier=4.0, window=20)
    
    # Pattern detection
    df = detect_pattern_repetition(df, pattern_length=5, min_occurrences=2)
    
    # Create combined anomaly flag
    rule_anomaly_cols = [col for col in df.columns if col.endswith('_anomaly')]
    if rule_anomaly_cols:
        df['rule_based_anomaly'] = df[rule_anomaly_cols].any(axis=1)
    
    return df


def get_rule_based_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract rule-based anomalies as a summary DataFrame.
    
    Args:
        df: DataFrame with rule-based anomaly flags
        
    Returns:
        DataFrame with timestamp and anomaly types
    """
    anomalies = []
    
    if 'timestamp' not in df.columns:
        return pd.DataFrame()
    
    rule_anomaly_cols = [col for col in df.columns if col.endswith('_anomaly') 
                         and col != 'rule_based_anomaly']
    
    for idx, row in df.iterrows():
        if row.get('rule_based_anomaly', False):
            anomaly_types = []
            for col in rule_anomaly_cols:
                if row.get(col, False):
                    # Extract anomaly type from column name
                    anomaly_type = col.replace('_anomaly', '').replace('_', ' ').title()
                    anomaly_types.append(anomaly_type)
            
            anomalies.append({
                'timestamp': row['timestamp'],
                'anomaly_type': 'Rule-Based',
                'sub_types': ', '.join(anomaly_types) if anomaly_types else 'General',
                'price': row.get('price', None),
                'size': row.get('size', None)
            })
    
    return pd.DataFrame(anomalies)

