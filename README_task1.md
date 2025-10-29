# Task 1: Hedged LP on Uniswap - Implementation

This repository contains the implementation for Task 1 of the DEX-CEX Market Analysis Challenge, focusing on hedging Uniswap LP positions with CEX perpetual shorts.

## Files

- `task1_hedge_analysis.ipynb` - Main Jupyter notebook with theoretical analysis and calculations
- `requirements.txt` - Python dependencies
- `README_task1.md` - This documentation file

## Overview

The implementation provides a comprehensive analysis of:

1. **Uniswap V2 LP Hedging**: Theoretical framework and calculations for delta-neutral hedging
2. **Cost Analysis**: Detailed breakdown of all costs associated with the strategy
3. **Uniswap V3 Extension**: Analysis of concentrated liquidity positions with ±10% range
4. **Risk Analysis**: Price movement scenarios and hedge effectiveness

## Key Findings

### Entry Hedge Calculation

For a 50/50 LP position in ETH/USDT:
- **V2**: Short size = D/(2P) ETH (where D = total deposit, P = ETH price)
- **V3 (±10% range)**: Short size ≈ 1.15 × D/(2P) ETH

### Additional Costs

The strategy faces several cost components:
- Funding rates on CEX perpetuals
- Trading fees (Uniswap 0.3% + CEX fees)
- Gas costs for rebalancing
- Impermanent loss (unhedged)
- Opportunity costs

### V3 Trade-offs

**Advantages**:
- Higher capital efficiency
- Better fee yield per dollar
- Lower IL within range

**Disadvantages**:
- Higher delta risk
- Range risk (100% one token if price exits ±10%)
- More complex rebalancing
- Higher gas costs

## Usage

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Jupyter notebook:
```bash
jupyter notebook task1_hedge_analysis.ipynb
```

3. Execute all cells to see the complete analysis

## Mathematical Framework

The analysis is based on:
- Constant product formula for Uniswap V2: K = x × y
- LP value function: Value = 2√(K × P)
- Delta calculation: Δ = √(K/P) = A (at entry)
- V3 concentrated liquidity formulas

## Conclusion

While delta-neutral hedging reduces directional risk, profitability depends on:
- Low volatility environments
- High LP fee yields
- Efficient execution
- Proper risk management

The V3 extension offers higher potential returns but with significantly increased complexity and risk.
