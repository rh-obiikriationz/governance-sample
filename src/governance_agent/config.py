"""Configuration and environment loading for the governance agent."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AntsConfig:
    """ANTS Platform connection and AI Governance metadata."""

    public_key: str
    secret_key: str
    host: str
    agent_id: str
    environment: str
    data_classification: str

    @classmethod
    def from_env(cls) -> AntsConfig:
        public_key = os.getenv("ANTS_PLATFORM_PUBLIC_KEY", "")
        secret_key = os.getenv("ANTS_PLATFORM_SECRET_KEY", "")
        host = os.getenv("ANTS_PLATFORM_BASE_URL", "https://api.antsplatform.ai")

        return cls(
            public_key=public_key,
            secret_key=secret_key,
            host=host,
            agent_id=os.getenv("AGENT_ID", "currency-agent-001"),
            environment=os.getenv("AGENT_ENVIRONMENT", "development"),
            data_classification=os.getenv("DATA_CLASSIFICATION", "internal"),
        )

    @property
    def is_configured(self) -> bool:
        return bool(self.public_key and self.secret_key)

    def governance_metadata(self) -> dict[str, str]:
        """Metadata attached to traces for AI Governance compliance reports."""
        return {
            "agent_id": self.agent_id,
            "environment": self.environment,
            "data_classification": self.data_classification,
        }
