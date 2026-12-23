import uuid
import json
from datetime import datetime, timezone
from typing import Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.audit import AuditLog


async def record_audit(
    db: AsyncSession,
    user_id: Optional[str],
    user_name: Optional[str],
    action: str,
    target_table: str,
    target_id: Optional[str] = None,
    before: Optional[Any] = None,
    after: Optional[Any] = None,
    ip_address: Optional[str] = None,
    user_agent: Optional[str] = None,
) -> None:
    """監査ログを記録する (追記専用・編集・削除不可)"""
    log = AuditLog(
        id=str(uuid.uuid4()),
        user_id=user_id,
        user_name=user_name,
        action=action,
        target_table=target_table,
        target_id=target_id,
        before_json=json.dumps(before, ensure_ascii=False, default=str) if before is not None else None,
        after_json=json.dumps(after, ensure_ascii=False, default=str) if after is not None else None,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    db.add(log)
    # コミットは呼び出し元に委ねる