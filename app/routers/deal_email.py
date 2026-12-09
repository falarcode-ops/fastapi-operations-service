"""Router de configuración SMTP y envío formal de paquetes documentales por correo."""
import json
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.database import get_db
from app.routers.deal_documents import _load_deal_context
from app.services.email_dispatcher import (
    build_deal_attachments,
    get_smtp_public_config,
    save_smtp_config,
    send_smtp_email,
)

router = APIRouter(tags=["Despacho de Correos Contractuales CORALIS-PS"])


@router.get("/v1/sgsst/commercial/smtp/config")
@router.get("/sgsst/commercial/smtp/config")
@router.get("/v1/commercial/smtp/config")
def get_smtp_config_endpoint():
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            return get_smtp_public_config(cfg)


@router.post("/v1/sgsst/commercial/smtp/config")
@router.post("/sgsst/commercial/smtp/config")
@router.post("/v1/commercial/smtp/config")
def save_smtp_config_endpoint(payload: Dict[str, Any]):
    with get_db() as db:
        with db.cursor() as cur:
            save_smtp_config(cur, payload)
            cur.execute("SELECT key, value FROM system_config;")
            cfg = {r["key"]: r["value"] for r in cur.fetchall()}
            db.commit()
            return {"status": "ok", "smtp": get_smtp_public_config(cfg)}


@router.get("/v1/sgsst/commercial/deals/{proposal_id}/email-draft")
@router.get("/sgsst/commercial/deals/{proposal_id}/email-draft")
@router.get("/v1/commercial/deals/{proposal_id}/email-draft")
def get_deal_email_draft_endpoint(proposal_id: int):
    with get_db() as db:
        with db.cursor() as cur:
            prop, cust, cfg = _load_deal_context(cur, proposal_id)
            cur.execute("SELECT invoice_number, amount FROM invoices WHERE proposal_id = %s ORDER BY id DESC LIMIT 1;", (proposal_id,))
            inv = cur.fetchone()
            db.commit()

            prop_num = prop.get("proposal_number") or f"PROP-{proposal_id}"
            platform = cfg.get("platform_name") or "HIDRION"
            c_name = cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez"
            c_doc = cfg.get("consultant_document") or "79.922.097 de Bogotá D.C."
            c_phone = cfg.get("company_phone") or "+57 312 4812295"
            c_mail = cfg.get("company_email") or "falarcon.apps2024@gmail.com"
            bre_b = cfg.get("bre_b_key") or "3108182085"
            nequi = cfg.get("nequi_number") or "3124812295"

            contact = cust.get("contact_name") or "Representante Legal"
            role = cust.get("contact_role") or "Representante Legal"
            company = cust.get("company_name") or prop.get("client_name") or "Entidad Contratante"
            city = cust.get("city") or ""
            inv_num = inv["invoice_number"] if inv else None
            inv_amt = float(inv["amount"]) if inv and inv.get("amount") else 1400000.0

            inv_line = f"4. Cuenta de Cobro N° {inv_num} (anticipo 50% Setup: ${inv_amt:,.0f} COP).\n" if inv_num else ""
            subject = f"Formalización Convenio Plataforma {platform} — Oferta {prop_num}, Contrato CTR-{prop_num} y NDA"
            if inv_num:
                subject += f" ({inv_num})"

            body = (
                f"Estimado(a) {contact}\n{role}\n{company}\n{city}\n\n"
                f"Cordial saludo.\n\n"
                f"Con el fin de formalizar el convenio de la plataforma SaaS {platform} y dejar trazabilidad oficial para la Junta y contabilidad, "
                f"remito adjunto el paquete documental actualizado para revisión y firma:\n\n"
                f"1. Oferta Comercial Formal N° {prop_num} (con desglose técnico de ingeniería del Setup).\n"
                f"2. Contrato de Prestación de Servicios Profesionales SaaS N° CTR-{prop_num} (incluye glosario y exportación autónoma de datos).\n"
                f"3. Acuerdo Bilateral de Confidencialidad y Protección de Datos N° NDA-CTR-{prop_num}.\n"
                f"{inv_line}\n"
                f"Para iniciar formalmente el despliegue (Setup de 4 a 5 semanas), el paso siguiente es suscribir el Contrato y NDA y efectuar el giro "
                f"del anticipo del 50% (${inv_amt:,.0f} COP) vía Bre-B ({bre_b}) o NEQUI ({nequi}), respondiendo a este correo con el soporte.\n\n"
                f"Una vez verificados firma y anticipo, suscribiremos el Acta de Inicio (ACTA-CTR-{prop_num}) con los insumos iniciales.\n\n"
                f"Cordialmente,\n\n"
                f"Ing. {c_name}\n"
                f"C.C. {c_doc} · Ingeniero Consultor Líder\n"
                f"Celular / WhatsApp: {c_phone}\n"
                f"Correo: {c_mail}"
            )
            return {
                "proposal_id": proposal_id,
                "proposal_number": prop_num,
                "to_email": cust.get("email") or "",
                "subject": subject,
                "body": body,
                "has_invoice": bool(inv_num),
                "invoice_number": inv_num,
                "smtp": get_smtp_public_config(cfg),
            }


@router.post("/v1/sgsst/commercial/deals/{proposal_id}/send-email")
@router.post("/sgsst/commercial/deals/{proposal_id}/send-email")
@router.post("/v1/commercial/deals/{proposal_id}/send-email")
async def send_deal_email_endpoint(
    proposal_id: int,
    to_email: str = Form(...),
    subject: str = Form(...),
    body: str = Form(...),
    cc_email: str = Form(""),
    attach_docs: str = Form('["OFFER","CONTRACT","NDA","INVOICE"]'),
    extra_files: Optional[List[UploadFile]] = File(default=None),
):
    if not to_email or "@" not in to_email:
        raise HTTPException(status_code=400, detail="Ingresa un correo destinatario válido.")
    try:
        doc_types = json.loads(attach_docs) if attach_docs else []
    except Exception:
        doc_types = ["OFFER", "CONTRACT", "NDA"]

    with get_db() as db:
        with db.cursor() as cur:
            prop, cust, cfg = _load_deal_context(cur, proposal_id)
            attachments = build_deal_attachments(cur, proposal_id, prop, cust, cfg, doc_types)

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
            cur.execute(
                """
                INSERT INTO commercial_logs (customer_nit, interaction_type, summary, observations)
                VALUES (%s, %s, %s, %s);
                """,
                (
                    prop.get("customer_nit") or cust.get("nit") or "N/A",
                    "CORREO",
                    f"Envío paquete formal {prop.get('proposal_number')} a {to_email.strip()}",
                    f"Asunto: {subject.strip()} | Adjuntos: {', '.join(att_names)}",
                ),
            )
            db.commit()
            return {"status": "sent", "to": to_email.strip(), "attachments": att_names}
