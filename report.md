# Market Data Analysis for Suspicious Patterns

## Key Statistics

| Metric | Value |
|--------|-------|
| Total trades | 845 (720 BUY / 125 SELL) |
| Total BUY volume | 168,297.8 ETH |
| Total SELL volume | 0.96 ETH |
| BUY/SELL volume ratio | 175,245× |
| Micro-sells under 0.1 ETH | 122 out of 125 total sells |
| Order book snapshots with frozen bids | 119 out of 188 (63%) |
| Average BUY trade size | 233.7 ETH |
| Average SELL trade size | 0.008 ETH |

---

## Finding 1 — Wash Trading

![Alt text](images/chart2_size_distribution.png)

The single most jarring number in this dataset is the buy/sell volume ratio: **175,245 to 1**. Over 72 hours, 168,297 ETH was bought and just 0.96 ETH was sold. That is not a rounding error — it is a difference of five orders of magnitude.

In any genuine two-sided market, buy and sell volumes converge over time. Every trade has both a buyer and a seller, and while short-term imbalances are normal, a 72-hour window that looks like this is not. The most straightforward explanation is that a single entity — or a group of coordinated accounts — controls both sides of these trades. The "buys" and "sells" are not two parties exchanging value; they are one party moving ETH between its own accounts to generate the appearance of trading activity.

The anatomy of the sell side confirms this. Of the 125 sell trades, 122 are under 0.1 ETH, with a mean size of 0.008 ETH. Nobody books a profit by selling 0.008 ETH. These are not genuine sells — they serve as order book probes, price anchors, or wash-trade receipts on the sell side of an account that also controls the buying.

Two instances stand out particularly sharply: a sell order immediately followed within 0–3 seconds by a buy order at nearly the same price, where the buy was **1.3 million times** and **5,620 times** larger than the preceding sell, respectively. That kind of sequence is the clearest signature of a single actor doing both sides.

---

## Finding 2 — Pump-and-Dump Cycling

![Alt text](images/chart3_pump_dump.png)

The price action on September 1 between roughly 15:30 and 17:00 UTC shows a textbook pump-and-dump structure, repeated in compressed form multiple times within the same two-hour window.

The sequence goes like this:

1. A large block buy pushes the price up.
2. A cluster of micro-sells arrives within seconds and knocks the price down slightly.
3. An even larger buy immediately absorbs the dip and pushes price higher again.
4. Repeat.

### Specific Data Examples:

- **15:38–15:44 UTC:** Two buy orders totalling 524 ETH push price to ~0.04071.  
- **15:52 UTC:** Three micro-sells land within a single second at 0.04040 and create a visible dip.  
- **15:55 UTC:** A 224 ETH buy absorbs it.  

- **16:11 UTC:** 621 ETH buy.  
- **16:16:45–16:16:46 UTC:** Ten separate sell orders hit across multiple price levels. Price drops to ~0.04008.  
- **Following 15 minutes:** Buys of 674 ETH, 354 ETH, 335 ETH, 561 ETH, and 335 ETH arrive in sequence, driving a sustained recovery.

A second similar episode occurs around 20:30 UTC on September 1, where price drops from 0.04015 to 0.03968 on a cluster of micro-sells before being recovered with buy orders.

**Observation:** Micro-sells are not profit-taking. They exist to create the dip for the operator to buy back at the depressed price.

---

## Finding 3 — Bid-Side Spoofing

![Alt text](images/chart4_frozen_orderbook.png)

The order book tells a story that is hard to explain innocently. Out of 188 snapshots taken at roughly 18-minute intervals, **119 (63%)** show a bid side completely identical to the previous snapshot — same 50 levels, same prices, same sizes.

By contrast, the ask side updated in 172 of 188 snapshots. The market was moving on the sell side, prices were changing, trades were happening — yet the bid book sat frozen, sometimes for six consecutive hours.

**Longest freeze:** 19 consecutive snapshots from September 2 20:00 UTC through September 3 02:12 UTC.

This pattern is consistent with bid-side spoofing. Large orders are placed on the buy side to create the impression of strong demand — making the market look bullish — but if bids never fill, they are **not real liquidity**.

Supporting data: Total ETH queued on the bid side averaged ~4× larger than the ask side (average ratio 3.97:1) over 72 hours.

---

## Finding 4 — Algorithmic Price Crash and Recovery

![Alt text](images/chart5_sep3_crash.png)

The events of September 3 highlight manipulation due to structured crash-and-recovery.

- **07:27–07:28 UTC:** Eight sell orders arrive in 38 seconds, total 0.011 ETH.  
- Price walks down from 0.03900 → 0.03880 (−0.77%)  
- **38 seconds later:** 449 ETH buy lands, absorbing the crash.

From 14:00 UTC onward:

- Buy orders arrive **with striking regularity**: median interval 318 seconds (~5m18s)  
- Interquartile range: 295–341 seconds  
- 94 buy trades in 10 hours.  
- Conclusion: Algorithmic, not human, execution.

---

## Supporting Charts

![Alt text](images/chart1_overview.png)

- Full period overview: **price, hourly volume, bid/ask levels across all three days**  
- Red shading: pump-and-dump windows  
- Orange shading: September 3 crash period

![Alt text](images/chart6_spread.png)

- Bid-ask spread over full period and zoomed into Sep 3: near-zero spreads during crash window indicate **artificially tight spreads** to trigger stop-loss orders.

---

## Conclusions

This dataset **does not resemble a functioning market**. Evidence points to:

- Single actor (possibly multiple accounts) controlling price and volume  
- Wash trading inflates activity  
- Pump-and-dump cycling creates exploitable short-term volatility  
- Bid-side spoofing maintains appearance of strong demand  
- Algorithmic crash-and-recovery shows automated execution



---

## Recommended Next Steps

1. Flag all accounts associated with micro-sell orders for identity review  
2. Cross-reference buy and sell account IDs for potential common ownership  
3. Pull order submission and cancellation logs for bid-side book to confirm if frozen bids were ever genuine