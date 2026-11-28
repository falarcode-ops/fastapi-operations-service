from typing import Dict, Any, Optional
from fpdf import FPDF
from app.services.pdf_generator import clean_latin1
from app.services.pdf_layout_helpers import draw_info_table
from app.services.signature_stamp import stamp_consultant_signature

DIMENSION_LABELS = [
    ("procesos", "1. Estandarización de Procesos y Roles"),
    ("integracion", "2. Integración entre Herramientas (Cero Doble Digitación)"),
    ("comercial", "3. Trazabilidad Comercial, Cotizaciones y Chats"),
    ("operacion", "4. Control Operativo, Órdenes y Trabajo en Campo"),
    ("inventario", "5. Control de Inventario, Compras y Cartera"),
    ("gerencia", "6. Visibilidad Gerencial e Indicadores en Tiempo Real"),
]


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
        self.cell(125, 10, clean_latin1("REPORTE EJECUTIVO DE DIAGNÓSTICO OPERATIVO (15 MIN)"))
        self.set_font("Helvetica", "B", 8)
        self.set_xy(140, 2)
        self.cell(56, 10, self.diag_code, align="R", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)

    def footer(self):
        self.set_y(-12)
        self.set_draw_color(210, 215, 220)
        self.line(14, self.get_y(), 196, self.get_y())
        self.set_font("Helvetica", "I", 7.5)
        self.set_text_color(120, 125, 135)
        self.cell(130, 7, self.consultant_footer, align="L")
        self.cell(52, 7, f"Página {self.page_no()}/{{nb}}", align="R")


def generate_diagnostic_pdf(diag: Dict[str, Any], config: Optional[Dict[str, Any]] = None) -> bytes:
    cfg = config or {}
    c_name = clean_latin1(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = clean_latin1(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    doc_display = f"C.C. {c_doc}" if not c_doc.upper().startswith("C.C.") else c_doc
    diag_code = f"DIAG-{int(diag.get('id') or 1):03d}"
    footer_txt = f"Ing. {c_name} · {doc_display} · Diagnóstico Operativo & Automatización"

    pdf = DiagnosticReportPdf(diag_code=diag_code, consultant_footer=footer_txt)
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.set_margins(16, 18, 16)
    pdf.add_page()

    # TÍTULO
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("INFORME DE MADUREZ OPERATIVA Y RUTA DE AUTOMATIZACIÓN"), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2.5)

    # IDENTIFICACIÓN
    created = str(diag.get("created_at") or "")[:10]
    info_rows = [
        (f"EMPRESA: {diag.get('company_name') or '—'}", f"FECHA: {created}", 124.0),
        (f"CONTACTO: {diag.get('contact_name') or '—'}", f"SECTOR: {diag.get('sector') or 'MiPyme'}", 104.0),
        (f"EQUIPO: {diag.get('employees_range') or '5-35 colaboradores'}", f"HORAS MANUALES/SEM: {diag.get('manual_hours_week') or 0} h", 104.0),
        (f"HERRAMIENTAS ACTUALES: {diag.get('current_tools') or 'Hojas de cálculo / Mensajería / Software contable'}",),
    ]
    draw_info_table(pdf, "1. PERFIL OPERATIVO EVALUADO", info_rows, total_w=178.0, font_size=7.6, line_h=3.8)
    pdf.ln(4)

    # TARJETAS DE RESULTADO CLAVE
    maturity = int(diag.get("maturity_score") or 0)
    hrs_week = float(diag.get("manual_hours_week") or 0)
    hrs_saved_mo = int(round(hrs_week * 4 * 0.65))
    level_lbl = "CRÍTICO (Alto Potencial de Ahorro)" if maturity < 45 else ("EN TRANSICIÓN" if maturity < 75 else "ESTRUCTURADO")

    y_kpi = pdf.get_y()
    pdf.set_fill_color(240, 246, 252)
    pdf.set_draw_color(195, 210, 225)
    pdf.rect(16, y_kpi, 86, 18, "DF")
    pdf.rect(108, y_kpi, 86, 18, "DF")

    pdf.set_xy(18, y_kpi + 2)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(70, 80, 95)
    pdf.cell(82, 4, clean_latin1("ÍNDICE DE MADUREZ OPERATIVA"))
    pdf.set_xy(18, y_kpi + 6.5)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(82, 6, clean_latin1(f"{maturity}%  —  {level_lbl[:22]}"))

    pdf.set_xy(110, y_kpi + 2)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_text_color(70, 80, 95)
    pdf.cell(82, 4, clean_latin1("TIEMPO OPERATIVO RECUPERABLE ESTIMADO"))
    pdf.set_xy(110, y_kpi + 6.5)
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(82, 6, clean_latin1(f"~{hrs_saved_mo} horas / mes liberadas"))
    pdf.set_y(y_kpi + 22)

    # MATRIZ VISUAL DE 6 DIMENSIONES
    pdf.set_font("Helvetica", "B", 8.5)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5.5, clean_latin1("2. EVALUACIÓN POR DIMENSIÓN OPERATIVA (ESCALA 1 A 5)"), new_x="LMARGIN", new_y="NEXT")

    scores = diag.get("scores_json") or {}
    for key, label in DIMENSION_LABELS:
        val = max(1, min(5, int(scores.get(key) or 1)))
        y_b = pdf.get_y()
        pdf.set_font("Helvetica", "", 7.6)
        pdf.set_text_color(40, 45, 55)
        pdf.cell(104, 5.8, clean_latin1(label))
        # Barra fondo
        bar_x = 122
        bar_w = 56
        pdf.set_fill_color(230, 236, 242)
        pdf.rect(bar_x, y_b + 1.4, bar_w, 3.0, "F")
        # Barra progreso
        if val <= 2:
            pdf.set_fill_color(220, 68, 68)
        elif val == 3:
            pdf.set_fill_color(234, 158, 25)
        else:
            pdf.set_fill_color(16, 185, 129)
        pdf.rect(bar_x, y_b + 1.4, bar_w * (val / 5.0), 3.0, "F")
        pdf.set_xy(180, y_b)
        pdf.set_font("Helvetica", "B", 7.6)
        pdf.cell(14, 5.8, f"{val} / 5", align="R", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3.5)

    # CUELLO DE BOTELLA Y RECOMENDACIÓN
    pdf.set_fill_color(235, 245, 240)
    pdf.set_draw_color(16, 185, 129)
    pdf.set_font("Helvetica", "B", 8.4)
    pdf.set_text_color(5, 130, 90)
    pdf.cell(178, 6, clean_latin1("  3. CUELLO DE BOTELLA PRIORITARIO Y SOLUCIÓN RECOMENDADA"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 7.8)
    pdf.set_text_color(30, 40, 45)
    rec_text = (
        f"Cuello de Botella #1 Detectado: {diag.get('primary_bottleneck') or 'Procesos manuales desconectados'}.\n"
        f"Solución Recomendada (Primer Paso): {diag.get('recommended_product') or 'Producto 1 — Conector Rápido'}.\n"
        f"Observaciones del Consultor: {diag.get('notes') or 'Se recomienda conectar las herramientas actuales sin reemplazar el software contable vigente.'}"
    )
    pdf.multi_cell(178, 4.2, clean_latin1(rec_text), border="LRB")
    pdf.ln(4)

    # FIRMA
    y_sig = pdf.get_y()
    stamp_consultant_signature(pdf, cfg, x_center=105.0, y_line=y_sig + 14.0)
    pdf.line(64, y_sig + 14, 146, y_sig + 14)
    pdf.set_xy(64, y_sig + 15.5)
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(82, 4.2, clean_latin1(c_name.upper()), align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_xy(64, y_sig + 19.7)
    pdf.set_font("Helvetica", "", 7.5)
    pdf.cell(82, 4, clean_latin1(f"{doc_display} · Ingeniero Consultor Líder"), align="C")

    return bytes(pdf.output())
