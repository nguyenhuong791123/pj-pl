# バックエンド (BE) セットアップ・テスト手順

## 概要

Python 3.11 + FastAPI のバックエンド API サーバーです。  
データベースは PostgreSQL を使用しますが、**テスト実行時は SQLite in-memory** で動作するため外部サービスは不要です。

## テストの実行方法

### 1. 依存パッケージのインストール

```bash
cd be
pip install -r requirements-dev.txt
# アプリ本体の依存も必要（pyproject.toml を使う場合）
pip install fastapi "uvicorn[standard]" sqlalchemy[asyncio] aiosqlite \
    pydantic pydantic-settings "python-jose[cryptography]" "passlib[bcrypt]" \
    python-multipart httpx python-dateutil pytz aiofiles
```

または Docker イメージ内で実行する場合：

```bash
docker compose run --rm be pip install -r requirements-dev.txt
docker compose run --rm be python -m pytest -q
```

### 2. テスト実行

```bash
# be/ ディレクトリで実行
python -m pytest -q

# 詳細出力
python -m pytest -v

# 特定ファイルのみ
python -m pytest tests/test_auth.py -v

# 特定クラス・テストのみ
python -m pytest tests/test_auth.py::TestLoginEndpoint::test_login_success -v

# カバレッジ付き（pytest-cov が必要）
python -m pytest --cov=app --cov-report=term-missing
```

### 3. テストの構成

| ファイル | テスト内容 |
|----------|------------|
| `tests/test_auth.py` | ログイン・ログアウト・JWT・認証ミドルウェア |
| `tests/test_users.py` | ユーザー CRUD・権限チェック・入力検証 |
| `tests/test_projects.py` | プロジェクト・顧客 CRUD・state_version 整合性 |
| `tests/test_assignments.py` | アサイン作成・ステータス遷移・工数ログ |
| `tests/test_departments_skills.py` | 部署・スキルマスタ CRUD |
| `tests/test_notifications.py` | 通知一覧・既読管理 |
| `tests/test_audit.py` | 監査ログ閲覧・権限チェック |
| `tests/test_dashboard.py` | ダッシュボード KPI・アラート |
| `tests/test_reports.py` | 粗利レポート・権限チェック |
| `tests/test_health.py` | ヘルスチェックエンドポイント |
| `tests/test_schemas.py` | Pydantic スキーマのバリデーション |
| `tests/test_rate_limit.py` | ログインレート制限・ロックアウト |

### 注意事項

- テストは **外部ネットワーク・外部 DB サーバー不要**（SQLite in-memory を使用）
- Rust 拡張（`resource_core`）がない環境でもフォールバックで動作します
- 環境変数 `DEBUG=true`・`SECRET_KEY`・`DB_PASSWORD` はテスト用の値が `conftest.py` で自動設定されます
