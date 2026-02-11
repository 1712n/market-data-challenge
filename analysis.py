"""
ETH-BTC Market Data Analysis for Suspicious Patterns
Analyzes trade data and orderbook snapshots for wash trading indicators.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy import stats
import ast
import os
import json

OUTPUT_DIR = "report"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ── Load Data ────────────────────────────────────────────────────────

trades = pd.read_csv("eth-btc-trades.csv", parse_dates=["timestamp"])
trades["timestamp"] = pd.to_datetime(trades["timestamp"], utc=True)

ob = pd.read_csv("eth-btc-orderbooks.csv")
ob["timestamp"] = pd.to_datetime(ob["timestamp"], utc=True)

print(f"Trades: {len(trades)} rows, {trades['timestamp'].min()} to {trades['timestamp'].max()}")
print(f"Orderbooks: {len(ob)} snapshots")

# ── 1. Trade Size Distribution & Benford's Law ──────────────────────

sizes = trades["size"].values
first_digits = []
for s in sizes:
    s_str = f"{s:.10f}".lstrip("0").lstrip(".")
    for ch in s_str:
        if ch != "0":
            first_digits.append(int(ch))
            break

first_digits = np.array(first_digits)
benford_expected = np.array([np.log10(1 + 1/d) for d in range(1, 10)])

digit_counts = np.array([(first_digits == d).sum() for d in range(1, 10)])
digit_freq = digit_counts / digit_counts.sum()

# K-S test
n = len(first_digits)
ks_stat = np.max(np.abs(np.cumsum(digit_freq) - np.cumsum(benford_expected)))
ks_critical = 1.36 / np.sqrt(n)

fig, ax = plt.subplots(figsize=(10, 5))
x = range(1, 10)
width = 0.35
ax.bar([i - width/2 for i in x], digit_freq, width, label="Observed", color="#ef4444", alpha=0.8)
ax.bar([i + width/2 for i in x], benford_expected, width, label="Benford's Law", color="#3b82f6", alpha=0.8)
ax.set_xlabel("First Digit")
ax.set_ylabel("Frequency")
ax.set_title("First-Digit Distribution vs Benford's Law (Trade Sizes)")
ax.legend()
ax.set_xticks(range(1, 10))
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/benford_law.png", dpi=150)
plt.close()
print(f"Benford K-S stat: {ks_stat:.4f}, critical: {ks_critical:.4f}, reject null: {ks_stat > ks_critical}")

# ── 2. Volume Distribution ──────────────────────────────────────────

fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(sizes, bins=50, color="#f59e0b", alpha=0.8, edgecolor="black", linewidth=0.5)
ax.set_xlabel("Trade Size (ETH)")
ax.set_ylabel("Frequency")
ax.set_title("Trade Size Distribution")
ax.set_yscale("log")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/volume_distribution.png", dpi=150)
plt.close()

# Log-log for power law check
sorted_sizes = np.sort(sizes)[::-1]
rank = np.arange(1, len(sorted_sizes) + 1)
fig, ax = plt.subplots(figsize=(10, 5))
ax.loglog(rank, sorted_sizes, "o", markersize=3, color="#ef4444", alpha=0.6)
ax.set_xlabel("Rank")
ax.set_ylabel("Trade Size")
ax.set_title("Trade Size Rank Plot (Log-Log) — Power Law Check")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/power_law_check.png", dpi=150)
plt.close()

# ── 3. Time-of-Trade Distribution ───────────────────────────────────

trades["second"] = trades["timestamp"].dt.second
trades["minute"] = trades["timestamp"].dt.minute
trades["hour"] = trades["timestamp"].dt.hour

# Per-second distribution
sec_counts = trades.groupby("second").size()
sec_all = pd.Series(0, index=range(60))
sec_all.update(sec_counts)
cv_seconds = sec_all.std() / sec_all.mean() if sec_all.mean() > 0 else 0

fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].bar(sec_all.index, sec_all.values, color="#22c55e", alpha=0.8)
axes[0].set_xlabel("Second of Minute")
axes[0].set_ylabel("Trade Count")
axes[0].set_title(f"Trades by Second (CV = {cv_seconds:.3f})")
axes[0].axhline(y=sec_all.mean(), color="red", linestyle="--", label=f"Mean = {sec_all.mean():.1f}")
axes[0].legend()

# Per-minute distribution
min_counts = trades.groupby("minute").size()
min_all = pd.Series(0, index=range(60))
min_all.update(min_counts)
cv_minutes = min_all.std() / min_all.mean() if min_all.mean() > 0 else 0

axes[1].bar(min_all.index, min_all.values, color="#3b82f6", alpha=0.8)
axes[1].set_xlabel("Minute of Hour")
axes[1].set_ylabel("Trade Count")
axes[1].set_title(f"Trades by Minute (CV = {cv_minutes:.3f})")
axes[1].axhline(y=min_all.mean(), color="red", linestyle="--", label=f"Mean = {min_all.mean():.1f}")
axes[1].legend()

plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/time_of_trade.png", dpi=150)
plt.close()
print(f"Time-of-trade CV (seconds): {cv_seconds:.3f}, (minutes): {cv_minutes:.3f}")

# ── 4. Buy/Sell Ratio ───────────────────────────────────────────────

buy_count = (trades["side"] == "BUY").sum()
sell_count = (trades["side"] == "SELL").sum()
total = buy_count + sell_count
buy_ratio = buy_count / total if total > 0 else 0

buy_vol = trades[trades["side"] == "BUY"]["size"].sum()
sell_vol = trades[trades["side"] == "SELL"]["size"].sum()
total_vol = buy_vol + sell_vol
buy_vol_ratio = buy_vol / total_vol if total_vol > 0 else 0

# Buy/sell ratio over time (hourly)
trades["hour_ts"] = trades["timestamp"].dt.floor("h")
hourly = trades.groupby(["hour_ts", "side"]).agg(
    count=("size", "count"),
    volume=("size", "sum")
).unstack(fill_value=0)

if ("count", "BUY") in hourly.columns and ("count", "SELL") in hourly.columns:
    hourly_ratio = hourly[("count", "BUY")] / (hourly[("count", "BUY")] + hourly[("count", "SELL")])
else:
    hourly_ratio = pd.Series(dtype=float)

fig, ax = plt.subplots(figsize=(12, 5))
if len(hourly_ratio) > 0:
    ax.plot(hourly_ratio.index, hourly_ratio.values, color="#f59e0b", linewidth=1.5, marker="o", markersize=3)
    ax.axhline(y=0.5, color="gray", linestyle="--", alpha=0.5, label="Balanced (0.5)")
    ax.axhspan(0.4, 0.6, alpha=0.1, color="green", label="Normal range (0.4-0.6)")
ax.set_xlabel("Time")
ax.set_ylabel("Buy Ratio (count)")
ax.set_title(f"Hourly Buy/Sell Ratio (Overall: {buy_ratio:.3f})")
ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/buy_sell_ratio.png", dpi=150)
plt.close()
print(f"Buy/sell ratio (count): {buy_ratio:.3f}, (volume): {buy_vol_ratio:.3f}")

# ── 5. Price and Volume Over Time ───────────────────────────────────

fig, axes = plt.subplots(2, 1, figsize=(14, 8), sharex=True)

axes[0].plot(trades["timestamp"], trades["price"], color="#3b82f6", linewidth=0.8, alpha=0.8)
axes[0].set_ylabel("Price (BTC)")
axes[0].set_title("ETH/BTC Price Over Time")

# Volume per hour
hourly_vol = trades.set_index("timestamp").resample("h")["size"].sum()
axes[1].bar(hourly_vol.index, hourly_vol.values, width=0.04, color="#22c55e", alpha=0.8)
axes[1].set_ylabel("Volume (ETH)")
axes[1].set_title("Hourly Trading Volume")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/price_volume.png", dpi=150)
plt.close()

# ── 6. Volume-Volatility Correlation ────────────────────────────────

hourly_data = trades.set_index("timestamp").resample("h").agg(
    volume=("size", "sum"),
    volatility=("price", "std"),
    count=("size", "count"),
    mean_price=("price", "mean")
).dropna()

# Filter hours with at least 2 trades
hourly_data = hourly_data[hourly_data["count"] >= 2]

if len(hourly_data) > 2:
    vv_corr, vv_pval = stats.pearsonr(hourly_data["volume"], hourly_data["volatility"])
else:
    vv_corr, vv_pval = 0.0, 1.0

fig, ax = plt.subplots(figsize=(10, 6))
if len(hourly_data) > 0:
    sc = ax.scatter(hourly_data["volume"], hourly_data["volatility"],
                    c=hourly_data["count"], cmap="YlOrRd", alpha=0.7, edgecolors="black", linewidth=0.5)
    plt.colorbar(sc, label="Trade Count")
ax.set_xlabel("Hourly Volume (ETH)")
ax.set_ylabel("Price Volatility (Std Dev)")
ax.set_title(f"Volume-Volatility Correlation (r = {vv_corr:.3f}, p = {vv_pval:.4f})")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/vv_correlation.png", dpi=150)
plt.close()
print(f"Volume-Volatility correlation: r = {vv_corr:.3f}, p = {vv_pval:.4f}")

# ── 7. Trade Size Clustering ────────────────────────────────────────

# Check for repeated trade sizes
size_counts = trades["size"].value_counts()
top_sizes = size_counts.head(20)
repeated_sizes = size_counts[size_counts > 1]
pct_repeated = repeated_sizes.sum() / len(trades) * 100

fig, ax = plt.subplots(figsize=(10, 5))
ax.barh(range(min(15, len(top_sizes))),
        top_sizes.values[:15],
        color="#ef4444", alpha=0.8)
ax.set_yticks(range(min(15, len(top_sizes))))
ax.set_yticklabels([f"{s:.8f}" for s in top_sizes.index[:15]], fontsize=8)
ax.set_xlabel("Occurrence Count")
ax.set_title(f"Most Repeated Trade Sizes ({pct_repeated:.1f}% of trades have repeated sizes)")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/size_clustering.png", dpi=150)
plt.close()
print(f"Trades with repeated sizes: {pct_repeated:.1f}%")

# ── 8. Orderbook Analysis ───────────────────────────────────────────

spreads = []
bid_depths = []
ask_depths = []

for _, row in ob.iterrows():
    try:
        asks = ast.literal_eval(row["asks"])
        bids = ast.literal_eval(row["bids"])
        if asks and bids:
            best_ask = min(a["price"] for a in asks)
            best_bid = max(b["price"] for b in bids)
            spread = (best_ask - best_bid) / ((best_ask + best_bid) / 2) * 100
            spreads.append({"timestamp": row["timestamp"], "spread_pct": spread})
            ask_depth = sum(a["size"] for a in asks)
            bid_depth = sum(b["size"] for b in bids)
            ask_depths.append(ask_depth)
            bid_depths.append(bid_depth)
    except:
        continue

spread_df = pd.DataFrame(spreads)

fig, axes = plt.subplots(2, 1, figsize=(14, 8))

if len(spread_df) > 0:
    axes[0].plot(spread_df["timestamp"], spread_df["spread_pct"], color="#f59e0b", linewidth=1.5)
    axes[0].set_ylabel("Spread (%)")
    axes[0].set_title(f"Bid-Ask Spread Over Time (Mean: {spread_df['spread_pct'].mean():.4f}%)")
    axes[0].axhline(y=spread_df["spread_pct"].mean(), color="red", linestyle="--", alpha=0.5)

if ask_depths and bid_depths:
    axes[1].plot(ob["timestamp"][:len(ask_depths)], ask_depths, label="Ask Depth", color="#ef4444", alpha=0.7)
    axes[1].plot(ob["timestamp"][:len(bid_depths)], bid_depths, label="Bid Depth", color="#22c55e", alpha=0.7)
    axes[1].set_ylabel("Depth (ETH)")
    axes[1].set_title("Orderbook Depth Over Time")
    axes[1].legend()

plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/orderbook_analysis.png", dpi=150)
plt.close()

# ── 9. VWAP Analysis ────────────────────────────────────────────────

trades["value"] = trades["price"] * trades["size"]
vwap = trades["value"].sum() / trades["size"].sum()
trades["vwap_dev"] = (trades["price"] - vwap) / vwap * 100

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(trades["timestamp"], trades["price"], color="#3b82f6", linewidth=0.8, alpha=0.6, label="Trade Price")
ax.axhline(y=vwap, color="#ef4444", linewidth=2, linestyle="--", label=f"VWAP = {vwap:.6f}")
ax.set_xlabel("Time")
ax.set_ylabel("Price (BTC)")
ax.set_title("Trade Prices vs VWAP")
ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/vwap_analysis.png", dpi=150)
plt.close()
print(f"VWAP: {vwap:.6f}, Mean price: {trades['price'].mean():.6f}")

# ── 10. Simultaneous same-second trades ─────────────────────────────

trades["ts_sec"] = trades["timestamp"].dt.floor("s")
same_sec = trades.groupby("ts_sec").agg(
    count=("size", "count"),
    buy_count=("side", lambda x: (x == "BUY").sum()),
    sell_count=("side", lambda x: (x == "SELL").sum()),
    sizes=("size", list)
)
multi_trades = same_sec[same_sec["count"] > 1]

fig, ax = plt.subplots(figsize=(10, 5))
ax.hist(same_sec["count"], bins=range(1, same_sec["count"].max() + 2),
        color="#a855f7", alpha=0.8, edgecolor="black", linewidth=0.5, align="left")
ax.set_xlabel("Trades per Second")
ax.set_ylabel("Frequency")
ax.set_title("Distribution of Simultaneous Trades (Same Second)")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/simultaneous_trades.png", dpi=150)
plt.close()
print(f"Seconds with >1 trade: {len(multi_trades)} ({len(multi_trades)/len(same_sec)*100:.1f}%)")

# ── Summary stats ────────────────────────────────────────────────────

summary = {
    "total_trades": len(trades),
    "date_range": f"{trades['timestamp'].min()} to {trades['timestamp'].max()}",
    "price_range": f"{trades['price'].min():.6f} to {trades['price'].max():.6f}",
    "mean_trade_size": f"{trades['size'].mean():.8f}",
    "median_trade_size": f"{trades['size'].median():.8f}",
    "total_volume_eth": f"{trades['size'].sum():.4f}",
    "buy_sell_ratio_count": f"{buy_ratio:.3f}",
    "buy_sell_ratio_volume": f"{buy_vol_ratio:.3f}",
    "vv_correlation": f"{vv_corr:.3f}",
    "vv_p_value": f"{vv_pval:.4f}",
    "benford_ks_stat": f"{ks_stat:.4f}",
    "benford_ks_critical": f"{ks_critical:.4f}",
    "benford_reject_null": bool(ks_stat > ks_critical),
    "time_of_trade_cv_seconds": f"{cv_seconds:.3f}",
    "time_of_trade_cv_minutes": f"{cv_minutes:.3f}",
    "pct_repeated_sizes": f"{pct_repeated:.1f}%",
    "vwap": f"{vwap:.6f}",
    "mean_spread_pct": f"{spread_df['spread_pct'].mean():.4f}%" if len(spread_df) > 0 else "N/A",
    "orderbook_snapshots": len(ob),
}

with open(f"{OUTPUT_DIR}/summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("\n=== ANALYSIS SUMMARY ===")
for k, v in summary.items():
    print(f"  {k}: {v}")
print(f"\nAll charts saved to {OUTPUT_DIR}/")
