# =============================================================================
# Multi-stage Dockerfile
#   - base:        共通レイヤー (Python + system deps + sandbox venv + app deps)
#   - production:  本番環境 (Streamlit アプリのみ)
#   - dev:         開発環境 (dev deps + tests + linter)
# =============================================================================

# ---------------------------------------------------------------------------
# Stage 1: base — 共通の依存関係
# ---------------------------------------------------------------------------
FROM python:3.13-slim AS base

WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Create data science venv for sandbox execution (ensure pip is available)
RUN python -m venv --upgrade-deps /opt/sandbox-venv && \
    /opt/sandbox-venv/bin/pip install --no-cache-dir \
    pandas numpy scikit-learn matplotlib seaborn shap pillow tabulate

# Install uv for dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files first (layer cache)
COPY pyproject.toml uv.lock ./

# Common environment
ENV SANDBOX_BACKEND=local
ENV SANDBOX_PYTHON=/opt/sandbox-venv/bin/python
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_PORT=8501

# ---------------------------------------------------------------------------
# Stage 2: production — 本番環境
# ---------------------------------------------------------------------------
FROM base AS production

# Install production dependencies only
RUN uv sync --frozen --no-dev

# Copy application source
COPY src/ ./src/
COPY app.py ./
COPY data/ ./data/

EXPOSE 8501

CMD ["uv", "run", "streamlit", "run", "app.py", "--server.address=0.0.0.0"]

# ---------------------------------------------------------------------------
# Stage 3: dev — 開発環境 (テスト・リンター含む)
# ---------------------------------------------------------------------------
FROM base AS dev

# Install all dependencies including dev extras
RUN uv sync --frozen --extra dev

# Copy full project (including tests)
COPY . .

EXPOSE 8501

# Default: run the app (override with docker compose to run tests)
CMD ["uv", "run", "streamlit", "run", "app.py", "--server.address=0.0.0.0"]
