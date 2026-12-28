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

<!-- answers: [{"stage": "security", "question": "モバイルアプリ (mb/) のデプロイ形態はどちらですか？", "answer": "Flutter Web (nginx で配信・docker-compose に含める)"}, {"stage": "security", "question": "バックエンドに Rust クレート (be/rust/) がありますが、Python から呼び出す方式はどちらですか？", "answer": "PyO3/maturin で Python 拡張モジュールとしてビルド"}, {"stage": "security", "question": "JWT の署名方式はどちらを使いますか？", "answer": "HS256（環境変数 SECRET_KEY のみ）"}, {"stage": "security", "question": "データベースは何を使いますか？", "answer": "PostgreSQL"}, {"stage": "security", "question": "通知機能 (notifications) の配信手段はどちらですか？", "answer": "バックエンド内 WebSocket または SSE（外部サービス不要）"}, {"stage": "security", "question": "フロントエンド (fe/) から API を呼ぶ際のホスト指定方法はどちらですか？", "answer": "nginx リバースプロキシで /api/ を BE へ転送（同一オリジン）"}, {"stage": "security", "question": "デモ用シードデータ (be/app/seed/seed.py) はいつ実行しますか？", "answer": "コンテナ起動時に自動実行（マイグレーション後に seed を実行）"}, {"stage": "security", "question": "Python パッケージ管理は何を使いますか？", "answer": "pip + pyproject.toml (pip install .)"}] -->
