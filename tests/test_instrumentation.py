"""Tests for instrumentation bootstrap."""

from unittest.mock import MagicMock, patch

from governance_agent.config import AntsConfig
from governance_agent.instrumentation import init_ants_platform


def test_init_returns_none_without_keys():
    config = AntsConfig("", "", "https://api.antsplatform.ai", "a", "dev", "internal")
    # Reset module state for isolated test
    import governance_agent.instrumentation as mod

    mod._initialized = False
    assert init_ants_platform(config) is None


@patch("ants_platform.AntsPlatform")
def test_init_creates_client_when_configured(mock_ants_class, ants_config: AntsConfig):
    import governance_agent.instrumentation as mod

    mod._initialized = False
    mock_instance = MagicMock()
    mock_ants_class.return_value = mock_instance

    client = init_ants_platform(ants_config)

    mock_ants_class.assert_called_once_with(
        public_key="pk-ap-test",
        secret_key="sk-ap-test",
        host="https://api.antsplatform.ai",
    )
    assert client is mock_instance
