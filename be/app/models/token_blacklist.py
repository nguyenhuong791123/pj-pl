from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base
import datetime


class TokenBlacklist(Base):
    """ログアウト済み JWT のブラックリスト（有効期限切れ後に自動削除対象）"""
    __tablename__ = "token_blacklist"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    # JWT の jti クレームをキーとして使用（UUID 形式: 36文字）
    # 旧トークン互換: jti クレームがない場合はトークン末尾64文字を使用
    jti: Mapped[str] = mapped_column(String(64), nullable=False, unique=True, index=True)
    expires_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        server_default="now()",
        nullable=False,
    )
