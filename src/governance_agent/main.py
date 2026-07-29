"""CLI entry point for the governance-aware currency agent."""

from __future__ import annotations

import argparse
import sys

from governance_agent.agents.currency_agent import (
    AGENT_NAME,
    apply_guardrails,
    run_currency_agent,
)
from governance_agent.config import AntsConfig
from governance_agent.instrumentation import init_ants_platform


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Run the currency agent with ANTS Platform AI Governance instrumentation. "
            "Traces appear at https://app.antsplatform.ai"
        ),
    )
    parser.add_argument(
        "question",
        nargs="?",
        default="How much is 100 USD in EUR?",
        help="Natural-language question for the agent",
    )
    parser.add_argument("--amount", type=float, default=100.0, help="Amount to convert")
    parser.add_argument("--base", default="USD", help="Base currency code")
    parser.add_argument("--quote", default="EUR", help="Quote currency code")
    parser.add_argument("--user-id", default="demo-user", help="User ID for trace context")
    parser.add_argument(
        "--session-id",
        default="demo-session",
        help="Session ID for trace context",
    )
    parser.add_argument(
        "--skip-guardrails",
        action="store_true",
        help="Skip guardrail check on the agent output",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    config = AntsConfig.from_env()

    if not config.is_configured:
        print(
            "Warning: ANTS_PLATFORM_PUBLIC_KEY / ANTS_PLATFORM_SECRET_KEY not set. "
            "Copy .env.example to .env and add your keys from https://app.antsplatform.ai",
            file=sys.stderr,
        )

    client = init_ants_platform(config)
    if client:
        print(f"ANTS Platform initialized — agent '{AGENT_NAME}' will report to AI Governance.")

    answer = run_currency_agent(
        question=args.question,
        amount=args.amount,
        base=args.base,
        quote=args.quote,
        user_id=args.user_id,
        session_id=args.session_id,
        config=config,
    )

    if not args.skip_guardrails:
        answer = apply_guardrails(answer, config=config)

    print(f"Agent response: {answer}")

    if client:
        client.flush()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
