# 確認事項と回答 (Deploy Demo)

- **セキュリティチェック**: モバイルアプリ (mb/) のデプロイ形態はどちらですか？
  - 回答: Flutter Web (nginx で配信・docker-compose に含める)
- **セキュリティチェック**: バックエンドに Rust クレート (be/rust/) がありますが、Python から呼び出す方式はどちらですか？
  - 回答: PyO3/maturin で Python 拡張モジュールとしてビルド
- **セキュリティチェック**: JWT の署名方式はどちらを使いますか？
  - 回答: HS256（環境変数 SECRET_KEY のみ）
- **セキュリティチェック**: データベースは何を使いますか？
  - 回答: PostgreSQL
- **セキュリティチェック**: 通知機能 (notifications) の配信手段はどちらですか？
  - 回答: バックエンド内 WebSocket または SSE（外部サービス不要）
- **セキュリティチェック**: フロントエンド (fe/) から API を呼ぶ際のホスト指定方法はどちらですか？
  - 回答: nginx リバースプロキシで /api/ を BE へ転送（同一オリジン）
- **セキュリティチェック**: デモ用シードデータ (be/app/seed/seed.py) はいつ実行しますか？
  - 回答: コンテナ起動時に自動実行（マイグレーション後に seed を実行）
- **セキュリティチェック**: Python パッケージ管理は何を使いますか？
  - 回答: pip + pyproject.toml (pip install .)
- **セキュリティチェック**: Flutter Web (mb/) が呼ぶ API のホスト指定方法はどうしますか？
  - 回答: fe/ と同じ nginx で /api/ を転送（mb/ と fe/ を同一 nginx に統合）
- **セキュリティチェック**: Rust クレート (be/rust/) を PyO3/maturin でビルドする際、Dockerfile 内で maturin develop と maturin build --release のどちらを使いますか？
  - 回答: maturin build --release で .whl を生成して pip install（本番向き）
- **セキュリティチェック**: PostgreSQL のデータボリュームはどう扱いますか？
  - 回答: named volume で永続化（コンテナ再起動後もデータ保持）
- **セキュリティチェック**: WebSocket / SSE 通知エンドポイントは nginx 経由でクライアントに届けますか？
  - 回答: nginx でプロキシ（fe・mb 両方の nginx.conf に SSE/WS 設定を追加）
- **セキュリティチェック**: Python のベースイメージバージョンを何にしますか？
  - 回答: python:3.12-slim（最新安定・maturin 対応済み）

<!-- answers: [{"stage": "security", "question": "モバイルアプリ (mb/) のデプロイ形態はどちらですか？", "answer": "Flutter Web (nginx で配信・docker-compose に含める)"}, {"stage": "security", "question": "バックエンドに Rust クレート (be/rust/) がありますが、Python から呼び出す方式はどちらですか？", "answer": "PyO3/maturin で Python 拡張モジュールとしてビルド"}, {"stage": "security", "question": "JWT の署名方式はどちらを使いますか？", "answer": "HS256（環境変数 SECRET_KEY のみ）"}, {"stage": "security", "question": "データベースは何を使いますか？", "answer": "PostgreSQL"}, {"stage": "security", "question": "通知機能 (notifications) の配信手段はどちらですか？", "answer": "バックエンド内 WebSocket または SSE（外部サービス不要）"}, {"stage": "security", "question": "フロントエンド (fe/) から API を呼ぶ際のホスト指定方法はどちらですか？", "answer": "nginx リバースプロキシで /api/ を BE へ転送（同一オリジン）"}, {"stage": "security", "question": "デモ用シードデータ (be/app/seed/seed.py) はいつ実行しますか？", "answer": "コンテナ起動時に自動実行（マイグレーション後に seed を実行）"}, {"stage": "security", "question": "Python パッケージ管理は何を使いますか？", "answer": "pip + pyproject.toml (pip install .)"}, {"stage": "security", "question": "Flutter Web (mb/) が呼ぶ API のホスト指定方法はどうしますか？", "answer": "fe/ と同じ nginx で /api/ を転送（mb/ と fe/ を同一 nginx に統合）"}, {"stage": "security", "question": "Rust クレート (be/rust/) を PyO3/maturin でビルドする際、Dockerfile 内で maturin develop と maturin build --release のどちらを使いますか？", "answer": "maturin build --release で .whl を生成して pip install（本番向き）"}, {"stage": "security", "question": "PostgreSQL のデータボリュームはどう扱いますか？", "answer": "named volume で永続化（コンテナ再起動後もデータ保持）"}, {"stage": "security", "question": "WebSocket / SSE 通知エンドポイントは nginx 経由でクライアントに届けますか？", "answer": "nginx でプロキシ（fe・mb 両方の nginx.conf に SSE/WS 設定を追加）"}, {"stage": "security", "question": "Python のベースイメージバージョンを何にしますか？", "answer": "python:3.12-slim（最新安定・maturin 対応済み）"}] -->
