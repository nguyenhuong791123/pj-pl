use chrono::{NaiveDate, Duration};
use pyo3::prelude::*;
use pyo3::exceptions::{PyValueError, PyRuntimeError};
use std::collections::HashMap;

/// メンバーのアサイン情報
#[derive(Debug, Clone)]
struct Assignment {
    member_id: String,
    project_id: String,
    start_date: NaiveDate,
    end_date: NaiveDate,
    allocation_pct: f64,  // 0.0 - 100.0
    is_confirmed: bool,
}

/// メンバー情報
#[derive(Debug, Clone)]
struct Member {
    id: String,
    name: String,
    skills: Vec<String>,
    capacity_hours_per_day: f64,
}

/// プロジェクト情報
#[derive(Debug, Clone)]
struct Project {
    id: String,
    name: String,
    color: String,
}

fn parse_date(s: &str, field: &str) -> PyResult<NaiveDate> {
    NaiveDate::parse_from_str(s, "%Y-%m-%d")
        .map_err(|e| PyValueError::new_err(format!("日付パースエラー ({}): {} - {}", field, s, e)))
}

fn parse_assignments(assignments: Vec<&PyAny>) -> PyResult<Vec<Assignment>> {
    let mut result = Vec::new();
    for a in assignments {
        let member_id: String = a.get_item("member_id")?.extract()?;
        let project_id: String = a.get_item("project_id")?.extract()?;
        let start_str: String = a.get_item("start_date")?.extract()?;
        let end_str: String = a.get_item("end_date")?.extract()?;
        let allocation_pct: f64 = a.get_item("allocation_pct")?.extract()?;
        let is_confirmed: bool = a.get_item("is_confirmed").and_then(|v| v.extract()).unwrap_or(true);

        let start_date = parse_date(&start_str, "start_date")?;
        let end_date = parse_date(&end_str, "end_date")?;

        if start_date > end_date {
            return Err(PyValueError::new_err(format!(
                "start_date ({}) が end_date ({}) より後です",
                start_str, end_str
            )));
        }
        if allocation_pct < 0.0 || allocation_pct > 200.0 {
            return Err(PyValueError::new_err(format!(
                "allocation_pct ({}) は 0〜200 の範囲で指定してください",
                allocation_pct
            )));
        }

        result.push(Assignment {
            member_id,
            project_id,
            start_date,
            end_date,
            allocation_pct,
            is_confirmed,
        });
    }
    Ok(result)
}

fn parse_members(members: Vec<&PyAny>) -> PyResult<Vec<Member>> {
    let mut result = Vec::new();
    for m in members {
        let id: String = m.get_item("id")?.extract()?;
        let name: String = m.get_item("name")?.extract()?;
        let skills: Vec<String> = m
            .get_item("skills")
            .and_then(|v| v.extract())
            .unwrap_or_default();
        let capacity_hours_per_day: f64 = m
            .get_item("capacity_hours_per_day")
            .and_then(|v| v.extract())
            .unwrap_or(8.0);

        result.push(Member { id, name, skills, capacity_hours_per_day });
    }
    Ok(result)
}

/// メンバー全員の稼働率を日次で一括計算する
/// Python から asyncio.to_thread 経由で呼ぶ (GIL 解放)
#[pyfunction]
fn calculate_utilization_bulk(
    py: Python<'_>,
    assignments: Vec<&PyAny>,
    members: Vec<&PyAny>,
    start_date: &str,
    end_date: &str,
) -> PyResult<Vec<PyObject>> {
    let assignments = parse_assignments(assignments)?;
    let members = parse_members(members)?;
    let start = parse_date(start_date, "start_date")?;
    let end = parse_date(end_date, "end_date")?;

    if start > end {
        return Err(PyValueError::new_err("start_date が end_date より後です"));
    }

    // GIL を解放して計算
    let result_data: Vec<(String, String, f64, f64)> = py.allow_threads(|| {
        let mut results = Vec::new();
        let member_capacity: HashMap<String, f64> = members
            .iter()
            .map(|m| (m.id.clone(), m.capacity_hours_per_day))
            .collect();

        let mut date = start;
        while date <= end {
            // 土日はスキップ（稼働日のみ計算）
            let weekday = date.weekday();
            if weekday == chrono::Weekday::Sat || weekday == chrono::Weekday::Sun {
                date += Duration::days(1);
                continue;
            }

            // この日にアクティブなアサインをメンバー別に集計
            let mut member_total_pct: HashMap<String, f64> = HashMap::new();
            for a in &assignments {
                if date >= a.start_date && date <= a.end_date {
                    *member_total_pct.entry(a.member_id.clone()).or_insert(0.0) += a.allocation_pct;
                }
            }

            for member in &members {
                let total_pct = member_total_pct.get(&member.id).copied().unwrap_or(0.0);
                let capacity = member_capacity.get(&member.id).copied().unwrap_or(8.0);
                let total_hours = capacity * total_pct / 100.0;
                results.push((
                    member.id.clone(),
                    date.format("%Y-%m-%d").to_string(),
                    total_pct,
                    total_hours,
                ));
            }

            date += Duration::days(1);
        }
        results
    });

    // Python オブジェクトに変換
    let py_results = result_data
        .into_iter()
        .map(|(member_id, date, utilization_pct, total_hours)| {
            let dict = pyo3::types::PyDict::new(py);
            dict.set_item("member_id", member_id).unwrap();
            dict.set_item("date", date).unwrap();
            dict.set_item("utilization_pct", utilization_pct).unwrap();
            dict.set_item("total_hours", total_hours).unwrap();
            dict.to_object(py)
        })
        .collect();

    Ok(py_results)
}

/// 空きリソース検索・スキルマッチング
#[pyfunction]
fn search_available_resources(
    py: Python<'_>,
    members: Vec<&PyAny>,
    assignments: Vec<&PyAny>,
    required_skills: Vec<String>,
    start_date: &str,
    end_date: &str,
    max_utilization: f64,
) -> PyResult<Vec<PyObject>> {
    if max_utilization < 0.0 || max_utilization > 200.0 {
        return Err(PyValueError::new_err(
            "max_utilization は 0〜200 の範囲で指定してください",
        ));
    }

    let members = parse_members(members)?;
    let assignments = parse_assignments(assignments)?;
    let start = parse_date(start_date, "start_date")?;
    let end = parse_date(end_date, "end_date")?;

    let result_data: Vec<(String, String, f64, f64, Vec<String>)> = py.allow_threads(|| {
        let mut results = Vec::new();

        // 期間中の稼働日数
        let mut business_days = 0;
        let mut d = start;
        while d <= end {
            let wd = d.weekday();
            if wd != chrono::Weekday::Sat && wd != chrono::Weekday::Sun {
                business_days += 1;
            }
            d += Duration::days(1);
        }

        for member in &members {
            // スキルマッチング
            let matched_skills: Vec<String> = required_skills
                .iter()
                .filter(|s| member.skills.contains(s))
                .cloned()
                .collect();

            if !required_skills.is_empty() && matched_skills.is_empty() {
                continue;
            }

            // 期間中の平均稼働率計算
            let mut total_pct_sum = 0.0;
            let mut counted_days = 0;
            let mut d = start;
            while d <= end {
                let wd = d.weekday();
                if wd == chrono::Weekday::Sat || wd == chrono::Weekday::Sun {
                    d += Duration::days(1);
                    continue;
                }

                let day_pct: f64 = assignments
                    .iter()
                    .filter(|a| a.member_id == member.id && d >= a.start_date && d <= a.end_date)
                    .map(|a| a.allocation_pct)
                    .sum();

                total_pct_sum += day_pct;
                counted_days += 1;
                d += Duration::days(1);
            }

            let avg_utilization = if counted_days > 0 {
                total_pct_sum / counted_days as f64
            } else {
                0.0
            };

            if avg_utilization <= max_utilization {
                let available_hours =
                    member.capacity_hours_per_day * business_days as f64 * (1.0 - avg_utilization / 100.0);
                results.push((
                    member.id.clone(),
                    member.name.clone(),
                    available_hours.max(0.0),
                    avg_utilization,
                    matched_skills,
                ));
            }
        }

        // 空き時間の多い順にソート
        results.sort_by(|a, b| b.2.partial_cmp(&a.2).unwrap_or(std::cmp::Ordering::Equal));
        results
    });

    let py_results = result_data
        .into_iter()
        .map(|(member_id, name, available_hours, utilization_pct, matched_skills)| {
            let dict = pyo3::types::PyDict::new(py);
            dict.set_item("member_id", member_id).unwrap();
            dict.set_item("name", name).unwrap();
            dict.set_item("available_hours", available_hours).unwrap();
            dict.set_item("utilization_pct", utilization_pct).unwrap();
            dict.set_item("matched_skills", matched_skills).unwrap();
            dict.to_object(py)
        })
        .collect();

    Ok(py_results)
}

/// ガントチャートデータ生成
#[pyfunction]
fn build_gantt_data(
    py: Python<'_>,
    assignments: Vec<&PyAny>,
    members: Vec<&PyAny>,
    projects: Vec<&PyAny>,
    start_date: &str,
    end_date: &str,
) -> PyResult<PyObject> {
    let assignments = parse_assignments(assignments)?;
    let members = parse_members(members)?;
    let start = parse_date(start_date, "start_date")?;
    let end = parse_date(end_date, "end_date")?;

    // プロジェクト情報をパース
    let mut projects_map: HashMap<String, Project> = HashMap::new();
    for p in projects {
        let id: String = p.get_item("id")?.extract()?;
        let name: String = p.get_item("name")?.extract()?;
        let color: String = p
            .get_item("color")
            .and_then(|v| v.extract())
            .unwrap_or_else(|_| "#6366f1".to_string());
        projects_map.insert(id.clone(), Project { id, name, color });
    }

    let result_data: Vec<serde_json::Value> = py.allow_threads(|| {
        let mut rows = Vec::new();

        for member in &members {
            // このメンバーのアサインを取得
            let member_assignments: Vec<&Assignment> = assignments
                .iter()
                .filter(|a| a.member_id == member.id)
                .filter(|a| a.start_date <= end && a.end_date >= start)
                .collect();

            let bars: Vec<serde_json::Value> = member_assignments
                .iter()
                .map(|a| {
                    let project = projects_map.get(&a.project_id);
                    let clip_start = a.start_date.max(start);
                    let clip_end = a.end_date.min(end);
                    let total_days = (end - start).num_days() + 1;
                    let bar_start = (clip_start - start).num_days();
                    let bar_len = (clip_end - clip_start).num_days() + 1;

                    serde_json::json!({
                        "assignment_id": format!("{}-{}", a.member_id, a.project_id),
                        "project_id": a.project_id,
                        "project_name": project.map(|p| p.name.clone()).unwrap_or_else(|| "不明".to_string()),
                        "color": project.map(|p| p.color.clone()).unwrap_or_else(|| "#6366f1".to_string()),
                        "start_date": clip_start.format("%Y-%m-%d").to_string(),
                        "end_date": clip_end.format("%Y-%m-%d").to_string(),
                        "allocation_pct": a.allocation_pct,
                        "is_confirmed": a.is_confirmed,
                        "offset_pct": (bar_start as f64 / total_days as f64 * 100.0),
                        "width_pct": (bar_len as f64 / total_days as f64 * 100.0),
                    })
                })
                .collect();

            rows.push(serde_json::json!({
                "member_id": member.id,
                "member_name": member.name,
                "bars": bars,
            }));
        }

        // 月ごとのタイムラインラベル生成
        let mut time_range = Vec::new();
        let mut d = start;
        let mut current_month = "";
        let mut prev_month = String::new();
        while d <= end {
            let month_str = d.format("%Y-%m").to_string();
            if month_str != prev_month {
                time_range.push(serde_json::json!({
                    "label": d.format("%Y年%m月").to_string(),
                    "date": d.format("%Y-%m-%d").to_string(),
                }));
                prev_month = month_str;
            }
            d += Duration::days(1);
        }
        let _ = current_month;

        vec![serde_json::json!({
            "rows": rows,
            "time_range": time_range,
        })]
    });

    let result = result_data.into_iter().next().unwrap_or(serde_json::json!({"rows": [], "time_range": []}));
    let result_str = serde_json::to_string(&result)
        .map_err(|e| PyRuntimeError::new_err(format!("JSON シリアライズエラー: {}", e)))?;

    let json_module = py.import("json")?;
    let py_obj = json_module.call_method1("loads", (result_str,))?;
    Ok(py_obj.to_object(py))
}

#[pymodule]
fn resource_core(_py: Python<'_>, m: &PyModule) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(calculate_utilization_bulk, m)?)?;
    m.add_function(wrap_pyfunction!(search_available_resources, m)?)?;
    m.add_function(wrap_pyfunction!(build_gantt_data, m)?)?;
    Ok(())
}