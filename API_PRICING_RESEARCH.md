# API Pricing Research for Multi-Vendor Cost Calculator

## Summary

Research completed for token-based API pricing from major AI providers. This document contains the pricing data needed to implement a multi-vendor cost calculator.

---

## 1. Claude (Anthropic) - ✅ Already Implemented

**Pricing Model**: Token-based with prompt caching
**Cache Durations**: 5m and 1h (different pricing tiers)

See existing `MODEL_PRICING` dict in code for complete pricing.

---

## 2. OpenAI (GPT Models)

**Pricing Model**: Token-based with prompt caching
**Source**: https://openai.com/api/pricing/

### GPT-5.5 (Flagship)
- **Input**: $5.00 / 1M tokens
- **Cached Input**: $0.50 / 1M tokens
- **Output**: $30.00 / 1M tokens

### GPT-5.4 (Coding & Professional)
- **Input**: $2.50 / 1M tokens
- **Cached Input**: $0.25 / 1M tokens
- **Output**: $10.00 / 1M tokens (estimated, need to verify)

### GPT-5.4 mini (Strongest Mini)
- **Input**: $0.75 / 1M tokens
- **Cached Input**: $0.075 / 1M tokens
- **Output**: $4.50 / 1M tokens

**Note**: OpenAI uses "Cached input" terminology (similar to Claude's cache hits)

---

## 3. Google Gemini

**Pricing Model**: Token-based with context caching
**Source**: https://ai.google.dev/pricing

### Gemini 3.5 Flash
**Free Tier**: Free for all operations
**Paid Tier** (per 1M tokens):
- **Input**: $1.50
- **Output** (including thinking tokens): $9.00
- **Context Caching**: $0.15 + $1.00 / 1,000,000 (storage price)

### Gemini 3.1 Flash-Lite (Cost-Efficient)
**Free Tier**: Free for all operations
**Paid Tier** (per 1M tokens):
- **Input**: $0.25 (text/image), $0.50 (audio)
- **Output**: (need to verify - likely ~$1.50)
- **Context Caching**: Similar structure to 3.5 Flash

### Gemini 3.1 Pro Preview (Latest Performance)
**Free Tier**: Not available
**Paid Tier** (per 1M tokens):
- **Input**: 
  - $2.00 (prompts ≤128K tokens)
  - $4.00 (prompts >128K tokens)
- **Output** (including thinking tokens):
  - $12.00 (prompts ≤128K tokens)
  - $18.00 (prompts >128K tokens)
- **Context Caching**:
  - $0.20 (prompts ≤128K)
  - $0.40 (prompts >128K)
  - $4.50 / 1,000,000 (storage price)

**Note**: Gemini has tiered pricing based on prompt length (≤128K vs >128K)

---

## 4. Cursor & GitHub Copilot

**Status**: These are subscription-based IDE tools, NOT token-based APIs
**Recommendation**: Exclude from this calculator OR create separate subscription comparison tool

### Cursor Pricing (Subscription)
- Hobby: Free (limited)
- Individual: $20/mo
- Teams: $40/user/mo

### GitHub Copilot Pricing (Subscription)
- Free: $0 (50 requests/month, 2,000 completions/month)
- Pro: $10/mo (300 premium requests, unlimited basic)

**Challenge**: Cannot directly compare subscription pricing to token-based pricing without making assumptions about usage patterns.

---

## 5. Antigravity

**Status**: NOT a code assistant - it's a science Q&A platform
**Recommendation**: Replace with another vendor

---

## Recommended Vendors for Calculator

Based on research, recommend implementing these **token-based API** vendors:

1. **Claude (Anthropic)** - Already implemented ✅
2. **OpenAI (GPT-5.5, GPT-5.4, GPT-5.4 mini)** - Token-based API
3. **Google Gemini (3.5 Flash, 3.1 Flash-Lite, 3.1 Pro)** - Token-based API

**Optional additions**:
- **Anthropic Claude via AWS Bedrock** (different pricing)
- **Azure OpenAI** (different pricing structure)
- **Cohere** (token-based API)

---

## Implementation Considerations

### 1. Cache Pricing Differences

**Claude**:
- Two cache write tiers: 5m and 1h
- Cache hits are 90% cheaper than writes
- User selects duration

**OpenAI**:
- Single "Cached input" price
- No duration selection needed
- Simpler model

**Gemini**:
- Context caching with storage price
- More complex: caching price + storage price
- Tiered by prompt length (≤128K vs >128K)

### 2. Prompt Length Tiers (Gemini Only)

Gemini 3.1 Pro has different prices for:
- Prompts ≤128K tokens
- Prompts >128K tokens

**UI Consideration**: Add prompt length selector for Gemini models

### 3. Thinking Tokens (Gemini)

Gemini explicitly includes "thinking tokens" in output pricing.
This is similar to Claude's reasoning tokens but priced differently.

### 4. Free Tiers

- **Gemini**: Has generous free tiers for Flash models
- **OpenAI**: No free tier for API
- **Claude**: No free tier for API

**UI Consideration**: Show "Free" for Gemini Flash models when applicable

---

## Proposed Data Structure

```javascript
const VENDOR_PRICING = {
  'claude': {
    models: {
      'Sonnet 4': {
        base_input: 3.00,
        cache_write_5m: 3.75,
        cache_write_1h: 6.00,
        cache_hit: 0.30,
        output: 15.00
      },
      // ... other Claude models
    },
    cache_model: 'duration_based', // 5m or 1h
    has_free_tier: false
  },
  'openai': {
    models: {
      'GPT-5.5': {
        base_input: 5.00,
        cached_input: 0.50,
        output: 30.00
      },
      'GPT-5.4': {
        base_input: 2.50,
        cached_input: 0.25,
        output: 10.00
      },
      'GPT-5.4 mini': {
        base_input: 0.75,
        cached_input: 0.075,
        output: 4.50
      }
    },
    cache_model: 'simple', // just cached vs uncached
    has_free_tier: false
  },
  'gemini': {
    models: {
      'Gemini 3.5 Flash': {
        input_small: 1.50,  // ≤128K
        input_large: 1.50,  // >128K (same for Flash)
        output_small: 9.00,
        output_large: 9.00,
        cache_price_small: 0.15,
        cache_price_large: 0.15,
        cache_storage: 1.00,
        free_tier: true
      },
      'Gemini 3.1 Pro Preview': {
        input_small: 2.00,   // ≤128K
        input_large: 4.00,   // >128K
        output_small: 12.00,
        output_large: 18.00,
        cache_price_small: 0.20,
        cache_price_large: 0.40,
        cache_storage: 4.50,
        free_tier: false
      }
    },
    cache_model: 'tiered', // based on prompt length
    has_free_tier: true,
    prompt_length_threshold: 128000 // 128K tokens
  }
};
```

---

## Next Steps

1. Confirm vendor selection (Claude + OpenAI + Gemini)
2. Implement vendor-specific UI controls:
   - Claude: Cache duration selector (5m/1h)
   - OpenAI: Simple cache toggle
   - Gemini: Prompt length selector (≤128K / >128K) + free tier indicator
3. Update calculation logic for each vendor's pricing model
4. Add vendor comparison view
5. Test all calculations

---

## Questions for User

1. Should we include Gemini's free tier in calculations?
2. For Gemini Pro, should we default to ≤128K or >128K pricing?
3. Do you want to add any other token-based API vendors (Cohere, AWS Bedrock, Azure OpenAI)?