"""
Main orchestrator script for suspicious market patterns detection.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from data_loader import load_all_data
from preprocessing import preprocess_trades, preprocess_orderbook_metrics
from anomaly_stats import run_statistical_anomaly_detection, get_statistical_anomalies
from anomaly_ml import run_ml_anomaly_detection, get_ml_anomalies
from rules_engine import run_rule_based_detection, get_rule_based_anomalies
from visualize import generate_all_plots
from report import generate_markdown_report

import pandas as pd
import numpy as np


def main():
    """Main execution function."""
    print("=" * 60)
    print("Suspicious Market Patterns Detection System")
    print("=" * 60)
    print()
    
    # Step 1: Load data
    print("Step 1: Loading data...")
    try:
        trades_df, orderbooks_df, orderbook_metrics_df = load_all_data()
        print(f"  [OK] Loaded {len(trades_df):,} trades")
        print(f"  [OK] Loaded {len(orderbooks_df):,} orderbook snapshots")
        print(f"  [OK] Extracted {len(orderbook_metrics_df):,} orderbook metrics")
    except Exception as e:
        print(f"  [ERROR] Error loading data: {e}")
        return
    print()
    
    # Step 2: Preprocess data
    print("Step 2: Preprocessing data...")
    try:
        trades_df = preprocess_trades(trades_df)
        print(f"  [OK] Preprocessed trades data")
        
        if len(orderbook_metrics_df) > 0:
            orderbook_metrics_df = preprocess_orderbook_metrics(orderbook_metrics_df)
            print(f"  [OK] Preprocessed orderbook metrics")
    except Exception as e:
        print(f"  [ERROR] Error preprocessing data: {e}")
        return
    print()
    
    # Step 3: Statistical anomaly detection
    print("Step 3: Running statistical anomaly detection...")
    try:
        trades_df = run_statistical_anomaly_detection(trades_df)
        stat_anomalies = get_statistical_anomalies(trades_df)
        print(f"  [OK] Detected {len(stat_anomalies):,} statistical anomalies")
    except Exception as e:
        print(f"  [ERROR] Error in statistical detection: {e}")
        stat_anomalies = pd.DataFrame()
    print()
    
    # Step 4: ML-based anomaly detection
    print("Step 4: Running ML-based anomaly detection...")
    try:
        trades_df = run_ml_anomaly_detection(trades_df)
        ml_anomalies = get_ml_anomalies(trades_df)
        print(f"  [OK] Detected {len(ml_anomalies):,} ML-based anomalies")
    except Exception as e:
        print(f"  [ERROR] Error in ML detection: {e}")
        ml_anomalies = pd.DataFrame()
    print()
    
    # Step 5: Rule-based anomaly detection
    print("Step 5: Running rule-based anomaly detection...")
    try:
        has_orderbook = len(orderbook_metrics_df) > 0
        trades_df = run_rule_based_detection(trades_df, has_orderbook=has_orderbook)
        rule_anomalies = get_rule_based_anomalies(trades_df)
        print(f"  [OK] Detected {len(rule_anomalies):,} rule-based anomalies")
        
        # Also run on orderbook metrics if available
        if has_orderbook:
            orderbook_metrics_df = run_rule_based_detection(
                orderbook_metrics_df, has_orderbook=True
            )
    except Exception as e:
        print(f"  [ERROR] Error in rule-based detection: {e}")
        rule_anomalies = pd.DataFrame()
    print()
    
    # Step 6: Combine all anomalies
    print("Step 6: Combining anomaly results...")
    all_anomalies_list = []
    
    if len(stat_anomalies) > 0:
        all_anomalies_list.append(stat_anomalies)
    if len(ml_anomalies) > 0:
        all_anomalies_list.append(ml_anomalies)
    if len(rule_anomalies) > 0:
        all_anomalies_list.append(rule_anomalies)
    
    if all_anomalies_list:
        all_anomalies = pd.concat(all_anomalies_list, ignore_index=True)
        # Remove duplicates based on timestamp
        all_anomalies = all_anomalies.drop_duplicates(subset=['timestamp'], keep='first')
        all_anomalies = all_anomalies.sort_values('timestamp').reset_index(drop=True)
        print(f"  [OK] Combined {len(all_anomalies):,} unique anomalies")
    else:
        all_anomalies = pd.DataFrame(columns=['timestamp', 'anomaly_type', 'sub_types', 'price', 'size'])
        print(f"  ⚠ No anomalies detected")
    print()
    
    # Step 7: Save anomalies to CSV
    print("Step 7: Saving results...")
    results_dir = Path(__file__).parent.parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    
    anomalies_file = results_dir / "anomalies.csv"
    if len(all_anomalies) > 0:
        all_anomalies.to_csv(anomalies_file, index=False)
        print(f"  [OK] Saved anomalies to {anomalies_file}")
    else:
        # Create empty file with headers
        all_anomalies.to_csv(anomalies_file, index=False)
        print(f"  [OK] Created empty anomalies file")
    print()
    
    # Step 8: Generate visualizations
    print("Step 8: Generating visualizations...")
    try:
        plots = generate_all_plots(trades_df, orderbook_metrics_df, all_anomalies)
        print(f"  [OK] Generated {len(plots)} plots")
        for plot_name, plot_path in plots.items():
            if plot_path:
                print(f"    - {plot_name}: {plot_path}")
    except Exception as e:
        print(f"  [ERROR] Error generating plots: {e}")
        plots = {}
    print()
    
    # Step 9: Generate report
    print("Step 9: Generating markdown report...")
    try:
        report_path = generate_markdown_report(
            trades_df, orderbook_metrics_df, all_anomalies, plots
        )
        print(f"  [OK] Generated report: {report_path}")
    except Exception as e:
        print(f"  [ERROR] Error generating report: {e}")
    print()
    
    # Summary
    print("=" * 60)
    print("Analysis Complete!")
    print("=" * 60)
    print(f"Total Anomalies Detected: {len(all_anomalies):,}")
    if len(all_anomalies) > 0:
        print("\nBreakdown by Type:")
        if 'anomaly_type' in all_anomalies.columns:
            type_counts = all_anomalies['anomaly_type'].value_counts()
            for anomaly_type, count in type_counts.items():
                print(f"  - {anomaly_type}: {count:,}")
    print()
    print(f"Results saved to: {results_dir}")
    print(f"Report saved to: reports/suspicious_market_analysis.md")
    print()


if __name__ == "__main__":
    main()

