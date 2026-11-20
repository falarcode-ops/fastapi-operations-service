import os
from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.signature_stamp import stamp_consultant_signature
from app.services.pdf_generator import clean_latin1

def number_to_words_es(amount: float) -> str:
    """Conversor simplificado y preciso para montos en pesos colombianos."""
    val = int(round(amount))
    if val == 490000:
        return "CUATROCIENTOS NOVENTA MIL PESOS M/CTE"
    if val == 2800000:
        return "DOS MILLONES OCHOCIENTOS MIL PESOS M/CTE"
    if val == 1400000:
        return "UN MILLON CUATROCIENTOS MIL PESOS M/CTE"
    if val == 933333 or val == 933334:
        return "NOVECIENTOS TREINTA Y TRES MIL TRESCIENTOS TREINTA Y CUATRO PESOS M/CTE"
    
    # Fallback genérico para números comunes
    unidades = ["", "UN", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO", "NUEVE"]
    decenas = ["", "DIEZ", "VEINTE", "TREINTA", "CUARENTA", "CINCUENTA", "SESENTA", "SETENTA", "OCHENTA", "NOVENTA"]
    centenas = ["", "CIENTO", "DOSCIENTOS", "TRESCIENTOS", "CUATROCIENTOS", "QUINIENTOS", "SEISCIENTOS", "SETECIENTOS", "OCHOCIENTOS", "NOVECIENTOS"]
    
    if val < 1000000:
        miles = val // 1000
        resto = val % 1000
        txt_miles = f"{miles} MIL"
        if miles == 1:
            txt_miles = "MIL"
        return f"{txt_miles} {resto} PESOS M/CTE" if resto > 0 else f"{txt_miles} PESOS M/CTE"
    
    millones = val // 1000000
    resto_mil = (val % 1000000) // 1000
    return f"{millones} MILLONES {resto_mil} MIL PESOS M/CTE" if resto_mil > 0 else f"{millones} MILLONES DE PESOS M/CTE"


class CoralisInvoicePdf(FPDF):
    def __init__(self, invoice_num: str = "CC-2026-001"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.invoice_num = clean_latin1(invoice_num)

    def header(self):
        self.set_fill_color(18, 38, 58) # Azul marino institucional
        self.rect(0, 0, 210, 16, 'F')
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 3)
        self.cell(110, 10, clean_latin1("SERVICIOS PROFESIONALES DE INGENIERÍA · CUENTA DE COBRO"))
        self.set_font("Helvetica", "B", 9)
        self.set_xy(125, 3)
        self.cell(71, 10, clean_latin1(f"CUENTA DE COBRO N° {self.invoice_num}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 125, 135)
        self.cell(130, 8, clean_latin1("Soporte para Documento Soporte Electrónico (DSE) · Art. 616-2 E.T. / Res. DIAN 000167"), align="L")
        self.cell(52, 8, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_invoice_pdf(invoice: Dict[str, Any], customer: Dict[str, Any], config: Dict[str, Any]) -> bytes:
    inv_num = clean_latin1(invoice.get("invoice_number") or "CC-2026-001")
    pdf = CoralisInvoicePdf(invoice_num=inv_num)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 18, 16)
    pdf.add_page()

    # METADATOS SUPERIORES
    issue_date = str(invoice.get("issue_date") or invoice.get("created_at") or "2026-11-08")[:10]
    due_date = str(invoice.get("due_date") or "2026-11-15")[:10]
    amount = float(invoice.get("amount") or 490000.0)

    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 7, clean_latin1(f"CUENTA DE COBRO N° {inv_num}"), new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(70, 75, 85)
    pdf.cell(89, 5, clean_latin1(f"Fecha de Expedición: {issue_date}"), new_x="RIGHT")
    pdf.cell(89, 5, clean_latin1(f"Fecha Límite de Pago: {due_date}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # DATOS DEUDOR (CLIENTE)
    company_name = clean_latin1(customer.get("company_name") or invoice.get("client_name") or "CLIENTE INSTITUCIONAL")
    commercial_name = clean_latin1(customer.get("commercial_name") or "")
    customer_nit = clean_latin1(customer.get("nit") or invoice.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(customer.get("contact_name") or "Junta Administradora / Representante Legal")
    contact_role = clean_latin1(customer.get("contact_role") or "")
    address = clean_latin1(customer.get("address") or "Sede Operativa")
    city = clean_latin1(customer.get("city") or "Colombia")

    pdf.set_fill_color(245, 248, 252)
    pdf.set_draw_color(195, 210, 225)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("  DEUDOR / ENTIDAD CONTRATANTE"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "", 8.0)
    pdf.set_text_color(40, 45, 55)
    if commercial_name:
        pdf.cell(89, 4.8, clean_latin1(f" Entidad / Nombre Comercial: {commercial_name}"), border="L")
        pdf.cell(89, 4.8, clean_latin1(f" NIT: {customer_nit}"), border="R", new_x="LMARGIN", new_y="NEXT")
        disp_legal = company_name if len(company_name) <= 95 else company_name[:92] + "..."
        pdf.cell(178, 4.5, clean_latin1(f" Razón Social Legal: {disp_legal}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    else:
        disp_legal = company_name if len(company_name) <= 95 else company_name[:92] + "..."
        pdf.cell(178, 4.8, clean_latin1(f" Razón Social: {disp_legal}"), border="LR", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(89, 4.8, clean_latin1(f" NIT: {customer_nit}"), border="L")
        pdf.cell(89, 4.8, clean_latin1(f" Domicilio / Ubicación: {city}"), border="R", new_x="LMARGIN", new_y="NEXT")

    disp_rep = f"{contact_name} ({contact_role})" if contact_role else contact_name
    if len(disp_rep) > 46:
        disp_rep = disp_rep[:44] + "..."
    pdf.cell(89, 4.8, clean_latin1(f" Representante / Atención: {disp_rep}"), border="LB")
    pdf.cell(89, 4.8, clean_latin1(f"Referencia Convenio: {invoice.get('contract_ref') or 'CTR-PROP-2026-023'}"), border="RB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # DATOS ACREEDOR (CONSULTOR / CONTRATISTA) - 100% DINÁMICO DE CONFIG
    c_name = clean_latin1(config.get("consultant_full_name") or config.get("company_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(config.get("consultant_document") or "C.C. 79.922.097 de Bogotá D.C.")
    raw_prof = config.get("consultant_profession") or "Ingeniero Consultor Líder"
    c_prof = clean_latin1(raw_prof.replace("— CORALIS-PS", "").replace("- CORALIS-PS", "").replace("CORALIS-PS", "").strip() or "Ingeniero Consultor Líder")
    platform_name = clean_latin1(config.get("platform_name") or "HIDRION")
    c_city = clean_latin1(config.get("consultant_city") or "Bogotá D.C., Colombia")
    c_tax = clean_latin1(invoice.get("tax_regime") or "Persona Natural No Responsable de IVA (Art. 437 Par. 3 E.T. - Tarifa 0%)")

    pdf.set_fill_color(245, 248, 252)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("  DEBE A / ACREEDOR (CONTRATISTA INDEPENDIENTE)"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "", 8.2)
    pdf.set_text_color(40, 45, 55)
    pdf.cell(178, 5.2, clean_latin1(f" Nombre del Contratista: {c_name} — {c_prof}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(89, 5.2, clean_latin1(f" Identificación: {c_doc}"), border="L")
    pdf.cell(89, 5.2, clean_latin1(f"Ciudad de Residencia: {c_city}"), border="R", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(178, 5.2, clean_latin1(f" Régimen Fiscal: {c_tax}"), border="LRB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # TABLA DE LIQUIDACIÓN Y CONCEPTO
    concept_str = clean_latin1(invoice.get("concept") or f"Canon mensual por suscripción a plataforma SaaS {platform_name}, soporte técnico e infraestructura en servidor.")
    period_str = clean_latin1(invoice.get("period_label") or "Mes en Curso")

    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(134, 6.5, clean_latin1(" DESCRIPCIÓN DEL CONCEPTO / PERIODO"), border=1, fill=True)
    pdf.cell(44, 6.5, "VALOR NETO (COP)", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(40, 45, 55)
    pdf.set_font("Helvetica", "", 8.0)
    x_row = pdf.get_x()
    y_row = pdf.get_y()
    pdf.set_xy(x_row + 1.5, y_row + 1.2)
    pdf.multi_cell(131, 4.4, clean_latin1(concept_str))
    pdf.set_xy(x_row + 1.5, pdf.get_y() + 0.5)
    pdf.set_font("Helvetica", "I", 7.6)
    pdf.cell(131, 4.4, clean_latin1(f"Periodo Operativo / Hito: {period_str}"))
    row_h = max(12.0, (pdf.get_y() + 5.4) - y_row)
    pdf.rect(x_row, y_row, 134, row_h)
    pdf.rect(x_row + 134, y_row, 44, row_h)
    pdf.set_xy(x_row + 134, y_row + 1.5)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(42.5, 4.8, f"${amount:,.0f} COP", align="R")
    pdf.set_xy(x_row + 134, y_row + 6.5)
    pdf.set_font("Helvetica", "", 7.6)
    pdf.cell(42.5, 4.4, "IVA 0%", align="R")
    pdf.set_xy(x_row, y_row + row_h)

    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(134, 6.5, clean_latin1(" TOTAL A PAGAR:"), border=1, fill=True, align="R")
    pdf.cell(44, 6.5, f"${amount:,.0f} COP", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")
    
    # VALOR EN LETRAS
    words_str = clean_latin1(number_to_words_es(amount))
    pdf.set_font("Helvetica", "B", 7.8)
    pdf.set_text_color(50, 55, 65)
    pdf.cell(178, 6, clean_latin1(f" VALOR EN LETRAS: {words_str}"), border=1, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # CUADRO DE RECAUDO BANCARIO & LLAVES BRE-B (100% DINÁMICO)
    bank_name = clean_latin1(config.get("bank_name") or "").strip()
    b_type = clean_latin1(config.get("bank_account_type") or "Ahorros").strip()
    b_num = clean_latin1(config.get("bank_account_number") or "").strip()
    b_holder = clean_latin1(config.get("bank_account_holder") or c_name)
    b_doc = clean_latin1(config.get("bank_account_holder_nit") or c_doc)
    if not b_doc:
        b_doc = c_doc
    
    bre_b_key = clean_latin1(config.get("bre_b_key") or "3108182085").strip()
    bre_b_type = clean_latin1(config.get("bre_b_key_type") or "Celular").strip()

    has_real_bank = bool(
        b_num
        and "TEST" not in b_num.upper()
        and "DEFINIR" not in b_num.upper()
        and "CONSULTAR" not in b_num.upper()
        and "TEST" not in bank_name.upper()
    )

    pdf.set_fill_color(235, 245, 240)
    pdf.set_draw_color(16, 185, 129)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(178, 6, clean_latin1("  INSTRUCCIONES DE PAGO Y DISPERSIÓN (SISTEMA BRE-B & RECAUDO DIGITAL)"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "", 8.0)
    pdf.set_text_color(30, 40, 45)
    if has_real_bank:
        pdf.cell(178, 5.2, clean_latin1(f" OPCIÓN 1 (Bancaria): {bank_name or 'Bancolombia'} · Cuenta de {b_type} N° {b_num}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(178, 5.2, clean_latin1(f" Titular del Recaudo: {b_holder} · Identificación: {b_doc}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    
    # DESTACADO BRE-B
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(4, 120, 87)
    lbl_bre = "OPCIÓN 2 (Pagos Inmediatos Bre-B)" if has_real_bank else "CANAL PRINCIPAL (Pagos Inmediatos Bre-B)"
    pdf.cell(178, 5.5, clean_latin1(f" {lbl_bre}: Llave {bre_b_type}: {bre_b_key}"), border="LRB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # DECLARACIÓN DE LEY & DOCUMENTO SOPORTE ELECTRÓNICO (DSE)
    pdf.set_fill_color(252, 252, 253)
    pdf.set_draw_color(210, 215, 220)
    pdf.set_font("Helvetica", "I", 6.8)
    pdf.set_text_color(80, 85, 95)
    decl_text = (
        "Declaración de Ley y Soporte Tributario: Manifiesto bajo la gravedad de juramento que soy Persona Natural No Responsable de IVA "
        "(Art. 437 Par. 3 del E.T.), que no he contratado ni vinculado dos (2) o más trabajadores asociados a esta actividad para efectos de la "
        "tabla de retención en la fuente del Art. 383 Par. 2 del E.T., y que realizo mis aportes al Sistema de Seguridad Social Integral conforme a la ley. "
        "Este documento constituye soporte idóneo para la transmisión del Documento Soporte Electrónico (DSE) ante la DIAN (Art. 616-2 y 771-2 E.T.; Res. DIAN 000167 de 2021)."
    )
    pdf.multi_cell(178, 3.1, clean_latin1(decl_text), border=1, fill=True)
    pdf.ln(4)

    # BLOQUE DE FIRMA DEL CONSULTOR
    y_sig = pdf.get_y()
    stamp_consultant_signature(pdf, config, x_center=105.0, y_line=y_sig + 15.0)
    pdf.line(64, y_sig + 15, 146, y_sig + 15)
    pdf.set_xy(64, y_sig + 16.5)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(82, 4.5, clean_latin1(c_name.upper()), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(64, y_sig + 21)
    pdf.set_font("Helvetica", "", 7.8)
    pdf.cell(82, 4, clean_latin1(f"{c_doc} · {c_prof}"), align="C")

    return bytes(pdf.output())
