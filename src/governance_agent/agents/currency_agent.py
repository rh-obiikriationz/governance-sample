"""Currency conversion agent with full ANTS Platform instrumentation."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx

from governance_agent.config import AntsConfig

if TYPE_CHECKING:
    from ants_platform import AntsGuardrailsClient


AGENT_NAME = "currency-agent"
DEFAULT_MODEL = "gpt-4o-mini"
FRANKFURTER_URL = "https://api.frankfurter.app/latest"


def _governance_trace_tags(config: AntsConfig) -> list[str]:
    return [
        "currency",
        "governance-sample",
        config.environment,
    ]


def run_currency_agent(
    question: str,
    amount: float,
    base: str,
    quote: str,
    *,
    user_id: str = "demo-user",
    session_id: str = "demo-session",
    config: AntsConfig | None = None,
    http_client: httpx.Client | None = None,
) -> str:
    """
    Run the currency assistant with nested observations for AI Governance.

    Emits a trace tree:
      agent (root) -> generation (LLM plan) -> span (FX API) -> tool (convert)

    Governance metadata (agent_id, environment, data_classification) is attached
    to the root trace for compliance BOM reports and drift baselines.
    """
    from ants_platform import get_client

    if config is None:
        config = AntsConfig.from_env()

    client = get_client()
    owns_client = http_client is None
    http = http_client or httpx.Client(timeout=10.0)

    try:
        with client.start_as_current_observation(
            name=AGENT_NAME,
            as_type="agent",
            agent_name=AGENT_NAME,
        ):
            client.update_current_trace(
                name=AGENT_NAME,
                input=question,
                user_id=user_id,
                session_id=session_id,
                tags=_governance_trace_tags(config),
                metadata={
                    **config.governance_metadata(),
                    "agent_type": "currency_assistant",
                },
            )

            prompt = f"Plan how to answer: {question}"
            with client.start_as_current_observation(
                name="plan",
                as_type="generation",
                model=DEFAULT_MODEL,
                input=prompt,
                model_parameters={"temperature": 0.2},
            ) as gen:
                plan = f"Convert {amount} {base} to {quote} using the live rate."
                gen.update(
                    output=plan,
                    usage_details={"input": 48, "output": 12, "total": 60},
                )

            with client.start_as_current_observation(
                name="fetch-rate",
                as_type="span",
                input={"base": base, "quote": quote},
            ) as span:
                response = http.get(
                    FRANKFURTER_URL,
                    params={"from": base, "to": quote},
                )
                response.raise_for_status()
                payload = response.json()
                rate = payload["rates"][quote]
                span.update(output={"rate": rate})

            with client.start_as_current_observation(
                name="currency-convert",
                as_type="tool",
                input={"amount": amount, "rate": rate},
            ) as tool:
                converted = round(amount * rate, 2)
                tool.update(output={quote: converted})

            answer = f"{amount} {base} = {converted} {quote} (rate {rate})"
            client.update_current_trace(
                output={"answer": answer},
                metadata={"success": True},
            )
            return answer
    finally:
        if owns_client:
            http.close()


def apply_guardrails(
    output: str,
    *,
    config: AntsConfig | None = None,
    guardrails_client: AntsGuardrailsClient | None = None,
) -> str:
    """
    Check agent output against dashboard-configured guardrail policies.

    Guardrail rules (PII redaction, toxicity, topical restrictions) are defined
    in the AI Governance dashboard; this client enforces them at runtime.
    """
    if config is None:
        config = AntsConfig.from_env()

    if guardrails_client is None:
        if not config.is_configured:
            return output

        from ants_platform import AntsGuardrailsClient

        guardrails_client = AntsGuardrailsClient(
            public_key=config.public_key,
            secret_key=config.secret_key,
            host=config.host,
        )

    result = guardrails_client.check(output)
    if result.blocked:
        return result.safe_output
    return output


def fetch_exchange_rate(
    base: str,
    quote: str,
    *,
    http_client: httpx.Client | None = None,
) -> float:
    """Fetch live exchange rate (used directly in unit tests)."""
    owns_client = http_client is None
    http = http_client or httpx.Client(timeout=10.0)
    try:
        response = http.get(
            FRANKFURTER_URL,
            params={"from": base, "to": quote},
        )
        response.raise_for_status()
        return response.json()["rates"][quote]
    finally:
        if owns_client:
            http.close()


def convert_amount(amount: float, rate: float) -> float:
    """Deterministic currency conversion."""
    return round(amount * rate, 2)
