from datetime import date
from typing import Any, Dict, Optional
from fpdf import FPDF
from app.services.nda_clauses import build_nda_clauses
from app.services.pdf_generator import clean_latin1
from app.services.pdf_layout_helpers import draw_info_table, draw_signature_validity_note
from app.services.signature_stamp import stamp_consultant_signature


class NdaAgreementPdf(FPDF):
    def __init__(self, nda_num: str = "NDA-CTR-PROP-2026-023", consultant_footer: str = "", platform_name: str = "HIDRION"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.nda_num = clean_latin1(nda_num)
        self.consultant_footer = clean_latin1(consultant_footer)
        self.platform_name = clean_latin1(platform_name)

    def header(self):
        self.set_fill_color(18, 38, 58)
        self.rect(0, 0, 210, 14, "F")
        self.set_font("Helvetica", "B", 8.8)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 2)
        self.cell(118, 10, clean_latin1(f"{self.platform_name} · ACUERDO DE CONFIDENCIALIDAD Y PROTECCIÓN DE DATOS"))
        self.set_font("Helvetica", "B", 8)
        self.set_xy(132, 2)
        self.cell(64, 10, self.nda_num, align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.4)
        self.set_text_color(120, 125, 135)
        self.cell(130, 7, clean_latin1(self.consultant_footer), align="L")
        self.cell(52, 7, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_nda_pdf(
    proposal: Dict[str, Any],
    customer: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
    doc_override: Optional[Dict[str, Any]] = None,
) -> bytes:
    prop_num = proposal.get("proposal_number") or "PROP-2026-023"
    contract_num = f"CTR-{prop_num}"
    nda_num = f"NDA-{contract_num}"

    cfg = config or {}
    meta = (doc_override or {}).get("header_meta") or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    raw_prof = cfg.get("consultant_profession") or "Ingeniero Consultor Líder"
    c_prof = clean_latin1(raw_prof.replace("— CORALIS-PS", "").replace("CORALIS-PS", "").strip() or "Ingeniero Consultor Líder")
    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc

    cust = customer or {}
    platform_name = clean_latin1(meta.get("platform_name") or cfg.get("platform_name") or proposal.get("platform_name") or "HIDRION")
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or proposal.get("client_name") or "ENTIDAD CONTRATANTE")
    commercial_name = clean_latin1(cust.get("commercial_name") or "")
    customer_nit = clean_latin1(cust.get("nit") or proposal.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(meta.get("contact_name") or cust.get("contact_name") or "Representante Legal")
    city = clean_latin1(meta.get("city") or cust.get("city") or "Chiquinquirá, Boyacá")
    nda_date = clean_latin1(meta.get("nda_date") or str(proposal.get("created_at") or date.today().isoformat())[:10])
    post_years = int(meta.get("post_term_years") or 3)

    pdf = NdaAgreementPdf(nda_num=nda_num, consultant_footer=f"Ing. {c_name} · {doc_display} · {platform_name}", platform_name=platform_name)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 18, 16)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 11.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("ACUERDO BILATERAL DE CONFIDENCIALIDAD, HABEAS DATA Y PROPIEDAD INTELECTUAL"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 9.2)
    pdf.cell(178, 5, clean_latin1(f"ANEXO INTEGRAL AL CONTRATO {contract_num} · REFERENCIA {nda_num}"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    rows = [(f"EL CONTRATANTE: {commercial_name or company_name}", f"NIT: {customer_nit}", 118.0)]
    if commercial_name and company_name and commercial_name.upper() != company_name.upper():
        rows.append((f"RAZÓN SOCIAL LEGAL: {company_name}",))
    rows.extend([
        (f"REPRESENTANTE LEGAL: {contact_name}", f"DOMICILIO / FECHA: {city} · {nda_date}", 98.0),
        (f"EL CONSULTOR: {c_name.upper()} ({doc_display})", f"RESERVA POST-CONTRATO: {post_years} años", 118.0),
    ])
    draw_info_table(pdf, "IDENTIFICACIÓN DE LAS PARTES", rows, total_w=178.0, font_size=7.4, line_h=3.6)
    pdf.ln(3)

    intro = (doc_override or {}).get("intro_text") or (
        f"Entre {company_name} (NIT {customer_nit}), representada por {contact_name}, y {c_name.upper()} ({doc_display}), se celebra el presente "
        f"Acuerdo Bilateral de Confidencialidad, Protección de Datos (Ley 1581 de 2012 y Decreto 1074 de 2015) y Custodia de Propiedad Intelectual, "
        f"parte integrante del Contrato {contract_num}, regido por las siguientes cláusulas:"
    )
    pdf.set_font("Helvetica", "I", 7.3)
    pdf.set_text_color(60, 65, 75)
    pdf.multi_cell(178, 3.4, clean_latin1(intro))
    pdf.ln(2.5)

    raw_clauses = (doc_override or {}).get("clauses")
    clauses = [(c["title"], c["body"]) for c in raw_clauses] if isinstance(raw_clauses, list) and raw_clauses else build_nda_clauses(platform_name, post_years)
    for title, body in clauses:
        pdf.set_font("Helvetica", "B", 7.8)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(178, 4.3, clean_latin1(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 7.1)
        pdf.set_text_color(40, 45, 55)
        pdf.multi_cell(178, 3.1, clean_latin1(body))
        pdf.ln(1.6)

    pdf.ln(4)
    if pdf.get_y() > 240:
        pdf.add_page()
    y_sig = pdf.get_y()
    pdf.set_draw_color(18, 38, 58)
    pdf.line(18, y_sig + 16, 92, y_sig + 16)
    stamp_consultant_signature(pdf, cfg, x_center=141.0, y_line=y_sig + 16.0)
    pdf.line(104, y_sig + 16, 178, y_sig + 16)

    pdf.set_xy(18, y_sig + 18)
    pdf.set_font("Helvetica", "B", 8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(74, 4.5, clean_latin1("POR EL CONTRATANTE:"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(18, y_sig + 22.5)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(74, 4, clean_latin1(contact_name), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(18, y_sig + 26.5)
    pdf.cell(74, 3.5, clean_latin1(f"Representante Legal · NIT {customer_nit}"), align="C")

    pdf.set_xy(104, y_sig + 18)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(74, 4.5, clean_latin1("POR EL CONSULTOR:"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 22.5)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(74, 4, clean_latin1(c_name.upper()), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 26.5)
    pdf.cell(74, 3.5, clean_latin1(f"{doc_display} · {c_prof}"), align="C")

    draw_signature_validity_note(pdf, width=178.0, x=16.0, y=max(pdf.get_y() + 4.5, y_sig + 31.0))

    return bytes(pdf.output())
