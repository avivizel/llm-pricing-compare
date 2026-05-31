# Multi-Vendor Cost Calculator Implementation Plan

## Research Summary

### Vendor Pricing Models Found:

#### 1. **Claude (Anthropic)** - Already Implemented ✅
- **Model**: Token-based pricing (per MTok)
- **Tiers**: Opus, Sonnet, Haiku (multiple versions)
- **Features**: 
  - Separate input/output pricing
  - Prompt caching (5m and 1h durations)
  - Cache hit pricing (90% cheaper than writes)
- **Current Implementation**: Fully functional with all models

#### 2. **Cursor**
- **Model**: Subscription-based with usage limits
- **Pricing Tiers**:
  - Hobby: Free (limited Agent requests, limited Tab completions)
  - Individual: $20/mo (Pro, Pro+, Ultra - extended limits on Agent)
  - Teams: $40/user/mo
  - Enterprise: Custom
- **Challenge**: Not token-based, uses request/completion limits
- **Conversion Approach**: Need to estimate tokens per request/completion

#### 3. **GitHub Copilot**
- **Model**: Subscription-based with usage limits
- **Pricing Tiers**:
  - Free: $0 (50 agent mode/chat requests/month, 2,000 completions/month, Haiku 4.5, GPT-5 mini)
  - Pro: $10/user/month (300 premium requests with buy-more option, unlimited agent mode/chats with GPT-5 mini, unlimited inline suggestions)
- **Challenge**: Hybrid model - subscription + request limits
- **Conversion Approach**: Need to estimate tokens per request and calculate effective cost per 1M tokens

#### 4. **Antigravity**
- **Status**: NOT a code assistant - it's a science Q&A platform
- **Recommendation**: Replace with another vendor (Windsurf, Codeium, Tabnine, or Amazon CodeWhisperer)

---

## Implementation Strategy

### Option A: Direct Comparison (Recommended)
Convert subscription-based pricing to "effective cost per 1M tokens" by:
1. Estimating average tokens per request/completion
2. Calculating monthly token capacity
3. Deriving cost per 1M tokens

### Option B: Separate Calculators
Create different calculation modes:
- Token-based (Claude, OpenAI API)
- Subscription-based (Cursor, Copilot)
- Show both side-by-side for comparison

---

## Proposed UI Design

```
┌─────────────────────────────────────────────────────────┐
│  🤖 AI Code Assistant Cost Calculator                   │
│  Compare costs across different AI coding assistants    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│  Select Vendor:                                         │
│  ○ Claude (Token-based)                                 │
│  ○ Cursor (Subscription)                                │
│  ○ GitHub Copilot (Subscription)                        │
│  ○ [Alternative Vendor]                                 │
└─────────────────────────────────────────────────────────┘

[Vendor-specific parameters appear here based on selection]

┌─────────────────────────────────────────────────────────┐
│  💰 Cost Calculation Result                             │
│  [Results displayed here]                               │
└─────────────────────────────────────────────────────────┘
```

---

## Implementation Steps

### Phase 1: Architecture Update
1. Refactor pricing data structure to support multiple vendor types
2. Create vendor-specific calculation functions
3. Update UI to show vendor selector

### Phase 2: Cursor Integration
1. Define Cursor pricing structure
2. Add estimation parameters (avg tokens per request/completion)
3. Implement cost calculation logic
4. Add Cursor-specific UI inputs

### Phase 3: GitHub Copilot Integration
1. Define Copilot pricing structure
2. Add estimation parameters
3. Implement cost calculation logic
4. Add Copilot-specific UI inputs

### Phase 4: Alternative Vendor (TBD)
1. Research and select replacement for Antigravity
2. Implement pricing structure
3. Add calculation logic
4. Add vendor-specific UI

### Phase 5: Testing & Documentation
1. Test all vendor calculations
2. Update README with new features
3. Add comparison examples
4. Update AGENTS.md

---

## Key Assumptions for Subscription-Based Vendors

### Cursor Estimation:
- Average request: ~10,000 tokens (context + response)
- Average completion: ~500 tokens
- Monthly usage patterns vary significantly

### GitHub Copilot Estimation:
- Agent mode request: ~8,000 tokens
- Inline completion: ~200 tokens
- Premium request: ~15,000 tokens

---

## Questions to Resolve

1. **Antigravity Replacement**: Which vendor should we use instead?
   - Windsurf (Codeium)
   - Tabnine
   - Amazon CodeWhisperer
   - Replit AI
   - Other?

2. **Comparison Basis**: Should we:
   - Convert everything to "cost per 1M tokens"?
   - Show monthly subscription cost separately?
   - Both?

3. **Estimation Parameters**: Should users be able to adjust:
   - Average tokens per request?
   - Request frequency?
   - Usage patterns?

---

## Next Steps

Please confirm:
1. Which vendor should replace Antigravity?
2. Preferred comparison approach (Option A or B)?
3. Any specific features or parameters you want included?

Once confirmed, I'll proceed with the implementation.