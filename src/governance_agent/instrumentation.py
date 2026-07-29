"""Initialize ANTS Platform tracing at process startup."""

from __future__ import annotations

from typing import TYPE_CHECKING

from governance_agent.config import AntsConfig

if TYPE_CHECKING:
    from ants_platform import AntsPlatform


_initialized = False


def init_ants_platform(config: AntsConfig | None = None) -> AntsPlatform | None:
    """
    Configure the global ANTS Platform client once at startup.

    Traces emitted here feed the AI Governance dashboard (policy violations,
    compliance scores, drift detection, PII scanning, and audit evidence).
    """
    global _initialized

    if _initialized:
        from ants_platform import get_client

        return get_client()

    if config is None:
        config = AntsConfig.from_env()

    if not config.is_configured:
        return None

    from ants_platform import AntsPlatform

    client = AntsPlatform(
        public_key=config.public_key,
        secret_key=config.secret_key,
        host=config.host,
    )
    _initialized = True
    return client
