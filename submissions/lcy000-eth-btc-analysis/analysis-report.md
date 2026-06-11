# 🌰 ETH/BTC Market Data Challenge — Suspicious Pattern Analysis

**Dataset**: `eth-btc-orderbooks.csv` (188 snapshots) + `eth-btc-trades.csv` (845 trades)  
**Period**: September 1–3, 2025 (UTC)  
**Pair**: ETH/BTC (~0.038–0.041 BTC/ETH range)

---

## 🌰 Executive Summary

Analysis of the provided ETH/BTC orderbook and trade datasets reveals four independent anomalies that are individually suspicious and collectively inconsistent with organic market activity:

1. **175,000:1 buy/sell volume ratio**: Buy-side trades account for 168,298 ETH in volume versus 0.96 ETH on the sell side — a ratio that cannot arise naturally as every executed trade requires a counterparty.
2. **Phantom order book liquidity**: 17 ask-side and 15 bid-side levels are pixel-identical across all 188 snapshots spanning 72+ hours — levels that never change price, never change size, and are never exhausted by any trade.
3. **Repeated algorithmic buy sizes**: Six distinct large-ETH sizes appear 4–5× each in the trade record, exclusively on the BUY side, across different prices and timestamps.
4. **Benford's Law failure**: Trade sizes fail Benford's Law significantly (χ²=63.3, p≈1×10⁻¹¹), with the observed first-digit distribution systematically over-representing digits 3–7 — a signature of algorithmically generated round-number sizing.

---

## 🌰 Methodology

All analysis uses the provided CSV files with no external data sources.

**Metrics applied:**

| Metric | Purpose |
|--------|---------|
| Buy/sell count and volume ratio | Directional imbalance detection |
| Per-level order book persistence across snapshots | Phantom liquidity / spoofing detection |
| Trade size repetition analysis | Algorithmic order pattern detection |
| Benford's First-Digit Law on trade sizes | Synthetic trade generation |
| Inter-trade timing distribution | Burst execution / bot detection |
| Outside-spread trade rate | Order book consistency validation |

---

## 🌰 Findings

### 1. 🌰 Extreme Buy/Sell Volume Asymmetry

![ETH/BTC Suspicious Pattern Analysis](eth-btc-analysis.png)

| Metric | Buy | Sell |
|--------|-----|------|
| Trade count | 720 (85.2%) | 125 (14.8%) |
| Total ETH volume | **168,297.80 ETH** | **0.96 ETH** |
| Average trade size | 233.75 ETH | 0.0077 ETH |
| Volume ratio | **175,312×** more buy volume |

In any real market, executed buy volume must equal executed sell volume, because every trade requires both a buyer and a seller. The 175,000:1 ratio indicates that the trade feed is either:

- Capturing only one side of matched trades (taker-only feed with non-representative sampling), or
- Artificially inflated with synthetic buy-side entries that have no corresponding sell counterparty.

Compounding the imbalance: the average buy trade (233 ETH, ~$9,000 at prevailing prices) is 30,000× larger than the average sell trade (0.0077 ETH, ~$0.31). This divergence in per-trade size across sides is inconsistent with an organic order flow mix.

---

### 2. 🌰 Phantom Order Book Liquidity (Spoofing via Stale Levels)

The most structurally anomalous finding is the complete immobility of 32 order book levels (17 ask, 15 bid) across every one of the 188 orderbook snapshots — a span of 72+ hours.

**Examples of frozen ask levels:**

| Price (BTC/ETH) | Size (ETH) | Snapshots unchanged |
|----------------|-----------|-------------------|
| 0.04109000 | 0.00249469 | 188/188 (100%) |
| 0.04112342 | 0.00935766 | 188/188 (100%) |
| 0.04129712 | 0.02982162 | 188/188 (100%) |
| 0.04152000 | 0.00024939 | 188/188 (100%) |
| 0.04157000 | 0.00124909 | 188/188 (100%) |
| 0.04169613 | 0.00200000 | 188/188 (100%) |

In a functioning market, any order at a resting level would be cancelled, partially filled, or re-priced as the market moves across a 72-hour window. The ETH/BTC price ranged from 0.0388 to 0.0410 during this period — meaning these ask levels were periodically in-the-money relative to the prevailing mid-price, yet were never executed.

This pattern is consistent with **phantom liquidity** — orders placed not to trade, but to create the visual appearance of depth, then immediately re-placed if ever threatened. This constitutes spoofing under most jurisdictions' market manipulation frameworks.

---

### 3. 🌰 Repeated Algorithmic Buy Sizes

Six ETH sizes appear 4 or more times in the buy-side trade record:

| Size (ETH) | Count | Side | Note |
|-----------|-------|------|------|
| 0.000261 | 13× | 6 BUY + 7 SELL | Only small-size size with mixed sides |
| 70.470000 | 5× | BUY only | All at different prices |
| 137.808000 | 5× | BUY only | All at different prices |
| 399.330000 | 5× | BUY only | All at different prices |
| 187.920000 | 4× | BUY only | All at different prices |
| 62.640000 | 4× | BUY only | All at different prices |
| 101.790000 | 4× | BUY only | All at different prices |

The large-ETH repeated sizes (62–399 ETH) are exclusively buy-side. The probability of six distinct sizes each appearing 4–5 times by chance in an 845-trade dataset, with all occurrences on the same side, is extremely low under a random distribution. This pattern indicates a programmatic order generator using a fixed set of order sizes to simulate large-account accumulation.

---

### 4. 🌰 Benford's Law Failure in Trade Sizes

Benford's Law predicts that the leading digit d of naturally occurring numerical datasets appears with frequency log₁₀(1 + 1/d). Synthetic or algorithmically-constrained datasets typically deviate from this distribution.

| Metric | χ² (df=8) | p-value | Interpretation |
|--------|----------|---------|----------------|
| Trade sizes | **63.3** | **≈ 1.1 × 10⁻¹¹** | ❌ Fails — algorithmically constrained |
| Trade prices | **3292.6** | ≈ 0 | ❌ Fails — expected for prices in a narrow range |

The trade size failure (χ²=63.3) is the informative signal — prices failing Benford's Law is expected in a narrow-range asset (0.038–0.041 range naturally over-represents digit 3 and 4). Trade sizes, however, should span many orders of magnitude in a real market (from retail micro-lots to institutional blocks), producing near-Benford distributions.

The observed first-digit distribution is over-weighted on digits 3–7 relative to Benford expectation, consistent with a fixed menu of algorithmically generated sizes.

---

### 5. 🌰 Trade Timing Bursts

Of the 844 inter-trade intervals, **91 pairs** (10.8%) have a gap of less than 1 second, and numerous clusters occur at the exact same timestamp (0.0 seconds apart).

The most concentrated burst: **9 consecutive sell trades executed at 2025-09-01 16:16:46 UTC**, all at prices 0.040079–0.040300, with aggregate volume of ~0.04 ETH. This sub-second sell cluster pattern, at declining prices and micro-sizes, is consistent with algorithmic order routing rather than human execution.

---

### 6. 🌰 Outside-Spread Trade Rate

**133 of 845 trades (15.7%)** executed at prices outside the prevailing bid-ask spread at the time of execution. The two largest buy trades — 514 ETH at 0.040915 and 521 ETH at 0.040681 — executed above the best ask level visible in the order book.

While some latency between trade execution and book snapshot can explain minor outside-spread trades, a 15.7% rate across the full dataset — including large trades that exceed the visible best ask — suggests the trade data and orderbook data were generated independently rather than reflecting genuine interaction with the same order book.

---

## 🌰 Summary of Anomalies

| Finding | Value | Significance |
|---------|-------|-------------|
| Buy/sell volume ratio | 175,312:1 | Structurally impossible in a balanced market |
| Frozen order book levels | 32 levels (17 ask, 15 bid) | Phantom liquidity / spoofing across 72+ hours |
| Repeated buy sizes (≥4×) | 6 distinct sizes, BUY-only | Algorithmic programmatic accumulation |
| Benford χ² on trade sizes | 63.3 (p≈10⁻¹¹) | Algorithmically constrained sizing |
| Outside-spread trade rate | 15.7% | Internally inconsistent trade/book data |
| Same-second trade bursts | 91 pairs <1s | Bot execution, not human trading |

No single metric is sufficient proof of manipulation in isolation. Collectively, the convergent evidence across five independent dimensions points to **coordinated artificial market activity**: synthetic buy-volume generation (inflating apparent demand), phantom order book depth (creating false liquidity signals), and programmatic order sizing (masking the mechanical origin of the trades).

---

## 🌰 Reproduction

All analysis is reproducible using the provided CSV files.

**Libraries**: `numpy`, `pandas`, `matplotlib`, `scipy`

```python
import ast, numpy as np, pandas as pd
from scipy import stats

tr = pd.read_csv('eth-btc-trades.csv', parse_dates=['timestamp'])
ob = pd.read_csv('eth-btc-orderbooks.csv', parse_dates=['timestamp'])

# Key check: buy/sell volume ratio
buy_vol  = tr[tr['side']=='BUY']['size'].sum()
sell_vol = tr[tr['side']=='SELL']['size'].sum()
print(f"Buy/sell ratio: {buy_vol/sell_vol:.0f}:1")

# Key check: frozen ask levels
def parse_book_side(s):
    try: return ast.literal_eval(s)
    except: return []
ob['asks_parsed'] = ob['asks'].apply(parse_book_side)
all_ask_levels = {}
for _, row in ob.iterrows():
    for level in row['asks_parsed']:
        key = (round(level['price'],8), round(level['size'],8))
        all_ask_levels[key] = all_ask_levels.get(key, 0) + 1
frozen = sum(1 for v in all_ask_levels.values() if v == len(ob))
print(f"Frozen ask levels (all snapshots): {frozen}")
```
