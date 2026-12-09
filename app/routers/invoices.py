from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, Response, Query
from app.database import get_db
from app.services.invoice_pdf_generator import generate_invoice_pdf

router = APIRouter(tags=["Gestión de Cuentas de Cobro & Recaudos CORALIS-PS"])

def _get_system_config(cur) -> Dict[str, Any]:
    cur.execute("SELECT key, value FROM system_config;")
    rows = cur.fetchall()
    return {r["key"]: r["value"] for r in rows}

def _lookup_customer(cur, customer_nit: str) -> Dict[str, Any]:
    if not customer_nit:
        return {}
    cur.execute("SELECT * FROM customers WHERE nit = %s LIMIT 1;", (customer_nit,))
    row = cur.fetchone()
    if row:
        return dict(row)
    cur.execute("SELECT * FROM customers WHERE nit ILIKE %s LIMIT 1;", (f"%{customer_nit}%",))
    row = cur.fetchone()
    return dict(row) if row else {"company_name": f"Cliente NIT {customer_nit}", "nit": customer_nit}

# ── 1. LISTADO DE CUENTAS DE COBRO ──────────────────────────
@router.get("/v1/sgsst/commercial/invoices")
@router.get("/sgsst/commercial/invoices")
@router.get("/v1/commercial/invoices")
def list_invoices(proposal_id: Optional[int] = None, customer_nit: Optional[str] = None):
    with get_db() as db:
        with db.cursor() as cur:
            query = "SELECT * FROM invoices"
            params = []
            conditions = []
            if proposal_id:
                conditions.append("proposal_id = %s")
                params.append(proposal_id)
            if customer_nit:
                conditions.append("customer_nit = %s")
                params.append(customer_nit)
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            query += " ORDER BY id DESC;"
            cur.execute(query, tuple(params))
            rows = cur.fetchall()
            return [dict(r) for r in rows]

# ── 2. EMISIÓN DE NUEVA CUENTA DE COBRO ─────────────────────
@router.post("/v1/sgsst/commercial/invoices")
@router.post("/sgsst/commercial/invoices")
@router.post("/v1/commercial/invoices")
def create_invoice(payload: Dict[str, Any]):
    proposal_id = payload.get("proposal_id")
    if not proposal_id:
        raise HTTPException(status_code=400, detail="Debe especificar proposal_id.")

    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM proposals WHERE id = %s;", (proposal_id,))
            prop = cur.fetchone()
            if not prop:
                raise HTTPException(status_code=404, detail="Propuesta/Contrato no encontrado.")

            customer_nit = prop["customer_nit"]
            cust = _lookup_customer(cur, customer_nit)
            
            # Generar consecutivo oficial CC-2026-XXX
            cur.execute("SELECT COUNT(*) AS total FROM invoices;")
            count = cur.fetchone()["total"] + 1
            inv_number = f"CC-2026-{count:03d}"

            # Resolver montos y conceptos
            inv_type = payload.get("invoice_type", "MONTHLY")
            now = date.today()
            month_name = now.strftime("%B %Y").capitalize()

            if inv_type == "MONTHLY":
                amount = float(payload.get("amount") or 490000.0)
                concept = payload.get("concept") or f"Canon mensual por suscripción a plataforma SaaS HIDRION, soporte técnico e infraestructura en servidor."
                period_label = payload.get("period_label") or f"Mes de {month_name}"
            elif inv_type == "SETUP_INITIAL":
                amount = float(payload.get("amount") or 1400000.0)
                concept = payload.get("concept") or f"Anticipo del 50% por concepto de implantación, parametrización y puesta en marcha de Plataforma SaaS HIDRION."
                period_label = "Fase de Implantación (Setup Inicial)"
            elif inv_type == "SETUP_FINAL":
                amount = float(payload.get("amount") or 1400000.0)
                concept = payload.get("concept") or f"Saldo del 50% contra entrega a satisfacción en producción de Plataforma SaaS HIDRION."
                period_label = "Liquidación y Entrega a Satisfacción"
            else:
                amount = float(payload.get("amount") or 490000.0)
                concept = payload.get("concept") or "Servicios Profesionales de Ingeniería y Consultoría — Plataforma HIDRION"
                period_label = payload.get("period_label") or f"Periodo {month_name}"

            due_days = int(payload.get("due_days") or 8)
            due_date = now + timedelta(days=due_days)

            tax_regime = "Persona Natural No Responsable de IVA (Art. 437 Par. 3 E.T. - Tarifa 0%)"

            cur.execute("""
                INSERT INTO invoices (
                    invoice_number, proposal_id, customer_nit, concept,
                    period_label, amount, tax_regime, issue_date, due_date, status, notes
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'PENDIENTE', %s)
                RETURNING *;
            """, (
                inv_number, proposal_id, customer_nit, concept,
                period_label, amount, tax_regime, now, due_date, payload.get("notes")
            ))
            new_inv = cur.fetchone()
            db.commit()
            return dict(new_inv)

# ── 3. DESCARGA EN PDF DE CUENTA DE COBRO ───────────────────
@router.get("/v1/sgsst/commercial/invoices/{invoice_id}/pdf")
@router.get("/sgsst/commercial/invoices/{invoice_id}/pdf")
@router.get("/v1/commercial/invoices/{invoice_id}/pdf")
def download_invoice_pdf(invoice_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM invoices WHERE id = %s;", (invoice_id,))
            inv = cur.fetchone()
            if not inv:
                raise HTTPException(status_code=404, detail="Cuenta de Cobro no encontrada.")

            cust = _lookup_customer(cur, inv["customer_nit"])
            cfg = _get_system_config(cur)

            # Enriquecer referencia contractual
            cur.execute("SELECT proposal_number FROM proposals WHERE id = %s;", (inv["proposal_id"],))
            p_row = cur.fetchone()
            inv_dict = dict(inv)
            if p_row:
                inv_dict["contract_ref"] = f"CTR-{p_row['proposal_number']}"

            pdf_bytes = generate_invoice_pdf(inv_dict, cust, cfg)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Cuenta_Cobro_{inv['invoice_number']}.pdf"}
            )

# ── 4. ACTUALIZACIÓN DE ESTADO DE CUENTA DE COBRO ────────────
@router.put("/v1/sgsst/commercial/invoices/{invoice_id}/status")
@router.put("/sgsst/commercial/invoices/{invoice_id}/status")
@router.put("/v1/commercial/invoices/{invoice_id}/status")
def update_invoice_status(invoice_id: int, payload: Dict[str, Any]):
    new_status = str(payload.get("status") or "PAGADA").upper().strip()
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT status FROM invoices WHERE id = %s;", (invoice_id,))
            prev = cur.fetchone()
            if not prev:
                raise HTTPException(status_code=404, detail="Cuenta de cobro no encontrada.")
            prev_status = str(prev.get("status") or "").upper().strip()

            cur.execute("UPDATE invoices SET status = %s WHERE id = %s RETURNING *;", (new_status, invoice_id))
            row = cur.fetchone()

            if new_status == "PAGADA" and prev_status != "PAGADA":
                amt = float(row.get("amount") or 0.0)
                cur.execute(
                    """
                    INSERT INTO commercial_logs (customer_nit, interaction_type, summary, observations)
                    VALUES (%s, 'PAGO', %s, %s);
                    """,
                    (
                        row.get("customer_nit") or "N/A",
                        f"Recaudo confirmado: {row.get('invoice_number')} (${amt:,.0f} COP)",
                        f"Concepto: {row.get('concept') or 'Cuenta de Cobro'} | Estado actualizado a PAGADA automáticamente.",
                    ),
                )
            db.commit()
            return dict(row)


# ── 5. ELIMINACIÓN SEGURA DE CUENTA DE COBRO NO PAGADA ───────
@router.delete("/v1/sgsst/commercial/invoices/{invoice_id}")
@router.delete("/sgsst/commercial/invoices/{invoice_id}")
@router.delete("/v1/commercial/invoices/{invoice_id}")
def delete_invoice(invoice_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT id, invoice_number, status FROM invoices WHERE id = %s;", (invoice_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Cuenta de cobro no encontrada.")
            if str(row.get("status") or "").upper() == "PAGADA":
                raise HTTPException(status_code=400, detail="No se puede eliminar una cuenta de cobro ya marcada como PAGADA.")
            cur.execute("DELETE FROM invoices WHERE id = %s;", (invoice_id,))
            db.commit()
            return {"status": "deleted", "id": invoice_id, "invoice_number": row.get("invoice_number")}
