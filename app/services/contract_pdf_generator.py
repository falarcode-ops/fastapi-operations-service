import os
from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.signature_stamp import stamp_consultant_signature
from app.services.pdf_generator import clean_latin1
from app.services.contract_clauses import build_contract_clauses, build_contract_glossary
from app.services.pdf_layout_helpers import draw_info_table, draw_signature_validity_note

class CoralisContractPdf(FPDF):
    def __init__(self, contract_num: str = "CTR-PROP-2026-001", consultant_footer: str = "", platform_name: str = "HIDRION"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.contract_num = clean_latin1(contract_num)
        self.consultant_footer = clean_latin1(consultant_footer)
        self.platform_name = clean_latin1(platform_name)

    def header(self):
        self.set_fill_color(18, 38, 58) # Azul marino institucional
        self.rect(0, 0, 210, 14, 'F')
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 2)
        self.cell(110, 10, clean_latin1(f"{self.platform_name} · CONTRATO DE PRESTACIÓN DE SERVICIOS PROFESIONALES"))
        self.set_font("Helvetica", "B", 8)
        self.set_xy(125, 2)
        self.cell(71, 10, clean_latin1(f"{self.contract_num}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(120, 125, 135)
        foot = self.consultant_footer or "Ing. Fabián Andrés Alarcón Chávez · Consultor Líder · No Responsable de IVA (0%)"
        self.cell(130, 7, clean_latin1(foot), align="L")
        self.cell(52, 7, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_contract_pdf(
    proposal: Dict[str, Any],
    customer: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
    doc_override: Optional[Dict[str, Any]] = None,
) -> bytes:
    ovr = doc_override or {}
    ovr_meta = ovr.get("header_meta") or {}
    prop_num = proposal.get("proposal_number") or "PROP-2026-001"
    contract_num = f"CTR-{prop_num}"
    
    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    raw_prof = cfg.get("consultant_profession") or "Ingeniero Consultor Líder"
    c_prof = clean_latin1(raw_prof.replace("— CORALIS-PS", "").replace("- CORALIS-PS", "").replace("CORALIS-PS", "").strip() or "Ingeniero Consultor Líder")
    platform_name = clean_latin1(ovr_meta.get("platform_name") or cfg.get("platform_name") or proposal.get("platform_name") or "HIDRION")
    c_email = clean_latin1(cfg.get("company_email") or "falarcon.apps2024@gmail.com")
    c_phone = clean_latin1(cfg.get("company_phone") or "+57 312 4812295")
    c_city = clean_latin1(cfg.get("consultant_city") or "Bogotá D.C., Colombia")

    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    consultant_footer = f"Ing. {c_name} · {doc_display} · No Responsable de IVA (0%)"

    cust = customer or {}
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or proposal.get("client_name") or "ENTIDAD CONTRATANTE")
    commercial_name = clean_latin1(cust.get("commercial_name") or "")
    customer_nit = clean_latin1(cust.get("nit") or proposal.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(ovr_meta.get("contact_name") or cust.get("contact_name") or "Representante Legal / Junta Administradora")
    contact_role = clean_latin1(cust.get("contact_role") or "Representante Legal")
    city = clean_latin1(ovr_meta.get("city") or cust.get("city") or "Chiquinquirá, Boyacá")
    address = clean_latin1(ovr_meta.get("address") or cust.get("address") or "Vereda Sucre Oriental, Sector El Triángulo")
    email = clean_latin1(cust.get("email") or "comercial@entidad.gov.co")
    phone = clean_latin1(cust.get("phone") or "—")

    def_impl = 2800000.0 if "SUITE" in (proposal.get("title") or "").upper() else float(proposal.get("estimated_value") or 2800000.0)
    def_mo = 490000.0 if "SUITE" in (proposal.get("title") or "").upper() else 0.0
    impl_val = float(ovr_meta.get("setup_price") if ovr_meta.get("setup_price") is not None else def_impl)
    monthly_val = float(ovr_meta.get("monthly_price") if ovr_meta.get("monthly_price") is not None else def_mo)
    term_mo = int(ovr_meta.get("term_months") or 36)

    pdf = CoralisContractPdf(contract_num=contract_num, consultant_footer=consultant_footer, platform_name=platform_name)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 18, 16)
    pdf.add_page()

    # TÍTULO PRINCIPAL
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1(f"CONTRATO DE PRESTACIÓN DE SERVICIOS PROFESIONALES DE INGENIERÍA"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(178, 5, clean_latin1(f"MODELO SOFTWARE AS A SERVICE (SaaS) · CONTRATO N° {contract_num}"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # TABLA RESUMEN DE IDENTIFICACIÓN (Multilínea sin solapamientos)
    disp_c = f"{contact_name} ({contact_role})" if contact_role and contact_role.upper() != "REPRESENTANTE LEGAL" else contact_name
    summary_rows = [
        (f"CONTRATANTE: {commercial_name or company_name}", f"NIT: {customer_nit}", 118.0),
    ]
    if commercial_name and company_name and commercial_name.upper() != company_name.upper():
        summary_rows.append((f"RAZÓN SOCIAL LEGAL: {company_name}",))
    summary_rows.extend([
        (f"REPRESENTANTE LEGAL: {disp_c}", f"DOMICILIO: {city} · {address}", 96.0),
        (f"CONTRATISTA: {c_name.upper()}", f"IDENTIFICACIÓN: {doc_display}", 96.0),
        (f"VALOR SETUP: ${impl_val:,.0f} COP (50% anticipo / 50% UAT)", f"MENSUALIDAD (SaaS & Soporte): ${monthly_val:,.0f} COP/mes", 96.0),
        (f"PERMANENCIA: {term_mo} meses (desde Puesta en Marcha)", "RÉGIMEN FISCAL: No Responsable de IVA (0% · DSE)", 96.0),
    ])
    draw_info_table(pdf, "CUADRO RESUMEN DE IDENTIFICACIÓN CONTRACTUAL", summary_rows, total_w=178.0, font_size=7.4, line_h=3.6)
    pdf.ln(3)

    # CONSIDERANDOS
    pdf.set_font("Helvetica", "I", 7.2)
    pdf.set_text_color(60, 65, 75)
    intro_p = ovr.get("intro_text") or (
        f"Entre los suscritos a saber: por una parte, {company_name}, identificada con el NIT {customer_nit}, representada legalmente por "
        f"{contact_name}, quien en adelante se denominará EL CONTRATANTE; y por la otra, {c_name.upper()}, identificado con {doc_display}, "
        f"Ingeniero Consultor Líder quien en adelante se denominará EL CONTRATISTA, hemos acordado celebrar el presente Contrato de Prestación de Servicios Profesionales "
        f"de Ingeniería y Suministro de Software as a Service (SaaS), previas consideraciones de necesidad operativa y capacidad técnica, regulado por las siguientes:"
    )
    pdf.multi_cell(178, 3.2, clean_latin1(intro_p))
    pdf.ln(2)

    # CLAUSULADO FORMAL (Desacoplado en app/services/contract_clauses.py o personalizado)
    raw_clauses = ovr.get("clauses")
    clauses = [(c.get("title", ""), c.get("body", "")) for c in raw_clauses] if isinstance(raw_clauses, list) and raw_clauses else build_contract_clauses(
        city=city, address=address, email=email, phone=phone,
        consultant_city=c_city, platform_name=platform_name,
        consultant_email=c_email, consultant_phone=c_phone,
    )

    for title, text in clauses:
        pdf.set_font("Helvetica", "B", 7.8)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(178, 4.2, clean_latin1(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 7.0)
        pdf.set_text_color(40, 45, 55)
        pdf.multi_cell(178, 2.9, clean_latin1(text))
        pdf.ln(1.1)

    # GLOSARIO TÉCNICO Y NORMATIVO EN LETRA PEQUEÑA (Anexo Interpretativo Vinculante)
    if pdf.get_y() > 205:
        pdf.add_page()
    else:
        pdf.ln(2.0)
    pdf.set_fill_color(236, 244, 252)
    pdf.set_draw_color(195, 210, 225)
    pdf.set_font("Helvetica", "B", 7.4)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5.2, clean_latin1("  GLOSARIO TÉCNICO, OPERATIVO Y NORMATIVO DE SIGLAS (ANEXO INTERPRETATIVO)"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(250, 252, 255)
    pdf.set_draw_color(200, 215, 230)
    pdf.set_font("Helvetica", "", 5.8)
    pdf.set_text_color(45, 50, 60)
    glossary_lines = [f"- {term}: {defn}" for term, defn in build_contract_glossary()]
    pdf.multi_cell(178, 2.55, clean_latin1("\n".join(glossary_lines)), border=1, fill=True)

    # BLOQUE DE FIRMAS
    pdf.ln(3.0)
    if pdf.get_y() > 246:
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
    pdf.cell(74, 4, clean_latin1(f"{contact_name}"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(18, y_sig + 26.5)
    signer_label = commercial_name if commercial_name else company_name
    if pdf.get_string_width(clean_latin1(f"Representante Legal · {signer_label}")) > 72:
        pdf.multi_cell(74, 3.2, clean_latin1(f"Representante Legal\n{signer_label[:42]}"), align="C")
    else:
        pdf.cell(74, 3.5, clean_latin1(f"Representante Legal · {signer_label}"), align="C")

    pdf.set_xy(104, y_sig + 18)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(74, 4.5, clean_latin1("POR EL CONTRATISTA:"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 22.5)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(74, 4, clean_latin1(f"{c_name.upper()}"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 26.5)
    pdf.cell(74, 3.5, clean_latin1(f"{doc_display} · {c_prof}"), align="C")

    draw_signature_validity_note(pdf, width=178.0, x=16.0, y=max(pdf.get_y() + 4.5, y_sig + 31.0))

    return bytes(pdf.output())
