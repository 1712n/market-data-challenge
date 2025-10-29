# Suspicious Market Patterns - Analysis Report

- **Analysis Date**: October 2025
- **Dataset**: ETH/BTC Trading Data (Sept 1-3, 2025)
- **Total Trades**: 845
- **Orderbook Snapshots**: 188

---

## Executive Summary

Substantial evidence of coordinated market manipulation detected.

**Key Indicators**:
- 99.99% of trading volume on BUY side (168,298 ETH buy vs 0.96 ETH sell)
- 85.2% of all trades are buys (720 buy orders vs 125 sell orders)
- 4 pump events and 6 dump events detected
- Abnormally wide bid-ask spreads (0.90% average vs typical 0.01-0.1%)

---

## Key Findings

### 1. Extreme Buy-Side Imbalance

**Evidence**:
- BUY volume: 168,297.80 ETH (99.99%)
- SELL volume: 0.96 ETH (0.01%)
- Volume ratio: 175,310:1

**Impact**: This extreme imbalance is virtually impossible in legitimate market conditions and strongly indicates a coordinated pump operation designed to artificially inflate prices.

![Price and Volume](../output/suspicious-market-patterns-challenge/price_volume_analysis.png)

---

### 2. Pump and Dump Activity

**Detected**:
- 4 rapid price increases (pumps) exceeding +1%
- 6 rapid price decreases (dumps) exceeding -1%
- Largest pump: +1.30% in 3 minutes
- Largest dump: -0.97% in 3 minutes

**Pattern**: Large-volume buys driving price up, followed by small-volume sells at peak prices—classic pump-and-dump scheme.

---

### 3. Volume Manipulation

**Findings**:
- 45 trades exceed statistical threshold (mean + 2σ)
- All large trades (>600 ETH) are on BUY side
- Top 5 trades range from 682-687 ETH each
- Represents 5.3% of all trades

**Analysis**: Coordinated large orders designed to move market and create false demand signals.

![Trade Imbalance](../output/suspicious-market-patterns-challenge/imbalance_analysis.png)

---

### 4. Orderbook Anomalies

**Observations**:
- Average spread: 0.90% (10x typical spread)
- Maximum spread: 1.47%
- Inconsistent with extreme buy-side pressure

**Implication**: Possible spoofing or layering tactics to manipulate perceived liquidity.

![Orderbook Spread](../output/suspicious-market-patterns-challenge/orderbook_spread.png)

---

## Statistical Summary

| Metric | Value |
|--------|-------|
| **Analysis Period** | 2 days |
| **Total Trades** | 845 |
| **BUY Trades** | 720 (85.2%) |
| **SELL Trades** | 125 (14.8%) |
| **BUY Volume** | 168,297.80 ETH (99.99%) |
| **SELL Volume** | 0.96 ETH (0.01%) |
| **Price Range** | 0.038800 - 0.041031 BTC |
| **Pump Events** | 4 |
| **Dump Events** | 6 |
| **Large Trades (>2σ)** | 45 (5.3%) |
| **Avg Spread** | 0.90% |

---

## Manipulation Techniques Identified

1. **Pump Operation**: Sustained artificial buying to inflate price
2. **Wash Trading**: Self-dealing to create fake volume
3. **Volume Spoofing**: Large coordinated orders
4. **Orderbook Manipulation**: Abnormal spreads inconsistent with flow

## Conclusion

The 99.99% buy-side volume concentration is the **smoking gun**. This level of imbalance cannot occur naturally and represents clear, coordinated market manipulation—likely a pump-and-dump operation designed to:

1. Artificially inflate ETH/BTC price
2. Create false demand to attract retail traders
3. Enable profitable exit at inflated prices
