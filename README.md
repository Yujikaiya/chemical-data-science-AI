# Data Analysis Agent

> **Note:** This application was developed with AI assistance (Claude) and has not been fully validated. Use at your own risk and verify results independently before making decisions based on the analysis output.

This project is based on the source code from [GenerativeAgents/agent-book](https://github.com/GenerativeAgents/agent-book) (Chapter 5: "Data Analyst Agent"), extended with a Streamlit Web UI, human-in-the-loop controls, report appendix generation, ZIP download, and a comprehensive test suite.

## Overview

An AI-powered data analysis agent that:

1. **Plans** — Generates a multi-hypothesis analysis plan from a user request and CSV data
2. **Executes** — Generates Python code for each task, runs it in a sandboxed environment, and iteratively reviews/corrects results
3. **Reports** — Produces a Markdown report with visualizations and an appendix of all analysis code

---

## Prerequisites

- **Docker** and **Docker Compose** (recommended)
- **OpenAI API Key** (required)
- **E2B API Key** (optional — for cloud sandbox execution)

---

## Environment Variables

Create a `.env` file in the project root:

```
OPENAI_API_KEY=sk-proj-xxxxx
E2B_API_KEY=e2b_xxxxx
```

| Variable         | Required | Description                                                                                                                                              |
| ---------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `OPENAI_API_KEY` | Yes      | OpenAI API key ([get one here](https://platform.openai.com/api-keys))                                                                                    |
| `E2B_API_KEY`    | No       | E2B sandbox API key ([get one here](https://e2b.dev/sign-in)). If not set, the E2B option is hidden from the UI and only the local sandbox is available. |

---

## Sandbox Environments

The agent executes generated Python code in an isolated sandbox. Two backends are available:

| Backend                | Description                                                                                                                        | When to use                                                                                                  |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **Local (subprocess)** | Runs code in a local subprocess within a temporary directory. State is accumulated across executions to mimic a persistent kernel. | Default. No extra setup needed.                                                                              |
| **E2B (Cloud)**        | Runs code in [E2B](https://e2b.dev/), a cloud-based sandbox for AI applications.                                                   | When you need full isolation or don't want to install data science packages locally. Requires `E2B_API_KEY`. |

The sandbox backend can be selected from the sidebar in the Web UI.

---

## Quick Start with Docker

### Production

```bash
# Build and start the app
docker compose up app --build -d

# Open in browser
# http://localhost:8501

# View logs
docker compose logs app -f

# Stop
docker compose down
```

### Development

```bash
# Build and start the dev server (source code is bind-mounted)
docker compose --profile dev up dev --build -d

# Open in browser
# http://localhost:8502

# View logs
docker compose --profile dev logs dev -f

# Stop
docker compose --profile dev down
```

The dev service mounts the project directory (`.:/app`), so source code changes are reflected immediately.

### Running Tests

```bash
# Unit + Integration tests (no API calls, fast)
docker compose --profile test run --rm --build test

# Eval tests (real OpenAI API calls, slow, costs tokens)
docker compose --profile test run --rm --build test-eval

# Lint
docker compose --profile test run --rm --build lint
```

---

## Local Development (without Docker)

### Setup

```bash
# Install dependencies
uv sync --extra dev

# Activate virtual environment
source .venv/bin/activate
```

### Run the App

```bash
uv run streamlit run app.py
# http://localhost:8501
```

### Run Tests

```bash
# Unit + Integration tests (default, eval tests excluded)
pytest -v

# Eval tests only (requires OPENAI_API_KEY)
pytest -m eval -v -s

# All tests
pytest -m "" -v
```

---

## Docker Multi-Stage Build

The `Dockerfile` uses a three-stage build:

| Stage        | Target                | Contents                                                          |
| ------------ | --------------------- | ----------------------------------------------------------------- |
| `base`       | —                     | Python 3.13, system deps, sandbox venv, uv, dependency files      |
| `production` | `--target production` | Production deps only + `src/`, `app.py`, `data/`                  |
| `dev`        | `--target dev`        | All deps (including pytest, ruff, mypy) + full project with tests |

### docker-compose Services

| Service     | Command                                            | Description                       |
| ----------- | -------------------------------------------------- | --------------------------------- |
| `app`       | `docker compose up app`                            | Production app on port 8501       |
| `dev`       | `docker compose --profile dev up dev`              | Dev app on port 8502 (bind-mount) |
| `test`      | `docker compose --profile test run --rm test`      | Unit + Integration tests          |
| `test-eval` | `docker compose --profile test run --rm test-eval` | Eval tests (LLM API)              |
| `lint`      | `docker compose --profile test run --rm lint`      | Ruff linter                       |

---

## Project Structure

```
.
├── app.py                           # Streamlit web application entry point
├── Dockerfile                       # Multi-stage build (base / production / dev)
├── docker-compose.yml               # Service definitions
├── pyproject.toml                   # Dependencies and tool configuration
├── uv.lock                         # Locked dependency versions
├── data/                            # Sample CSV datasets
│   ├── sample.csv
│   └── assym_screening.csv
├── src/
│   ├── models/                      # Pydantic data models
│   │   ├── data_thread.py           #   Code execution thread
│   │   ├── plan.py                  #   Analysis plan (tasks + hypotheses)
│   │   ├── program.py               #   Generated code
│   │   └── review.py                #   Execution review
│   ├── modules/                     # Core business logic
│   │   ├── describe_dataframe.py    #   CSV data profiling
│   │   ├── generate_plan.py         #   LLM-based plan generation
│   │   ├── generate_code.py         #   LLM-based code generation
│   │   ├── execute_code.py          #   Sandbox code execution
│   │   ├── generate_review.py       #   LLM-based result review
│   │   ├── generate_report.py       #   LLM-based report generation
│   │   └── set_dataframe.py         #   Upload data to sandbox
│   ├── sandbox/                     # Code execution backends
│   │   ├── interface.py             #   SandboxInterface protocol
│   │   ├── local_sandbox.py         #   Local subprocess sandbox
│   │   └── e2b_sandbox.py           #   E2B cloud sandbox
│   ├── prompts/                     # Jinja2 prompt templates
│   ├── llms/                        # LLM API client and models
│   ├── graph/                       # LangGraph workflow definitions
│   └── web/                         # Streamlit UI components
│       ├── app_state.py             #   Session state management
│       ├── pipeline.py              #   Pipeline orchestrator
│       └── components/
│           ├── sidebar.py           #   Sidebar (upload, config, HITL)
│           ├── plan_viewer.py       #   Plan review UI
│           ├── task_progress.py     #   Task execution display
│           └── report_viewer.py     #   Report viewer + ZIP download
└── tests/
    ├── conftest.py                  # Shared fixtures
    ├── unit/                        # Unit tests (47 tests)
    ├── integration/                 # Integration tests (24 tests)
    └── eval/                        # LLM eval tests (14 tests)
```

---

## Sample Data

The sample CSV datasets included in `samples/` are sourced from [doyle-lab-ucla/ochem-data](https://github.com/doyle-lab-ucla/ochem-data).

---

## Costs

This application uses paid services:

- **OpenAI API** — Text generation (plan, code, review, report). Costs depend on the model selected.
- **E2B** (optional) — Cloud sandbox for code execution.

Monitor the running cost in the sidebar's "Total Cost" metric during analysis.
