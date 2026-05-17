"""
ETH/BTC Market Analysis: Suspicious Trading Patterns
Ryder Mawby | rydermawby@berkeley.edu | rydermawby.com
Inca Digital / DNI Challenge #492 Submission

Note: Analysis was originally done in R (tidyverse/ggplot2) (see analysis.R).
This script is a Python translation included for reproducibility and accessibility.
All findings and figures are consistent across both implementations.
"""

import pandas as pd
import ast
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import warnings
warnings.filterwarnings('ignore')

# ── Data Loading 
trades = pd.read_csv('eth-btc-trades.csv')
trades['timestamp'] = pd.to_datetime(trades['timestamp'], utc=True)
trades = trades.sort_values('timestamp').reset_index(drop=True)

ob = pd.read_csv('eth-btc-orderbooks.csv')
ob['timestamp'] = pd.to_datetime(ob['timestamp'], utc=True)
ob = ob.sort_values('timestamp').reset_index(drop=True)

print(f"Trades: {len(trades)} | Orderbook snapshots: {len(ob)}")
print(f"Period: {trades['timestamp'].min().date()} to {trades['timestamp'].max().date()}")

# ── Orderbook Feature Extraction
def best_ask(row):
    try:
        return min(a['price'] for a in ast.literal_eval(row))
    except:
        return np.nan

def best_bid(row):
    try:
        return max(b['price'] for b in ast.literal_eval(row))
    except:
        return np.nan

def total_size(row):
    try:
        return sum(x['size'] for x in ast.literal_eval(row))
    except:
        return np.nan

ob['best_ask']    = ob['asks'].apply(best_ask)
ob['best_bid']    = ob['bids'].apply(best_bid)
ob['spread_pct']  = (ob['best_ask'] - ob['best_bid']) / ob['best_ask'] * 100
ob['mid']         = (ob['best_ask'] + ob['best_bid']) / 2
ob['bid_size']    = ob['bids'].apply(total_size)
ob['ask_size']    = ob['asks'].apply(total_size)
ob['imbalance']   = (ob['bid_size'] - ob['ask_size']) / (ob['bid_size'] + ob['ask_size'])

# ── Finding 1: Buy/Sell Volume Imbalance 
buy_vol  = trades[trades['side']=='BUY']['size'].sum()
sell_vol = trades[trades['side']=='SELL']['size'].sum()
print(f"\n[FINDING 1] BUY volume: {buy_vol:,.1f} ETH | SELL volume: {sell_vol:.4f} ETH")
print(f"  BUY/SELL ratio: {buy_vol/sell_vol:,.0f}:1  ← extreme imbalance")

# ── Finding 2: Persistent Bid Wall 
wall_count = ob['bids'].apply(lambda x: "0.03802, 'size': 1.1" in str(x)).sum()
print(f"\n[FINDING 2] Bid wall (1.1 ETH @ 0.03802) present in {wall_count}/{len(ob)} snapshots")
print(f"  Persistence rate: {wall_count/len(ob)*100:.1f}%  ← should rotate/fill in real markets")

# ── Finding 3: Simultaneous Timestamp Trades 
trades['time_diff'] = trades['timestamp'].diff().dt.total_seconds()
same_ts = trades[trades['time_diff'] == 0]
print(f"\n[FINDING 3] Same-timestamp trades: {len(same_ts)}/{len(trades)} ({len(same_ts)/len(trades)*100:.1f}%)")
print(f"  Largest burst: {same_ts.groupby('timestamp').size().max()} trades at single timestamp")

# ── Finding 4: Persistent Bid/Ask Imbalance 
extreme = (ob['imbalance'].abs() > 0.5).sum()
print(f"\n[FINDING 4] Extreme imbalance snapshots: {extreme}/{len(ob)} ({extreme/len(ob)*100:.1f}%)")
print(f"  Mean imbalance: {ob['imbalance'].mean():.3f} (0=neutral, 1=all bids)")

# ── Finding 5: Price Impact Correlation 
trades['next_price'] = trades['price'].shift(-1)
trades['price_impact'] = (trades['next_price'] - trades['price']).abs()
corr = trades[['size','price_impact']].corr().iloc[0,1]
print(f"\n[FINDING 5] Size-price impact correlation: {corr:.4f}")
print(f"  Near-zero → large trades not driving real price discovery")

# ── Finding 6: Hourly Volume Outliers 
trades['hour'] = trades['timestamp'].dt.hour
hourly = trades.groupby('hour')['size'].sum()
z_scores = (hourly - hourly.mean()) / hourly.std()
outliers = z_scores[z_scores > 2]
print(f"\n[FINDING 6] Outlier hours (>2σ): {outliers.index.tolist()}")
for h, z in outliers.items():
    print(f"  Hour {h:02d}: {hourly[h]:,.0f} ETH (z={z:.2f})")

# ── Visualizations 
fig, axes = plt.subplots(3, 2, figsize=(16, 18))
fig.patch.set_facecolor('#0f0e0c')
for ax in axes.flat:
    ax.set_facecolor('#1a1917')
    ax.tick_params(colors='#c0b9a8')
    for spine in ax.spines.values():
        spine.set_edgecolor('#3a3630')

RUST  = '#b5694f'
GREEN = '#5a9a6f'
MUTED = '#7a7063'
LIGHT = '#f7f4ee'

buys  = trades[trades['side']=='BUY']
sells = trades[trades['side']=='SELL']

# Chart 1: Price + trade overlay
ax = axes[0,0]
ax.plot(ob['timestamp'], ob['mid'], color=MUTED, lw=1.2, label='Mid Price', zorder=1)
ax.scatter(buys['timestamp'],  buys['price'],  color=GREEN, s=buys['size']/20,  alpha=0.5, label='BUY',  zorder=2)
ax.scatter(sells['timestamp'], sells['price'], color=RUST,  s=sells['size']*200, alpha=0.9, label='SELL', zorder=3)
ax.set_title('Price Over Time: BUY vs SELL Activity', color=LIGHT, fontweight='bold')
ax.set_ylabel('Price (ETH/BTC)', color=LIGHT)
ax.legend(facecolor='#1a1917', labelcolor=LIGHT, fontsize=9)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))
ax.tick_params(colors='#c0b9a8')

# Chart 2: Size distribution
ax = axes[0,1]
ax.hist(buys['size'],  bins=40, color=GREEN, alpha=0.7, label=f'BUY  (n={len(buys):,})', log=True)
ax.hist(sells['size'], bins=10, color=RUST,  alpha=0.9, label=f'SELL (n={len(sells):,})', log=True)
ax.set_xlim(0, 50)
ax.set_title('Trade Size Distribution (zoomed 0–50 ETH)\nSELL trades all <1 ETH; BUY range extends to 700 ETH', color=LIGHT, fontweight='bold', fontsize=9)
ax.set_xlabel('Trade Size (ETH)', color=LIGHT)
ax.set_ylabel('Count (log scale)', color=LIGHT)
ax.legend(facecolor='#1a1917', labelcolor=LIGHT)
ax.text(0.98, 0.05, 'BUY max: ~700 ETH\nSELL max: ~0.96 ETH', 
        transform=ax.transAxes, color=MUTED, fontsize=8, ha='right')

# Chart 3: Bid/Ask imbalance
ax = axes[1,0]
colors = [GREEN if x > 0 else RUST for x in ob['imbalance']]
ax.bar(ob['timestamp'], ob['imbalance'], color=colors, width=0.015, alpha=0.8)
ax.axhline(0,   color=LIGHT, lw=0.8, linestyle='--')
ax.axhline(0.5, color=RUST,  lw=1.5, linestyle=':', label='Extreme threshold (±0.5)')
ax.axhline(-0.5,color=RUST,  lw=1.5, linestyle=':')
ax.set_title(f'Bid/Ask Imbalance ({extreme}/{len(ob)} snapshots extreme)', color=LIGHT, fontweight='bold')
ax.set_ylabel('Imbalance (bid-heavy = positive)', color=LIGHT)
ax.legend(facecolor='#1a1917', labelcolor=LIGHT, fontsize=9)
ax.set_ylim(-1.1, 1.1)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))

# Chart 4: Hourly volume heatmap
ax = axes[1,1]
trades['day'] = trades['timestamp'].dt.date
pivot = trades.groupby(['day','hour'])['size'].sum().unstack(fill_value=0)
im = ax.imshow(pivot.values, aspect='auto', cmap='YlOrRd')
ax.set_title('Volume Heatmap (Hours 11 & 16 are statistical outliers)', color=LIGHT, fontweight='bold')
ax.set_xlabel('Hour of Day (UTC)', color=LIGHT)
ax.set_yticks(range(len(pivot.index)))
ax.set_yticklabels([str(d) for d in pivot.index], fontsize=8, color='#c0b9a8')
plt.colorbar(im, ax=ax, label='Volume (ETH)', shrink=0.8)

# Chart 5: Spread over time
ax = axes[2,0]
ax.plot(ob['timestamp'], ob['spread_pct'], color=RUST, lw=1.2)
ax.axhline(ob['spread_pct'].mean(), color=MUTED, lw=1, linestyle='--',
           label=f'Mean: {ob["spread_pct"].mean():.3f}%')
ax.fill_between(ob['timestamp'], ob['spread_pct'], alpha=0.3, color=RUST)
ax.set_title('Bid-Ask Spread (%) — Wide spread indicates thin real liquidity', color=LIGHT, fontweight='bold')
ax.set_ylabel('Spread (%)', color=LIGHT)
ax.legend(facecolor='#1a1917', labelcolor=LIGHT)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))

# Chart 6: Cumulative volume
ax = axes[2,1]
ts = trades.sort_values('timestamp')
buy_c  = ts[ts['side']=='BUY']['size'].cumsum()
sell_c = ts[ts['side']=='SELL']['size'].cumsum()
ax.plot(ts[ts['side']=='BUY']['timestamp'],  buy_c,  color=GREEN, lw=2, label=f'BUY: {buy_c.iloc[-1]:,.0f} ETH')
ax.plot(ts[ts['side']=='SELL']['timestamp'], sell_c, color=RUST,  lw=2, label=f'SELL: {sell_c.iloc[-1]:.2f} ETH')
ax.set_title('Cumulative Volume: 175,000:1 BUY/SELL ratio', color=LIGHT, fontweight='bold')
ax.set_ylabel('Cumulative Volume (ETH)', color=LIGHT)
ax.legend(facecolor='#1a1917', labelcolor=LIGHT)
ax.xaxis.set_major_formatter(mdates.DateFormatter('%m/%d'))

for ax in axes.flat:
    ax.tick_params(axis='x', labelsize=8, colors='#c0b9a8')
    ax.tick_params(axis='y', labelsize=8, colors='#c0b9a8')

plt.suptitle('ETH/BTC Suspicious Trading Analysis | Ryder Mawby',
             fontsize=15, fontweight='bold', color=LIGHT, y=1.01)
plt.tight_layout()

# ── Round-Trip Trade Matching
from itertools import product

buys_rt  = trades[trades['side']=='BUY'][['timestamp','price','size']].reset_index(drop=True)
sells_rt = trades[trades['side']=='SELL'][['timestamp','price','size']].reset_index(drop=True)

matches = []
for (bi, b), (si, s) in product(buys_rt.iterrows(), sells_rt.iterrows()):
    time_gap = abs((b['timestamp'] - s['timestamp']).total_seconds())
    price_diff_pct = abs(b['price'] - s['price']) / b['price'] * 100
    if time_gap <= 300 and price_diff_pct <= 0.5:  # within 5 min, within 0.5% price
        matches.append({
            'BUY Time':        b['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
            'SELL Time':       s['timestamp'].strftime('%Y-%m-%d %H:%M:%S'),
            'Gap (sec)':       int(time_gap),
            'BUY Price':       round(b['price'], 6),
            'SELL Price':      round(s['price'], 6),
            'Price Diff %':    round(price_diff_pct, 4),
            'BUY Size (ETH)':  round(b['size'], 4),
            'SELL Size (ETH)': round(s['size'], 4),
        })

matches_df = pd.DataFrame(matches).drop_duplicates().sort_values('Gap (sec)')
print(f"\n[ROUND-TRIP MATCHING] {len(matches_df)} BUY/SELL pairs within 5 min & 0.5% price")
print(matches_df.to_string(index=False))
matches_df.to_csv('round_trip_matches.csv', index=False)
print("Saved to round_trip_matches.csv")

plt.savefig('eth_btc_analysis.png', dpi=150, bbox_inches='tight', facecolor='#0f0e0c')
print("\nCharts saved to eth_btc_analysis.png")
print("Report: eth_btc_wash_trading_analysis.md")
