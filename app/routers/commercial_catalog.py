from typing import Optional, List, Dict, Any
from fastapi import APIRouter, UploadFile, File
from app.services.signature_stamp import process_and_store_signature, clear_stored_signature
from app.database import get_db

router = APIRouter(tags=["Catálogo Comercial & Productos B2B / Comunitarios"])

# ── 1. PAQUETES DE CONSULTORÍA & SUITES ─────────────────────
CONSULTING_PACKAGES = [
    {
        "id": 1,
        "code": "SUITE-PYME-OPS",
        "name": "Suite de Gestión Operativa, Medición & Enlace Alegra (PWA + N8N)",
        "description": "Suite modular a la medida para acueductos comunitarios y PYMEs: captura móvil en campo, panel central web, liquidación tarifaria y enlace automático con Alegra.",
        "min_employees": 1, "max_employees": 9999, "standards_count": 5, "duration_months": 36, "is_active": True,
        "scope": [
            "Dashboard Web Central de Gestión (Administración, Comercial & Operaciones)",
            "Módulo Móvil PWA para Fontanería/Campo (Lecturas con foto y validación)",
            "Motor de Liquidación Tarifaria y Facturación (CRA / Subsidios)",
            "Sincronización Bidireccional vía n8n con API de Alegra (Facturas y Cartera)",
            "Capacitación Práctica en Terreno y Acompañamiento en Primer Ciclo",
            "Infraestructura Cloud 24/7 (VPS, PostgreSQL y Respaldos Diarios)",
            "Soporte Operativo Mensual con Estabilidad Tarifaria (Convenio 36 Meses)"
        ]
    },
    {
        "id": 2,
        "code": "TIER1-QUICKWIN",
        "name": "Sprint Diagnóstico & Quick Wins",
        "description": "Diagnóstico de cuellos de botella, mapa de flujo de valor (VSM) y automatización prototipo.",
        "min_employees": 1, "max_employees": 9999, "standards_count": 3, "duration_months": 1, "is_active": True,
        "scope": [
            "Diagnóstico Operativo de Fricciones",
            "Mapeo de Procesos y Cuellos de Botella",
            "Prototipo de Automatización Operativa n8n / Python",
            "Presentación Ejecutiva con ROI Estimado"
        ]
    },
    {
        "id": 3,
        "code": "TIER2-CORE",
        "name": "Transformación Operativa, n8n & Power BI",
        "description": "Estandarización de procesos críticos, flujos automatizados de producción y tablero de telemetría.",
        "min_employees": 5, "max_employees": 9999, "standards_count": 7, "duration_months": 3, "is_active": True,
        "scope": [
            "Estandarización de 3 a 5 Procesos Core",
            "Pipelines de Automatización n8n / Python en Producción",
            "Dashboard Power BI Conectado a ERP / PostgreSQL",
            "Capacitación del Equipo y Documentación SOW",
            "Soporte y Ajustes Post-Despliegue (30 días)"
        ]
    },
    {
        "id": 4,
        "code": "TIER3-RETAINER",
        "name": "Dirección de Operaciones & Automatización Fraccionada",
        "description": "Acompañamiento continuo mensual como Director Fraccional de Operaciones y Procesos.",
        "min_employees": 10, "max_employees": 9999, "standards_count": 12, "duration_months": 6, "is_active": True,
        "scope": [
            "Comité Semanal de Operaciones & Telemetría",
            "Mantenimiento y Evolución de Flujos n8n",
            "Optimización Continua de Indicadores Power BI",
            "Auditoría Periódica de Eficiencia y Costos"
        ]
    }
]

VISIT_ZONES = [
    {"id": 1, "zone_name": "Sesión Virtual / Remota (Google Meet / Zoom)", "price": 0, "is_active": 1},
    {"id": 2, "zone_name": "Levantamiento In Situ (Bogotá Urbana)", "price": 180000, "is_active": 1},
    {"id": 3, "zone_name": "Levantamiento In Situ (Sabana / Zona Veredal)", "price": 250000, "is_active": 1}
]

PRICING_RULES = [
    {"id": 1, "package_code": "SUITE-PYME-OPS", "min_employees": 1, "max_employees": 9999, "risk_level": 1, "implementation_price": 2800000, "monthly_price": 490000, "is_active": 1},
    {"id": 2, "package_code": "TIER1-QUICKWIN", "min_employees": 1, "max_employees": 9999, "risk_level": 1, "implementation_price": 2200000, "monthly_price": 0, "is_active": 1},
    {"id": 3, "package_code": "TIER2-CORE", "min_employees": 5, "max_employees": 9999, "risk_level": 1, "implementation_price": 7500000, "monthly_price": 0, "is_active": 1},
    {"id": 4, "package_code": "TIER3-RETAINER", "min_employees": 10, "max_employees": 9999, "risk_level": 1, "implementation_price": 0, "monthly_price": 2500000, "is_active": 1}
]

COMMERCIAL_CONDITIONS = [
    {"key": "quote_validity_days", "label": "Validez de la Propuesta", "description": "Tiempo de vigencia de la oferta comercial.", "value": "15 días calendario"},
    {"key": "permanence_term", "label": "Término de Permanencia y Estabilidad Tarifaria", "description": "Compromiso de permanencia para acceder a la tarifa preferencial de impacto social.", "value": "36 meses (3 años) con canon mensual congelado durante el primer año y ajuste anual según IPC DANE"},
    {"key": "payment_terms", "label": "Forma de Pago del Setup / Puesta en Marcha", "description": "Condición de pago del valor de implantación inicial.", "value": "50% anticipo al acta de inicio / 50% contra entrega a satisfacción en producción (o diferido en cuotas)"},
    {"key": "monthly_billing_mode", "label": "Cobro Mensual Recurrente (Soporte & Cloud)", "description": "Mecanismo de facturación del canon mensual de soporte e infraestructura.", "value": "Cuenta de Cobro emitida los primeros 5 días de cada mes calendario vencido"},
    {"key": "tax_regime_clause", "label": "Régimen Tributario del Contratista", "description": "Declaración fiscal del consultor independiente ante el cliente.", "value": "Persona Natural No Responsable de IVA (Art. 437 Par. 3 y Art. 616-2 E.T. - Tarifa 0% IVA / Legalizado vía Documento Soporte Electrónico en Alegra)"},
    {"key": "warranty_sla", "label": "Garantía Técnica y Soporte Operativo", "description": "Nivel de servicio y asistencia técnica garantizada.", "value": "Soporte técnico continuo garantizado durante toda la vigencia del convenio con tiempo de respuesta < 24h hábiles"}
]

COREPRICE_PRODUCTS = [
    {"sku": "SRV-SUITE-SETUP", "name": "Implantación & Customización Suite PYME/Comunitaria (Dashboard + Alegra + N8N)", "brand": "CORALIS-PS", "price": 2800000.0, "category": "Desarrollo a la Medida", "unit": "Proyecto"},
    {"sku": "SRV-SUITE-SUPPORT", "name": "Soporte Operativo & Acompañamiento en Liquidación Mensual (Retainer PYME)", "brand": "CORALIS-PS", "price": 350000.0, "category": "Soporte & Acompañamiento", "unit": "Mes"},
    {"sku": "SRV-SUITE-CLOUD", "name": "Infraestructura Cloud, Base de Datos PostgreSQL & Respaldo Cifrado", "brand": "CORALIS-PS", "price": 140000.0, "category": "Infraestructura Cloud", "unit": "Mes"},
    {"sku": "SRV-ALEGRA-SYNC", "name": "Conector de Sincronización Automática API Alegra (Facturación & Cartera)", "brand": "CORALIS-PS", "price": 1200000.0, "category": "Integraciones API", "unit": "Módulo"},
    {"sku": "SRV-FIELD-APP", "name": "PWA Móvil de Micromedición & Órdenes de Fontanería en Campo", "brand": "CORALIS-PS", "price": 1600000.0, "category": "Aplicativos Móviles", "unit": "Módulo"},
    {"sku": "SRV-DIAG-01", "name": "Sprint Diagnóstico Operativo & Quick-Wins (1 Mes)", "brand": "CORALIS-PS", "price": 2200000.0, "category": "Procesos", "unit": "Servicio"},
    {"sku": "SRV-AUTO-02", "name": "Implementación de Pipelines n8n & Python (Flujos B2B)", "brand": "CORALIS-PS", "price": 4500000.0, "category": "Automatización", "unit": "Proyecto"},
    {"sku": "SRV-DASH-03", "name": "Diseño y Construcción de Dashboard Power BI / Telemetría", "brand": "CORALIS-PS", "price": 3000000.0, "category": "Business Intelligence", "unit": "Tablero"},
    {"sku": "SRV-FRAC-04", "name": "Dirección de Operaciones & Automatización Fraccionada (Mensual)", "brand": "CORALIS-PS", "price": 2500000.0, "category": "Retainer", "unit": "Mes"}
]

# ── 2. RUTAS DE GESTIÓN COMERCIAL & ADAPTADORES ─────────────
@router.get("/v1/sgsst/commercial/packages")
@router.get("/sgsst/commercial/packages")
def list_packages():
    return CONSULTING_PACKAGES

@router.get("/v1/sgsst/commercial/visit-pricing")
@router.get("/sgsst/commercial/visit-pricing")
def list_visit_pricing():
    return VISIT_ZONES

@router.get("/v1/sgsst/commercial/pricing")
@router.get("/sgsst/commercial/pricing")
def list_pricing():
    return PRICING_RULES

@router.get("/v1/sgsst/commercial/pricing/quote")
@router.get("/sgsst/commercial/pricing/quote")
def quote_pricing(package_code: str = "SUITE-PYME-OPS", employees: int = 5, risk_level: int = 1):
    rule = next((p for p in PRICING_RULES if p["package_code"] == package_code), PRICING_RULES[0])
    return {
        "found": True,
        "package_code": package_code,
        "implementation_price": rule["implementation_price"],
        "monthly_price": rule["monthly_price"],
        "employees": employees,
        "risk_level": risk_level
    }

@router.get("/v1/sgsst/commercial/conditions")
@router.get("/sgsst/commercial/conditions")
def list_commercial_conditions():
    return COMMERCIAL_CONDITIONS

@router.put("/v1/sgsst/commercial/conditions/{key}")
@router.put("/sgsst/commercial/conditions/{key}")
def update_commercial_condition(key: str, data: Dict[str, Any] = None):
    val = (data or {}).get("value", "")
    for c in COMMERCIAL_CONDITIONS:
        if c["key"] == key:
            c["value"] = val
            return c
    return {"key": key, "value": val}

@router.get("/v1/sgsst/commercial/config")
@router.get("/sgsst/commercial/config")
def get_commercial_company_config():
    with get_db() as db:
        with db.cursor() as cur:
            cur.execute("SELECT key, value FROM system_config;")
            rows = cur.fetchall()
            cfg = {r["key"]: r["value"] for r in rows}
            return {
                "company_name": cfg.get("company_name", "Ing. Fabián Andrés Alarcón Chávez"),
                "company_nit": cfg.get("company_nit", "Persona Natural No Responsable de IVA"),
                "company_phone": cfg.get("company_phone", "+57 314 7767269"),
                "company_website": cfg.get("company_website", "https://www.linkedin.com/in/fabian-alarcon-alacor/"),
                "company_email": cfg.get("company_email", "fabian.andresach@gmail.com"),
                "company_address": cfg.get("company_address", "Bogotá, Colombia"),

                # Consultor / Contratista
                "consultant_full_name": cfg.get("consultant_full_name", "Fabián Andrés Alarcón Chávez"),
                "consultant_document": cfg.get("consultant_document", "1.018.423.637 de Bogotá D.C."),
                "consultant_profession": cfg.get("consultant_profession", "Ingeniero Consultor Líder — CORALIS-PS"),
                "consultant_city": cfg.get("consultant_city", "Bogotá D.C., Colombia"),

                # Datos Bancarios Tradicionales
                "bank_name": cfg.get("bank_name", "Bancolombia"),
                "bank_account_type": cfg.get("bank_account_type", "Ahorros"),
                "bank_account_number": cfg.get("bank_account_number", ""),
                "bank_account_holder": cfg.get("bank_account_holder", "Fabián Andrés Alarcón Chávez"),
                "bank_account_holder_nit": cfg.get("bank_account_holder_nit", "1.018.423.637"),

                # Pagos Interoperables Bre-B
                "bre_b_key": cfg.get("bre_b_key", ""),
                "bre_b_key_type": cfg.get("bre_b_key_type", "Celular"),

                # Firma y Declaración
                "signature_text": cfg.get("signature_text", "Fabián Andrés Alarcón Chávez · Consultor Líder"),
                "signature_image_b64": cfg.get("signature_image_b64", "")
            }

@router.post("/v1/sgsst/commercial/config")
@router.post("/sgsst/commercial/config")
def save_commercial_company_config(data: Dict[str, Any] = None):
    if not data:
        return {"status": "error", "message": "No se enviaron datos de configuración."}
    with get_db() as db:
        with db.cursor() as cur:
            fields = [
                "company_name", "company_nit", "company_phone", 
                "company_website", "company_email", "company_address",
                "consultant_full_name", "consultant_document", "consultant_profession", "consultant_city",
                "bank_name", "bank_account_type", "bank_account_number", "bank_account_holder", "bank_account_holder_nit",
                "bre_b_key", "bre_b_key_type", "signature_text"
            ]
            for field in fields:
                if field in data and data[field] is not None:
                    val = str(data[field]).strip()
                    cur.execute("""
                        INSERT INTO system_config (key, value, updated_at)
                        VALUES (%s, %s, NOW())
                        ON CONFLICT (key) DO UPDATE 
                        SET value = EXCLUDED.value, updated_at = NOW();
                    """, (field, val))
            db.commit()
    return {"status": "ok", "message": "Datos de configuración y recaudos guardados exitosamente."}

@router.get("/v1/sgsst/commercial/settings/logo")
@router.get("/sgsst/commercial/settings/logo")
def get_logo_status():
    return {"has_logo": True, "logo_url": "assets/coralis_logo.png"}

# ── 3. CATÁLOGO COREPRICE & PRODUCTOS B2B ───────────────────
@router.get("/v1/integrations/coreprice/products")
@router.get("/integrations/coreprice/products")
def search_coreprice_products(search: Optional[str] = None, limit: int = 15):
    prods = COREPRICE_PRODUCTS
    if search:
        s = search.lower()
        prods = [p for p in prods if s in p["name"].lower() or s in p["sku"].lower() or s in p["category"].lower()]
    return {"data": prods[:limit]}

@router.get("/v1/integrations/coreprice/products/{sku}")
def get_coreprice_product_by_sku(sku: str):
    res = search_coreprice_products(search=sku, limit=1)
    if res["data"]:
        return res["data"][0]
    return {"sku": sku, "name": f"Servicio {sku}", "price": 0.0}

@router.get("/v1/commercial/products")
def get_services_catalog():
    return [
        {"id": 1, "code": "SUITE-PYME-OPS", "name": "Suite de Gestión Operativa, Medición & Alegra (PWA + N8N)", "price": 2800000.0, "currency": "COP", "category": "Suite Comunitaria / PYME"},
        {"id": 2, "code": "RETAINER-PYME-OPS", "name": "Canon Mensual Soporte Operativo & Cloud (36M)", "price": 490000.0, "currency": "COP", "category": "Soporte & Cloud"},
        {"id": 3, "code": "TIER1_QUICKWIN", "name": "Tier 1: Diagnóstico Operativo & Quick-Win", "price": 600.0, "currency": "USD", "category": "Procesos"},
        {"id": 4, "code": "TIER2_CORE", "name": "Tier 2: Transformación Operativa & Power BI", "price": 2200.0, "currency": "USD", "category": "Automatización"},
        {"id": 5, "code": "TIER3_RETAINER", "name": "Tier 3: Retainer Fraccional de Procesos", "price": 750.0, "currency": "USD", "category": "Retainer"}
    ]


@router.post("/v1/sgsst/commercial/config/signature")
@router.post("/sgsst/commercial/config/signature")
async def upload_commercial_signature(file: UploadFile = File(...)):
    raw = await file.read()
    b64_uri = process_and_store_signature(raw)
    return {"status": "ok", "signature_image_b64": b64_uri}

@router.delete("/v1/sgsst/commercial/config/signature")
@router.delete("/sgsst/commercial/config/signature")
def delete_commercial_signature():
    clear_stored_signature()
    return {"status": "ok", "message": "Estampa de firma eliminada."}
