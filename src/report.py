"""
Report generation module for creating markdown reports.
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional


def generate_markdown_report(trades_df: pd.DataFrame,
                            orderbook_metrics_df: Optional[pd.DataFrame],
                            all_anomalies: pd.DataFrame,
                            plots: Dict[str, str],
                            output_path: Optional[Path] = None) -> str:
    """
    Generate a comprehensive markdown report.
    
    Args:
        trades_df: Trades DataFrame
        orderbook_metrics_df: Optional orderbook metrics DataFrame
        all_anomalies: DataFrame with all detected anomalies
        plots: Dictionary mapping plot names to file paths
        output_path: Optional output file path
        
    Returns:
        Path to generated report
    """
    if output_path is None:
        output_path = Path(__file__).parent.parent / "reports" / "suspicious_market_analysis.md"
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    report_lines = []
    
    # Header
    report_lines.append("# Suspicious Market Patterns Analysis Report")
    report_lines.append("")
    report_lines.append(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append("")
    report_lines.append("---")
    report_lines.append("")
    
    # Introduction
    report_lines.append("## 1. Introduction")
    report_lines.append("")
    report_lines.append("This report presents a comprehensive analysis of market data to detect")
    report_lines.append("suspicious trading patterns and potential market manipulation signals.")
    report_lines.append("The analysis employs multiple detection methods including statistical")
    report_lines.append("analysis, machine learning algorithms, and rule-based pattern detection.")
    report_lines.append("")
    
    # Data Overview
    report_lines.append("## 2. Data Overview")
    report_lines.append("")
    report_lines.append(f"- **Total Trades:** {len(trades_df):,}")
    if 'timestamp' in trades_df.columns:
        report_lines.append(f"- **Date Range:** {trades_df['timestamp'].min()} to {trades_df['timestamp'].max()}")
    if 'price' in trades_df.columns:
        report_lines.append(f"- **Price Range:** {trades_df['price'].min():.6f} - {trades_df['price'].max():.6f}")
    if 'size' in trades_df.columns:
        report_lines.append(f"- **Total Volume:** {trades_df['size'].sum():,.2f}")
    report_lines.append("")
    
    if orderbook_metrics_df is not None:
        report_lines.append(f"- **Orderbook Snapshots:** {len(orderbook_metrics_df):,}")
        if 'spread' in orderbook_metrics_df.columns:
            report_lines.append(f"- **Average Spread:** {orderbook_metrics_df['spread'].mean():.6f}")
    report_lines.append("")
    
    # Methodology
    report_lines.append("## 3. Methodology")
    report_lines.append("")
    report_lines.append("### 3.1 Statistical Anomaly Detection")
    report_lines.append("")
    report_lines.append("- **Z-Score Analysis:** Detects values deviating more than 3 standard deviations")
    report_lines.append("- **Rolling Volatility:** Identifies periods of abnormal price volatility")
    report_lines.append("- **Volume Spike Detection:** Flags unusual trading volume using rolling windows")
    report_lines.append("- **Price Deviation:** Detects prices deviating significantly from rolling mean")
    report_lines.append("")
    
    report_lines.append("### 3.2 Machine Learning Detection")
    report_lines.append("")
    report_lines.append("- **DBSCAN Clustering:** Identifies outliers as noise points in clusters")
    report_lines.append("- **K-Means Clustering:** Flags points far from cluster centers")
    report_lines.append("- **Isolation Forest:** Uses tree-based isolation to detect anomalies")
    report_lines.append("")
    
    report_lines.append("### 3.3 Rule-Based Detection")
    report_lines.append("")
    report_lines.append("- **Sudden Price Jumps:** Detects rapid price movements (>5%)")
    report_lines.append("- **Repeated Identical Trades:** Flags potential wash trading patterns")
    report_lines.append("- **Abnormal Spread Widening:** Identifies potential spoofing")
    report_lines.append("- **Volume Spikes:** Detects unusual trading volume")
    report_lines.append("- **Pattern Repetition:** Identifies repeated trading patterns")
    report_lines.append("")
    
    # Results
    report_lines.append("## 4. Detection Results")
    report_lines.append("")
    report_lines.append(f"### 4.1 Summary")
    report_lines.append("")
    report_lines.append(f"**Total Anomalies Detected:** {len(all_anomalies):,}")
    report_lines.append("")
    
    if len(all_anomalies) > 0 and 'anomaly_type' in all_anomalies.columns:
        type_counts = all_anomalies['anomaly_type'].value_counts()
        report_lines.append("**Anomalies by Type:**")
        report_lines.append("")
        for anomaly_type, count in type_counts.items():
            report_lines.append(f"- {anomaly_type}: {count:,}")
        report_lines.append("")
    
    # Statistical Results
    report_lines.append("### 4.2 Statistical Anomaly Detection Results")
    report_lines.append("")
    stat_anomalies = all_anomalies[all_anomalies['anomaly_type'] == 'Statistical'] if len(all_anomalies) > 0 else pd.DataFrame()
    report_lines.append(f"**Statistical Anomalies:** {len(stat_anomalies):,}")
    report_lines.append("")
    
    if len(stat_anomalies) > 0 and 'sub_types' in stat_anomalies.columns:
        sub_type_counts = stat_anomalies['sub_types'].value_counts().head(10)
        report_lines.append("**Top Anomaly Sub-Types:**")
        report_lines.append("")
        for sub_type, count in sub_type_counts.items():
            report_lines.append(f"- {sub_type}: {count}")
        report_lines.append("")
    
    # ML Results
    report_lines.append("### 4.3 Machine Learning Detection Results")
    report_lines.append("")
    ml_anomalies = all_anomalies[all_anomalies['anomaly_type'] == 'ML-Based'] if len(all_anomalies) > 0 else pd.DataFrame()
    report_lines.append(f"**ML-Based Anomalies:** {len(ml_anomalies):,}")
    report_lines.append("")
    
    if len(ml_anomalies) > 0 and 'sub_types' in ml_anomalies.columns:
        sub_type_counts = ml_anomalies['sub_types'].value_counts()
        report_lines.append("**ML Method Breakdown:**")
        report_lines.append("")
        for sub_type, count in sub_type_counts.items():
            report_lines.append(f"- {sub_type}: {count}")
        report_lines.append("")
    
    # Rule-Based Results
    report_lines.append("### 4.4 Rule-Based Detection Results")
    report_lines.append("")
    rule_anomalies = all_anomalies[all_anomalies['anomaly_type'] == 'Rule-Based'] if len(all_anomalies) > 0 else pd.DataFrame()
    report_lines.append(f"**Rule-Based Anomalies:** {len(rule_anomalies):,}")
    report_lines.append("")
    
    if len(rule_anomalies) > 0 and 'sub_types' in rule_anomalies.columns:
        sub_type_counts = rule_anomalies['sub_types'].value_counts().head(10)
        report_lines.append("**Top Rule-Based Patterns:**")
        report_lines.append("")
        for sub_type, count in sub_type_counts.items():
            report_lines.append(f"- {sub_type}: {count}")
        report_lines.append("")
    
    # Visualizations
    report_lines.append("## 5. Visualizations")
    report_lines.append("")
    
    if plots:
        for plot_name, plot_path in plots.items():
            if plot_path:
                report_lines.append(f"### 5.{list(plots.keys()).index(plot_name) + 1} {plot_name.replace('_', ' ').title()}")
                report_lines.append("")
                report_lines.append(f"![{plot_name}]({plot_path})")
                report_lines.append("")
    
    # Sample Anomalies
    report_lines.append("## 6. Sample Detected Anomalies")
    report_lines.append("")
    
    if len(all_anomalies) > 0:
        report_lines.append("### Top 20 Anomalies")
        report_lines.append("")
        sample_anomalies = all_anomalies.head(20)
        
        # Create markdown table
        if 'timestamp' in sample_anomalies.columns and 'anomaly_type' in sample_anomalies.columns:
            report_lines.append("| Timestamp | Anomaly Type | Sub-Types | Price | Size |")
            report_lines.append("|-----------|-------------|-----------|-------|------|")
            
            for _, row in sample_anomalies.iterrows():
                timestamp = str(row.get('timestamp', ''))[:19] if pd.notna(row.get('timestamp')) else ''
                anomaly_type = str(row.get('anomaly_type', ''))
                sub_types = str(row.get('sub_types', ''))[:50]  # Truncate long strings
                price = f"{row.get('price', 0):.6f}" if pd.notna(row.get('price')) else ''
                size = f"{row.get('size', 0):.2f}" if pd.notna(row.get('size')) else ''
                
                report_lines.append(f"| {timestamp} | {anomaly_type} | {sub_types} | {price} | {size} |")
        
        report_lines.append("")
    
    # Conclusions
    report_lines.append("## 7. Conclusions")
    report_lines.append("")
    report_lines.append("### Key Findings:")
    report_lines.append("")
    
    if len(all_anomalies) > 0:
        report_lines.append(f"1. **{len(all_anomalies):,} suspicious patterns** were detected across the dataset")
        
        if len(stat_anomalies) > 0:
            report_lines.append(f"2. Statistical methods identified **{len(stat_anomalies):,} anomalies**")
        
        if len(ml_anomalies) > 0:
            report_lines.append(f"3. Machine learning methods detected **{len(ml_anomalies):,} anomalies**")
        
        if len(rule_anomalies) > 0:
            report_lines.append(f"4. Rule-based detection found **{len(rule_anomalies):,} anomalies**")
    else:
        report_lines.append("No significant anomalies were detected in the dataset.")
    
    report_lines.append("")
    report_lines.append("### Recommendations:")
    report_lines.append("")
    report_lines.append("1. Review flagged anomalies for potential market manipulation")
    report_lines.append("2. Investigate repeated patterns for wash trading")
    report_lines.append("3. Monitor spread widening events for spoofing activity")
    report_lines.append("4. Analyze volume spikes in context of market conditions")
    report_lines.append("5. Cross-reference anomalies with known market events")
    report_lines.append("")
    
    report_lines.append("---")
    report_lines.append("")
    report_lines.append("*Report generated by Suspicious Market Patterns Detection System*")
    
    # Write report
    report_content = "\n".join(report_lines)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report_content)
    
    return str(output_path)

