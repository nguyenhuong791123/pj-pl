"""スキーマ・バリデーションのユニットテスト"""
import pytest
from pydantic import ValidationError

from app.schemas.user import UserCreate, UserUpdate
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.schemas.assignment import AssignmentCreate, AssignmentUpdate, WorkLogCreate
from datetime import date, timedelta


class TestUserCreate:
    def test_valid_user(self):
        u = UserCreate(
            email="test@example.com",
            name="田中太郎",
            role="MEMBER",
            employee_type="EMPLOYEE",
            capacity_hours_per_day=8.0,
            password="Valid1234!",
        )
        assert u.email == "test@example.com"

    def test_invalid_email(self):
        with pytest.raises(ValidationError):
            UserCreate(email="not-an-email", name="x", role="MEMBER", employee_type="EMPLOYEE", capacity_hours_per_day=8.0)

    def test_invalid_role(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x", role="GOD", employee_type="EMPLOYEE", capacity_hours_per_day=8.0)

    def test_invalid_employee_type(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x", role="MEMBER", employee_type="CONTRACTOR", capacity_hours_per_day=8.0)

    def test_password_too_short(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x", role="MEMBER", employee_type="EMPLOYEE", capacity_hours_per_day=8.0, password="Ab1")

    def test_password_no_uppercase(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x", role="MEMBER", employee_type="EMPLOYEE", capacity_hours_per_day=8.0, password="lowercase1!")

    def test_password_no_number(self):
        with pytest.raises(ValidationError):
            UserCreate(email="a@b.com", name="x", role="MEMBER", employee_type="EMPLOYEE", capacity_hours_per_day=8.0, password="NoNumbers!")

    def test_password_none_allowed(self):
        u = UserCreate(email="a@b.com", name="x", role="MEMBER", employee_type="EMPLOYEE", capacity_hours_per_day=8.0, password=None)
        assert u.password is None


class TestProjectCreate:
    def test_valid_project(self):
        p = ProjectCreate(name="プロジェクト", code="P001", client_id="cid", status="ACTIVE")
        assert p.status == "ACTIVE"

    def test_invalid_status(self):
        with pytest.raises(ValidationError):
            ProjectCreate(name="x", code="P002", client_id="cid", status="WRONG")

    def test_negative_contract_amount(self):
        with pytest.raises(ValidationError):
            ProjectCreate(name="x", code="P003", client_id="cid", status="ACTIVE", contract_amount=-1)

    def test_zero_contract_amount_ok(self):
        p = ProjectCreate(name="x", code="P004", client_id="cid", status="ACTIVE", contract_amount=0)
        assert p.contract_amount == 0


class TestAssignmentCreate:
    def test_valid_assignment(self):
        today = date.today()
        a = AssignmentCreate(
            user_id="uid",
            project_id="pid",
            start_date=today,
            end_date=today + timedelta(days=10),
            allocation_pct=100.0,
        )
        assert a.allocation_pct == 100.0

    def test_allocation_pct_over_200(self):
        today = date.today()
        with pytest.raises(ValidationError):
            AssignmentCreate(
                user_id="uid",
                project_id="pid",
                start_date=today,
                end_date=today + timedelta(days=10),
                allocation_pct=201.0,
            )

    def test_negative_allocation_pct(self):
        today = date.today()
        with pytest.raises(ValidationError):
            AssignmentCreate(
                user_id="uid",
                project_id="pid",
                start_date=today,
                end_date=today + timedelta(days=10),
                allocation_pct=-1.0,
            )

    def test_end_before_start(self):
        today = date.today()
        with pytest.raises(ValidationError):
            AssignmentCreate(
                user_id="uid",
                project_id="pid",
                start_date=today,
                end_date=today - timedelta(days=1),
                allocation_pct=100.0,
            )


class TestWorkLogCreate:
    def test_valid_work_log(self):
        wl = WorkLogCreate(user_id="uid", project_id="pid", work_date=date.today(), hours=8.0)
        assert wl.hours == 8.0

    def test_hours_zero_invalid(self):
        with pytest.raises(ValidationError):
            WorkLogCreate(user_id="uid", project_id="pid", work_date=date.today(), hours=0.0)

    def test_hours_over_24_invalid(self):
        with pytest.raises(ValidationError):
            WorkLogCreate(user_id="uid", project_id="pid", work_date=date.today(), hours=25.0)

    def test_hours_exactly_24_valid(self):
        wl = WorkLogCreate(user_id="uid", project_id="pid", work_date=date.today(), hours=24.0)
        assert wl.hours == 24.0
