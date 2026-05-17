## ============================================================
## ETH/BTC Market Analysis: Suspicious Trading Patterns
## Ryder Mawby | rydermawby@berkeley.edu | rydermawby.com
## Inca Digital / DNI Challenge #492 Submission
##
## PRIMARY ANALYSIS LANGUAGE. Python translation (analysis.py)
## included for reproducibility and accessibility.
## ============================================================

library(tidyverse)
library(lubridate)
library(scales)
library(patchwork)
library(jsonlite)

BASE_DIR <- "/Users/rydermawby/Desktop/Inca Challenge"
setwd(BASE_DIR)

# ── Data Loading
test <- read_csv("eth-btc-trades.csv")
glimpse(test)

trades <- read_csv("eth-btc-trades.csv") %>%
  mutate(timestamp = with_tz(ymd_hms(timestamp), "UTC")) %>%
  arrange(timestamp)

test_orderbooks <- read_csv("eth-btc-orderbooks.csv")
glimpse(test_orderbooks)

ob_raw <- read_csv("eth-btc-orderbooks.csv") %>%
  mutate(timestamp = with_tz(ymd_hms(timestamp), "UTC")) %>%
  arrange(timestamp)

cat(sprintf("Trades: %d | Orderbook snapshots: %d\n", nrow(trades), nrow(ob_raw)))
cat(sprintf("Period: %s to %s\n",
            as.character(date(min(trades$timestamp))),
            as.character(date(max(trades$timestamp)))))

# ── Orderbook Ft. Extraction
# Parses JSON-like lists of {price, size} dicts
parse_levels <- function(x) {
  tryCatch({
    # purpose is to handle Python-style single-quoted JSON -> double-quoted
    x2 <- gsub("'", '"', x)
    fromJSON(x2)
  }, error = function(e) NULL)
}

ob <- ob_raw %>%
  rowwise() %>%
  mutate(
    bid_levels = list(parse_levels(bids)),
    ask_levels = list(parse_levels(asks)),
    best_bid   = if (!is.null(bid_levels)) max(bid_levels[["price"]]) else NA_real_,
    best_ask   = if (!is.null(ask_levels)) min(ask_levels[["price"]]) else NA_real_,
    bid_size   = if (!is.null(bid_levels)) sum(bid_levels[["size"]])  else NA_real_,
    ask_size   = if (!is.null(ask_levels)) sum(ask_levels[["size"]])  else NA_real_
  ) %>%
  ungroup() %>%
  mutate(
    spread_pct = (best_ask - best_bid) / best_ask * 100,
    mid        = (best_ask + best_bid) / 2,
    imbalance  = (bid_size - ask_size) / (bid_size + ask_size)
  )

# ── Finding 1: Buy/Sell Volume Imbalance
buy_vol  <- trades %>% filter(side == "BUY")  %>% pull(size) %>% sum()
sell_vol <- trades %>% filter(side == "SELL") %>% pull(size) %>% sum()
ratio    <- buy_vol / sell_vol

cat(sprintf("\n[FINDING 1] BUY volume: %.1f ETH | SELL volume: %.4f ETH\n", buy_vol, sell_vol))
cat(sprintf("  BUY/SELL ratio: %.0f:1  <- extreme imbalance\n", ratio))

# ── Finding 2: Persistent Bid Wall at 0.03802
wall_count <- sum(str_detect(ob_raw$bids, "0.03802.*1.1|1.1.*0.03802"), na.rm = TRUE)
cat(sprintf("\n[FINDING 2] Bid wall (1.1 ETH @ 0.03802) present in %d/%d snapshots\n",
            wall_count, nrow(ob)))
cat(sprintf("  Persistence rate: %.1f%%\n", wall_count / nrow(ob) * 100))

# ── Finding 3: Simultaneous Timestamp Trades
trades <- trades %>%
  mutate(time_diff = as.numeric(timestamp - lag(timestamp), units = "secs"))

same_ts    <- trades %>% filter(time_diff == 0)
burst_max  <- trades %>% count(timestamp) %>% pull(n) %>% max()

cat(sprintf("\n[FINDING 3] Same-timestamp trades: %d/%d (%.1f%%)\n",
            nrow(same_ts), nrow(trades), nrow(same_ts) / nrow(trades) * 100))
cat(sprintf("  Largest burst: %d trades at single timestamp\n", burst_max))

# ── Finding 4: Persistent Bid/Ask Imbalance
extreme_n <- sum(abs(ob$imbalance) > 0.5, na.rm = TRUE)
cat(sprintf("\n[FINDING 4] Extreme imbalance snapshots: %d/%d (%.1f%%)\n",
            extreme_n, nrow(ob), extreme_n / nrow(ob) * 100))
cat(sprintf("  Mean imbalance: %.3f\n", mean(ob$imbalance, na.rm = TRUE)))

# ── Finding 5: Price Impact Correlation
trades <- trades %>%
  mutate(
    next_price   = lead(price),
    price_impact = abs(next_price - price)
  )

corr_val <- cor(trades$size, trades$price_impact, use = "complete.obs")
cat(sprintf("\n[FINDING 5] Size-price impact correlation: %.4f\n", corr_val))
cat("  Near-zero -> large trades not driving real price discovery\n")

# ── Finding 6: Hourly Volume Outliers
hourly <- trades %>%
  mutate(hour = hour(timestamp)) %>%
  group_by(hour) %>%
  summarise(vol = sum(size), .groups = "drop") %>%
  mutate(z = (vol - mean(vol)) / sd(vol))

outlier_hours <- hourly %>% filter(z > 2)
cat(sprintf("\n[FINDING 6] Outlier hours (>2σ): %s\n",
            paste(outlier_hours$hour, collapse = ", ")))
outlier_hours %>%
  pwalk(~ cat(sprintf("  Hour %02d: %.0f ETH (z=%.2f)\n", ..1, ..2, ..3)))

# ── Visualizations
theme_dark_inca <- function() {
  theme_minimal() +
    theme(
      plot.background    = element_rect(fill = "#0f0e0c", color = NA),
      panel.background   = element_rect(fill = "#1a1917", color = NA),
      panel.grid.major   = element_line(color = "#3a3630", linewidth = 0.4),
      panel.grid.minor   = element_blank(),
      text               = element_text(color = "#f7f4ee"),
      axis.text          = element_text(color = "#c0b9a8", size = 8),
      axis.title         = element_text(color = "#f7f4ee", size = 9),
      plot.title         = element_text(color = "#f7f4ee", face = "bold", size = 10),
      legend.background  = element_rect(fill = "#1a1917", color = NA),
      legend.text        = element_text(color = "#f7f4ee", size = 8),
      legend.title       = element_text(color = "#f7f4ee", size = 8),
      strip.text         = element_text(color = "#f7f4ee")
    )
}

RUST  <- "#b5694f"
GREEN <- "#5a9a6f"
MUTED <- "#7a7063"
LIGHT <- "#f7f4ee"

buys  <- trades %>% filter(side == "BUY")
sells <- trades %>% filter(side == "SELL")

## Chart 1: Price + trade overlay
p1 <- ggplot() +
  geom_line(data = ob, aes(timestamp, mid), color = MUTED, linewidth = 0.8) +
  geom_point(data = buys,  aes(timestamp, price, size = size / 20),
             color = GREEN, alpha = 0.5, shape = 16) +
  geom_point(data = sells, aes(timestamp, price, size = size * 200),
             color = RUST,  alpha = 0.9, shape = 16) +
  scale_size_identity() +
  scale_x_datetime(date_labels = "%m/%d") +
  labs(title = "Price Over Time: BUY vs SELL Activity",
       y = "Price (ETH/BTC)", x = NULL) +
  theme_dark_inca()

## Chart 2: Size distribution
p2 <- ggplot() +
  geom_histogram(data = buys,  aes(size, y = after_stat(density)),
                 fill = GREEN, alpha = 0.7, bins = 40) +
  geom_histogram(data = sells, aes(size, y = after_stat(density)),
                 fill = RUST,  alpha = 0.9, bins = 40) +
  labs(title = "Trade Size Distribution: BUY vs SELL",
       x = "Trade Size (ETH)", y = "Density") +
  theme_dark_inca()

## Chart 3: Bid/Ask imbalance
p3 <- ggplot(ob, aes(timestamp, imbalance, fill = imbalance > 0)) +
  geom_col(width = 0.015, alpha = 0.8) +
  scale_fill_manual(values = c(RUST, GREEN), guide = "none") +
  geom_hline(yintercept = 0,    color = LIGHT, linewidth = 0.6, linetype = "dashed") +
  geom_hline(yintercept =  0.5, color = RUST,  linewidth = 1.2, linetype = "dotted") +
  geom_hline(yintercept = -0.5, color = RUST,  linewidth = 1.2, linetype = "dotted") +
  scale_x_datetime(date_labels = "%m/%d") +
  ylim(-1.1, 1.1) +
  labs(title = sprintf("Bid/Ask Imbalance (%d/%d snapshots extreme)", extreme_n, nrow(ob)),
       y = "Imbalance (bid-heavy = positive)", x = NULL) +
  theme_dark_inca()

## Chart 4: Hourly volume heatmap
heatmap_data <- trades %>%
  mutate(day = as.character(date(timestamp)), hour = hour(timestamp)) %>%
  group_by(day, hour) %>%
  summarise(vol = sum(size), .groups = "drop")

p4 <- ggplot(heatmap_data, aes(hour, day, fill = vol)) +
  geom_tile() +
  scale_fill_gradient(low = "#ffe08a", high = "#b50000", name = "Vol (ETH)") +
  scale_x_continuous(breaks = seq(0, 23, 2)) +
  labs(title = "Volume Heatmap (Hours 11 & 16 are statistical outliers)",
       x = "Hour of Day (UTC)", y = NULL) +
  theme_dark_inca()

## Chart 5: Spread over time
mean_spread <- mean(ob$spread_pct, na.rm = TRUE)
p5 <- ggplot(ob, aes(timestamp, spread_pct)) +
  geom_line(color = RUST, linewidth = 0.8) +
  geom_ribbon(aes(ymin = 0, ymax = spread_pct), fill = RUST, alpha = 0.25) +
  geom_hline(yintercept = mean_spread, color = MUTED, linewidth = 0.8, linetype = "dashed") +
  annotate("text", x = min(ob$timestamp), y = mean_spread + 0.05,
           label = sprintf("Mean: %.3f%%", mean_spread),
           color = MUTED, size = 3, hjust = 0) +
  scale_x_datetime(date_labels = "%m/%d") +
  labs(title = "Bid-Ask Spread (%) — Wide spread indicates thin real liquidity",
       y = "Spread (%)", x = NULL) +
  theme_dark_inca()

## Chart 6: Cumulative volume
cum_data <- trades %>%
  arrange(timestamp) %>%
  group_by(side) %>%
  mutate(cum_vol = cumsum(size)) %>%
  ungroup()

p6 <- ggplot(cum_data, aes(timestamp, cum_vol, color = side)) +
  geom_line(linewidth = 1.5) +
  scale_color_manual(values = c(BUY = GREEN, SELL = RUST),
                     labels = c(BUY = sprintf("BUY: %.0f ETH", buy_vol),
                                SELL = sprintf("SELL: %.2f ETH", sell_vol))) +
  scale_x_datetime(date_labels = "%m/%d") +
  scale_y_continuous(labels = comma) +
  labs(title = sprintf("Cumulative Volume: %.0f:1 BUY/SELL ratio", ratio),
       y = "Cumulative Volume (ETH)", x = NULL, color = NULL) +
  theme_dark_inca()

## Combine and save
combined <- (p1 | p2) / (p3 | p4) / (p5 | p6) +
  plot_annotation(
    title = "ETH/BTC Suspicious Trading Analysis | Ryder Mawby",
    theme = theme(
      plot.title      = element_text(color = "#f7f4ee", face = "bold", size = 14,
                                     hjust = 0.5),
      plot.background = element_rect(fill = "#0f0e0c", color = NA)
    )
  )

out_path <- file.path(BASE_DIR, "eth_btc_analysis_R.png")
ggsave(out_path, combined, width = 16, height = 18, dpi = 150, bg = "#0f0e0c")
cat(sprintf("\nCharts saved to %s\n", out_path))
cat("Analysis complete.\n")
