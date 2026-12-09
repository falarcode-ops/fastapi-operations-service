from typing import List, Optional, Tuple, Union


RowSpec = Union[Tuple[str], Tuple[str, str], Tuple[str, str, float]]


def clean_latin1(text: str) -> str:
    """Normaliza caracteres tipográficos UTF-8 a latin-1 compatible con FPDF/Helvetica."""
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


def clean_profession(raw_prof: Optional[str]) -> str:
    """Limpia etiquetas de marca interna del cargo profesional mostrado en firmas PDF."""
    base = (raw_prof or "Ingeniero Consultor Líder")
    cleaned = (
        base.replace("— CORALIS-PS", "")
        .replace("- CORALIS-PS", "")
        .replace("CORALIS-PS", "")
        .strip(" -—·")
    )
    return clean_latin1(cleaned or "Ingeniero Consultor Líder")


def draw_info_table(
    pdf,
    title: str,
    rows: List[RowSpec],
    total_w: float = 178.0,
    font_size: float = 7.6,
    line_h: float = 3.8,
    pad_x: float = 1.8,
    pad_y: float = 1.0,
) -> None:
    """Dibuja un cuadro de identificación con ajuste multilínea exacto y cero solapamientos."""
    x0 = pdf.l_margin
    pdf.set_fill_color(245, 248, 252)
    pdf.set_draw_color(195, 210, 225)
    pdf.set_font("Helvetica", "B", max(7.8, font_size + 0.3))
    pdf.set_text_color(18, 38, 58)
    pdf.set_x(x0)
    pdf.cell(total_w, 5.4, clean_latin1(f"  {title}"), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", font_size)
    pdf.set_text_color(40, 45, 55)

    for row in rows:
        y_start = pdf.get_y()
        if len(row) == 1:
            txt = clean_latin1(row[0])
            pdf.set_xy(x0 + pad_x, y_start + pad_y)
            pdf.multi_cell(total_w - 2 * pad_x, line_h, txt)
            row_h = max(line_h + 2 * pad_y, (pdf.get_y() + pad_y) - y_start)
            pdf.rect(x0, y_start, total_w, row_h)
            pdf.set_xy(x0, y_start + row_h)
        else:
            left_txt = clean_latin1(row[0])
            right_txt = clean_latin1(row[1])
            w_left = float(row[2]) if len(row) == 3 else total_w / 2.0
            w_right = total_w - w_left

            pdf.set_xy(x0 + pad_x, y_start + pad_y)
            pdf.multi_cell(w_left - 2 * pad_x, line_h, left_txt)
            y_end_l = pdf.get_y()

            pdf.set_xy(x0 + w_left + pad_x, y_start + pad_y)
            pdf.multi_cell(w_right - 2 * pad_x, line_h, right_txt)
            y_end_r = pdf.get_y()

            row_h = max(line_h + 2 * pad_y, (max(y_end_l, y_end_r) + pad_y) - y_start)
            pdf.rect(x0, y_start, w_left, row_h)
            pdf.rect(x0 + w_left, y_start, w_right, row_h)
            pdf.set_xy(x0, y_start + row_h)


SIGNATURE_VALIDITY_NOTE = (
    "Validez de firmas: Las partes aceptan la suscripción mediante firma manuscrita en papel o firma electrónica/digitalizada "
    "(incluida estampa gráfica) remitida por los canales electrónicos oficiales declarados (Ley 527/1999, Decreto 2364/2012, Decreto 1074/2015 y Art. 244 CGP)."
)


def draw_signature_validity_note(pdf, width: float = 178.0, x: Optional[float] = None, y: Optional[float] = None) -> None:
    """Imprime la nota de validez de firma física y electrónica debajo de las firmas sin invadir el pie de página."""
    if y is not None:
        pdf.set_y(y)
    pdf.set_x(x if x is not None else pdf.l_margin)
    pdf.set_font("Helvetica", "I", 5.5)
    pdf.set_text_color(90, 98, 110)
    pdf.multi_cell(width, 2.5, clean_latin1(SIGNATURE_VALIDITY_NOTE), align="C")
