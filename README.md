# Suspicious Market Patterns Detection

A Python project for detecting suspicious trading patterns and potential market manipulation signals from market data.

## Project Structure

```
project/
 ├── data/                          # Market data CSV files
 │    ├── eth-btc-trades.csv
 │    └── eth-btc-orderbooks.csv
 ├── src/                            # Python source code
 │    ├── data_loader.py             # Data loading and parsing
 │    ├── preprocessing.py           # Data cleaning and normalization
 │    ├── anomaly_stats.py          # Statistical anomaly detection
 │    ├── anomaly_ml.py             # ML-based anomaly detection
 │    ├── rules_engine.py            # Rule-based detection
 │    ├── visualize.py              # Chart generation
 │    ├── report.py                  # Markdown report generation
 │    └── main.py                    # Main orchestrator script
 ├── reports/                        # Generated analysis report
 │    └── suspicious_market_analysis.md
 ├── requirements.txt                # Python dependencies
 └── README.md                       # This file
```

## Quick Start

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Run the analysis:**
```bash
python src/main.py
```

This will:
- Load and preprocess the market data
- Run all anomaly detection methods
- Generate visualizations
- Create a comprehensive markdown report
- Export detected anomalies to CSV

## Output

The analysis generates:

1. **Markdown Report** (`reports/suspicious_market_analysis.md`):
   - Comprehensive analysis with methodology
   - Detection results and statistics
   - Visualizations (charts embedded)
   - Conclusions and recommendations

2. **Anomalies CSV** (`results/anomalies.csv`):
   - All detected anomalies with timestamps
   - Anomaly types and sub-types
   - Price and size at detection time

3. **Visualizations** (`results/plots/`):
   - Price charts with anomaly markers
   - Volume analysis
   - Spread analysis
   - Summary charts

## Detection Methods

### Statistical Detection
- Z-score analysis
- Rolling volatility detection
- Volume spike detection
- Price deviation analysis

### Machine Learning Detection
- DBSCAN clustering
- K-Means clustering
- Isolation Forest

### Rule-Based Detection
- Sudden price jumps
- Repeated identical trades (wash trading)
- Abnormal spread widening (spoofing)
- Volume spikes
- Pattern repetition

## Requirements

- Python 3.10+
- pandas
- numpy
- scikit-learn
- matplotlib
- seaborn

## License

This project is provided as-is for educational and research purposes.
