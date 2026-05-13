# Cost Calculation for 1M Token Job with Claude Code

To calculate the cost for a job of 1 million total tokens using Claude API pricing, we need to segment the tokens based on the input/output ratio and apply cache hit/miss logic.

Using **Claude Sonnet 4** (the standard current-tier model) as our baseline, here is the architectural breakdown of the costs.

## 1. Token Distribution (100:1 Ratio)

For a total of 1,000,000 tokens where Input:Output = 100:1:

- **Output Tokens**: ≈ 9,901 tokens
- **Input Tokens**: ≈ 990,099 tokens

## 2. Cache Performance (90% Hit Rate)

We divide the input tokens into "Hits" (reused context) and "Misses" (which usually require a "Write" to keep the cache updated):

- **Cache Hits (90%)**: 891,089 tokens
- **Cache Misses/Writes (10%)**: 99,010 tokens

## 3. Total Cost Calculation (Claude Sonnet 4)

Using the pricing from the Claude API pricing table:

| Component | Token Count | Rate (per MTok) | Calculated Cost |
|-----------|-------------|-----------------|-----------------|
| Output | 9,901 | $15.00 | $0.15 |
| Cache Hits | 891,089 | $0.30 | $0.27 |
| Cache Writes (1h) | 99,010 | $6.00 | $0.59 |
| **Total Job Cost** | **1,000,000** | -- | **≈ $1.01** |

## How to Factor in Cache Write Price

From an engineering perspective, you should treat the Cache Write price as the cost of "context state synchronization."

### In a high-hit-rate scenario (90%):

1. **The Write is a prerequisite**: You cannot achieve a 90% hit rate without paying the "Write" price for the initial 10% of unique or refreshed data.

2. **Amortization**: While the Write price ($6/MTok) is significantly higher than the Hit price ($0.30/MTok), it is amortized over the subsequent hits. In this case, the writes actually account for ~58% of the total cost, even though they only represent 10% of the input tokens.

3. **Selection**: 
   - If your job is short-lived (seconds), use the **5m Cache Write price** ($3.75/MTok)
   - If it's a persistent session (like a long coding session), use the **1h Cache Write price** ($6.00/MTok) to be safe

## Summary for Other Models

If you were to use the same logic for other tiers:

- **Claude Haiku 4.5**: ≈ $0.34 total
- **Claude Opus 4.7**: ≈ $1.69 total

### Detailed Breakdown for Other Models:

### Claude Haiku 4.5
| Component | Token Count | Rate (per MTok) | Calculated Cost |
|-----------|-------------|-----------------|-----------------|
| Output | 9,901 | $5.00 | $0.05 |
| Cache Hits | 891,089 | $0.10 | $0.09 |
| Cache Writes (1h) | 99,010 | $2.00 | $0.20 |
| **Total** | **1,000,000** | -- | **≈ $0.34** |

### Claude Opus 4.7
| Component | Token Count | Rate (per MTok) | Calculated Cost |
|-----------|-------------|-----------------|-----------------|
| Output | 9,901 | $25.00 | $0.25 |
| Cache Hits | 891,089 | $0.50 | $0.45 |
| Cache Writes (1h) | 99,010 | $10.00 | $0.99 |
| **Total** | **1,000,000** | -- | **≈ $1.69** |

## Key Takeaways

1. **Cache efficiency is critical**: A 90% cache hit rate dramatically reduces costs compared to no caching
2. **Write costs dominate**: Even at 10% of tokens, cache writes can represent 50-60% of total cost
3. **Model selection matters**: Haiku is ~3x cheaper than Sonnet, while Opus is ~1.7x more expensive
4. **Session duration affects pricing**: Choose 5m vs 1h cache write pricing based on your use case