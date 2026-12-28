import uuid
import random
from datetime import date, timedelta, datetime, timezone
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
from app.database import AsyncSessionLocal
from app.models.user import Department, User, Skill, UserSkill
from app.models.project import Client, Project
from app.models.assignment import Assignment, WorkLog
from app.models.audit import Notification
from app.auth.service import hash_password

# 固定シード
rng = random.Random(42)

DEPARTMENTS = [
    ("開発部", "DEV"), ("インフラ部", "INFRA"), ("AI研究部", "AI"),
    ("ブロックチェーン部", "BC"), ("PMO", "PMO"), ("営業部", "SALES"),
    ("管理部", "ADMIN_DEPT"),
]

SKILLS_DATA = [
    ("Python", "バックエンド"), ("FastAPI", "バックエンド"), ("Django", "バックエンド"),
    ("Rust", "バックエンド"), ("Go", "バックエンド"), ("Java", "バックエンド"),
    ("React", "フロントエンド"), ("TypeScript", "フロントエンド"), ("Vue.js", "フロントエンド"),
    ("Flutter", "モバイル"), ("Swift", "モバイル"), ("Kotlin", "モバイル"),
    ("AWS", "インフラ"), ("Terraform", "インフラ"), ("Docker", "インフラ"),
    ("PostgreSQL", "DB"), ("MySQL", "DB"), ("Redis", "DB"),
    ("機械学習", "AI"), ("LLM", "AI"), ("画像処理", "AI"),
    ("Solidity", "ブロックチェーン"), ("Web3", "ブロックチェーン"),
    ("プロジェクト管理", "マネジメント"), ("要件定義", "マネジメント"),
]

MEMBER_NAMES = [
    ("田中 太郎", "タナカ タロウ"), ("鈴木 花子", "スズキ ハナコ"),
    ("佐藤 健一", "サトウ ケンイチ"), ("高橋 美咲", "タカハシ ミサキ"),
    ("渡辺 大輔", "ワタナベ ダイスケ"), ("伊藤 由美", "イトウ ユミ"),
    ("山本 拓也", "ヤマモト タクヤ"), ("中村 さくら", "ナカムラ サクラ"),
    ("小林 誠", "コバヤシ マコト"), ("加藤 千恵", "カトウ チエ"),
    ("吉田 浩二", "ヨシダ コウジ"), ("山田 明美", "ヤマダ アケミ"),
    ("松本 隆", "マツモト タカシ"), ("井上 裕子", "イノウエ ユウコ"),
    ("木村 翔", "キムラ ショウ"), ("林 奈々", "ハヤシ ナナ"),
    ("清水 博", "シミズ ヒロシ"), ("山口 真由", "ヤマグチ マユ"),
    ("斎藤 康介", "サイトウ コウスケ"), ("池田 恵", "イケダ メグミ"),
    ("橋本 純", "ハシモト ジュン"), ("阿部 彩", "アベ アヤ"),
    ("石川 武", "イシカワ タケシ"), ("前田 京子", "マエダ キョウコ"),
    ("藤田 一郎", "フジタ イチロウ"), ("後藤 麻衣", "ゴトウ マイ"),
    ("岡田 信也", "オカダ ノブヤ"), ("長谷川 葵", "ハセガワ アオイ"),
    ("西村 剛", "ニシムラ ゴウ"), ("福田 理恵", "フクダ リエ"),
    ("Nguyen Van A", "グエン バン エー"), ("Tran Thi B", "チャン ティ ビー"),
    ("Le Van C", "レ バン シー"), ("Pham Thi D", "ファム ティ ディー"),
    ("Hoang Van E", "ホアン バン イー"),
]

CLIENT_NAMES = [
    ("株式会社VNEXT JAPAN", "VNJ"), ("トヨタ系列ITソリューションズ", "TAU"),
    ("三菱デジタルテクノ", "MDT"), ("ソフトバンク関連システム", "SBS"),
    ("富士通パートナーズ", "FTP"), ("NTTデータグループ", "NTD"),
    ("楽天テクノロジー", "RTK"), ("サイバーエージェント系列", "CAG"),
    ("リクルートIT", "RIT"), ("ヤフー関連システム", "YRS"),
    ("住友商事デジタル", "SCD"), ("伊藤忠テクノ", "ITT"),
    ("パナソニックIT", "PIT"), ("日立グループ向け", "HTG"),
    ("Grab関連開発", "GRB"),
]

PROJECT_NAMES = [
    "V-Brain 生成AI基盤", "AI-OCR 帳票処理システム", "ブロックチェーン証明書管理",
    "ECサイトリニューアル", "基幹システムマイグレーション", "モバイルアプリ開発",
    "データ分析基盤構築", "SAP導入支援", "クラウド移行プロジェクト",
    "APIゲートウェイ開発", "リアルタイム決済システム", "IoTデータ収集基盤",
    "音声認識AI開発", "画像解析システム", "ローコード業務アプリ",
    "デジタルツイン構築", "スマートファクトリー", "ヘルスケアアプリ",
    "フィンテックAPI連携", "物流最適化システム",
]

PROJECT_COLORS = [
    "#6366f1", "#8b5cf6", "#ec4899", "#f59e0b", "#10b981",
    "#3b82f6", "#ef4444", "#14b8a6", "#f97316", "#84cc16",
    "#06b6d4", "#a855f7", "#e11d48", "#0ea5e9", "#22c55e",
    "#eab308", "#64748b", "#dc2626", "#7c3aed", "#059669",
]

ASSIGNMENT_STATUSES = ["DRAFT", "PENDING", "APPROVED", "REJECTED", "COMPLETED", "CANCELLED"]
STATUS_WEIGHTS = [0.1, 0.15, 0.5, 0.05, 0.15, 0.05]


async def run_seed():
    async with AsyncSessionLocal() as db:
        # 既存データチェック
        result = await db.execute(select(User).limit(1))
        if result.scalar_one_or_none():
            print("シードデータ既存のためスキップ")
            return

        print("デモデータ投入開始...")

        # 部署
        dept_map = {}
        for name, code in DEPARTMENTS:
            d = Department(id=str(uuid.uuid4()), name=name, code=code, state_version=1)
            db.add(d)
            dept_map[code] = d.id
        await db.flush()

        # スキル
        skill_map = {}
        for name, category in SKILLS_DATA:
            s = Skill(id=str(uuid.uuid4()), name=name, category=category)
            db.add(s)
            skill_map[name] = s.id
        await db.flush()

        # 管理者ユーザー（パスワードはポリシーに合わせ大文字・小文字・数字を含む）
        admin = User(
            id=str(uuid.uuid4()),
            email="admin@vnext.vn",
            name="管理者 太郎",
            name_kana="カンリシャ タロウ",
            role="ADMIN",
            department_id=dept_map["PMO"],
            employee_type="EMPLOYEE",
            monthly_cost=800000,
            hourly_rate=5000,
            capacity_hours_per_day=8.0,
            is_active=True,
            password_hash=hash_password("Admin1234!"),
            state_version=1,
        )
        db.add(admin)

        pm_user = User(
            id=str(uuid.uuid4()),
            email="pm@vnext.vn",
            name="山田 PM",
            name_kana="ヤマダ ピーエム",
            role="PM",
            department_id=dept_map["PMO"],
            employee_type="EMPLOYEE",
            monthly_cost=650000,
            hourly_rate=4000,
            capacity_hours_per_day=8.0,
            is_active=True,
            password_hash=hash_password("Pm123456!"),
            state_version=1,
        )
        db.add(pm_user)

        member_user = User(
            id=str(uuid.uuid4()),
            email="member@vnext.vn",
            name="田中 メンバー",
            name_kana="タナカ メンバー",
            role="MEMBER",
            department_id=dept_map["DEV"],
            employee_type="EMPLOYEE",
            monthly_cost=450000,
            hourly_rate=2800,
            capacity_hours_per_day=8.0,
            is_active=True,
            password_hash=hash_password("Member123!"),
            state_version=1,
        )
        db.add(member_user)
        await db.flush()

        # 一般メンバー 32名
        member_ids = [admin.id, pm_user.id, member_user.id]
        dept_codes = list(dept_map.keys())
        emp_types = ["EMPLOYEE", "EMPLOYEE", "EMPLOYEE", "BP"]

        for i, (name, kana) in enumerate(MEMBER_NAMES[:32]):
            dept_code = rng.choice(dept_codes)
            emp_type = rng.choice(emp_types)
            is_bp = emp_type == "BP"
            contract_end = None
            if is_bp:
                contract_end = date.today() + timedelta(days=rng.randint(10, 180))

            hourly = rng.randint(2000, 6000) // 100 * 100
            u = User(
                id=str(uuid.uuid4()),
                email=f"user{i+1:02d}@vnext.vn",
                name=name,
                name_kana=kana,
                role="MEMBER",
                department_id=dept_map[dept_code],
                employee_type=emp_type,
                monthly_cost=hourly * 160,
                hourly_rate=hourly,
                capacity_hours_per_day=8.0,
                is_active=True,
                contract_end_date=contract_end,
                password_hash=hash_password("Demo1234!"),
                state_version=1,
            )
            db.add(u)
            member_ids.append(u.id)
        await db.flush()

        # スキル割り当て
        all_skill_names = list(skill_map.keys())
        for uid in member_ids:
            skills_for_member = rng.sample(all_skill_names, rng.randint(2, 6))
            for sname in skills_for_member:
                us = UserSkill(
                    id=str(uuid.uuid4()),
                    user_id=uid,
                    skill_id=skill_map[sname],
                    level=rng.randint(2, 5),
                )
                db.add(us)
        await db.flush()

        # クライアント
        client_ids = []
        for name, code in CLIENT_NAMES:
            c = Client(
                id=str(uuid.uuid4()),
                name=name,
                code=code,
                contact_name=rng.choice([n for n, _ in MEMBER_NAMES[:10]]),
                contact_email=f"contact@{code.lower()}.co.jp",
                is_active=True,
                state_version=1,
            )
            db.add(c)
            client_ids.append(c.id)
        await db.flush()

        # プロジェクト
        project_ids = []
        statuses = ["ACTIVE", "ACTIVE", "ACTIVE", "PLANNING", "COMPLETED"]
        for i, pname in enumerate(PROJECT_NAMES):
            start = date.today() - timedelta(days=rng.randint(0, 180))
            end = start + timedelta(days=rng.randint(60, 365))
            p = Project(
                id=str(uuid.uuid4()),
                name=pname,
                code=f"PRJ{i+1:03d}",
                client_id=rng.choice(client_ids),
                pm_user_id=pm_user.id,
                status=rng.choice(statuses),
                start_date=start,
                end_date=end,
                contract_amount=rng.randint(500, 5000) * 10000,
                color=PROJECT_COLORS[i % len(PROJECT_COLORS)],
                description=f"{pname}の開発プロジェクト",
                state_version=1,
            )
            db.add(p)
            project_ids.append(p.id)
        await db.flush()

        # アサイン (100件以上) - 重複しないよう (user_id, project_id) のペアを管理
        assignment_ids = []
        today = date.today()
        used_assign_pairs: set = set()
        assign_count = 0
        attempts = 0
        while assign_count < 120 and attempts < 600:
            attempts += 1
            uid = rng.choice(member_ids)
            pid = rng.choice(project_ids)
            pair = (uid, pid)
            if pair in used_assign_pairs:
                continue
            used_assign_pairs.add(pair)

            start = today - timedelta(days=rng.randint(-60, 120))
            end = start + timedelta(days=rng.randint(14, 90))
            alloc = rng.choice([50.0, 75.0, 100.0, 100.0, 120.0])
            status = rng.choices(ASSIGNMENT_STATUSES, weights=STATUS_WEIGHTS)[0]

            a = Assignment(
                id=str(uuid.uuid4()),
                user_id=uid,
                project_id=pid,
                start_date=start,
                end_date=end,
                allocation_pct=alloc,
                status=status,
                is_simulated=rng.random() < 0.1,
                note=f"アサイン {assign_count+1}",
                requested_by=pm_user.id,
                approved_by=admin.id if status in ("APPROVED", "COMPLETED") else None,
                approved_at=datetime.now(timezone.utc) if status in ("APPROVED", "COMPLETED") else None,
                state_version=1,
            )
            db.add(a)
            assignment_ids.append(a.id)
            assign_count += 1
        await db.flush()

        # 工数ログ (100件以上) - (user_id, project_id, work_date) の一意制約を守る
        used_wl_keys: set = set()
        wl_count = 0
        attempts = 0
        while wl_count < 150 and attempts < 750:
            attempts += 1
            work_dt = today - timedelta(days=rng.randint(0, 180))
            # 土日を避ける
            while work_dt.weekday() >= 5:
                work_dt -= timedelta(days=1)
            uid = rng.choice(member_ids)
            pid = rng.choice(project_ids)
            key = (uid, pid, work_dt)
            if key in used_wl_keys:
                continue
            used_wl_keys.add(key)

            hours = rng.choice([4.0, 6.0, 8.0, 8.0, 8.0])
            wl = WorkLog(
                id=str(uuid.uuid4()),
                user_id=uid,
                project_id=pid,
                work_date=work_dt,
                hours=hours,
                description=f"開発作業 {wl_count+1}",
            )
            db.add(wl)
            wl_count += 1

        # 通知
        notif_messages = [
            ("過稼働アラート", "田中 太郎 の稼働率が 125% です", "ALERT"),
            ("アサイン承認依頼", "V-Brain 生成AI基盤 へのアサインが申請されました", "INFO"),
            ("BP契約終了", "Le Van C の契約が30日以内に終了します", "WARNING"),
            ("アサイン承認完了", "ECサイトリニューアル へのアサインが承認されました", "SUCCESS"),
            ("工数未入力", "今週の工数が未入力です", "WARNING"),
        ]
        for uid in member_ids[:5]:
            for title, msg, cat in notif_messages:
                db.add(Notification(
                    id=str(uuid.uuid4()),
                    user_id=uid,
                    title=title,
                    message=msg,
                    category=cat,
                    is_read=rng.random() < 0.3,
                ))

        await db.commit()
        print("デモデータ投入完了")
        print("ログインアカウント:")
        print("  ADMIN:  admin@vnext.vn  / Admin1234!")
        print("  PM:     pm@vnext.vn     / Pm123456!")
        print("  MEMBER: member@vnext.vn / Member123!")
