from typing import Dict, Any

def render_offer_market_annex(pdf, offer: Dict[str, Any], cust: Dict[str, Any], cfg: Dict[str, Any], clean_latin1) -> None:
    """Renderiza la Página 2 (Anexo Ejecutivo: Estudio de Mercado, Ahorro en Tiempo y Trazabilidad 360°)."""
    pdf.add_page()

    company_name = clean_latin1(cust.get("company_name") or cust.get("name") or offer.get("client_name") or "CLIENTE INSTITUCIONAL")
    commercial_name = clean_latin1(cust.get("commercial_name") or company_name)
    platform_name = clean_latin1(cfg.get("platform_name") or offer.get("platform_name") or "HIDRION")
    impl_val = float(offer.get("implementation_price") or offer.get("estimated_implementation") or 2800000.0)
    month_val = float(offer.get("monthly_price") or offer.get("estimated_monthly") or 490000.0)

    # 1. Título del Anexo Ejecutivo
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 6.5, clean_latin1("ANEXO EJECUTIVO: ESTUDIO DE MERCADO, EFICIENCIA OPERATIVA Y TRAZABILIDAD 360°"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 8.2)
    pdf.set_text_color(70, 75, 85)
    sub_hdr = f"Sustento Técnico, Operativo y Financiero para la Junta Directiva y Asamblea · Entidad: {commercial_name[:65]}"
    pdf.cell(186, 4.8, clean_latin1(sub_hdr), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3.0)

    # 2. SECCIÓN 1: COMPARATIVA DEL MERCADO TECNOLÓGICO COLOMBIANO VS. CONVENIO CORALIS-PS
    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 5.5, clean_latin1("1. COMPARATIVA DE ALTERNATIVAS TECNOLÓGICAS EN EL MERCADO COLOMBIANO (2025-2026)"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.0)
    pdf.cell(60, 5.8, clean_latin1(" CRITERIO / CAPACIDAD OPERATIVA"), border=1, fill=True)
    pdf.cell(42, 5.8, clean_latin1("SOFTWARE ENLATADO RURAL"), border=1, fill=True, align="C")
    pdf.cell(42, 5.8, clean_latin1("CASA DE SOFTWARE / ERP"), border=1, fill=True, align="C")
    pdf.cell(42, 5.8, clean_latin1(f"PLATAFORMA {platform_name} (CONVENIO)"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    bench_rows = [
        (" Inversión Inicial (Setup / Adecuación)", "$1.5M a $3.5M COP", "$25.0M a $35.0M COP", f"${impl_val:,.0f} COP (50/50)"),
        (" Mensualidad Real (Incluyendo IVA)", "$416k a $535k /mes (c/IVA)", "$1.4M+ /mes (c/IVA)", f"${month_val:,.0f} /mes (0% IVA)"),
        (" PWA Móvil 100% Offline + Fotos + GPS", "Solo lectura básica", "Módulo extra costoso", "Incluido 100% a Medida"),
        (" Control Técnico PTAP y Bombeo (Res. 2115)", "No incluye", "No incluye", "Incluido con Alertas"),
        (" Integración Bidireccional API Alegra", "No (Doble digitación)", "No (Usa sistema propio)", "Sincronización Nativa"),
        (" Conciliación IA de Pagos por Telegram", "No incluye", "No incluye", "Incluido (Lectura IA)"),
        (" Cruce Facturas Proveedor vs. Materiales", "No incluye", "Módulo ERP adicional", "Auditoría Automática"),
        (" Generador PDF (Contratos CCU / Actas)", "Solo recibo estándar", "Limitado / Costo extra", "Automatizado a 1 Clic"),
        (" Bolsa Ingeniería Mensual & Garantía", "Tickets genéricos", "Cobro extra por hora", "4h/mes (<4h crít. / <24h)"),
    ]

    for idx, (crit, opt_a, opt_b, opt_c) in enumerate(bench_rows):
        pdf.set_fill_color(246, 249, 252) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 6.8)
        pdf.set_text_color(30, 35, 45)
        pdf.cell(60, 5.2, clean_latin1(crit), border=1, fill=True)

        pdf.set_font("Helvetica", "", 6.8)
        pdf.set_text_color(105, 110, 120)
        pdf.cell(42, 5.2, clean_latin1(opt_a), border=1, fill=True, align="C")
        pdf.cell(42, 5.2, clean_latin1(opt_b), border=1, fill=True, align="C")

        pdf.set_font("Helvetica", "B", 6.8)
        pdf.set_text_color(16, 115, 65)
        pdf.cell(42, 5.2, clean_latin1(opt_c), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4.0)

    # 3. SECCIÓN 2: AHORRO EN TIEMPO DE OPERACIÓN Y OPTIMIZACIÓN DE LA TRAZABILIDAD POR ROL
    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 5.5, clean_latin1("2. AHORRO EN TIEMPO DE OPERACIÓN Y OPTIMIZACIÓN DE LA TRAZABILIDAD POR ROL"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.0)
    pdf.cell(34, 5.8, clean_latin1(" ROL OPERATIVO"), border=1, fill=True)
    pdf.cell(52, 5.8, clean_latin1("OPERACIÓN MANUAL ACTUAL"), border=1, fill=True, align="C")
    pdf.cell(52, 5.8, clean_latin1(f"CON {platform_name}"), border=1, fill=True, align="C")
    pdf.cell(48, 5.8, clean_latin1("AHORRO & TRAZABILIDAD 360°"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    time_rows = [
        (" Contadora (Alegra)", " Fotos de chat y doble registro (~22 h/mes)", " API Alegra y lectura IA en lote (<3 h/mes)", "-86% tiempo · Cero pagos perdidos"),
        (" Analista Admin.", " Excel manual y cobro uno a uno (~40 h/mes)", " Cartera viva, avisos Telegram y PDFs (<6 h/mes)", "~34 h/mes libres · Cartera al día"),
        (" Fontanero / Red", " Papel sin GPS ni control bodega (~15 h/mes)", " PWA Offline: foto, GPS, PTAP y stock (<3 h/mes)", "Trazabilidad 100% campo y bodega"),
        (" Junta Directiva", " Reportes lentos y ceguera entre sesiones", " Tablero en vivo, alertas e informes Asamblea", "Auditoría total y entrega clara"),
    ]

    for idx, (rol, manual, auto, impact) in enumerate(time_rows):
        pdf.set_fill_color(246, 249, 252) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", "B", 6.5)
        pdf.set_text_color(30, 35, 45)
        pdf.cell(34, 5.4, clean_latin1(rol), border=1, fill=True)

        pdf.set_font("Helvetica", "", 6.2)
        pdf.set_text_color(100, 105, 115)
        pdf.cell(52, 5.4, clean_latin1(manual), border=1, fill=True, align="L")

        pdf.set_text_color(25, 45, 70)
        pdf.cell(52, 5.4, clean_latin1(auto), border=1, fill=True, align="L")

        pdf.set_font("Helvetica", "B", 6.3)
        pdf.set_text_color(16, 115, 65)
        pdf.cell(48, 5.4, clean_latin1(impact), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    # Fila Resumen Total Tiempo
    pdf.set_fill_color(235, 244, 252)
    pdf.set_font("Helvetica", "B", 6.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(34, 5.8, clean_latin1(" TOTAL MENSUAL:"), border=1, fill=True)
    pdf.set_text_color(140, 40, 40)
    pdf.cell(52, 5.8, clean_latin1(" >77 Horas/Mes en Reprocesos"), border=1, fill=True, align="C")
    pdf.set_text_color(18, 38, 58)
    pdf.cell(52, 5.8, clean_latin1(" <12 Horas/Mes Supervisión"), border=1, fill=True, align="C")
    pdf.set_text_color(16, 115, 65)
    pdf.cell(48, 5.8, clean_latin1("+65 Horas/Mes Liberadas (84%)"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(4.0)

    # 4. SECCIÓN 3: 5 ARGUMENTOS EJECUTIVOS DE VIABILIDAD Y RETORNO DE INVERSIÓN PARA LA JUNTA
    pdf.set_font("Helvetica", "B", 8.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 5.5, clean_latin1("3. CINCO RAZONES ESTRATÉGICAS DE VIABILIDAD Y RETORNO DE INVERSIÓN (ROI)"), new_x="LMARGIN", new_y="NEXT")

    pillars = [
        (
            "1. COSTO MARGINAL MÍNIMO POR SUSCRIPTOR ($2.450 COP / MES POR FAMILIA):",
            "Dividido entre un padrón base de ~200 suscriptores, el canon mensual de $490.000 COP equivale a solo $2.450 pesos al mes por predio ($82 pesos diarios por familia). Con una fracción mínima de la tarifa actual se modernizan los 5 macroprocesos del acueducto."
        ),
        (
            "2. OPTIMIZACIÓN DE LA TRAZABILIDAD 360° Y MEMORIA INSTITUCIONAL INALTERABLE:",
            "Cada lectura en terreno, medición de cloro/turbiedad en la PTAP, tubo o químico instalado en red, factura en Alegra y pago reportado por Telegram queda respaldado con fecha, hora, responsable, coordenada GPS y fotografía. Garantiza empalmes transparentes entre Juntas Directivas y auditorías impecables ante la Asamblea General, CAR y SSPD."
        ),
        (
            "3. AHORRO DIRECTO DE +65 HORAS MENSUALES (>780 HORAS AL AÑO) EN GESTIÓN OPERATIVA:",
            "Elimina la doble digitación en Alegra, el punteo manual de fotos de pago en chats y la redacción manual de contratos CCU, acuerdos de pago, listas de corte e informes de asamblea. El equipo (Analista, Contadora y Fontanero) dedica su tiempo a producir resultados y no a transcribir planillas."
        ),
        (
            "4. AHORRO TRIBUTARIO INMEDIATO DEL 19% (0% IVA) Y LEGALIZACIÓN AUTOMÁTICA EN ALEGRA:",
            "Al contratarse con Persona Natural No Responsable de IVA (Art. 437 Par. 3 E.T.), el Acueducto no paga el 19% de IVA que cobran las casas de software S.A.S., generando un ahorro tributario directo superior a $3.880.000 COP durante el convenio, legalizado sin fricción vía DSE en Alegra."
        ),
        (
            "5. RETORNO DE INVERSIÓN AUTÓNOMO (LA PLATAFORMA SE PAGA SOLA MES A MES):",
            "Basta con que el motor de cobranza automatizada recupere de 3 a 4 cuentas en mora al mes y que el control de inventario evite una sola pérdida o desvío de materiales de ferretería/químicos para que el ingreso recuperado supere el 100% de la mensualidad del sistema."
        ),
    ]

    for title, body in pillars:
        pdf.set_fill_color(240, 246, 252)
        pdf.set_draw_color(185, 205, 225)
        pdf.set_font("Helvetica", "B", 7.4)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(186, 5.0, clean_latin1(f"  {title}"), border="LRT", fill=True, new_x="LMARGIN", new_y="NEXT")

        pdf.set_fill_color(252, 253, 255)
        pdf.set_font("Helvetica", "", 7.0)
        pdf.set_text_color(45, 50, 60)
        pdf.multi_cell(186, 4.0, clean_latin1(f"  {body}"), border="LRB", fill=True)
        pdf.ln(2.2)

    # 5. SECCIÓN 4: DESGLOSE TÉCNICO DE TARIFA PLENA SETUP ($8,500,000 COP / ~120 HORAS)
    pdf.ln(1.0)
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(186, 5.0, clean_latin1("4. DESGLOSE DE INGENIERÍA DEL SETUP PLENO ($8.500.000 COP · ~120 HORAS) Y SUBSIDIO A 36 MESES"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 6.6)
    pdf.cell(96, 4.8, clean_latin1(" MACROPROCESO / ENTREGABLE TÉCNICO DE SETUP"), border=1, fill=True)
    pdf.cell(22, 4.8, clean_latin1("ESFUERZO"), border=1, fill=True, align="C")
    pdf.cell(34, 4.8, clean_latin1("VALOR PLENO"), border=1, fill=True, align="C")
    pdf.cell(34, 4.8, clean_latin1("MODELO CONVENIO"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    setup_rows = [
        (" 1. Dirección Estratégica: VPS, Seguridad TLS, BD y Dashboards KPI", "22 h", "$1,500,000 COP", "Amortizado en 36 meses"),
        (" 2. Comercial: Portal Web, Catastro, PQRS y Bots Telegram / n8n", "24 h", "$1,700,000 COP", "Amortizado en 36 meses"),
        (" 3. Administrativo: Bodega Químicos/Repuestos, Compras y Cuadrillas", "18 h", "$1,250,000 COP", "Amortizado en 36 meses"),
        (" 4. Financiero: Facturación Masiva, Cartera y API Bidireccional ALEGRA", "28 h", "$2,050,000 COP", "Amortizado en 36 meses"),
        (" 5. Operativo: PWA Móvil 100% Offline, Fotos/GPS, PTAP y Cortes", "28 h", "$2,000,000 COP", "Amortizado en 36 meses"),
    ]
    for idx, (mod, hrs, val, note) in enumerate(setup_rows):
        pdf.set_fill_color(246, 249, 252) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", "", 6.4)
        pdf.set_text_color(35, 40, 50)
        pdf.cell(96, 4.2, clean_latin1(mod), border=1, fill=True)
        pdf.cell(22, 4.2, clean_latin1(hrs), border=1, fill=True, align="C")
        pdf.cell(34, 4.2, clean_latin1(val), border=1, fill=True, align="R")
        pdf.set_text_color(70, 80, 95)
        pdf.cell(34, 4.2, clean_latin1(note), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(235, 244, 252)
    pdf.set_font("Helvetica", "B", 6.6)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(96, 4.8, clean_latin1(" TOTAL SETUP PLENO (~$70,833 COP/h) VS. PAGO CONVENIO (67% SUBS.):"), border=1, fill=True)
    pdf.cell(22, 4.8, clean_latin1("120 h"), border=1, fill=True, align="C")
    pdf.cell(34, 4.8, clean_latin1("$8,500,000 COP"), border=1, fill=True, align="R")
    pdf.set_text_color(16, 115, 65)
    pdf.cell(34, 4.8, clean_latin1(f"${impl_val:,.0f} (-$5.7M)"), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
