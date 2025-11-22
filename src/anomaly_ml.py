"""
Machine learning-based anomaly detection module.
"""

import pandas as pd
import numpy as np
from sklearn.cluster import DBSCAN, KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from typing import List, Tuple


def prepare_features_for_ml(df: pd.DataFrame, feature_cols: List[str]) -> Tuple[np.ndarray, StandardScaler]:
    """
    Prepare features for ML models.
    
    Args:
        df: DataFrame with features
        feature_cols: List of feature column names
        
    Returns:
        Tuple of (feature_array, scaler)
    """
    # Select available features
    available_cols = [col for col in feature_cols if col in df.columns]
    
    if not available_cols:
        raise ValueError("No valid feature columns found")
    
    # Extract features
    X = df[available_cols].values
    
    # Handle NaN values
    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    return X_scaled, scaler


def detect_dbscan_anomalies(df: pd.DataFrame, feature_cols: List[str],
                           eps: float = 0.5, min_samples: int = 5) -> pd.DataFrame:
    """
    Detect anomalies using DBSCAN clustering.
    
    Args:
        df: DataFrame with features
        feature_cols: List of feature column names
        eps: Maximum distance between samples in same cluster
        min_samples: Minimum samples in a cluster
        
    Returns:
        DataFrame with DBSCAN anomaly labels
    """
    df = df.copy()
    
    try:
        X_scaled, _ = prepare_features_for_ml(df, feature_cols)
        
        # Fit DBSCAN
        dbscan = DBSCAN(eps=eps, min_samples=min_samples)
        labels = dbscan.fit_predict(X_scaled)
        
        # Anomalies are points with label -1 (noise)
        df['dbscan_label'] = labels
        df['dbscan_anomaly'] = labels == -1
        
    except Exception as e:
        print(f"DBSCAN error: {e}")
        df['dbscan_label'] = -1
        df['dbscan_anomaly'] = False
    
    return df


def detect_kmeans_anomalies(df: pd.DataFrame, feature_cols: List[str],
                           n_clusters: int = 5, threshold_percentile: float = 95) -> pd.DataFrame:
    """
    Detect anomalies using KMeans clustering.
    
    Args:
        df: DataFrame with features
        feature_cols: List of feature column names
        n_clusters: Number of clusters
        threshold_percentile: Percentile threshold for anomaly detection
        
    Returns:
        DataFrame with KMeans anomaly labels
    """
    df = df.copy()
    
    try:
        X_scaled, _ = prepare_features_for_ml(df, feature_cols)
        
        # Fit KMeans
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        
        # Calculate distances to cluster centers
        distances = np.linalg.norm(X_scaled - kmeans.cluster_centers_[labels], axis=1)
        
        # Anomalies are points far from their cluster centers
        threshold = np.percentile(distances, threshold_percentile)
        
        df['kmeans_label'] = labels
        df['kmeans_distance'] = distances
        df['kmeans_anomaly'] = distances > threshold
        
    except Exception as e:
        print(f"KMeans error: {e}")
        df['kmeans_label'] = -1
        df['kmeans_distance'] = 0
        df['kmeans_anomaly'] = False
    
    return df


def detect_isolation_forest_anomalies(df: pd.DataFrame, feature_cols: List[str],
                                     contamination: float = 0.1, random_state: int = 42) -> pd.DataFrame:
    """
    Detect anomalies using Isolation Forest.
    
    Args:
        df: DataFrame with features
        feature_cols: List of feature column names
        contamination: Expected proportion of anomalies
        random_state: Random seed
        
    Returns:
        DataFrame with Isolation Forest anomaly labels
    """
    df = df.copy()
    
    try:
        X_scaled, _ = prepare_features_for_ml(df, feature_cols)
        
        # Fit Isolation Forest
        iso_forest = IsolationForest(contamination=contamination, random_state=random_state)
        predictions = iso_forest.fit_predict(X_scaled)
        
        # -1 indicates anomaly, 1 indicates normal
        df['isolation_forest_score'] = iso_forest.score_samples(X_scaled)
        df['isolation_forest_anomaly'] = predictions == -1
        
    except Exception as e:
        print(f"Isolation Forest error: {e}")
        df['isolation_forest_score'] = 0
        df['isolation_forest_anomaly'] = False
    
    return df


def run_ml_anomaly_detection(df: pd.DataFrame, 
                             feature_cols: List[str] = None) -> pd.DataFrame:
    """
    Run all ML-based anomaly detection methods.
    
    Args:
        df: DataFrame to analyze
        feature_cols: List of feature column names. If None, uses default features.
        
    Returns:
        DataFrame with all ML anomaly flags
    """
    if feature_cols is None:
        # Default feature columns
        feature_cols = ['price', 'size']
        # Add rolling statistics if available
        if 'price_rolling_mean_10' in df.columns:
            feature_cols.extend(['price_rolling_mean_10', 'price_rolling_std_10'])
        if 'volume_rolling_mean_10' in df.columns:
            feature_cols.extend(['volume_rolling_mean_10', 'volume_rolling_std_10'])
    
    # Filter to available columns
    available_features = [col for col in feature_cols if col in df.columns]
    
    if len(available_features) < 2:
        # Fallback to basic features
        available_features = [col for col in ['price', 'size'] if col in df.columns]
    
    if len(available_features) == 0:
        print("Warning: No valid features for ML detection")
        return df
    
    # Run ML detectors
    df = detect_dbscan_anomalies(df, available_features, eps=0.5, min_samples=5)
    df = detect_kmeans_anomalies(df, available_features, n_clusters=5, threshold_percentile=95)
    df = detect_isolation_forest_anomalies(df, available_features, contamination=0.1)
    
    # Create combined anomaly flag
    ml_anomaly_cols = ['dbscan_anomaly', 'kmeans_anomaly', 'isolation_forest_anomaly']
    ml_anomaly_cols = [col for col in ml_anomaly_cols if col in df.columns]
    
    if ml_anomaly_cols:
        df['ml_anomaly'] = df[ml_anomaly_cols].any(axis=1)
    
    return df


def get_ml_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract ML-based anomalies as a summary DataFrame.
    
    Args:
        df: DataFrame with ML anomaly flags
        
    Returns:
        DataFrame with timestamp and anomaly types
    """
    anomalies = []
    
    if 'timestamp' not in df.columns:
        return pd.DataFrame()
    
    ml_anomaly_cols = ['dbscan_anomaly', 'kmeans_anomaly', 'isolation_forest_anomaly']
    ml_anomaly_cols = [col for col in ml_anomaly_cols if col in df.columns]
    
    for idx, row in df.iterrows():
        if row.get('ml_anomaly', False):
            anomaly_types = []
            if row.get('dbscan_anomaly', False):
                anomaly_types.append('DBSCAN')
            if row.get('kmeans_anomaly', False):
                anomaly_types.append('KMeans')
            if row.get('isolation_forest_anomaly', False):
                anomaly_types.append('IsolationForest')
            
            anomalies.append({
                'timestamp': row['timestamp'],
                'anomaly_type': 'ML-Based',
                'sub_types': ', '.join(anomaly_types) if anomaly_types else 'General',
                'price': row.get('price', None),
                'size': row.get('size', None)
            })
    
    return pd.DataFrame(anomalies)

