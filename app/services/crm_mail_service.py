"""Servicio de Correo Comercial CRM: persistencia y sincronización IMAP filtrada por lista blanca de clientes."""
import email
import imaplib
import json
import re
from datetime import datetime
from email.header import decode_header
from email.utils import parseaddr, parsedate_to_datetime
from typing import Any, Dict, List, Optional, Tuple

_DDL = """
CREATE TABLE IF NOT EXISTS crm_emails (
    id SERIAL PRIMARY KEY,
    message_uid VARCHAR(180) UNIQUE,
    direction VARCHAR(16) NOT NULL,
    customer_nit VARCHAR(60),
    customer_name VARCHAR(240),
    proposal_id INTEGER,
    from_email VARCHAR(200) NOT NULL,
    to_email VARCHAR(300) NOT NULL,
    cc_email VARCHAR(300) DEFAULT '',
    subject VARCHAR(500) NOT NULL,
    body_text TEXT NOT NULL DEFAULT '',
    attachments_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_read BOOLEAN NOT NULL DEFAULT TRUE,
    occurred_at TIMESTAMP NOT NULL DEFAULT NOW()
);
"""


def ensure_mail_table(cur) -> None:
    cur.execute(_DDL)


def _decode_mime(raw: Optional[str]) -> str:
    if not raw:
        return ""
    parts = []
    for chunk, enc in decode_header(raw):
        if isinstance(chunk, bytes):
            parts.append(chunk.decode(enc or "utf-8", errors="replace"))
        else:
            parts.append(str(chunk))
    return "".join(parts).strip()


def _extract_body_and_attachments(msg) -> Tuple[str, List[str]]:
    text_body, html_body, att_names = "", "", []
    if msg.is_multipart():
        for part in msg.walk():
            cdisp = str(part.get("Content-Disposition") or "").lower()
            fname = part.get_filename()
            if fname or "attachment" in cdisp:
                att_names.append(_decode_mime(fname or "adjunto"))
                continue
            ctype = (part.get_content_type() or "").lower()
            payload = part.get_payload(decode=True)
            if not payload:
                continue
            charset = part.get_content_charset() or "utf-8"
            decoded = payload.decode(charset, errors="replace")
            if ctype == "text/plain" and not text_body:
                text_body = decoded
            elif ctype == "text/html" and not html_body:
                html_body = decoded
    else:
        payload = msg.get_payload(decode=True)
        if payload:
            charset = msg.get_content_charset() or "utf-8"
            decoded = payload.decode(charset, errors="replace")
            if (msg.get_content_type() or "").lower() == "text/html":
                html_body = decoded
            else:
                text_body = decoded

    if not text_body and html_body:
        clean = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html_body, flags=re.S | re.I)
        clean = re.sub(r"<br\s*/?>|</p>|</div>|</tr>", "\n", clean, flags=re.I)
        text_body = re.sub(r"<[^>]+>", "", clean)
        text_body = re.sub(r"\n{3,}", "\n\n", text_body).strip()
    return text_body.strip()[:25000], att_names


def _load_whitelist(cur) -> Dict[str, Tuple[str, str]]:
    """Retorna mapa email_lower -> (nit, nombre) únicamente de clientes/leads/envíos CRM."""
    wl: Dict[str, Tuple[str, str]] = {}
    cur.execute("SELECT nit, company_name, commercial_name, email FROM customers WHERE email IS NOT NULL AND TRIM(email) <> '';")
    for r in cur.fetchall():
        em = (r.get("email") or "").strip().lower()
        if "@" in em:
            wl[em] = (r.get("nit") or "", r.get("commercial_name") or r.get("company_name") or em)

    cur.execute("SELECT DISTINCT LOWER(TRIM(to_email)) AS em, customer_nit, customer_name FROM crm_emails WHERE direction = 'OUTBOUND';")
    for r in cur.fetchall():
        em = (r.get("em") or "").strip().lower()
        if "@" in em and em not in wl:
            wl[em] = (r.get("customer_nit") or "", r.get("customer_name") or em)

    cur.execute("SAVEPOINT sp_leads_wl;")
    try:
        cur.execute("SELECT email, company_name, full_name FROM leads WHERE email IS NOT NULL AND TRIM(email) <> '';")
        for r in cur.fetchall():
            em = (r.get("email") or "").strip().lower()
            if "@" in em and em not in wl:
                wl[em] = ("LEAD", r.get("company_name") or r.get("full_name") or em)
        cur.execute("RELEASE SAVEPOINT sp_leads_wl;")
    except Exception:
        cur.execute("ROLLBACK TO SAVEPOINT sp_leads_wl;")
    return wl


def record_outbound_email(
    cur,
    from_email: str,
    to_email: str,
    subject: str,
    body_text: str,
    attachments: List[str],
    cc_email: str = "",
    customer_nit: str = "",
    customer_name: str = "",
    proposal_id: Optional[int] = None,
) -> Dict[str, Any]:
    ensure_mail_table(cur)
    uid = f"OUT-{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}-{to_email.strip().lower()[:40]}"
    cur.execute(
        """
        INSERT INTO crm_emails (
            message_uid, direction, customer_nit, customer_name, proposal_id,
            from_email, to_email, cc_email, subject, body_text, attachments_json, is_read, occurred_at
        )
        VALUES (%s, 'OUTBOUND', %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb, TRUE, NOW())
        RETURNING *;
        """,
        (
            uid, customer_nit, customer_name, proposal_id,
            from_email.strip(), to_email.strip(), (cc_email or "").strip(),
            subject.strip(), body_text, json.dumps(attachments),
        ),
    )
    return dict(cur.fetchone())


def sync_whitelisted_imap(cur, cfg: Dict[str, Any], max_per_contact: int = 15) -> Dict[str, Any]:
    """Sincroniza vía IMAP (Gmail) únicamente correos provenientes de direcciones en lista blanca CRM."""
    ensure_mail_table(cur)
    user = (cfg.get("smtp_user") or cfg.get("company_email") or "").strip()
    password = (cfg.get("smtp_app_password") or "").replace(" ", "").strip()
    imap_host = (cfg.get("imap_host") or "imap.gmail.com").strip()
    if not user or not password:
        raise ValueError("Configura primero el correo y la Contraseña de Aplicación de Google.")

    whitelist = _load_whitelist(cur)
    if not whitelist:
        return {"synced": 0, "contacts_checked": 0}

    synced = 0
    with imaplib.IMAP4_SSL(imap_host, 993, timeout=20) as imap:
        imap.login(user, password)
        imap.select("INBOX", readonly=True)

        for contact_email, (nit, cname) in whitelist.items():
            typ, data = imap.search(None, "FROM", f'"{contact_email}"')
            if typ != "OK" or not data or not data[0]:
                continue
            msg_nums = data[0].split()[-max_per_contact:]
            for num in msg_nums:
                ftyp, mdata = imap.fetch(num, "(RFC822)")
                if ftyp != "OK" or not mdata or not isinstance(mdata[0], tuple):
                    continue
                parsed = email.message_from_bytes(mdata[0][1])
                raw_mid = (parsed.get("Message-ID") or "").strip()
                uid = raw_mid[:175] if raw_mid else f"IN-{contact_email}-{num.decode('ascii', 'ignore')}"
                _, sender_addr = parseaddr(parsed.get("From") or contact_email)
                _, to_addr = parseaddr(parsed.get("To") or user)
                subj = _decode_mime(parsed.get("Subject") or "(Sin asunto)")
                body_txt, att_list = _extract_body_and_attachments(parsed)
                try:
                    dt = parsedate_to_datetime(parsed.get("Date")) if parsed.get("Date") else datetime.utcnow()
                    if dt.tzinfo is not None:
                        dt = dt.astimezone().replace(tzinfo=None)
                except Exception:
                    dt = datetime.utcnow()

                cur.execute(
                    """
                    INSERT INTO crm_emails (
                        message_uid, direction, customer_nit, customer_name,
                        from_email, to_email, cc_email, subject, body_text, attachments_json, is_read, occurred_at
                    )
                    VALUES (%s, 'INBOUND', %s, %s, %s, %s, %s, %s, %s, %s::jsonb, FALSE, %s)
                    ON CONFLICT (message_uid) DO NOTHING
                    RETURNING id;
                    """,
                    (
                        uid, nit, cname, (sender_addr or contact_email).lower(),
                        to_addr or user, _decode_mime(parsed.get("Cc") or ""),
                        subj[:490], body_txt, json.dumps(att_list), dt,
                    ),
                )
                if cur.fetchone():
                    synced += 1

    return {"synced": synced, "contacts_checked": len(whitelist)}


def list_crm_emails(cur, folder: str = "inbox", search: str = "") -> Dict[str, Any]:
    ensure_mail_table(cur)
    where, params = ["1=1"], []
    f = (folder or "inbox").lower().strip()
    if f == "inbox":
        where.append("direction = 'INBOUND'")
    elif f == "sent":
        where.append("direction = 'OUTBOUND'")
    if search and search.strip():
        like = f"%{search.strip()}%"
        where.append("(subject ILIKE %s OR from_email ILIKE %s OR to_email ILIKE %s OR customer_name ILIKE %s OR body_text ILIKE %s)")
        params.extend([like, like, like, like, like])

    cur.execute(
        f"SELECT * FROM crm_emails WHERE {' AND '.join(where)} ORDER BY occurred_at DESC LIMIT 150;",
        params,
    )
    rows = []
    for r in cur.fetchall():
        d = dict(r)
        if d.get("occurred_at"):
            d["occurred_at"] = d["occurred_at"].isoformat()
        rows.append(d)

    cur.execute(
        """
        SELECT
            COUNT(*) FILTER (WHERE direction = 'INBOUND') AS inbox,
            COUNT(*) FILTER (WHERE direction = 'INBOUND' AND is_read = FALSE) AS unread,
            COUNT(*) FILTER (WHERE direction = 'OUTBOUND') AS sent
        FROM crm_emails;
        """
    )
    cnt = dict(cur.fetchone() or {})
    return {
        "messages": rows,
        "counts": {
            "inbox": int(cnt.get("inbox") or 0),
            "unread": int(cnt.get("unread") or 0),
            "sent": int(cnt.get("sent") or 0),
        },
    }
