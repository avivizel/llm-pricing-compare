/**
 * Shared cost calculation engine for the web UI.
 * Mirrors cost_engine.py logic; reads normalized pricing.json schema.
 */
const CostEngine = (() => {
    const TOTAL_TOKENS = 1_000_000;

    function splitTokens(totalTokens, inputOutputRatio) {
        if (inputOutputRatio <= 0) {
            return { inputTokens: 0, outputTokens: totalTokens };
        }
        const outputTokens = totalTokens / (inputOutputRatio + 1);
        const inputTokens = totalTokens - outputTokens;
        return { inputTokens, outputTokens };
    }

    function mtokCost(tokens, pricePerMtok) {
        return (tokens / 1_000_000) * pricePerMtok;
    }

    function buildResult({
        inputTokens,
        outputTokens,
        cacheHits,
        cacheWrites,
        outputCost,
        cacheHitCost,
        cacheWriteCost,
        outputUnitPrice,
        cacheHitUnitPrice,
        cacheWriteUnitPrice,
    }) {
        return {
            inputTokens: Math.round(inputTokens),
            outputTokens: Math.round(outputTokens),
            cacheHits: Math.round(cacheHits),
            cacheWrites: Math.round(cacheWrites),
            outputCost,
            cacheHitCost,
            cacheWriteCost,
            totalCost: outputCost + cacheHitCost + cacheWriteCost,
            outputUnitPrice,
            cacheHitUnitPrice,
            cacheWriteUnitPrice,
        };
    }

    function getCachePrice(pricing, promptLength) {
        const suffix = promptLength === 'large' ? 'large' : 'small';
        return pricing[`cache_price_${suffix}`] ?? pricing[`cache_${suffix}`] ?? pricing[`input_${suffix}`];
    }

    function calculateClaude(totalTokens, ratio, cacheHitRate, pricing, cacheDuration = '1h') {
        const { inputTokens, outputTokens } = splitTokens(totalTokens, ratio);
        const cacheHits = inputTokens * cacheHitRate;
        const cacheWrites = inputTokens * (1 - cacheHitRate);
        const cacheWritePrice = pricing[`cache_write_${cacheDuration}`];

        return buildResult({
            inputTokens,
            outputTokens,
            cacheHits,
            cacheWrites,
            outputCost: mtokCost(outputTokens, pricing.output),
            cacheHitCost: mtokCost(cacheHits, pricing.cache_hit),
            cacheWriteCost: mtokCost(cacheWrites, cacheWritePrice),
            outputUnitPrice: pricing.output,
            cacheHitUnitPrice: pricing.cache_hit,
            cacheWriteUnitPrice: cacheWritePrice,
        });
    }

    function calculateOpenAI(totalTokens, ratio, cacheHitRate, pricing) {
        const { inputTokens, outputTokens } = splitTokens(totalTokens, ratio);
        const cacheHits = inputTokens * cacheHitRate;
        const cacheWrites = inputTokens * (1 - cacheHitRate);
        const cachedPrice = pricing.cached_input ?? pricing.base_input;

        return buildResult({
            inputTokens,
            outputTokens,
            cacheHits,
            cacheWrites,
            outputCost: mtokCost(outputTokens, pricing.output),
            cacheHitCost: mtokCost(cacheHits, cachedPrice),
            cacheWriteCost: mtokCost(cacheWrites, pricing.base_input),
            outputUnitPrice: pricing.output,
            cacheHitUnitPrice: cachedPrice,
            cacheWriteUnitPrice: pricing.base_input,
        });
    }

    function calculateGemini(totalTokens, ratio, cacheHitRate, pricing, promptLength = 'small') {
        const { inputTokens, outputTokens } = splitTokens(totalTokens, ratio);
        const cacheHits = inputTokens * cacheHitRate;
        const cacheWrites = inputTokens * (1 - cacheHitRate);
        const suffix = promptLength === 'large' ? 'large' : 'small';
        const inputPrice = pricing[`input_${suffix}`];
        const outputPrice = pricing[`output_${suffix}`];
        const cachePrice = getCachePrice(pricing, promptLength);

        return buildResult({
            inputTokens,
            outputTokens,
            cacheHits,
            cacheWrites,
            outputCost: mtokCost(outputTokens, outputPrice),
            cacheHitCost: mtokCost(cacheHits, cachePrice),
            cacheWriteCost: mtokCost(cacheWrites, inputPrice),
            outputUnitPrice: outputPrice,
            cacheHitUnitPrice: cachePrice,
            cacheWriteUnitPrice: inputPrice,
        });
    }

    function calculateSimple(totalTokens, ratio, pricing) {
        const { inputTokens, outputTokens } = splitTokens(totalTokens, ratio);
        return buildResult({
            inputTokens,
            outputTokens,
            cacheHits: 0,
            cacheWrites: inputTokens,
            outputCost: mtokCost(outputTokens, pricing.output),
            cacheHitCost: 0,
            cacheWriteCost: mtokCost(inputTokens, pricing.base_input),
            outputUnitPrice: pricing.output,
            cacheHitUnitPrice: pricing.base_input,
            cacheWriteUnitPrice: pricing.base_input,
        });
    }

    function calculateSubscription(pricing) {
        return {
            inputTokens: 0,
            outputTokens: 0,
            cacheHits: 0,
            cacheWrites: 0,
            outputCost: 0,
            cacheHitCost: 0,
            cacheWriteCost: 0,
            totalCost: pricing.subscription,
            outputUnitPrice: 0,
            cacheHitUnitPrice: 0,
            cacheWriteUnitPrice: 0,
            subscription: pricing.subscription,
            unit: pricing.unit || 'per user/month',
        };
    }

    function pricingKind(pricing) {
        if (pricing.subscription !== undefined) return 'subscription';
        if (pricing.cache_hit !== undefined && pricing.cache_write_5m !== undefined) return 'claude';
        if (pricing.input_small !== undefined) return 'gemini';
        if (pricing.cached_input !== undefined) return 'openai';
        return 'simple';
    }

    function supportsCacheControls(pricing) {
        if (pricing.subscription !== undefined) return false;
        return Boolean(
            pricing.cache_hit ||
            pricing.cached_input ||
            pricing.cache_price_small ||
            pricing.cache_small ||
            pricing.input_small
        );
    }

    function calculateCost(pricing, inputOutputRatio, cacheHitRate, options = {}) {
        const {
            cacheDuration = '1h',
            promptLength = 'small',
        } = options;

        if (pricing.subscription !== undefined) {
            return calculateSubscription(pricing);
        }
        if (pricing.cache_hit !== undefined && pricing.cache_write_5m !== undefined) {
            return calculateClaude(TOTAL_TOKENS, inputOutputRatio, cacheHitRate, pricing, cacheDuration);
        }
        if (pricing.input_small !== undefined) {
            return calculateGemini(TOTAL_TOKENS, inputOutputRatio, cacheHitRate, pricing, promptLength);
        }
        if (pricing.cached_input !== undefined && pricing.base_input !== undefined && pricing.output !== undefined) {
            return calculateOpenAI(TOTAL_TOKENS, inputOutputRatio, cacheHitRate, pricing);
        }
        if (pricing.base_input !== undefined && pricing.output !== undefined) {
            return calculateSimple(TOTAL_TOKENS, inputOutputRatio, pricing);
        }
        return null;
    }

    return {
        TOTAL_TOKENS,
        calculateCost,
        pricingKind,
        supportsCacheControls,
    };
})();
