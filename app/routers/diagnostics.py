import json
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Response
from app.database import get_db
from app.services.diagnostic_pdf_generator import generate_diagnostic_pdf, FACT_QUESTIONS
from app.services.diagnostic_flow_pdf import DEFAULT_PROCESS_NODES

router = APIRouter(tags=["Diagnóstico Operativo MiPymes (15 min)"])

_DDL_TABLE = """
CREATE TABLE IF NOT EXISTS operational_diagnostics (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    contact_name VARCHAR(255),
    sector VARCHAR(120),
    employees_range VARCHAR(60),
    current_tools TEXT,
    scores_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    manual_hours_week NUMERIC(6,1) DEFAULT 0,
    maturity_score INTEGER DEFAULT 0,
    primary_bottleneck VARCHAR(255),
    recommended_product VARCHAR(255),
    notes TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
"""


def _ensure_table(cur) -> None:
    cur.execute(_DDL_TABLE)


def _evaluate_diagnostic(scores: Dict[str, Any]) -> tuple[int, str, str]:
    answers = {qkey: max(0, min(2, int(scores.get(qkey) if qkey in scores else 0))) for qkey, _, _ in FACT_QUESTIONS}
    total_pts = sum(answers.values())
    max_pts = len(FACT_QUESTIONS) * 2
    maturity_pct = int(round((total_pts / max_pts) * 100))

    meta_map = {qkey: f"{area}: {desc}" for qkey, area, desc in FACT_QUESTIONS}
    worst_key = min(answers, key=lambda k: answers[k])
    bottleneck = meta_map[worst_key]

    if answers["q_campo"] == 0 or answers["q_inventario"] == 0 or maturity_pct < 40:
        product = "Producto 3 — Extensión Operativa a Medida (SaaS Gestionado: Setup + Mensualidad)"
    elif answers["q_gerencia"] == 0 and answers["q_doble_dig"] >= 1:
        product = "Producto 2 — Cabina Gerencial en Tiempo Real (Pago Único)"
    else:
        product = "Producto 1 — Conector Rápido de Automatización (Quick-Win Pago Único)"
    return maturity_pct, bottleneck, product


@router.get("/v1/sgsst/commercial/diagnostics")
@router.get("/sgsst/commercial/diagnostics")
@router.get("/v1/commercial/diagnostics")
def list_diagnostics():
    with get_db() as db:
        with db.cursor() as cur:
            _ensure_table(cur)
            db.commit()
            cur.execute("SELECT * FROM operational_diagnostics ORDER BY id DESC LIMIT 100;")
            return [dict(r) for r in cur.fetchall()]


@router.post("/v1/sgsst/commercial/diagnostics")
@router.post("/sgsst/commercial/diagnostics")
@router.post("/v1/commercial/diagnostics")
def create_diagnostic(payload: Dict[str, Any]):
    company = (payload.get("company_name") or "").strip()
    if not company:
        raise HTTPException(status_code=400, detail="Debe ingresar el nombre de la empresa.")

    scores = dict(payload.get("scores") or {})
    scores["_hourly_cost_cop"] = float(payload.get("hourly_cost_cop") or 18000)
    scores["_monthly_leak_cop"] = float(payload.get("monthly_leak_cop") or 0)
    scores["_process_nodes"] = payload.get("process_nodes") or DEFAULT_PROCESS_NODES
    maturity_pct, bottleneck, product = _evaluate_diagnostic(scores)

    with get_db() as db:
        with db.cursor() as cur:
            _ensure_table(cur)
            cur.execute(
                """
                INSERT INTO operational_diagnostics (
                    company_name, contact_name, sector, employees_range, current_tools,
                    scores_json, manual_hours_week, maturity_score, primary_bottleneck,
                    recommended_product, notes
                ) VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s, %s, %s)
                RETURNING *;
                """,
                (
                    company,
                    payload.get("contact_name") or "",
                    payload.get("sector") or "MiPyme",
                    payload.get("employees_range") or "5-20",
                    payload.get("current_tools") or "",
                    json.dumps(scores),
                    float(payload.get("manual_hours_week") or 0),
                    maturity_pct,
                    bottleneck,
                    product,
                    payload.get("notes") or "",
                ),
            )
            row = dict(cur.fetchone())
            db.commit()
            return row


@router.get("/v1/sgsst/commercial/diagnostics/{diag_id}/pdf")
@router.get("/sgsst/commercial/diagnostics/{diag_id}/pdf")
@router.get("/v1/commercial/diagnostics/{diag_id}/pdf")
def download_diagnostic_pdf(diag_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            _ensure_table(cur)
            cur.execute("SELECT * FROM operational_diagnostics WHERE id = %s;", (diag_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Diagnóstico no encontrado.")
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            pdf_bytes = generate_diagnostic_pdf(dict(row), cfg)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Diagnostico_Operativo_{diag_id:03d}.pdf"},
            )
