# リソース管理システム (pj-pl)

VNEXT 向けリソース管理 Web システムのデモ環境です。

## 起動方法

### 1. コンテナの起動

起動前に、リポジトリ直下に `.env` を作り、秘密情報を設定してください (`.env` はコミットしません)。値が無いと `docker compose up` は「DB_PASSWORD を .env に設定してください」で止まります。VH-Pod の Deploy Demo では自動で生成されます。

```bash
cat > .env <<EOF
DB_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))")
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
EOF
chmod 600 .env
```

```bash
docker compose up --build
```

起動後、ブラウザで http://localhost:3000 にアクセスしてください。  
モバイル Web は http://localhost:5174 にアクセスしてください。

> **Rust コンポーネントについて**: `be/rust/` 配下に Rust 製のネイティブ拡張ライブラリが含まれています。このライブラリは BE コンテナのビルド時に自動的にコンパイル・組み込まれるため、利用者が個別に Rust ツールチェーンをインストールする必要はありません。ただし、初回ビルド時は Rust のコンパイルにより通常より時間がかかる場合があります。

### ポートの変更方法

他のアプリとポートが衝突する場合は環境変数で変更できます。

```bash
# FE を 3001 番、モバイルを 5175 番で起動する場合
FE_PORT=3001 MB_PORT=5175 docker compose up --build
```

| 変数名    | 既定値 | 説明                   |
|-----------|--------|------------------------|
| FE_PORT   | 3000   | フロントエンドのポート |
| MB_PORT   | 5174   | モバイル Web のポート  |
| SECRET_KEY | (なし・必須) | JWT 署名キー（32 文字以上のランダム値を `.env` に設定）|
| DB_PASSWORD | (なし・必須) | DB パスワード（ランダム値を `.env` に設定）|

## デモアカウント

| ロール | メールアドレス     | パスワード   |
|--------|--------------------|--------------|
| ADMIN  | admin@vnext.vn     | Admin1234!   |
| PM     | pm@vnext.vn        | Pm123456!    |
| MEMBER | member@vnext.vn    | Member123!   |

ログイン画面の「ADMIN」「PM」「MEMBER」ボタンを押すとメールアドレスが自動入力されます。  
パスワードは上記の表を参照して手動で入力してください。  
（パスワードはフロントエンドのコードには含まれていません）

> **Google Auth について**: 技術スタックには「Google Auth」が記載されていますが、現在のデモ環境ではメールアドレス＋パスワード認証のみ実装されています（`be/app/auth/service.py` / `be/app/auth/router.py`）。Google Auth は現時点では未実装です。

## セキュリティ設定

- `SECRET_KEY`・`DB_PASSWORD` は既定値を持たない必須の設定です。ソース・compose には書かず、`.env` (コミットしない) か環境変数で渡してください。未設定・空・短すぎる (`SECRET_KEY` が 32 文字未満) 場合、BE は起動時にエラーで停止します
- パスワードポリシー: 8文字以上、大文字・小文字・数字を各1文字以上含む
- ログアウト時にサーバー側でトークンを無効化します（JWT ブラックリスト方式）
- トークン有効期限: `ACCESS_TOKEN_EXPIRE_MINUTES`（既定 60 分）
- トークンは sessionStorage に保存されます（タブを閉じると自動ログアウト）
- HSTS ヘッダは HTTPS 接続時のみ付与されます（HTTP の localhost では付与されません）
- nginx 側で API レスポンスのキャッシュを禁止しています（`Cache-Control: no-store`）
- BE 側でリクエストボディサイズを 1MB に制限しています
