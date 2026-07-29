"""Tests for configuration and governance metadata."""

from governance_agent.config import AntsConfig


def test_governance_metadata(ants_config: AntsConfig):
    metadata = ants_config.governance_metadata()
    assert metadata["agent_id"] == "currency-agent-test"
    assert metadata["environment"] == "test"
    assert metadata["data_classification"] == "internal"


def test_is_configured_requires_both_keys():
    assert AntsConfig("", "sk", "https://api.antsplatform.ai", "a", "dev", "internal").is_configured is False
    assert AntsConfig("pk", "", "https://api.antsplatform.ai", "a", "dev", "internal").is_configured is False
    assert AntsConfig("pk", "sk", "https://api.antsplatform.ai", "a", "dev", "internal").is_configured is True
