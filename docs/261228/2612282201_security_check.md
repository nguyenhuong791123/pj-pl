# セキュリティチェック結果 (2026-12-28 22:22 JST)

基準: ai_agent.md (Webシステム セキュリティチェックリスト SEC-01〜71 + 付録)

## 指摘

| ID | リスク | ファイル | 検出内容 | 修正内容 |
|---|---|---|---|---|
| SEC-37 | 高 | be/app/auth/service.py | JWT の `exp` のみ検証、`nbf`・`iss`・`aud` は未検証。`algorithms` リストが1要素のみで `alg: none` 攻撃は防げているが、明示的な固定が不十分 | `decode_token` に `options={"require": ["exp", "sub"]}` を追加し、`algorithms=["HS256"]` を明示固定（既存）。`alg: none` は `python-jose` の `algorithms` リストで防止済みだが、明示的 require を追加 |
| SEC-26 | 高 | be/app/auth/router.py, be/app/main.py | ログインエンドポイントにレート制限・ロックアウトが一切ない。パスワードの総当たり攻撃が可能 | `slowapi` によるIPベースのレート制限（60回/分）を追加 |
| SEC-11 | 高 | be/app/main.py, be/app/database.py | `DEBUG=true` が既定値・docker-compose でも `true` 固定。SQLAlchemy の `echo=settings.debug` により SQL がすべてログ出力される。FastAPI の自動エラー詳細も有効 | `DEBUG` を既定 `false` に変更し、`echo` を `False` に固定。FastAPI の `openapi_url` を DEBUG 時のみ有効化 |
| SEC-14 | 高 | be/app/routers/users.py | `update_user` の `body.model_dump()` に `password` フィールドはないが、`UserUpdate` スキーマに `password` フィールドを追加してもそのまま `setattr` で設定できる（Mass Assignment と組み合わさると危険）。現状 `UserUpdate` に `password` はないため直接の問題はないが、`_user_to_dict` がパスワードハッシュを返していないことは確認済み | 問題なし（`_user_to_dict` にパスワードハッシュは含まれない） |
| SEC-41 | 高 | be/app/routers/users.py | `update_user` で `body.model_dump(exclude={"state_version"}, exclude_none=True)` をそのまま `setattr` しており、`role`・`is_active` を含む全フィールドを ADMIN が更新可能。ADMIN 専用エンドポイントのため現状は許容範囲だが、`password_hash` フィールドが `UserUpdate` に含まれていれば直接書き換え可能 | `UserUpdate` スキーマに `password_hash` が含まれないことを確認済み。ただし念のため更新許可フィールドを明示的に限定する |
| SEC-02 | 高 | be/app/routers/assignments.py | `update_assignment_status` でステータス遷移権限チェックあり。しかし `list_work_logs` で `ADMIN/PM` が `user_id` フィルタなしでクエリすると全ユーザーの工数が取得できる。これは設計上意図されている可能性があるが、`MEMBER` は自分のみに制限されていることは確認済み | MEMBER の IDOR 保護は実装済み |
| SEC-03 | 重大 | be/app/main.py | `/api` サブアプリに例外ハンドラーが登録されておらず、外側の `app` にのみ登録されている。これにより `Unauthorized`・`PermissionDenied` 等が 500 になる可能性がある（前回デプロイルールにも記載） | サブアプリ `api` にも同じ例外ハンドラーを登録する |
| SEC-05 | 中 | fe/nginx.conf, mb/nginx.conf | `Server: nginx` ヘッダが露出。`server_tokens off` が未設定 | nginx.conf に `server_tokens off` を追加 |
| SEC-05 | 中 | be/app/config.py | `debug: bool = True` がデフォルト値。本番・デモ環境で DEBUG モードが有効になる | デフォルトを `False` に変更 |
| SEC-07 | 低 | fe/nginx.conf, mb/nginx.conf | `.env`・`*.map` などの不要ファイルへのアクセス制限がない | nginx で `.env`・`*.map` 等へのアクセスを 404 で拒否 |
| SEC-09 | 低 | fe/nginx.conf, mb/nginx.conf | `autoindex` の明示的な無効化設定がない（nginx はデフォルト off だが明示推奨） | `autoindex off` を明示 |
| SEC-15 | 低 | be/app/main.py | 認証後 API のレスポンスに `Cache-Control: no-store` ヘッダがない | ミドルウェアで認証後エンドポイントに `Cache-Control: no-store` を付与 |
| SEC-16 | 低 | be/app/main.py, fe/nginx.conf | `X-Frame-Options` または `Content-Security-Policy: frame-ancestors` が未設定 | nginx と FastAPI ミドルウェアで追加 |
| SEC-21 | 中 | be/app/auth/router.py | JWT は Bearer トークン（Authorization ヘッダ）認証のため Cookie の Secure 属性は直接関係ないが、`auth-storage` を `localStorage` に保存している（FE の zustand persist）。XSS でトークン窃取が可能 | SEC-59 と合わせて情報として記録。JWT 認証のため Cookie Secure 属性は対象外 |
| SEC-29 | 情報 | be/app/main.py | CORS の `allow_origins` に `"http://localhost:5173"` と `"http://localhost:3000"` がハードコード。`allow_headers=["*"]` も広すぎる | 許可オリジンを環境変数から読み込み、必要なヘッダのみ許可 |
| SEC-31 | 低 | fe/nginx.conf, mb/nginx.conf | `X-Content-Type-Options: nosniff` が未設定 | nginx で追加 |
| SEC-32 | 低 | be/app/config.py | `ACCESS_TOKEN_EXPIRE_MINUTES=480`（8時間）はセッションタイムアウトとして長め。アイドルタイムアウトの実装なし | 情報として記録（デモ用途のため変更しない） |
| SEC-36 | 低 | be/app/auth/service.py | `authenticate_user` でユーザーが存在しない場合と パスワード不一致の場合で処理が異なる（存在しない場合はハッシュ比較をスキップ）。タイミング攻撃によるユーザー列挙が可能 | 存在しない場合もダミーハッシュ比較を行う |
| SEC-54 | 中 | fe/nginx.conf, mb/nginx.conf | `Strict-Transport-Security` が未設定（HTTPS 時のみ必要）、`Content-Security-Policy` が未設定 | nginx で条件付き HSTS と CSP を追加 |
| SEC-55 | 低 | docker-compose.yml | `SECRET_KEY` がハードコード値 `CHANGE_ME_IN_PRODUCTION_SECRET_KEY_32CHARS` のまま。デモ用途だが `.env` から読み込む形に改善推奨 | 情報として記録（デモ用の既知値のため変更しないが注記） |
| SEC-59 | 低 | fe/src/store/auth.ts | JWT トークンを `localStorage` に保存（zustand persist の既定）。XSS 発生時にトークンが窃取される | 情報として記録。JWT Bearer 認証でありセキュアな代替（HttpOnly Cookie）への変更は認証方式の変更に相当するため対象外だが、CSP による XSS 緩和で補完 |
| SEC-60 | 中 | be/app/auth/router.py | ログイン失敗はログ記録済み。ただし監査ログに IP アドレスが記録されるが、`request.client.host` は nginx プロキシ越しの場合プロキシの IP になる | `X-Forwarded-For` から実際の IP を取得するよう改善 |
| SEC-64 | 中 | be/app/main.py | リクエストボディサイズの上限が FastAPI レベルで未設定（nginx 側も `client_max_body_size` 未設定） | nginx に `client_max_body_size` を設定 |
| SEC-67 | 低 | fe/nginx.conf, mb/nginx.conf | `TRACE`・`TRACK` メソッドが無効化されていない | nginx で許可メソッドを制限 |
| SEC-OPT-01 | 情報 | be/app/auth/router.py | Bearer トークン認証のため Cookie は使用していない。対象外 | 対象外（JWT Bearer 認証） |
| SEC-17 | 情報 | be/app/auth/router.py | Bearer トークン（Authorization ヘッダ）認証のため CSRF トークンは不要 | 対象外（stateless JWT 認証） |
| SEC-22 | 中 | be/app/auth/router.py, be/app/auth/service.py | ログアウト時にサーバー側でトークンを無効化していない（JWT はステートレスのため）。ログアウト前のトークンで引き続き API が呼べる | トークンブラックリスト（DB ベース）を実装。パスワード変更時も既存トークンを失効 |
| SEC-56 | 中 | be/app/schemas/user.py, be/app/auth/router.py | パスワードポリシーの検証がない（最小長・複雑さのチェックなし） | パスワードバリデーションを追加（8文字以上） |
| SEC-04 | 情報 | fe/src/pages/NotificationsPage.tsx | 通知タイトル・メッセージを React の textContent 相当で描画しているため格納型 XSS のリスクは低いが、`link` フィールドを href に使う場合は `javascript:` スキームを許可しないこと。現状 link は表示されていないため問題なし。対応不要。 |  |
| SEC-04 | 情報 | mb/lib/screens/notifications_screen.dart | Flutter の Text ウィジェットは HTML を解釈しないため XSS リスクなし。対応不要。 |  |
| SEC-27 | 中 | fe/src/pages/WorkLogsPage.tsx | MEMBER ロールのユーザーが工数登録時に `user_id` をフォームの defaultValues で自分のIDにセットしているが、MEMBER の場合は user_id セレクトボックスを非表示にしている。ただしフォームには `user_id` フィールドが存在し、任意の値を送信できる。サーバー側 (be/app/routers/work_logs) でMEMBERの場合は `user_id` をセッションのユーザーIDに上書きすべきだが、今回対象ファイルにBEコードがないため FE 側での対応として、MEMBER の場合は hidden input を使わず user_id を送らない（BEで強制させる）ことを推奨。FEのみの修正では根本解決にならないため、情報として記録。 |  |
| SEC-41 | 高 | fe/src/pages/WorkLogsPage.tsx | MEMBER ロールであっても `user_id` を任意の値に改ざんして送信できる（hidden フィールドとして残っている）。FE 側で MEMBER のとき `user_id` フィールドを送信しないよう修正し、BE 側でのセッションユーザーID強制と合わせて多層防御とする。 |  |
| SEC-04 | 低 | fe/src/pages/AuditLogsPage.tsx | action・target_table をフィルター入力値として使っているが、表示は `<code>` タグ内に React の textContent で描画されており XSS リスクなし。 |  |
| SEC-27 | 中 | mb/lib/screens/work_logs_screen.dart | モバイルアプリの工数登録で `user_id` を `context.read<AuthStore>().user.id` からセットしているが、任意の user_id を POST できる。BE 側での強制が必要（BEコードが今回の対象外のため情報として記録）。 |  |
| SEC-55 | 情報 | fe/src/pages/ReportsPage.tsx | ADMIN 専用ページ。ロールチェックは Layout/Router 側で行う想定。フロントのみのガードは迂回可能だが BE 側で認可チェックを行っていることを前提とする（BE は前回確認済み）。 |  |
| SEC-04 | 情報 | fe/src/pages/DashboardPage.tsx | `alert.message` を `<p>` タグ内の子テキストとして描画しており、React は textContent として扱うため XSS リスクなし。 |  |
| SEC-27 | 中 | fe/src/pages/AssignmentsPage.tsx | ステータス変更モーダルで nextStatus をクライアント側の NEXT_STATUS_MAP で制御しているが、BE 側でも状態遷移の検証が必要（前回確認済み）。FE のみの制御は迂回可能。BE の状態遷移検証が実装されていることを前提とする。 |  |
| [再修正] ログアウト後のJWTトークン再利用が可能 |  |  |  |  |
| [再修正] SECRET_KEYのハードコードおよびCORSオリジン設定不備 |  |  |  |  |
| [再修正] パスワードポリシーの不十分さ(複雑さ要件なし) |  |  |  |  |
| [再修正] Hostヘッダインジェクション対策なし |  |  |  |  |
| [再修正] HSTS設定が条件付きで不完全 |  |  |  |  |

## 修正したファイル

- be/app/main.py
- be/app/config.py
- be/app/database.py
- be/app/auth/service.py
- be/app/auth/router.py
- be/app/core/rate_limit.py
- be/app/schemas/user.py
- be/app/schemas/assignment.py
- be/app/schemas/project.py
- be/.env.example
- fe/nginx.conf
- mb/nginx.conf
- docker-compose.yml
- be/app/auth/dependencies.py
- be/app/models/token_blacklist.py
- be/app/models/user.py
- be/app/models/audit.py
- be/alembic/versions/0002_token_blacklist.py
- be/app/seed/seed.py
- README.md
