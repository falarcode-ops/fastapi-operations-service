"""Servicio desacoplado de despacho de paquetes documentales vía SMTP (Gmail / corporativo)."""
import smtplib
from email.headerregistry import Address
from email.message import EmailMessage
from email.policy import SMTP
from email.utils import formatdate, make_msgid
from typing import Any, Dict, List, Optional, Tuple

from app.services.contract_pdf_generator import generate_contract_pdf
from app.services.deal_documents_service import load_saved_doc
from app.services.invoice_pdf_generator import generate_invoice_pdf
from app.services.kickoff_pdf_generator import generate_kickoff_pdf
from app.services.nda_pdf_generator import generate_nda_pdf
from app.services.pdf_generator import generate_offer_pdf


def get_smtp_public_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Retorna configuración SMTP segura para UI sin exponer la contraseña."""
    host = (cfg.get("smtp_host") or "smtp.gmail.com").strip()
    port = int(str(cfg.get("smtp_port") or "587").strip() or "587")
    user = (cfg.get("smtp_user") or cfg.get("company_email") or "").strip()
    from_name = (cfg.get("smtp_from_name") or f"Ing. {cfg.get('consultant_full_name') or 'Fabián Andrés Alarcón Chávez'}").strip()
    has_pw = bool((cfg.get("smtp_app_password") or "").strip())
    return {
        "smtp_host": host,
        "smtp_port": port,
        "smtp_user": user,
        "smtp_from_name": from_name,
        "configured": bool(host and user and has_pw),
    }


def save_smtp_config(cur, payload: Dict[str, Any]) -> None:
    """Persiste configuración SMTP en system_config; la contraseña solo se actualiza si viene diligenciada."""
    pairs = [
        ("smtp_host", str(payload.get("smtp_host") or "smtp.gmail.com").strip()),
        ("smtp_port", str(payload.get("smtp_port") or "587").strip()),
        ("smtp_user", str(payload.get("smtp_user") or "").strip()),
        ("smtp_from_name", str(payload.get("smtp_from_name") or "").strip()),
    ]
    raw_pw = str(payload.get("smtp_app_password") or "").replace(" ", "").strip()
    if raw_pw:
        pairs.append(("smtp_app_password", raw_pw))

    for key, val in pairs:
        cur.execute(
            """
            INSERT INTO system_config (key, value, updated_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW();
            """,
            (key, val),
        )


def build_deal_attachments(
    cur,
    proposal_id: int,
    prop: Dict[str, Any],
    cust: Dict[str, Any],
    cfg: Dict[str, Any],
    doc_types: List[str],
) -> List[Tuple[str, bytes]]:
    """Genera los PDFs solicitados del convenio en memoria para adjuntar al correo."""
    prop_num = prop.get("proposal_number") or f"PROP-{proposal_id}"
    selected = {str(d).upper().strip() for d in doc_types}
    attachments: List[Tuple[str, bytes]] = []

    if "OFFER" in selected:
        is_suite = "SUITE" in (prop.get("title") or "").upper()
        impl_val = 2800000.0 if is_suite else float(prop.get("estimated_value") or 0.0)
        month_val = 490000.0 if is_suite else 0.0
        c_name = cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez"
        offer_data = {
            "doc_type": "OFERTA COMERCIAL FORMAL",
            "offer_number": prop_num,
            "customer_nit": prop.get("customer_nit"),
            "client_name": prop.get("client_name"),
            "package_code": prop.get("title"),
            "scope_description": prop.get("scope_description"),
            "implementation_price": impl_val,
            "monthly_price": month_val,
            "created_at": prop["created_at"].isoformat() if prop.get("created_at") else "2026-11-06",
            "validity_days": 30,
            "salesperson": f"Ing. {c_name}",
        }
        ovr = load_saved_doc(cur, proposal_id, "OFFER")
        attachments.append((f"Oferta_{prop_num}.pdf", generate_offer_pdf(offer_data, cust, cfg, doc_override=ovr)))

    if "CONTRACT" in selected:
        ovr = load_saved_doc(cur, proposal_id, "CONTRACT")
        attachments.append((f"Contrato_CTR_{prop_num}.pdf", generate_contract_pdf(prop, cust, cfg, doc_override=ovr)))

    if "NDA" in selected:
        ovr = load_saved_doc(cur, proposal_id, "NDA")
        attachments.append((f"Acuerdo_NDA_CTR_{prop_num}.pdf", generate_nda_pdf(prop, cust, cfg, doc_override=ovr)))

    if "KICKOFF" in selected:
        ovr = load_saved_doc(cur, proposal_id, "KICKOFF")
        attachments.append((f"Acta_Inicio_CTR_{prop_num}.pdf", generate_kickoff_pdf(prop, cust, cfg, doc_override=ovr)))

    if "INVOICE" in selected:
        cur.execute("SELECT * FROM invoices WHERE proposal_id = %s ORDER BY id DESC LIMIT 1;", (proposal_id,))
        inv = cur.fetchone()
        if inv:
            inv_dict = dict(inv)
            inv_dict["contract_ref"] = f"CTR-{prop_num}"
            attachments.append((f"Cuenta_Cobro_{inv_dict['invoice_number']}.pdf", generate_invoice_pdf(inv_dict, cust, cfg)))

    return attachments


def send_smtp_email(
    cfg: Dict[str, Any],
    to_email: str,
    subject: str,
    body: str,
    attachments: List[Tuple[str, bytes]],
    cc_email: str = "",
) -> None:
    """Envía el correo con adjuntos PDF usando STARTTLS (587) o SSL (465)."""
    host = (cfg.get("smtp_host") or "smtp.gmail.com").strip()
    port = int(str(cfg.get("smtp_port") or "587").strip() or "587")
    user = (cfg.get("smtp_user") or cfg.get("company_email") or "").strip()
    password = (cfg.get("smtp_app_password") or "").replace(" ", "").strip()
    from_name = (cfg.get("smtp_from_name") or f"Ing. {cfg.get('consultant_full_name') or 'Fabián Andrés Alarcón Chávez'}").strip()

    if not user or not password:
        raise ValueError("Configura primero el correo remitente y la Contraseña de Aplicación SMTP de Gmail.")

    msg = EmailMessage(policy=SMTP)
    msg["From"] = Address(display_name=from_name, addr_spec=user) if from_name else user
    msg["To"] = to_email.strip()
    if cc_email and cc_email.strip():
        msg["Cc"] = cc_email.strip()
    msg["Subject"] = subject.strip()
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain=user.split("@")[-1] if "@" in user else None)
    msg.set_content(body, subtype="plain", charset="utf-8")

    for filename, data in attachments:
        maintype, subtype = ("application", "pdf") if filename.lower().endswith(".pdf") else ("application", "octet-stream")
        msg.add_attachment(data, maintype=maintype, subtype=subtype, filename=filename)

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=20) as server:
            server.login(user, password)
            server.send_message(msg, from_addr=user)
    else:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(user, password)
            server.send_message(msg, from_addr=user)
