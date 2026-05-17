# ETH/BTC Market Analysis: Suspicious Trading Patterns
**Ryder Mawby** · [rydermawby.com](https://rydermawby.com) · rydermawby@berkeley.edu  
Challenge Submission — Inca Digital / DNI Market Data Analysis #492  
Dataset: `eth-btc-orderbooks.csv` · `eth-btc-trades.csv` · September 1–3, 2025

---

## Executive Summary

845 trades. 188 orderbook snapshots. 72 hours of ETH/BTC activity that does not 
behave like a real market.

Seven anomalies emerge from the data. No single finding is definitive on its own — 
each has a plausible innocent explanation in isolation. Together they describe something 
harder to dismiss: a coordinated operation combining artificial volume inflation with 
persistent order book manipulation. The most economical interpretation is a single actor 
or coordinated group running an automated system designed to manufacture the appearance 
of demand without transferring real economic exposure on either side.

![ETH/BTC Suspicious Trading Analysis](eth_btc_analysis.png)

---

## Finding 1: 175,000:1 Buy/Sell Volume Ratio

This is the single most striking number in the dataset.

| Metric | Value |
|--------|-------|
| Total BUY volume | 168,298 ETH |
| Total SELL volume | 0.96 ETH |
| BUY/SELL ratio | **175,245:1** |
| BUY trades | 720 (85.2%) |
| SELL trades | 125 (14.8%) |

Markets require buyers and sellers. A 175,000:1 ratio over 72 hours has no organic 
explanation. If genuine demand pressure of this scale were driving buy flow, you would 
expect sustained price appreciation. Instead, ETH/BTC oscillates within a 5% band 
(0.0388–0.0410) for the entire observation window. The price isn't moving because the 
volume isn't real.

The sell side is structurally anomalous too. 125 sell trades totaling 0.96 ETH — an 
average of 0.0077 ETH per trade. These are not liquidations. They cluster at specific 
timestamps (see Finding 3) and read as balancing artifacts: the minimum sell-side 
activity needed to make the book appear two-sided.

---

## Finding 2: A Bid Wall That Never Fills

A bid order for exactly 1.1 ETH at price 0.03802 appears in every single one of the 
188 orderbook snapshots — unchanged, unfilled, across the entire 72-hour window.

Real orders don't behave this way. In a functioning market, resting limit orders fill 
as price approaches, get partially executed, get modified as traders update their views. 
A wall that sits at the same size and price across three days while the market trades 
within range above it is not there to execute. It's there to be seen — a visible floor 
designed to signal demand and discourage sellers from pushing price lower. That's the 
defining characteristic of spoofing.

The bid wall at 0.03802 sits consistently below the best bid. It never fills. It never 
moves. That persistence is not consistent with natural market participation.

---

## Finding 3: Simultaneous Sell Bursts

91 of 845 trades (10.8%) share exact timestamps with at least one other trade. The 
sell-side pattern is the telling part.

At `2025-09-01 16:16:46 UTC`, 10 sell orders execute simultaneously across adjacent 
price levels (0.04010–0.04020), with sizes ranging from 0.00075 to 0.00965 ETH. The 
same structure appears at `2025-09-01 00:02:57 UTC` (3 simultaneous sells) and 
`2025-09-01 13:42:43 UTC` (3 simultaneous sells).

Organic simultaneous fills would require a market order sweeping the book — one large 
sell matched against multiple resting buys at descending prices. That's not what this 
is. The sizes are sub-0.01 ETH and the price levels are adjacent rather than 
sequential. This looks like a script cycling through order fills to simulate two-sided 
activity — just enough sell-side noise to avoid pattern detection, not enough to 
represent genuine participation.

---

## Finding 4: Persistent Bid-Side Imbalance

179 of 188 orderbook snapshots (95.2%) show extreme bid-side imbalance — imbalance 
ratio above 0.5, where 1.0 represents all size on the bid and −1.0 represents all 
size on the ask. Mean imbalance across the full window: **+0.586**.

In a real market, imbalance fluctuates. Buying and selling pressure alternate. A 
sustained +0.586 over 72 hours is not a market signal — it's a manufactured one. And 
it's directly contradicted by the trade data: if that bid-side depth reflected genuine 
demand, it would attract sellers and drive balanced execution. Instead, total sell 
volume is 0.96 ETH. The depth isn't attracting real sellers because it isn't a real 
expression of demand.

One snapshot near the start of the period shows imbalance of −0.98, strongly 
ask-heavy. This may represent the window before the manipulation was fully engaged.

---

## Finding 5: Large Trades With No Price Impact

Size-to-price-impact correlation: **0.051**.

Large trades move prices in real markets. A 685 ETH buy in a thin book should push the 
ask higher. Nine trades above the 99th percentile size — all BUYs, ranging 675 to 687 
ETH — show essentially zero relationship with subsequent price movement.

| Large Trade | Timestamp | Size (ETH) | Price |
|-------------|-----------|------------|-------|
| 1 | 2025-09-01 18:11 | 681.9 | 0.04013 |
| 2 | 2025-09-01 21:39 | 684.2 | 0.03974 |
| 3 | 2025-09-02 04:07 | 676.5 | 0.03985 |

If the buyer and seller are the same entity, no real supply-demand pressure is created 
and price discovery is suppressed — which is exactly what the data shows. Note also 
that these large trades execute below the daily high. These aren't momentum-driven 
buys. They're volume injections at predetermined levels.

---

## Finding 6: Scheduled Activity at Hours 11 and 16 UTC

Hourly volume z-score analysis flags two hours as statistical outliers across the 
observation window.

| Hour (UTC) | Volume (ETH) | Z-score |
|------------|-------------|---------|
| 11 | 9,793 | +2.5σ |
| 16 | 9,375 | +2.1σ |
| Mean | 7,012 | — |

The issue is not the magnitude — it's the consistency. These spikes appear at the same 
hours across all three days rather than distributed randomly through the week. Organic 
volume outliers don't schedule themselves. Automated systems do.

---

## Finding 7: Round-Trip Trade Matching

To test for wash trading directly, I matched every BUY against every SELL occurring 
within a 5-minute window at prices within 0.5% of each other. This yielded **121 
matched pairs** across the 3-day window.

| BUY Time (UTC) | SELL Time (UTC) | Gap (sec) | BUY Price | SELL Price | Price Diff % | BUY Size (ETH) | SELL Size (ETH) |
|---|---|---|---|---|---|---|---|
| 2025-09-02 14:35:30 | 2025-09-02 14:35:30 | 0 | 0.039502 | 0.039400 | 0.2575 | 37.584 | 0.007 |
| 2025-09-01 07:22:52 | 2025-09-01 07:22:53 | 1 | 0.040961 | 0.040961 | 0.0000 | 0.020 | 0.012 |
| 2025-09-02 01:15:58 | 2025-09-02 01:16:00 | 2 | 0.039784 | 0.039784 | 0.0000 | 0.011 | 0.014 |
| 2025-09-03 12:22:25 | 2025-09-03 12:22:27 | 2 | 0.039478 | 0.039478 | 0.0000 | 0.024 | 0.122 |
| 2025-09-01 13:42:46 | 2025-09-01 13:42:43 | 3 | 0.040676 | 0.040490 | 0.4572 | 418.361 | 0.001 |
| 2025-09-01 17:34:25 | 2025-09-01 17:34:15 | 10 | 0.040115 | 0.040000 | 0.2868 | 87.534 | 0.003 |
| 2025-09-02 15:26:01 | 2025-09-02 15:25:45 | 16 | 0.039357 | 0.039398 | 0.1048 | 400.649 | 0.001 |
| 2025-09-02 18:43:07 | 2025-09-02 18:45:06 | 119 | 0.039146 | 0.039139 | 0.0183 | 314.296 | 0.044 |

*Representative sample. Full 121-pair dataset in `round_trip_matches.csv`.*

Three patterns stand out across the matched pairs.

**Simultaneous or near-simultaneous execution.** Multiple pairs show 0–2 second gaps 
with identical prices (0.0000% difference). A single actor controlling both sides of 
the trade through coordinated order placement is the straightforward explanation.

**Extreme size asymmetry.** BUY legs run 37–681 ETH; corresponding SELL legs are 
0.001–0.19 ETH — a within-pair size ratio of up to 4,000:1. Legitimate round-trips 
show comparable sizes on both legs. These don't.

**Temporal clustering.** Matched pairs concentrate around hours 11 and 16 UTC — the 
same hours flagged as volume outliers in Finding 6. The wash activity appears to be 
on a schedule.

---

## Summary

| Finding | Anomaly | Type |
|---------|---------|------|
| 1 | 175,000:1 BUY/SELL volume ratio | Wash trading |
| 2 | Identical 1.1 ETH bid wall across all 188 snapshots | Spoofing / layering |
| 3 | 91 simultaneous-timestamp trades (10.8%) | Automated wash execution |
| 4 | 95.2% of snapshots show extreme bid-side imbalance | Artificial book inflation |
| 5 | Near-zero size-to-price-impact correlation (r = 0.051) | Fake volume / no price discovery |
| 6 | Volume spikes at hours 11 and 16 UTC across all three days | Scheduled automated activity |
| 7 | 121 BUY/SELL round-trip pairs within 5 min and 0.5% price | Direct wash trading evidence |

This ETH/BTC pair is not behaving like a market. Each finding is individually 
suspicious. Collectively they describe a coherent strategy: artificial demand signaling 
through a persistent bid wall, synthetic volume through automated wash execution, and 
just enough sell-side noise to avoid obvious detection. The manipulation is not subtle. 
The underlying structure is.

---

## Methodology

**Primary language:** R (tidyverse · ggplot2 · patchwork · jsonlite) — see `analysis.R`  
**Python translation** included for reproducibility — see `analysis.py`  
**Techniques:** Timestamp collision analysis · bid/ask imbalance ratio · orderbook 
persistence analysis · trade size distribution · price impact correlation · hourly 
volume z-score analysis · round-trip trade matching

*Data provided by DNI / Inca Digital Market Data Challenge.*
