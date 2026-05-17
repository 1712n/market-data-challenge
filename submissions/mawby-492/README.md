# ETH/BTC Wash Trading Analysis
**Ryder Mawby** · rydermawby@berkeley.edu · [rydermawby.com](https://rydermawby.com)

Seven anomalies, none individually conclusive, collectively describing a market that is not behaving like one: 175,000:1 BUY/SELL volume ratio, a bid wall at 0.03802 present and unfilled across all 188 orderbook snapshots, 10.8% simultaneous-timestamp trades, 95.2% extreme bid-side imbalance, near-zero price impact correlation, scheduled volume spikes at hours 11 and 16 UTC, and 121 matched BUY/SELL round-trip pairs within a 5-minute window — direct evidence of wash trading.

Full report: [`eth_btc_wash_trading_analysis.md`](eth_btc_wash_trading_analysis.md)  
Primary analysis in R (tidyverse/ggplot2): [`analysis.R`](analysis.R)  
Python translation for reproducibility: [`analysis.py`](analysis.py)  
Round-trip match dataset: [`round_trip_matches.csv`](round_trip_matches.csv)
