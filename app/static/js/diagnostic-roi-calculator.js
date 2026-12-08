// ─── Calculadora científica de Costo del Caos (Segmentos salariales + COPQ) ───

const ROI_CFG = {
    HOURS_MONTH: 188,
    DAYS_MONTH: 21.67,
    DAYS_WEEK: 5,
    PAYROLL_FACTOR: 1.52,
    ERROR_SHARE: 0.35,
};

const ROI_DAILY_OPTS = [
    [0.25, '15 min/día'], [0.5, '30 min/día'], [1, '1 hora/día'],
    [2, '2 horas/día'], [3, '3 horas/día'], [4, '4+ horas/día'],
];

const ROI_MARGIN_OPTS = [
    [20, 'Bajo (~20%)'], [35, 'Medio (~35%)'], [55, 'Alto (~55%)'], [70, 'Muy alto (~70%)'],
];

const ROI_LOST_OPTS = [
    [0, 'Ninguna (0)'], [1.5, '1 a 2 al mes'], [4, '3 a 5 al mes'], [8, '6 a 10 al mes'], [12, 'Más de 10 al mes'],
];

const ROI_ERR_OPTS = [
    [0, 'Ninguno (0)'], [1.5, '1 a 2 al mes'], [4, '3 a 5 al mes'], [7, '6 o más al mes'],
];

const ROI_TICKET_EXAMPLES = {
    comercio: 'Ferretería / comercio: compra promedio de un cliente, ej. $180.000.',
    servicios_tecnicos: 'Mantenimiento / taller: orden o reparación típica, ej. $350.000.',
    servicios_profesionales: 'Consultoría / agencia: proyecto o fee mensual, ej. $1.800.000.',
    salud: 'Clínica / consultorio: consulta o procedimiento típico, ej. $120.000.',
    restaurantes: 'Restaurante: cuenta promedio por mesa o pedido, ej. $65.000.',
    construccion: 'Obra / remodelación: entrega parcial o contrato típico, ej. $4.500.000.',
};

let _diagSegments = [];
let _diagCopq = {};

function _defaultSegments() {
    return [{ role: 'Auxiliar / Administrativo', people: 2, monthly_salary_cop: 1800000, contract_type: 'nomina', daily_hours: 1 }];
}

function _defaultCopq() {
    return { avg_ticket_cop: '', margin_pct: 35, lost_sales_count: 0, rework_errors_count: 0 };
}

function computeDiagRoiLive() {
    let peopleSum = 0, hrsWeek = 0, hrsMonth = 0, reworkCost = 0;
    for (const s of _diagSegments) {
        const p = Math.max(0, parseInt(s.people, 10) || 0);
        const sal = Math.max(0, parseFloat(s.monthly_salary_cop) || 0);
        const dh = Math.max(0, parseFloat(s.daily_hours) || 0);
        const factor = s.contract_type === 'contratista' ? 1.0 : ROI_CFG.PAYROLL_FACTOR;
        const hourly = (sal * factor) / ROI_CFG.HOURS_MONTH;
        const hw = p * dh * ROI_CFG.DAYS_WEEK;
        const hm = p * dh * ROI_CFG.DAYS_MONTH;
        peopleSum += p;
        hrsWeek += hw;
        hrsMonth += hm;
        reworkCost += hm * hourly;
    }
    const weightedHr = hrsMonth > 0 ? Math.round(reworkCost / hrsMonth) : 0;
    const tkt = Math.max(0, parseFloat(_diagCopq.avg_ticket_cop) || 0);
    const mrg = Math.min(95, Math.max(1, parseFloat(_diagCopq.margin_pct) || 35)) / 100;
    const lostN = Math.max(0, parseFloat(_diagCopq.lost_sales_count) || 0);
    const errN = Math.max(0, parseFloat(_diagCopq.rework_errors_count) || 0);
    const leakCost = Math.round((lostN * tkt * mrg) + (errN * tkt * (1 - mrg) * ROI_CFG.ERROR_SHARE));
    const totalChaos = Math.round(reworkCost + leakCost);
    return {
        peopleSum, hrsWeek: Math.round(hrsWeek * 10) / 10, hrsMonth: Math.round(hrsMonth * 10) / 10,
        weightedHr, reworkCost: Math.round(reworkCost), leakCost, totalChaos, savings: Math.round(totalChaos * 0.65),
    };
}

function getDiagRoiHelpInfo(key, sector) {
    const sid = sector?.id || '';
    const map = {
        segments: {
            title: 'Segmentación de Equipo y Salarios',
            what: 'Agrupa al equipo por cargo o rango salarial para calcular cuánto cuesta realmente cada hora repetitiva.',
            how: 'Añada un grupo por cada nivel salarial relevante. Para Nómina aplicamos factor prestacional Colombia (×1.52) sobre 188 h/mes; para Contratista/OPS factor 1.0.',
            example: '2 auxiliares ($1.8M nómina, 1 h/día) + 1 coordinador ($4.5M nómina, 30 min/día).',
        },
        ticket: {
            title: 'Valor promedio de 1 venta o servicio',
            what: 'Monto típico que cobra a un cliente por cada venta, cita, orden o factura.',
            how: 'Escriba un promedio aproximado en pesos; se multiplica por su margen estimado para no inflar las pérdidas.',
            example: ROI_TICKET_EXAMPLES[sid] || 'Venta o servicio típico promedio, ej. $250.000.',
        },
        margin: {
            title: 'Margen aproximado del negocio',
            what: 'Qué porcentaje libre queda de cada venta después de descontar costo directo de mercancía, insumos o mano de obra directa.',
            how: 'Elija el rango cercano: comercializadoras suelen estar en 20–35%; servicios profesionales o estética en 55–70%.',
            example: 'Si vende en $100.000 algo cuyo costo directo es $65.000, su margen es ~35%.',
        },
        lost_sales: {
            title: 'Ventas u oportunidades perdidas al mes',
            what: 'Clientes que preguntaron pero se perdieron por demora en responder, cotizar tarde o falta de seguimiento.',
            how: 'Estime cuántas veces ocurre esto en un mes normal.',
            example: 'Dejar 3 a 5 cotizaciones sin seguimiento al mes.',
        },
        rework_errors: {
            title: 'Reprocesos o cobros olvidados al mes',
            what: 'Despachos equivocados, citas perdidas, trabajos repetidos, mermas o servicios ejecutados sin facturar.',
            how: 'Elija la frecuencia mensual aproximada en su operación.',
            example: '1 o 2 pedidos con error o facturas tardías al mes.',
        },
    };
    return map[key] || null;
}

function _renderRoiSummary() {
    const el = document.getElementById('diag-roi-summary');
    if (!el) return;
    const r = computeDiagRoiLive();
    const fmt = n => `$${Math.round(n).toLocaleString('es-CO')}`;
    el.innerHTML = `
        <span>Equipo: <strong>${r.peopleSum} pers.</strong></span>
        <span>Hora ponderada: <strong>${fmt(r.weightedHr)}/h</strong></span>
        <span>Tiempo repetitivo: <strong>${r.hrsWeek} h/sem</strong> (${r.hrsMonth} h/mes)</span>
        <span style="color:#f87171;">Costo Caos Est.: <strong>${fmt(r.totalChaos)}/mes</strong> (Retrabajo ${fmt(r.reworkCost)} + Fugas ${fmt(r.leakCost)})</span>
        <span style="color:#34d399;">Ahorro est. (65%): <strong>${fmt(r.savings)}/mes</strong></span>`;
}

function renderDiagRoiCalculator() {
    const root = document.getElementById('diag-roi-container');
    if (!root) return;
    const inp = 'padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.78rem; width:100%;';
    const segRows = _diagSegments.map((s, idx) => `
        <div style="display:grid; grid-template-columns:1.35fr 0.6fr 1fr 0.95fr 0.9fr 28px; gap:6px; align-items:center; margin-bottom:6px;">
            <input type="text" list="diag-role-presets" value="${diagEsc(s.role)}" oninput="updateDiagSeg(${idx},'role',this.value)" placeholder="Rol / Especialidad" style="${inp}">
            <input type="number" min="1" step="1" value="${s.people}" oninput="updateDiagSeg(${idx},'people',this.value)" title="Nº de personas" placeholder="Pers." style="${inp}">
            <input type="number" min="0" step="100000" value="${s.monthly_salary_cop}" oninput="updateDiagSeg(${idx},'monthly_salary_cop',this.value)" title="Salario mensual promedio c/u (COP)" placeholder="Salario COP" style="${inp}">
            <select onchange="updateDiagSeg(${idx},'contract_type',this.value)" style="${inp}">
                <option value="nomina" ${s.contract_type === 'nomina' ? 'selected' : ''}>Nómina (+52%)</option>
                <option value="contratista" ${s.contract_type === 'contratista' ? 'selected' : ''}>Contratista / OPS</option>
            </select>
            <select onchange="updateDiagSeg(${idx},'daily_hours',this.value)" title="Tiempo diario repetitivo por persona" style="${inp}">
                ${ROI_DAILY_OPTS.map(([v, l]) => `<option value="${v}" ${Number(s.daily_hours) === v ? 'selected' : ''}>${l}</option>`).join('')}
            </select>
            <button type="button" onclick="removeDiagSeg(${idx})" ${_diagSegments.length <= 1 ? 'disabled' : ''} title="Quitar grupo" style="background:none; border:1px solid rgba(239,68,68,0.3); color:#f87171; border-radius:5px; height:28px; cursor:pointer; opacity:${_diagSegments.length <= 1 ? '0.35' : '1'};">×</button>
        </div>`).join('');

    const sel = (opts, cur) => opts.map(([v, l]) => `<option value="${v}" ${Number(cur) === v ? 'selected' : ''}>${l}</option>`).join('');
    root.innerHTML = `
        <datalist id="diag-role-presets">
            <option value="Auxiliar / Operativo"><option value="Comercial / Atención al Cliente">
            <option value="Técnico / Campo"><option value="Profesional / Admin"><option value="Coordinador / Gerencia">
        </datalist>
        <div style="padding:10px 12px; border-radius:8px; border:1px solid var(--border-color); background:rgba(15,23,42,0.42);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span style="display:inline-flex; align-items:center; gap:6px; font-size:0.8rem; font-weight:700; color:#38bdf8;">
                    1. Segmentación Salarial y Tiempo Repetitivo ${diagHelpBtnHtml('roi', 'segments', 'Segmentación de equipo')}
                </span>
                <button type="button" class="btn-secondary btn-compact" onclick="addDiagSeg()" style="font-size:0.74rem; padding:3px 9px;">+ Agregar grupo / salario</button>
            </div>
            <div style="display:grid; grid-template-columns:1.35fr 0.6fr 1fr 0.95fr 0.9fr 28px; gap:6px; font-size:0.68rem; color:var(--text-muted); margin-bottom:4px; padding:0 2px;">
                <span>Rol / Especialidad</span><span>Pers.</span><span>Salario mes c/u</span><span>Vinculación</span><span>Repetitivo/día c/u</span><span></span>
            </div>
            ${segRows}
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(190px, 1fr)); gap:10px; margin-top:10px; padding-top:10px; border-top:1px dashed rgba(148,163,184,0.2);">
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>Ticket promedio (COP)</span>${diagHelpBtnHtml('roi', 'ticket', 'Ticket promedio')}</label>
                    <input id="diag-copq-ticket" type="number" min="0" step="10000" value="${diagEsc(_diagCopq.avg_ticket_cop)}" oninput="updateDiagCopq('avg_ticket_cop',this.value)" placeholder="Ej. 250000" style="${inp}"></div>
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>Margen aproximado</span>${diagHelpBtnHtml('roi', 'margin', 'Margen')}</label>
                    <select onchange="updateDiagCopq('margin_pct',this.value)" style="${inp}">${sel(ROI_MARGIN_OPTS, _diagCopq.margin_pct)}</select></div>
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>Ventas perdidas / mes</span>${diagHelpBtnHtml('roi', 'lost_sales', 'Ventas perdidas')}</label>
                    <select onchange="updateDiagCopq('lost_sales_count',this.value)" style="${inp}">${sel(ROI_LOST_OPTS, _diagCopq.lost_sales_count)}</select></div>
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>Reprocesos / errores / mes</span>${diagHelpBtnHtml('roi', 'rework_errors', 'Reprocesos y errores')}</label>
                    <select onchange="updateDiagCopq('rework_errors_count',this.value)" style="${inp}">${sel(ROI_ERR_OPTS, _diagCopq.rework_errors_count)}</select></div>
            </div>
            <div id="diag-roi-summary" style="display:flex; flex-wrap:wrap; gap:8px 16px; margin-top:10px; padding:7px 10px; border-radius:6px; background:rgba(56,189,248,0.08); border:1px solid rgba(56,189,248,0.22); font-size:0.74rem; color:var(--text-primary);"></div>
        </div>`;
    _renderRoiSummary();
}

function updateDiagSeg(idx, key, val) {
    if (!_diagSegments[idx]) return;
    _diagSegments[idx][key] = (key === 'people' || key === 'monthly_salary_cop' || key === 'daily_hours') ? (parseFloat(val) || 0) : val;
    _renderRoiSummary();
}

function addDiagSeg() {
    _diagSegments.push({ role: 'Comercial / Técnico', people: 1, monthly_salary_cop: 2500000, contract_type: 'nomina', daily_hours: 1 });
    renderDiagRoiCalculator();
}

function removeDiagSeg(idx) {
    if (_diagSegments.length > 1) { _diagSegments.splice(idx, 1); renderDiagRoiCalculator(); }
}

function updateDiagCopq(key, val) {
    _diagCopq[key] = key === 'avg_ticket_cop' ? val : (parseFloat(val) || 0);
    _renderRoiSummary();
}

function initDiagRoiCalculator() {
    if (!_diagSegments.length) _diagSegments = _defaultSegments();
    if (!Object.keys(_diagCopq).length) _diagCopq = _defaultCopq();
    renderDiagRoiCalculator();
}

function resetDiagRoiCalculator() {
    _diagSegments = _defaultSegments();
    _diagCopq = _defaultCopq();
    renderDiagRoiCalculator();
}

function collectDiagRoiPayload() {
    const valid = _diagSegments.filter(s => (parseInt(s.people, 10) || 0) > 0 && (parseFloat(s.monthly_salary_cop) || 0) > 0);
    if (!valid.length) { alert('Ingrese al menos un grupo salarial con personas y salario mensual mayor a 0.'); return null; }
    return {
        work_segments: valid.map(s => ({
            role: (s.role || 'Operativo').trim(),
            people: parseInt(s.people, 10) || 1,
            monthly_salary_cop: parseFloat(s.monthly_salary_cop) || 0,
            contract_type: s.contract_type || 'nomina',
            daily_hours: parseFloat(s.daily_hours) || 0,
        })),
        copq: {
            avg_ticket_cop: parseFloat(_diagCopq.avg_ticket_cop) || 0,
            margin_pct: parseFloat(_diagCopq.margin_pct) || 35,
            lost_sales_count: parseFloat(_diagCopq.lost_sales_count) || 0,
            rework_errors_count: parseFloat(_diagCopq.rework_errors_count) || 0,
        },
    };
}
