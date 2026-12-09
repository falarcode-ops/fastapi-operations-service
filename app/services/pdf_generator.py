import os
from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.offer_annex_pdf import render_offer_market_annex
from app.services.signature_stamp import stamp_consultant_signature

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
    def __init__(self, doc_type: str = "OFERTA COMERCIAL FORMAL", doc_num: str = "PROP-2026-001", consultant_footer: str = "", platform_name: str = "HIDRION"):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.doc_type = clean_latin1(doc_type)
        self.doc_num = clean_latin1(doc_num)
        self.consultant_footer = clean_latin1(consultant_footer)
        self.platform_name = clean_latin1(platform_name)

    def header(self):
        # Franja superior institucional
        self.set_fill_color(18, 38, 58) # Azul marino institucional
        self.rect(0, 0, 210, 16, 'F')
        
        # Título de encabezado
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(255, 255, 255)
        self.set_xy(12, 3)
        self.cell(100, 10, clean_latin1(f"{self.platform_name} · SERVICIOS PROFESIONALES DE INGENIERÍA"), new_x="RIGHT")
        
        self.set_font("Helvetica", "B", 8.5)
        self.set_xy(115, 3)
        self.cell(83, 10, clean_latin1(f"{self.doc_type} | {self.doc_num}"), align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(6)

    def footer(self):
        self.set_y(-14)
        self.set_draw_color(210, 215, 220)
        self.line(12, self.get_y(), 198, self.get_y())
        self.set_font("Helvetica", "I", 7.8)
        self.set_text_color(110, 115, 125)
        foot = self.consultant_footer or "Ing. Fabián Andrés Alarcón Chávez · No Responsable de IVA (0%)"
        self.cell(126, 8, clean_latin1(foot), align="L")
        self.cell(60, 8, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_offer_pdf(
    offer: Dict[str, Any],
    customer: Optional[Dict[str, Any]] = None,
    config: Optional[Dict[str, Any]] = None,
    doc_override: Optional[Dict[str, Any]] = None,
) -> bytes:
    ovr = doc_override or {}
    ovr_meta = ovr.get("header_meta") or {}
    doc_type = clean_latin1(offer.get("doc_type", "OFERTA COMERCIAL FORMAL"))
    doc_num = clean_latin1(offer.get("offer_number") or offer.get("proposal_number") or offer.get("pre_quote_number") or "PROP-2026-001")
    
    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    c_prof = clean_latin1(cfg.get("consultant_profession") or "Consultor Líder")
    
    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    consultant_footer = f"Ing. {c_name} · {doc_display} · No Responsable de IVA (0%)"

    cust = customer or {}
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or offer.get("client_name") or "CLIENTE INSTITUCIONAL")
    commercial_name = clean_latin1(cust.get("commercial_name") or "")
    customer_nit = clean_latin1(cust.get("nit") or offer.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(cust.get("contact_name") or "Junta Administradora / Dirección General")
    contact_role = clean_latin1(cust.get("contact_role") or "")
    city = clean_latin1(cust.get("city") or "Colombia")
    email = clean_latin1(cust.get("email") or "—")
    phone = clean_latin1(cust.get("phone") or "—")

    platform_name = clean_latin1(ovr_meta.get("platform_name") or cfg.get("platform_name") or offer.get("platform_name") or "HIDRION")
    pdf = CoralisProposalPdf(doc_type=doc_type, doc_num=doc_num, consultant_footer=consultant_footer, platform_name=platform_name)
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=18)

    # 1. Metadatos de la Oferta
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 7, clean_latin1(f"{doc_type} N° {doc_num}"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(70, 75, 85)
    created_at = clean_latin1(str(ovr_meta.get("doc_date") or offer.get("created_at") or "2026-11-06")[:10])
    validity = ovr_meta.get("validity_days") or offer.get("validity_days") or 30
    salesperson = clean_latin1(offer.get("salesperson") or f"Ing. {c_name}")
    pdf.cell(93, 5.8, clean_latin1(f"Fecha de Emisión: {created_at}"), new_x="RIGHT")
    pdf.cell(93, 5.8, clean_latin1(f"Validez Comercial: {validity} días calendario"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(93, 5.8, clean_latin1(f"Consultor Líder: {salesperson}"), new_x="RIGHT")
    pdf.cell(93, 5.8, clean_latin1("Régimen Fiscal: Persona Natural No Responsable de IVA (0%)"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 2. Tarjeta del Cliente
    pdf.set_fill_color(244, 247, 250)
    pdf.set_draw_color(190, 205, 220)
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6.5, clean_latin1("  DATOS DE LA ENTIDAD / CLIENTE RECEPTOR"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.0)
    pdf.set_text_color(40, 45, 55)
    if commercial_name:
        pdf.cell(93, 5.8, clean_latin1(f" Entidad / Nombre Comercial: {commercial_name}"), border="L")
        pdf.cell(93, 5.8, clean_latin1(f"NIT / Identificación: {customer_nit}"), border="R", new_x="LMARGIN", new_y="NEXT")
        disp_legal = company_name if len(company_name) <= 95 else company_name[:92] + "..."
        pdf.cell(186, 5.4, clean_latin1(f" Razón Social Legal: {disp_legal}"), border="LR", new_x="LMARGIN", new_y="NEXT")
    else:
        disp_legal = company_name if len(company_name) <= 95 else company_name[:92] + "..."
        pdf.cell(186, 5.6, clean_latin1(f" Entidad / Razón Social: {disp_legal}"), border="LR", new_x="LMARGIN", new_y="NEXT")
        pdf.cell(93, 5.8, clean_latin1(f" NIT / Identificación: {customer_nit}"), border="L")
        pdf.cell(93, 5.8, clean_latin1(f"Ubicación: {city}"), border="R", new_x="LMARGIN", new_y="NEXT")

    disp_contact = f"{contact_name} ({contact_role})" if contact_role else contact_name
    if len(disp_contact) > 48:
        disp_contact = disp_contact[:46] + "..."
    pdf.cell(93, 5.8, clean_latin1(f" Atención / Contacto: {disp_contact}"), border="LB")
    contact_str = f"Contacto: {phone}" if email in ("—", "", None) else f"Contacto: {phone} · {email}"
    pdf.cell(93, 5.8, clean_latin1(contact_str), border="RB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # 3. Paquete y Alcance
    pkg_code = clean_latin1(offer.get("package_code") or offer.get("title") or "SUITE-PYME-OPS")
    pdf.set_font("Helvetica", "B", 10)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 7.5, clean_latin1(f"ALCANCE DEL SERVICIO: {pkg_code}"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.5)
    pdf.set_text_color(50, 55, 65)
    if ovr.get("scope_text"):
        scope_text = str(ovr["scope_text"])
    elif "SUITE" in pkg_code.upper() or "TRIANGULO" in company_name.upper():
        scope_text = (
            "Implantacion de Suite Operativa Integral para Acueducto / PYME bajo 5 Macroprocesos: "
            "(1) Direccion Estrategica: Dashboards gerenciales de telemetria, indicadores clave (KPIs) y reporteria normativa; "
            "(2) Comercial y Marketing: Portal institucional, catastro de suscriptores, modulo de PQRS y notificaciones Telegram/n8n; "
            "(3) Administrativo, Abastecimiento y Talento Humano: Control de compras, almacen de insumos/repuestos y gestion de cuadrillas; "
            "(4) Financiero y Contable: Facturacion periodica masiva, cartera, edades de mora e integracion API bidireccional con ALEGRA; "
            "(5) Operativo Misional: PWA Movil 100% Offline-First para toma de lecturas con foto-evidencia, gestion de rutas y ordenes de corte/reconexion."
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
    pdf.multi_cell(186, 5.0, clean_latin1(scope_text))
    pdf.ln(4)

    # 4. TABLA COMPARATIVA DE LIQUIDACIÓN ECONÓMICA (TARIFA MERCADO VS CONVENIO COMUNITARIO)
    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.cell(76, 6.4, clean_latin1(" CONCEPTO / COMPONENTE DEL SERVICIO"), border=1, fill=True)
    pdf.cell(38, 6.4, clean_latin1("TARIFA COMERCIAL PLENA"), border=1, fill=True, align="C")
    pdf.cell(42, 6.4, clean_latin1("TARIFA ESPECIAL CONVENIO"), border=1, fill=True, align="C")
    pdf.cell(30, 6.4, clean_latin1("AHORRO REAL"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    impl_val = float(ovr_meta.get("setup_price") if ovr_meta.get("setup_price") is not None else (offer.get("implementation_price") or offer.get("estimated_implementation") or 2800000.0))
    month_val = float(ovr_meta.get("monthly_price") if ovr_meta.get("monthly_price") is not None else (offer.get("monthly_price") or offer.get("estimated_monthly") or 490000.0))

    # Valores comerciales de referencia
    comm_impl = float(ovr_meta.get("commercial_setup") or (8500000.0 if "SUITE" in pkg_code.upper() or "TRIANGULO" in company_name.upper() else impl_val * 2.0))
    comm_month = float(ovr_meta.get("commercial_monthly") or (1130000.0 if "SUITE" in pkg_code.upper() or "TRIANGULO" in company_name.upper() else month_val * 2.0))

    save_impl_pct = round((1.0 - (impl_val / comm_impl)) * 100) if comm_impl > 0 else 0
    save_impl_val = comm_impl - impl_val

    save_month_pct = round((1.0 - (month_val / comm_month)) * 100) if comm_month > 0 else 0
    save_month_val = comm_month - month_val

    pdf.set_text_color(30, 35, 45)
    pdf.set_font("Helvetica", "", 7.5)

    # Fila Bloque 1
    pdf.cell(76, 6.0, clean_latin1(" Bloque 1: Desarrollos a la Medida, Setup & Puesta en Marcha"), border=1)
    pdf.set_text_color(120, 125, 135)
    pdf.cell(38, 6.0, f"${comm_impl:,.0f} COP", border=1, align="C")
    pdf.set_text_color(18, 38, 58)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.cell(42, 6.0, f"${impl_val:,.0f} COP", border=1, align="R")
    pdf.set_text_color(16, 120, 70)
    pdf.cell(30, 6.0, clean_latin1(f"{save_impl_pct}% (-${save_impl_val/1e6:.1f}M)"), border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    # Fila Bloques 2 & 3
    pdf.set_text_color(30, 35, 45)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(76, 6.0, clean_latin1(" Bloques 2 & 3: Soporte Continuo, Acompañamiento & Cloud"), border=1)
    pdf.set_text_color(120, 125, 135)
    pdf.cell(38, 6.0, f"${comm_month:,.0f} COP/mes", border=1, align="C")
    pdf.set_text_color(18, 38, 58)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.cell(42, 6.0, f"${month_val:,.0f} COP/mes", border=1, align="R")
    pdf.set_text_color(16, 120, 70)
    pdf.cell(30, 6.0, clean_latin1(f"{save_month_pct}% (-${save_month_val:,.0f}/m)"), border=1, align="C", new_x="LMARGIN", new_y="NEXT")

    # Fila Total Inversión Primer Mes
    subtotal_initial = impl_val + month_val
    comm_total_first = comm_impl + comm_month
    save_total_pct = round((1.0 - (subtotal_initial / comm_total_first)) * 100)

    pdf.set_fill_color(240, 245, 250)
    pdf.set_font("Helvetica", "B", 7.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(76, 6.4, clean_latin1(" INVERSIÓN PRIMER MES (Setup + 1er Mes):"), border=1, fill=True, align="R")
    pdf.set_text_color(120, 125, 135)
    pdf.cell(38, 6.4, f"${comm_total_first:,.0f} COP", border=1, fill=True, align="C")
    pdf.set_text_color(18, 38, 58)
    pdf.cell(42, 6.4, f"${subtotal_initial:,.0f} COP", border=1, fill=True, align="R")
    pdf.set_text_color(16, 120, 70)
    pdf.cell(30, 6.4, clean_latin1(f"{save_total_pct}% Ahorro Total"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    # 5. FORMA DE PAGO, PLAZOS & CANALES BANCARIOS HABILITADOS
    pdf.ln(4.0)
    pdf.set_fill_color(236, 244, 252)
    pdf.set_draw_color(175, 200, 225)
    pdf.set_font("Helvetica", "B", 8.0)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6.0, clean_latin1("  FORMA DE PAGO, PLAZOS & CANALES BANCARIOS HABILITADOS"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    b_name = clean_latin1(cfg.get("bank_name") or "").strip()
    b_type = clean_latin1(cfg.get("bank_account_type") or "Ahorros").strip()
    b_num = clean_latin1(cfg.get("bank_account_number") or "").strip()
    b_holder = clean_latin1(cfg.get("bank_account_holder") or c_name)
    b_doc_val = clean_latin1(cfg.get("bank_account_holder_nit") or "")
    if not b_doc_val or b_doc_val.strip() == "1.018.423.637":
        b_doc_val = doc_display
    else:
        b_doc_val = f"C.C. {b_doc_val}" if not b_doc_val.upper().startswith("C.C.") else b_doc_val

    bre_key = clean_latin1(cfg.get("bre_b_key") or "3108182085").strip()
    bre_type = clean_latin1(cfg.get("bre_b_key_type") or "Celular").strip()
    nequi_num = clean_latin1(cfg.get("nequi_number") or "3124812295").strip()
    c_mail = clean_latin1(cfg.get("company_email") or "falarcon.apps2024@gmail.com")

    has_real_bank = bool(
        b_num
        and "TEST" not in b_num.upper()
        and "DEFINIR" not in b_num.upper()
        and "CONSULTAR" not in b_num.upper()
        and "TEST" not in b_name.upper()
    )

    if has_real_bank:
        r_row1 = f" - Entidad: {b_name or 'Bancolombia'} · Cuenta {b_type} N° {b_num}"
        r_row2 = f" - Titular: {b_holder} · {b_doc_val}"
        r_row3 = f" - Llave Bre-B: {bre_key} ({bre_type})" if bre_key else " - Llave Bre-B: Habilitada en Bancolombia"
    else:
        r_row1 = f" - Pagos Inmediatos Bre-B ({bre_type}): {bre_key}"
        r_row2 = f" - Billetera Digital NEQUI: {nequi_num}"
        r_row3 = f" - Titular: {b_holder} · {b_doc_val}"
    r_row4 = f" - Envio de soportes: {c_mail}"

    setup_half = impl_val * 0.5
    y_box = pdf.get_y()

    # Sub-cabeceras de columna con fondo diferenciado
    pdf.set_fill_color(245, 248, 252)
    pdf.set_font("Helvetica", "B", 6.8)
    pdf.set_text_color(30, 45, 65)

    pdf.set_xy(12, y_box)
    pdf.cell(93, 4.6, clean_latin1(" ESQUEMA DE PAGOS & PLAZOS (50/50)"), border="LRT", fill=True)
    pdf.set_xy(105, y_box)
    pdf.cell(93, 4.6, clean_latin1(" CANALES DE PAGO & RECAUDO DIGITAL"), border="LRT", fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 6.4)
    pdf.set_text_color(40, 45, 55)

    # Fila 1
    y_r1 = y_box + 4.6
    pdf.set_xy(12, y_r1)
    pdf.cell(93, 4.4, clean_latin1(f" - Anticipo Setup (50%): ${setup_half:,.0f} COP (A la firma)"), border="LR")
    pdf.set_xy(105, y_r1)
    pdf.cell(93, 4.4, clean_latin1(r_row1), border="LR", new_x="LMARGIN", new_y="NEXT")

    # Fila 2
    y_r2 = y_r1 + 4.4
    pdf.set_xy(12, y_r2)
    pdf.cell(93, 4.4, clean_latin1(f" - Saldo Setup (50%): ${setup_half:,.0f} COP (Contra entrega)"), border="LR")
    pdf.set_xy(105, y_r2)
    pdf.cell(93, 4.4, clean_latin1(r_row2), border="LR", new_x="LMARGIN", new_y="NEXT")

    # Fila 3
    y_r3 = y_r2 + 4.4
    pdf.set_xy(12, y_r3)
    pdf.cell(93, 4.4, clean_latin1(f" - Mensualidad: ${month_val:,.0f} COP/mes (Primeros 5 dias)"), border="LR")
    pdf.set_xy(105, y_r3)
    pdf.cell(93, 4.4, clean_latin1(r_row3), border="LR", new_x="LMARGIN", new_y="NEXT")

    # Fila 4
    y_r4 = y_r3 + 4.4
    pdf.set_xy(12, y_r4)
    pdf.cell(93, 4.4, clean_latin1(" - Regimen: No Responsable IVA (0%) · Soporte DSE"), border="LRB")
    pdf.set_xy(105, y_r4)
    pdf.cell(93, 4.4, clean_latin1(r_row4), border="LRB", new_x="LMARGIN", new_y="NEXT")

    pdf.set_y(y_r4 + 4.4)
    pdf.ln(4.0)
    # 6. CONDICIONES GENERALES, MODELO SAAS & BLINDAJE LEGAL (LETRA PEQUEÑA)
    pdf.set_font("Helvetica", "B", 8.0)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6.0, clean_latin1("CONDICIONES GENERALES, MODELO SAAS & BLINDAJE LEGAL"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(250, 252, 255)
    pdf.set_draw_color(200, 215, 230)
    pdf.set_font("Helvetica", "", 5.3)
    pdf.set_text_color(45, 50, 60)

    conditions_list = [
        "- Modelo SaaS & Propiedad Intelectual: El software, codigo fuente y arquitectura son propiedad exclusiva del Ing. Fabian Andres Alarcon Chavez. El cliente adquiere derecho de uso no exclusivo ni transferible durante la vigencia del convenio. Los datos de la operacion son 100% de la entidad.",
        "- Ingesta en Modelos LLM / IA & Exencion por Terceros: Como parte indispensable del desarrollo agil, automatizaciones (n8n/Python) y soporte, la informacion suministrada podra ser ingestada en al menos un modelo LLM. La aceptacion de la oferta constituye aprobacion expresa de este tratamiento; de lo contrario no es viable ejecutar el proyecto. El consultor adoptara debida diligencia tecnica sin garantizar seguridad absoluta ni asumir responsabilidad por el manejo que den las marcas creadoras de dichos modelos a la informacion suministrada.",
        "- Alcance 5 Macroprocesos & Control de Cambios: El servicio se circunscribe a los 5 macroprocesos aprobados (incluye bolsa de 4h/mes soporte menor). Cualquier requerimiento adicional se cotizara mediante solicitud escrita y anexo complementario (Otro Si).",
        "- Exclusion de Servicios TIC Propios: No constituye outsourcing de TIC de la entidad. No incluye soporte a hardware, cableado, redes LAN/WiFi, impresoras, sistemas operativos ni administracion de software de terceros ajeno a la suite suministrada.",
        "- Dominio Web & Costos de Terceros: El dominio web institucional y el hosting de pagina web informativa son adquiridos, renovados y asumidos directamente por el cliente (no incluidos en Setup ni canon). No incluye herramientas de diseno, software biometrico ni licencias externas (Alegra/pasarelas).",
        "- Almacenamiento & Respaldos Estandar: Capacidad en VPS de hasta 15 GB SSD (hasta 300 suscriptores, 5 usuarios web, 3 moviles). No incluye esquemas de redundancia multizona ni DRP. Escalamientos extraordinarios de VPS o cuotas API/LLM seran trasladados a precio de costo del proveedor sin sobrecosto para el consultor.",
        "- Pasarelas de Pago & Comercio Digital: La integracion tecnica no asume costos de vinculacion comercial, comisiones por transaccion (PSE/tarjetas), tarifas de dispersion bancaria ni cobros propios de plataformas de tiendas virtuales.",
        "- Plantillas Genericas & Exencion Legal: Formatos de contratos, recibos, actas y notificaciones son modelos referenciales. Es responsabilidad exclusiva del cliente adaptarlos y avalarlos juridicamente segun la normatividad aplicable (SSPD, CRA, DIAN).",
        "- Facturacion, Mora & Suspension: Mensualidades cobradas mediante Cuenta de Cobro los primeros 5 dias de cada mes. Mora superior a 8 dias calendario faculta la suspension tecnica del servicio. La exportacion de copias de seguridad al cierre exige paz y salvo.",
        "- Proteccion de Datos (Ley 1581/2012): El cliente ostenta la condicion legal de Responsable del Tratamiento de los datos de sus suscriptores; el consultor actua exclusivamente como Encargado del Tratamiento para fines tecnicos y operativos.",
        "- Pruebas del Setup & Aceptacion Tacita: Periodo de pruebas de 15 dias habiles tras el despliegue. Vencido el termino sin objeciones tecnicas fundadas por escrito, se entendera formalmente aceptada la entrega a satisfaccion y se liquidara el saldo del Setup (50% restante).",
        "- SLA & Limites por Redes Rurales: Atencion prioritaria < 4h habiles en incidentes criticos y < 24h habiles en soporte general. Se exime responsabilidad por caidas de operadores moviles rurales, energia local o APIs externas (Alegra, Telegram, VPS/IA).",
        "- Veracidad de Datos Migrados: La fidelidad, cuadre de cartera y depuracion de la informacion suministrada para la carga inicial son responsabilidad del cliente.",
        "- Permanencia & Clausula Penal: Permanencia de 36 meses desde la Puesta en Marcha, vinculante a directivas sucesoras. La terminacion anticipada sin justa causa exige restituir el subsidio comercial otorgado del Setup ($5.700.000 COP = $8.5M plena menos $2.8M pactado) y clausula penal del 50% de mensualidades restantes (Art. 1592 C.C.)."
    ]
    if isinstance(ovr.get("clauses"), list) and ovr["clauses"]:
        conditions_list = [f"- {c.get('title','')}: {c.get('body','')}" for c in ovr["clauses"]]
    cond_text = "\n".join(conditions_list)
    pdf.multi_cell(186, 2.35, clean_latin1(cond_text), border=1, fill=True)
    pdf.ln(2.0)
    # 6. Firmas
    pdf.set_y(pdf.get_y() + 1)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)

    y_sig = pdf.get_y()
    stamp_consultant_signature(pdf, cfg, x_center=53.0, y_line=y_sig + 14.0)
    pdf.line(16, y_sig + 14, 90, y_sig + 14)
    pdf.line(116, y_sig + 14, 190, y_sig + 14)

    pdf.set_xy(16, y_sig + 15)
    signer_consultant = f"ING. {c_name.upper()}" if not c_name.upper().startswith("ING.") else c_name.upper()
    pdf.cell(74, 4.5, clean_latin1(signer_consultant), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(16, y_sig + 19.5)
    pdf.set_font("Helvetica", "", 7.5)
    sig_sub = f"{doc_display} · {c_prof}"
    if pdf.get_string_width(clean_latin1(sig_sub)) > 72:
        pdf.multi_cell(74, 3.2, clean_latin1(sig_sub), align="C")
    else:
        pdf.cell(74, 4, clean_latin1(sig_sub), align="C")

    pdf.set_xy(116, y_sig + 15)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.cell(74, 4.5, "ACEPTACION Y FIRMA DEL CLIENTE", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(116, y_sig + 19.5)
    pdf.set_font("Helvetica", "", 7.5)
    signer_name = commercial_name if commercial_name else company_name
    signer_role = contact_role if contact_role else "Representante Legal"
    if pdf.get_string_width(clean_latin1(f"{signer_name} · {signer_role}")) > 72:
        pdf.multi_cell(74, 3.2, clean_latin1(f"{signer_name[:42]}\n{signer_role}"), align="C")
    else:
        pdf.cell(74, 4, clean_latin1(f"{signer_name} · {signer_role}"), align="C")

    render_offer_market_annex(pdf, offer, cust, cfg, clean_latin1)
    return bytes(pdf.output())

