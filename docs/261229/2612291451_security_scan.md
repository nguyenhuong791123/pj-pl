# システム認証診断

- 診断対象: http://localhost:3000
- 診断日時: 2026-12-29 14:51
- 実行エンジン: OWASP ZAP (spider + passive scan)

| 重大 | 高 | 中 | 低 | 情報 |
|---|---|---|---|---|
| 0 | 0 | 3 | 0 | 4 |

## まとめ

自動診断（OWASP ZAP パッシブスキャン）の結果、medium 以上の指摘として、プライベート IP アドレスの露出（AU-008）、Content-Security-Policy の設定不備（HP-002）、およびサブリソースインテグリティ属性の欠落（ZAP-90003）の 3 件が検出された。対象アプリケーションはインターネット公開予定であるため、これらの修正は優先度が高い。なお、パッシブスキャン・静的解析では検出できない項目（AU-002: ログイン前後のセッション ID 更新、AU-006: 認証エラー応答によるアカウント存在推測）は今回未検証であり、検出なし＝安全とは言えないため、別途手動診断またはアクティブスキャンによる確認を推奨する。info レベルの検出（ZAP-10109〜10113）はアプリケーション構造の識別に関するものであり、直ちにリスクとなるものではないが、認証・セッション管理の実装品質を継続的に確認すること。

## 検出結果

| ID | 重要度 | SEC | 内容 | 箇所 | 修正方針 |
|---|---|---|---|---|---|
| AU-008 | 中 | SEC-34, SEC-11 | 認証後のレスポンスでの内部情報・デバッグ情報の露出 (2) | http://localhost:3000/api/audit-logs?page=%2A%2A%2A&per_page=%2A%2A%2A | API レスポンス（/api/audit-logs）にプライベート IP アドレス（例: 192.168.x.x, 10.x.x.x 等）が含まれている。サーバーサイドのログ出力・レスポンス生成処理を見直し、内部 IP アドレスやホスト名などのインフラ情報をレスポンス JSON に含めないよう修正する。具体的には、audit log のエントリを API 経由で返す際に、`source_ip` や `host` 等のフィールドをフィルタリングまたはマスキングする処理をシリアライザ・DTO レイヤーに実装する。また、エラーレスポンスやデバッグ情報（スタックトレース等）が本番レスポンスに混入しないよう、`DEBUG` モードを本番環境で無効化し（例: Django の `DEBUG = False`、Node.js の `NODE_ENV=production`）、エラーハンドラで汎用メッセージのみを返すよう統一する。 (確認済みの回答より、CDN・リバースプロキシ経由で本番公開される構成であるため、プライベート IP がレスポンスボディに含まれる場合、CDN のキャッシュ経由で外部に露出するリスクがある。CDN 側でのレスポンスボディフィルタリングは困難なため、必ずアプリケーション側で修正すること。SEC-34（内部情報露出）および SEC-11（デバッグ情報露出）に対応する。) |
| HP-002 | 中 | SEC-54 | Content-Security-Policy の設定有無と過剰な緩和 (unsafe-inline / unsafe-eval / ワイルドカード) (30) | http://localhost:3000 (Content-Security-Policy)<br>http://localhost:3000/ (Content-Security-Policy)<br>http://localhost:3000/robots.txt (Content-Security-Policy)<br>http://localhost:3000/sitemap.xml (Content-Security-Policy)<br>http://localhost:3000/vite.svg (Content-Security-Policy) | Content-Security-Policy ヘッダーの設定を見直し、以下の対応を行う。(1) フォールバックのない未定義ディレクティブ（例: `default-src` の欠落）を補完し、全リソース種別に対して明示的なディレクティブを定義する。(2) ワイルドカード（`*`）指定を排除し、許可するオリジンを具体的なホスト名・スキームで列挙する。(3) `style-src` の `unsafe-inline` を除去し、インラインスタイルが必要な場合は nonce ベース（`'nonce-{ランダム値}'`）または hash ベース（`'sha256-{ハッシュ値}'`）に移行する。設定は Web サーバー（nginx の `add_header Content-Security-Policy` 等）またはアプリケーションのミドルウェアで一元管理し、`/robots.txt` を含む全エンドポイントに適用されるよう確認する。CSP の最終形は `Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-...'; style-src 'self' 'nonce-...'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none';` のように最小権限で構成することを目標とする。 (確認済みの回答より、現在の CSP 設定は意図せず設定されているとのことで、開発者の意図しない緩和が行われている。SEC-54 に対応する。外部 CDN を利用しているため、次の項目（i:2）の SRI 対応と合わせて、CDN ドメインを `script-src` / `style-src` に明示的に追加する設計とすること。) |
| ZAP-90003 | 中 | - | Sub Resource Integrity Attribute Missing (10) | http://localhost:3000<br>http://localhost:3000/<br>http://localhost:3000/robots.txt<br>http://localhost:3000/sitemap.xml<br>http://localhost:3000/vite.svg | 外部 CDN から読み込んでいるスクリプト・スタイルシートの `<script>` タグおよび `<link>` タグに `integrity` 属性（Subresource Integrity）と `crossorigin="anonymous"` 属性を付与する。integrity ハッシュ値は CDN プロバイダーが公式に提供している値を使用するか、`openssl dgst -sha384 -binary <ファイル> \| openssl base64 -A` コマンドで生成し、`integrity="sha384-{ハッシュ値}"` の形式で記述する。ビルドプロセスに SRI ハッシュ生成を組み込む場合は `webpack-subresource-integrity` 等のプラグインを活用する。CDN ライブラリのバージョンを固定し、バージョンアップ時は必ず integrity 値を更新する運用フローを整備する。 (確認済みの回答より、外部 CDN からサブリソースを読み込んでいることが確認されている。インターネット公開予定のアプリケーションであるため、CDN の改ざんやサプライチェーン攻撃への対策として SRI の適用は必須。i:1 の CSP 対応と合わせて実施することで多層防御が構成される。) |
| ZAP-10109 | 情報 | - | Modern Web Application (10) | http://localhost:3000<br>http://localhost:3000/<br>http://localhost:3000/robots.txt<br>http://localhost:3000/sitemap.xml<br>http://localhost:3000/vite.svg | 修正不要。 (ZAP-10109 はモダン Web アプリケーション（JavaScript フレームワーク使用等）として識別されたことを示す情報レベルの検出であり、脆弱性ではない。対応は不要。) |
| ZAP-10111 | 情報 | - | Authentication Request Identified (2) | http://localhost:3000/api/auth/login (email) | 修正不要。ただし、認証エンドポイント（/api/auth/login）の実装について、以下の点を別途手動で確認することを推奨する: レート制限の実装（ブルートフォース対策）、ロックアウトポリシー、HTTPS 強制。 (ZAP-10109 は認証リクエストの識別に関する情報レベルの検出であり、脆弱性ではない。確認済みの回答より、使用したアカウントはテスト専用アカウント。AU-006（認証エラー応答によるアカウント存在推測）は今回未検証のため、別途手動診断を推奨。) |
| ZAP-10112 | 情報 | - | Session Management Response Identified (2) | http://localhost:3000/api/auth/login (data.access_token) | 修正不要。ただし、セッション管理の実装（access_token の有効期限、リフレッシュトークンの扱い、ログアウト時のトークン無効化）については別途手動で確認することを推奨する。 (ZAP-10112 はセッション管理レスポンスの識別に関する情報レベルの検出であり、脆弱性ではない。AU-002（ログイン前後のセッション ID 未更新）はパッシブスキャンでは検出できないため未検証。別途アクティブスキャンまたは手動診断での確認を推奨する。) |
| ZAP-10113 | 情報 | - | Verification Request Identified (4) | http://localhost:3000/api/dashboard<br>http://localhost:3000/api/users?per_page=%2A%2A%2A | 修正不要。 (ZAP-10113 は検証リクエスト（トークン検証・認可チェック等）の識別に関する情報レベルの検出であり、脆弱性ではない。/api/dashboard および /api/users の認可制御（水平・垂直権限昇格）については自動診断では検出できないため、別途手動診断での確認を推奨する。) |

## 未検証 (N/T: 自動で検出できない項目)

- AU-002: ログイン前後のセッション ID 未更新の兆候 (パッシブでは検出できないため N/T)
- AU-006: 認証エラー応答からのアカウント存在推測リスク (パッシブでは検出できないため N/T)

## 確認事項と回答

- 入力したアカウントはテスト専用のアカウントですか？ → はい (テスト専用)
- クロールから除外するパスはどうしますか？ (その他: 追加で除外するパスをカンマ区切りで入力) → 除外しない
- このアプリケーションはインターネット公開環境で運用予定ですか？それとも社内・ローカル限定ですか？ → インターネット公開予定
- CSP（Content-Security-Policy）ヘッダーは開発者が意図して現在の設定にしていますか？（例：unsafe-inline はフレームワークの都合で一時的に許可しているなど） → 意図せず設定されている
- /api/audit-logs で露出しているプライベートIPは、CDN・リバースプロキシ経由で本番に公開されますか？ → CDN・リバースプロキシあり
- 外部CDNからサブリソース（スクリプト・スタイル）を読み込んでいますか？（SRI属性欠落の影響範囲に関わります） → 外部CDNから読み込んでいる

> 認証情報 (ID / パスワード / Cookie の値) はこのレポートに記録していません。
