# DATA EXPLORATION & CLEANING


import pandas as pd
import numpy as np
import ast

# --- Load raw CSVs ---
trades = pd.read_csv('eth-btc-trades.csv')
books  = pd.read_csv('eth-btc-orderbooks.csv')

# --- Inspect structure ---
print(trades.shape)          # (845, 4)
print(trades.dtypes)         # timestamp str, price float, size float, side str
print(trades.head(5))
print(trades.describe())

print(books.shape)           # (188, 3)
print(books.dtypes)          # timestamp str, asks str, bids str
print(books.head(5))

# --- Parse timestamps and sort chronologically ---
trades['timestamp'] = pd.to_datetime(trades['timestamp'], utc=True)
trades = trades.sort_values('timestamp').reset_index(drop=True)

books['timestamp'] = pd.to_datetime(books['timestamp'], utc=True)
books = books.sort_values('timestamp').reset_index(drop=True)

# --- Parse order book JSON strings into Python lists of dicts ---
# Each cell looks like: [{'price': 0.041, 'size': 0.002}, ...]
books['asks_parsed'] = books['asks'].apply(ast.literal_eval)
books['bids_parsed'] = books['bids'].apply(ast.literal_eval)

# --- Extract best bid / best ask (first level = closest to mid) ---
books['best_ask'] = books['asks_parsed'].apply(lambda x: x[0]['price'] if x else None)
books['best_bid'] = books['bids_parsed'].apply(lambda x: x[0]['price'] if x else None)
books['spread']   = books['best_ask'] - books['best_bid']
books['mid']      = (books['best_ask'] + books['best_bid']) / 2


# ANALYSIS


# 1: BUY/SELL VOLUME IMBALANCE


buy_vol  = trades[trades['side'] == 'BUY']['size'].sum()
sell_vol = trades[trades['side'] == 'SELL']['size'].sum()
print(f"Total BUY volume:  {buy_vol:.2f} ETH")
print(f"Total SELL volume: {sell_vol:.4f} ETH")
print(f"BUY/SELL ratio:    {buy_vol / sell_vol:,.0f}x")
# Result: 175,245x imbalance

# Size distribution by side
buy_sizes  = trades[trades['side'] == 'BUY']['size']
sell_sizes = trades[trades['side'] == 'SELL']['size']
print(f"BUY  — mean: {buy_sizes.mean():.2f},  median: {buy_sizes.median():.2f},  max: {buy_sizes.max():.2f}")
print(f"SELL — mean: {sell_sizes.mean():.4f}, median: {sell_sizes.median():.4f}, max: {sell_sizes.max():.4f}")

# Count micro-sells (below 0.1 ETH — essentially dust)
micro_sells = trades[(trades['side'] == 'SELL') & (trades['size'] < 0.1)]
print(f"Micro SELLs: {len(micro_sells)} of {len(trades[trades['side']=='SELL'])} total sells")


# 2: HOURLY VOLUME SPIKES


trades['hour'] = trades['timestamp'].dt.floor('h')
hourly = trades.groupby('hour')['size'].sum()
mean_vol, std_vol = hourly.mean(), hourly.std()

# Flag hours more than 2 standard deviations above the mean
spikes = hourly[hourly > mean_vol + 2 * std_vol]
print(f"Hourly mean: {mean_vol:.2f} ETH, std: {std_vol:.2f} ETH")
print("Volume spike hours:", spikes)


# 3: WASH TRADING — RAPID BUY/SELL REVERSALS


# Add lag columns to compare each trade with the one immediately before it
trades['prev_side']  = trades['side'].shift(1)
trades['prev_price'] = trades['price'].shift(1)
trades['prev_size']  = trades['size'].shift(1)
trades['time_diff']  = trades['timestamp'].diff().dt.total_seconds()

# Flag: opposite side, nearly same price, within 10 seconds
rapid_reversals = trades[
    (trades['time_diff'] <= 10) &
    (trades['side'] != trades['prev_side']) &
    (abs(trades['price'] - trades['prev_price']) <= 0.0005)
]
print(f"Rapid reversals found: {len(rapid_reversals)}")

# Narrower filter: SELL immediately before a large BUY (classic wash pair)
wash_candidates = trades[
    (trades['side'] == 'BUY') &
    (trades['prev_side'] == 'SELL') &
    (trades['time_diff'] <= 5) &
    (abs(trades['price'] - trades['prev_price']) <= 0.0005)
]
print(wash_candidates[['timestamp', 'price', 'size', 'side', 'time_diff', 'prev_size']])


# 4: PRICE MOVEMENTS — PUMP & DUMP DETECTION


# Resample to 30-minute OHLCV candles
trades_indexed = trades.set_index('timestamp')
ohlcv = trades_indexed['price'].resample('30min').agg(['first', 'last', 'min', 'max'])
ohlcv['vol']     = trades_indexed['size'].resample('30min').sum()
ohlcv['pct_chg'] = ((ohlcv['last'] - ohlcv['first']) / ohlcv['first']) * 100
print(ohlcv.to_string())

# Large single-trade price jumps (>0.5%)
trades['price_chg_pct'] = trades['price'].pct_change() * 100
big_moves = trades[abs(trades['price_chg_pct']) > 0.5]
print(big_moves[['timestamp', 'price', 'price_chg_pct', 'size', 'side']].head(10))

# Zoom into the Sep 1 pump window
pump_window = trades[
    (trades['timestamp'] >= '2025-09-01 15:30') &
    (trades['timestamp'] <= '2025-09-01 17:00')
]
print(pump_window[['timestamp', 'price', 'size', 'side']].to_string())


# 5: ORDER BOOK — FROZEN BID DETECTION (SPOOFING SIGNAL)


# Count how many unique bid/ask states exist across all snapshots
print(f"Unique bid states:  {books['bids'].nunique()} of {len(books)} snapshots")
print(f"Unique ask states: {books['asks'].nunique()} of {len(books)} snapshots")

# Flag consecutive snapshots where bids didn't change at all
books['bid_changed'] = books['bids'] != books['bids'].shift(1)
frozen_count = (~books['bid_changed']).sum()
print(f"Frozen bid snapshots: {frozen_count} ({frozen_count/len(books)*100:.0f}%)")

# Group consecutive identical-bid periods and measure run lengths
books['bid_run'] = (~books['bid_changed']).cumsum()
run_lengths = books.groupby('bid_run').size()
print("Longest freeze runs:")
print(run_lengths.sort_values(ascending=False).head(10))

# Inspect the longest freeze (run #48, 19 snapshots)
run48 = books[books['bid_run'] == 48]
print(run48[['timestamp', 'best_bid', 'best_ask']].to_string())


# 6: ORDER BOOK DEPTH RATIO (BID HEAVY = ARTIFICIAL DEMAND SIGNAL)


def total_depth(levels):
    return sum(l['size'] for l in levels)

books['ask_depth']   = books['asks_parsed'].apply(total_depth)
books['bid_depth']   = books['bids_parsed'].apply(total_depth)
books['depth_ratio'] = books['bid_depth'] / books['ask_depth']

print("Bid/Ask depth ratio:")
print(books['depth_ratio'].describe())
# Mean: 3.97 → bids are persistently ~4x larger than asks


# 7: SEP 3 CRASH — MICRO-SELL CASCADE


crash_window = trades[
    (trades['timestamp'] >= '2025-09-03 07:00') &
    (trades['timestamp'] <= '2025-09-03 09:00')
]
print(crash_window[['timestamp', 'price', 'size', 'side']].to_string())


# 8: BOT DETECTION — TRADE INTERVAL REGULARITY

# Measure gaps between consecutive BUY trades during the Sep 3 recovery
recovery = trades[
    (trades['timestamp'] >= '2025-09-03 14:00') &
    (trades['side'] == 'BUY')
].copy()
recovery['interval'] = recovery['timestamp'].diff().dt.total_seconds()

print("Recovery BUY intervals:")
print(recovery['interval'].describe())
# Median: 318s, IQR: 295–341s → extremely regular, bot-like

# Coefficient of Variation (std/mean): lower = more regular
cov = recovery['interval'].std() / recovery['interval'].mean()
print(f"CoV: {cov:.3f}")  # 0.69 — tight clustering around 5-minute mark

# Compare with Sep 1 (less structured period)
sep1_buys = trades[
    (trades['timestamp'] >= '2025-09-01') &
    (trades['timestamp'] <  '2025-09-02') &
    (trades['side'] == 'BUY')
].copy()
sep1_buys['interval'] = sep1_buys['timestamp'].diff().dt.total_seconds()
print(f"Sep 1 CoV: {sep1_buys['interval'].std() / sep1_buys['interval'].mean():.3f}")


# PART 3: CHART GENERATION


import matplotlib
matplotlib.use('Agg')   # non-interactive backend for file output
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import matplotlib.patches as mpatches
from matplotlib.patches import Patch


# CHART 1: Full Period Overview (Price + Volume + Bid/Ask)


fig, axes = plt.subplots(3, 1, figsize=(14, 12), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

buy_trades  = trades[trades['side'] == 'BUY']
sell_trades = trades[trades['side'] == 'SELL']

# -- Top panel: price line + scatter coloured by side, size scaled to trade volume --
ax1 = axes[0]
ax1.set_facecolor('#0d1117')
ax1.plot(trades['timestamp'], trades['price'], color='#58a6ff', linewidth=0.8, zorder=2)
ax1.scatter(buy_trades['timestamp'],  buy_trades['price'],
            c='#3fb950', s=buy_trades['size'] / 50,  alpha=0.4, zorder=3, label='BUY')
ax1.scatter(sell_trades['timestamp'], sell_trades['price'],
            c='#f85149', s=sell_trades['size'] * 100 + 5, alpha=0.7, zorder=3, label='SELL')

# Shade suspicious windows
ax1.axvspan(pd.Timestamp('2025-09-01 15:30', tz='UTC'),
            pd.Timestamp('2025-09-01 17:00', tz='UTC'), alpha=0.15, color='#f85149', label='Pump & Dump')
ax1.axvspan(pd.Timestamp('2025-09-01 20:20', tz='UTC'),
            pd.Timestamp('2025-09-01 21:10', tz='UTC'), alpha=0.15, color='#f85149')
ax1.axvspan(pd.Timestamp('2025-09-03 07:00', tz='UTC'),
            pd.Timestamp('2025-09-03 10:00', tz='UTC'), alpha=0.15, color='#f0883e', label='Price Crash')

ax1.set_ylabel('Price (ETH/BTC)', color='#c9d1d9', fontsize=10)
ax1.tick_params(colors='#8b949e')
ax1.spines[:].set_color('#30363d')
ax1.grid(alpha=0.15, color='#30363d')
ax1.legend(loc='lower right', facecolor='#161b22', edgecolor='#30363d',
           labelcolor='#c9d1d9', fontsize=8)
ax1.set_title('ETH/BTC Market Overview: Sep 1–3, 2025',
              color='#e6edf3', fontsize=13, fontweight='bold', pad=10)

# -- Middle panel: hourly BUY vs SELL volume bars --
ax2 = axes[1]
ax2.set_facecolor('#0d1117')
hourly_buy  = trades[trades['side'] == 'BUY'].groupby('hour')['size'].sum()
hourly_sell = trades[trades['side'] == 'SELL'].groupby('hour')['size'].sum()
ax2.bar(hourly_buy.index,  hourly_buy.values,  width=0.035, color='#3fb950', alpha=0.7, label='BUY Volume')
ax2.bar(hourly_sell.index, hourly_sell.values, width=0.035, color='#f85149', alpha=0.9, label='SELL Volume')

ax2.set_ylabel('Volume (ETH)', color='#c9d1d9', fontsize=10)
ax2.tick_params(colors='#8b949e')
ax2.spines[:].set_color('#30363d')
ax2.grid(alpha=0.15, color='#30363d')
ax2.legend(loc='upper right', facecolor='#161b22', edgecolor='#30363d',
           labelcolor='#c9d1d9', fontsize=8)
ax2.set_title('Hourly Volume: BUY vs SELL', color='#e6edf3', fontsize=11, fontweight='bold')

# -- Bottom panel: best bid and best ask over time --
ax3 = axes[2]
ax3.set_facecolor('#0d1117')
ax3.plot(books['timestamp'], books['best_bid'], color='#3fb950', linewidth=1, label='Best Bid')
ax3.plot(books['timestamp'], books['best_ask'], color='#f85149', linewidth=1, label='Best Ask')
ax3.fill_between(books['timestamp'], books['best_bid'], books['best_ask'],
                 alpha=0.2, color='#58a6ff', label='Spread')

ax3.set_ylabel('Price (ETH/BTC)', color='#c9d1d9', fontsize=10)
ax3.tick_params(colors='#8b949e')
ax3.spines[:].set_color('#30363d')
ax3.grid(alpha=0.15, color='#30363d')
ax3.legend(loc='lower right', facecolor='#161b22', edgecolor='#30363d',
           labelcolor='#c9d1d9', fontsize=8)
ax3.set_title('Order Book: Best Bid vs Best Ask', color='#e6edf3', fontsize=11, fontweight='bold')

for ax in axes:
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d\n%H:%M'))
    ax.tick_params(axis='x', colors='#8b949e', labelsize=8)

plt.tight_layout(pad=2)
plt.savefig('chart1_overview.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()


# CHART 2: BUY vs SELL Trade Size Distributions


fig, axes = plt.subplots(1, 2, figsize=(13, 5), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

for ax, sizes, color, label in [
    (axes[0], buy_sizes,  '#3fb950', 'BUY'),
    (axes[1], sell_sizes, '#f85149', 'SELL'),
]:
    ax.set_facecolor('#0d1117')
    ax.hist(sizes, bins=40, color=color, alpha=0.7, edgecolor='#0d1117')
    ax.axvline(sizes.mean(), color='#f0883e', linestyle='--', linewidth=2,
               label=f'Mean: {sizes.mean():.4f}')
    ax.set_xlabel('Trade Size (ETH)', color='#c9d1d9')
    ax.set_ylabel('Frequency',        color='#c9d1d9')
    ax.set_title(f'{label} Trade Sizes\n(n={len(sizes)}, mean={sizes.mean():.4g} ETH)',
                 color='#e6edf3', fontweight='bold')
    ax.tick_params(colors='#8b949e')
    ax.spines[:].set_color('#30363d')
    ax.grid(alpha=0.15, color='#30363d')
    ax.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')

fig.suptitle('Trade Size Distribution: Extreme Buy/Sell Asymmetry',
             color='#e6edf3', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('chart2_size_distribution.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()


# CHART 3: Pump & Dump — Sep 1, 14:30–19:00 UTC


fig, axes = plt.subplots(2, 1, figsize=(13, 8), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

window = trades[
    (trades['timestamp'] >= '2025-09-01 14:30') &
    (trades['timestamp'] <= '2025-09-01 19:00')
]
buys  = window[window['side'] == 'BUY']
sells = window[window['side'] == 'SELL']

ax = axes[0]
ax.set_facecolor('#0d1117')
ax.plot(window['timestamp'], window['price'], color='#58a6ff', linewidth=1.5, zorder=2)
ax.scatter(buys['timestamp'],  buys['price'],  c='#3fb950', s=buys['size'] / 8, alpha=0.6, zorder=3, label='BUY')
ax.scatter(sells['timestamp'], sells['price'], c='#f85149', s=50, alpha=0.9, marker='v',  zorder=3, label='SELL')

# Shade pump / dump / re-pump phases
ax.axvspan(pd.Timestamp('2025-09-01 15:38', tz='UTC'),
           pd.Timestamp('2025-09-01 15:55', tz='UTC'), alpha=0.2, color='#3fb950')
ax.axvspan(pd.Timestamp('2025-09-01 15:52', tz='UTC'),
           pd.Timestamp('2025-09-01 16:17', tz='UTC'), alpha=0.2, color='#f85149')
ax.axvspan(pd.Timestamp('2025-09-01 16:25', tz='UTC'),
           pd.Timestamp('2025-09-01 17:00', tz='UTC'), alpha=0.2, color='#3fb950')

# Annotate key events directly on chart
ax.annotate('BUY surge ~524 ETH',
            xy=(pd.Timestamp('2025-09-01 15:45', tz='UTC'), 0.04068),
            xytext=(pd.Timestamp('2025-09-01 15:10', tz='UTC'), 0.04050),
            fontsize=8, color='#3fb950',
            arrowprops=dict(arrowstyle='->', color='#3fb950'))
ax.annotate('Micro SELLs (14 orders)',
            xy=(pd.Timestamp('2025-09-01 16:16', tz='UTC'), 0.04020),
            xytext=(pd.Timestamp('2025-09-01 16:40', tz='UTC'), 0.04015),
            fontsize=8, color='#f85149',
            arrowprops=dict(arrowstyle='->', color='#f85149'))
ax.annotate('Massive BUY 674 ETH',
            xy=(pd.Timestamp('2025-09-01 16:31', tz='UTC'), 0.04030),
            xytext=(pd.Timestamp('2025-09-01 16:45', tz='UTC'), 0.04042),
            fontsize=8, color='#3fb950',
            arrowprops=dict(arrowstyle='->', color='#3fb950'))

ax.set_ylabel('Price (ETH/BTC)', color='#c9d1d9')
ax.tick_params(colors='#8b949e')
ax.spines[:].set_color('#30363d')
ax.grid(alpha=0.15, color='#30363d')
ax.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')
ax.set_title('Sep 1: Pump & Dump Pattern (14:30–19:00 UTC)',
             color='#e6edf3', fontsize=12, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

# Volume panel below
ax2 = axes[1]
ax2.set_facecolor('#0d1117')
ax2.bar(buys['timestamp'],  buys['size'],          width=0.003, color='#3fb950', alpha=0.7, label='BUY vol')
ax2.bar(sells['timestamp'], [0.5] * len(sells),   width=0.003, color='#f85149', alpha=0.9, label='SELL vol (scaled for visibility)')
ax2.set_ylabel('Volume (ETH)', color='#c9d1d9')
ax2.set_xlabel('Time (UTC)',   color='#c9d1d9')
ax2.tick_params(colors='#8b949e')
ax2.spines[:].set_color('#30363d')
ax2.grid(alpha=0.15, color='#30363d')
ax2.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

plt.tight_layout()
plt.savefig('chart3_pump_dump.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()


# CHART 4: Frozen Order Book + Depth Ratio


fig, axes = plt.subplots(2, 1, figsize=(13, 8), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

ax = axes[0]
ax.set_facecolor('#0d1117')

# Shade every interval where bids did NOT change from the previous snapshot
for i in range(len(books) - 1):
    if not books['bid_changed'].iloc[i + 1]:
        ax.axvspan(books['timestamp'].iloc[i],
                   books['timestamp'].iloc[i + 1],
                   alpha=0.25, color='#f0883e')

ax.plot(books['timestamp'], books['best_bid'], color='#3fb950', linewidth=1.5, label='Best Bid', zorder=3)
ax.plot(books['timestamp'], books['best_ask'], color='#f85149', linewidth=1,   label='Best Ask', zorder=3)

frozen_patch = Patch(facecolor='#f0883e', alpha=0.25, label='Frozen Bid (unchanged)')
ax.legend(handles=[ax.lines[0], ax.lines[1], frozen_patch],
          facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9', fontsize=8)
ax.set_ylabel('Price (ETH/BTC)', color='#c9d1d9')
ax.tick_params(colors='#8b949e')
ax.spines[:].set_color('#30363d')
ax.grid(alpha=0.15, color='#30363d')
ax.set_title('Frozen Bid-Side Order Book\n(63% of snapshots have identical, unchanged bid levels)',
             color='#e6edf3', fontsize=12, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))

# Depth ratio panel
ax2 = axes[1]
ax2.set_facecolor('#0d1117')
ax2.plot(books['timestamp'], books['depth_ratio'], color='#d2a8ff', linewidth=1.5)
ax2.axhline(1.0, color='#8b949e', linestyle='--', linewidth=1, label='Balanced (ratio=1)')
ax2.fill_between(books['timestamp'], books['depth_ratio'], 1,
                 where=books['depth_ratio'] > 1, alpha=0.3, color='#3fb950', label='Bid-heavy')
ax2.fill_between(books['timestamp'], books['depth_ratio'], 1,
                 where=books['depth_ratio'] < 1, alpha=0.3, color='#f85149', label='Ask-heavy')
ax2.set_ylabel('Bid/Ask Depth Ratio', color='#c9d1d9')
ax2.tick_params(colors='#8b949e')
ax2.spines[:].set_color('#30363d')
ax2.grid(alpha=0.15, color='#30363d')
ax2.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')
ax2.set_title('Bid/Ask Depth Ratio (persistently ~4:1 bid-heavy)',
              color='#e6edf3', fontsize=11, fontweight='bold')
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%b %d'))

plt.tight_layout()
plt.savefig('chart4_frozen_orderbook.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()


# CHART 5: Sep 3 Crash + Bot Recovery


fig, axes = plt.subplots(2, 1, figsize=(13, 8), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

crash_window = trades[
    (trades['timestamp'] >= '2025-09-03 06:00') &
    (trades['timestamp'] <= '2025-09-03 23:59')
]
buys_c  = crash_window[crash_window['side'] == 'BUY']
sells_c = crash_window[crash_window['side'] == 'SELL']

ax = axes[0]
ax.set_facecolor('#0d1117')
ax.plot(crash_window['timestamp'], crash_window['price'], color='#58a6ff', linewidth=1.2, zorder=2)
ax.scatter(buys_c['timestamp'],  buys_c['price'],  c='#3fb950', s=buys_c['size'] / 20,  alpha=0.5, zorder=3)
ax.scatter(sells_c['timestamp'], sells_c['price'], c='#f85149', s=40, alpha=0.9, marker='v', zorder=3)

ax.axvspan(pd.Timestamp('2025-09-03 07:20', tz='UTC'),
           pd.Timestamp('2025-09-03 07:30', tz='UTC'), alpha=0.3, color='#f85149', label='Micro-sell cascade')
ax.axvspan(pd.Timestamp('2025-09-03 10:00', tz='UTC'),
           pd.Timestamp('2025-09-03 14:30', tz='UTC'), alpha=0.2, color='#d2a8ff', label='Recovery phase')

ax.annotate('Micro-sell cascade\n(8 sells in 38s → −0.77%)',
            xy=(pd.Timestamp('2025-09-03 07:28', tz='UTC'), 0.03885),
            xytext=(pd.Timestamp('2025-09-03 09:30', tz='UTC'), 0.03870),
            fontsize=8, color='#f85149',
            arrowprops=dict(arrowstyle='->', color='#f85149'))
ax.annotate('Bot recovery (~5 min intervals)',
            xy=(pd.Timestamp('2025-09-03 16:00', tz='UTC'), 0.03980),
            xytext=(pd.Timestamp('2025-09-03 18:00', tz='UTC'), 0.03910),
            fontsize=8, color='#3fb950',
            arrowprops=dict(arrowstyle='->', color='#3fb950'))

ax.set_ylabel('Price (ETH/BTC)', color='#c9d1d9')
ax.tick_params(colors='#8b949e')
ax.spines[:].set_color('#30363d')
ax.grid(alpha=0.15, color='#30363d')
ax.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9', fontsize=8)
ax.set_title('Sep 3: Price Crash via Micro-Sell Cascade + Automated Recovery',
             color='#e6edf3', fontsize=12, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

# Trade interval panel (bot detection)
recovery_plot = trades[
    (trades['timestamp'] >= '2025-09-03 14:00') &
    (trades['side'] == 'BUY')
].copy()
recovery_plot['interval'] = recovery_plot['timestamp'].diff().dt.total_seconds()

ax2 = axes[1]
ax2.set_facecolor('#0d1117')
ax2.bar(recovery_plot['timestamp'].iloc[1:], recovery_plot['interval'].iloc[1:],
        width=0.003, color='#58a6ff', alpha=0.7)
ax2.axhline(300, color='#f0883e', linestyle='--', linewidth=2, label='5-min mark (300s)')
ax2.axhline(recovery_plot['interval'].mean(), color='#d2a8ff', linestyle='--', linewidth=1.5,
            label=f"Mean interval: {recovery_plot['interval'].mean():.0f}s")

ax2.set_ylabel('Seconds Between BUY Trades', color='#c9d1d9')
ax2.set_xlabel('Time (UTC)', color='#c9d1d9')
ax2.tick_params(colors='#8b949e')
ax2.spines[:].set_color('#30363d')
ax2.grid(alpha=0.15, color='#30363d')
ax2.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')
ax2.set_title('BUY Trade Intervals (Sep 3 Recovery) — Robotic ~5-min cadence',
              color='#e6edf3', fontsize=11, fontweight='bold')
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

plt.tight_layout()
plt.savefig('chart5_sep3_crash.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()


# CHART 6: Bid-Ask Spread Over Time


fig, axes = plt.subplots(2, 1, figsize=(13, 7), facecolor='#0d1117')
fig.patch.set_facecolor('#0d1117')

# Full period
ax = axes[0]
ax.set_facecolor('#0d1117')
spread_bps = books['spread'] * 10000    # convert to basis points
ax.plot(books['timestamp'], spread_bps, color='#f0883e', linewidth=1.2)
ax.fill_between(books['timestamp'], spread_bps, alpha=0.2, color='#f0883e')
ax.axhline(spread_bps.mean(), color='#8b949e', linestyle='--', linewidth=1,
           label=f"Mean: {spread_bps.mean():.1f} bps")
ax.set_ylabel('Spread (basis points)', color='#c9d1d9')
ax.tick_params(colors='#8b949e')
ax.spines[:].set_color('#30363d')
ax.grid(alpha=0.15, color='#30363d')
ax.legend(facecolor='#161b22', edgecolor='#30363d', labelcolor='#c9d1d9')
ax.set_title('Bid-Ask Spread Over Time', color='#e6edf3', fontsize=12, fontweight='bold')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d %H:%M'))
ax.tick_params(axis='x', colors='#8b949e', labelsize=8)

# Sep 3 zoom
sep3_books = books[books['timestamp'] >= '2025-09-03']
ax2 = axes[1]
ax2.set_facecolor('#0d1117')
sep3_bps = sep3_books['spread'] * 10000
ax2.plot(sep3_books['timestamp'], sep3_bps, color='#d2a8ff', linewidth=1.5)
ax2.fill_between(sep3_books['timestamp'], sep3_bps, alpha=0.2, color='#d2a8ff')
ax2.set_ylabel('Spread (bps)', color='#c9d1d9')
ax2.set_xlabel('Time (UTC)', color='#c9d1d9')
ax2.tick_params(colors='#8b949e')
ax2.spines[:].set_color('#30363d')
ax2.grid(alpha=0.15, color='#30363d')
ax2.set_title('Sep 3: Spread During Crash Window',
              color='#e6edf3', fontsize=11, fontweight='bold')
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))

plt.tight_layout()
plt.savefig('chart6_spread.png', dpi=150, bbox_inches='tight', facecolor='#0d1117')
plt.close()

print("All charts saved")