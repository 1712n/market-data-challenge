# ETH/BTC Market Analysis: Suspicious Trading Patterns
**Ryder Mawby** · [rydermawby.com](https://rydermawby.com) · rydermawby@berkeley.edu  
Challenge Submission — Inca Digital / DNI Market Data Analysis #492  
Dataset: `eth-btc-orderbooks.csv` · `eth-btc-trades.csv` · September 1–3, 2025

---

## Executive Summary

845 trades. 188 orderbook snapshots. 72 hours of ETH/BTC activity that does not behave like a real market.

Six anomalies emerge from the data. No single finding is definitive on its own. Taken individually, each provides a contributory explanation. As a whole, they describe something harder to dismiss: a coordinated operation combining artificial volume inflation with persistent order book manipulation. The most economical interpretation is a single actor or coordinated group running an automated system designed to manufacture the appearance of demand without transferring real economic exposure on either side.

![ETH/BTC Suspicious Trading Analysis](eth_btc_analysis.png)

---

## Finding 1: 175,000:1 Buy/Sell Volume Ratio

This is perhaps the single most striking number in the dataset.

| Metric | Value |
|--------|-------|
| Total BUY volume | 168,298 ETH |
| Total SELL volume | 0.96 ETH |
| BUY/SELL ratio | **175,245:1** |
| BUY trades | 720 (85.2%) |
| SELL trades | 125 (14.8%) |

Markets require buyers and sellers. A 175,000:1 ratio over 72 hours has no organic explanation. If genuine demand pressure of this scale were driving the buy flow, you would expect sustained price appreciation. Instead, ETH/BTC oscillates within a 5% band (0.0388–0.0410) throughout the entire observation window. The price is not moving because the volume is not real.

The sell side is structurally anomalous too. 125 sell trades totaling 0.96 ETH: an average of 0.0077 ETH per trade. These are not liquidations. They cluster at specific timestamps (see Finding 3) and look like balancing artifacts: the minimum sell-side activity needed to make the book appear two-sided.

---

## Finding 2: A Bid Wall That Never Fills

A bid order for exactly 1.1 ETH at price 0.03802 appears in every single one of the 188 orderbook snapshots: unchanged, unfilled, for the entire 72-hour window.

Real orders don't behave this way. In a functioning market, resting limit orders get filled as price approaches, partially executed, modified as traders update their views. A wall that sits at the same size and price across three days while the market trades within range above it is not there to execute. It is there to be seen—a visible floor designed to signal demand and discourage sellers from pushing price lower. This is the defining characteristic of spoofing.

The bid wall at 0.03802 sits consistently below the best bid. It never fills. It never moves. That persistence is not consistent with natural market participation.

---

## Finding 3: Simultaneous Sell Bursts

91 of 845 trades (10.8%) share exact timestamps with at least one other trade. The sell-side pattern is the telling part.

At `2025-09-01 16:16:46 UTC`, 10 sell orders execute simultaneously: prices between 0.04010 and 0.04020, sizes ranging from 0.00075 to 0.00965 ETH. The same structure appears at `2025-09-01 00:02:57 UTC` (3 simultaneous sells) and `2025-09-01 13:42:43 UTC` (3 simultaneous sells).

Organic simultaneous fills at multiple price levels would require a market order sweeping the book: one large sell matched against multiple resting buys at descending prices. This does not appear to be an organic simultaneous fill: the sizes are sub-0.01 ETH and the price levels are adjacent, not sequential. This looks like a script cycling through order fills to mimic two-sided activity. In other words, the actor is attempting to exhibit enough sell-side noise to avoid pattern detection, not enough to represent genuine participation.

---

## Finding 4: Persistent Bid-Side Imbalance

179 of 188 orderbook snapshots (95.2%) show extreme bid-side imbalance — imbalance ratio above 0.5, where 1.0 represents all size on the bid side and −1.0 represents all size on the ask side. Mean imbalance across the full window: **+0.586**.

In a real market, imbalance fluctuates. Buying pressure and selling pressure alternate. A sustained +0.586 across 72 hours is not a market signal, but a manufactured one. And it is directly contradicted by the trade data: if that bid-side depth were genuine demand, it would attract sellers and drive balanced execution. Instead, sell volume is 0.96 ETH. The depth is not attracting real sellers because it is not a real expression of demand.

One snapshot at the start of the period shows imbalance of −0.98, strongly ask-heavy. This may represent the window before the manipulation was fully executed.

---

## Finding 5: Large Trades With No Price Impact

Size-to-price-impact correlation: **0.051**.

In a real market, large trades move prices. A 685 ETH buy in a thin book should push the ask higher. Nine trades above the 99th percentile size, all BUYs, ranging 675 to 687 ETH, show essentially zero relationship with subsequent price movement.

| Large Trade | Timestamp | Size (ETH) | Price |
|-------------|-----------|------------|-------|
| 1 | 2025-09-01 18:11 | 681.9 | 0.04013 |
| 2 | 2025-09-01 21:39 | 684.2 | 0.03974 |
| 3 | 2025-09-02 04:07 | 676.5 | 0.03985 |

If the buyer and seller are the same entity, no real supply-demand pressure is created and price discovery is suppressed, which is exactly what the data shows. Note also that these large trades execute *below* the daily high. These are not buys driven by momentum, they're volume injections at predetermined levels.

---

## Finding 6: Scheduled Activity at Hours 11 and 16 UTC

Hourly volume z-score analysis flags two hours as statistical outliers across the observation window.

| Hour (UTC) | Volume (ETH) | Z-score |
|------------|-------------|---------|
| 11 | 9,793 | +2.5σ |
| 16 | 9,375 | +2.1σ |
| Mean | 7,012 | — |

The issue visible here is not the magnitude, but the consistency. These spikes appear at the same hours across all three days of the observation window rather than distributed randomly. Organic volume outliers do not schedule themselves. Automated systems do.

---

## Summary

| Finding | Anomaly | Type |
|---------|---------|------|
| 1 | 175,000:1 BUY/SELL volume ratio | Wash trading |
| 2 | Identical 1.1 ETH bid wall in all 188 snapshots | Spoofing / layering |
| 3 | 91 simultaneous-timestamp trades (10.8%) | Automated wash execution |
| 4 | 95.2% of snapshots show extreme bid-side imbalance | Artificial book inflation |
| 5 | Near-zero size-to-price-impact correlation | Fake volume / no price discovery |
| 6 | Volume spikes at hours 11 and 16 UTC across all three days | Scheduled automated activity |

The ETH/BTC pair in this dataset is not behaving like a market. Each finding is individually suspicious. Collectively they describe a coherent strategy: artificial demand signaling through a persistent bid wall, synthetic volume through automated wash execution, and just enough sell-side noise to avoid obvious detection. The manipulation is not subtle, but the underlying structure raises a red flag.

---

## Methodology

**Primary language:** R (tidyverse · ggplot2 · patchwork · jsonlite) — see `analysis.R`  
**Python translation** included for reproducibility — see `analysis.py`  
**Techniques:** Timestamp collision analysis · bid/ask imbalance ratio computation · orderbook persistence analysis · trade size distribution · price impact correlation · hourly volume z-score analysis

*Data provided by DNI / Inca Digital Market Data Challenge.*
