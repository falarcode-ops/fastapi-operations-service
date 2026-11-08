# CORALIS-PS — Handover de Cierre de Sesión
**Fecha:** 2026-11-07 20:47:00 (COT)  
**Versión Activa:** `v1.7.11`  
**Servidor de Producción:** `100.79.61.18:8020` (Proceso PM2 ID 17 `coralis-ps`)  
**Base de Datos:** PostgreSQL `100.79.61.18:5432` · Base `crm_coralis` · Esquema `portfolio`  
**Entorno Local:** `C:\Users\Acer\Documents\Mis Documetos\Developer\AI\Portfolio_CRM`

---

## 1. Resumen Ejecutivo de la Jornada
Durante la sesión se transformó y estabilizó integralmente el flujo de generación, edición y emisión de ofertas comerciales para **CORALIS-PS** (Servicios Profesionales de Ingeniería de Software y Consultoría B2B), pasando de la versión `v1.7.0` a la versión `v1.7.11`:

1. **Unificación del Flujo Comercial (Fin de la dicotomía Pre-Oferta / Oferta Formal):**
   - Se eliminó el selector bicéfalo de pestañas en el generador modal (`commercial-pre-quotes.js`), unificando todo en una sola **Oferta Comercial Formal (CORALIS-PS)**.
   - En la vista de solicitudes (`requests.js`), se eliminó el botón secundario e inoperante `Ver PDF` que generaba `ReferenceError`, manteniendo únicamente el botón verde oficial `Ver PDF Oficial` en la tarjeta superior.
   - En el backend (`commercial_offers.py`), se configuró la cabecera HTTP con `Content-Disposition: inline`, permitiendo la apertura interactiva inmediata del PDF en una nueva pestaña del navegador.

2. **Diseño Tipográfico y Maquetación del PDF Comercial:**
   - Se solucionó la superposición tipográfica donde el nombre largo de la empresa (`JUNTA ADMINISTRADORA ACUEDUCTO EL TRIANGULO`) colisionaba con el NIT.
   - La razón social ahora dispone de una fila completa de **186 mm**, y la información de NIT, Contacto, Ubicación y Teléfono queda distribuida limpiamente en celdas de **93 mm**.

3. **Ficha del Cliente y Desbloqueo del NIT:**
   - Se integró el botón verde **`Ficha Cliente`** directamente en la cabecera del modal de la solicitud y en la pestaña de datos técnicos.
   - Se corrigió el orden de apilamiento visual asignando `z-index: 10005 !important` a `#company-form-modal`, de modo que siempre abra en primer plano sobre cualquier otra ventana.
   - Se desbloqueó la edición del campo **NIT / Identificación** (removiendo `readOnly`), permitiendo corregir NITs erróneos.
   - Se actualizaron las claves foráneas en PostgreSQL (`portfolio.contacts`, `portfolio.proposals`, `portfolio.commercial_logs`) con **`ON UPDATE CASCADE`**, garantizando que al cambiar el NIT en el cliente, todos sus registros históricos se actualicen en cascada de forma atómica.
   - Se implementó el controlador transaccional `PUT /api/customers/{nit}` en `customers.py`.

4. **Corrección de Sintaxis Frontend y Aprobación del 100%:**
   - Se sanearon los 36 archivos JavaScript en `app/static/js/`, verificados con `node -c` (36/36 OK).

---

## 2. Estado de Producción
- **Proceso PM2:** `coralis-ps` (ID 17) activo y recargado con el dump guardado.
- **Git Repo Local:** Árbol de trabajo 100% limpio en la rama `main` (commit `798d0c6`).
- **Cache Busters:** `index.html` actualizado con `?v=1.7.11` para `customers.js`, `requests.js`, `commercial-pre-quotes.js`, `commercial-offers.js` y `commercial-generator.js`.

---

## 3. Próximos Pasos para Mañana
1. **Verificación con el Director:** El usuario ingresará a `http://100.79.61.18:8020`, abrirá la solicitud `PROP-2026-023` y corregirá el NIT a su valor legal definitivo.
2. **Revisión del PDF Actualizado:** Validar la visualización del PDF oficial emitido con el nuevo NIT y los datos de contacto afinados.
3. **Flujo de Despacho:** Probar el despacho por correo corporativo y seguimiento en la bitácora comercial.
