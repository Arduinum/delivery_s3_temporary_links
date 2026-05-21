FROM python:3.13-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

COPY . /app

RUN pip install --no-cache-dir uv

RUN uv sync --no-dev --frozen

ENV AWS_CA_BUNDLE=/etc/ssl/certs/GlobalSign_Root_CA_-_R6.pem

CMD ["sh", "-c", "uv run alembic upgrade head && uv run delivery-s3-temporary-links"]
