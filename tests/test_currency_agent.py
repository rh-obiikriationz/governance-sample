"""Tests for currency agent logic and instrumentation."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from governance_agent.agents.currency_agent import (
    apply_guardrails,
    convert_amount,
    fetch_exchange_rate,
    run_currency_agent,
)
from governance_agent.config import AntsConfig


def test_convert_amount():
    assert convert_amount(100, 0.92) == 92.0
    assert convert_amount(50, 1.234) == 61.7


def test_fetch_exchange_rate(mock_http_client):
    rate = fetch_exchange_rate("USD", "EUR", http_client=mock_http_client)
    assert rate == 0.92
    mock_http_client.get.assert_called_once()


def test_run_currency_agent_emits_governance_metadata(
    mock_ants_client,
    mock_http_client,
    ants_config: AntsConfig,
):
    answer = run_currency_agent(
        "How much is 100 USD in EUR?",
        100,
        "USD",
        "EUR",
        config=ants_config,
        http_client=mock_http_client,
    )

    assert answer == "100 USD = 92.0 EUR (rate 0.92)"
    mock_ants_client.update_current_trace.assert_any_call(
        name="currency-agent",
        input="How much is 100 USD in EUR?",
        user_id="demo-user",
        session_id="demo-session",
        tags=["currency", "governance-sample", "test"],
        metadata={
            "agent_id": "currency-agent-test",
            "environment": "test",
            "data_classification": "internal",
            "agent_type": "currency_assistant",
        },
    )


def test_run_currency_agent_creates_nested_observations(
    mock_ants_client,
    mock_http_client,
    ants_config: AntsConfig,
):
    run_currency_agent(
        "Convert 50 GBP to USD",
        50,
        "GBP",
        "USD",
        config=ants_config,
        http_client=mock_http_client,
    )

    types = [c.kwargs["as_type"] for c in mock_ants_client.start_as_current_observation.call_args_list]
    assert types == ["agent", "generation", "span", "tool"]


def test_apply_guardrails_returns_safe_output_when_blocked(ants_config: AntsConfig):
    guardrails = MagicMock()
    result = MagicMock()
    result.blocked = True
    result.safe_output = "[redacted output]"
    guardrails.check.return_value = result

    output = apply_guardrails(
        "unsafe text",
        config=ants_config,
        guardrails_client=guardrails,
    )

    assert output == "[redacted output]"
    guardrails.check.assert_called_once_with("unsafe text")


def test_apply_guardrails_passthrough_when_not_blocked(ants_config: AntsConfig):
    guardrails = MagicMock()
    result = MagicMock()
    result.blocked = False
    guardrails.check.return_value = result

    output = apply_guardrails(
        "100 USD = 92.0 EUR",
        config=ants_config,
        guardrails_client=guardrails,
    )

    assert output == "100 USD = 92.0 EUR"


def test_apply_guardrails_skips_when_not_configured():
    config = AntsConfig("", "", "https://api.antsplatform.ai", "a", "dev", "internal")
    assert apply_guardrails("hello", config=config) == "hello"
