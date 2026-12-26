"""Token counting and pre-call cost estimates for OpenAI models.

USD prices go stale. Check https://platform.openai.com/docs/pricing
and update PRICE_PER_MILLION when you add or keep a model.
"""

from __future__ import annotations

from typing import Any

import tiktoken

# USD per 1 million tokens. Check OpenAI's pricing page and update this table:
# https://platform.openai.com/docs/pricing
PRICE_PER_MILLION: dict[str, dict[str, float]] = {
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "gpt-4o": {"input": 2.50, "output": 10.00},
    # Add more models here, for example:
    # "gpt-4.1-mini": {"input": 0.40, "output": 1.60},
}


def count_tokens(text: str, model: str) -> int:
    """Return the number of tokens in text for the given model."""
    if not text or not text.strip():
        raise ValueError("Text is empty. Provide non-empty text to count tokens.")

    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        # Unknown model names are not in tiktoken yet; GPT-4o-style encoding is a safe default.
        encoding = tiktoken.get_encoding("o200k_base")

    return len(encoding.encode(text))


def estimate_cost(
    text: str,
    model: str,
    expected_output_tokens: int,
) -> dict[str, Any]:
    """Estimate USD cost for text. Output cost uses expected_output_tokens, not a real reply."""
    if model not in PRICE_PER_MILLION:
        known = ", ".join(PRICE_PER_MILLION)
        raise ValueError(f"Unknown model {model!r}. Add it to PRICE_PER_MILLION or use: {known}")

    if expected_output_tokens < 0:
        raise ValueError("expected_output_tokens cannot be negative.")

    input_tokens = count_tokens(text, model)
    prices = PRICE_PER_MILLION[model]

    input_cost = (input_tokens / 1_000_000) * prices["input"]
    # This output cost is an estimate: we have not called the model yet.
    estimated_output_cost = (expected_output_tokens / 1_000_000) * prices["output"]
    estimated_cost_usd = round(input_cost + estimated_output_cost, 6)

    return {
        "model": model,
        "input_tokens": input_tokens,
        "expected_output_tokens": expected_output_tokens,
        "input_price_per_million": prices["input"],
        "output_price_per_million": prices["output"],
        "input_cost_usd": round(input_cost, 6),
        "estimated_output_cost_usd": round(estimated_output_cost, 6),
        "estimated_cost_usd": estimated_cost_usd,
    }


def compare_models(text: str, expected_output_tokens: int) -> list[dict[str, Any]]:
    """Return input tokens and estimated USD cost for every model in PRICE_PER_MILLION."""
    return [estimate_cost(text, model_name, expected_output_tokens) for model_name in PRICE_PER_MILLION]


def read_text_file(file_path: str) -> str:
    """Read UTF-8 text from file_path and return it."""
    with open(file_path, encoding="utf-8") as file:
        text = file.read()

    if not text.strip():
        raise ValueError(f"File is empty: {file_path}")

    return text


def priced_models() -> list[dict[str, Any]]:
    """Return model names and prices for the website UI."""
    return [
        {
            "name": name,
            "input": prices["input"],
            "output": prices["output"],
        }
        for name, prices in PRICE_PER_MILLION.items()
    ]
