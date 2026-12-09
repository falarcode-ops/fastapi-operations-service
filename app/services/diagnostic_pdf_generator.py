from typing import Dict, Any, Optional, List, Tuple
from fpdf import FPDF
from app.services.pdf_generator import clean_latin1
from app.services.pdf_layout_helpers import draw_info_table
from app.services.signature_stamp import stamp_consultant_signature
from app.services.diagnostic_flow_pdf import render_process_flow_section, DEFAULT_PROCESS_NODES

FACT_QUESTIONS: List[Tuple[str, str, str]] = [
    ("q_doble_dig", "Integración", "Cero doble digitación entre chats, hojas y software contable"),
    ("q_cotizaciones", "Comercial", "Registro y seguimiento automático de cotizaciones/leads"),
    ("q_cartera", "Financiero", "Control de cartera vencida al día sin reportes manuales"),
    ("q_campo", "Operación/Campo", "Trazabilidad digital (foto/evidencia) de entregas o trabajos"),
    ("q_inventario", "Abastecimiento", "Alertas oportunas de inventario, compras o repuestos"),
    ("q_gerencia", "Dirección", "Visibilidad gerencial diaria en celular sin esperar cierre de mes"),
    ("q_procesos", "Procesos", "Operación estandarizada sin dependencia de una sola persona"),
    ("q_pagos", "Recaudo", "Conciliación ágil de pagos sin revisar pantallazos uno a uno"),
]

VAL_STATUS_MAP = {
    2: ("ÓPTIMO", (16, 150, 95)),
    1: ("PARCIAL", (215, 135, 15)),
    0: ("BRECHA", (205, 50, 50)),
}


def _audit_rows(scores: Dict[str, Any]) -> List[Tuple[str, str, str, Tuple[int, int, int]]]:
    """Extract normalized audit rows from sector snapshot or legacy FACT_QUESTIONS."""
    audit_list = scores.get("_audit")
    if isinstance(audit_list, list) and audit_list:
        rows = []
        for item in audit_list:
            val = int(item.get("value") if item.get("value") is not None else 0)
            fallback_txt, st_col = VAL_STATUS_MAP.get(val, VAL_STATUS_MAP[0])
            st_txt = str(item.get("answer_short") or fallback_txt)[:22]
            rows.append((
                str(item.get("area") or "Operación")[:18],
                str(item.get("short") or item.get("id") or "")[:68],
                st_txt,
                st_col,
            ))
        return rows
    legacy_answers = scores.get("answers") if isinstance(scores.get("answers"), dict) else scores
    rows = []
    for qkey, area, desc in FACT_QUESTIONS:
        raw_v = int(legacy_answers.get(qkey) if qkey in legacy_answers else 0)
        st_txt, st_col = VAL_STATUS_MAP.get(raw_v, VAL_STATUS_MAP[0])
        rows.append((area, desc[:68], st_txt, st_col))
    return rows

ROADMAP_BY_PRODUCT = {
    "Producto 1": [
        ("Días 1–10 (Quick-Win)", "Mapeo del cuello de botella principal y despliegue del Conector Rápido integrando tus herramientas actuales."),
        ("Días 11–30 (Estabilización)", "Validación en vivo con el equipo, capacitación grabada y medición real de horas semanales liberadas."),
        ("Días 31–90 (Escalado)", "Evaluación de Cabina Gerencial o segundo conector para consolidar control comercial y financiero."),
    ],
    "Producto 2": [
        ("Días 1–15 (Datos)", "Normalización de fuentes (software contable + hojas de cálculo) y definición de KPIs gerenciales."),
        ("Días 16–30 (Cabina)", "Despliegue de la Cabina Gerencial interactiva en web/celular con actualización automatizada."),
        ("Días 31–90 (Gobierno)", "Seguimiento quincenal de indicadores y automatización de alertas críticas de cartera o stock."),
    ],
    "Producto 3": [
        ("Días 1–20 (Base SaaS)", "Alistamiento en servidor gestionado, carga de datos depurados e integración API con software contable."),
        ("Días 21–45 (Módulos + UAT)", "Despliegue de módulos operativos a medida (web/móvil offline) y validación en pruebas UAT."),
        ("Días 46–90 (Go-Live)", "Operación productiva con soporte continuo (<24h), trazabilidad 360° y tablero directivo en vivo."),
    ],
}


class DiagnosticReportPdf(FPDF):
    def __init__(self, diag_code: str, consultant_footer: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.diag_code = clean_latin1(diag_code)
        self.consultant_footer = clean_latin1(consultant_footer)

    def header(self):
        self.set_fill_color(18, 38, 58)
        self.rect(0, 0, 210, 14, "F")
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(14, 2)
        self.cell(125, 10, clean_latin1("REPORTE EJECUTIVO DE DIAGNÓSTICO OPERATIVO Y ROI"))
        self.set_font("Helvetica", "B", 8)
        self.set_xy(140, 2)
        self.cell(56, 10, self.diag_code, align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(4.5)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.4)
        self.set_text_color(120, 125, 135)
        self.cell(130, 7, self.consultant_footer, align="L")
        self.cell(52, 7, f"Página {self.page_no()}/{{nb}}", align="R")


def _pick_roadmap(product_name: str) -> List[Tuple[str, str]]:
    for key in ("Producto 3", "Producto 2", "Producto 1"):
        if key in (product_name or ""):
            return ROADMAP_BY_PRODUCT[key]
    return ROADMAP_BY_PRODUCT["Producto 1"]


def _render_roi_breakdown(pdf: FPDF, roi_model: Dict[str, Any]) -> None:
    """Dibuja tabla ejecutiva por rango salarial y fugas operativas sin exponer fórmulas internas."""
    segs = roi_model.get("segments") or []
    copq = roi_model.get("copq") or {}
    leak = float(roi_model.get("monthly_leak_cop") or 0)
    if not segs and leak <= 0:
        return
    pdf.set_font("Helvetica", "B", 7.8)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 4.6, clean_latin1("1B. IMPACTO OPERATIVO ESTIMADO POR GRUPOS DE TRABAJO"), new_x="LMARGIN", new_y="NEXT")
    headers = [("Rol / Especialidad", 48, "L"), ("Pers.", 12, "C"), ("Rango Salarial", 48, "L"), ("Vinculación", 22, "C"), ("H/Mes", 16, "R"), ("Costo/Mes", 32, "R")]
    pdf.set_fill_color(234, 240, 247)
    pdf.set_draw_color(205, 214, 224)
    pdf.set_font("Helvetica", "B", 6.6)
    for idx, (htxt, hw, ha) in enumerate(headers):
        kw = {"new_x": "LMARGIN", "new_y": "NEXT"} if idx == len(headers) - 1 else {}
        pdf.cell(hw, 4.2, clean_latin1(htxt), border=1, fill=True, align=ha, **kw)
    pdf.set_font("Helvetica", "", 6.5)
    for r_idx, s in enumerate(segs):
        pdf.set_fill_color(250, 252, 255) if r_idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        vinc = "Nómina" if s.get("contract_type") == "nomina" else "Indep."
        s_lbl = str(s.get("salary_label") or f"${float(s.get('monthly_salary_cop') or 0):,.0f}")[:29]
        vals = [
            (f" {str(s.get('role') or '')[:27]}", 48, "L"),
            (f"{int(s.get('people') or 0)}", 12, "C"),
            (f" {s_lbl}", 48, "L"),
            (vinc, 22, "C"),
            (f"{float(s.get('hours_month') or 0):.1f}", 16, "R"),
            (f"${float(s.get('rework_cost_month') or 0):,.0f}", 32, "R"),
        ]
        for idx, (vtxt, vw, va) in enumerate(vals):
            kw = {"new_x": "LMARGIN", "new_y": "NEXT"} if idx == len(vals) - 1 else {}
            pdf.cell(vw, 4.2, clean_latin1(vtxt), border=1, fill=True, align=va, **kw)
    if leak > 0 or copq.get("mode") == "operational_proxy":
        if copq.get("mode") == "operational_proxy":
            f_raw = str(copq.get("incident_frequency_label") or "Ocasional")
            f_short = f_raw.split("(")[0].strip() or f_raw
            i_lbl = str(copq.get("incident_impact_label") or "Impacto operativo")
            leak_desc = f" Fugas operativas ({f_short} · {i_lbl})"
        else:
            leak_desc = " Fugas operativas, reprocesos y oportunidades perdidas al mes"
        pdf.set_fill_color(254, 247, 245)
        pdf.cell(146, 4.2, clean_latin1(leak_desc), border=1, fill=True)
        pdf.set_font("Helvetica", "B", 6.6)
        pdf.cell(32, 4.2, clean_latin1(f"${leak:,.0f}"), border=1, fill=True, align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2.5)


def generate_diagnostic_pdf(diag: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> bytes:
    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    diag_code = f"DIAG-{int(diag.get('id') or 1):03d}"
    footer_txt = f"Ing. {c_name} · {doc_display} · Diagnóstico Operativo & Automatización"

    pdf = DiagnosticReportPdf(diag_code=diag_code, consultant_footer=footer_txt)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_margins(16, 17, 16)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 11.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5.5, clean_latin1("DIAGNÓSTICO DE MADUREZ OPERATIVA, COSTO DEL CAOS Y HOJA DE RUTA"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    created = str(diag.get("created_at") or "")[:10]
    info_rows = [
        (f"EMPRESA: {diag.get('company_name') or '—'}", f"FECHA: {created}", 126.0),
        (f"CONTACTO: {diag.get('contact_name') or '—'}", f"SECTOR: {diag.get('sector') or 'MiPyme'}", 104.0),
        (f"EQUIPO: {diag.get('employees_range') or '—'}", f"HERRAMIENTAS: {diag.get('current_tools') or 'Hojas / Chats / Contable'}", 72.0),
    ]
    draw_info_table(pdf, "1. PERFIL OPERATIVO EVALUADO", info_rows, total_w=178.0, font_size=7.4, line_h=3.6)
    pdf.ln(3)

    # 3 TARJETAS FINANCIERAS Y DE MADUREZ
    scores = diag.get("scores_json") or {}
    roi_model = scores.get("_roi_model") or {}
    maturity = int(diag.get("maturity_score") or 0)
    hrs_week = float(diag.get("manual_hours_week") or 0)
    hrs_month = float(roi_model.get("manual_hours_month") or (hrs_week * 4.0))
    hourly_cost = float(roi_model.get("hourly_cost_cop") or scores.get("_hourly_cost_cop") or 18000)
    monthly_leak = float(roi_model.get("monthly_leak_cop") or scores.get("_monthly_leak_cop") or 0)
    rework_mo = float(roi_model.get("rework_cost_month") or (hrs_month * hourly_cost))
    chaos_cost_mo = float(roi_model.get("total_chaos_cost_month") or scores.get("_total_chaos_cost_month") or (rework_mo + monthly_leak))
    savings_mo = chaos_cost_mo * 0.65
    hrs_saved_mo = int(round(hrs_month * 0.65))
    chaos_sub = (
        f"Retrabajo ${rework_mo:,.0f} + Fugas ${monthly_leak:,.0f}"
        if roi_model.get("segments")
        else f"{hrs_week:.0f} h/sem + fugas operativas"
    )

    y_k = pdf.get_y()
    cards = [
        ("MADUREZ OPERATIVA", f"{maturity}%", "Nivel actual verificado", (18, 38, 58)),
        ("COSTO OCULTO DEL CAOS", f"${chaos_cost_mo:,.0f} /mes", chaos_sub, (190, 45, 45)),
        ("AHORRO POTENCIAL EST.", f"${savings_mo:,.0f} /mes", f"~{hrs_saved_mo} h/mes (~${savings_mo*12:,.0f}/año)", (5, 145, 95)),
    ]
    for idx, (lbl, big, sub, col) in enumerate(cards):
        cx = 16 + idx * 60
        pdf.set_fill_color(245, 248, 252)
        pdf.set_draw_color(195, 210, 225)
        pdf.rect(cx, y_k, 58, 17, "DF")
        pdf.set_xy(cx + 2, y_k + 1.8)
        pdf.set_font("Helvetica", "B", 6.8)
        pdf.set_text_color(80, 90, 105)
        pdf.cell(54, 3.5, clean_latin1(lbl))
        pdf.set_xy(cx + 2, y_k + 6.0)
        pdf.set_font("Helvetica", "B", 10.8)
        pdf.set_text_color(*col)
        pdf.cell(54, 5.2, clean_latin1(big))
        pdf.set_xy(cx + 2, y_k + 11.8)
        pdf.set_font("Helvetica", "", 6.4)
        pdf.set_text_color(95, 105, 120)
        pdf.cell(54, 3.5, clean_latin1(sub))
    pdf.set_y(y_k + 20)
    _render_roi_breakdown(pdf, roi_model)

    # AUDITORÍA OPERATIVA GUIADA POR RUBRO
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5, clean_latin1("2. AUDITORÍA OPERATIVA GUIADA POR RUBRO"), new_x="LMARGIN", new_y="NEXT")

    for idx, (area, desc, st_txt, st_col) in enumerate(_audit_rows(scores)):
        pdf.set_fill_color(248, 250, 253) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_draw_color(215, 222, 230)
        pdf.set_font("Helvetica", "B", 7.0)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(28, 4.8, clean_latin1(f" {area}"), border=1, fill=True)
        pdf.set_font("Helvetica", "", 7.0)
        pdf.set_text_color(40, 45, 55)
        pdf.cell(112, 4.8, clean_latin1(f" {desc}"), border=1, fill=True)
        pdf.set_font("Helvetica", "B", 6.7)
        pdf.set_text_color(*st_col)
        pdf.cell(38, 4.8, clean_latin1(st_txt), border=1, fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    # RECOMENDACIÓN + HOJA DE RUTA 30/60/90
    rec_prod = diag.get("recommended_product") or "Producto 1 — Conector Rápido"
    pdf.set_fill_color(235, 245, 240)
    pdf.set_draw_color(16, 185, 129)
    pdf.set_font("Helvetica", "B", 8.0)
    pdf.set_text_color(5, 130, 90)
    pdf.cell(178, 5.5, clean_latin1("  3. SOLUCIÓN RECOMENDADA Y HOJA DE RUTA 30 / 60 / 90 DÍAS"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 7.3)
    pdf.set_text_color(30, 40, 45)
    summary = (
        f"Brecha Prioritaria: {diag.get('primary_bottleneck') or 'Procesos desconectados'}  |  "
        f"Solución Sugerida: {rec_prod}\n"
        f"Observaciones: {diag.get('notes') or 'Integrar y potenciar las herramientas actuales sin reemplazar el software contable vigente.'}"
    )
    pdf.multi_cell(178, 3.8, clean_latin1(summary), border="LRB")
    pdf.ln(1.8)

    for step_lbl, step_desc in _pick_roadmap(rec_prod):
        pdf.set_font("Helvetica", "B", 7.2)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(38, 4.2, clean_latin1(f"• {step_lbl}:"))
        pdf.set_font("Helvetica", "", 7.1)
        pdf.set_text_color(40, 45, 55)
        pdf.multi_cell(140, 3.8, clean_latin1(step_desc))

    # PÁGINA 2: MAPA VECTORIAL DE FLUJO DE PROCESOS Y SOLUCIONES MODULARES
    from app.services.diagnostic_roi_calculator import infer_process_nodes
    raw_nodes = scores.get("_process_nodes") or DEFAULT_PROCESS_NODES
    process_nodes = infer_process_nodes(raw_nodes, diag.get("current_tools") or "", scores.get("_audit") or [])
    render_process_flow_section(pdf, process_nodes)

    # FIRMA
    pdf.ln(6)
    y_sig = pdf.get_y()
    stamp_consultant_signature(pdf, cfg, x_center=105.0, y_line=y_sig + 13.0)
    pdf.line(64, y_sig + 13, 146, y_sig + 13)
    pdf.set_xy(64, y_sig + 14.5)
    pdf.set_font("Helvetica", "B", 8.0)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(82, 4.0, clean_latin1(c_name.upper()), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(64, y_sig + 18.5)
    pdf.set_font("Helvetica", "", 7.3)
    pdf.cell(82, 3.8, clean_latin1(f"{doc_display} · Ingeniero Consultor Líder"), align="C")

    return bytes(pdf.output())
