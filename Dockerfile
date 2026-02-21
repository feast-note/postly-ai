# ---- Stage 1: uv binary ----
FROM ghcr.io/astral-sh/uv:0.6 AS uv

# ---- Stage 2: Build & Run ----
FROM python:3.12-slim

# Copy uv binary from stage 1
COPY --from=uv /uv /usr/local/bin/uv

WORKDIR /code

# 의존성 파일 먼저 복사 (레이어 캐싱)
COPY pyproject.toml uv.lock* ./

# Install dependencies (frozen if lock exists, otherwise resolve)
RUN uv sync --frozen --no-dev 2>/dev/null || uv sync --no-dev

# 소스 코드 복사
COPY app/ ./app/

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
