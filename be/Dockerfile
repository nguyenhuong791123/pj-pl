# ---- Stage 1: Rust ビルド ----
FROM rust:1.82-slim AS rust-builder
WORKDIR /build

RUN apt-get update && apt-get install -y \
    gcc \
    python3.11 python3.11-dev python3-pip \
    pkg-config libssl-dev \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install "maturin>=1.5,<2" --break-system-packages

COPY rust/ rust/
COPY pyproject.toml .

# maturin でビルド (.whl を生成)
RUN maturin build --release --strip -i python3.11 --out /build/dist

# ---- Stage 2: Python アプリ ----
FROM python:3.11-slim AS app
WORKDIR /app

RUN apt-get update && apt-get install -y libpq-dev gcc curl && rm -rf /var/lib/apt/lists/*

# 依存ライブラリをインストール
RUN pip install --no-cache-dir \
    "fastapi>=0.111" \
    "uvicorn[standard]>=0.29" \
    "sqlalchemy[asyncio]>=2.0" \
    "asyncpg>=0.29" \
    "alembic>=1.13" \
    "pydantic>=2.7" \
    "pydantic[email]>=2.7" \
    "pydantic-settings>=2.3" \
    "python-jose[cryptography]>=3.3" \
    "passlib[bcrypt]>=1.7" \
    "python-multipart>=0.0.9" \
    "httpx>=0.27" \
    "aiosmtplib>=3.0" \
    "boto3>=1.34" \
    "minio>=7.2" \
    "python-dateutil>=2.9" \
    "pytz>=2024.1" \
    "aiofiles>=23.2" \
    "email-validator>=2.0"

# Rust 拡張をインストール (失敗してもビルドは継続)
COPY --from=rust-builder /build/dist/*.whl /tmp/
RUN pip install --no-cache-dir /tmp/*.whl || echo "Rust wheel install skipped (フォールバックモードで動作します)"

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
