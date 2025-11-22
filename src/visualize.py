"""
Visualization module for creating charts and plots.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, List


# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


def ensure_plots_directory() -> Path:
    """Ensure the plots directory exists."""
    plots_dir = Path(__file__).parent.parent / "results" / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    return plots_dir


def plot_price_with_anomalies(df: pd.DataFrame, 
                              price_col: str = 'price',
                              anomaly_col: str = 'statistical_anomaly',
                              title: str = "Price with Detected Anomalies",
                              filename: str = "price_anomalies.png") -> str:
    """
    Plot price over time with anomaly markers.
    
    Args:
        df: DataFrame with price and anomaly data
        price_col: Name of price column
        anomaly_col: Name of anomaly flag column
        title: Plot title
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    if 'timestamp' not in df.columns or price_col not in df.columns:
        plt.close(fig)
        return ""
    
    # Plot price
    ax.plot(df['timestamp'], df[price_col], label='Price', alpha=0.7, linewidth=1)
    
    # Mark anomalies
    if anomaly_col in df.columns:
        anomalies = df[df[anomaly_col] == True]
        if len(anomalies) > 0:
            ax.scatter(anomalies['timestamp'], anomalies[price_col], 
                      color='red', marker='x', s=100, label='Anomalies', zorder=5)
    
    ax.set_xlabel('Timestamp')
    ax.set_ylabel('Price')
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def plot_volume_with_spikes(df: pd.DataFrame,
                            volume_col: str = 'size',
                            spike_col: str = 'volume_spike_anomaly',
                            title: str = "Volume with Spike Anomalies",
                            filename: str = "volume_spikes.png") -> str:
    """
    Plot volume over time with spike markers.
    
    Args:
        df: DataFrame with volume and spike data
        volume_col: Name of volume column
        spike_col: Name of spike flag column
        title: Plot title
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    if 'timestamp' not in df.columns or volume_col not in df.columns:
        plt.close(fig)
        return ""
    
    # Plot volume
    ax.plot(df['timestamp'], df[volume_col], label='Volume', alpha=0.7, linewidth=1)
    
    # Mark spikes
    if spike_col in df.columns:
        spikes = df[df[spike_col] == True]
        if len(spikes) > 0:
            ax.scatter(spikes['timestamp'], spikes[volume_col], 
                      color='orange', marker='^', s=100, label='Volume Spikes', zorder=5)
    
    ax.set_xlabel('Timestamp')
    ax.set_ylabel('Volume')
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def plot_spread_analysis(df: pd.DataFrame,
                         spread_col: str = 'spread',
                         anomaly_col: str = 'spread_widening_anomaly',
                         title: str = "Spread Analysis with Anomalies",
                         filename: str = "spread_analysis.png") -> str:
    """
    Plot spread over time with anomaly markers.
    
    Args:
        df: DataFrame with spread and anomaly data
        spread_col: Name of spread column
        anomaly_col: Name of anomaly flag column
        title: Plot title
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    fig, ax = plt.subplots(figsize=(14, 6))
    
    if 'timestamp' not in df.columns or spread_col not in df.columns:
        plt.close(fig)
        return ""
    
    # Plot spread
    ax.plot(df['timestamp'], df[spread_col], label='Spread', alpha=0.7, linewidth=1)
    
    # Mark anomalies
    if anomaly_col in df.columns:
        anomalies = df[df[anomaly_col] == True]
        if len(anomalies) > 0:
            ax.scatter(anomalies['timestamp'], anomalies[spread_col], 
                      color='red', marker='x', s=100, label='Spread Anomalies', zorder=5)
    
    ax.set_xlabel('Timestamp')
    ax.set_ylabel('Spread')
    ax.set_title(title)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.xticks(rotation=45)
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def plot_anomaly_summary(all_anomalies: pd.DataFrame,
                         title: str = "Anomaly Detection Summary",
                         filename: str = "anomaly_summary.png") -> str:
    """
    Plot summary of detected anomalies by type.
    
    Args:
        all_anomalies: DataFrame with all anomalies
        title: Plot title
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    if len(all_anomalies) == 0:
        plt.close(fig)
        return ""
    
    # Count by anomaly type
    if 'anomaly_type' in all_anomalies.columns:
        type_counts = all_anomalies['anomaly_type'].value_counts()
        ax1.bar(type_counts.index, type_counts.values, color=['#1f77b4', '#ff7f0e', '#2ca02c'])
        ax1.set_xlabel('Anomaly Type')
        ax1.set_ylabel('Count')
        ax1.set_title('Anomalies by Type')
        ax1.tick_params(axis='x', rotation=45)
    
    # Timeline of anomalies
    if 'timestamp' in all_anomalies.columns:
        all_anomalies['date'] = pd.to_datetime(all_anomalies['timestamp']).dt.date
        daily_counts = all_anomalies.groupby('date').size()
        ax2.plot(daily_counts.index, daily_counts.values, marker='o')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Anomaly Count')
        ax2.set_title('Anomalies Over Time')
        ax2.tick_params(axis='x', rotation=45)
        ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def plot_price_distribution(df: pd.DataFrame,
                            price_col: str = 'price',
                            filename: str = "price_distribution.png") -> str:
    """
    Plot price distribution histogram.
    
    Args:
        df: DataFrame with price data
        price_col: Name of price column
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    fig, ax = plt.subplots(figsize=(10, 6))
    
    if price_col not in df.columns:
        plt.close(fig)
        return ""
    
    ax.hist(df[price_col].dropna(), bins=50, edgecolor='black', alpha=0.7)
    ax.set_xlabel('Price')
    ax.set_ylabel('Frequency')
    ax.set_title('Price Distribution')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def plot_correlation_heatmap(df: pd.DataFrame,
                             columns: Optional[List[str]] = None,
                             filename: str = "correlation_heatmap.png") -> str:
    """
    Plot correlation heatmap of numeric features.
    
    Args:
        df: DataFrame with numeric features
        columns: List of columns to include. If None, uses all numeric columns.
        filename: Output filename
        
    Returns:
        Path to saved plot
    """
    plots_dir = ensure_plots_directory()
    
    if columns is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        columns = list(numeric_cols)[:10]  # Limit to 10 columns
    
    if len(columns) == 0:
        return ""
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    corr_data = df[columns].corr()
    sns.heatmap(corr_data, annot=True, fmt='.2f', cmap='coolwarm', center=0, ax=ax)
    ax.set_title('Feature Correlation Heatmap')
    
    plt.tight_layout()
    
    filepath = plots_dir / filename
    plt.savefig(filepath, dpi=300, bbox_inches='tight')
    plt.close(fig)
    
    return str(filepath.relative_to(Path(__file__).parent.parent))


def generate_all_plots(trades_df: pd.DataFrame,
                      orderbook_metrics_df: Optional[pd.DataFrame] = None,
                      all_anomalies: Optional[pd.DataFrame] = None) -> dict:
    """
    Generate all visualization plots.
    
    Args:
        trades_df: Trades DataFrame
        orderbook_metrics_df: Optional orderbook metrics DataFrame
        all_anomalies: Optional DataFrame with all anomalies
        
    Returns:
        Dictionary mapping plot names to file paths
    """
    plots = {}
    
    # Price plots
    if 'price' in trades_df.columns:
        plots['price_anomalies'] = plot_price_with_anomalies(
            trades_df, anomaly_col='statistical_anomaly'
        )
        plots['price_distribution'] = plot_price_distribution(trades_df)
    
    # Volume plots
    if 'size' in trades_df.columns:
        plots['volume_spikes'] = plot_volume_with_spikes(
            trades_df, spike_col='volume_spike_anomaly'
        )
    
    # Spread plots (if orderbook data available)
    if orderbook_metrics_df is not None and 'spread' in orderbook_metrics_df.columns:
        plots['spread_analysis'] = plot_spread_analysis(
            orderbook_metrics_df, anomaly_col='spread_widening_anomaly'
        )
    
    # Anomaly summary
    if all_anomalies is not None and len(all_anomalies) > 0:
        plots['anomaly_summary'] = plot_anomaly_summary(all_anomalies)
    
    # Correlation heatmap
    numeric_cols = [col for col in ['price', 'size', 'price_change_pct'] 
                   if col in trades_df.columns]
    if len(numeric_cols) > 1:
        plots['correlation'] = plot_correlation_heatmap(trades_df, columns=numeric_cols)
    
    return plots

