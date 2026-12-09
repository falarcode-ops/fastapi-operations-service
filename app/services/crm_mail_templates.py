"""Servicio de plantillas editables de correo comercial con variables dinámicas por convenio."""
import json
import re
from typing import Any, Dict, List, Optional

from app.routers.deal_documents import _load_deal_context

_DDL = """
CREATE TABLE IF NOT EXISTS crm_email_templates (
    template_key VARCHAR(60) PRIMARY KEY,
    name VARCHAR(140) NOT NULL,
    subject_tpl VARCHAR(500) NOT NULL,
    body_tpl TEXT NOT NULL,
    default_docs JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at TIMESTAMP DEFAULT NOW()
);
"""

_SIGNATURE_BLOCK = (
    "Cordialmente,\n\n"
    "Ing. {c_name}\n"
    "Ingeniero Consultor Líder\n"
    "Celular / WhatsApp: {c_phone}\n"
    "Correo: {c_mail}"
)

DEFAULT_TEMPLATES: List[Dict[str, Any]] = [
    {
        "template_key": "full_package",
        "name": "Paquete Formal Completo (Oferta + Contrato + NDA + Cuenta)",
        "default_docs": ["OFFER", "CONTRACT", "NDA", "INVOICE"],
        "subject_tpl": "Formalización Convenio Plataforma {platform} — Oferta {prop_num}, Contrato CTR-{prop_num}, NDA y Cuenta {inv_num}",
        "body_tpl": (
            "Estimado(a) {contact}\n{role}\n{company}\n{city}\n\n"
            "Cordial saludo.\n\n"
            "Con el fin de formalizar el convenio de la plataforma SaaS {platform} y dejar trazabilidad documental oficial para la Junta Directiva y contabilidad, "
            "remito adjunto el paquete actualizado para revisión y firma:\n\n"
            "1. Oferta Comercial Formal N° {prop_num} (incluye desglose técnico de ingeniería del Setup por los 5 macroprocesos).\n"
            "2. Contrato de Prestación de Servicios Profesionales SaaS N° CTR-{prop_num} (incluye glosario técnico-normativo y exportación autónoma de datos).\n"
            "3. Acuerdo Bilateral de Confidencialidad y Protección de Datos N° NDA-CTR-{prop_num}.\n"
            "4. Cuenta de Cobro N° {inv_num} por concepto del anticipo del 50% del Setup ({inv_amt}), junto con mi RUT actualizado (No Responsable de IVA - Resp. 49) para DSE en Alegra.\n\n"
            "Para dar inicio formal a la fase de despliegue (Setup de 4 a 5 semanas), el paso siguiente es:\n"
            "- Suscribir el Contrato y el Acuerdo NDA (en dos ejemplares físicos o devolución firmada desde este correo oficial).\n"
            "- Efectuar el giro del anticipo ({inv_amt}) vía Bre-B ({bre_b}) o NEQUI ({nequi}), enviando el soporte en respuesta a este correo.\n\n"
            "Una vez verificados la firma y el anticipo, procederemos a suscribir el Acta de Inicio (ACTA-CTR-{prop_num}) con los insumos iniciales.\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
    {
        "template_key": "offer_only",
        "name": "Envío de Oferta Comercial (Propuesta Inicial)",
        "default_docs": ["OFFER"],
        "subject_tpl": "Oferta Comercial Formal N° {prop_num} — Plataforma {platform} ({company})",
        "body_tpl": (
            "Estimado(a) {contact}\n{role}\n{company}\n\n"
            "Cordial saludo.\n\n"
            "De acuerdo con nuestra conversación, adjunto la Oferta Comercial Formal N° {prop_num} para la implantación de la plataforma SaaS {platform}, "
            "incluyendo el alcance por los 5 macroprocesos, estudio comparativo de mercado, ahorro operativo estimado y desglose de ingeniería del Setup.\n\n"
            "Quedo atento a sus comentarios o para agendar una breve sesión de revisión con la Junta Directiva.\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
    {
        "template_key": "contract_nda",
        "name": "Envío de Contrato + Acuerdo NDA (Revisión y Firma)",
        "default_docs": ["CONTRACT", "NDA"],
        "subject_tpl": "Contrato CTR-{prop_num} y Acuerdo NDA — Plataforma {platform}",
        "body_tpl": (
            "Estimado(a) {contact}\n{role}\n{company}\n\n"
            "Cordial saludo.\n\n"
            "Adjunto para revisión y suscripción el Contrato de Prestación de Servicios Profesionales SaaS N° CTR-{prop_num} y el Acuerdo Bilateral de "
            "Confidencialidad y Protección de Datos N° NDA-CTR-{prop_num}, alineados integralmente con la Oferta {prop_num}.\n\n"
            "Una vez revisados, podemos coordinar la firma en dos ejemplares físicos o la remisión firmada desde este correo oficial.\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
    {
        "template_key": "invoice_billing",
        "name": "Envío de Cuenta de Cobro (Anticipo / Mensualidad + DSE)",
        "default_docs": ["INVOICE"],
        "subject_tpl": "Cuenta de Cobro N° {inv_num} — Convenio CTR-{prop_num} ({platform})",
        "body_tpl": (
            "Estimado(a) {contact} y Área Contable\n{company}\n\n"
            "Cordial saludo.\n\n"
            "Adjunto la Cuenta de Cobro N° {inv_num} por valor de {inv_amt} correspondiente al Convenio CTR-{prop_num} (Régimen Persona Natural No Responsable de IVA - 0%, "
            "apta para legalización mediante Documento Soporte Electrónico DSE en Alegra).\n\n"
            "Canales habilitados de pago:\n"
            "- Llave Bre-B (Celular): {bre_b}\n"
            "- Billetera Digital NEQUI: {nequi}\n\n"
            "Agradezco remitir el comprobante de transferencia en respuesta a este correo.\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
    {
        "template_key": "kickoff_act",
        "name": "Acta de Inicio y Solicitud de Insumos (Arranque Setup)",
        "default_docs": ["KICKOFF"],
        "subject_tpl": "Acta de Inicio ACTA-CTR-{prop_num} — Arranque Despliegue {platform}",
        "body_tpl": (
            "Estimado(a) {contact}\n{role}\n{company}\n\n"
            "Cordial saludo.\n\n"
            "Confirmado el anticipo y la firma del convenio, remito el Acta de Inicio N° ACTA-CTR-{prop_num} para formalizar el arranque de las semanas de Setup.\n\n"
            "Agradezco remitir en respuesta los 4 insumos iniciales indicados en el numeral 3 (catastro depurado, token API Alegra, datos del dominio/hosting y enlaces operativos).\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
    {
        "template_key": "uat_delivery",
        "name": "Notificación Formal Entrega a Pruebas UAT (15 días hábiles)",
        "default_docs": [],
        "subject_tpl": "Notificación Formal de Entrega a Pruebas (UAT) — Contrato CTR-{prop_num} ({platform})",
        "body_tpl": (
            "Estimado(a) {contact}\n{role}\n{company}\n\n"
            "Cordial saludo.\n\n"
            "En cumplimiento de la Cláusula Décima del Contrato CTR-{prop_num} y con plena validez conforme a la Ley 527 de 1999, notifico formalmente "
            "la Entrega a Pruebas de Aceptación de Usuario (UAT) de la plataforma {platform}.\n\n"
            "A partir de esta comunicación inicia el término de quince (15) días hábiles de validación funcional. Agradezco reportar por escrito a este correo "
            "cualquier observación técnica crítica dentro de dicho plazo.\n\n"
            + _SIGNATURE_BLOCK
        ),
    },
]


def ensure_mail_templates(cur) -> None:
    cur.execute(_DDL)
    for tpl in DEFAULT_TEMPLATES:
        cur.execute(
            """
            INSERT INTO crm_email_templates (template_key, name, subject_tpl, body_tpl, default_docs, is_system)
            VALUES (%s, %s, %s, %s, %s::jsonb, TRUE)
            ON CONFLICT (template_key) DO NOTHING;
            """,
            (tpl["template_key"], tpl["name"], tpl["subject_tpl"], tpl["body_tpl"], json.dumps(tpl["default_docs"])),
        )
    cur.execute(
        "UPDATE crm_email_templates SET body_tpl = REPLACE(body_tpl, 'C.C. {c_doc} · ', '') WHERE body_tpl LIKE '%C.C. {c_doc}%';"
    )


def list_mail_templates(cur) -> List[Dict[str, Any]]:
    ensure_mail_templates(cur)
    cur.execute("SELECT template_key, name, subject_tpl, body_tpl, default_docs, is_system FROM crm_email_templates ORDER BY is_system DESC, name ASC;")
    return [dict(r) for r in cur.fetchall()]


def save_mail_template(cur, payload: Dict[str, Any]) -> Dict[str, Any]:
    ensure_mail_templates(cur)
    name = str(payload.get("name") or "").strip()
    subject_tpl = str(payload.get("subject_tpl") or "").strip()
    body_tpl = str(payload.get("body_tpl") or "").strip()
    if not name or not subject_tpl:
        raise ValueError("El nombre y el asunto de la plantilla son obligatorios.")
    raw_key = str(payload.get("template_key") or "").strip().lower()
    key = re.sub(r"[^a-z0-9_]+", "_", raw_key or name.lower()).strip("_")[:55] or "custom_tpl"
    docs = payload.get("default_docs") if isinstance(payload.get("default_docs"), list) else []
    cur.execute(
        """
        INSERT INTO crm_email_templates (template_key, name, subject_tpl, body_tpl, default_docs, is_system, updated_at)
        VALUES (%s, %s, %s, %s, %s::jsonb, FALSE, NOW())
        ON CONFLICT (template_key) DO UPDATE SET
            name = EXCLUDED.name,
            subject_tpl = EXCLUDED.subject_tpl,
            body_tpl = EXCLUDED.body_tpl,
            default_docs = EXCLUDED.default_docs,
            updated_at = NOW()
        RETURNING template_key, name, subject_tpl, body_tpl, default_docs, is_system;
        """,
        (key, name, subject_tpl, body_tpl, json.dumps(docs)),
    )
    return dict(cur.fetchone())


def delete_mail_template(cur, template_key: str) -> None:
    ensure_mail_templates(cur)
    cur.execute("DELETE FROM crm_email_templates WHERE template_key = %s AND is_system = FALSE;", (template_key,))


def render_mail_template(cur, template_key: str, proposal_id: Optional[int] = None, to_email: str = "") -> Dict[str, Any]:
    ensure_mail_templates(cur)
    cur.execute("SELECT * FROM crm_email_templates WHERE template_key = %s;", (template_key,))
    tpl = cur.fetchone()
    if not tpl:
        raise ValueError("Plantilla no encontrada.")

    cur.execute("SELECT key, value FROM system_config;")
    cfg = {r["key"]: r["value"] for r in cur.fetchall()}

    prop, cust, inv = {}, {}, None
    if proposal_id:
        prop, cust, cfg = _load_deal_context(cur, proposal_id)
        cur.execute("SELECT invoice_number, amount FROM invoices WHERE proposal_id = %s ORDER BY id DESC LIMIT 1;", (proposal_id,))
        inv = cur.fetchone()
    elif to_email:
        cur.execute("SELECT * FROM customers WHERE LOWER(TRIM(email)) = LOWER(%s) LIMIT 1;", (to_email.strip(),))
        cust = dict(cur.fetchone() or {})

    inv_amt = float(inv["amount"]) if inv and inv.get("amount") else 1400000.0
    vars_map = {
        "{contact}": str(cust.get("contact_name") or "Representante Legal"),
        "{role}": str(cust.get("contact_role") or "Representante Legal"),
        "{company}": str(cust.get("company_name") or prop.get("client_name") or "Entidad Contratante"),
        "{city}": str(cust.get("city") or ""),
        "{platform}": str(cfg.get("platform_name") or "HIDRION"),
        "{prop_num}": str(prop.get("proposal_number") or "PROP-2026-001"),
        "{inv_num}": str(inv["invoice_number"]) if inv else "CC-2026-001",
        "{inv_amt}": f"${inv_amt:,.0f} COP",
        "{bre_b}": str(cfg.get("bre_b_key") or "3108182085"),
        "{nequi}": str(cfg.get("nequi_number") or "3124812295"),
        "{c_name}": str(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez"),
        "{c_doc}": str(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C."),
        "{c_phone}": str(cfg.get("company_phone") or "+57 312 4812295"),
        "{c_mail}": str(cfg.get("company_email") or "falarcon.apps2024@gmail.com"),
    }
    subject = str(tpl["subject_tpl"])
    body = str(tpl["body_tpl"])
    for k, v in vars_map.items():
        subject = subject.replace(k, v)
        body = body.replace(k, v)

    return {
        "template_key": tpl["template_key"],
        "to_email": cust.get("email") or to_email or "",
        "subject": subject,
        "body": body,
        "default_docs": list(tpl.get("default_docs") or []),
    }
