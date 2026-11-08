import os
from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.signature_stamp import stamp_consultant_signature
from app.services.pdf_generator import clean_latin1

class CoralisContractPdf(FPDF):
    def __init__(self, contract_num: str = "CTR-PROP-2026-001", consultant_footer: str = ""):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.contract_num = clean_latin1(contract_num)
        self.consultant_footer = clean_latin1(consultant_footer)

    def header(self):
        self.set_fill_color(18, 38, 58) # Azul marino institucional
        self.rect(0, 0, 210, 14, 'F')
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 2)
        self.cell(110, 10, clean_latin1("CORALIS-PS · CONTRATO DE PRESTACIÓN DE SERVICIOS PROFESIONALES"))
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


def generate_contract_pdf(proposal: Dict[str, Any], customer: Optional[Dict[str, Any]] = None, config: Optional[Dict[str, Any]] = None) -> bytes:
    prop_num = proposal.get("proposal_number") or "PROP-2026-001"
    contract_num = f"CTR-{prop_num}"
    
    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    c_prof = clean_latin1(cfg.get("consultant_profession") or "Ingeniero Consultor Líder — CORALIS-PS")
    c_city = clean_latin1(cfg.get("consultant_city") or "Bogotá D.C., Colombia")

    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    consultant_footer = f"Ing. {c_name} · {doc_display} · No Responsable de IVA (0%)"

    cust = customer or {}
    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or proposal.get("client_name") or "ENTIDAD CONTRATANTE")
    commercial_name = clean_latin1(cust.get("commercial_name") or "")
    customer_nit = clean_latin1(cust.get("nit") or proposal.get("customer_nit") or "POR DEFINIR")
    contact_name = clean_latin1(cust.get("contact_name") or "Representante Legal / Junta Administradora")
    contact_role = clean_latin1(cust.get("contact_role") or "Representante Legal")
    city = clean_latin1(cust.get("city") or "Colombia")
    address = clean_latin1(cust.get("address") or "Veredal / Sede Principal")
    email = clean_latin1(cust.get("email") or "comercial@entidad.gov.co")
    phone = clean_latin1(cust.get("phone") or "—")

    impl_val = 2800000.0 if "SUITE" in (proposal.get("title") or "").upper() else float(proposal.get("estimated_value") or 2800000.0)
    monthly_val = 490000.0 if "SUITE" in (proposal.get("title") or "").upper() else 0.0

    pdf = CoralisContractPdf(contract_num=contract_num, consultant_footer=consultant_footer)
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

    # TABLA RESUMEN DE IDENTIFICACIÓN
    pdf.set_fill_color(245, 248, 252)
    pdf.set_draw_color(195, 210, 225)
    pdf.set_font("Helvetica", "B", 7.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5, clean_latin1("  CUADRO RESUMEN DE IDENTIFICACIÓN CONTRACTUAL"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(40, 45, 55)
    pdf.cell(89, 4.5, clean_latin1(f" CONTRATANTE: {commercial_name or company_name}"), border="L")
    pdf.cell(89, 4.5, clean_latin1(f" NIT: {customer_nit}"), border="R", new_x="LMARGIN", new_y="NEXT")
    disp_c = f"{contact_name} ({contact_role})" if contact_role and contact_role.upper() != "REPRESENTANTE LEGAL" else contact_name
    pdf.cell(89, 4.5, clean_latin1(f" REPRESENTANTE LEGAL: {disp_c}"), border="L")
    pdf.cell(89, 4.5, clean_latin1(f" DOMICILIO / CIUDAD: {city} · {address}"), border="R", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(89, 4.5, clean_latin1(f" CONTRATISTA: {c_name.upper()}"), border="L")
    pdf.cell(89, 4.5, clean_latin1(f" IDENTIFICACIÓN: {doc_display}"), border="R", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(89, 4.5, clean_latin1(f" VALOR SETUP: ${impl_val:,.0f} COP (50% anticipo / 50% entrega)"), border="L")
    pdf.cell(89, 4.5, clean_latin1(f" MENSUALIDAD (SaaS & Soporte): ${monthly_val:,.0f} COP/mes"), border="R", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(89, 4.5, clean_latin1(f" PLAZO DE PERMANENCIA: 36 meses obligatorios"), border="LB")
    pdf.cell(89, 4.5, clean_latin1(f" RÉGIMEN FISCAL: No Responsable de IVA (0%)"), border="RB", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # CONSIDERANDOS
    pdf.set_font("Helvetica", "I", 7.2)
    pdf.set_text_color(60, 65, 75)
    intro_p = (
        f"Entre los suscritos a saber: por una parte, {company_name}, identificada con el NIT {customer_nit}, representada legalmente por "
        f"{contact_name}, quien en adelante se denominará EL CONTRATANTE; y por la otra, {c_name.upper()}, identificado con {doc_display}, "
        f"Ingeniero Consultor Líder quien en adelante se denominará EL CONTRATISTA, hemos acordado celebrar el presente Contrato de Prestación de Servicios Profesionales "
        f"de Ingeniería y Suministro de Software as a Service (SaaS), previas consideraciones de necesidad operativa y capacidad técnica, regulado por las siguientes:"
    )
    pdf.multi_cell(178, 3.2, clean_latin1(intro_p))
    pdf.ln(2)

    # CLAUSULADO FORMAL
    clauses = [
        ("CLÁUSULA PRIMERA — OBJETO DEL CONTRATO",
         "EL CONTRATISTA se obliga para con EL CONTRATANTE a prestar los servicios profesionales de diseño, desarrollo, parametrización, despliegue cloud, "
         "soporte técnico y suministro bajo modalidad SaaS de la suite CORALIS-PS estructurada bajo 5 macroprocesos: (1) Dirección Estratégica: tableros "
         "de telemetría, reportería gerencial y KPIs; (2) Comercial y Marketing: portal web institucional, catastro de suscriptores, PQRS y notificaciones "
         "automatizadas vía Telegram/n8n; (3) Administrativo, Abastecimiento y Talento Humano: control de compras, almacén/repuestos y gestión de cuadrillas; "
         "(4) Financiero y Contable: facturación masiva periódica, recargos, cartera e integración bidireccional API con software contable ALEGRA; "
         "y (5) Operativo Misional: PWA Móvil 100% Offline-First para toma de lecturas en campo con foto-evidencia de medidor y órdenes de corte/reconexión."),
        
        ("CLÁUSULA SEGUNDA — PROPIEDAD INTELECTUAL Y RÉGIMEN DE DATOS",
         "El software, código fuente, arquitectura, diseño y algoritmos son propiedad exclusiva e inalienable del Ing. Fabián Andrés Alarcón Chávez (Decisión "
         "Andina 351/1993 y Ley 23/1982). EL CONTRATANTE adquiere un derecho de uso temporal, no exclusivo e intransferible durante la vigencia del contrato. "
         "Todos los datos de suscriptores e información ingresada pertenecen en su totalidad al CONTRATANTE. A la terminación, se entregará volcado íntegro en "
         "formato abierto estándar (SQL/CSV) condicionado al paz y salvo financiero integral."),

        ("CLÁUSULA TERCERA — EXCLUSIÓN DE SERVICIOS TIC PROPIOS DE LA ENTIDAD",
         "El presente contrato no constituye outsourcing integral del departamento de TIC del CONTRATANTE. Quedan expresamente excluidos: (a) El soporte técnico, "
         "mantenimiento físico o lógico de computadores, portátiles, impresoras, servidores locales, redes LAN/WiFi o periféricos del CONTRATANTE; (b) El licenciamiento "
         "o configuración de sistemas operativos, antivirus, suites ofimáticas o software de terceros ajeno a la suite suministrada."),

        ("CLÁUSULA CUARTA — DOMINIO WEB, EXCLUSIÓN DE COSTOS DE TERCEROS Y LICENCIAS ESPECIALIZADAS",
         "La remuneración pactada cubre únicamente los honorarios y la operación técnica de CORALIS-PS. Se incluye la adquisición y sostenimiento del dominio web institucional "
         "principal exclusivamente durante la vigencia contractual (36 meses); expirado o rescindido el convenio, su costo y titularidad serán asumidos por EL CONTRATANTE si decide conservarlo. "
         "Quedan expresamente excluidos de la remuneración y no obligan al CONTRATISTA: almacenamiento adicional en nube, software biométrico o de control de personal, software especializado "
         "de ingeniería/diseño (CAD/GIS) ni suscripciones a software externo (planes de software contable Alegra, pasarelas de pago ni cargos por consumo excedente de APIs de terceros)."),

        ("CLÁUSULA QUINTA — INFRAESTRUCTURA, ALMACENAMIENTO Y ESCALAMIENTO POR SOBRECUPOS",
         "La infraestructura provista bajo el canon mensual comprende alojamiento gestionado en VPS hasta 15 GB SSD (hasta 300 suscriptores, 5 usuarios concurrentes "
         "web y 3 móviles). No incluye arquitecturas de alta disponibilidad (HA), almacenamiento redundante multi-zona, replicación en caliente ni centros de datos "
         "alternos de recuperación ante desastres (DRP). Si la demanda operativa o padrón del CONTRATANTE superare dichos parámetros de capacidad, el escalamiento de recursos "
         "(servidor VPS, almacenamiento SSD o consumo extraordinario de APIs/LLMs) se trasladará a precio de costo de proveedor sin que EL CONTRATISTA deba asumirlo a costo propio. "
         "Requerimientos adicionales de contingencia se cotizarán mediante Otro Sí."),

        ("CLÁUSULA SEXTA — PASARELAS DE PAGO Y COMERCIO ELECTRÓNICO",
         "Cuando el servicio incorpore botones de pago digital (PSE, corresponsales, tarjetas), EL CONTRATISTA se limita estrictamente a la integración técnica del flujo "
         "informático. En ningún caso asume comisiones porcentuales o fijas por transacción, tarifas de afiliación mercantil, contracargos bancarios ni cargos de "
         "plataformas de comercio electrónico, los cuales serán asumidos íntegramente por EL CONTRATANTE."),

        ("CLÁUSULA SÉPTIMA — NATURALEZA DE PLANTILLAS Y EXENCIÓN DE ASESORÍA LEGAL",
         "EL CONTRATISTA ejecuta servicios de ingeniería de software y no provee asesoría jurídica, contable ni regulatoria. Todos los modelos de contratos (CCU), "
         "facturas, actas y comunicaciones emitidas son plantillas referenciales. Corresponde exclusivamente al CONTRATANTE someterlos a la revisión de sus asesores "
         "jurídicos para garantizar cumplimiento ante la SSPD, CRA y DIAN, exonerando al CONTRATISTA de cualquier litigio o sanción administrativa."),

        ("CLÁUSULA OCTAVA — FACTURACIÓN, SUSPENSIÓN POR MORA Y RETENCIÓN DE DATOS",
         "El canon mensual se cobrará mediante Cuenta de Cobro emitida los primeros 5 días de cada mes vencido. Una mora superior a 8 días calendario faculta al "
         "CONTRATISTA para suspender técnicamente el acceso a la plataforma web y la sincronización de la PWA móvil sin incurrir en incumplimiento. La entrega de "
         "copias de respaldo al cierre de la relación exige encontrarse a paz y salvo integral por todo concepto contractual."),

        ("CLÁUSULA NOVENA — TRATAMIENTO DE DATOS PERSONALES (LEY 1581 DE 2012)",
         "EL CONTRATANTE ostenta la calidad legal exclusiva de Responsable del Tratamiento de los datos personales de sus suscriptores, siendo responsable de obtener "
         "las debidas autorizaciones. EL CONTRATISTA actúa única y exclusivamente como Encargado del Tratamiento técnico por cuenta y bajo directriz del contratante."),

        ("CLÁUSULA DÉCIMA — PRUEBAS, IMPLANTACIÓN Y ACEPTACIÓN TÁCITA (UAT)",
         "Concluida la parametrización inicial del Setup, se abrirá un periodo de pruebas de 15 días hábiles. Si transcurrido dicho término EL CONTRATANTE no formula "
         "observaciones técnicas fundadas por escrito, operará de pleno derecho la Aceptación Tácita a satisfacción y se liquidará el saldo del 50% pendiente de Setup."),

        ("CLÁUSULA DÉCIMA PRIMERA — DISPONIBILIDAD (SLA) Y EXCLUSIÓN DE FALLAS EXTERNAS",
         "Se garantiza soporte técnico continuo con atención < 24h hábiles. Se exonera de responsabilidad al contratista por indisponibilidad derivada de: "
         "fallas de fluido eléctrico local, caídas de cobertura de telefonía celular rural de los operadores móviles o interrupciones en APIs de terceros (Alegra, Meta, VPS)."),

        ("CLÁUSULA DÉCIMA SEGUNDA — CONTROL DE CAMBIOS Y DESARROLLOS EXTRA (OTRO SÍ)",
         "Todo requerimiento, reporte complementario o funcionalidad adicional que exceda los 5 macroprocesos pactados deberá tramitarse mediante solicitud escrita, "
         "valorarse por bolsa de horas de desarrollo y formalizarse mediante anexo bilateral (Otro Sí)."),

        ("CLÁUSULA DÉCIMA TERCERA — FIDELIDAD Y DEPURACIÓN DE DATOS HISTÓRICOS",
         "EL CONTRATANTE asume la responsabilidad total y exclusiva respecto a la veracidad, cuadre de saldos y depuración de la información histórica suministrada "
         "en hojas de cálculo o bases de datos previas para la migración inicial del catastro."),

        ("CLÁUSULA DÉCIMA CUARTA — PERMANENCIA, VIGENCIA Y CLÁUSULA PENAL (ART. 1592 C.C.)",
         "La vigencia mínima obligatoria del presente contrato es de 36 meses a partir del acta de inicio, vinculante a directivas actuales y sucesoras. "
         "En caso de terminación anticipada unilateral sin justa causa imputable a dolo o culpa grave del contratista, EL CONTRATANTE pagará como sanción penal: "
         "(a) Reliquidación del Setup a tarifa comercial no subsidiada ($5.700.000 COP) deduciendo lo abonado; y (b) El 50% de las mensualidades restantes del periodo "
         "contractual. Este contrato presta mérito ejecutivo pleno para su cobro judicial."),

        ("CLÁUSULA DÉCIMA SEXTA — INGESTA EN MODELOS DE INTELIGENCIA ARTIFICIAL (LLMs) Y EXENCIÓN POR TERCEROS",
         "Como requerimiento técnico y metodológico indispensable para las fases de desarrollo ágil de software, automatización de procesos con herramientas de orquestación (n8n/Python) y telemetría, "
         "la información operativa y empresarial suministrada por EL CONTRATANTE podrá ser ingestada y procesada en como mínimo un Modelo de Lenguaje de Gran Escala (LLM). "
         "Mediante la suscripción del presente contrato, EL CONTRATANTE otorga su aprobación expresa, libre e informada para dicho tratamiento de la información, reconociendo que sin dicha "
         "autorización no es viable técnicamente la ejecución del proyecto. EL CONTRATISTA se compromete a actuar con debida diligencia técnica y buenas prácticas en la manipulación de los datos suministrados; "
         "no obstante, las partes reconocen y aceptan que el tratamiento posterior, almacenamiento o gobernanza de datos aplicados por las empresas y marcas desarrolladoras de dichos modelos de inteligencia artificial "
         "escapan por completo del control y custodia del CONTRATISTA, por lo cual este último no puede garantizar la absoluta seguridad de los datos en dichas infraestructuras externas "
         "ni asume responsabilidad jurídica, civil o comercial por las actuaciones, fallas o políticas de tales terceros proveedores de IA."),

        ("CLÁUSULA DÉCIMA SÉPTIMA — DOMICILIO CONTRACTUAL Y NOTIFICACIONES",
         f"Para efectos legales las partes fijan domicilio en {city}. Notificaciones Contratante: {address} · {email} · {phone}. "
         f"Notificaciones Contratista: {c_city} · comercial@coralis.co · (+57) 310 818 2085. En señal de aceptación, se firma en dos ejemplares de igual valor probatorio.")
    ]

    for title, text in clauses:
        pdf.set_font("Helvetica", "B", 7.8)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(178, 4.2, clean_latin1(title), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 7.0)
        pdf.set_text_color(40, 45, 55)
        pdf.multi_cell(178, 2.9, clean_latin1(text))
        pdf.ln(1.5)

    # BLOQUE DE FIRMAS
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

    return bytes(pdf.output())
