"""Shared cost calculation logic for all vendors."""

from __future__ import annotations

from typing import Any


def split_tokens(total_tokens: int, input_output_ratio: float) -> tuple[float, float]:
    """Split total tokens using input:output ratio (e.g. 80 means 80:1)."""
    if input_output_ratio <= 0:
        return 0.0, float(total_tokens)
    output_tokens = total_tokens / (input_output_ratio + 1)
    input_tokens = total_tokens - output_tokens
    return input_tokens, output_tokens


def _mtok_cost(tokens: float, price_per_mtok: float) -> float:
    return (tokens / 1_000_000) * price_per_mtok


def _result(
    *,
    input_tokens: float,
    output_tokens: float,
    cache_hits: float,
    cache_writes: float,
    output_cost: float,
    cache_hit_cost: float,
    cache_write_cost: float,
    output_unit_price: float,
    cache_hit_unit_price: float,
    cache_write_unit_price: float,
) -> dict[str, Any]:
    total_cost = output_cost + cache_hit_cost + cache_write_cost
    return {
        "input_tokens": int(input_tokens),
        "output_tokens": int(output_tokens),
        "cache_hits": int(cache_hits),
        "cache_writes": int(cache_writes),
        "output_cost": round(output_cost, 4),
        "cache_hit_cost": round(cache_hit_cost, 4),
        "cache_write_cost": round(cache_write_cost, 4),
        "total_cost": round(total_cost, 4),
        "output_unit_price": output_unit_price,
        "cache_hit_unit_price": cache_hit_unit_price,
        "cache_write_unit_price": cache_write_unit_price,
    }


def calculate_claude(
    total_tokens: int,
    input_output_ratio: float,
    cache_hit_rate: float,
    pricing: dict[str, Any],
    cache_duration: str = "1h",
) -> dict[str, Any]:
    input_tokens, output_tokens = split_tokens(total_tokens, input_output_ratio)
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    cache_write_price = pricing[f"cache_write_{cache_duration}"]

    return _result(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_hits=cache_hits,
        cache_writes=cache_writes,
        output_cost=_mtok_cost(output_tokens, pricing["output"]),
        cache_hit_cost=_mtok_cost(cache_hits, pricing["cache_hit"]),
        cache_write_cost=_mtok_cost(cache_writes, cache_write_price),
        output_unit_price=pricing["output"],
        cache_hit_unit_price=pricing["cache_hit"],
        cache_write_unit_price=cache_write_price,
    )


def calculate_openai_style(
    total_tokens: int,
    input_output_ratio: float,
    cache_hit_rate: float,
    pricing: dict[str, Any],
) -> dict[str, Any]:
    input_tokens, output_tokens = split_tokens(total_tokens, input_output_ratio)
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)
    cached_price = pricing.get("cached_input", pricing["base_input"])

    return _result(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_hits=cache_hits,
        cache_writes=cache_writes,
        output_cost=_mtok_cost(output_tokens, pricing["output"]),
        cache_hit_cost=_mtok_cost(cache_hits, cached_price),
        cache_write_cost=_mtok_cost(cache_writes, pricing["base_input"]),
        output_unit_price=pricing["output"],
        cache_hit_unit_price=cached_price,
        cache_write_unit_price=pricing["base_input"],
    )


def calculate_gemini(
    total_tokens: int,
    input_output_ratio: float,
    cache_hit_rate: float,
    pricing: dict[str, Any],
    prompt_length: str = "small",
) -> dict[str, Any]:
    input_tokens, output_tokens = split_tokens(total_tokens, input_output_ratio)
    cache_hits = input_tokens * cache_hit_rate
    cache_writes = input_tokens * (1 - cache_hit_rate)

    suffix = "small" if prompt_length == "small" else "large"
    input_price = pricing[f"input_{suffix}"]
    output_price = pricing[f"output_{suffix}"]
    cache_price = pricing.get(f"cache_price_{suffix}", pricing.get(f"cache_{suffix}", input_price))

    return _result(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_hits=cache_hits,
        cache_writes=cache_writes,
        output_cost=_mtok_cost(output_tokens, output_price),
        cache_hit_cost=_mtok_cost(cache_hits, cache_price),
        cache_write_cost=_mtok_cost(cache_writes, input_price),
        output_unit_price=output_price,
        cache_hit_unit_price=cache_price,
        cache_write_unit_price=input_price,
    )


def calculate_simple(
    total_tokens: int,
    input_output_ratio: float,
    pricing: dict[str, Any],
) -> dict[str, Any]:
    input_tokens, output_tokens = split_tokens(total_tokens, input_output_ratio)
    return _result(
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cache_hits=0,
        cache_writes=input_tokens,
        output_cost=_mtok_cost(output_tokens, pricing["output"]),
        cache_hit_cost=0.0,
        cache_write_cost=_mtok_cost(input_tokens, pricing["base_input"]),
        output_unit_price=pricing["output"],
        cache_hit_unit_price=pricing["base_input"],
        cache_write_unit_price=pricing["base_input"],
    )


def calculate_subscription(pricing: dict[str, Any]) -> dict[str, Any]:
    amount = pricing["subscription"]
    return {
        "input_tokens": 0,
        "output_tokens": 0,
        "cache_hits": 0,
        "cache_writes": 0,
        "output_cost": 0.0,
        "cache_hit_cost": 0.0,
        "cache_write_cost": 0.0,
        "total_cost": round(amount, 4),
        "output_unit_price": 0.0,
        "cache_hit_unit_price": 0.0,
        "cache_write_unit_price": 0.0,
        "subscription": amount,
        "unit": pricing.get("unit", "per user/month"),
    }


def calculate_cost(
    pricing: dict[str, Any],
    total_tokens: int,
    input_output_ratio: float,
    cache_hit_rate: float,
    *,
    cache_duration: str = "1h",
    prompt_length: str = "small",
) -> dict[str, Any]:
    """Route to the correct pricing model based on available fields."""
    if "subscription" in pricing:
        return calculate_subscription(pricing)

    if "cache_hit" in pricing and "cache_write_5m" in pricing:
        return calculate_claude(
            total_tokens, input_output_ratio, cache_hit_rate, pricing, cache_duration
        )

    if "input_small" in pricing:
        return calculate_gemini(
            total_tokens, input_output_ratio, cache_hit_rate, pricing, prompt_length
        )

    if "cached_input" in pricing and "base_input" in pricing and "output" in pricing:
        return calculate_openai_style(
            total_tokens, input_output_ratio, cache_hit_rate, pricing
        )

    if "base_input" in pricing and "output" in pricing:
        return calculate_simple(total_tokens, input_output_ratio, pricing)

    raise ValueError("Unsupported pricing schema")


def supports_cache_controls(pricing: dict[str, Any]) -> bool:
    if "subscription" in pricing:
        return False
    return bool(
        pricing.get("cache_hit")
        or pricing.get("cached_input")
        or pricing.get("cache_price_small")
        or pricing.get("cache_small")
        or pricing.get("input_small")
    )


def pricing_kind(pricing: dict[str, Any]) -> str:
    if "subscription" in pricing:
        return "subscription"
    if "cache_hit" in pricing:
        return "claude"
    if "input_small" in pricing:
        return "gemini"
    if "cached_input" in pricing:
        return "openai"
    return "simple"
