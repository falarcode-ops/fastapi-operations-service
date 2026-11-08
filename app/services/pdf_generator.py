import os
from typing import Dict, Any, Optional
from fpdf import FPDF

def clean_latin1(text: str) -> str:
    if not text:
        return ""
    replacements = {
        "\u2022": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text.encode("latin-1", errors="replace").decode("latin-1")

class CoralisProposalPdf(FPDF):
    def __init__(self, doc_type: str = "OFERTA COMERCIAL FORMAL", doc_num: str = "PROP-2026-001"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.doc_type = clean_latin1(doc_type)
        self.doc_num = clean_latin1(doc_num)

    def header(self):
        # Franja superior institucional
        self.set_fill_color(18, 38, 58) # Azul marino institucional
        self.rect(0, 0, 210, 16, 'F')
        
        # Título de encabezado
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.set_xy(12, 3)
        self.cell(100, 10, clean_latin1("CORALIS-PS · SERVICIOS PROFESIONALES DE INGENIERÍA"), new_x="RIGHT")
        
        self.set_font("Helvetica", "B", 8.5)
        self.set_xy(115, 3)
        self.cell(83, 10, clean_latin1(f"{self.doc_type} | {self.doc_num}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(210, 215, 220)
        self.line(12, self.get_y(), 198, self.get_y())
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(110, 115, 125)
        self.cell(120, 8, clean_latin1("Ing. Fabián Andrés Alarcón Chávez · C.C. 1.018.423.637 · No Responsable de IVA (0%)"), align="L")
        self.cell(66, 8, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_offer_pdf(offer: Dict[str, Any], customer: Optional[Dict[str, Any]] = None) -> bytes:
    doc_type = clean_latin1(offer.get("doc_type", "OFERTA COMERCIAL FORMAL"))
    doc_num = clean_latin1(offer.get("offer_number") or offer.get("proposal_number") or offer.get("pre_quote_number") or "PROP-2026-001")
    
    cust = customer or {}
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or offer.get("client_name") or "CLIENTE INSTITUCIONAL")
    customer_nit = clean_latin1(cust.get("nit") or offer.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(cust.get("contact_name") or "Junta Administradora / Dirección General")
    city = clean_latin1(cust.get("city") or "Colombia")
    email = clean_latin1(cust.get("email") or "—")
    phone = clean_latin1(cust.get("phone") or "—")

    pdf = CoralisProposalPdf(doc_type=doc_type, doc_num=doc_num)
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=18)

    # 1. Metadatos de la Oferta
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 7, clean_latin1(f"{doc_type} N° {doc_num}"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(70, 75, 85)
    created_at = clean_latin1((offer.get("created_at") or "2026-11-06")[:10])
    validity = offer.get("validity_days") or 30
    salesperson = clean_latin1(offer.get("salesperson") or "Ing. Fabián Andrés Alarcón Chávez")
    pdf.cell(93, 5, clean_latin1(f"Fecha de Emisión: {created_at}"), new_x="RIGHT")
    pdf.cell(93, 5, clean_latin1(f"Validez Comercial: {validity} días calendario"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(93, 5, clean_latin1(f"Consultor Líder: {salesperson}"), new_x="RIGHT")
    pdf.cell(93, 5, clean_latin1("Régimen Fiscal: Persona Natural No Responsable de IVA (0%)"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # 2. Tarjeta del Cliente
    pdf.set_fill_color(244, 247, 250)
    pdf.set_draw_color(190, 205, 220)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6, clean_latin1("  DATOS DE LA ENTIDAD / CLIENTE RECEPTOR"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(40, 45, 55)
    pdf.cell(186, 5.5, clean_latin1(f" Entidad / Razón Social: {company_name}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(93, 5.5, clean_latin1(f" NIT / Identificación: {customer_nit}"), border="L")
    pdf.cell(93, 5.5, clean_latin1(f"Atención / Contacto: {contact_name}"), border="R", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(93, 5.5, clean_latin1(f" Ubicación: {city}"), border="LB")
    pdf.cell(93, 5.5, clean_latin1(f"Contacto / Teléfono: {phone}"), border="RB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 3. Paquete y Alcance
    pkg_code = clean_latin1(offer.get("package_code") or offer.get("title") or "SUITE-PYME-OPS")
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6, clean_latin1(f"ALCANCE DEL SERVICIO: {pkg_code}"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(50, 55, 65)
    if "SUITE" in pkg_code.upper() or "TRIANGULO" in company_name.upper():
        scope_text = (
            "Implantación de Suite Operativa Integral para Acueducto / PYME: (1) PWA Móvil de Lecturas en Campo con "
            "operación 100% Offline-First y captura fotográfica de evidencia; (2) Dashboard Central Web para gestión de suscriptores, "
            "monitoreo de cartera y órdenes de corte/reconexión; (3) Integración bidireccional API con software contable ALEGRA para "
            "facturación desatendida y conciliación; (4) Automatización de notificaciones WhatsApp y reportes n8n."
        )
    elif "TIER 1" in pkg_code.upper() or "TIER1" in pkg_code.upper():
        scope_text = (
            "Diagnóstico Operativo & Automatización de Entrada (Quick-Win): Mapeo de flujo de valor (VSM), estandarización de 1 "
            "procedimiento crítico y despliegue de 1 flujo de automatización n8n con garantía y transferencia técnica."
        )
    elif "TIER 2" in pkg_code.upper() or "TIER2" in pkg_code.upper():
        scope_text = (
            "Transformación Operativa Integral & Telemetría BI: Estandarización de procesos clave, despliegue de suite de hasta 4 "
            "automatizaciones n8n/Python y diseño de Cuadro de Mando en Power BI Service con actualización programada."
        )
    else:
        scope_text = offer.get("scope_description") or offer.get("notes") or (
            "Prestación de servicios profesionales de ingeniería en consultoría de procesos, automatización de flujos de trabajo "
            "y telemetría de indicadores operacionales."
        )
    pdf.multi_cell(186, 4.2, clean_latin1(scope_text))
    pdf.ln(3)

    # 4. Tabla de Liquidación Económica
    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(110, 6.5, clean_latin1(" CONCEPTO / COMPONENTE DEL SERVICIO"), border=1, fill=True)
    pdf.cell(32, 6.5, "MODALIDAD", border=1, fill=True, align="C")
    pdf.cell(44, 6.5, "VALOR NETO (COP)", border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_text_color(30, 35, 45)
    pdf.set_font("Helvetica", "", 8.5)

    impl_val = float(offer.get("implementation_price") or offer.get("estimated_implementation") or 0.0)
    month_val = float(offer.get("monthly_price") or offer.get("estimated_monthly") or 0.0)

    if impl_val > 0:
        pdf.cell(110, 6, clean_latin1(" Bloque 1: Desarrollos a la Medida, Setup & Puesta en Marcha"), border=1)
        pdf.cell(32, 6, "Pago Inicial", border=1, align="C")
        pdf.cell(44, 6, f"${impl_val:,.0f} COP", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    if month_val > 0:
        pdf.cell(110, 6, clean_latin1(" Bloques 2 & 3: Soporte Continuo, Acompañamiento e Infraestructura Cloud"), border=1)
        pdf.cell(32, 6, "Mensualidad", border=1, align="C")
        pdf.cell(44, 6, f"${month_val:,.0f} COP/mes", border=1, align="R", new_x="LMARGIN", new_y="NEXT")

    subtotal_initial = impl_val + month_val
    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(142, 6.5, clean_latin1(" INVERSIÓN PRIMER MES (Setup + 1er Mes):"), border=1, fill=True, align="R")
    pdf.cell(44, 6.5, f"${subtotal_initial:,.0f} COP", border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")

    # 5. Condiciones Comerciales & Cláusula de Permanencia
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 5.5, clean_latin1("CONDICIONES COMERCIALES, MODELO SAAS & RÉGIMEN FISCAL"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(250, 252, 255)
    pdf.set_draw_color(200, 215, 230)
    pdf.set_font("Helvetica", "", 6.6)
    pdf.set_text_color(40, 45, 55)

    cond_text = (
        "- Modelo SaaS & Propiedad Intelectual: El servicio se suministra bajo modalidad Software as a Service (SaaS). El software, "
        "su código fuente, arquitectura e infraestructura son propiedad exclusiva del Ing. Fabián Andrés Alarcón Chávez. "
        "El cliente adquiere derecho de uso mientras el convenio esté vigente, sin cesión de licencias propietarias ni código. "
        "En caso de terminación, cesa el uso de los aplicativos y se entrega volcado íntegro de la información del cliente.\n"
        "- Alcance del Setup & Módulos: Remunera consultoría técnica, análisis de rutas críticas (lectura, facturación, cartera), "
        "parametrización y recursos tecnológicos. Alcance cerrado a 4 módulos base (bolsa de 4h/mes para soporte menor); extras vía Otro Sí.\n"
        "- Dominio Web & Fair Use Cloud: Dominio incluido en contrato (transferible al final). Cubre hasta 300 suscriptores, 5 usuarios "
        "concurrentes web, 3 móviles, 15 GB SSD, 500 llamadas IA/mes y 600 WhatsApp/mes. Escalamiento por sobredemanda a costo cloud.\n"
        "- Ingesta en Modelos LLM & Exoneración Terceros: Como requisito esencial de desarrollo y soporte, el cliente autoriza la "
        "ingesta de datos en modelos LLM. El tratamiento que den los creadores de tales modelos escapa al control del desarrollador, "
        "quien aplicará debida diligencia mas no garantiza seguridad absoluta en infraestructuras externas.\n"
        "- Permanencia & Cláusula Penal (Cambio de Junta): Permanencia de 36 meses vinculante a la entidad y directivas sucesoras. "
        "Ante rescisión anticipada unilateral, aplica: (1) Reliquidación del Setup a tarifa comercial ($5.700.000 COP); y (2) Multa "
        "penal del 50% de las mensualidades restantes del periodo (Art. 1592 C.C.), prestando mérito ejecutivo pleno.\n"
        "- Forma de Pago Setup: 50% anticipo a la firma y 50% contra entrega a satisfacción en producción (o diferido en 3 cuotas mensuales).\n"
        "- Cobro Recurrente: Mensualidades cobradas mediante Cuenta de Cobro emitida los primeros 5 días calendario de cada mes.\n"
        "- Régimen Tributario: Persona Natural No Responsable de IVA (Art. 437 Par. 3 y Art. 616-2 E.T. - 0% IVA). Legalizado por el "
        "cliente vía Documento Soporte Electrónico (DSE) en Alegra.\n"
        "- Garantía & SLA: Soporte técnico continuo incluido durante la vigencia del convenio con tiempo de atención < 24h hábiles."
    )
    pdf.multi_cell(186, 3.1, clean_latin1(cond_text), border=1, fill=True)
    pdf.ln(4)

    # 6. Firmas
    pdf.set_y(pdf.get_y() + 3)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)

    y_sig = pdf.get_y()
    pdf.line(16, y_sig + 14, 90, y_sig + 14)
    pdf.line(116, y_sig + 14, 190, y_sig + 14)

    pdf.set_xy(16, y_sig + 15)
    pdf.cell(74, 4.5, "ING. FABIAN ANDRES ALARCON CHAVEZ", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(16, y_sig + 19.5)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(74, 4, clean_latin1("C.C. 1.018.423.637 · Consultor Líder"), align="C")

    pdf.set_xy(116, y_sig + 15)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(74, 4.5, "ACEPTACION Y FIRMA DEL CLIENTE", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(116, y_sig + 19.5)
    pdf.set_font("Helvetica", "", 8)
    pdf.cell(74, 4, clean_latin1(f"{company_name} · Representante Legal"), align="C")

    return bytes(pdf.output())

