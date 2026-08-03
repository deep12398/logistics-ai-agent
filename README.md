# Logistics AI Agent

[![CI](https://github.com/leo-wang-dev/logistics-ai-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/leo-wang-dev/logistics-ai-agent/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![Google ADK](https://img.shields.io/badge/Google-ADK-orange.svg)](https://google.github.io/adk-docs/)

A two-stage AI agent prototype that maps natural-language logistics requests to
structured API specifications, builds valid request payloads, and executes them
against a local mock adapter.

> Project status: independently built runnable prototype. It has not been
> deployed and has no production users or measured performance claims. Logistics
> responses in this repository are generated from local mock data.

## What This Project Demonstrates

- Two-stage agent orchestration with separate selection and execution concerns
- Progressive disclosure across 26 structured logistics API specifications
- Runtime injection of only the selected API's detailed schema and examples
- One generic adapter instead of one hard-coded tool per API operation
- HTML documentation extraction into reusable JSON specifications
- CLI and Flask HTTP entry points backed by the same coordinator
- Deterministic mock tools and automated tests that require no logistics account

## Architecture

```text
Natural-language request
        |
        v
Stage 1: API Selector Agent
  - reads the compact API catalog
  - chooses the matching operation
  - loads its structured JSON specification
        |
        v
Stage 2: Request Builder Agent
  - receives only the selected specification
  - extracts required values from the request
  - constructs a schema-aligned payload
        |
        v
Generic call_api adapter
  - validates that the specification exists
  - routes the payload to local mock behavior
        |
        v
Structured logistics response
```

The first stage works from concise metadata. The second stage receives the full
schema only after an API has been selected. This keeps the selection context
focused without claiming an unmeasured token or accuracy improvement.

## Engineering Decisions

### Separate selection from execution

The selector answers one question: which operation matches the user's intent?
The request builder then focuses on parameter extraction and payload construction.
The coordinator owns the handoff between those stages.

### Treat documentation as structured input

The repository includes 26 normalized API specifications generated from source
HTML. Adding an operation means adding its JSON specification and catalog entry;
the generic selection and mock execution flow does not need another dedicated
tool function.

### Keep the public prototype mock-backed

The original prototype was not connected to a production logistics account.
`call_api` therefore executes only against local deterministic mock behavior.
There is no hidden real-provider mode or placeholder production credential path.

### Make the catalog the source of truth

API-name extraction reads from the catalog instead of a second hard-coded list.
This prevents the coordinator and the available specifications from drifting
apart.

## Technology

- Python 3.11
- Google Agent Development Kit (ADK) and Gemini
- Flask and Flask-CORS
- Structured JSON API specifications
- Beautiful Soup documentation extraction
- Pytest and GitHub Actions

## Repository Layout

```text
src/agent/
  api_selector_agent.py      Stage-one selection agent
  request_builder_agent.py   Stage-two payload construction agent
  coordinator_agent.py       Session and stage orchestration
src/tools/
  api_tools.py               Catalog, specification loading, and mock adapter
  tracking_tools.py          Deterministic tracking scenarios
  order_tools.py             Deterministic order scenarios
  query_tools.py             Channel and pricing scenarios
src/mock/                    Local logistics response model
docs/api_specs/              26 structured API specifications and catalog
scripts/fetch_api_docs.py    HTML-to-JSON documentation extraction
api_server.py                Flask HTTP interface
main.py                      Interactive CLI
tests/                       Mock tools and catalog behavior
```

## Run Locally

### Prerequisites

- Python 3.11+
- A Google AI Studio API key for agent-driven queries

Install the project:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
```

Set the model credential in `.env`:

```dotenv
GOOGLE_API_KEY=your_gemini_api_key
```

The deterministic test suite does not require an API key:

```bash
pytest -q
```

Start the HTTP interface:

```bash
python api_server.py
```

Inspect the API catalog:

```bash
curl http://localhost:8000/apis
```

Run an agent query after configuring `GOOGLE_API_KEY`:

```bash
curl -X POST http://localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"query":"Track order TEST001"}'
```

Or start the interactive CLI:

```bash
logistics-ai-agent
```

## HTTP Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Service and endpoint metadata |
| `GET` | `/health` | Process health and model-key status |
| `GET` | `/apis` | Structured catalog of available operations |
| `POST` | `/query` | Run the two-stage agent workflow |

## Tests

The test suite covers deterministic tracking, order, channel, pricing, catalog,
specification loading, mock dispatch, and catalog-backed name extraction.
External Gemini calls are intentionally excluded from CI.

```bash
pytest -q
```

## Current Limitations

- This is a prototype, not a deployed product.
- There are no production users, latency measurements, token-savings metrics, or
  accuracy benchmarks.
- Logistics execution is mock-only; Gemini is used for agent decisions, not for
  accessing a live logistics account.
- The coordinator currently uses text extraction as a fallback for identifying
  the selected API. A production version should use a strict structured result.
- Session state is in memory and intended for local, single-process evaluation.

## Responsible Use

Do not connect the prototype to a real logistics provider without implementing
credential management, request authorization, audit logs, idempotency, rate
limits, provider-specific error handling, and integration tests.
