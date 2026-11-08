import base64
import io
import os
from typing import Dict, Any
from PIL import Image
from app.database import get_db

SIG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static", "uploads", "signatures")
SIG_FILE = os.path.join(SIG_DIR, "consultant_signature.png")


def process_and_store_signature(raw_bytes: bytes) -> str:
    """Convierte una imagen de firma (.png/.jpg) en estampa PNG con fondo transparente, la guarda en disco y en system_config."""
    os.makedirs(SIG_DIR, exist_ok=True)
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")

    # Convertir fondo blanco / casi blanco en transparente real
    datas = img.getdata()
    new_data = []
    for r, g, b, a in datas:
        if a < 15 or (r > 228 and g > 228 and b > 228):
            new_data.append((255, 255, 255, 0))
        else:
            new_data.append((r, g, b, a))
    img.putdata(new_data)

    # Recortar bordes vacíos alrededor del trazo
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    # Escalar a resolución óptima para PDF (máx 600px de ancho)
    if img.width > 600:
        ratio = 600.0 / float(img.width)
        img = img.resize((600, max(1, int(img.height * ratio))), Image.Resampling.LANCZOS)

    out_buf = io.BytesIO()
    img.save(out_buf, format="PNG")
    png_bytes = out_buf.getvalue()

    with open(SIG_FILE, "wb") as f:
        f.write(png_bytes)

    b64_uri = "data:image/png;base64," + base64.b64encode(png_bytes).decode("ascii")

    with get_db() as db:
        with db.cursor() as cur:
            cur.execute(
                """
                INSERT INTO system_config (key, value, updated_at)
                VALUES ('signature_image_b64', %s, NOW())
                ON CONFLICT (key) DO UPDATE SET value = EXCLUDED.value, updated_at = NOW();
                """,
                (b64_uri,),
            )
        db.commit()

    return b64_uri


def clear_stored_signature() -> None:
    """Elimina la estampa de firma de system_config y del disco."""
    if os.path.exists(SIG_FILE):
        try:
            os.remove(SIG_FILE)
        except OSError:
            pass
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("DELETE FROM system_config WHERE key = 'signature_image_b64';")
        db.commit()


def stamp_consultant_signature(
    pdf,
    cfg: Dict[str, Any],
    x_center: float,
    y_line: float,
    max_w: float = 44.0,
    max_h: float = 12.5,
) -> None:
    """Estampa la firma manuscrita centrada sobre la línea de firma del consultor en FPDF."""
    png_bytes = None
    b64_val = (cfg or {}).get("signature_image_b64", "")
    if b64_val and "base64," in b64_val:
        try:
            png_bytes = base64.b64decode(b64_val.split("base64,", 1)[1])
        except Exception:
            png_bytes = None

    if not png_bytes and os.path.exists(SIG_FILE):
        try:
            with open(SIG_FILE, "rb") as f:
                png_bytes = f.read()
        except Exception:
            png_bytes = None

    if not png_bytes:
        return

    try:
        img = Image.open(io.BytesIO(png_bytes))
        iw, ih = float(img.width), float(img.height)
        if iw <= 0 or ih <= 0:
            return
        scale = min(max_w / iw, max_h / ih)
        w = iw * scale
        h = ih * scale
        x_pos = x_center - (w / 2.0)
        y_pos = y_line - h + 1.2
        pdf.image(io.BytesIO(png_bytes), x=x_pos, y=y_pos, w=w, h=h)
    except Exception:
        pass
