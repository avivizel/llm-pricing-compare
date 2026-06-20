import { readFileSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it, vi } from 'vitest';

const __dirname = dirname(fileURLToPath(import.meta.url));
const rootDir = resolve(__dirname, '../..');

const CostEngine = {
  TOTAL_TOKENS: 1_000_000,
  pricingKind: () => 'standard',
  supportsCacheControls: () => true,
  calculateCost(modelData, inputOutputRatio, cacheHitRate) {
    if (Number.isNaN(cacheHitRate) || Number.isNaN(inputOutputRatio) || inputOutputRatio < 1) {
      return null;
    }
    const outputTokens = 1_000_000 / (inputOutputRatio + 1);
    const inputTokens = 1_000_000 - outputTokens;
    const outputCost = (outputTokens / 1_000_000) * (modelData.output || 0);
    const inputCost = (inputTokens / 1_000_000) * (modelData.base_input || 0);
    return {
      inputTokens: Math.round(inputTokens),
      outputTokens: Math.round(outputTokens),
      totalCost: outputCost + inputCost,
    };
  },
};

function loadPricingUI() {
  const script = readFileSync(resolve(rootDir, 'pricing-ui.js'), 'utf8');
  eval(script);
  return globalThis.PricingUI;
}

function buildFixtureDom() {
  document.body.innerHTML = `
    <select id="vendor"><option value="">Loading providers…</option></select>
    <select id="model" disabled><option value="">Select a provider first</option></select>
    <div id="pricingSource"></div>
    <div id="costChart" class="cost-chart">
      <div class="cost-chart-empty">Loading pricing data…</div>
    </div>
    <input id="cacheHitRate" type="number" value="75" />
    <input id="inputOutputRatio" type="number" value="80" />
  `;
  return {
    vendorSelect: document.getElementById('vendor'),
    modelSelect: document.getElementById('model'),
    costChart: document.getElementById('costChart'),
    pricingSource: document.getElementById('pricingSource'),
  };
}

const SAMPLE_PRICING = {
  last_updated: '2026-06-20T12:00:00+00:00',
  vendors: {
    claude: {
      provider_name: 'Anthropic',
      models: {
        'Opus 4.8': { base_input: 5.0, output: 25.0 },
      },
    },
    openai: {
      provider_name: 'OpenAI',
      models: {
        'GPT-5.5': { base_input: 1.25, output: 10.0 },
      },
    },
  },
};

describe('PricingUI vertical slice', () => {
  let PricingUI;

  beforeAll(() => {
    globalThis.CostEngine = CostEngine;
    PricingUI = loadPricingUI();
  });

  it('shows loading state before data is applied', () => {
    const dom = buildFixtureDom();
    expect(dom.costChart.textContent).toContain(PricingUI.LOADING_MESSAGE);
    expect(dom.vendorSelect.options[0].textContent).toContain('Loading');
  });

  it('renders chart rows and provider options from returned pricing data', () => {
    const dom = buildFixtureDom();
    const state = { pricingData: null };

    const entries = [
      {
        vendorKey: 'claude',
        modelName: 'Opus 4.8',
        label: 'Anthropic · Opus 4.8',
        cost: 12.5,
        satisfactionScore: 3.8,
        satisfactionLabel: 'CSAT 3.80/5',
        satisfactionSummary: 'CSAT 3.80/5',
      },
      {
        vendorKey: 'openai',
        modelName: 'GPT-5.5',
        label: 'OpenAI · GPT-5.5',
        cost: 3.2,
        satisfactionScore: 3.5,
        satisfactionLabel: 'CSAT 3.50/5',
        satisfactionSummary: 'CSAT 3.50/5',
      },
    ];

    PricingUI.applyPricingData(SAMPLE_PRICING, 'Test source', state, dom, {
      updateCostChart: () => PricingUI.renderCostChart(entries, dom),
    });

    expect(state.pricingData.vendors.claude).toBeTruthy();
    expect(dom.vendorSelect.options).toHaveLength(2);
    expect(dom.vendorSelect.options[0].textContent).toBe('Anthropic');
    expect(dom.vendorSelect.options[1].textContent).toBe('OpenAI');

    const rows = dom.costChart.querySelectorAll('.chart-row');
    expect(rows).toHaveLength(2);
    expect(rows[0].querySelector('.chart-label').textContent).toBe('Anthropic · Opus 4.8');
    expect(rows[0].querySelector('.chart-value').textContent).toMatch(/^\$/);
  });

  it('shows empty state when vendors object is empty', () => {
    const dom = buildFixtureDom();
    const state = { pricingData: null };

    PricingUI.applyPricingData({ vendors: {} }, 'Empty', state, dom, {
      updateCostChart: () => PricingUI.renderCostChart([], dom),
    });

    expect(dom.vendorSelect.options[0].textContent).toBe(PricingUI.NO_PROVIDERS_MESSAGE);
    expect(dom.costChart.textContent).toContain(PricingUI.EMPTY_CHART_MESSAGE);
  });

  it('shows error state when fetch fails and leaves vendor select unset', async () => {
    const dom = buildFixtureDom();
    const state = { pricingData: null };
    const alertFn = vi.fn();
    const fetchFn = vi.fn().mockRejectedValue(new Error('network down'));

    const result = await PricingUI.loadPricing({
      fetchFn,
      windowRef: { location: { protocol: 'http:' } },
      dom,
      state,
      alertFn,
    });

    expect(result.ok).toBe(false);
    expect(alertFn).toHaveBeenCalledOnce();
    expect(alertFn.mock.calls[0][0]).toContain('update_pricing.py');
    expect(state.pricingData).toBeNull();
    expect(dom.vendorSelect.options[0].textContent).toContain('Loading');
  });

  it('uses PRICING_DATA bundle without calling fetch', async () => {
    const dom = buildFixtureDom();
    const state = { pricingData: null };
    const fetchFn = vi.fn();
    const windowRef = {
      PRICING_DATA: SAMPLE_PRICING,
      location: { protocol: 'http:' },
    };

    const result = await PricingUI.loadPricing({
      fetchFn,
      windowRef,
      dom,
      state,
    });

    expect(result.ok).toBe(true);
    expect(result.source).toBe('bundle');
    expect(fetchFn).not.toHaveBeenCalled();
    expect(state.pricingData.vendors.claude).toBeTruthy();
    expect(dom.vendorSelect.options[0].textContent).toBe('Anthropic');
  });

  it('mentions serve.py when fetch fails on file protocol', async () => {
    const dom = buildFixtureDom();
    const alertFn = vi.fn();

    await PricingUI.loadPricing({
      fetchFn: vi.fn().mockRejectedValue(new Error('blocked')),
      windowRef: { location: { protocol: 'file:' } },
      dom,
      state: { pricingData: null },
      alertFn,
    });

    expect(alertFn.mock.calls[0][0]).toContain('serve.py');
  });

  it('re-orders chart rows when sort mode changes', () => {
    const dom = buildFixtureDom();
    const entries = [
      {
        vendorKey: 'openai',
        modelName: 'GPT-5.5',
        label: 'OpenAI · GPT-5.5',
        cost: 3.0,
        satisfactionScore: 5.0,
        satisfactionLabel: 'high',
        satisfactionSummary: 'high',
      },
      {
        vendorKey: 'claude',
        modelName: 'Opus 4.8',
        label: 'Anthropic · Opus 4.8',
        cost: 12.0,
        satisfactionScore: 2.0,
        satisfactionLabel: 'low',
        satisfactionSummary: 'low',
      },
    ];

    PricingUI.renderCostChart(entries, dom, { chartSortMode: 'price' });
    let labels = [...dom.costChart.querySelectorAll('.chart-label')].map(el => el.textContent);
    expect(labels[0]).toBe('Anthropic · Opus 4.8');

    PricingUI.renderCostChart(entries, dom, { chartSortMode: 'satisfaction' });
    labels = [...dom.costChart.querySelectorAll('.chart-label')].map(el => el.textContent);
    expect(labels[0]).toBe('OpenAI · GPT-5.5');
  });

  it('skips vendors with empty models when building provider list', () => {
    const dom = buildFixtureDom();
    const pricing = {
      vendors: {
        claude: {
          provider_name: 'Anthropic',
          models: { 'Opus 4.8': { base_input: 5.0, output: 25.0 } },
        },
        empty_vendor: { provider_name: 'Empty', models: {} },
      },
    };

    PricingUI.populateVendors(pricing, dom);
    expect(dom.vendorSelect.options).toHaveLength(1);
    expect(dom.vendorSelect.options[0].textContent).toBe('Anthropic');
  });

  it('shows empty chart when all models fail cost calculation (invalid ratio)', () => {
    const dom = buildFixtureDom();
    const invalidRatio = Number.NaN;
    const result = CostEngine.calculateCost(
      { base_input: 5.0, output: 25.0 },
      invalidRatio,
      0.75,
    );
    expect(result).toBeNull();

    expect(() => PricingUI.renderCostChart([], dom)).not.toThrow();
    expect(dom.costChart.textContent).toContain(PricingUI.EMPTY_CHART_MESSAGE);
    expect(dom.costChart.querySelectorAll('.chart-row')).toHaveLength(0);
  });
});
