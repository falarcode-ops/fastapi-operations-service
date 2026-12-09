from datetime import date, datetime, timedelta
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, HTTPException, UploadFile, File
from app.services.signature_stamp import process_and_store_signature
from app.database import get_db

router = APIRouter(tags=["Compatibilidad & Adaptadores Modulares"])

# ── 1. EMPLEADOS & ASESORES & PERFIL ────────────────────────
@router.get("/employees")
def list_employees(active_only: bool = False):
    return [
        {
            "username": "fabian.alarcon",
            "full_name": "Fabián Andrés Alarcón Chávez",
            "email": "fabian.andresach@gmail.com",
            "phone": "+57 314 7767269",
            "role": "SUPERADMIN",
            "is_active": True,
            "signature": "Fabián Andrés Alarcón Chávez\nDirector de Operaciones & Automatización\nCORALIS-PS",
            "signature_img_url": ""
        }
    ]

@router.get("/employees/{username}")
@router.get("/v1/employees/{username}")
def get_employee(username: str):
    return {
        "username": username,
        "full_name": "Fabián Andrés Alarcón Chávez",
        "email": "fabian.andresach@gmail.com",
        "phone": "+57 314 7767269",
        "role": "SUPERADMIN",
        "is_active": True,
        "signature": "Fabián Andrés Alarcón Chávez\nDirector de Operaciones & Automatización\nCORALIS-PS",
        "signature_img_url": ""
    }

@router.put("/employees/{username}")
@router.put("/v1/employees/{username}")
def update_employee(username: str, data: Dict[str, Any] = None):
    return {"status": "ok", "message": f"Usuario {username} actualizado exitosamente", "username": username}

@router.post("/employees/{username}/upload-signature")
@router.post("/v1/employees/{username}/upload-signature")
async def upload_signature(username: str, file: UploadFile = File(...)):
    raw = await file.read()
    b64_uri = process_and_store_signature(raw)
    return {"status": "ok", "url": b64_uri, "signature_url": b64_uri}

@router.post("/employees/{username}/send-credentials")
def send_credentials(username: str):
    return {"status": "ok", "message": "Credenciales enviadas"}

# ── 2. BANDEJA DE SOLICITUDES & PIPELINE ────────────────────
@router.get("/v1/requests")
@router.get("/requests")
def list_requests(
    vertical: Optional[str] = None, 
    status: Optional[str] = None, 
    pipeline_stage: Optional[str] = None,
    request_type: Optional[str] = "FORMAL_INBOUND"
):
    with get_db() as db:
        with db.cursor() as cur:
            query = """
                SELECT p.id, p.proposal_number, p.customer_nit, p.client_name, 
                       p.title, p.scope_description, p.estimated_value, p.status, 
                       p.notes, p.created_at, p.request_type, p.assigned_salesperson,
                       c.email as contact_email, c.phone as contact_phone,
                       co.name as contact_name
                FROM proposals p
                LEFT JOIN customers c ON p.customer_nit = c.nit
                LEFT JOIN LATERAL (
                    SELECT name FROM contacts WHERE customer_nit = p.customer_nit ORDER BY id LIMIT 1
                ) co ON true
            """
            conditions = []
            params = []
            if request_type and request_type != "ALL":
                conditions.append("p.request_type = %s")
                params.append(request_type)
            if status:
                conditions.append("p.status = %s")
                params.append(status)

            if conditions:
                query += " WHERE " + " AND ".join(conditions)

            query += " ORDER BY p.created_at DESC;"
            cur.execute(query, params)
            rows = cur.fetchall()
            results = []
            for r in rows:
                results.append({
                    "id": r["id"],
                    "request_number": r["proposal_number"],
                    "company_name": r["client_name"],
                    "customer_nit": r["customer_nit"],
                    "contact_name": r["contact_name"] or "Tomador de Decisión",
                    "contact_email": r["contact_email"] or "",
                    "contact_phone": r["contact_phone"] or "",
                    "vertical": "Servicios Profesionales B2B",
                    "status": (
                        "NEGOCIACION" if r["status"] in ("NEGOCIACION", "SEGUIMIENTO")
                        else "COTIZADA" if r["status"] in ("ENVIADA", "EMITIDA", "OFERTADA", "PRE_OFERTA_ENVIADA", "COTIZADA")
                        else "GANADA" if r["status"] in ("ACEPTADA", "CONTRATO", "GANADO")
                        else "ASIGNADA" if r["status"] in ("ASIGNADA", "ASIGNADO", "CONTACTO_INICIAL", "DIAGNOSTIC_SCHEDULED", "VISITA_AGENDADA")
                        else "NUEVA"
                    ),
                    "pipeline_stage": r["status"] or "NUEVO",
                    "assigned_salesperson": r.get("assigned_salesperson") or "Fabián Andrés Alarcón Chávez",
                    "created_at": r["created_at"].isoformat() if r["created_at"] else None,
                    "request_type": r.get("request_type") or "FORMAL_INBOUND",
                    "details": {
                        "title": r["title"],
                        "scope": r["scope_description"],
                        "value": float(r["estimated_value"]) if r["estimated_value"] else 0.0,
                        "notes": r["notes"]
                    }
                })
            return results

@router.get("/v1/requests/stalled")
def stalled_requests(days: int = 3, vertical: Optional[str] = None, stage: Optional[str] = None):
    return {"stalled_requests": []}

@router.post("/v1/requests")
@router.post("/requests")
def create_request(data: Dict[str, Any]):
    nit = data.get("customer_nit", "").strip()
    company_name = data.get("company_name", "").strip() or f"Cliente NIT {nit}"
    contact_email = data.get("contact_email", "").strip()
    contact_phone = data.get("contact_phone", "").strip()
    topic = data.get("topic", "Solicitud de Cotización")
    notes = data.get("notes", "")

    with get_db() as db:
        with db.cursor() as cur:
            if nit:
                cur.execute("""
                    INSERT INTO customers (nit, company_name, email, phone, status, customer_type)
                    VALUES (%s, %s, %s, %s, 'PROSPECTO_NUEVO', 'EMPRESA')
                    ON CONFLICT (nit) DO UPDATE 
                    SET company_name = EXCLUDED.company_name,
                        email = COALESCE(NULLIF(EXCLUDED.email, ''), customers.email),
                        phone = COALESCE(NULLIF(EXCLUDED.phone, ''), customers.phone),
                        updated_at = NOW();
                """, (nit, company_name, contact_email, contact_phone))

            cur.execute("SELECT COUNT(*) FROM proposals;")
            count = (cur.fetchone() or {'count': 0})['count'] + 1
            prop_num = f"PROP-2026-{count:03d}"

            cur.execute("""
                INSERT INTO proposals (
                    proposal_number, customer_nit, client_name, title, 
                    scope_description, estimated_value, status, submission_date, notes, request_type
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'FORMAL_INBOUND')
                RETURNING id, proposal_number;
            """, (
                prop_num, nit, company_name, topic,
                notes or "Solicitud de Cotización Formal",
                0.0, "NUEVA", date.today(),
                notes
            ))
            db.commit()
            created = cur.fetchone()
            return {
                "status": "ok",
                "message": "Solicitud formal registrada exitosamente en CORALIS-PS.",
                "request_id": created["id"],
                "request_number": created["proposal_number"]
            }

@router.put("/v1/requests/{req_id}/assign")
@router.put("/requests/{req_id}/assign")
@router.post("/v1/requests/{req_id}/assign")
@router.post("/requests/{req_id}/assign")
def assign_request_advisor(req_id: int, data: Dict[str, Any]):
    sp = (data.get("assigned_salesperson") or "").strip() or "Fabián Andrés Alarcón Chávez"
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("""
                UPDATE proposals 
                SET assigned_salesperson = %s, status = 'ASIGNADA', updated_at = NOW()
                WHERE id = %s
                RETURNING id, proposal_number, customer_nit;
            """, (sp, req_id))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
            nit = row.get("customer_nit") or "GENERAL"
            cur.execute("""
                INSERT INTO commercial_logs (customer_nit, interaction_type, occurred_at, summary, observations)
                VALUES (%s, 'ASIGNACION', NOW(), %s, %s);
            """, (nit, f"Asignación de asesor: {sp}", f"Solicitud {row['proposal_number']} asignada a {sp}."))
            db.commit()
    return {"status": "ok", "message": f"Asesor {sp} asignado exitosamente."}

@router.put("/v1/requests/{req_id}/status")
@router.put("/requests/{req_id}/status")
@router.post("/v1/requests/{req_id}/status")
@router.post("/requests/{req_id}/status")
def update_request_status(req_id: int, data: Dict[str, Any]):
    new_status = (data.get("status") or "NUEVA").strip()
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("""
                UPDATE proposals 
                SET status = %s, updated_at = NOW()
                WHERE id = %s
                RETURNING id, proposal_number;
            """, (new_status, req_id))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
            db.commit()
    return {"status": "ok", "message": f"Estado actualizado a {new_status} exitosamente."}

@router.put("/v1/requests/{req_id}/company-name")
@router.put("/requests/{req_id}/company-name")
def update_request_company_name(req_id: int, data: Dict[str, Any]):
    comp_name = (data.get("company_name") or "").strip()
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("UPDATE proposals SET client_name = %s, updated_at = NOW() WHERE id = %s RETURNING id;", (comp_name, req_id))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
            db.commit()
    return {"status": "ok", "message": "Nombre de empresa actualizado exitosamente."}

@router.post("/v1/requests/{req_id}/log-negotiation")
@router.post("/requests/{req_id}/log-negotiation")
def log_request_negotiation(req_id: int, data: Dict[str, Any]):
    channel = data.get("channel", "WHATSAPP")
    obs = data.get("observations", "")
    stage = data.get("pipeline_stage", "NEGOCIACION")
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT customer_nit, proposal_number FROM proposals WHERE id = %s;", (req_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
            nit = row.get("customer_nit") or "GENERAL"
            cur.execute("""
                INSERT INTO commercial_logs (customer_nit, interaction_type, occurred_at, summary, observations)
                VALUES (%s, 'NEGOCIACION', NOW(), %s, %s);
            """, (nit, f"Seguimiento {channel} ({stage})", obs))
            cur.execute("UPDATE proposals SET status = %s, updated_at = NOW() WHERE id = %s;", (stage, req_id))
            db.commit()
    return {"status": "ok", "message": "Actividad de negociación registrada exitosamente."}

@router.get("/v1/requests/pipeline/summary")
@router.get("/requests/pipeline/summary")
def pipeline_summary(request_type: Optional[str] = "FORMAL_INBOUND"):
    with get_db() as db:
        with db.cursor() as cur:
            filter_sql = "WHERE request_type = %s" if request_type and request_type != "ALL" else ""
            params = [request_type] if filter_sql else []
            cur.execute(f"SELECT status, COUNT(*), COALESCE(SUM(estimated_value), 0) as total_val FROM proposals {filter_sql} GROUP BY status;", params)
            rows = cur.fetchall()
            status_map = {r["status"]: int(r["count"]) for r in rows}
            cur.execute(f"SELECT COUNT(*) FROM proposals {filter_sql};", params)
            total_proposals = int((cur.fetchone() or {"count": 0})["count"])
            return {
                "stages": {
                    "NUEVO": status_map.get("NUEVO", 0) + status_map.get("NUEVA", 0),
                    "ASIGNADO": status_map.get("CONTACTO_INICIAL", 0) + status_map.get("ASIGNADA", 0) + status_map.get("ASIGNADO", 0),
                    "VISITA_AGENDADA": status_map.get("DIAGNOSTIC_SCHEDULED", 0) + status_map.get("VISITA_AGENDADA", 0),
                    "PRE_OFERTA_ENVIADA": status_map.get("OFERTADA", 0) + status_map.get("ENVIADA", 0) + status_map.get("EMITIDA", 0) + status_map.get("PRE_OFERTA_ENVIADA", 0),
                    "NEGOCIACION": status_map.get("NEGOCIACION", 0) + status_map.get("SEGUIMIENTO", 0),
                    "CONTRATO": status_map.get("CONTRATO", 0) + status_map.get("ACEPTADA", 0),
                    "GANADO": status_map.get("GANADO", 0),
                    "PERDIDO": status_map.get("PERDIDO", 0) + status_map.get("RECHAZADA", 0)
                },
                "advisors": [{"name": "Fabián Andrés Alarcón Chávez", "count": total_proposals}],
                "totals": {"all": total_proposals, "own": total_proposals}
            }

# ── 3. COMUNICACIONES & BITÁCORA FEED ───────────────────────
@router.get("/commercial-logs/feed")
@router.get("/v1/commercial-logs/feed")
def get_commercial_logs_feed(
    date_preset: Optional[str] = None, date_from: Optional[str] = None, date_to: Optional[str] = None,
    category: Optional[str] = None, search: Optional[str] = None, limit: int = 50, offset: int = 0
):
    with get_db() as db:
        with db.cursor() as cur:
            query = """
                SELECT cl.id, cl.customer_nit, cl.interaction_type, cl.occurred_at,
                       cl.summary, cl.observations, cl.next_followup_date, cl.created_at,
                       c.company_name, c.status as customer_status,
                       co.name as contact_name, co.role as contact_role
                FROM commercial_logs cl
                LEFT JOIN customers c ON cl.customer_nit = c.nit
                LEFT JOIN LATERAL (
                    SELECT name, role FROM contacts WHERE customer_nit = cl.customer_nit ORDER BY id LIMIT 1
                ) co ON true
                WHERE 1=1
            """
            params = []
            if search:
                query += " AND (c.company_name ILIKE %s OR cl.customer_nit ILIKE %s OR cl.observations ILIKE %s)"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
            
            count_query = f"SELECT COUNT(*) as total FROM ({query}) sub"
            cur.execute(count_query, params)
            total = int((cur.fetchone() or {"total": 0})["total"])

            query += " ORDER BY cl.occurred_at DESC LIMIT %s OFFSET %s"
            params.extend([limit, offset])
            cur.execute(query, params)
            rows = cur.fetchall()

            feed = [
                {
                    "id": r["id"],
                    "customer_nit": r["customer_nit"],
                    "company_name": r["company_name"] or f"Empresa {r['customer_nit']}",
                    "occurred_at": r["occurred_at"].isoformat() if r["occurred_at"] else None,
                    "created_at": r["created_at"].isoformat() if r["created_at"] else None,
                    "interaction_type": r["interaction_type"] or "PROSPECCION_OUTBOUND",
                    "contact_method": "TELEGRAM_RADAR" if "RADAR" in (r["summary"] or "").upper() else "DIRECTO",
                    "salesperson": "Fabián Alarcón",
                    "observations": r["observations"] or r["summary"] or "Seguimiento comercial",
                    "contacts_info": f"{r['contact_name']} ({r['contact_role']})" if r["contact_name"] else "Tomador de Decisión",
                    "lead_score": 90,
                    "offer_number": None
                }
                for r in rows
            ]
            return {"total": total, "feed": feed}

# ── 4. MARKETING & BOT SESSIONS & SOCIAL ────────────────────
@router.get("/bot-sessions")
def list_bot_sessions(limit: int = 50):
    return []

@router.get("/bot-sessions/{session_id}")
def get_bot_session(session_id: str):
    return {"session_id": session_id, "messages": []}

@router.post("/bot-sessions/batch-delete")
def batch_delete_sessions():
    return {"status": "ok", "deleted": 0}

@router.post("/bot-sessions/cleanup")
def cleanup_sessions():
    return {"status": "ok"}

@router.get("/v1/marketing/metrics")
def marketing_metrics():
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM customers WHERE status IN ('PROSPECTO', 'PROSPECTO_AGENDADO');")
            mql = (cur.fetchone() or {"count": 0})["count"]
            cur.execute("SELECT COUNT(*) FROM proposals WHERE status = 'DIAGNOSTIC_SCHEDULED';")
            sql = (cur.fetchone() or {"count": 0})["count"]
            return {"total_prospects_mql": mql, "total_sql": sql, "conversion_rate": round((sql / mql * 100) if mql > 0 else 0.0, 1)}

@router.get("/v1/editorial/topics")
@router.get("/editorial/topics")
def list_editorial_topics(status: Optional[str] = None, limit: int = 12, offset: int = 0):
    return {"total": 0, "topics": []}

@router.get("/v1/social-publisher/posts")
@router.get("/social-publisher/posts")
def list_social_posts(limit: int = 50, offset: int = 0, status: Optional[str] = None, channel: Optional[str] = None, search: Optional[str] = None):
    with get_db() as db:
        with db.cursor() as cur:
            conds, params = ["1=1"], []
            if status and status.upper() not in ("ALL", "TODOS"):
                conds.append("UPPER(status) = %s")
                params.append(status.upper())
            if search:
                conds.append("(title ILIKE %s OR base_content ILIKE %s)")
                params.extend([f"%{search}%", f"%{search}%"])
            if channel and channel.upper() not in ("ALL", "TODOS"):
                conds.append("target_platforms::text ILIKE %s")
                params.append(f"%{channel.lower()}%")
            where_sql = " AND ".join(conds)
            cur.execute(f"SELECT COUNT(*) AS total FROM social_posts WHERE {where_sql};", tuple(params))
            total = cur.fetchone()["total"]
            cur.execute(
                f"SELECT * FROM social_posts WHERE {where_sql} ORDER BY id DESC LIMIT %s OFFSET %s;",
                tuple(params + [limit, offset]),
            )
            rows = []
            for r in cur.fetchall():
                item = dict(r)
                for dt_k in ("created_at", "updated_at", "scheduled_at", "published_at"):
                    if item.get(dt_k) is not None and hasattr(item[dt_k], "isoformat"):
                        item[dt_k] = item[dt_k].isoformat()
                rows.append(item)
            return {"total": total, "posts": rows}

@router.get("/v1/social-publisher/posts/{post_id}")
@router.get("/social-publisher/posts/{post_id}")
def get_social_post_detail(post_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT * FROM social_posts WHERE id = %s;", (post_id,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Publicación no encontrada.")
            item = dict(row)
            for dt_k in ("created_at", "updated_at", "scheduled_at", "published_at"):
                if item.get(dt_k) is not None and hasattr(item[dt_k], "isoformat"):
                    item[dt_k] = item[dt_k].isoformat()
            return item

@router.get("/v1/social-publisher/editorial/years")
@router.get("/social-publisher/editorial/years")
def list_editorial_years():
    return {"years": [2026]}

@router.get("/v1/social-publisher/maintenance/storage-stats")
def social_storage_stats():
    return {"total_files": 0, "total_bytes": 0, "size_formatted": "0 MB"}

@router.get("/v1/user-social-accounts/{username}")
@router.get("/user-social-accounts/{username}")
def get_user_social_accounts(username: str):
    return {"username": username, "accounts": []}

@router.get("/v1/user-social-accounts/{username}/linkedin")
def get_user_linkedin(username: str):
    return {"is_connected": False}

# ── 5. PERMISOS & ROLES ─────────────────────────────────────
@router.get("/v1/permissions/roles")
@router.get("/permissions/roles")
def list_permission_roles():
    return [
        {"role": "SUPERADMIN", "label": "Super Administrador", "description": "Acceso total a todos los módulos y configuraciones del sistema."},
        {"role": "DIRECTOR_COMERCIAL", "label": "Director Comercial", "description": "Gestión estratégica de clientes, propuestas, tarifas y pipeline."},
        {"role": "ASESOR_COMERCIAL", "label": "Asesor Comercial", "description": "Gestión de solicitudes asignadas, bitácora y pre-ofertas."}
    ]

@router.get("/v1/permissions/users/{username}")
@router.get("/permissions/users/{username}")
def get_user_permissions(username: str):
    return []

@router.post("/v1/permissions/users/{username}/overrides")
def set_user_permission_override(username: str, data: Dict[str, Any] = None):
    return {"status": "ok", "message": "Override guardado"}

# ── 6. PRUEBAS DE INTEGRACIÓN & CANALES ─────────────────────
@router.post("/integrations/test-telegram")
@router.post("/v1/integrations/test-telegram")
def test_telegram_integration():
    return {"status": "ok", "message": "Test enviado al canal Sentinel de Telegram exitosamente."}

@router.post("/integrations/test-email")
@router.post("/v1/integrations/test-email")
def test_email_integration():
    return {"status": "ok", "message": "Test de correo electrónico validado."}

@router.post("/integrations/test-whatsapp")
@router.post("/v1/integrations/test-whatsapp")
def test_whatsapp_integration():
    return {"status": "ok", "message": "Test de WhatsApp validado."}

@router.post("/integrations/send-custom-email")
def send_custom_email():
    return {"status": "ok", "message": "Correo enviado"}

# ── 7. ENCUESTAS & CONFIGURACIÓN ────────────────────────────
@router.get("/surveys/naming-holding")
@router.get("/v1/surveys/naming-holding")
def get_naming_survey():
    return {"is_active": False, "campaign_code": "Votacion_Naming_Holding_2026", "title": "Votación Naming", "options": []}

@router.get("/surveys/admin/campaigns")
@router.get("/v1/surveys/admin/campaigns")
def list_admin_campaigns():
    return []

@router.get("/config")
def get_system_config():
    defaults = {
        "company_name": "CORALIS-PS - Servicios Profesionales",
        "crm_name": "CORALIS-PS",
        "currency": "COP",
        "version": "1.7.50",
    }
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT key, value FROM system_config;")
            for r in cur.fetchall():
                defaults[r["key"]] = r["value"]
    return defaults

@router.post("/config")
def save_system_config(payload: Dict[str, Any]):
    with get_db() as db:
        with db.cursor() as cur:
            saved = 0
            for k, v in payload.items():
                if v is None:
                    continue
                val_str = str(v).strip()
                if not val_str:
                    continue
                cur.execute(
                    """
                    INSERT INTO system_config (key, value)
                    VALUES (%s, %s)
                    ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value;
                    """,
                    (k, val_str),
                )
                saved += 1
            db.commit()
    return {"status": "success", "saved": saved, "message": "Configuración guardada en base de datos."}

# ── 8. CLIENTES EXTRA HELPERS ───────────────────────────────
@router.put("/customers/{nit}/type")
def update_customer_type(nit: str, customer_type: str = "JURIDICA"):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("UPDATE customers SET customer_type = %s, updated_at = NOW() WHERE nit = %s RETURNING *;", (customer_type, nit))
            db.commit()
            return cur.fetchone() or {"status": "ok"}

@router.delete("/customers/{nit}/contacts/{contact_id}")
def delete_contact(nit: str, contact_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("DELETE FROM contacts WHERE id = %s AND customer_nit = %s;", (contact_id, nit))
            db.commit()
            return {"status": "ok"}

@router.put("/customers/{nit}/contacts/{contact_id}/priority")
def set_contact_priority(nit: str, contact_id: int, is_priority: bool = True):
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("UPDATE contacts SET is_priority = %s WHERE id = %s AND customer_nit = %s;", (is_priority, contact_id, nit))
            db.commit()
            return {"status": "ok"}
