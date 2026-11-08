function toggleUnifiedModalFullscreen() {
    const card = document.getElementById('unified-modal-card');
    const modal = document.getElementById('unified-sgsst-modal');
    const btn = document.getElementById('btn-unified-fullscreen');
    if (!card || !modal) return;
    const isFs = card.classList.toggle('modal-fullscreen-active');
    if (isFs) {
        modal.style.padding = '0';
        card.style.maxWidth = '100vw';
        card.style.width = '100vw';
        card.style.height = '100vh';
        card.style.maxHeight = '100vh';
        card.style.borderRadius = '0';
        if (btn) btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 14 10 14 10 20"></polyline><polyline points="20 10 14 10 14 4"></polyline><line x1="14" y1="10" x2="21" y2="3"></line><line x1="3" y1="21" x2="10" y2="14"></line></svg>';
    } else {
        modal.style.padding = '10px';
        card.style.maxWidth = '1380px';
        card.style.width = '95vw';
        card.style.height = '92vh';
        card.style.maxHeight = '92vh';
        card.style.borderRadius = '12px';
        if (btn) btn.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"></polyline><polyline points="9 21 3 21 3 15"></polyline><line x1="21" y1="3" x2="14" y2="10"></line><line x1="3" y1="21" x2="10" y2="14"></line></svg>';
    }
}
window.toggleUnifiedModalFullscreen = toggleUnifiedModalFullscreen;

async function openUnifiedSgsstCommercialModal(req = null, defaultType = 'PRE_OFFER') {
    const existing = document.getElementById('unified-sgsst-modal');
    if (existing) existing.remove();

    _unifiedDocType = defaultType;
    window.currentUnifiedReq = req;

    const nitVal = req ? safeString(req.customer_nit) : '';
    const companyVal = req ? safeString(req.company_name) : '';
    const reqNum = req ? safeString(req.request_number) : '';
    const planName = req ? safeString(req.plan || req.plan_recommended || 'SUITE-PYME-OPS') : 'SUITE-PYME-OPS';

    let defaultImpl = 2800000;
    let defaultMonthly = 490000;

    if (req) {
        if (req.estimated_implementation && Number(req.estimated_implementation) > 0) {
            defaultImpl = Number(req.estimated_implementation);
        }
        if (req.estimated_monthly && Number(req.estimated_monthly) > 0) {
            defaultMonthly = Number(req.estimated_monthly);
        }
        
        const rawPlan = req.plan_recommended || req.plan || (typeof req.details === 'object' ? (req.details.plan || req.details.plan_recommended) : req.details);
        const planStr = safeString(rawPlan).toUpperCase();

        if (planStr.includes('SUITE') || planStr.includes('TRIANGULO') || planStr.includes('PYME')) {
            defaultImpl = 2800000;
            defaultMonthly = 490000;
        } else if (planStr.includes('TIER 2') || planStr.includes('TIER2')) {
            defaultImpl = 7500000;
            defaultMonthly = 0;
        } else if (planStr.includes('TIER 3') || planStr.includes('TIER3') || planStr.includes('RETAINER')) {
            defaultImpl = 0;
            defaultMonthly = 2500000;
        } else if (planStr.includes('TIER 1') || planStr.includes('TIER1') || planStr.includes('QUICKWIN')) {
            defaultImpl = 2200000;
            defaultMonthly = 0;
        }
    }

    const defaultNotesOffer = `* Propuesta de Servicios Profesionales CORALIS-PS${req ? ` para ${companyVal} (Solicitud ${reqNum})` : ''}.\n\nAlcance 5 Macroprocesos:\n1. Direccion Estrategica (Dashboards BI y KPIs)\n2. Comercial y Marketing (Portal web, catastro, PQRS, WhatsApp n8n)\n3. Administrativo y Abastecimiento (Almacen, compras, cuadrillas)\n4. Financiero y Contable (Facturacion electronica e integracion Alegra)\n5. Operativo Misional (PWA Movil de campo offline-first con foto-evidencia)\n\nForma de Pago & Canales Bancarios Habilitados:\n- Setup Inicial: 50% de anticipo a la suscripcion y 50% contra entrega formal a satisfaccion (sin diferidos).\n- Mensualidad: Cobro anticipado los primeros 5 dias de cada mes mediante Cuenta de Cobro.\n- Canales: Transferencia directa a cuenta Bancolombia y recepcion interoperable mediante Llave Bre-B.\n- Regimen Fiscal: Persona Natural No Responsable de IVA (0% IVA). Legalizable via Documento Soporte Electronico (DSE) en Alegra.\n\nCondiciones Generales, Modelo SaaS & Blindaje Legal:\n- Propiedad Intelectual: Software y codigo fuente son propiedad exclusiva del Ing. Fabian Andres Alarcon Chavez. Derecho de uso SaaS no exclusivo. Datos 100% de la entidad.\n- Ingesta en Modelos LLM / IA & Exencion por Terceros: Como parte indispensable del desarrollo agil y flujos n8n, la informacion suministrada sera ingestada en al menos un modelo LLM. La aceptacion de la oferta constituye aprobacion expresa de este tratamiento (requisito indispensable). El consultor aplicara debida diligencia tecnica sin garantizar seguridad absoluta ni asumir responsabilidad por politicas de las marcas creadoras de dichos modelos.\n- Alcance 5 Macroprocesos: Servicio circunscrito a los 5 macroprocesos aprobados (incluye bolsa 4h/mes soporte menor). Cambios o modulos adicionales se cotizan via Otro Si.\n- Exclusiones TIC: No incluye soporte a hardware, PCs, redes LAN/WiFi, impresoras ni software de terceros.\n- Dominio Web & Costos Terceros: Incluye adquisicion de dominio institucional durante el contrato (36 meses); culminado este, el costo anual es asumido por el cliente si decide conservarlo. No incluye herramientas de diseno, biometrico ni licencias ajenas.\n- Almacenamiento & Respaldos: Incluye hasta 15 GB SSD en VPS (hasta 300 suscriptores, 5 usuarios web, 3 moviles). Sobrecupos extraordinarios seran trasladados a precio de costo sin sobrecosto para el consultor.\n- Pasarelas de Pago: No incluye comisiones bancarias ni tarifas de plataformas de pago.\n- Formatos & Plantillas: Modelos referenciales que deben ser avalados juridicamente por el cliente.\n- Suspension por Mora: Suspension tecnica tras 8 dias calendario de mora. Exportacion de copias de seguridad exige paz y salvo.\n- Habeas Data (L. 1581/2012): Cliente = Responsable del Tratamiento; Contratista = Encargado del Tratamiento tecnico.\n- Pruebas Setup: 15 dias habiles de pruebas con Aceptacion Tacita al vencimiento (liquidacion de saldo 50%).\n- SLA & Redes Rurales: Respuesta < 24h habiles. Exencion por fallas de operadores moviles rurales, energia o cortes de APIs de terceros (Alegra, Meta, VPS).\n- Datos Migrados: Cliente responde por la fidelidad y depuracion de saldos historicos.\n- Permanencia & Multa: 36 meses. Rescision unilateral causa reliquidacion de Setup a tarifa plena ($5.700.000) y multa del 50% de mensualidades restantes (Art. 1592 C.C.).`;

    const html = `
    <div class="modal-overlay active" id="unified-sgsst-modal" style="padding:10px; align-items:center; justify-content:center; z-index:9999;" onclick="if(event.target===this)closeUnifiedSgsstModal()">
        <div class="modal-card" id="unified-modal-card" style="max-width:1380px; width:95vw; height:92vh; max-height:92vh; display:flex; flex-direction:column; padding:0; overflow:hidden; border-radius:12px; transition:all 0.25s ease;" onclick="event.stopPropagation()">
            <div class="modal-header" style="padding:12px 20px; background:var(--card-bg); border-bottom:1px solid var(--border-color); display:flex; justify-content:space-between; align-items:center; flex-shrink:0;">
                <h3 id="unified-modal-title" style="display:flex; align-items:center; gap:10px; margin:0; font-size:1.05rem;">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
                    <span>Generador Comercial & Propuestas SOW (CORALIS-PS)</span>
                </h3>
                <div style="display:flex; align-items:center; gap:8px;">
                    <button type="button" class="action-icon-btn" id="btn-unified-fullscreen" onclick="toggleUnifiedModalFullscreen()" title="Alternar modo pantalla completa" aria-label="Pantalla completa" style="padding:6px; border-radius:6px;">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 3 21 3 21 9"></polyline><polyline points="9 21 3 21 3 15"></polyline><line x1="21" y1="3" x2="14" y2="10"></line><line x1="3" y1="21" x2="10" y2="14"></line></svg>
                    </button>
                    <button class="modal-close" onclick="closeUnifiedSgsstModal()" aria-label="Cerrar" title="Cerrar">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18"></line></svg>
                    </button>
                </div>
            </div>
            
            <!-- BODY EN 2 COLUMNAS AMPLIAS (PANTALLA COMPLETA / ALTA VISIBILIDAD) -->
            <div style="flex:1 1 auto; overflow-y:auto; padding:20px 24px; display:grid; grid-template-columns:1.15fr 0.85fr; gap:24px; min-height:0;">
                
                <!-- COLUMNA IZQUIERDA: CONFIGURACIÓN DE PARÁMETROS -->
                <div style="display:flex; flex-direction:column; gap:14px;">
                    
                    <!-- CABECERA OFICIAL UNIFICADA -->
                    <div style="display:flex; align-items:center; justify-content:space-between; background:linear-gradient(135deg, rgba(6,182,212,0.1), rgba(16,185,129,0.1)); padding:10px 16px; border-radius:8px; border:1px solid rgba(6,182,212,0.25);">
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span style="background:var(--accent-primary); color:white; font-size:0.75rem; font-weight:700; padding:3px 8px; border-radius:4px; text-transform:uppercase; letter-spacing:0.5px;">Propuesta Formal</span>
                            <span style="font-size:0.88rem; font-weight:600; color:var(--text-primary);">Configuración de Oferta Comercial (SOW)</span>
                        </div>
                        <span style="font-size:0.75rem; color:var(--text-muted); display:inline-flex; align-items:center; gap:4px;">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg> Emisión oficial directa en PDF
                        </span>
                    </div>

                    <!-- CLIENTE / NIT -->
                    <div class="form-group" style="margin:0;">
                        <label style="font-weight:600; font-size:0.85rem;">NIT o Identificación del Cliente *</label>
                        <input type="text" id="of-nit" placeholder="Ej: 900.876.543-1" value="${nitVal}" style="width:100%; font-size:0.9rem;" oninput="autoLookupUnifiedCustomer(this.value)">
                        <div id="of-customer-info" style="margin-top:6px; font-size:0.85rem; font-weight:600; color:var(--accent-primary);">
                            ${companyVal ? `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg> Empresa: <strong>${companyVal}</strong></span>` : 'Buscando cliente en CRM...'}
                        </div>
                    </div>

                    <!-- BLOQUES A INCLUIR EN LA COTIZACIÓN -->
                    <div style="background:var(--bg-secondary); border:1px solid var(--border-color); border-radius:8px; padding:12px 14px;">
                        <div style="font-size:0.82rem; font-weight:700; color:var(--text-primary); margin-bottom:8px; display:flex; align-items:center; gap:6px;">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"></path><rect x="8" y="2" width="8" height="4" rx="1" ry="1"></rect></svg>
                            <span>Bloques de Servicio a Incluir:</span>
                        </div>
                        <div style="display:flex; gap:16px; flex-wrap:wrap; font-size:0.82rem; color:var(--text-secondary);">
                            <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
                                <input type="checkbox" id="chk-item-impl" checked onchange="toggleUnifiedItemSelection()">
                                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"></path></svg>
                                Bloque 1: Desarrollos a la Medida (Setup)
                            </label>
                            <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
                                <input type="checkbox" id="chk-item-monthly" checked onchange="toggleUnifiedItemSelection()">
                                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg>
                                Bloques 2 & 3: Soporte Continuo & Cloud
                            </label>
                            <label style="display:flex; align-items:center; gap:6px; cursor:pointer;">
                                <input type="checkbox" id="chk-item-visit" onchange="toggleUnifiedItemSelection()">
                                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"></path><circle cx="12" cy="10" r="3"></circle></svg>
                                Diagnóstico Presencial en Campo
                            </label>
                        </div>
                    </div>

                    <!-- PAQUETE Y MODALIDAD -->
                    <div id="un-plan-payment-row" style="display:grid; grid-template-columns:1.2fr 0.8fr; gap:12px;">
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Plan o Paquete de Servicio *</label>
                            <select id="of-pkg-code" onchange="autofillPriceFromPlan()" style="width:100%; font-size:0.88rem;">
                                <option value="">Cargando planes...</option>
                            </select>
                        </div>
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Modalidad de Pago</label>
                            <select id="of-payment-mode" onchange="calcOfferAnnual()" style="width:100%; font-size:0.88rem;">
                                <option value="MENSUAL">Mensual (Convenio 36M / Estándar)</option>
                                <option value="SEMESTRAL">Semestral (10% desc. mensualidades)</option>
                                <option value="ANUAL">Anual (15% desc. pago anticipado)</option>
                            </select>
                        </div>
                    </div>

                    <!-- PRECIOS -->
                    <div id="un-pricing-row" style="display:grid; grid-template-columns:1fr 1fr; gap:12px;">
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Valor Setup / Implantación (COP) *</label>
                            <input type="text" id="of-impl-price" value="$ ${defaultImpl.toLocaleString('es-CO')}" inputmode="numeric" oninput="handleCurrencyInputEvent(event); calcOfferAnnual();" style="font-size:0.9rem; font-weight:600;">
                        </div>
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Canon Mensual Soporte & Cloud (COP) *</label>
                            <input type="text" id="of-monthly-price" value="$ ${defaultMonthly.toLocaleString('es-CO')}" inputmode="numeric" oninput="handleCurrencyInputEvent(event); calcOfferAnnual();" style="font-size:0.9rem; font-weight:600;">
                        </div>
                    </div>

                    <!-- DESCUENTO -->
                    <div id="un-discount-row" style="display:grid; grid-template-columns:0.8fr 1.2fr; gap:12px;">
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Descuento Especial (%)</label>
                            <input type="number" id="of-discount-pct" value="0" min="0" max="100" oninput="calcOfferAnnual()" style="font-size:0.9rem;">
                        </div>
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Razón del descuento</label>
                            <input type="text" id="of-discount-reason" placeholder="Convenio Comunitario 36M / Tarifa Preferencial" style="font-size:0.88rem;">
                        </div>
                    </div>

                    <!-- ZONA DE VISITA (SI APLICA) -->
                    <div id="un-visit-zone-row" style="display:grid; grid-template-columns:1.2fr 0.8fr; gap:12px;">
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Zona de Diagnóstico Presencial</label>
                            <select id="pq-zone-select" onchange="updatePqVisitPrice()" style="width:100%; font-size:0.88rem;">
                                <option value="">Cargando zonas...</option>
                            </select>
                        </div>
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Costo Visita (COP)</label>
                            <input type="text" id="pq-visit-price" value="$ 0" inputmode="numeric" oninput="handleCurrencyInputEvent(event); calcOfferAnnual();" style="font-size:0.9rem;">
                        </div>
                    </div>

                    <!-- PARÁMETROS OFERTA FORMAL -->
                    <div id="un-formal-params-row" style="display:none; grid-template-columns:1fr 1fr; gap:12px;">
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Vigencia Comercial (días)</label>
                            <input type="number" id="of-validity" value="30" min="1" style="font-size:0.9rem;">
                        </div>
                        <div class="form-group" style="margin:0;">
                            <label style="font-weight:600; font-size:0.85rem;">Anticipo Setup (%)</label>
                            <input type="number" id="of-advance-pct" value="50" min="0" max="100" style="font-size:0.9rem;">
                        </div>
                    </div>
                </div>

                <!-- COLUMNA DERECHA: RESUMEN ECONÓMICO, CONDICIONES & ACCIONES -->
                <div style="display:flex; flex-direction:column; gap:16px;">
                    
                    <!-- TARJETA DESTACADA DE RESUMEN ECONÓMICO -->
                    <div id="un-annual-box" style="background:linear-gradient(135deg, rgba(16,185,129,0.08), rgba(6,95,70,0.12)); border:1.5px solid rgba(16,185,129,0.4); border-radius:10px; padding:16px 18px; display:flex; flex-direction:column; gap:10px;">
                        <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid rgba(16,185,129,0.25); padding-bottom:8px;">
                            <span id="un-total-box-label" style="display:inline-flex; align-items:center; gap:8px; font-weight:700; font-size:0.92rem; color:var(--text-primary);">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><line x1="12" y1="1" x2="12" y2="23"></line><path d="M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                                Inversión Inicial (Setup + 1er Mes):
                            </span>
                            <span id="of-annual-total" style="color:#059669; font-weight:800; font-size:1.25rem;">$0 COP</span>
                        </div>
                        <div style="font-size:0.8rem; color:var(--text-secondary); line-height:1.4;">
                            <div>• <strong>Régimen:</strong> Persona Natural No Responsable de IVA (Tarifa 0% IVA).</div>
                            <div>• <strong>Legalización:</strong> Documento Soporte Electrónico (DSE) en Alegra.</div>
                            <div>• <strong>Garantía:</strong> Soporte técnico y acompañamiento continuo incluido.</div>
                        </div>
                    </div>

                    <!-- OBSERVACIONES & NOTA LEGAL ESPECÍFICA (AMPLIO Y CONFORTABLE) -->
                    <div class="form-group" style="margin:0; flex:1 1 auto; display:flex; flex-direction:column;">
                        <label id="un-notes-label" style="font-weight:600; font-size:0.85rem; margin-bottom:6px;">Términos, Cláusula de Permanencia y Observaciones Legales</label>
                        <textarea id="of-notes" rows="9" placeholder="Observaciones contractuales..." style="width:100%; flex:1 1 auto; min-height:160px; resize:vertical; font-size:0.84rem; line-height:1.45; font-family:var(--font-sans); padding:10px 12px; border-radius:8px;">${defaultNotesOffer}</textarea>
                    </div>

                    <div id="un-generating-status" style="display:none; text-align:center; padding:10px; color:var(--accent-primary); font-weight:600;">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spin" style="vertical-align:text-bottom; margin-right:8px;"><line x1="12" y1="2" x2="12" y2="6"></line><line x1="12" y1="18" x2="12" y2="22"></line><line x1="4.93" y1="4.93" x2="7.76" y2="7.76"></line><line x1="16.24" y1="16.24" x2="19.07" y2="19.07"></line><line x1="2" y1="12" x2="6" y2="12"></line><line x1="18" y1="12" x2="22" y2="12"></line><line x1="4.93" y1="19.07" x2="7.76" y2="16.24"></line><line x1="16.24" y1="7.76" x2="19.07" y2="4.93"></line></svg>
                        Procesando documento oficial...
                    </div>

                    <!-- BARRA DE ACCIONES INFERIOR -->
                    <div style="display:flex; justify-content:flex-end; gap:12px; padding-top:8px; border-top:1px solid var(--border-color);">
                        <button type="button" class="btn-secondary" onclick="closeUnifiedSgsstModal()" style="padding:9px 16px; font-weight:600;">Cancelar</button>
                        <button type="button" class="btn-secondary" onclick="previewUnifiedSgsstPdf()" style="border:1.5px solid var(--accent-primary); color:var(--accent-primary); font-weight:700; display:inline-flex; align-items:center; gap:6px; padding:9px 18px;" title="Ver vista previa del documento PDF">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                            Vista Previa PDF
                        </button>
                        <button type="button" class="btn-primary" id="un-submit-btn" onclick="submitUnifiedSgsstCommercialForm()" title="Generar propuesta oficial" style="display:inline-flex; align-items:center; gap:6px; padding:9px 20px; font-weight:700;">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>
                            Generar Oferta
                        </button>
                    </div>
                </div>
            </div>
        </div>
    </div>`;

    document.body.insertAdjacentHTML('beforeend', html);

    // Auto lookup customer in CRM
    if (nitVal) {
        autoLookupUnifiedCustomer(nitVal, companyVal);
    }

    // 1. Load packages for select
    await loadPackagesForSelect('of-pkg-code');

    // 2. Load visit pricing zones
    const select = document.getElementById('pq-zone-select');
    try {
        const zones = await apiRequest(`${CMR_API}/visit-pricing`);
        _pqZonesCache = zones || [];
        select.innerHTML = '';
        if (_pqZonesCache.length > 0) {
            _pqZonesCache.filter(z => z.is_active !== 0).forEach((z) => {
                const opt = document.createElement('option');
                opt.value = z.zone_name;
                opt.dataset.price = z.price;
                opt.innerText = `${z.zone_name} - ${fmtCOP(z.price)}`;
                select.appendChild(opt);
            });
            select.selectedIndex = 0;
            updatePqVisitPrice();
        } else {
            select.innerHTML = '<option value="">No hay zonas configuradas</option>';
        }
    } catch (e) {
        console.error("Error loading zones:", e);
        select.innerHTML = '<option value="">Error cargando zonas</option>';
    }

    // 3. Perform smart autofill from request once dropdowns are populated
    if (req) {
        await autoFillOfferFromRequest(req);
    }

    // 4. Initial switch to default modality & calculate annual total
    switchUnifiedDocType(defaultType);
    calcOfferAnnual();
}

function openPreQuoteGeneratorModal(req = null) {
    openUnifiedSgsstCommercialModal(req, 'PRE_OFFER');
}

function openOfferGeneratorModal(req = null) {
    openUnifiedSgsstCommercialModal(req, 'FORMAL_OFFER');
}

function closeUnifiedSgsstModal() {
    const m = document.getElementById('unified-sgsst-modal');
    if (m) m.remove();
}

function closeOfferModal() {
    closeUnifiedSgsstModal();
}

function closePreQuoteModal() {
    closeUnifiedSgsstModal();
}

function switchUnifiedDocType(type) {
    _unifiedDocType = 'FORMAL_OFFER';
    const tabPreOffer = document.getElementById('un-tab-pre-offer');
    const tabFormalOffer = document.getElementById('un-tab-formal-offer');
    const infoEl = document.getElementById('un-modality-info');
    const planPaymentRow = document.getElementById('un-plan-payment-row');
    const pricingRow = document.getElementById('un-pricing-row');
    const annualBox = document.getElementById('un-annual-box');
    const discountRow = document.getElementById('un-discount-row');
    const formalParamsRow = document.getElementById('un-formal-params-row');
    const submitBtn = document.getElementById('un-submit-btn');
    const notesTxt = document.getElementById('of-notes');

    const req = window.currentUnifiedReq;
    const reqNum = req ? safeString(req.request_number) : '';
    const planName = req ? safeString(req.plan || req.plan_recommended || 'SUITE-PYME-OPS') : 'SUITE-PYME-OPS';

    // Reset tab active styles
    [tabPreOffer, tabFormalOffer].forEach(b => {
        if (b) { b.style.background = 'transparent'; b.style.color = 'var(--text-muted)'; }
    });

    if (type === 'PRE_OFFER') {
        if (tabPreOffer) { tabPreOffer.style.background = 'var(--accent-primary)'; tabPreOffer.style.color = 'white'; }
        infoEl.innerHTML = '<span style="display:flex; align-items:flex-start; gap:8px;"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0; margin-top:2px;"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg><span><strong>Pre-Oferta Comercial:</strong> Seleccione los bloques a incluir (Bloque 1: Desarrollos a la Medida, Bloques 2 & 3: Soporte Continuo & Cloud, Diagnóstico en Campo) según la necesidad del cliente.</span></span>';
        planPaymentRow.style.display = 'grid';
        pricingRow.style.display = 'grid';
        annualBox.style.display = 'flex';
        discountRow.style.display = 'grid';
        if (formalParamsRow) formalParamsRow.style.display = 'none';
        if (document.getElementById('chk-item-impl')) document.getElementById('chk-item-impl').checked = true;
        if (document.getElementById('chk-item-monthly')) document.getElementById('chk-item-monthly').checked = true;
        if (document.getElementById('chk-item-visit')) document.getElementById('chk-item-visit').checked = false;
        toggleUnifiedItemSelection();
        submitBtn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin-right:5px;"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline></svg>Generar Pre-Oferta';
        if (notesTxt && (!notesTxt.value || notesTxt.value.includes('* Pre-Oferta Preliminar') || notesTxt.value.includes('Pre-Oferta Preliminar'))) {
            const reqText = reqNum ? ` (Solicitud ${reqNum})` : '';
            notesTxt.value = `* Pre-Oferta Comercial de Servicios Profesionales CORALIS-PS${reqText}. Valores estimados según el paquete ${planName}.

Condiciones Comerciales:
- Régimen Tributario: Persona Natural No Responsable de IVA (Art. 437 Par. 3 y Art. 616-2 E.T. - Tarifa 0% IVA). Legalizado por el cliente vía Documento Soporte Electrónico (DSE) en Alegra.
- Forma de pago Setup: 50% anticipo al acta de inicio y 50% contra entrega a satisfacción en producción.
- Cobro recurrente: Cuenta de Cobro emitida los primeros 5 días de cada mes calendario vencido.
- Soporte & SLA: Tiempo de respuesta técnica garantizado < 24 horas hábiles.`;
        }
    } else if (type === 'FORMAL_OFFER') {
        if (tabFormalOffer) { tabFormalOffer.style.background = 'var(--accent-primary)'; tabFormalOffer.style.color = 'white'; }
        infoEl.innerHTML = '<span style="display:flex; align-items:flex-start; gap:8px;"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="flex-shrink:0; margin-top:2px;"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg><span><strong>Oferta Comercial Formal:</strong> Estructura completa de propuesta oficial generada directamente en CORALIS-PS con descarga inmediata en PDF.</span></span>';
        planPaymentRow.style.display = 'grid';
        pricingRow.style.display = 'grid';
        annualBox.style.display = 'flex';
        discountRow.style.display = 'grid';
        formalParamsRow.style.display = 'grid';
        submitBtn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="margin-right:5px;"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>Generar Oferta Formal (CORALIS-PS)';
        if (notesTxt && notesTxt.value.includes('Pre-Oferta Preliminar')) {
            notesTxt.value = req ? `Generado automáticamente desde solicitud ${reqNum}.` : '';
        }
    }
    calcOfferAnnual();
}

async function autofillPriceFromPlan() {
    const pkgSelect = document.getElementById('of-pkg-code');
    const pkgCode = pkgSelect ? pkgSelect.value : '';
    if (!pkgCode) return;
    try {
        const res = await apiRequest(`${CMR_API}/pricing/quote?package_code=${encodeURIComponent(pkgCode)}&employees=5&risk_level=1`);
        if (res && (res.found || res.implementation_price !== undefined)) {
            if (document.getElementById('of-impl-price')) document.getElementById('of-impl-price').value = '$ ' + parseCurrency(res.implementation_price || 0).toLocaleString('es-CO');
            if (document.getElementById('of-monthly-price')) document.getElementById('of-monthly-price').value = '$ ' + parseCurrency(res.monthly_price || 0).toLocaleString('es-CO');
            calcOfferAnnual();
        }
    } catch(e) {
        console.warn("Autofill price suggestion fallback:", e);
    }
}

async function generateOffer() {
    const nitInput = document.getElementById('of-nit');
    const nit = nitInput ? nitInput.value.trim() : '';
    const pkgSelect = document.getElementById('of-pkg-code');
    const pkgCode = pkgSelect ? pkgSelect.value : '';
    const payModeSelect = document.getElementById('of-payment-mode');
    const payMode = payModeSelect ? payModeSelect.value : 'MENSUAL';
    const estImplInput = document.getElementById('of-impl-price');
    const estImpl = estImplInput ? parseCurrency(estImplInput.value) : 0;
    const estMonthlyInput = document.getElementById('of-monthly-price');
    const estMonthly = estMonthlyInput ? parseCurrency(estMonthlyInput.value) : 0;
    const discInput = document.getElementById('of-discount-pct');
    const discPct = discInput ? parseFloat(discInput.value) || 0 : 0;
    const discReason = document.getElementById('of-discount-reason')?.value || '';
    const validity = parseInt(document.getElementById('of-validity')?.value || 15);
    const advancePct = parseFloat(document.getElementById('of-advance-pct')?.value || 50);
    const notes = document.getElementById('of-notes')?.value || '';

    if (!nit) return showToast('NIT del cliente requerido.', 'error');
    if (!pkgCode) return showToast('Seleccione un paquete comercial.', 'error');

    const payload = {
        customer_nit: nit,
        package_code: pkgCode,
        payment_mode: payMode,
        implementation_price: estImpl,
        monthly_price: estMonthly,
        discount_pct: discPct,
        discount_reason: discReason,
        validity_days: validity,
        advance_payment_pct: advancePct,
        notes: notes,
        salesperson: localStorage.getItem('full_name') || localStorage.getItem('username') || 'Asesor Comercial ALACOR'
    };

    const statusEl = document.getElementById('un-generating-status');
    if (statusEl) statusEl.style.display = 'block';

    try {
        const res = await apiRequest(`${CMR_API}/offers`, 'POST', payload);
        showToast(res.message || 'Oferta Formal emitida y sincronizada con éxito.', 'success');
        closeUnifiedSgsstModal();
        if (typeof loadOffers === 'function') loadOffers();
        if (res.offer_id && typeof downloadOfferPDF === 'function') {
            downloadOfferPDF(res.offer_id, res.offer_number);
        }
    } catch (e) {
        showToast(e.message, 'error');
    } finally {
        if (statusEl) statusEl.style.display = 'none';
    }
}

async function submitUnifiedSgsstCommercialForm() {
    if (_unifiedDocType === 'FORMAL_OFFER') {
        await generateOffer();
    } else {
        await generatePreQuote();
    }
}

let _unifiedCustomerDebounceTimer = null;
function autoLookupUnifiedCustomer(nit, knownCompanyName = '') {
    clearTimeout(_unifiedCustomerDebounceTimer);
    const infoEl = document.getElementById('of-customer-info');
    if (!infoEl) return;

    if (!nit || nit.trim().length < 3) {
        infoEl.innerHTML = '<span style="color:var(--text-muted);">Ingrese NIT del cliente</span>';
        return;
    }

    _unifiedCustomerDebounceTimer = setTimeout(async () => {
        try {
            const res = await fetch(`${API_BASE}/customers/${encodeURIComponent(nit.trim())}`, { headers: getAuthHeaders() });
            if (res.ok) {
                const customer = await res.json();
                infoEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg> Empresa: <strong>${customer.name || customer.company_name}</strong></span>`;
            } else {
                if (knownCompanyName) {
                    infoEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Empresa Solicitante Web: <strong>${knownCompanyName}</strong> (Prospecto)</span>`;
                } else {
                    infoEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Prospecto Nuevo NIT: <strong>${nit.trim()}</strong></span>`;
                }
            }
        } catch (e) {
            infoEl.innerHTML = knownCompanyName ? `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Empresa: <strong>${knownCompanyName}</strong></span>` : `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> NIT: <strong>${nit.trim()}</strong></span>`;
        }
    }, 300);
}
let _pqCustomerDebounceTimer = null;
function autoLookupPqCustomer(nit, knownCompanyName = '') {
    clearTimeout(_pqCustomerDebounceTimer);
    const targetEl = document.getElementById('pq-customer-name');
    if (!targetEl) return;

    if (!nit || nit.trim().length < 3) {
        targetEl.innerHTML = '<span style="color:var(--text-muted);">Ingrese NIT del cliente</span>';
        return;
    }

    _pqCustomerDebounceTimer = setTimeout(async () => {
        try {
            const res = await fetch(`${API_BASE}/customers/${encodeURIComponent(nit.trim())}`, { headers: getAuthHeaders() });
            if (res.ok) {
                const customer = await res.json();
                targetEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><polyline points="20 6 9 17 4 12"></polyline></svg> Empresa: <strong>${customer.name}</strong></span>`;
            } else {
                if (knownCompanyName) {
                    targetEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Empresa Solicitante Web: <strong>${knownCompanyName}</strong> (Prospecto)</span>`;
                } else {
                    targetEl.innerHTML = `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Prospecto Nuevo NIT: <strong>${nit.trim()}</strong></span>`;
                }
            }
        } catch (e) {
            targetEl.innerHTML = knownCompanyName ? `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> Empresa: <strong>${knownCompanyName}</strong></span>` : `<span style="display:inline-flex; align-items:center; gap:4px;"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg> NIT: <strong>${nit.trim()}</strong></span>`;
        }
    }, 300);
}

function closePreQuoteModal() {
    const m = document.getElementById('pre-quote-generator-modal');
    if (m) m.remove();
}

function updatePqVisitPrice() {
    const select = document.getElementById('pq-zone-select');
    const priceInput = document.getElementById('pq-visit-price');
    if (!select || !priceInput) return;
    
    const selectedOpt = select.options[select.selectedIndex];
    const dataPrice = selectedOpt?.dataset?.price;
    const val = select.value;
    
    let priceVal = 0;
    if (dataPrice !== undefined && dataPrice !== '') {
        priceVal = parseFloat(dataPrice) || 0;
    } else {
        const zone = (_pqZonesCache || []).find(z => z.zone_name === val);
        if (zone) priceVal = zone.price || 0;
    }
    
    priceInput.value = priceVal ? '$ ' + parseCurrency(priceVal).toLocaleString('es-CO') : '$ 0';
    calcOfferAnnual();
}

async function validatePqCustomer() {
    const nit = document.getElementById('pq-customer-nit').value.trim();
    if (!nit) return showToast('Ingrese NIT primero.', 'error');
    try {
        const res = await fetch(`${API_BASE}/customers/${nit}`, { headers: getAuthHeaders() });
        if (!res.ok) throw new Error('Cliente no encontrado');
        const customer = await res.json();
        document.getElementById('pq-customer-name').innerText = customer.name;
        showToast('Cliente validado', 'success');
    } catch (e) {
        document.getElementById('pq-customer-name').innerHTML = '<span style="display:inline-flex; align-items:center; gap:4px; color:var(--danger);"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><line x1="15" y1="9" x2="9" y2="15"></line><line x1="9" y1="9" x2="15" y2="15"></line></svg> Cliente no existe en CRM</span>';
        showToast(e.message, 'error');
    }
}

async function generatePreQuote() {
    const nitInput = document.getElementById('of-nit');
    const nit = nitInput ? nitInput.value.trim() : '';
    const zoneSelect = document.getElementById('pq-zone-select');
    const zoneName = zoneSelect ? zoneSelect.value : '';
    const visitPriceInput = document.getElementById('pq-visit-price');
    const visitPrice = visitPriceInput ? parseCurrency(visitPriceInput.value) : 0;
    const estImplInput = document.getElementById('of-impl-price');
    const estImpl = estImplInput ? parseCurrency(estImplInput.value) : 0;
    const estMonthlyInput = document.getElementById('of-monthly-price');
    const estMonthly = estMonthlyInput ? parseCurrency(estMonthlyInput.value) : 0;
    const notesInput = document.getElementById('of-notes');
    const notes = notesInput ? notesInput.value.trim() : '';
    const pkgSelect = document.getElementById('of-pkg-code');
    const pkgCode = pkgSelect ? pkgSelect.value : '';
    const payModeSelect = document.getElementById('of-payment-mode');
    const payMode = payModeSelect ? payModeSelect.value : 'MENSUAL';
    const discInput = document.getElementById('of-discount-pct');
    const discPct = discInput ? parseFloat(discInput.value) || 0 : 0;

    const isTechVisit = (_unifiedDocType === 'TECHNICAL_VISIT' || _unifiedDocType === 'VISITA_TECNICA');
    const incImpl = isTechVisit ? false : (document.getElementById('chk-item-impl')?.checked ?? true);
    const incMonthly = isTechVisit ? false : (document.getElementById('chk-item-monthly')?.checked ?? true);
    const incVisit = isTechVisit ? true : (document.getElementById('chk-item-visit')?.checked ?? false);

    if (!nit) return showToast('NIT del cliente requerido.', 'error');
    if (incVisit && !zoneName) return showToast('Debe seleccionar una zona de visita.', 'error');

    const activeVisitPrice = isTechVisit ? (visitPrice || 120000) : (incVisit ? visitPrice : 0);

    const payload = {
        doc_type: _unifiedDocType,
        customer_nit: nit,
        package_code: pkgCode,
        payment_frequency: payMode,
        discount_pct: discPct,
        zone_name: zoneName,
        visit_price: activeVisitPrice,
        estimated_implementation: incImpl ? estImpl : 0,
        estimated_monthly: incMonthly ? estMonthly : 0,
        include_implementation: incImpl,
        include_monthly: incMonthly,
        include_visit: incVisit,
        special_notes: notes,
        salesperson: localStorage.getItem('full_name') || localStorage.getItem('username') || 'Asesor Comercial ALACOR'
    };

    try {
        const res = await fetch(`${CMR_API}/pre-quotes`, {
            method: 'POST', headers: getAuthHeaders(), body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error generando pre-oferta');
        showToast(data.message, 'success');
        closePreQuoteModal();
        loadPreQuotes();
        
        // Auto download
        downloadPreQuotePdf(data.pre_quote_id);
    } catch (e) {
        showToast(e.message, 'error');
    }
}

function downloadPreQuotePdf(id) {
    const url = `${CMR_API}/pre-quotes/${id}/pdf`;
    const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
    
    fetch(url, { headers: { 'Authorization': `Bearer ${token}` } })
        .then(res => {
            if (!res.ok) throw new Error('PDF no disponible');
            return res.blob();
        })
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = url;
            a.download = `Pre_Cotizacion_${id}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
        })
        .catch(e => showToast(e.message, 'error'));
}


function setPreQuotesPage(page) {
    if (!_preQuotesPagination) _preQuotesPagination = createPaginationState({ pageSize: 30 });
    _preQuotesPagination.currentPage = page;
    renderPreQuotesFromCache();
}
window.setPreQuotesPage = setPreQuotesPage;

function setPreQuotesPageSize(size) {
    if (!_preQuotesPagination) _preQuotesPagination = createPaginationState({ pageSize: 30 });
    _preQuotesPagination.pageSize = size;
    _preQuotesPagination.currentPage = 1;
    renderPreQuotesFromCache();
}
window.setPreQuotesPageSize = setPreQuotesPageSize;

function renderPreQuotesFromCache() {
    const tbody = document.getElementById('pre-quotes-tbody');
    if (!tbody) return;

    if (!_preQuotesPagination) {
        _preQuotesPagination = createPaginationState({ pageSize: 30 });
    }

    const filtered = _rawPreQuotesCache || [];
    if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="11" style="text-align:center;padding:40px;color:var(--text-muted);">No hay pre-ofertas emitidas aún.</td></tr>';
        renderPaginationBar('pre-quotes-pagination-bar', _preQuotesPagination, 'setPreQuotesPage', 'setPreQuotesPageSize');
        return;
    }

    const pagedItems = getPagedSlice(filtered, _preQuotesPagination);

    tbody.innerHTML = pagedItems.map(pq => {
        const impl = pq.estimated_implementation || 0;
        const monthly = pq.estimated_monthly || 0;
        const visit = pq.visit_price || 0;
        const totalAnual = (monthly * 12) + impl + visit;
        const fecha = pq.created_at ? pq.created_at.split('T')[0] : '—';
        const docLabel = pq.doc_type === 'VISITA_TECNICA' || pq.doc_type === 'TECHNICAL_VISIT' ? 'Visita Técnica' : 'Pre-Oferta';
        return `<tr>
            <td style="padding:10px 14px;font-weight:600;color:var(--accent-primary);">${pq.pre_quote_number || '—'}</td>
            <td style="padding:10px 14px;">${pq.customer_nit || '—'}</td>
            <td style="padding:10px 14px;"><span style="font-weight:500;">${docLabel}</span></td>
            <td style="padding:10px 14px;">${pq.zone_name || '—'}</td>
            <td style="padding:10px 14px;">${impl > 0 ? '$' + parseInt(impl).toLocaleString('es-CO') : '—'}</td>
            <td style="padding:10px 14px;">${monthly > 0 ? '$' + parseInt(monthly).toLocaleString('es-CO') : '—'}</td>
            <td style="padding:10px 14px;font-weight:600;">${totalAnual > 0 ? '$' + parseInt(totalAnual).toLocaleString('es-CO') : '—'}</td>
            <td style="padding:10px 14px;">${cmrBadge(pq.status || 'EMITIDA')}</td>
            <td style="padding:10px 14px;">${fecha}</td>
            <td style="padding:10px 14px;">${pq.salesperson || '—'}</td>
            <td style="padding:10px 14px;text-align:center;">
                <button class="action-icon-btn" onclick="downloadPreQuotePdf(${pq.id})" title="Descargar PDF" aria-label="Descargar PDF">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                </button>
            </td>
        </tr>`;
    }).join('');

    renderPaginationBar('pre-quotes-pagination-bar', _preQuotesPagination, 'setPreQuotesPage', 'setPreQuotesPageSize');
}

async function loadPreQuotes(filter) {
    const tbody = document.getElementById('pre-quotes-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="11" style="text-align:center;padding:30px;color:var(--text-muted);"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="spin" style="vertical-align:text-bottom; margin-right:6px;"><line x1="12" y1="2" x2="12" y2="6"></line><line x1="12" y1="18" x2="12" y2="22"></line><line x1="4.93" y1="4.93" x2="7.76" y2="7.76"></line><line x1="16.24" y1="16.24" x2="19.07" y2="19.07"></line><line x1="2" y1="12" x2="6" y2="12"></line><line x1="18" y1="12" x2="22" y2="12"></line><line x1="4.93" y1="19.07" x2="7.76" y2="16.24"></line><line x1="16.24" y1="7.76" x2="19.07" y2="4.93"></line></svg>Cargando pre-ofertas...</td></tr>';
    try {
        const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
        if (!res.ok) {
            if (res.status === 404) {
                tbody.innerHTML = '<tr><td colspan="11" style="text-align:center;padding:30px;color:var(--text-muted);">Sin pre-ofertas registradas en este módulo.</td></tr>';
                return;
            }
            throw new Error(`Error HTTP ${res.status}`);
        }
        const list = await res.json();
        _rawPreQuotesCache = list || [];
        if (_preQuotesPagination) _preQuotesPagination.currentPage = 1;
        renderPreQuotesFromCache();
    } catch(e) {
        tbody.innerHTML = `<tr><td colspan="11" style="text-align:center;padding:30px;color:var(--text-muted);">Sin pre-ofertas disponibles (${e.message}).</td></tr>`;
    }
}

// Global Window Exports
window.openOfferGeneratorModal = openOfferGeneratorModal;
window.openPreQuoteGeneratorModal = openPreQuoteGeneratorModal;
window.openUnifiedSgsstCommercialModal = openUnifiedSgsstCommercialModal;
window.closeUnifiedSgsstModal = closeUnifiedSgsstModal;
window.closeOfferModal = closeOfferModal;
window.closePreQuoteModal = closePreQuoteModal;
window.switchUnifiedDocType = switchUnifiedDocType;
window.autofillPriceFromPlan = autofillPriceFromPlan;
window.generateOffer = generateOffer;
window.submitUnifiedSgsstCommercialForm = submitUnifiedSgsstCommercialForm;
window.autoLookupUnifiedCustomer = autoLookupUnifiedCustomer;
window.autoLookupPqCustomer = autoLookupPqCustomer;
window.updatePqVisitPrice = updatePqVisitPrice;
window.validatePqCustomer = validatePqCustomer;
window.generatePreQuote = generatePreQuote;
window.downloadPreQuotePdf = downloadPreQuotePdf;
window.setPreQuotesPage = setPreQuotesPage;
window.setPreQuotesPageSize = setPreQuotesPageSize;
window.renderPreQuotesFromCache = renderPreQuotesFromCache;
window.loadPreQuotes = loadPreQuotes;
window.toggleUnifiedModalFullscreen = toggleUnifiedModalFullscreen;
