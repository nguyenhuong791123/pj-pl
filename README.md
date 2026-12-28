# リソース管理システム (pj-pl)

VNEXT 向けリソース管理 Web システムのデモ環境です。

## 起動方法

### 1. 環境変数の準備

```bash
cp be/.env.example be/.env
```

`be/.env` を開き、**SECRET_KEY** と **DB_PASSWORD** に安全なランダム文字列を設定してください。

```bash
# ランダムキーの生成例
python3 -c "import secrets; print(secrets.token_hex(32))"
```

> **重要**: `be/.env` はリポジトリに含まれません（`.gitignore` で除外済み）。  
> `SECRET_KEY` が `CHANGE_ME` のままだと BE が起動しません。

### 2. コンテナの起動

```bash
docker compose up --build
```

起動後、ブラウザで http://localhost:3000 にアクセスしてください。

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

## デモアカウント

| ロール | メールアドレス     | パスワード   |
|--------|--------------------|--------------|
| ADMIN  | admin@vnext.vn     | Admin1234!   |
| PM     | pm@vnext.vn        | Pm123456!    |
| MEMBER | member@vnext.vn    | Member123!   |

ログイン画面の「ADMIN」「PM」「MEMBER」ボタンを押すとメールアドレスが自動入力されます。  
パスワードは上記の表を参照して手動で入力してください。  
（パスワードはフロントエンドのコードには含まれていません）

## セキュリティ設定

- `be/.env` の `SECRET_KEY` は必ず変更してください（デフォルト値のままでは BE が起動しません）
- `be/.env` の `DB_PASSWORD` も推測困難な値に変更してください
- パスワードポリシー: 8文字以上、大文字・小文字・数字を各1文字以上含む
- ログアウト時にサーバー側でトークンを無効化します（JWT ブラックリスト方式）
- トークン有効期限: `ACCESS_TOKEN_EXPIRE_MINUTES`（既定 480 分）
- トークンは sessionStorage に保存されます（タブを閉じると自動ログアウト）
- HSTS ヘッダは HTTPS 接続時のみ付与されます（HTTP の localhost では付与されません）
- nginx 側で API レスポンスのキャッシュを禁止しています（`Cache-Control: no-store`）
- BE 側でリクエストボディサイズを 10MB に制限しています
