/**
 * Pricing UI helpers — load pricing data and render provider/chart views.
 * Used by index-all-vendors.html and frontend tests.
 */
const PricingUI = (() => {
    const LOADING_MESSAGE = 'Loading pricing data…';
    const EMPTY_CHART_MESSAGE = 'No pricing data available for chart.';
    const NO_PROVIDERS_MESSAGE = 'No providers available';

    function providerLabel(vendorKey, vendorData) {
        return vendorData?.provider_name
            || vendorKey.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
    }

    function isPricingModel(modelData) {
        if (!modelData || typeof modelData !== 'object') {
            return false;
        }
        return (
            modelData.subscription !== undefined
            || modelData.base_input !== undefined
            || modelData.input_small !== undefined
            || modelData.input !== undefined
        );
    }

    function getVendorModels(pricingData, vendorKey) {
        const models = pricingData?.vendors?.[vendorKey]?.models;
        if (!models || typeof models !== 'object') {
            return [];
        }
        return Object.entries(models).filter(([, modelData]) => isPricingModel(modelData));
    }

    function allModelNames(pricingData) {
        const names = new Set();
        if (!pricingData?.vendors) {
            return names;
        }
        for (const vendorKey of Object.keys(pricingData.vendors)) {
            for (const [modelName] of getVendorModels(pricingData, vendorKey)) {
                names.add(modelName.toLowerCase());
            }
        }
        return names;
    }

    function populateVendors(pricingData, dom, hooks = {}) {
        const vendorSelect = dom.vendorSelect;
        const previousVendor = vendorSelect.value;
        vendorSelect.innerHTML = '';

        if (!pricingData?.vendors) {
            vendorSelect.innerHTML = `<option value="">${NO_PROVIDERS_MESSAGE}</option>`;
            if (hooks.populateModels) {
                hooks.populateModels();
            }
            return;
        }

        const modelNames = allModelNames(pricingData);
        const providers = Object.entries(pricingData.vendors)
            .filter(([vendorKey]) => getVendorModels(pricingData, vendorKey).length > 0)
            .map(([vendorKey, vendorData]) => ({
                key: vendorKey,
                label: providerLabel(vendorKey, vendorData),
            }))
            .filter(entry => !modelNames.has(entry.label.toLowerCase()))
            .sort((a, b) => a.label.localeCompare(b.label));

        if (providers.length === 0) {
            vendorSelect.innerHTML = `<option value="">${NO_PROVIDERS_MESSAGE}</option>`;
            if (hooks.populateModels) {
                hooks.populateModels();
            }
            return;
        }

        for (const provider of providers) {
            const option = document.createElement('option');
            option.value = provider.key;
            option.textContent = provider.label;
            vendorSelect.appendChild(option);
        }

        const availableKeys = new Set(providers.map(p => p.key));
        if (previousVendor && availableKeys.has(previousVendor)) {
            vendorSelect.value = previousVendor;
        } else {
            vendorSelect.selectedIndex = 0;
        }

        if (hooks.populateModels) {
            hooks.populateModels();
        }
    }

    function renderCostChart(entries, dom, options = {}) {
        const chartEl = dom.costChart;
        const chartSortMode = options.chartSortMode || 'price';
        const selectedVendor = options.selectedVendor || '';
        const selectedModel = options.selectedModel || '';

        if (!entries || entries.length === 0) {
            chartEl.innerHTML = `<div class="cost-chart-empty">${EMPTY_CHART_MESSAGE}</div>`;
            return;
        }

        const sorted = [...entries];
        if (chartSortMode === 'satisfaction') {
            sorted.sort((a, b) => b.satisfactionScore - a.satisfactionScore);
        } else {
            sorted.sort((a, b) => b.cost - a.cost);
        }

        const maxBarValue = chartSortMode === 'satisfaction'
            ? Math.max(...sorted.map(entry => Math.max(0, entry.satisfactionScore)), 0.01)
            : (sorted[0].cost || 1);

        chartEl.innerHTML = '';

        for (const entry of sorted) {
            const isSelected = entry.vendorKey === selectedVendor && entry.modelName === selectedModel;
            const row = document.createElement('div');
            row.className = 'chart-row' + (isSelected ? ' selected' : '');
            row.dataset.vendor = entry.vendorKey;
            row.dataset.model = entry.modelName;

            const label = document.createElement('div');
            label.className = 'chart-label';
            label.textContent = entry.label;
            label.title = chartSortMode === 'satisfaction'
                ? (entry.satisfactionSummary || entry.satisfactionLabel)
                : `${entry.label} — $${entry.cost.toFixed(4)}`;

            const barWrap = document.createElement('div');
            barWrap.className = 'chart-bar-wrap';
            const bar = document.createElement('div');
            bar.className = 'chart-bar';
            const barValue = chartSortMode === 'satisfaction'
                ? Math.max(0, entry.satisfactionScore)
                : entry.cost;
            bar.style.width = `${Math.max(2, (barValue / maxBarValue) * 100)}%`;
            barWrap.appendChild(bar);

            const value = document.createElement('div');
            value.className = 'chart-value';
            if (chartSortMode === 'satisfaction') {
                value.textContent = entry.satisfactionLabel;
                value.title = entry.satisfactionSummary || entry.satisfactionLabel;
            } else {
                value.textContent = '$' + entry.cost.toFixed(4);
            }

            row.appendChild(label);
            row.appendChild(barWrap);
            row.appendChild(value);
            chartEl.appendChild(row);
        }
    }

    function applyPricingData(data, sourceLabel, state, dom, hooks = {}) {
        state.pricingData = data;
        const sourceEl = dom.pricingSource;
        if (sourceEl) {
            if (data.last_updated) {
                sourceEl.textContent = `${sourceLabel} (updated ${new Date(data.last_updated).toLocaleString()})`;
            } else {
                sourceEl.textContent = sourceLabel;
            }
        }
        populateVendors(data, dom, hooks);
        if (hooks.updateCostChart) {
            hooks.updateCostChart();
        }
        return data;
    }

    async function loadPricing(options) {
        const {
            fetchFn = fetch.bind(globalThis),
            windowRef = globalThis,
            dom,
            state,
            hooks = {},
            alertFn = msg => globalThis.alert(msg),
        } = options;

        if (windowRef.PRICING_DATA && windowRef.PRICING_DATA.vendors) {
            applyPricingData(windowRef.PRICING_DATA, 'Using local pricing store', state, dom, hooks);
            return { ok: true, source: 'bundle' };
        }

        try {
            const response = await fetchFn('pricing.json');
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }
            applyPricingData(await response.json(), 'Using local pricing store', state, dom, hooks);
            return { ok: true, source: 'fetch' };
        } catch (error) {
            console.error('Failed to load pricing data:', error);
            const onFileProtocol = windowRef.location?.protocol === 'file:';
            const message = onFileProtocol
                ? 'Could not load pricing.json when opening this file directly.\n\nRun: python serve.py\nThen open: http://localhost:8000/index-all-vendors.html\n\nOr run: python update_pricing.py to regenerate pricing-data.js'
                : 'Failed to load pricing data. Run: python update_pricing.py';
            alertFn(message);
            return { ok: false, error };
        }
    }

    function showLoadingState(dom) {
        if (dom.costChart) {
            dom.costChart.innerHTML = `<div class="cost-chart-empty">${LOADING_MESSAGE}</div>`;
        }
    }

    return {
        LOADING_MESSAGE,
        EMPTY_CHART_MESSAGE,
        NO_PROVIDERS_MESSAGE,
        providerLabel,
        isPricingModel,
        getVendorModels,
        allModelNames,
        populateVendors,
        renderCostChart,
        applyPricingData,
        loadPricing,
        showLoadingState,
    };
})();

if (typeof globalThis !== 'undefined') {
    globalThis.PricingUI = PricingUI;
}

if (typeof module !== 'undefined' && module.exports) {
    module.exports = PricingUI;
}
