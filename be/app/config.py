import secrets
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


def _require_secret_key(v: str) -> str:
    """SECRET_KEY が未設定またはデフォルト値のままなら起動を止める"""
    if not v or v.startswith("CHANGE_ME"):
        raise ValueError(
            "SECRET_KEY が設定されていません。"
            "be/.env ファイルに安全なランダム文字列を設定してください。"
            f"例: SECRET_KEY={secrets.token_hex(32)}"
        )
    if len(v) < 32:
        raise ValueError("SECRET_KEY は 32 文字以上で設定してください")
    return v


class Settings(BaseSettings):
    # DB
    db_host: str = "db"
    db_port: int = 5432
    db_name: str = "resource_mgmt"
    db_user: str = "postgres"
    # 秘密情報: 既定値なしの必須 (.env / 環境変数で設定する)
    db_password: str

    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8

    # Google OAuth
    google_client_id: str = ""
    google_client_secret: str = ""

    # MinIO (省略可: 空文字列の場合はファイルアップロード機能を無効化)
    minio_endpoint: str = ""
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "resource-mgmt"
    minio_secure: bool = False

    # Mail
    smtp_host: str = "mailpit"
    smtp_port: int = 1025
    smtp_from: str = "noreply@resource-mgmt.local"

    # App
    app_name: str = "リソース管理システム"
    frontend_url: str = "http://localhost:3000"
    # セキュリティ: 本番では必ず false にすること
    debug: bool = False

    def model_post_init(self, __context) -> None:  # noqa: ANN001
        if not self.db_password:
            raise ValueError("DB_PASSWORD を .env に設定してください")
        # デバッグモードでない場合はキーを強制チェック
        if not self.debug:
            _require_secret_key(self.secret_key)

    @property
    def database_url(self) -> str:
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def database_url_sync(self) -> str:
        return f"postgresql+psycopg2://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    @property
    def minio_enabled(self) -> bool:
        return bool(self.minio_endpoint)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
