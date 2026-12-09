"""Servicio de almacenamiento y plantillas editables por convenio (Oferta, Contrato, Acta, NDA)."""
import json
from datetime import date
from typing import Any, Dict, List, Optional
from app.services.contract_clauses import build_contract_clauses
from app.services.nda_clauses import build_nda_clauses

DOC_TYPES = ("OFFER", "CONTRACT", "KICKOFF", "NDA")

_DDL = """
CREATE TABLE IF NOT EXISTS proposal_documents (
    id SERIAL PRIMARY KEY,
    proposal_id INTEGER NOT NULL,
    doc_type VARCHAR(30) NOT NULL,
    content_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (proposal_id, doc_type)
);
"""

DEFAULT_OFFER_CONDITIONS: List[Dict[str, str]] = [
    {"title": "Modelo SaaS & Propiedad Intelectual", "body": "El software, codigo fuente y arquitectura son propiedad exclusiva del Ing. Fabian Andres Alarcon Chavez. El cliente adquiere derecho de uso no exclusivo ni transferible durante la vigencia del convenio. Los datos de la operacion son 100% de la entidad."},
    {"title": "Ingesta en Modelos LLM / IA & Exencion por Terceros", "body": "Como parte del desarrollo agil, automatizaciones (n8n/Python) y soporte, la informacion podra procesarse en al menos un modelo LLM aplicando minimizacion de datos sensibles. La aceptacion de la oferta aprueba este tratamiento; el consultor aplicara debida diligencia sin asumir responsabilidad por politicas de proveedores externos de IA."},
    {"title": "Alcance Congelado & Control de Cambios", "body": "El alcance queda fijado en los 5 macroprocesos ofertados (incluye 4h/mes soporte menor); cambios de criterio, pivotes o peticiones de terceros tras iniciar no anulan cobros y requieren Otro Si aparte."},
    {"title": "Exclusion de Servicios TIC Propios", "body": "No constituye outsourcing de TIC. No incluye soporte a hardware, cableado, redes LAN/WiFi, impresoras, sistemas operativos ni administracion de software ajeno a la suite."},
    {"title": "Dominio Web & Costos de Terceros", "body": "El dominio web institucional y el hosting de pagina web informativa son adquiridos, renovados y asumidos directamente por el cliente (no incluidos en Setup ni canon). No incluye herramientas de diseno, software biometrico ni licencias externas (Alegra/pasarelas)."},
    {"title": "Almacenamiento & Respaldos Estandar", "body": "Capacidad en VPS de hasta 15 GB SSD (hasta 300 suscriptores, 5 usuarios web, 3 moviles, 500 consultas LLM/mes y 600 avisos Telegram/mes). No incluye redundancia multizona ni DRP. Escalamientos adicionales se trasladan a precio de costo del proveedor."},
    {"title": "Pasarelas de Pago & Comercio Digital", "body": "La integracion tecnica no asume costos de vinculacion comercial, comisiones por transaccion (PSE/tarjetas) ni tarifas de dispersion bancaria."},
    {"title": "Exencion Legal, Homologaciones & Autoridad", "body": "Plantillas (CCU/actas) son referenciales bajo validacion del cliente (Ley 142/1994, SSPD, CRA, DIAN). No incluye polizas, auditorias, ISO ni calidad de Proveedor Tecnologico DIAN (opera en ALEGRA). El codigo es secreto empresarial (Dec. 486) y ante orden de autoridad solo se entregan datos abiertos (SQL/CSV/XLSX)."},
    {"title": "Facturacion, Mora & Exportacion Autonoma", "body": "Mensualidades cobradas mediante Cuenta de Cobro los primeros 5 dias calendario de cada mes vencido. Mora > 8 dias calendario faculta suspender la operacion SaaS manteniendo habilitada la autodescarga de datos (SQL/CSV/XLSX). Al terminar el convenio habra 30 dias calendario para respaldo autonomo previo a la purga definitiva."},
    {"title": "Proteccion de Datos (Ley 1581/2012 y Decreto 1074/2015)", "body": "El cliente actua como Responsable del Tratamiento de los datos de sus suscriptores; el consultor actua exclusivamente como Encargado del Tratamiento para fines tecnicos."},
    {"title": "Pruebas Setup, Aceptacion & No Retracto (Ley 527/1999)", "body": "Prueba de 15 dias habiles tras despliegue. Sin objeciones criticas escritas opera aceptacion tacita y pago saldo Setup en 5 dias calendario. En desarrollo B2B a medida iniciado no aplica retracto (Art. 47 Ley 1480/2011) ni devolucion del anticipo por desistimiento o no uso."},
    {"title": "SLA & Limites por Redes Rurales", "body": "Atencion prioritaria < 4h habiles en incidentes criticos y < 24h habiles en soporte general. Se exime responsabilidad por caidas de operadores moviles rurales, energia local o APIs externas (Alegra, Telegram, VPS/IA)."},
    {"title": "Veracidad de Datos Migrados", "body": "La fidelidad, cuadre de cartera y depuracion de la informacion suministrada para la carga inicial son responsabilidad del cliente."},
    {"title": "Permanencia & Clausula Penal", "body": "Permanencia de 36 meses desde la Puesta en Marcha, vinculante a directivas sucesoras. La terminacion anticipada sin justa causa exige restituir el subsidio comercial del Setup ($5.700.000 COP = $8.5M plena menos $2.8M pactado) y clausula penal del 50% de mensualidades restantes (Art. 1592 y 1601 C.C.). Ante fuerza mayor definitiva, incapacidad o deceso del consultor (Arts. 64 y 2062 C.C.) termina sin multa con respaldo abierto de datos."},
]


def ensure_documents_table(cur) -> None:
    cur.execute(_DDL)


def build_default_doc(doc_type: str, prop: Dict[str, Any], cust: Dict[str, Any], cfg: Dict[str, Any]) -> Dict[str, Any]:
    dtype = doc_type.upper().strip()
    is_suite = "SUITE" in (prop.get("title") or "").upper()
    impl_val = 2800000.0 if is_suite else float(prop.get("estimated_value") or 2800000.0)
    month_val = 490000.0 if is_suite else 0.0
    platform = str(cfg.get("platform_name") or prop.get("platform_name") or "HIDRION")
    city = str(cust.get("city") or "Chiquinquirá, Boyacá")
    address = str(cust.get("address") or "Vereda Sucre Oriental, Sector El Triángulo")
    contact = str(cust.get("contact_name") or "Representante Legal")
    c_name = str(cfg.get("consultant_full_name") or "Fabián Andrés Alarcón Chávez")
    c_doc = str(cfg.get("consultant_document") or "79.922.097 de Bogotá D.C.")
    c_city = str(cfg.get("consultant_city") or "Bogotá D.C., Colombia")
    c_email = str(cfg.get("company_email") or "falarcon.apps2024@gmail.com")
    c_phone = str(cfg.get("company_phone") or "+57 312 4812295")
    prop_num = prop.get("proposal_number") or f"PROP-2026-{prop.get('id', 1):03d}"

    if dtype == "OFFER":
        scope = (
            "Implantacion de Suite Operativa Integral para Acueducto / PYME bajo 5 Macroprocesos: "
            "(1) Direccion Estrategica: Dashboards gerenciales de telemetria, KPIs y reporteria normativa; "
            "(2) Comercial y Marketing: Portal institucional, catastro de suscriptores, modulo de PQRS y notificaciones Telegram/n8n; "
            "(3) Administrativo, Abastecimiento y Talento Humano: Control de compras, almacen de insumos/repuestos y cuadrillas; "
            "(4) Financiero y Contable: Facturacion periodica masiva, cartera, edades de mora e integracion API bidireccional con ALEGRA; "
            "(5) Operativo Misional: PWA Movil 100% Offline-First para toma de lecturas con foto-evidencia, rutas y corte/reconexion."
        ) if is_suite else (prop.get("scope_description") or "")
        return {
            "header_meta": {
                "doc_date": str(prop.get("created_at") or "2026-11-06")[:10],
                "validity_days": 30,
                "platform_name": platform,
                "setup_price": impl_val,
                "monthly_price": month_val,
                "commercial_setup": 8500000.0 if is_suite else impl_val * 2.0,
                "commercial_monthly": 1130000.0 if is_suite else month_val * 2.0,
            },
            "scope_text": scope,
            "clauses": [dict(c) for c in DEFAULT_OFFER_CONDITIONS],
        }

    if dtype == "CONTRACT":
        cl = build_contract_clauses(city, address, cust.get("email") or "", cust.get("phone") or "", c_city, platform, c_email, c_phone)
        company = cust.get("company_name") or prop.get("client_name") or "ENTIDAD CONTRATANTE"
        nit = cust.get("nit") or prop.get("customer_nit") or "POR DEFINIR"
        return {
            "header_meta": {
                "contract_date": str(prop.get("created_at") or date.today().isoformat())[:10],
                "platform_name": platform,
                "city": city,
                "address": address,
                "contact_name": contact,
                "setup_price": impl_val,
                "monthly_price": month_val,
                "term_months": 36,
            },
            "intro_text": (
                f"Entre los suscritos a saber: por una parte, {company}, identificada con el NIT {nit}, representada legalmente por "
                f"{contact}, quien en adelante se denominará EL CONTRATANTE; y por la otra, {c_name.upper()}, identificado con C.C. {c_doc}, "
                f"Ingeniero Consultor Líder quien en adelante se denominará EL CONTRATISTA, hemos acordado celebrar el presente Contrato de Prestación "
                f"de Servicios Profesionales de Ingeniería y Suministro SaaS, regulado por las siguientes:"
            ),
            "clauses": [{"title": t, "body": b} for t, b in cl],
        }

    if dtype == "KICKOFF":
        return {
            "header_meta": {
                "act_date": date.today().isoformat(),
                "city": city,
                "contact_name": contact,
                "platform_name": platform,
                "advance_amount": impl_val * 0.5,
                "balance_amount": impl_val * 0.5,
            },
            "intro_text": (
                f"Las partes suscriben la presente Acta de Inicio para formalizar el arranque del despliegue de la plataforma SaaS {platform} "
                f"bajo los términos del Contrato CTR-{prop_num}. El inicio efectivo de las actividades de ingeniería y parametrización (Setup) "
                f"queda perfeccionado una vez verificados: (a) la suscripción del Contrato CTR-{prop_num}; (b) el recaudo efectivo del anticipo "
                f"del 50% ($1.400.000 COP, Cuenta de Cobro CC-2026-001); y (c) la entrega de los insumos iniciales listados en el numeral 3."
            ),
            "checklist": [
                {"item": "Catastro de Suscriptores y Saldos Depurados", "desc": "Hojas de cálculo/BD validadas por el Acueducto (Cláusula 13a).", "status": "[  ] Entregado"},
                {"item": "Acceso y Token API de Software Contable ALEGRA", "desc": "Plan activo con API gestionado por el cliente (Cláusula 20a).", "status": "[  ] Entregado"},
                {"item": "Dominio Web Institucional y Hosting de Página Web", "desc": "Adquiridos y costeados por el cliente (Cláusula 4a).", "status": "[  ] Entregado"},
                {"item": "Designación de 4 Enlaces Operativos y Canales", "desc": "Junta, Contadora, Analista Admin. y Fontanero (Telegram/Correo).", "status": "[  ] Entregado"},
            ],
            "phases": [
                {"title": "Fase 1 (Semanas 1 - 2)", "detail": "Alistamiento en servidor gestionado por el contratista, migración de catastro depurado e integración API ALEGRA."},
                {"title": "Fase 2 (Semanas 3 - 4)", "detail": f"Parametrización de los 5 macroprocesos de {platform}: Dirección, Comercial/PQRS/Telegram-n8n, Admin./Bodega, Financiero y PWA Móvil Offline."},
                {"title": "Fase 3 (Semanas 4 - 5)", "detail": "Notificación escrita de Entrega a Pruebas (UAT) con credenciales + plazo improrrogable de 15 días hábiles (Cláusula 10a · Ley 527/1999)."},
                {"title": "Hito Go-Live y Pagos", "detail": "Con la aceptación expresa, tácita (día hábil 15) o uso real: (1) pago saldo 50% Setup ($1.400.000 COP) en 5 días calendario; (2) inicio 1a mensualidad ($490.000 COP/mes) y conteo de 36 meses."},
            ],
            "closing_text": (
                f"En constancia de lo anterior y ratificando la vigencia del Contrato CTR-{prop_num} (propiedad intelectual, dominio/hosting del "
                f"contratante, obligación de medios, Ley 1581/2012, Ley 527/1999, Decreto 2364/2012, DSE Res. 000167/2021, API terceros, intangibilidad "
                f"y permanencia de 36 meses), firman dos ejemplares físicos o electrónicos válidos conforme al Art. 244 CGP."
            ),
        }

    # NDA
    company = cust.get("company_name") or prop.get("client_name") or "ENTIDAD CONTRATANTE"
    nit = cust.get("nit") or prop.get("customer_nit") or "POR DEFINIR"
    return {
        "header_meta": {
            "nda_date": str(prop.get("created_at") or date.today().isoformat())[:10],
            "city": city,
            "contact_name": contact,
            "platform_name": platform,
            "post_term_years": 3,
        },
        "intro_text": (
            f"Entre {company} (NIT {nit}), representada por {contact}, y {c_name.upper()} (C.C. {c_doc}), se celebra el presente "
            f"Acuerdo Bilateral de Confidencialidad, Protección de Datos (Ley 1581 de 2012 y Decreto 1074 de 2015) y Custodia de Propiedad Intelectual, "
            f"parte integrante del Contrato CTR-{prop_num}, regido por las siguientes cláusulas:"
        ),
        "clauses": [{"title": t, "body": b} for t, b in build_nda_clauses(platform, 3)],
    }


def load_saved_doc(cur, proposal_id: int, doc_type: str) -> Optional[Dict[str, Any]]:
    ensure_documents_table(cur)
    cur.execute("SELECT content_json FROM proposal_documents WHERE proposal_id = %s AND doc_type = %s;", (proposal_id, doc_type.upper()))
    row = cur.fetchone()
    return dict(row["content_json"]) if row and row.get("content_json") else None


def get_all_deal_docs(cur, proposal_id: int, prop: Dict[str, Any], cust: Dict[str, Any], cfg: Dict[str, Any]) -> Dict[str, Any]:
    ensure_documents_table(cur)
    cur.execute("SELECT doc_type, content_json, updated_at FROM proposal_documents WHERE proposal_id = %s;", (proposal_id,))
    saved = {r["doc_type"].upper(): r for r in cur.fetchall()}
    out: Dict[str, Any] = {}
    for dt in DOC_TYPES:
        base = build_default_doc(dt, prop, cust, cfg)
        row = saved.get(dt)
        if row and isinstance(row.get("content_json"), dict):
            base.update(row["content_json"])
            base["_customized"] = True
            base["_updated_at"] = row["updated_at"].isoformat() if row.get("updated_at") else None
        else:
            base["_customized"] = False
            base["_updated_at"] = None
        out[dt] = base
    return out


def save_deal_doc(cur, proposal_id: int, doc_type: str, content: Dict[str, Any]) -> None:
    ensure_documents_table(cur)
    clean = {k: v for k, v in content.items() if not str(k).startswith("_")}
    cur.execute(
        """
        INSERT INTO proposal_documents (proposal_id, doc_type, content_json, updated_at)
        VALUES (%s, %s, %s::jsonb, NOW())
        ON CONFLICT (proposal_id, doc_type)
        DO UPDATE SET content_json = EXCLUDED.content_json, updated_at = NOW();
        """,
        (proposal_id, doc_type.upper(), json.dumps(clean)),
    )


def reset_deal_doc(cur, proposal_id: int, doc_type: str) -> None:
    ensure_documents_table(cur)
    cur.execute("DELETE FROM proposal_documents WHERE proposal_id = %s AND doc_type = %s;", (proposal_id, doc_type.upper()))
