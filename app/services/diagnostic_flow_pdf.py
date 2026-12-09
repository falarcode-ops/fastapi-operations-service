from typing import Any, Dict, List
from app.services.pdf_generator import clean_latin1

DEFAULT_PROCESS_NODES: List[Dict[str, str]] = [
    {"name": "1. Captación", "tool": "Chats / Ads", "status": "FRICCION", "solution": "Conector CRM + Captura Auto"},
    {"name": "2. Cotización", "tool": "Hojas / PDF", "status": "FRICCION", "solution": "Generador Ofertas 1-Clic"},
    {"name": "3. Operación", "tool": "Papel / Chat", "status": "CRITICO", "solution": "Módulo Campo / PWA Offline"},
    {"name": "4. Inventario", "tool": "Hoja cálculo", "status": "CRITICO", "solution": "Control Stock y Compras"},
    {"name": "5. Facturación", "tool": "Soft. Contable", "status": "FRICCION", "solution": "Integración API Contable"},
    {"name": "6. Gerencia", "tool": "Manual / Mes", "status": "CRITICO", "solution": "Cabina Gerencial en Vivo"},
]

STATUS_COLORS = {
    "OPTIMO": ((235, 250, 243), (16, 165, 105), "FLUIDO"),
    "FLUIDO": ((235, 250, 243), (16, 165, 105), "FLUIDO"),
    "FRICCION": ((255, 248, 232), (217, 138, 18), "FRICCIÓN"),
    "CRITICO": ((254, 238, 238), (208, 48, 48), "CRÍTICO"),
}


def _fit_words(pdf, text: str, max_w: float) -> str:
    """Adjust text to fit within `max_w` mm cleanly on word boundaries without mid-word clipping."""
    txt = clean_latin1(text or "").strip()
    if pdf.get_string_width(txt) <= max_w:
        return txt
    words = txt.split()
    out: List[str] = []
    for w in words:
        cand = " ".join(out + [w])
        if pdf.get_string_width(cand + "...") <= max_w:
            out.append(w)
        else:
            break
    return (" ".join(out) + "...") if out else txt[:18]


def render_process_flow_section(pdf, nodes: List[Dict[str, Any]]) -> None:
    """Renderiza el diagrama vectorial del flujo de procesos y la tabla Nodo -> Solución ARQUEM."""
    clean_nodes = [n for n in (nodes or []) if (n.get("name") or "").strip()]
    if not clean_nodes:
        clean_nodes = DEFAULT_PROCESS_NODES

    pdf.add_page()
    pdf.set_font("Helvetica", "B", 11.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 6, clean_latin1("4. MAPA DE FLUJO DE PROCESOS Y ARQUITECTURA DE SOLUCIÓN ARQUEM"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 7.5)
    pdf.set_text_color(75, 85, 100)
    pdf.cell(178, 4.5, clean_latin1("Diagnóstico visual de nodos operativos, cuellos de botella detectados y módulos tecnológicos recomendados."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    per_row, box_w, gap_x, box_h, x0 = 3, 52.0, 11.0, 25.0, 16.0
    for row_idx in range(0, len(clean_nodes), per_row):
        row_items = clean_nodes[row_idx:row_idx + per_row]
        y_top = pdf.get_y()
        for col_idx, node in enumerate(row_items):
            bx = x0 + col_idx * (box_w + gap_x)
            st_key = (node.get("status") or "FRICCION").upper()
            bg_c, br_c, st_lbl = STATUS_COLORS.get(st_key, STATUS_COLORS["FRICCION"])

            pdf.set_fill_color(*bg_c)
            pdf.set_draw_color(*br_c)
            pdf.set_line_width(0.45)
            pdf.rect(bx, y_top, box_w, box_h, "DF")

            pdf.set_xy(bx + 1.5, y_top + 1.4)
            pdf.set_font("Helvetica", "B", 6.8)
            pdf.set_text_color(18, 38, 58)
            pdf.multi_cell(box_w - 3, 3.1, clean_latin1(node.get("name") or ""))

            pdf.set_xy(bx + 1.5, y_top + 8.3)
            pdf.set_font("Helvetica", "", 6.4)
            pdf.set_text_color(70, 80, 95)
            pdf.cell(box_w - 3, 3.4, _fit_words(pdf, f"Hoy: {node.get('tool') or 'Manual'}", box_w - 3.2))

            pdf.set_xy(bx + 1.5, y_top + 12.1)
            pdf.set_font("Helvetica", "B", 6.3)
            pdf.set_text_color(*br_c)
            pdf.cell(box_w - 3, 3.4, clean_latin1(f"Estado: {st_lbl}"))

            pdf.set_xy(bx + 1.5, y_top + 16.0)
            pdf.set_font("Helvetica", "B", 6.2)
            pdf.set_text_color(5, 130, 90)
            pdf.multi_cell(box_w - 3, 3.0, clean_latin1(f"-> {node.get('solution') or 'Módulo ARQUEM'}"))

            if col_idx < len(row_items) - 1:
                ax1, ax2, ay = bx + box_w + 1.2, bx + box_w + gap_x - 1.5, y_top + box_h / 2.0
                pdf.set_draw_color(100, 115, 135)
                pdf.set_line_width(0.5)
                pdf.line(ax1, ay, ax2, ay)
                pdf.line(ax2 - 2.0, ay - 1.5, ax2, ay)
                pdf.line(ax2 - 2.0, ay + 1.5, ax2, ay)

        pdf.set_line_width(0.2)
        pdf.set_y(y_top + box_h + 5.5)

    pdf.ln(1)
    pdf.set_font("Helvetica", "B", 8.2)
    pdf.set_text_color(18, 38, 58)
    pdf.cell(178, 5.5, clean_latin1("5. MATRIZ DE NODOS Y SOLUCIONES MODULARES PROPUESTAS"), new_x="LMARGIN", new_y="NEXT")

    pdf.set_fill_color(18, 38, 58)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Helvetica", "B", 7.0)
    pdf.cell(46, 5.4, clean_latin1(" NODO DEL PROCESO"), border=1, fill=True)
    pdf.cell(36, 5.4, clean_latin1(" HERRAMIENTA ACTUAL"), border=1, fill=True)
    pdf.cell(22, 5.4, clean_latin1("ESTADO"), border=1, fill=True, align="C")
    pdf.cell(74, 5.4, clean_latin1(" SOLUCIÓN MODULAR ARQUEM"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    for idx, node in enumerate(clean_nodes):
        st_key = (node.get("status") or "FRICCION").upper()
        _, br_c, st_lbl = STATUS_COLORS.get(st_key, STATUS_COLORS["FRICCION"])
        pdf.set_fill_color(248, 250, 253) if idx % 2 == 1 else pdf.set_fill_color(255, 255, 255)
        pdf.set_draw_color(210, 218, 228)
        pdf.set_font("Helvetica", "B", 6.7)
        pdf.set_text_color(18, 38, 58)
        pdf.cell(46, 5.2, " " + _fit_words(pdf, node.get("name") or "", 44), border=1, fill=True)
        pdf.set_font("Helvetica", "", 6.7)
        pdf.set_text_color(55, 65, 80)
        pdf.cell(36, 5.2, " " + _fit_words(pdf, node.get("tool") or "Manual", 34), border=1, fill=True)
        pdf.set_font("Helvetica", "B", 6.6)
        pdf.set_text_color(*br_c)
        pdf.cell(22, 5.2, clean_latin1(st_lbl), border=1, fill=True, align="C")
        pdf.set_font("Helvetica", "B", 6.7)
        pdf.set_text_color(5, 130, 90)
        pdf.cell(74, 5.2, " " + _fit_words(pdf, node.get("solution") or "", 72), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")
