FROM python:3.13-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY . /app

RUN pip install --no-cache-dir uv

RUN uv sync --no-dev --frozen

RUN uv run pip install --upgrade certifi

CMD ["sh", "-c", "uv run alembic upgrade head && uv run delivery-s3-temporary-links"]
