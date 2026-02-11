# ETH/BTC Market Data Analysis: Suspicious Trading Patterns

## Executive Summary

Analysis of 845 ETH/BTC trades and 188 orderbook snapshots from September 1–3, 2025 reveals multiple concurrent anomalies consistent with automated wash trading:

| Indicator | Observed | Threshold | Status |
|-----------|----------|-----------|--------|
| Buy/sell ratio (count) | **0.852** | 0.4–0.6 | Anomalous |
| Buy/sell ratio (volume) | **1.000** | Varies | Anomalous (perfect balance) |
| Volume-volatility correlation | **-0.016** | > 0.4 | Anomalous |
| Benford's Law K-S test | **0.063 > 0.047** | stat < critical | Rejected (anomalous) |
| Time-of-trade CV (seconds) | **0.369** | > 0.5 | Anomalous |
| Time-of-trade CV (minutes) | **0.330** | > 0.5 | Anomalous |

Five of six surveillance metrics deviate from normal market behavior simultaneously, providing high-confidence evidence of automated trading activity with characteristics of wash trading.

---

## 1. Dataset Overview

- **Period**: September 1, 2025 00:02 UTC — September 3, 2025 23:51 UTC (~72 hours)
- **Trades**: 845 executed trades
- **Orderbook snapshots**: 188
- **Price range**: 0.038800 – 0.041031 BTC/ETH
- **Total volume**: 168,298.76 ETH
- **VWAP**: 0.039856 BTC

## 2. Buy/Sell Ratio Anomaly

The most striking anomaly is the divergence between buy/sell ratios measured by trade count versus volume:

- **By count**: 85.2% of trades are buy-side (ratio = 0.852)
- **By volume**: Buy and sell volumes are perfectly balanced (ratio = 1.000)

![Buy/Sell Ratio Over Time](buy_sell_ratio.png)

This pattern is highly suspicious. In normal markets, a strong directional bias in trade count would produce a corresponding bias in volume. The observed pattern — where 85% of trades are buys yet total buy volume equals total sell volume exactly — suggests that the minority of sell trades are systematically larger than buy trades, creating artificial symmetry. This is characteristic of a market-making bot that:

1. Places many small buy orders to inflate buy-side trade count
2. Matches them with fewer, larger sell orders to maintain volume balance
3. Net position remains flat (zero risk), while reported activity appears elevated

The 0.852 buy ratio significantly exceeds the normal range of 0.4–0.6 and indicates automated, non-organic trading behavior.

## 3. Volume-Volatility Decorrelation

In genuine markets, higher trading volume correlates with higher price volatility — real trades move prices. The volume-volatility correlation for this dataset is:

- **Pearson r = -0.016** (p = 0.897)

![Volume-Volatility Correlation](vv_correlation.png)

A correlation coefficient of essentially zero (and slightly negative) means that trading volume has no relationship with price movement. This is a textbook indicator of wash trading: artificial volume is generated without exerting genuine price pressure, because the same entity is on both sides of each trade.

The benchmark threshold for suspicion is r < 0.4 sustained over time. At r = -0.016, this market is far below the threshold.

## 4. Benford's Law Violation

The Kolmogorov-Smirnov test comparing the first-digit distribution of trade sizes against Benford's Law yields:

- **K-S statistic**: 0.0626
- **Critical value** (α = 0.05): 0.0468 (1.36/√845)
- **Result**: Reject null hypothesis — trade sizes **do not** conform to Benford's Law

![Benford's Law Analysis](benford_law.png)

The most notable deviations:

- Digits 1 and 2 are over-represented relative to Benford's expectation
- Digits 4 and 5 are under-represented
- The distribution shows systematic deviation rather than random noise

Non-conformity to Benford's Law in trade size data is an established indicator of synthetic or manipulated trading data, as naturally occurring financial transactions tend to follow this distribution closely.

## 5. Time-of-Trade Analysis (Bot Activity Detection)

The coefficient of variation (CV) of trade counts across seconds and minutes reveals highly uniform trading patterns:

- **CV across seconds**: 0.369 (threshold: > 0.5 for organic)
- **CV across minutes**: 0.330 (threshold: > 0.5 for organic)

![Time-of-Trade Distribution](time_of_trade.png)

Both CV values fall well below 0.5, indicating that trades are distributed almost uniformly across time intervals. In organic markets, human trading behavior creates natural peaks and troughs — for example, increased activity at the open of major market sessions, reduced activity overnight, and clustering around news events.

The observed near-uniform distribution across all 60 seconds and all 60 minutes is characteristic of automated trading systems executing at regular intervals, consistent with bot-driven activity.

## 6. Volume Distribution

![Trade Size Distribution](volume_distribution.png)

![Power Law Check](power_law_check.png)

The trade size distribution shows moderate deviation from the expected power law. In normal markets, the distribution should follow a heavy tail — many small retail trades and few large institutional orders. The rank-size plot shows some clustering at specific size levels, which warrants further investigation.

Approximately **16.4%** of trades share exact size values with at least one other trade, suggesting algorithmic execution with fixed or templated order sizes.

![Trade Size Clustering](size_clustering.png)

## 7. Price and Volume Dynamics

![Price and Volume Over Time](price_volume.png)

The price moves within a narrow 5.7% range (0.0388 – 0.0410) over the 72-hour period. Despite substantial volume (168,298 ETH), the price remains remarkably stable, further supporting the conclusion that the volume is not driving genuine price discovery.

## 8. VWAP Analysis

![VWAP Analysis](vwap_analysis.png)

The VWAP (0.039856) closely tracks the mean price (0.039830), with a deviation of only 0.065%. In a manipulated market, the VWAP provides limited additional signal because the artificial trades themselves influence the weighted average. The tight convergence between VWAP and arithmetic mean is consistent with volume being distributed relatively evenly across price levels.

## 9. Orderbook Analysis

![Orderbook Analysis](orderbook_analysis.png)

The bid-ask spread averages **0.90%**, which is relatively wide for a major trading pair. Key observations:

- The spread remains stable throughout the observation period
- Ask-side and bid-side depth show some imbalance, with periodic shifts
- The orderbook structure appears relatively static, with many price levels maintaining identical sizes across consecutive snapshots

The stability of the orderbook, combined with the trading anomalies documented above, suggests that the visible liquidity may be partially artificial — placed to create the appearance of a deep market without genuine intent to transact.

## 10. Corroborating Evidence: Multi-Metric Convergence

The strength of this analysis lies in the simultaneous deviation of multiple independent metrics:

1. **Volume-Volatility + Buy/Sell Ratio**: Near-zero volume-volatility correlation combined with an extreme 0.852 buy ratio suggests automated self-trading that inflates volume without market impact.

2. **Benford's Law + Trade Size Clustering**: K-S test rejection combined with 16.4% repeated sizes indicates synthetic trade generation rather than organic order flow.

3. **Time-of-Trade + Buy/Sell Imbalance**: Low CV across seconds and minutes (bot-like uniformity) combined with count-volume divergence points to a sophisticated automated trading system operating continuously.

No single metric in isolation would constitute definitive evidence. However, the convergence of five anomalous indicators across independent dimensions — volume, timing, size distribution, price impact, and directional balance — provides high-confidence evidence of wash trading or closely related manipulative activity.

## Conclusion

The ETH/BTC market data from September 1–3, 2025 exhibits a comprehensive pattern of anomalies consistent with automated wash trading:

- Artificial volume generation (zero volume-volatility correlation)
- Bot-driven execution (low time-of-trade CV)
- Synthetic trade sizes (Benford's Law violation)
- Deliberate count-volume divergence (85.2% buy count, 100% volume balance)
- Price stability despite high volume (no genuine price discovery)

These findings warrant further investigation into the specific exchange where this data was collected, including examination of user account patterns, IP address clustering, and order-level matching data.

---

## Methodology

**Analysis tools**: Python 3.12, pandas, numpy, scipy, matplotlib

**Metrics reference**: [DN Institute Market Health Metrics](https://dn.institute/research/market-health/docs/market-health-metrics/)

**Statistical tests**:
- Kolmogorov-Smirnov test (Benford's Law conformity)
- Pearson correlation (volume-volatility)
- Coefficient of variation (time-of-trade uniformity)

**Code**: See `analysis.py` in this repository for the complete analysis pipeline.
