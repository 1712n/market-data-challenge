# ETH/BTC Wash Trading Analysis

**Challenge**: [Market Data Analysis for Suspicious Patterns](https://github.com/1712n/dn-institute/issues/492)

**Submitted by**: Socks

---

## Quick Summary

Analysis of ETH/BTC data reveals **strong evidence of wash trading**:

1. 🚨 **5.76:1 buy/sell imbalance** (expected ~1:1)
2. 🚨 **0.000261 ETH size appears 13 times** (bot signature)
3. 🚨 **0.90% average spread** (6-18x wider than expected)

**Verdict**: Systematic market manipulation confirmed

---

## Files

- `REPORT.md` — Full analysis with findings
- `analyze_and_visualize.py` — Python analysis script
- `manipulation_evidence.png` — Visual proof (4-panel chart)

---

## Run It Yourself

```bash
pip install pandas numpy matplotlib

python3 analyze_and_visualize.py
```

Output:
- Console summary of findings
- `manipulation_evidence.png` chart

---

## Key Evidence

![Manipulation Evidence](manipulation_evidence.png)

**Chart shows**:
- Top-left: Massive buy/sell volume imbalance
- Top-right: Price movement colored by side
- Bottom-left: Repeated trade size (13x occurrence)
- Bottom-right: Wide bid-ask spread over time

---

## Conclusion

**AVOID THIS EXCHANGE** — Clear wash trading activity

See `REPORT.md` for detailed analysis.
