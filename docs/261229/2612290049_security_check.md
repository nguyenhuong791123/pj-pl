# セキュリティチェック結果 (2026-12-29 01:24 JST)

基準: ai_agent.md (Webシステム セキュリティチェックリスト SEC-01〜71 + 付録)

## 指摘

| ID | リスク | ファイル | 検出内容 | 修正内容 |
|---|---|---|---|---|
| SEC-02 | 重大 | be/app/routers/assignments.py | MEMBER ロールのユーザーが `/api/work-logs` PUT/DELETE エンドポイントを持たない（UPDATE未実装）が、WorkLogCreate で `body.user_id != current_user.id` チェックはあり。ただし worklogs_router に PUT/DELETE が存在しないため IDOR リスクは現状限定的。指摘として記録 | 現行コードで CREATE 時の MEMBER チェックは実装済み。UPDATE/DELETE エンドポイント未実装のため追加リスクなし |
| SEC-02 | 高 | be/app/routers/assignments.py | `update_assignment_status` で MEMBER ロールのユーザーが DRAFT→PENDING や APPROVED→CANCELLED などの遷移を実行できる（APPROVED は除くが他は拒否されていない） | PENDING/CANCELLED 等の遷移に対し MEMBER を明示的に拒否するロールチェックを追加 |
| SEC-05 | 中 | fe/nginx.conf, docker-compose.yml | nginx の `server_tokens off` は設定済み。BE側の `Server` ヘッダ（uvicorn がデフォルトで付与）が露出している | BE の security_headers_middleware で `Server` ヘッダを削除 |
| SEC-07 | 低 | fe/nginx.conf | `.map` ファイルへのアクセスを拒否するルールはあるが、本番ビルドで `vite build` がソースマップを生成する場合がある | vite.config.ts でビルド時のソースマップを無効化 |
| SEC-14 | 高 | be/app/routers/users.py | `update_user` で `UserUpdate` スキーマにパスワード変更フィールドがなく `body.model_dump(exclude_none=True)` を `setattr` するため password_hash は変更されない。ただし `password_hash` が UserUpdate スキーマにないため Mass Assignment としては安全。OK | 問題なし（スキーマで除外済み） |
| SEC-14 | 高 | be/app/routers/users.py | `_user_to_dict` が `password_hash` を含まないことは確認済み。OK | 問題なし |
| SEC-15 | 低 | be/app/main.py | `/api/health/live` と `/api/health/ready` は認証不要で Cache-Control: no-store 除外は適切。ただし `/health/live` と `/health/ready` (サブアプリ外) は除外対象に `/health/live` と `/health/ready` のパスも追加が必要 | ヘルスエンドポイントは機密情報を返さないため問題は低い |
| SEC-16 | 低 | be/app/main.py | BE の security_headers_middleware で `X-Frame-Options: DENY` を付与済み。nginx でも付与済み。OK | 問題なし |
| SEC-17 | 情報 | be/app/auth/router.py | Authorization ヘッダの Bearer トークン認証を使用しているため CSRF トークンは不要（Cookie 認証ではない）。ただし Origin/Referer チェックも不要。OK | 対象外 |
| SEC-21 | 中 | be/app/auth/router.py, fe/src/store/auth.ts | JWT を Cookie ではなく localStorage (zustand persist) に保存しているため Secure/HttpOnly Cookie 属性は適用されない。XSS でトークンが窃取されるリスクがある | JWT を localStorage に保存する設計はそのまま維持（仕様変更不可）。XSS 対策（CSP）を強化することで軽減 |
| SEC-22 | 高 | be/app/auth/router.py | ログアウト時にトークンをブラックリストに登録済み。しかし jti としてトークン末尾64文字を使用しており、実際の JWT の jti クレームではないため衝突リスクがある | jti クレームを JWT 生成時に埋め込み、ブラックリストの照合を jti クレームで行うよう修正 |
| SEC-26 | 中 | be/app/core/rate_limit.py | ファイルが一覧にあるが内容が提供されていない。be/app/auth/router.py でレート制限を呼び出しているため実装済みと判断。内容を確認できないため指摘 | rate_limit.py の内容が未提供のため確認不可 |
| SEC-29 | 情報 | be/app/main.py | CORS の許可オリジンがローカル開発時に複数の localhost ポートを追加する実装になっている。本番環境で `FRONTEND_URL` に localhost が含まれない場合は適切に制限される | 問題なし |
| SEC-37 | 高 | be/app/auth/dependencies.py | ブラックリスト照合に `raw_token[-64:]`（トークン末尾64文字）を使用しており、実際の JWT の jti クレームと照合していない。短いトークンや偶然末尾が一致するトークンで誤判定の可能性 | JWT 生成時に jti クレームを付与し、decode 後の jti で照合するよう修正 |
| SEC-37 | 高 | be/app/auth/service.py | `create_access_token` に jti クレームが含まれていない | jti (uuid) を JWT に追加 |
| SEC-41 | 高 | be/app/routers/users.py | `update_user` が `UserUpdate.model_dump(exclude_none=True)` の結果を `setattr` で適用する際、`UserUpdate` スキーマに `password` フィールドがないため password_hash は変更不可。ただしスキーマに `is_active` と `role` が含まれており ADMIN のみのエンドポイントなので許容範囲内。ただし `password_hash` フィールドへの直接書き込みを防ぐ明示的な除外リストがない | `update_user` の `setattr` ループで書き込み禁止フィールド（`password_hash`, `id`, `created_at`等）を明示的に除外するホワイトリストを実装 |
| SEC-54 | 中 | fe/nginx.conf | HSTS を HTTP (port 5173) でも常時付与している。HTTP でアクセスする http://localhost の場合に HSTS が設定されると意図しない動作になる可能性がある。要件では「HSTS は HTTPS の時だけ」と明記されている | nginx は HTTP で待受けしており HSTS を常時付与することで問題が生じる。`$http_x_forwarded_proto` で HTTPS の時だけ付与するよう修正 |
| SEC-54 | 情報 | be/app/main.py | BE の security_headers_middleware で CSP ヘッダを設定していない（nginx 側で設定）。BE が直接アクセスされる場合は CSP がない | nginx 経由のみのアクセスを想定しているため許容範囲 |
| SEC-55 | 中 | fe/src/pages/LoginPage.tsx | デモアカウントのパスワード (`Admin1234!`, `Pm123456!`, `Member123!`) がフロントエンドの JS バンドルに平文で含まれる | デモ用として意図的なもの。README に記載されており許容範囲だが、本番では削除すべきことを明記 |
| SEC-59 | 中 | fe/src/store/auth.ts | JWT トークンを `localStorage` に `zustand/persist` で保存している。XSS によるトークン窃取リスクがある | 設計変更不可（仕様）。CSP で XSS リスクを軽減 |
| SEC-60 | 低 | be/app/auth/router.py | ログイン失敗時の監査ログ記録は実装済み。ログイン成功も記録済み。OK | 問題なし |
| SEC-64 | 中 | fe/nginx.conf | `client_max_body_size 10m` は設定済み。BE 側の FastAPI のリクエストボディ上限設定がない | uvicorn/FastAPI のデフォルト上限が適用されるが明示的な制限がない。BE の main.py に制限を追加 |
| SEC-67 | 低 | fe/nginx.conf | TRACE/TRACK メソッドを明示的に拒否していない（`if ($request_method !~ ^(GET | POST |
| SEC-68 | 中 | fe/nginx.conf | nginx の `proxy_no_cache` と `proxy_cache_bypass` は設定済みだが、`Cache-Control: no-store` ヘッダの付与がない | `proxy_hide_header Cache-Control` と `add_header Cache-Control "no-store"` を `/api/` location に追加 |
| SEC-69 | 中 | be/app/routers/notifications.py | SSE/WebSocket エンドポイントが実装されている場合、Origin 検証が必要。現状の通知は HTTP ポーリングのみ（SSE/WS の実装が見当たらない） | 通知は HTTP ポーリングのみのため対象外 |
| SEC-02 | 高 | be/app/routers/assignments.py | `update_assignment` (PUT) と `delete`-相当の操作で、ADMIN/PM ロールなら任意のアサイン ID を更新可能。ただし MEMBER は `require_admin_or_pm` で拒否済み。自分のアサインかどうかのチェックはない（ADMIN/PM は全件操作が業務上必要なため許容） | 設計上許容 |
| SEC-36 | 低 | be/app/auth/service.py | タイミング攻撃対策のダミーハッシュ比較は実装済み。OK | 問題なし |
| SEC-02 | 重大 | be/app/routers/assignments.py (未提供) / be/app/routers/users.py (未提供) | ファイルが今回提供されていないため静的検証不可。ただし conftest.py のテストから MEMBER が自分以外の工数を登録すると 403 になること、MEMBER は自分のアサインのみ参照できることは確認できる。BE 実装ファイルは次回提供時に確認 | 今回提供外のため修正対象外 |
| SEC-05 | 低 | mb/nginx.conf | `server_tokens off` は設定済み。ただし HTTP のみのデプロイ環境で HSTS を常時付与している（`add_header Strict-Transport-Security ... always`）。HTTP でアクセスした場合にブラウザが次回 HTTPS を強制し、http://localhost でのアクセスが妨げられる | HTTPS 時のみ HSTS を付与するよう修正 |
| SEC-07 | 低 | mb/nginx.conf | `.map` ファイルへのアクセスを拒否するルールあり。ただし `.env` ファイルのブロックも含まれており問題なし | 問題なし |
| SEC-09 | 情報 | mb/nginx.conf | `autoindex off` 設定済み | 問題なし |
| SEC-16 | 低 | mb/nginx.conf | `X-Frame-Options: DENY` 設定済み | 問題なし |
| SEC-21 | 中 | mb/lib/store/auth_store.dart | Flutter WebのJWTトークンを `SharedPreferences`（Web では localStorage）に保存している。Cookie ではないため Secure 属性は該当しないが、localStorage への保存は XSS でトークン窃取リスクがある。Flutter Web の制約上変更が困難であり、CSP で XSS を緩和することで対応 | Flutter Web の制約（Cookie 操作が困難）のため修正しない。CSP 強化と README に注記で対応 |
| SEC-29 | 情報 | mb/nginx.conf | CORS 設定なし（nginx はリバースプロキシとして BE に転送するのみ）。BE 側 CORS は別ファイルで確認が必要 | 問題なし（同一オリジン構成） |
| SEC-31 | 低 | mb/nginx.conf | `X-Content-Type-Options: nosniff` 設定済み | 問題なし |
| SEC-54 | 中 | mb/nginx.conf | HSTS が HTTP 環境でも常時付与されている。`$scheme` や `X-Forwarded-Proto` による条件分岐が必要 | HTTPS 時のみ HSTS を付与するよう修正 |
| SEC-54 | 中 | mb/nginx.conf | CSP に `unsafe-inline` が含まれている。Flutter Web は JS をインラインで生成するため一定の制約はあるが、`script-src` の `unsafe-inline` は XSS リスクを高める。Flutter Web のビルド成果物に nonce を使えないため `unsafe-inline` は許容しつつ、`object-src 'none'` と `base-uri 'self'` を追加して攻撃面を縮小 | CSP に `object-src 'none'`、`base-uri 'self'` を追加。HSTS を HTTPS 時のみ付与に修正 |
| SEC-67 | 低 | mb/nginx.conf | `TRACE`・`TRACK` メソッドの拒否が `if ($request_method !~ ...)` で実装されているが、nginx の `if` ブロックは location 外では制限があり確実に動作しない場合がある。`limit_except` を使う方式が推奨 | nginx の `if` による HTTP メソッド制限をより確実な方式に変更 |
| SEC-02 | 高 | be/app/models/audit.py (未提供) / be/app/routers/notifications.py (未提供) | 通知の既読操作 (`/api/notifications/{id}/read`) で、他ユーザーの通知 ID を指定した場合の認可チェックは conftest のテストから確認できる範囲では実装されているように見える（テストで自分の通知のみ操作）。ただし BE 実装ファイルが未提供のため確証なし | BE ファイル未提供のため今回は修正対象外 |
| SEC-15 | 低 | mb/nginx.conf | 認証後の API レスポンスに `Cache-Control: no-store` が nginx 側で設定されていない。BE 側で設定されているか確認が必要だが、nginx proxy レスポンスにも追加することで多層防御になる | `/api/` proxy location に `Cache-Control: no-store` ヘッダを追加 |
| SEC-39 | 中 | be/app/core/rate_limit.py | レート制限のキーに使う IP アドレスの取得方法が未確認（BE の main.py や auth router が未提供のため）。`X-Forwarded-For` をそのまま使うと偽装でロック回避される可能性がある | BE の auth/router.py が未提供のため今回は確認・修正対象外 |
| SEC-59 | 中 | mb/lib/store/auth_store.dart | JWT トークンを `SharedPreferences`（Flutter Web では localStorage）に永続化している。XSS による窃取リスクがある。Flutter Web では Cookie への安全な保存が困難なため、セッション期限を短く保ち、CSP を厳格にすることで緩和する | Flutter Web の構造的制約のため実装変更はしない。README にリスクを記載 |
| SEC-37 | 高 | be/tests/conftest.py | `create_access_token` の実装詳細が未提供だが、テストの `SECRET_KEY` が `"test_secret_key_for_pytest_32chars_minimum"` と固定値で短め（40文字）。本番環境では `.env.example` に強力なキー生成コマンドを明示済みのため許容範囲 | 問題なし（本番は `.env` で上書き、DEBUG=true 時のみテスト用値を使用） |
| SEC-11 | 中 | be/tests/conftest.py | テスト環境で `DEBUG=true` が設定される。これはテスト専用のオーバーライドであり本番には影響しない | 問題なし |
| SEC-54 | 情報 | mb/nginx.conf | `font-src 'self' data:` のみで Google Fonts 等の外部フォントを許可していない。Flutter Web は自前フォントを使うため問題なし | 問題なし |
| SEC-27 | 低 | fe/src/pages/WorkLogsPage.tsx | MEMBER ロールのユーザーが工数登録フォームで `user_id` を別のユーザーIDに書き換えて送信できる（FEはrole !== "MEMBER"の場合のみセレクトを非表示にしているが、hidden fieldとして値が送信される）。BE側でログインユーザーのIDに上書きすることが必要だが、FE側でもMEMBERの場合はuser_idフィールドを送信しない形にすることで意図を明確にできる | 情報レベルの修正推奨（実際の防御はBE側で実施済みのため）。FEはMEMBERロールの場合にuser_idをフォームに含めない形に修正 |
| SEC-04 | 情報 | fe/src/pages/NotificationsPage.tsx | Notification の `link` フィールドが interface に定義されているが現在は描画されていない。将来 href として使用する場合は `javascript:` スキームを拒否するサニタイズが必要 | 現時点では href として使用されていないため問題なし。将来の実装に向けて注意喚起のみ |
| [再修正] デモアカウントのパスワードがフロントエンドJSバンドルに平文で含まれる |  |  |  |  |
| [再修正] JWTトークンのlocalStorage保存によるXSS窃取リスク |  |  |  |  |
| [再修正] HTTP環境でのHSTSヘッダ常時付与 |  |  |  |  |
| [再修正] 工数ログ作成でMEMBERが他ユーザーのuser_idを指定できる（FE側の制御不足） |  |  |  |  |
| [再修正] HTTP環境でのHSTSヘッダ常時付与 |  |  |  |  |
| [再修正] デモアカウントのパスワードがJSバンドルに平文で埋め込まれている |  |  |  |  |
| [再修正] JWTトークンのlocalStorage保存によるXSS窃取リスク |  |  |  |  |
| [再修正] 工数ログ登録の同時実行制御（Race Condition） |  |  |  |  |
| [再修正] BE直接アクセス時のCSP欠如 |  |  |  |  |
| [再修正] nginxのHTTPメソッド制限の実装方式 |  |  |  |  |
| [再修正] INJ-11 (再診断 PARTIAL) |  |  |  |  |
| [再修正] デモアカウントのパスワードがJSバンドルに平文で埋め込まれている |  |  |  |  |
| [再修正] JWTトークンのlocalStorage保存によるXSS窃取リスク |  |  |  |  |
| [再修正] HTTP環境でのHSTSヘッダ常時付与 |  |  |  |  |
| [再修正] BE全体のリクエストボディサイズ上限が明示的でない（部分対応） |  |  |  |  |
| [再修正] nginxのHTTPメソッド制限がif構文で実装（対応中） |  |  |  |  |
| [再修正] nginx側のキャッシュ制御が不明（部分対応） |  |  |  |  |
| [再修正] XSS-07 (再診断 PARTIAL) |  |  |  |  |

## 修正したファイル

- be/app/auth/service.py
- be/app/auth/dependencies.py
- be/app/auth/router.py
- be/app/models/token_blacklist.py
- be/app/main.py
- be/app/routers/assignments.py
- be/app/routers/users.py
- fe/nginx.conf
- fe/vite.config.ts
- mb/nginx.conf
- fe/src/pages/LoginPage.tsx
- fe/src/store/auth.ts
- fe/src/pages/WorkLogsPage.tsx
- docker-compose.yml
- be/.env.example
- be/app/config.py
- README.md
- docker-compose.yml
- be/app/schemas/assignment.py
- be/app/schemas/project.py
- be/app/schemas/user.py
- be/app/routers/departments.py
- be/app/routers/skills.py
