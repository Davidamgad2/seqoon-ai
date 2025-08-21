# ---- Build stage ----
FROM python:3.12-slim AS builder

WORKDIR /app

RUN pip install --upgrade pip && pip install uv

COPY pyproject.toml uv.lock alembic.ini ./

RUN uv venv .venv && \
    uv sync

COPY src/ ./src
COPY main.py ./
COPY entrypoint.sh ./
COPY migrations/ ./migrations/

FROM python:3.12-slim

WORKDIR /app

RUN pip install --upgrade pip && pip install uv

COPY --from=builder /app/.venv .venv

COPY --from=builder /app/src ./src
COPY --from=builder /app/main.py ./
COPY --from=builder /app/entrypoint.sh ./
COPY --from=builder /app/alembic.ini ./
COPY --from=builder /app/migrations/ ./migrations/

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

RUN chmod +x entrypoint.sh

ENTRYPOINT ["./entrypoint.sh"]