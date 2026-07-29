# Governance Sample Agent

A Python sample project that implements the [Monitor Your First Agent](https://www.antsplatform.ai/docs/guides/first-agent) tutorial and instruments it for [AI Governance](https://www.antsplatform.ai/docs/aigovernance) on ANTS Platform.

The **currency assistant** agent plans a conversion, fetches a live exchange rate, runs a deterministic tool, and emits a full trace tree to ANTS Platform. Governance metadata (agent ID, environment, data classification) is attached to every trace so compliance reports, drift detection, PII scanning, and guardrails can act on the signal in the [AI Governance dashboard](https://app.antsplatform.ai).

## What gets reported to AI Governance

| Signal | How this project emits it |
|--------|---------------------------|
| **Agent inventory & traces** | Root `agent` span with `agent_name`, user/session IDs, and tags |
| **Compliance metadata** | `agent_id`, `environment`, `data_classification` on each trace |
| **Cost & token usage** | `generation` span with `model` and `usage_details` |
| **Downstream dependencies** | `span` for the Frankfurter FX HTTP call |
| **Tool execution** | `tool` span for currency conversion |
| **Guardrails** | Optional `AntsGuardrailsClient.check()` on agent output |
| **Drift & policies** | Configured in the dashboard; fed by traces from this agent |

## Prerequisites

- Python 3.8+
- ANTS Platform account — sign up at [antsplatform.ai](https://antsplatform.ai)
- API keys (`pk-ap-...` / `sk-ap-...`) from [app.antsplatform.ai](https://app.antsplatform.ai)

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-org>/governance-sample.git
cd governance-sample
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements-dev.txt
python -m pip install -e .
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set your ANTS Platform keys:

```env
ANTS_PLATFORM_PUBLIC_KEY=pk-ap-...
ANTS_PLATFORM_SECRET_KEY=sk-ap-...
ANTS_PLATFORM_BASE_URL=https://api.antsplatform.ai

AGENT_ID=currency-agent-001
AGENT_ENVIRONMENT=development
DATA_CLASSIFICATION=internal
```

## How to start

Run the agent with default parameters (100 USD → EUR):

```bash
python -m governance_agent.main
```

Custom conversion:

```bash
python -m governance_agent.main "How much is 250 GBP in USD?" --amount 250 --base GBP --quote USD
```

Or use the installed console script:

```bash
governance-agent --amount 100 --base USD --quote EUR
```

After the run completes, open [app.antsplatform.ai](https://app.antsplatform.ai) → **Traces** and filter by agent `currency-agent`. From there you can review cost, latency, governance metadata, and configure policies, drift baselines, and guardrails in **AI Governance**.

## Project structure

```
governance-sample/
├── src/governance_agent/
│   ├── config.py              # Env config + governance metadata
│   ├── instrumentation.py     # ANTS Platform client bootstrap
│   ├── main.py                # CLI entry point
│   └── agents/
│       └── currency_agent.py  # Instrumented currency assistant
├── tests/                     # Unit tests (mocked SDK & HTTP)
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
└── .env.example
```

## Running tests

Tests mock the ANTS Platform SDK and HTTP client — no API keys required.

```bash
python -m pytest tests/ -v
```

With coverage:

```bash
python -m pytest tests/ --cov=governance_agent --cov-report=term-missing
```

## AI Governance next steps

Once traces are flowing:

1. **Policies** — Define and assign policies in the [AI Governance dashboard](https://app.antsplatform.ai).
2. **Drift detection** — Set baselines and alerting thresholds per agent.
3. **Guardrails** — Configure PII redaction, toxicity, and topical rules; runtime enforcement uses `apply_guardrails()` in this project.
4. **Compliance reports** — Export EU AI Act, NIST AI RMF, ISO/IEC 42001, and other evidence packages from the dashboard.

See the full [AI Governance documentation](https://www.antsplatform.ai/docs/aigovernance) for details.

## References

- [Monitor Your First Agent](https://www.antsplatform.ai/docs/guides/first-agent)
- [AI Governance](https://www.antsplatform.ai/docs/aigovernance)
- [ANTS Platform Docs](https://www.antsplatform.ai/docs)

## License

MIT
