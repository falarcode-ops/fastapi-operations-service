"""Router del Cliente de Correo Comercial CRM (estilo Gmail/Outlook sin spam)."""
import json
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.database import get_db
from app.routers.deal_documents import _load_deal_context
from app.services.crm_mail_service import (
    ensure_mail_table,
    list_crm_emails,
    record_outbound_email,
    sync_whitelisted_imap,
)
from app.services.crm_mail_templates import (
    delete_mail_template,
    list_mail_templates,
    render_mail_template,
    save_mail_template,
)
from app.services.email_dispatcher import (
    build_deal_attachments,
    get_smtp_public_config,
    send_smtp_email,
)

router = APIRouter(tags=["Correo Comercial CRM (SMTP/IMAP Filtrado)"])


@router.get("/v1/mail/messages")
@router.get("/mail/messages")
def get_mail_messages(folder: str = "inbox", search: str = ""):
    with get_db() as db:
        with db.cursor() as cur:
            data = list_crm_emails(cur, folder=folder, search=search)
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}

            cur.execute("SELECT nit, company_name, commercial_name, contact_name, email FROM customers WHERE email IS NOT NULL AND TRIM(email) <> '' ORDER BY company_name;")
            contacts = [dict(r) for r in cur.fetchall()]

            cur.execute("SELECT id, proposal_number, client_name, customer_nit, title FROM proposals ORDER BY id DESC LIMIT 40;")
            deals = [dict(r) for r in cur.fetchall()]
            db.commit()

            data["smtp"] = get_smtp_public_config(cfg)
            data["contacts"] = contacts
            data["deals"] = deals
            return data


@router.post("/v1/mail/sync")
@router.post("/mail/sync")
def sync_mail_inbox():
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            try:
                res = sync_whitelisted_imap(cur, cfg)
            except ValueError as ve:
                raise HTTPException(status_code=400, detail=str(ve))
            except Exception as exc:
                raise HTTPException(status_code=502, detail=f"Error IMAP al sincronizar: {exc}")
            db.commit()
            return {"status": "ok", **res}


@router.post("/v1/mail/messages/{msg_id}/read")
@router.post("/mail/messages/{msg_id}/read")
def mark_mail_read(msg_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            ensure_mail_table(cur)
            cur.execute("UPDATE crm_emails SET is_read = TRUE WHERE id = %s;", (msg_id,))
            db.commit()
            return {"status": "ok", "id": msg_id}


@router.post("/v1/mail/send")
@router.post("/mail/send")
async def send_crm_mail(
    to_email: str = Form(...),
    subject: str = Form(...),
    body: str = Form(...),
    cc_email: str = Form(""),
    proposal_id: Optional[str] = Form(""),
    attach_docs: str = Form("[]"),
    extra_files: Optional[List[UploadFile]] = File(default=None),
):
    if not to_email or "@" not in to_email:
        raise HTTPException(status_code=400, detail="Ingresa un correo destinatario válido.")

    try:
        doc_types = json.loads(attach_docs) if attach_docs else []
    except Exception:
        doc_types = []

    prop_id_int = int(proposal_id) if proposal_id and str(proposal_id).isdigit() else None

    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}

            attachments = []
            cust_nit, cust_name = "", ""
            if prop_id_int:
                prop, cust, cfg = _load_deal_context(cur, prop_id_int)
                cust_nit = prop.get("customer_nit") or cust.get("nit") or ""
                cust_name = cust.get("commercial_name") or cust.get("company_name") or prop.get("client_name") or ""
                if doc_types:
                    attachments.extend(build_deal_attachments(cur, prop_id_int, prop, cust, cfg, doc_types))
            else:
                cur.execute(
                    "SELECT nit, company_name, commercial_name FROM customers WHERE LOWER(TRIM(email)) = LOWER(%s) LIMIT 1;",
                    (to_email.strip(),),
                )
                c_row = cur.fetchone()
                if c_row:
                    cust_nit = c_row.get("nit") or ""
                    cust_name = c_row.get("commercial_name") or c_row.get("company_name") or ""

            if extra_files:
                for uf in extra_files:
                    if uf and uf.filename:
                        content = await uf.read()
                        if content:
                            attachments.append((uf.filename, content))

            try:
                send_smtp_email(cfg, to_email=to_email, subject=subject, body=body, attachments=attachments, cc_email=cc_email)
            except ValueError as ve:
                raise HTTPException(status_code=400, detail=str(ve))
            except Exception as exc:
                raise HTTPException(status_code=502, detail=f"Error SMTP al enviar correo: {exc}")

            att_names = [a[0] for a in attachments]
            from_email = (cfg.get("smtp_user") or cfg.get("company_email") or "").strip()
            saved = record_outbound_email(
                cur,
                from_email=from_email,
                to_email=to_email,
                subject=subject,
                body_text=body,
                attachments=att_names,
                cc_email=cc_email,
                customer_nit=cust_nit,
                customer_name=cust_name,
                proposal_id=prop_id_int,
            )
            cur.execute(
                """
                INSERT INTO commercial_logs (customer_nit, interaction_type, summary, observations)
                VALUES (%s, 'CORREO', %s, %s);
                """,
                (
                    cust_nit or "N/A",
                    f"Correo enviado a {to_email.strip()}: {subject.strip()[:120]}",
                    f"Adjuntos: {', '.join(att_names) if att_names else 'Sin adjuntos'}",
                ),
            )
            db.commit()
            return {"status": "sent", "id": saved["id"], "to": to_email.strip(), "attachments": att_names}


@router.get("/v1/mail/templates")
@router.get("/mail/templates")
def get_mail_templates_endpoint():
    with get_db() as db:
        with db.cursor() as cur:
            tpls = list_mail_templates(cur)
            db.commit()
            return {"templates": tpls}


@router.post("/v1/mail/templates")
@router.post("/mail/templates")
def save_mail_template_endpoint(payload: Dict[str, Any]):
    with get_db() as db:
        with db.cursor() as cur:
            try:
                saved = save_mail_template(cur, payload)
            except ValueError as ve:
                raise HTTPException(status_code=400, detail=str(ve))
            db.commit()
            return {"status": "ok", "template": saved}


@router.delete("/v1/mail/templates/{template_key}")
@router.delete("/mail/templates/{template_key}")
def delete_mail_template_endpoint(template_key: str):
    with get_db() as db:
        with db.cursor() as cur:
            delete_mail_template(cur, template_key)
            db.commit()
            return {"status": "deleted", "template_key": template_key}


@router.post("/v1/mail/templates/{template_key}/render")
@router.post("/mail/templates/{template_key}/render")
def render_mail_template_endpoint(template_key: str, payload: Dict[str, Any]):
    pid = payload.get("proposal_id")
    pid_int = int(pid) if pid and str(pid).isdigit() else None
    with get_db() as db:
        with db.cursor() as cur:
            try:
                rendered = render_mail_template(cur, template_key, proposal_id=pid_int, to_email=str(payload.get("to_email") or ""))
            except ValueError as ve:
                raise HTTPException(status_code=404, detail=str(ve))
            db.commit()
            return rendered
