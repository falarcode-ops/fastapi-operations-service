import json
from typing import Any, Dict, List, Tuple
from fastapi import APIRouter, HTTPException, Response
from app.database import get_db
from app.services.diagnostic_catalog import get_fields, get_sector, list_sectors
from app.services.diagnostic_flow_pdf import DEFAULT_PROCESS_NODES
from app.services.diagnostic_pdf_generator import generate_diagnostic_pdf
from app.services.diagnostic_roi_calculator import compute_chaos_roi, infer_process_nodes

router = APIRouter(tags=["Diagnóstico Operativo MiPymes (15 min)"])

PRODUCT_NAMES = {
    "P1": "Producto 1 — Conector Rápido de Automatización (Quick-Win Pago Único)",
    "P2": "Producto 2 — Cabina Gerencial en Tiempo Real (Pago Único)",
    "P3": "Producto 3 — Extensión Operativa a Medida (SaaS Gestionado: Setup + Mensualidad)",
}
PRODUCT_PRIORITY = ["P3", "P2", "P1"]

_DDL_TABLE = """
CREATE TABLE IF NOT EXISTS operational_diagnostics (
    id SERIAL PRIMARY KEY,
    company_name VARCHAR(255) NOT NULL,
    contact_name VARCHAR(255),
    sector VARCHAR(255),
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
    cur.execute("ALTER TABLE operational_diagnostics ALTER COLUMN sector TYPE VARCHAR(255);")


def _evaluate(sector: Dict[str, Any], answers: Dict[str, Any]) -> Tuple[int, str, str, List[Dict[str, Any]]]:
    """Calcula madurez, brecha principal, producto recomendado e instantánea de auditoría del rubro."""
    audit: List[Dict[str, Any]] = []
    gaps = {"P1": 0, "P2": 0, "P3": 0}
    total = max_pts = 0
    worst = None
    for q in sector["questions"]:
        weight = int(q.get("weight", 1))
        value = max(0, min(2, int(answers.get(q["id"], 0))))
        option = next((o for o in q["options"] if o["value"] == value), q["options"][-1])
        audit.append({
            "id": q["id"], "area": q["area"], "short": q["short"], "value": value,
            "answer": option["label"], "answer_short": option["short"], "module": q["module"],
        })
        total += value * weight
        max_pts += 2 * weight
        gaps[q["product_hint"]] += (2 - value) * weight
        if worst is None or value < worst[0]:
            worst = (value, q)
    maturity = int(round(total / max_pts * 100)) if max_pts else 0
    bottleneck = f"{worst[1]['area']}: {worst[1]['short']}" if worst else "Sin datos"
    best = max(PRODUCT_PRIORITY, key=lambda k: (gaps[k], -PRODUCT_PRIORITY.index(k)))
    if maturity < 40 and gaps["P3"] > 0:
        best = "P3"
    return maturity, bottleneck, PRODUCT_NAMES[best], audit


@router.get("/v1/sgsst/commercial/diagnostics/catalog")
@router.get("/sgsst/commercial/diagnostics/catalog")
@router.get("/v1/commercial/diagnostics/catalog")
def diagnostics_catalog():
    return {"sectors": list_sectors(), "fields": get_fields()}


@router.get("/v1/sgsst/commercial/diagnostics/catalog/{sector_id}")
@router.get("/sgsst/commercial/diagnostics/catalog/{sector_id}")
@router.get("/v1/commercial/diagnostics/catalog/{sector_id}")
def diagnostics_catalog_sector(sector_id: str):
    sector = get_sector(sector_id)
    if not sector:
        raise HTTPException(status_code=404, detail="Rubro no encontrado en el catálogo.")
    return sector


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
    sector = get_sector(payload.get("sector_id") or "")
    if not sector:
        raise HTTPException(status_code=400, detail="Debe seleccionar un rubro válido.")

    answers = payload.get("answers") or {}
    maturity_pct, bottleneck, product, audit = _evaluate(sector, answers)
    roi = compute_chaos_roi(payload, maturity_pct=maturity_pct)
    raw_nodes = payload.get("process_nodes") or sector["nodes"] or DEFAULT_PROCESS_NODES
    clean_nodes = infer_process_nodes(raw_nodes, payload.get("current_tools") or "", audit)
    scores = {
        "answers": answers,
        "_sector_id": sector["id"],
        "_audit": audit,
        "_hourly_cost_cop": roi["hourly_cost_cop"],
        "_monthly_leak_cop": roi["monthly_leak_cop"],
        "_rework_cost_month": roi["rework_cost_month"],
        "_total_chaos_cost_month": roi["total_chaos_cost_month"],
        "_roi_model": roi,
        "_process_nodes": clean_nodes,
    }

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
                    sector["label"],
                    roi["employees_range"] or payload.get("employees_range") or "",
                    payload.get("current_tools") or "",
                    json.dumps(scores),
                    roi["manual_hours_week"],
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
