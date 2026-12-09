from datetime import date
from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.signature_stamp import stamp_consultant_signature
from app.services.pdf_generator import clean_latin1
from app.services.pdf_layout_helpers import draw_info_table, draw_signature_validity_note


class KickoffActPdf(FPDF):
    def __init__(self, act_num: str = "ACTA-CTR-PROP-2026-023", consultant_footer: str = "", platform_name: str = "HIDRION"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.act_num = clean_latin1(act_num)
        self.consultant_footer = clean_latin1(consultant_footer)
        self.platform_name = clean_latin1(platform_name)

    def header(self):
        self.set_fill_color(18, 38, 58)
        self.rect(0, 0, 210, 14, "F")
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 2)
        self.cell(115, 10, clean_latin1(f"{self.platform_name} · ACTA DE INICIO DE EJECUCIÓN CONTRACTUAL"))
        self.set_font("Helvetica", "B", 8)
        self.set_xy(130, 2)
        self.cell(66, 10, self.act_num, align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(120, 125, 135)
        foot = self.consultant_footer or "Ing. Fabián Andrés Alarcón Chávez · No Responsable de IVA (0%)"
        self.cell(130, 7, clean_latin1(foot), align="L")
        self.cell(52, 7, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_kickoff_pdf(
    proposal: Dict[str, Any],
    customer: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
    doc_override: Optional[Dict[str, Any]] = None,
) -> bytes:
    ovr = doc_override or {}
    ovr_meta = ovr.get("header_meta") or {}
    prop_num = proposal.get("proposal_number") or "PROP-2026-023"
    contract_num = f"CTR-{prop_num}"
    act_num = f"ACTA-{contract_num}"

    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    raw_prof = cfg.get("consultant_profession") or "Ingeniero Consultor Líder"
    c_prof = clean_latin1(raw_prof.replace("— CORALIS-PS", "").replace("- CORALIS-PS", "").replace("CORALIS-PS", "").strip() or "Ingeniero Consultor Líder")
    platform_name = clean_latin1(ovr_meta.get("platform_name") or cfg.get("platform_name") or proposal.get("platform_name") or "HIDRION")
    bre_b_key = clean_latin1(cfg.get("bre_b_key") or "3108182085")
    nequi_num = clean_latin1(cfg.get("nequi_number") or "3124812295")

    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    consultant_footer = f"Ing. {c_name} · {doc_display} · Plataforma {platform_name}"

    cust = customer or {}
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or proposal.get("client_name") or "ENTIDAD CONTRATANTE")
    commercial_name = clean_latin1(cust.get("commercial_name") or "")
    customer_nit = clean_latin1(cust.get("nit") or proposal.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(ovr_meta.get("contact_name") or cust.get("contact_name") or "Representante Legal")
    city = clean_latin1(ovr_meta.get("city") or cust.get("city") or "Chiquinquirá, Boyacá")
    today_str = clean_latin1(str(ovr_meta.get("act_date") or date.today().isoformat())[:10])
    adv_amt = float(ovr_meta.get("advance_amount") if ovr_meta.get("advance_amount") is not None else 1400000)
    bal_amt = float(ovr_meta.get("balance_amount") if ovr_meta.get("balance_amount") is not None else 1400000)

    pdf = KickoffActPdf(act_num=act_num, consultant_footer=consultant_footer, platform_name=platform_name)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 18, 16)
    pdf.add_page()

    # TÍTULO
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("ACTA DE INICIO DE EJECUCIÓN Y PUESTA EN MARCHA (SETUP)"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "B", 9.5)
    pdf.cell(178, 5, clean_latin1(f"PLATAFORMA SAAS {platform_name} · CONTRATO N° {contract_num}"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # CUADRO DE IDENTIFICACIÓN (Multilínea sin solapamientos)
    kickoff_rows = [
        (f"CONTRATANTE: {commercial_name or company_name}", f"NIT: {customer_nit}", 118.0),
    ]
    if commercial_name and company_name and commercial_name.upper() != company_name.upper():
        kickoff_rows.append((f"RAZÓN SOCIAL LEGAL: {company_name}",))
    kickoff_rows.extend([
        (f"REPRESENTANTE LEGAL: {contact_name}", f"FECHA DEL ACTA: {today_str}", 118.0),
        (f"CONTRATISTA: {c_name.upper()} ({doc_display})", f"CIUDAD: {city}", 118.0),
        (f"ANTICIPO 50% SETUP: ${adv_amt:,.0f} COP (CC-2026-001)", f"SALDO 50% UAT: ${bal_amt:,.0f} COP", 118.0),
    ])
    draw_info_table(pdf, "1. IDENTIFICACIÓN DEL CONVENIO Y PARTES", kickoff_rows, total_w=178.0, font_size=7.5, line_h=3.7)
    pdf.ln(3.5)

    # SECCIÓN 2: CONDICIÓN PRECEDENTE
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5, clean_latin1("2. CONSTANCIA DE ARRANQUE Y CONDICIÓN PRECEDENTE"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 7.6)
    pdf.set_text_color(40, 45, 55)
    intro_k = ovr.get("intro_text") or (
        f"Las partes suscriben la presente Acta de Inicio para formalizar el arranque del despliegue de la plataforma SaaS {platform_name} "
        f"bajo los términos del Contrato {contract_num}. Se deja constancia expresa de que el inicio efectivo de las actividades de ingeniería "
        f"y parametrización (Setup) queda perfeccionado una vez verificados: (a) la suscripción del Contrato {contract_num}; (b) el recaudo efectivo "
        f"del anticipo del 50% ($1.400.000 COP, Cuenta de Cobro CC-2026-001, Llave Bre-B {bre_b_key} o NEQUI {nequi_num}); y (c) la entrega de los insumos iniciales "
        f"por parte de EL CONTRATANTE listados en el numeral 3."
    )
    pdf.multi_cell(178, 3.6, clean_latin1(intro_k))
    pdf.ln(2.5)

    # SECCIÓN 3: CHECKLIST DE INSUMOS DEL CONTRATANTE
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5, clean_latin1("3. INSUMOS INICIALES A CARGO DEL CONTRATANTE (PARA DESPLIEGUE DE SETUP)"), new_x="LMARGIN", new_y="NEXT")

    raw_chk = ovr.get("checklist")
    checklist = [(c.get("item", ""), c.get("desc", ""), c.get("status", "[  ] Entregado")) for c in raw_chk] if isinstance(raw_chk, list) and raw_chk else [
        ("Catastro de Suscriptores y Saldos Depurados", "Hojas de cálculo/BD validadas por el Acueducto (Cláusula 13a).", "[  ] Entregado"),
        ("Acceso y Token API de Software Contable ALEGRA", "Plan activo con API gestionado por el cliente (Cláusula 20a).", "[  ] Entregado"),
        ("Dominio Web Institucional y Hosting de Página Web", "Adquiridos y costeados por el cliente (Cláusula 4a).", "[  ] Entregado"),
        ("Designación de 4 Enlaces Operativos y Canales", "Junta, Contadora, Analista Admin. y Fontanero (Telegram/Correo).", "[  ] Entregado"),
    ]
    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.3)
    pdf.cell(68, 5.2, clean_latin1(" INSUMO / REQUISITO"), border=1, fill=True)
    pdf.cell(82, 5.2, clean_latin1(" ALCANCE Y RESPONSABILIDAD"), border=1, fill=True)
    pdf.cell(28, 5.2, clean_latin1("ESTADO"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    for idx, (item, desc, st) in enumerate(checklist):
        pdf.set_fill_color(248, 250, 253) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_text_color(35, 40, 50)
        pdf.set_font("Helvetica", "B", 7.1)
        pdf.cell(68, 5.2, clean_latin1(f" {item}"), border=1, fill=True)
        pdf.set_font("Helvetica", "", 7.0)
        pdf.cell(82, 5.2, clean_latin1(f" {desc}"), border=1, fill=True)
        pdf.cell(28, 5.2, clean_latin1(st), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # SECCIÓN 4: CRONOGRAMA MACRO Y REGLAS DE GO-LIVE
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5, clean_latin1("4. CRONOGRAMA MACRO DE SETUP Y REGLAS DE PUESTA EN MARCHA (GO-LIVE)"), new_x="LMARGIN", new_y="NEXT")

    raw_ph = ovr.get("phases")
    phases = [(p.get("title", ""), p.get("detail", "")) for p in raw_ph] if isinstance(raw_ph, list) and raw_ph else [
        ("Fase 1 (Semanas 1 - 2)", f"Alistamiento en servidor gestionado por el contratista, migración de catastro depurado e integración API ALEGRA."),
        ("Fase 2 (Semanas 3 - 4)", f"Parametrización de los 5 macroprocesos de {platform_name}: Dirección, Comercial/PQRS/Telegram-n8n, Admin./Bodega, Financiero y PWA Móvil Offline."),
        ("Fase 3 (Semanas 4 - 5)", "Notificación escrita de Entrega a Pruebas (UAT) con credenciales + plazo improrrogable de 15 días hábiles (Cláusula 10a · Ley 527/1999)."),
        ("Hito Go-Live y Pagos", "Con la aceptación expresa, tácita (día hábil 15) o uso real: (1) pago saldo 50% Setup ($1.400.000 COP) en 5 días calendario; (2) inicio 1a mensualidad ($490.000 COP/mes) y conteo de 36 meses."),
    ]
    for ph, detail in phases:
        pdf.set_font("Helvetica", "B", 7.4)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(38, 4.5, clean_latin1(f"• {ph}:"))
        pdf.set_font("Helvetica", "", 7.3)
        pdf.set_text_color(40, 45, 55)
        pdf.multi_cell(140, 4.0, clean_latin1(detail))
        pdf.ln(0.8)

    pdf.ln(2)
    pdf.set_font("Helvetica", "I", 7.3)
    pdf.set_text_color(60, 65, 75)
    closing_txt = ovr.get("closing_text") or (
        f"En constancia de lo anterior y ratificando la vigencia del Contrato {contract_num} (propiedad intelectual, dominio/hosting del "
        f"contratante, obligación de medios, Ley 1581/2012, Ley 527/1999, Decreto 2364/2012, DSE Res. 000167/2021, API terceros, intangibilidad "
        f"y permanencia de 36 meses), firman dos ejemplares físicos o electrónicos válidos conforme al Art. 244 CGP."
    )
    pdf.multi_cell(178, 3.5, clean_latin1(closing_txt))

    # BLOQUE DE FIRMAS
    pdf.ln(5)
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
    pdf.cell(74, 4.5, clean_latin1("POR EL CONTRATISTA:"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 22.5)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(74, 4, clean_latin1(c_name.upper()), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(104, y_sig + 26.5)
    pdf.cell(74, 3.5, clean_latin1(f"{doc_display} · {c_prof}"), align="C")

    draw_signature_validity_note(pdf, width=178.0, x=16.0, y=max(pdf.get_y() + 4.5, y_sig + 30.8))

    return bytes(pdf.output())
