# ---- Stage 1: Rust ビルド ----
FROM rust:1.78-slim AS rust-builder
WORKDIR /build

RUN apt-get update && apt-get install -y python3-dev python3-pip pkg-config libssl-dev && rm -rf /var/lib/apt/lists/*
RUN pip3 install maturin --break-system-packages

COPY rust/ rust/
COPY pyproject.toml .

# maturin でビルド (.so を生成)
RUN cd rust && maturin build --release --strip -i python3 -m Cargo.toml --out /build/dist

# ---- Stage 2: Python アプリ ----
FROM python:3.11-slim AS app
WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
# maturin を除いた依存をインストール
RUN pip install --no-cache-dir fastapi uvicorn[standard] sqlalchemy[asyncio] asyncpg alembic \
    pydantic pydantic-settings python-jose[cryptography] passlib[bcrypt] python-multipart \
    httpx aiosmtplib boto3 minio python-dateutil pytz aiofiles

# Rust 拡張をインストール
COPY --from=rust-builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl || echo "Rust wheel install skipped"

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]