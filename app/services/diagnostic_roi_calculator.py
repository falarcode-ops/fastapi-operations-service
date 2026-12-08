"""Motor científico de cálculo de Costo Oculto del Caos (Ingeniería Industrial + COPQ)."""
from typing import Any, Dict, List

MONTHLY_WORK_HOURS = 188.0
WORK_DAYS_MONTH = 21.67
WORK_DAYS_WEEK = 5.0
PAYROLL_BURDEN_FACTOR = 1.52
CONTRACTOR_FACTOR = 1.0
ERROR_DIRECT_COST_SHARE = 0.35
DEFAULT_ROLE = "Operativo / Auxiliar"


def _num(val: Any, default: float = 0.0, low: float = 0.0) -> float:
    try:
        out = float(val if val not in (None, "") else default)
        return max(low, out)
    except (TypeError, ValueError):
        return default


def derive_employees_range(total_people: int) -> str:
    if total_people <= 0:
        return ""
    if total_people <= 4:
        return "1 a 4 personas"
    if total_people <= 10:
        return "5 a 10 personas"
    if total_people <= 20:
        return "11 a 20 personas"
    if total_people <= 35:
        return "21 a 35 personas"
    return "Más de 35 personas"


def compute_chaos_roi(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Calcula horas repetitivas, valor hora ponderado y fugas COPQ ajustadas por margen."""
    raw_segments = payload.get("work_segments")
    segments: List[Dict[str, Any]] = []
    if isinstance(raw_segments, list) and raw_segments:
        for item in raw_segments:
            if not isinstance(item, dict):
                continue
            people = int(_num(item.get("people"), 0, 0))
            salary = _num(item.get("monthly_salary_cop"), 0, 0)
            daily_h = _num(item.get("daily_hours"), 0, 0)
            if people <= 0 and salary <= 0 and daily_h <= 0:
                continue
            people = max(1, people)
            ctype = "contratista" if str(item.get("contract_type") or "").lower() == "contratista" else "nomina"
            factor = CONTRACTOR_FACTOR if ctype == "contratista" else PAYROLL_BURDEN_FACTOR
            hourly = round((salary * factor) / MONTHLY_WORK_HOURS, 2) if salary > 0 else 0.0
            h_week = round(people * daily_h * WORK_DAYS_WEEK, 2)
            h_month = round(people * daily_h * WORK_DAYS_MONTH, 2)
            cost_month = round(h_month * hourly, 0)
            segments.append({
                "role": str(item.get("role") or DEFAULT_ROLE).strip()[:48],
                "people": people,
                "monthly_salary_cop": round(salary, 0),
                "contract_type": ctype,
                "burden_factor": factor,
                "daily_hours": round(daily_h, 2),
                "hourly_cost_cop": hourly,
                "hours_week": h_week,
                "hours_month": h_month,
                "rework_cost_month": cost_month,
            })

    if segments:
        total_people = sum(s["people"] for s in segments)
        hrs_week = round(sum(s["hours_week"] for s in segments), 2)
        hrs_month = round(sum(s["hours_month"] for s in segments), 2)
        rework_cost = round(sum(s["rework_cost_month"] for s in segments), 0)
        if hrs_month > 0:
            weighted_hourly = round(rework_cost / hrs_month, 0)
        else:
            weighted_hourly = round(
                sum(s["hourly_cost_cop"] * s["people"] for s in segments) / max(1, total_people), 0
            )
    else:
        total_people = 0
        hrs_week = round(_num(payload.get("manual_hours_week"), 0, 0), 2)
        hrs_month = round(hrs_week * (WORK_DAYS_MONTH / WORK_DAYS_WEEK), 2)
        weighted_hourly = round(_num(payload.get("hourly_cost_cop"), 18000, 0), 0)
        rework_cost = round(hrs_month * weighted_hourly, 0)

    copq_raw = payload.get("copq")
    if isinstance(copq_raw, dict) and copq_raw:
        ticket = _num(copq_raw.get("avg_ticket_cop"), 0, 0)
        margin_pct = min(95.0, _num(copq_raw.get("margin_pct"), 35.0, 1.0))
        lost_sales_n = _num(copq_raw.get("lost_sales_count"), 0, 0)
        errors_n = _num(copq_raw.get("rework_errors_count"), 0, 0)
        lost_sales_cost = round(lost_sales_n * ticket * (margin_pct / 100.0), 0)
        unit_err_cost = round(ticket * (1.0 - margin_pct / 100.0) * ERROR_DIRECT_COST_SHARE, 0)
        errors_cost = round(errors_n * unit_err_cost, 0)
        leak_cost = round(lost_sales_cost + errors_cost, 0)
        copq = {
            "avg_ticket_cop": round(ticket, 0),
            "margin_pct": round(margin_pct, 1),
            "lost_sales_count": round(lost_sales_n, 2),
            "rework_errors_count": round(errors_n, 2),
            "lost_sales_cost_month": lost_sales_cost,
            "errors_cost_month": errors_cost,
        }
    else:
        leak_cost = round(_num(payload.get("monthly_leak_cop"), 0, 0), 0)
        copq = {
            "avg_ticket_cop": 0.0,
            "margin_pct": 35.0,
            "lost_sales_count": 0.0,
            "rework_errors_count": 0.0,
            "lost_sales_cost_month": 0.0,
            "errors_cost_month": leak_cost,
        }

    total_chaos = round(rework_cost + leak_cost, 0)
    return {
        "methodology": "segmented_industrial_copq_v1",
        "monthly_work_hours": MONTHLY_WORK_HOURS,
        "work_days_month": WORK_DAYS_MONTH,
        "segments": segments,
        "copq": copq,
        "total_people": total_people,
        "employees_range": payload.get("employees_range") or derive_employees_range(total_people),
        "manual_hours_week": hrs_week,
        "manual_hours_month": hrs_month,
        "hourly_cost_cop": weighted_hourly,
        "rework_cost_month": rework_cost,
        "monthly_leak_cop": leak_cost,
        "total_chaos_cost_month": total_chaos,
    }
