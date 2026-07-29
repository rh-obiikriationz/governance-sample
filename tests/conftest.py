"""Shared pytest fixtures."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest

from governance_agent.config import AntsConfig


@pytest.fixture
def ants_config() -> AntsConfig:
    return AntsConfig(
        public_key="pk-ap-test",
        secret_key="sk-ap-test",
        host="https://api.antsplatform.ai",
        agent_id="currency-agent-test",
        environment="test",
        data_classification="internal",
    )


@pytest.fixture
def mock_ants_client(monkeypatch):
    """Replace get_client() with a mock that supports context managers."""
    client = MagicMock()
    observation = MagicMock()
    observation.__enter__ = MagicMock(return_value=observation)
    observation.__exit__ = MagicMock(return_value=False)
    client.start_as_current_observation.return_value = observation

    monkeypatch.setattr("ants_platform.get_client", lambda: client, raising=False)
    return client


@pytest.fixture
def mock_http_client():
    client = MagicMock()
    response = MagicMock()
    response.raise_for_status.return_value = None

    def _json():
        call_kwargs = client.get.call_args
        quote = call_kwargs.kwargs.get("params", {}).get("to", "EUR")
        rates = {"EUR": 0.92, "GBP": 0.79, "USD": 1.27}
        return {"rates": {quote: rates.get(quote, 1.0)}}

    response.json.side_effect = _json
    client.get.return_value = response
    return client
