// ─── Calculadora operativa por grupos de trabajo y nivel salarial genérico ───

const ROI_INT = { HOURS_MONTH: 188, DAYS_MONTH: 21.67, DAYS_WEEK: 5, PAYROLL_FACTOR: 1.52 };

const ROI_ROLES = [
    'Operativo / Auxiliar',
    'Comercial / Atención al Cliente',
    'Administrativo / Contable',
    'Técnico / Campo',
    'Profesional / Especialista',
    'Coordinador / Jefe de Área',
    'Gerencia / Dirección',
];

const ROI_BRACKETS = [
    ['smlv_1_2', 'Menos de $3M / mes (1–2 SMLV)', 2100000],
    ['smlv_2_4', '$3M a $6M / mes (2–4 SMLV)', 4200000],
    ['smlv_4_7', '$6M a $10M / mes (4–7 SMLV)', 7800000],
    ['smlv_7_plus', 'Más de $10M / mes (+7 SMLV)', 12500000],
];

const ROI_DAILY_OPTS = [
    [0.25, '15 min/día'], [0.5, '30 min/día'], [1, '1 hora/día'],
    [2, '2 horas/día'], [3, '3 horas/día'], [4, '4+ horas/día'],
];

const ROI_FREQ_OPTS = [
    ['low', 'Casi nunca (0–1 vez/mes)', 0.03],
    ['occasional', 'Ocasional (2–4 veces/mes)', 0.10],
    ['frequent', 'Frecuente (1–2 veces/sem)', 0.20],
    ['daily', 'Constante (casi a diario)', 0.32],
];

const ROI_IMPACT_OPTS = [
    ['minor', 'Ajuste interno rápido', 0.55],
    ['moderate', 'Retrasa entregas o involucra varias áreas', 1.00],
    ['severe', 'Desperdicio, devoluciones o pérdida del cliente', 1.55],
];

let _diagSegments = [];
let _diagCopq = {};

function _defaultSegments() {
    return [{ role: 'Operativo / Auxiliar', people: 2, salary_bracket: 'smlv_1_2', contract_type: 'nomina', daily_hours: 1 }];
}

function _defaultCopq() {
    return { incident_frequency: 'occasional', incident_impact: 'moderate' };
}

function _liveMaturityPct() {
    if (typeof _diagCurrentSector === 'undefined' || !_diagCurrentSector?.questions?.length) return 40;
    let pts = 0, max = 0, answered = 0;
    _diagCurrentSector.questions.forEach(q => {
        const w = Number(q.weight || 1);
        const ck = document.querySelector(`input[name="dq_${q.id}"]:checked`);
        if (ck) { pts += parseInt(ck.value, 10) * w; answered++; }
        max += 2 * w;
    });
    return answered ? Math.round((pts / max) * 100) : 40;
}

function computeDiagRoiLive() {
    let peopleSum = 0, hrsWeek = 0, hrsMonth = 0, reworkCost = 0, capacity = 0;
    for (const s of _diagSegments) {
        const p = Math.max(0, parseInt(s.people, 10) || 0);
        const br = ROI_BRACKETS.find(b => b[0] === s.salary_bracket) || ROI_BRACKETS[0];
        const sal = br[2];
        const dh = Math.max(0, parseFloat(s.daily_hours) || 0);
        const factor = s.contract_type === 'contratista' ? 1.0 : ROI_INT.PAYROLL_FACTOR;
        capacity += p * sal * factor;
        const hourly = (sal * factor) / ROI_INT.HOURS_MONTH;
        const hw = p * dh * ROI_INT.DAYS_WEEK;
        const hm = p * dh * ROI_INT.DAYS_MONTH;
        peopleSum += p;
        hrsWeek += hw;
        hrsMonth += hm;
        reworkCost += hm * hourly;
    }
    const freq = (ROI_FREQ_OPTS.find(x => x[0] === _diagCopq.incident_frequency) || ROI_FREQ_OPTS[1])[2];
    const imp = (ROI_IMPACT_OPTS.find(x => x[0] === _diagCopq.incident_impact) || ROI_IMPACT_OPTS[1])[2];
    const gap = 0.60 + (0.40 * (100 - _liveMaturityPct()) / 100);
    const baseCap = capacity > 0 ? capacity : Math.max(reworkCost * 3, 3000000);
    const leakCost = Math.round(baseCap * freq * imp * gap);
    const totalChaos = Math.round(reworkCost + leakCost);
    return {
        peopleSum, hrsWeek: Math.round(hrsWeek * 10) / 10, hrsMonth: Math.round(hrsMonth * 10) / 10,
        reworkCost: Math.round(reworkCost), leakCost, totalChaos, savings: Math.round(totalChaos * 0.65),
    };
}

function getDiagRoiHelpInfo(key) {
    const map = {
        segments: {
            title: 'Grupos de trabajo',
            how: 'Agregue un grupo por cada rol o nivel salarial distinto dentro del equipo operativo.',
            example: '2 auxiliares en Menos de $3M (1 hora/día) + 1 coordinador en $3M a $6M (30 min/día).',
        },
        col_role: {
            title: 'Rol / Especialidad',
            how: 'Seleccione la función principal que cumplen las personas de este grupo en la operación.',
            example: 'Operativo / Auxiliar para bodega o producción; Comercial para ventas y cotizaciones.',
        },
        col_people: {
            title: 'Pers. (Cantidad)',
            how: 'Indique cuántas personas trabajan bajo ese mismo rol y condición en la empresa.',
            example: 'Si tiene 3 vendedores en ese rango, escriba 3.',
        },
        col_salary: {
            title: 'Rango salarial mensual',
            how: 'Elija el rango mensual aproximado que recibe cada persona de ese grupo.',
            example: 'Menos de $3M / mes (1–2 SMLV) para cargos auxiliares o de apoyo.',
        },
        col_contract: {
            title: 'Vinculación',
            how: 'Elija "Nómina" si tiene contrato laboral con prestaciones, o "Independiente" si trabaja por servicios, honorarios o es socio.',
            example: 'Empleado con contrato laboral → Nómina · Contratista o socio → Independiente.',
        },
        col_daily: {
            title: 'Repetitivo/día c/u',
            how: 'Tiempo aproximado al día que CADA persona gasta pasando chats, buscando datos, llenando hojas o corrigiendo registros manuales (sin contar la atención directa al cliente).',
            example: 'Si cada persona pierde 1 hora al día pasando pedidos de WhatsApp a Excel, elija "1 hora/día".',
        },
        incident_frequency: {
            title: 'Frecuencia de fallas o retrasos',
            how: 'Piense en un mes normal de trabajo y escoja qué tan seguido ocurren reprocesos, cotizaciones tardías o pedidos embolatados.',
            example: 'Si pasa un par de veces cada quincena, elija "Ocasional (2–4 veces/mes)".',
        },
        incident_impact: {
            title: 'Alcance cuando ocurre una falla',
            how: 'Seleccione la consecuencia más habitual cuando ocurre alguno de esos errores o demoras.',
            example: 'Si involucra a dos áreas o retrasa entregas al cliente, elija "Retrasa entregas o involucra varias áreas".',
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
        <span>Equipo evaluado: <strong>${r.peopleSum} pers.</strong></span>
        <span>Tiempo repetitivo: <strong>${r.hrsWeek} h/sem</strong> (${r.hrsMonth} h/mes)</span>
        <span style="color:#f87171;">Impacto oculto est.: <strong>${fmt(r.totalChaos)}/mes</strong></span>
        <span style="color:#34d399;">Ahorro potencial est.: <strong>${fmt(r.savings)}/mes</strong></span>`;
}

function renderDiagRoiCalculator() {
    const root = document.getElementById('diag-roi-container');
    if (!root) return;
    const inp = 'padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.78rem; width:100%;';
    const cols = '1.35fr 0.65fr 1.35fr 0.95fr 1.05fr 28px';
    const hdr = (txt, key, title) => `<span style="display:inline-flex; align-items:center; gap:3px;"><span>${txt}</span>${diagHelpBtnHtml('roi', key, title)}</span>`;
    const segRows = _diagSegments.map((s, idx) => `
        <div style="display:grid; grid-template-columns:${cols}; gap:6px; align-items:center; margin-bottom:6px;">
            <select onchange="updateDiagSeg(${idx},'role',this.value)" style="${inp}">
                ${ROI_ROLES.map(r => `<option value="${diagEsc(r)}" ${s.role === r ? 'selected' : ''}>${diagEsc(r)}</option>`).join('')}
            </select>
            <input type="number" min="1" step="1" value="${s.people}" oninput="updateDiagSeg(${idx},'people',this.value)" title="Nº de personas" style="${inp}">
            <select onchange="updateDiagSeg(${idx},'salary_bracket',this.value)" style="${inp}">
                ${ROI_BRACKETS.map(([k, l]) => `<option value="${k}" ${s.salary_bracket === k ? 'selected' : ''}>${l}</option>`).join('')}
            </select>
            <select onchange="updateDiagSeg(${idx},'contract_type',this.value)" style="${inp}">
                <option value="nomina" ${s.contract_type === 'nomina' ? 'selected' : ''}>Nómina</option>
                <option value="contratista" ${s.contract_type === 'contratista' ? 'selected' : ''}>Independiente</option>
            </select>
            <select onchange="updateDiagSeg(${idx},'daily_hours',this.value)" style="${inp}">
                ${ROI_DAILY_OPTS.map(([v, l]) => `<option value="${v}" ${Number(s.daily_hours) === v ? 'selected' : ''}>${l}</option>`).join('')}
            </select>
            <button type="button" onclick="removeDiagSeg(${idx})" ${_diagSegments.length <= 1 ? 'disabled' : ''} title="Quitar grupo" style="background:none; border:1px solid rgba(239,68,68,0.3); color:#f87171; border-radius:5px; height:28px; cursor:pointer; opacity:${_diagSegments.length <= 1 ? '0.35' : '1'};">×</button>
        </div>`).join('');

    root.innerHTML = `
        <div style="padding:10px 12px; border-radius:8px; border:1px solid var(--border-color); background:rgba(15,23,42,0.42);">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span style="display:inline-flex; align-items:center; gap:6px; font-size:0.8rem; font-weight:700; color:#38bdf8;">
                    Equipo por Rol, Rango Salarial y Carga Repetitiva ${diagHelpBtnHtml('roi', 'segments', 'Grupos de trabajo')}
                </span>
                <button type="button" class="btn-secondary btn-compact" onclick="addDiagSeg()" style="font-size:0.74rem; padding:3px 9px;">+ Agregar otro grupo</button>
            </div>
            <div style="display:grid; grid-template-columns:${cols}; gap:6px; font-size:0.68rem; color:var(--text-muted); margin-bottom:4px; padding:0 2px; align-items:center;">
                ${hdr('Rol / Especialidad', 'col_role', 'Rol o especialidad')}
                ${hdr('Pers.', 'col_people', 'Cantidad de personas')}
                ${hdr('Rango salarial', 'col_salary', 'Rango salarial mensual')}
                ${hdr('Vinculación', 'col_contract', 'Tipo de vinculación')}
                ${hdr('Repetitivo/día c/u', 'col_daily', 'Tiempo repetitivo diario')}
                <span></span>
            </div>
            ${segRows}
            <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(240px, 1fr)); gap:10px; margin-top:10px; padding-top:10px; border-top:1px dashed rgba(148,163,184,0.2);">
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>¿Con qué frecuencia ocurren fallas o retrasos evitables?</span>${diagHelpBtnHtml('roi', 'incident_frequency', 'Frecuencia de fallas')}</label>
                    <select onchange="updateDiagCopq('incident_frequency',this.value)" style="${inp}">${ROI_FREQ_OPTS.map(([k, l]) => `<option value="${k}" ${_diagCopq.incident_frequency === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
                <div><label style="display:flex; align-items:center; justify-content:space-between; font-size:0.75rem; font-weight:700; margin-bottom:3px;"><span>Cuando ocurre una falla, ¿qué tanto afecta?</span>${diagHelpBtnHtml('roi', 'incident_impact', 'Alcance del impacto')}</label>
                    <select onchange="updateDiagCopq('incident_impact',this.value)" style="${inp}">${ROI_IMPACT_OPTS.map(([k, l]) => `<option value="${k}" ${_diagCopq.incident_impact === k ? 'selected' : ''}>${l}</option>`).join('')}</select></div>
            </div>
            <div id="diag-roi-summary" style="display:flex; flex-wrap:wrap; gap:8px 16px; margin-top:10px; padding:7px 10px; border-radius:6px; background:rgba(56,189,248,0.08); border:1px solid rgba(56,189,248,0.22); font-size:0.74rem; color:var(--text-primary);"></div>
        </div>`;
    _renderRoiSummary();
}

function updateDiagSeg(idx, key, val) {
    if (!_diagSegments[idx]) return;
    _diagSegments[idx][key] = (key === 'people' || key === 'daily_hours') ? (parseFloat(val) || 0) : val;
    _renderRoiSummary();
}

function addDiagSeg() {
    _diagSegments.push({ role: 'Comercial / Atención al Cliente', people: 1, salary_bracket: 'smlv_2_4', contract_type: 'nomina', daily_hours: 1 });
    renderDiagRoiCalculator();
}

function removeDiagSeg(idx) {
    if (_diagSegments.length > 1) { _diagSegments.splice(idx, 1); renderDiagRoiCalculator(); }
}

function updateDiagCopq(key, val) {
    _diagCopq[key] = val;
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
    const valid = _diagSegments.filter(s => (parseInt(s.people, 10) || 0) > 0);
    if (!valid.length) { alert('Indique al menos un grupo de trabajo con 1 o más personas.'); return null; }
    return {
        work_segments: valid.map(s => ({
            role: s.role,
            people: parseInt(s.people, 10) || 1,
            salary_bracket: s.salary_bracket || 'smlv_1_2',
            contract_type: s.contract_type || 'nomina',
            daily_hours: parseFloat(s.daily_hours) || 0,
        })),
        copq: {
            incident_frequency: _diagCopq.incident_frequency || 'occasional',
            incident_impact: _diagCopq.incident_impact || 'moderate',
        },
    };
}
