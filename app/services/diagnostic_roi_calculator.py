"""Motor interno de cálculo de Costo Oculto del Caos (Segmentos por rango salarial + COPQ operativo)."""
from typing import Any, Dict, List

MONTHLY_WORK_HOURS = 188.0
WORK_DAYS_MONTH = 21.67
WORK_DAYS_WEEK = 5.0
PAYROLL_BURDEN_FACTOR = 1.52
CONTRACTOR_FACTOR = 1.0
DEFAULT_ROLE = "Operativo / Auxiliar"

SALARY_BRACKETS: Dict[str, Dict[str, Any]] = {
    "smlv_1_2": {"label": "Menos de $3M / mes (1–2 SMLV)", "midpoint": 2100000.0},
    "smlv_2_4": {"label": "$3M a $6M / mes (2–4 SMLV)", "midpoint": 4200000.0},
    "smlv_4_7": {"label": "$6M a $10M / mes (4–7 SMLV)", "midpoint": 7800000.0},
    "smlv_7_plus": {"label": "Más de $10M / mes (+7 SMLV)", "midpoint": 12500000.0},
}

INCIDENT_FREQ_FACTORS: Dict[str, Dict[str, Any]] = {
    "low": {"label": "Casi nunca (0–1 vez/mes)", "factor": 0.03},
    "occasional": {"label": "Ocasional (2–4 veces/mes)", "factor": 0.10},
    "frequent": {"label": "Frecuente (1–2 veces/sem)", "factor": 0.20},
    "daily": {"label": "Constante (casi a diario)", "factor": 0.32},
}

INCIDENT_IMPACT_FACTORS: Dict[str, Dict[str, Any]] = {
    "minor": {"label": "Ajuste interno rápido", "factor": 0.55},
    "moderate": {"label": "Retrasa entregas o involucra varias áreas", "factor": 1.00},
    "severe": {"label": "Desperdicio, devoluciones o pérdida del cliente", "factor": 1.55},
}


def _num(val: Any, default: float = 0.0, low: float = 0.0) -> float:
    try:
        return max(low, float(val if val not in (None, "") else default))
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


def compute_chaos_roi(payload: Dict[str, Any], maturity_pct: float = 40.0) -> Dict[str, Any]:
    """Calcula costos operativos ocultos por rangos salariales e impacto operativo sin pedir facturación."""
    raw_segments = payload.get("work_segments")
    segments: List[Dict[str, Any]] = []
    payroll_capacity = 0.0

    if isinstance(raw_segments, list) and raw_segments:
        for item in raw_segments:
            if not isinstance(item, dict):
                continue
            people = int(_num(item.get("people"), 0, 0))
            bracket_key = str(item.get("salary_bracket") or "").strip()
            bracket = SALARY_BRACKETS.get(bracket_key)
            salary = bracket["midpoint"] if bracket else _num(item.get("monthly_salary_cop"), 0, 0)
            bracket_label = bracket["label"] if bracket else (f"${salary:,.0f} / mes" if salary > 0 else "No especificado")
            daily_h = _num(item.get("daily_hours"), 0, 0)
            if people <= 0 and salary <= 0:
                continue
            people = max(1, people)
            ctype = "contratista" if str(item.get("contract_type") or "").lower() == "contratista" else "nomina"
            factor = CONTRACTOR_FACTOR if ctype == "contratista" else PAYROLL_BURDEN_FACTOR
            seg_capacity = people * salary * factor
            payroll_capacity += seg_capacity
            hourly = round((salary * factor) / MONTHLY_WORK_HOURS, 2) if salary > 0 else 0.0
            h_week = round(people * daily_h * WORK_DAYS_WEEK, 2)
            h_month = round(people * daily_h * WORK_DAYS_MONTH, 2)
            cost_month = round(h_month * hourly, 0)
            segments.append({
                "role": str(item.get("role") or DEFAULT_ROLE).strip()[:48],
                "people": people,
                "salary_bracket": bracket_key or "custom",
                "salary_label": bracket_label,
                "contract_type": ctype,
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
            weighted_hourly = round(sum(s["hourly_cost_cop"] * s["people"] for s in segments) / max(1, total_people), 0)
    else:
        total_people = 0
        hrs_week = round(_num(payload.get("manual_hours_week"), 0, 0), 2)
        hrs_month = round(hrs_week * (WORK_DAYS_MONTH / WORK_DAYS_WEEK), 2)
        weighted_hourly = round(_num(payload.get("hourly_cost_cop"), 18000, 0), 0)
        rework_cost = round(hrs_month * weighted_hourly, 0)

    copq_raw = payload.get("copq")
    if isinstance(copq_raw, dict) and ("incident_frequency" in copq_raw or "incident_impact" in copq_raw):
        freq_key = str(copq_raw.get("incident_frequency") or "occasional")
        imp_key = str(copq_raw.get("incident_impact") or "moderate")
        freq_info = INCIDENT_FREQ_FACTORS.get(freq_key, INCIDENT_FREQ_FACTORS["occasional"])
        imp_info = INCIDENT_IMPACT_FACTORS.get(imp_key, INCIDENT_IMPACT_FACTORS["moderate"])
        mat_clamped = min(100.0, max(0.0, float(maturity_pct)))
        gap_factor = 0.60 + (0.40 * (100.0 - mat_clamped) / 100.0)
        base_cap = payroll_capacity if payroll_capacity > 0 else max(rework_cost * 3.0, 3000000.0)
        leak_cost = round(base_cap * freq_info["factor"] * imp_info["factor"] * gap_factor, 0)
        copq = {
            "mode": "operational_proxy",
            "incident_frequency": freq_key,
            "incident_frequency_label": freq_info["label"],
            "incident_impact": imp_key,
            "incident_impact_label": imp_info["label"],
        }
    else:
        leak_cost = round(_num(payload.get("monthly_leak_cop"), 0, 0), 0)
        copq = {"mode": "legacy"}

    total_chaos = round(rework_cost + leak_cost, 0)
    return {
        "methodology": "non_intrusive_segmented_copq_v2",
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
