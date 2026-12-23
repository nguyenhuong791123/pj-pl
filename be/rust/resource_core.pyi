from typing import Any

def calculate_utilization_bulk(
    assignments: list[dict[str, Any]],
    members: list[dict[str, Any]],
    start_date: str,
    end_date: str,
) -> list[dict[str, Any]]:
    """
    メンバー全員の日次稼働率を一括計算する。
    assignments: [{member_id, project_id, start_date, end_date, allocation_pct, is_confirmed}]
    members: [{id, name, skills, capacity_hours_per_day}]
    戻り値: [{member_id, date, utilization_pct, total_hours}]
    """
    ...

def search_available_resources(
    members: list[dict[str, Any]],
    assignments: list[dict[str, Any]],
    required_skills: list[str],
    start_date: str,
    end_date: str,
    max_utilization: float,
) -> list[dict[str, Any]]:
    """
    空きリソースを検索・スキルマッチングする。
    戻り値: [{member_id, name, available_hours, utilization_pct, matched_skills}]
    """
    ...

def build_gantt_data(
    assignments: list[dict[str, Any]],
    members: list[dict[str, Any]],
    projects: list[dict[str, Any]],
    start_date: str,
    end_date: str,
) -> dict[str, Any]:
    """
    ガントチャート表示用データを生成する。
    戻り値: {rows: [{member_id, member_name, bars: [...]}], time_range: [...]}
    """
    ...