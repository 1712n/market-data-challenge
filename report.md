# Report on the Analysis of Suspicious Patterns in ETH-BTC Data (01.09.2025 - 03.09.2025)

## Introduction
This study presents a comprehensive analysis of market activity in the ETH-BTC market aimed at identifying suspicious trading patterns that may indicate manipulation, anomalies, or other irregular trading behaviors. The analysis used trade data and order book data.

## 1. Data Preparation
The data was loaded and formatted for analysis: timestamps were converted to datetime objects, and lists of bid and ask orders were decoded from strings into Python objects. Data validation revealed no missing values or obvious errors.

## 2. Exploratory Data Analysis (EDA)

### Trade Market
- The trade volume distribution is uneven, with many small trades and several large volume spikes.  
- The balance between buy and sell orders is approximately equal, indicating a highly liquid market.  
- Minute-level volume time analysis revealed several unusual bursts of heightened activity.

### Order Book
- The average depth of asks and bids shows a consistent presence of liquidity.  
- However, short-term sharp volume changes at individual price levels were observed, which may indicate artificial placement or cancellation of large orders.

## 3. Identified Suspicious Patterns

### Repeated Trades (Wash Trading)
Grouping data by price, volume, and side revealed several clusters where identical trades occurred more than five times in a short period, potentially signaling attempts to simulate trading activity.

### Volume Spikes
Time series volume analysis highlighted periods of abnormally high trade volumes, possibly reflecting manipulative actions or coordinated trading.

### Manipulative Orders in Order Book
Sharp volume spikes at specific price levels, paired with rapid cancellations of large orders, were found in the order book analysis, consistent with market spoofing techniques.

## 4. Visualization

### Trade Volume Distribution

![Distribution of Trade Sizes](chart1.jpg)

### Number of Trades per Minute

![Number of Trades per Minute](chart2.jpg)

### Order Book Depth Snapshot

![Order Book Depth](chart3.jpg)

## 5. Conclusions and Recommendations
The analysis revealed signs of possible manipulation: repeated trades, abnormal volumes, and instability in the order book. Such patterns require further in-depth investigation and real-time monitoring.  
It is necessary to develop monitoring systems to automatically detect such anomalies and provide alerts about potential market manipulation.

---

*This report and visualizations are based on the methodology and data provided in the [Suspicious Market Patterns Challenge](https://github.com/1712n/market-data-challenge/blob/main/suspicious-market-patterns-challenge.md).*
