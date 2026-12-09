import json
from datetime import date, datetime
from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, Response
from app.database import get_db
from app.services.pdf_generator import generate_offer_pdf
from app.services.contract_pdf_generator import generate_contract_pdf
from app.services.kickoff_pdf_generator import generate_kickoff_pdf
from app.services.deal_documents_service import load_saved_doc

router = APIRouter(tags=["Gestión de Ofertas & Propuestas CORALIS-PS"])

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

# ── 1. LISTADO DE OFERTAS & PRE-OFERTAS ──────────────────────
@router.get("/v1/sgsst/commercial/offers")
@router.get("/sgsst/commercial/offers")
@router.get("/v1/sgsst/commercial/pre-quotes")
@router.get("/sgsst/commercial/pre-quotes")
def list_offers(customer_nit: Optional[str] = None, request_type: Optional[str] = "FORMAL_INBOUND"):
    with get_db() as db:
        with db.cursor() as cur:
            query = """
                SELECT id, proposal_number, customer_nit, client_name, title, 
                       scope_description, estimated_value, status, created_at, notes, request_type
                FROM proposals
            """
            conditions = []
            params = []
            if customer_nit:
                conditions.append("customer_nit = %s")
                params.append(customer_nit)
            if request_type and request_type != "ALL":
                conditions.append("request_type = %s")
                params.append(request_type)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            query += " ORDER BY created_at DESC;"
            cur.execute(query, params)
            rows = cur.fetchall()

            res = []
            for r in rows:
                impl_price = float(r["estimated_value"] or 0.0)
                monthly_price = 0.0
                # Extraer precios de notas o título si están parametrizados
                if "SUITE" in (r["title"] or ""):
                    impl_price = 2800000.0
                    monthly_price = 490000.0
                
                total_annual = impl_price + (monthly_price * 12)
                res.append({
                    "id": r["id"],
                    "offer_number": r["proposal_number"],
                    "pre_quote_number": r["proposal_number"],
                    "customer_nit": r["customer_nit"],
                    "company_name": r["client_name"],
                    "package_code": r["title"] or "SUITE-PYME-OPS",
                    "payment_mode": "MENSUAL (36M)",
                    "implementation_price": impl_price,
                    "monthly_price": monthly_price,
                    "total_annual_value": total_annual,
                    "status": r["status"] or "EMITIDA",
                    "created_at": r["created_at"].isoformat() if r["created_at"] else None,
                    "salesperson": "Ing. Fabián Andrés Alarcón",
                    "doc_type": "FORMAL_OFFER"
                })
            return res

# ── 2. EMISIÓN DIRECTA DE OFERTAS (SIN ALEGRA) ───────────────
@router.post("/v1/sgsst/commercial/offers")
@router.post("/sgsst/commercial/offers")
def create_offer(data: Dict[str, Any]):
    nit = data.get("customer_nit", "").strip()
    pkg_code = data.get("package_code", "SUITE-PYME-OPS")
    pay_mode = data.get("payment_mode", "MENSUAL")
    est_impl = float(data.get("implementation_price") or 0.0)
    est_month = float(data.get("monthly_price") or 0.0)
    disc_pct = float(data.get("discount_pct") or 0.0)
    notes = data.get("notes", "")

    with get_db() as db:
        with db.cursor() as cur:
            cust = _lookup_customer(cur, nit)
            client_name = cust.get("company_name") or f"Cliente {nit}"

            total_val = est_impl + (est_month * 12) * (1.0 - (disc_pct / 100.0))
            scope_str = f"Oferta Comercial Directa CORALIS-PS. Paquete: {pkg_code}. Modalidad: {pay_mode}."
            notes_str = f"Impl: {est_impl} | Mes: {est_month} | Desc: {disc_pct}% | {notes}"

            cur.execute(
                "SELECT id, proposal_number, status FROM proposals WHERE customer_nit = %s AND status NOT IN ('GANADO', 'PERDIDO', 'RECHAZADA') ORDER BY id ASC LIMIT 1;",
                (nit,)
            )
            existing = cur.fetchone()
            if existing:
                new_st = existing["status"] if existing["status"] in ("NEGOCIACION", "ACEPTADA", "CONTRATO") else "EMITIDA"
                cur.execute("""
                    UPDATE proposals
                    SET client_name = %s, title = %s, scope_description = %s,
                        estimated_value = %s, status = %s, submission_date = %s,
                        notes = %s, assigned_salesperson = 'Fabián Andrés Alarcón Chávez', updated_at = NOW()
                    WHERE id = %s
                    RETURNING id, proposal_number;
                """, (client_name, pkg_code, scope_str, total_val, new_st, date.today(), notes_str, existing["id"]))
            else:
                cur.execute("SELECT COALESCE(MAX(id), 0) + 1 AS next_id FROM proposals;")
                next_id = (cur.fetchone() or {'next_id': 1})['next_id']
                prop_num = f"PROP-2026-{next_id:03d}"
                cur.execute("""
                    INSERT INTO proposals (
                        proposal_number, customer_nit, client_name, title, 
                        scope_description, estimated_value, status, submission_date, notes, request_type, assigned_salesperson
                    ) VALUES (%s, %s, %s, %s, %s, %s, 'EMITIDA', %s, %s, 'FORMAL_INBOUND', 'Fabián Andrés Alarcón Chávez')
                    RETURNING id, proposal_number;
                """, (prop_num, nit, client_name, pkg_code, scope_str, total_val, date.today(), notes_str))
            db.commit()
            created = cur.fetchone()
            return {
                "status": "ok",
                "message": "Oferta Formal emitida exitosamente desde CORALIS-PS.",
                "offer_id": created["id"],
                "offer_number": created["proposal_number"]
            }

@router.post("/v1/sgsst/commercial/pre-quotes")
@router.post("/sgsst/commercial/pre-quotes")
def create_pre_quote(data: Dict[str, Any]):
    return create_offer(data)

# ── 3. VISTA PREVIA Y DESCARGA DE PDF DIRECTA ────────────────
@router.post("/v1/sgsst/commercial/pre-quotes/preview-pdf")
@router.post("/sgsst/commercial/pre-quotes/preview-pdf")
def preview_offer_pdf(data: Dict[str, Any]):
    nit = data.get("customer_nit", "").strip()
    with get_db() as db:
        with db.cursor() as cur:
            cust = _lookup_customer(cur, nit) if nit else {}
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
    
    pdf_bytes = generate_offer_pdf(data, cust, cfg)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": "inline; filename=Vista_Previa_Oferta.pdf"}
    )

@router.get("/v1/sgsst/commercial/offers/{offer_id}/pdf")
@router.get("/sgsst/commercial/offers/{offer_id}/pdf")
@router.get("/v1/sgsst/commercial/pre-quotes/{offer_id}/pdf")
@router.get("/sgsst/commercial/pre-quotes/{offer_id}/pdf")
def download_offer_pdf(offer_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM proposals WHERE id = %s;", (offer_id,))
            prop = cur.fetchone()
            if not prop:
                raise HTTPException(status_code=404, detail="Oferta no encontrada.")
            
            cust = _lookup_customer(cur, prop["customer_nit"])
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            
            # Reconstruir datos de la oferta
            impl_val = float(prop["estimated_value"] or 0.0)
            month_val = 0.0
            if "SUITE" in (prop["title"] or ""):
                impl_val = 2800000.0
                month_val = 490000.0

            c_name = cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez"
            offer_data = {
                "doc_type": "OFERTA COMERCIAL FORMAL",
                "offer_number": prop["proposal_number"],
                "customer_nit": prop["customer_nit"],
                "client_name": prop["client_name"],
                "package_code": prop["title"],
                "scope_description": prop["scope_description"],
                "implementation_price": impl_val,
                "monthly_price": month_val,
                "created_at": prop["created_at"].isoformat() if prop["created_at"] else "2026-11-06",
                "validity_days": 30,
                "salesperson": f"Ing. {c_name}"
            }
            ovr = load_saved_doc(cur, offer_id, "OFFER")
            db.commit()
            pdf_bytes = generate_offer_pdf(offer_data, cust, cfg, doc_override=ovr)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Oferta_{prop['proposal_number']}.pdf"}
            )

# ── 4. CONTRATOS & ACTUALIZACIÓN DE ESTADOS ──────────────────
@router.get("/v1/sgsst/commercial/contracts")
@router.get("/sgsst/commercial/contracts")
def list_contracts(customer_nit: Optional[str] = None):
    with get_db() as db:
        with db.cursor() as cur:
            query = "SELECT * FROM proposals WHERE status IN ('CONTRATO', 'GANADO', 'ACEPTADA') ORDER BY created_at DESC"
            cur.execute(query)
            rows = cur.fetchall()
            return [
                {
                    "id": r["id"],
                    "contract_number": f"CTR-{r['proposal_number']}",
                    "company_name": r["client_name"],
                    "customer_nit": r["customer_nit"],
                    "package_code": r["title"] or "SUITE-PYME-OPS",
                    "payment_mode": "MENSUAL (36M)",
                    "total_contract_value": float(r["estimated_value"] or 20440000.0),
                    "status": "VIGENTE",
                    "created_at": r["created_at"].isoformat() if r["created_at"] else None
                }
                for r in rows
            ]

@router.get("/v1/sgsst/commercial/contracts/{contract_id}/pdf")
@router.get("/sgsst/commercial/contracts/{contract_id}/pdf")
def download_contract_pdf(contract_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM proposals WHERE id = %s;", (contract_id,))
            prop = cur.fetchone()
            if not prop:
                raise HTTPException(status_code=404, detail="Contrato no encontrado.")
            cust = _lookup_customer(cur, prop["customer_nit"])
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            ovr = load_saved_doc(cur, contract_id, "CONTRACT")
            db.commit()
            pdf_bytes = generate_contract_pdf(dict(prop), cust, cfg, doc_override=ovr)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Contrato_CTR_{prop['proposal_number']}.pdf"}
            )

@router.get("/v1/sgsst/commercial/contracts/{contract_id}/kickoff-pdf")
@router.get("/sgsst/commercial/contracts/{contract_id}/kickoff-pdf")
def download_kickoff_pdf(contract_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM proposals WHERE id = %s;", (contract_id,))
            prop = cur.fetchone()
            if not prop:
                raise HTTPException(status_code=404, detail="Contrato no encontrado.")
            cust = _lookup_customer(cur, prop["customer_nit"])
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            ovr = load_saved_doc(cur, contract_id, "KICKOFF")
            db.commit()
            pdf_bytes = generate_kickoff_pdf(dict(prop), cust, cfg, doc_override=ovr)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={"Content-Disposition": f"inline; filename=Acta_Inicio_CTR_{prop['proposal_number']}.pdf"}
            )

@router.put("/v1/sgsst/commercial/offers/{offer_id}/status")
@router.put("/sgsst/commercial/offers/{offer_id}/status")
@router.put("/v1/sgsst/commercial/contracts/{offer_id}/status")
@router.put("/sgsst/commercial/contracts/{offer_id}/status")
def update_offer_status(offer_id: int, data: Dict[str, Any]):
    new_status = data.get("status", "EMITIDA").upper()
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute(
                "UPDATE proposals SET status = %s, updated_at = NOW() WHERE id = %s RETURNING id, proposal_number, customer_nit, status;",
                (new_status, offer_id)
            )
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Oferta no encontrada.")
            nit = row.get("customer_nit") or ""
            prop_num = row.get("proposal_number") or f"ID-{offer_id}"
            if nit:
                cust_st = "CLIENTE_ACTIVO" if new_status in ("ACEPTADA", "CONTRATO", "GANADO") else (
                    "EN_NEGOCIACION" if new_status in ("ENVIADA", "OFERTADA", "PRE_OFERTA_ENVIADA", "NEGOCIACION", "SEGUIMIENTO") else None
                )
                if cust_st:
                    cur.execute("UPDATE customers SET status = %s, updated_at = NOW() WHERE nit = %s;", (cust_st, nit))
                cur.execute(
                    """
                    INSERT INTO commercial_logs (customer_nit, interaction_type, occurred_at, summary, observations)
                    VALUES (%s, 'CAMBIO_ESTADO', NOW(), %s, %s);
                    """,
                    (nit, f"Oferta {prop_num} actualizada a {new_status}", f"Transición comercial registrada en CORALIS-PS: estado {new_status}.")
                )
            db.commit()
            return {"status": "ok", "message": f"Estado actualizado a {new_status} y registrado en bitácora."}
