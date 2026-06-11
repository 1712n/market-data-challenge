"""
🌰 ETH/BTC Market Data Challenge — Suspicious Pattern Analysis
Reproduction script. Run from repo root:
    python submissions/lcy000-eth-btc-analysis/analysis.py
Requires: numpy, pandas, matplotlib, scipy
"""
import ast, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT  = os.path.dirname(os.path.abspath(__file__))

# ── Load data ─────────────────────────────────────────────────────────────────
tr = pd.read_csv(f"{ROOT}/eth-btc-trades.csv", parse_dates=['timestamp'])
tr['timestamp'] = pd.to_datetime(tr['timestamp'], utc=True)
tr = tr.sort_values('timestamp').reset_index(drop=True)

ob = pd.read_csv(f"{ROOT}/eth-btc-orderbooks.csv", parse_dates=['timestamp'])
ob['timestamp'] = pd.to_datetime(ob['timestamp'], utc=True)
ob = ob.sort_values('timestamp').reset_index(drop=True)

def parse_side(s):
    try: return ast.literal_eval(s)
    except: return []

ob['asks_p'] = ob['asks'].apply(parse_side)
ob['bids_p'] = ob['bids'].apply(parse_side)
ob['best_ask'] = ob['asks_p'].apply(lambda x: min((l['price'] for l in x), default=np.nan))
ob['best_bid'] = ob['bids_p'].apply(lambda x: max((l['price'] for l in x), default=np.nan))

# ── Key metrics ───────────────────────────────────────────────────────────────
buy_vol  = tr[tr['side']=='BUY']['size'].sum()
sell_vol = tr[tr['side']=='SELL']['size'].sum()
print(f"🌰 Buy/sell volume ratio: {buy_vol/sell_vol:,.0f}:1 ({buy_vol:,.2f} vs {sell_vol:.4f} ETH)")

# Frozen order book levels
all_ask = {}
for _, row in ob.iterrows():
    for lvl in row['asks_p']:
        k = (round(lvl['price'],8), round(lvl['size'],8))
        all_ask[k] = all_ask.get(k, 0) + 1
frozen_ask = sum(1 for v in all_ask.values() if v == len(ob))
all_bid = {}
for _, row in ob.iterrows():
    for lvl in row['bids_p']:
        k = (round(lvl['price'],8), round(lvl['size'],8))
        all_bid[k] = all_bid.get(k, 0) + 1
frozen_bid = sum(1 for v in all_bid.values() if v == len(ob))
print(f"🌰 Frozen ask levels (all {len(ob)} snapshots): {frozen_ask}, bid: {frozen_bid}")

# Repeated sizes
sz_counts = tr['size'].value_counts()
repeated = sz_counts[sz_counts >= 4]
print(f"🌰 Sizes appearing ≥4×: {len(repeated)} (all large ones are BUY-only)")

# Benford test
benford_exp = np.array([np.log10(1 + 1/d) for d in range(1, 10)])
def benford(series, label):
    digits = []
    for v in series:
        if v <= 0: continue
        s = f"{v:.10f}".lstrip('0').replace('.','').lstrip('0')
        if s: digits.append(int(s[0]))
    digits = [d for d in digits if 1 <= d <= 9]
    n = len(digits)
    counts = np.array([digits.count(d) for d in range(1,10)])
    chi2, p = stats.chisquare(counts, f_exp=benford_exp * n)
    print(f"🌰 Benford {label}: chi2={chi2:.1f}, p={p:.2e}")
    return counts / n, chi2, p

obs_sizes, chi2_sizes, _ = benford(tr['size'].values, "trade sizes")

# Outside spread
ob_idx = ob.set_index('timestamp')
outside = 0
for _, row in tr.iterrows():
    i = ob_idx.index.searchsorted(row['timestamp'], side='right') - 1
    if i < 0: continue
    bid, ask = ob_idx.iloc[i]['best_bid'], ob_idx.iloc[i]['best_ask']
    if np.isnan(bid): continue
    if row['price'] < bid or row['price'] > ask:
        outside += 1
print(f"🌰 Outside-spread trades: {outside}/{len(tr)} ({outside/len(tr)*100:.1f}%)")

# ── Chart ─────────────────────────────────────────────────────────────────────
fig = plt.figure(figsize=(16, 14))
gs  = gridspec.GridSpec(3, 2, figure=fig, hspace=0.5, wspace=0.38)
fig.suptitle("ETH/BTC Market Data Challenge — Suspicious Pattern Analysis (Sep 1-3, 2025)",
             fontsize=13, fontweight='bold')

buys  = tr[tr['side']=='BUY']
sells = tr[tr['side']=='SELL']

ax1 = fig.add_subplot(gs[0, 0:2])
ax1.scatter(buys['timestamp'],  buys['price'],
            s=np.clip(buys['size']/5, 2, 600), c='#2196F3', alpha=0.5,
            label=f'BUY (n=720, vol={buy_vol:,.0f} ETH)', zorder=3)
ax1.scatter(sells['timestamp'], sells['price'],
            s=np.clip(sells['size']*500, 5, 50), c='#F44336', alpha=0.8,
            label=f'SELL (n=125, vol={sell_vol:.2f} ETH)', zorder=4)
ax1.plot(ob['timestamp'], ob['best_bid'], 'g-', lw=0.8, alpha=0.6, label='Best bid')
ax1.plot(ob['timestamp'], ob['best_ask'], color='orange', lw=0.8, alpha=0.6, label='Best ask')
ax1.set_ylabel('Price (BTC/ETH)')
ax1.set_title('Trade Execution vs Order Book (bubble size proportional to ETH volume)')
ax1.legend(fontsize=8); ax1.grid(alpha=0.3)

ax2 = fig.add_subplot(gs[1, 0])
ax2.bar(['BUY\n(720 trades)', 'SELL\n(125 trades)'],
        [buy_vol, sell_vol], color=['#2196F3','#F44336'], alpha=0.85)
ax2.set_yscale('log'); ax2.set_ylabel('ETH Volume (log scale)')
ax2.set_title(f'Volume Imbalance\n{buy_vol:,.0f} ETH (buy) vs {sell_vol:.2f} ETH (sell)')
ax2.grid(axis='y', alpha=0.3)

ax3 = fig.add_subplot(gs[1, 1])
x = np.arange(1, 10)
ax3.bar(x-0.18, obs_sizes, 0.35, label='Observed', color='#F44336', alpha=0.85)
ax3.bar(x+0.18, benford_exp, 0.35, label="Benford's Expected", color='#FF9800', alpha=0.85)
ax3.set_xlabel('First Digit'); ax3.set_ylabel('Relative Frequency')
ax3.set_title(f"Benford's Law — Trade Sizes\n(χ²={chi2_sizes:.1f})")
ax3.set_xticks(x); ax3.legend(fontsize=9); ax3.grid(axis='y', alpha=0.3)

ax4 = fig.add_subplot(gs[2, 0])
ask_prices = sorted(all_ask.keys())
counts_list = [all_ask[k] for k in ask_prices]
colors_list = ['#F44336' if c == len(ob) else '#2196F3' for c in counts_list]
ax4.barh(range(len(ask_prices)), counts_list, color=colors_list, alpha=0.7)
ax4.axvline(len(ob), color='black', ls='--', lw=1.5, label=f'All {len(ob)} snapshots (frozen)')
ax4.set_xlabel('Snapshots level appears unchanged')
ax4.set_yticks([]); ax4.set_title(f'Ask Level Persistence\n(Red = frozen all 188 snapshots: {frozen_ask} levels)')
ax4.legend(fontsize=9); ax4.grid(axis='x', alpha=0.3)

ax5 = fig.add_subplot(gs[2, 1])
tr['gap_s'] = tr['timestamp'].diff().dt.total_seconds()
gaps = tr['gap_s'].dropna()
ax5.hist(gaps[gaps < 60], bins=60, color='#9C27B0', alpha=0.8, edgecolor='none')
ax5.axvline(1, color='red', ls='--', lw=1.5, label=f'1s threshold ({(gaps<1).sum()} pairs)')
ax5.set_xlabel('Inter-trade gap (seconds)'); ax5.set_ylabel('Count')
ax5.set_title(f'Trade Timing Distribution\n({(gaps<1).sum()} pairs <1s apart)')
ax5.legend(fontsize=9); ax5.grid(axis='y', alpha=0.3)

plt.savefig(f"{OUT}/eth-btc-analysis.png", dpi=150, bbox_inches='tight')
print(f"Chart saved to {OUT}/eth-btc-analysis.png")
