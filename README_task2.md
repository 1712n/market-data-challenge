# Task 2: USDC Peg Deviation Analysis - DEX vs CEX (Hourly)

## Overview

This analysis examines USDC/USDT price deviations from the ±0.1% band (0.9990-1.0010 USDT per USDC) across Uniswap V3 and Bybit spot markets for the period 2025-07-01 to 2025-09-30 (UTC).

## Files

- `task2_peg_analysis.ipynb` - Main Jupyter notebook with analysis
- `peg_deviation.csv` - Output CSV file with results
- `requirements_task2.txt` - Python dependencies

## Data Sources and Methods

### Uniswap V3
- **Source**: The Graph subgraph API
- **URL**: https://gateway.thegraph.com/api/[YOUR_API_KEY]/subgraphs/id/5zvR82QoaXYFyDEKLZ9t6v9adgnptxYpKpSbxtgVENFV
- **Pool**: 0x3416cf6c708da44db2624d63ea0aaef7113527c6 (USDC/USDT 0.01%)
- **Data**: Individual swap transactions with prices and volumes
- **API Key**: Required for The Graph gateway
- **Processing**: Filter swaps where price < 0.9990 or price > 1.0010

### Bybit
- **Primary Source**: Kline API endpoint
- **URL**: https://api.bybit.com/v5/market/kline
- **Symbol**: USDCUSDT
- **Data**: Hourly OHLCV (Open, High, Low, Close, Volume) data
- **Interval**: 60 minutes (1 hour)
- **Processing Logic**: 
  - Check if `high > 1.0010` OR `low < 0.9990`
  - If yes → entire hourly volume counted as "outside-band"
  - Extract min/max prices from OHLC that are outside the band

- **Alternative Source**: Historical trades CSV files
- **URL**: https://public.bybit.com/trading/USDCUSDT/USDCUSDT{date}.csv.gz
- **Format**: Individual trade-level data (timestamp, symbol, side, size, price, etc.)

**Why we chose kline over historical trades:**
1. **Performance**: API-based approach is faster than downloading/parsing large CSV files
2. **Efficiency**: Hourly aggregates vs individual trades means less data to process
3. **Adequacy**: High/low prices capture all extreme peg deviations within the hour
4. **Latency**: Direct API calls vs file downloads reduces overall processing time
5. **Band Coverage**: If high/low exceeds the band, we know there were deviations; entire hourly volume is correctly classified
6. **Simplicity**: No need to parse compressed CSV files for each day

**Trade-off**: 
- Historical trades would give more precise filtering (only trades outside band)
- But kline approach is simpler and fast enough, with minimal accuracy loss

## Methodology

1. **Time Range**: Generate hourly time slots from 2025-07-01 00:00 UTC to 2025-09-30 23:59 UTC (~2,208 hours)

2. **Price Band**: Define outside-band trades as those with prices < 0.9990 or > 1.0010 USDT per USDC

3. **Data Processing**:
   - **Uniswap**: Fetch individual swaps, filter by price outside band
   - **Bybit**: Fetch hourly klines, check if high/low exceeds band
   - Calculate total USDC volume for outside-band periods
   - Record min/max prices for hours with outside-band activity

4. **Volume Calculation**:
   - **Uniswap**: Sum of USDC amounts from swaps with prices outside the band
   - **Bybit**: If kline's high/low exceeds band, count entire hourly volume

## Output Format

The CSV file contains the following columns:
- `time`: Hour timestamp (UTC)
- `uniswap_volume`: Total USDC volume outside band on Uniswap
- `bybit_volume`: Total USDC volume outside band on Bybit
- `uniswap_min_price`: Minimum price for outside-band trades on Uniswap
- `uniswap_max_price`: Maximum price for outside-band trades on Uniswap
- `bybit_min_price`: Minimum price for outside-band trades on Bybit
- `bybit_max_price`: Maximum price for outside-band trades on Bybit

When a venue has no outside-band trades in an hour, the volume is set to 0 and min/max prices are set to 'NA'.

## Usage

1. Install dependencies:
```bash
pip install -r requirements_task2.txt
```

2. Run the Jupyter notebook:
```bash
jupyter notebook task2_peg_analysis.ipynb
```

3. Execute all cells to perform the analysis

## Rate Limiting Considerations

- **The Graph**: Free tier with reasonable limits
- **Bybit**: 120 requests per minute limit
- **Processing Time**: Full analysis may take several hours due to API rate limits

## Technical Notes

### Price Calculation for Uniswap
- Uses sqrtPriceX96 and amount ratios to determine effective USDC price in USDT
- Handles token0 (USDC) and token1 (USDT) relationship correctly

### Price Calculation for Bybit
- Uses close price from hourly kline data
- Price represents USDC value in USDT
- Volume from kline OHLCV data

### Error Handling
- Implements retry logic for API failures
- Graceful handling of missing or invalid data
- Rate limiting with exponential backoff

## Results Interpretation

The analysis provides insights into:
- Frequency of USDC peg deviations across venues
- Volume of trades during deviation periods
- Price ranges during deviation events
- Comparative analysis between DEX and CEX behavior

## Data Quality Notes

- **Future data (2025) may not be available in APIs** - The analysis period is in the future, so APIs will return empty data
- **For testing**: Uncomment the 2024 dates in the notebook configuration to use historical data
- **For submission**: Keep the 2025 dates as specified in the challenge requirements
- API responses may vary in completeness
- Some hours may have no data due to low activity

## Min/Max Price Logic

The min/max prices are only calculated and reported when **both venues have outside-band volume > 0** in the same hour, as per the challenge requirements. When this condition is not met, the min/max price fields are set to 'NA'.
