// ─── Diagnóstico guiado por rubro: formulario compacto con popovers dinámicos (i) ───

let _diagCatalog = null;
let _diagCurrentSector = null;
let _diagActiveHelpKey = null;

function diagEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

const DIAG_INPUT_STYLE = 'width:100%; padding:7px 10px; border-radius:6px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.82rem;';
const DIAG_INFO_SVG = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>';

function diagHelpBtnHtml(kind, key, label) {
    return `<button type="button" class="field-help-btn diag-help-btn" onclick="showDiagHelp(event, '${diagEsc(kind)}', '${diagEsc(key)}')" title="Ver ayuda: ${diagEsc(label)}" aria-label="Ayuda sobre ${diagEsc(label)}">${DIAG_INFO_SVG}</button>`;
}

function getDiagHelpInfo(kind, key) {
    const sectorId = _diagCurrentSector?.id || '';
    if (kind === 'field') {
        const f = (_diagCatalog?.fields || []).find(x => x.key === key);
        if (!f) return null;
        return {
            title: f.label,
            what: f.what,
            how: f.how,
            example: (f.example_by_sector && sectorId && f.example_by_sector[sectorId]) || f.example || '',
            exampleLabel: sectorId && f.example_by_sector?.[sectorId] ? `Ejemplo (${_diagCurrentSector.label})` : 'Ejemplo',
        };
    }
    if (kind === 'question') {
        const q = (_diagCurrentSector?.questions || []).find(x => x.id === key);
        if (!q) return null;
        return { title: `${q.area || 'Pregunta'} — Guía`, what: q.what, how: q.how, example: q.example || '', exampleLabel: 'Ejemplo' };
    }
    if (kind === 'roi' && typeof getDiagRoiHelpInfo === 'function') {
        return getDiagRoiHelpInfo(key, _diagCurrentSector);
    }
    if (kind === 'flow') {
        return {
            title: 'Mapa de flujo de procesos',
            what: 'Define paso a paso cómo opera la empresa hoy y qué módulo ARQUEM resuelve cada cuello de botella.',
            how: 'En cada paso escriba con qué herramienta trabajan hoy (chat, hoja, papel) y marque su estado: Fluido, Fricción (trabajo manual) o Crítico (errores o pérdidas).',
            example: 'Cotización → Hoja de cálculo → Fricción → Generador Ofertas 1-Clic',
            exampleLabel: 'Ejemplo de nodo',
        };
    }
    if (kind === 'notes') {
        return {
            title: 'Observaciones de la llamada',
            what: 'Contexto cualitativo clave que no se captura en los campos numéricos.',
            how: 'Anote con palabras del cliente su dolor urgente, fechas límite o restricciones técnicas.',
            example: 'Pierden pedidos fines de semana porque nadie consolida WhatsApp hasta el lunes.',
            exampleLabel: 'Ejemplo',
        };
    }
    return null;
}

function showDiagHelp(event, kind, key) {
    if (event) { event.preventDefault(); event.stopPropagation(); }
    const popover = document.getElementById('social-help-popover');
    if (!popover) return;
    const composite = `${kind}:${key}`;
    if (popover.style.display !== 'none' && _diagActiveHelpKey === composite) {
        popover.style.display = 'none';
        _diagActiveHelpKey = null;
        return;
    }
    const info = getDiagHelpInfo(kind, key);
    if (!info) return;
    _diagActiveHelpKey = composite;

    const sec = (lbl, txt, cls = '') => txt
        ? `<div class="help-pop-section"><div class="help-pop-label">${diagEsc(lbl)}:</div><div class="${cls}">${diagEsc(txt)}</div></div>` : '';
    popover.innerHTML = `
        <div class="help-pop-header">
            <span class="help-pop-title">${DIAG_INFO_SVG} <span>${diagEsc(info.title)}</span></span>
            <button type="button" class="help-pop-close" onclick="hideFieldHelp(); _diagActiveHelpKey=null;">&times;</button>
        </div>
        ${sec('Qué necesitamos saber', info.what)}
        ${sec('Cómo responder', info.how)}
        ${sec(info.exampleLabel || 'Ejemplo', info.example, 'help-pop-example')}`;

    const rect = (event?.currentTarget || event?.target).getBoundingClientRect();
    let left = Math.min(rect.left - 120, window.innerWidth - 336);
    if (left < 10) left = 10;
    let top = rect.bottom + 8;
    popover.style.display = 'block';
    const popH = popover.offsetHeight || 220;
    if (top + popH > window.innerHeight - 10) top = Math.max(10, rect.top - popH - 8);
    popover.style.left = `${left}px`;
    popover.style.top = `${top}px`;
}

function diagFieldHtml(f) {
    const req = f.required ? ' <span style="color:#f87171;">*</span>' : '';
    const ph = diagEsc(f.placeholder || '');
    let input = '';
    if (f.type === 'text') {
        input = `<input id="${f.dom_id}" type="text" ${f.required ? 'required' : ''} placeholder="${ph}" style="${DIAG_INPUT_STYLE}">`;
    } else if (f.type === 'number') {
        input = `<input id="${f.dom_id}" type="number" min="${f.min ?? 0}" step="${f.step ?? 1}" value="${f.default ?? ''}" placeholder="${ph}" style="${DIAG_INPUT_STYLE}">`;
    } else if (f.type === 'select') {
        input = `<select id="${f.dom_id}" style="${DIAG_INPUT_STYLE}"><option value="">Seleccione…</option>${(f.options || []).map(o => `<option value="${diagEsc(o)}">${diagEsc(o)}</option>`).join('')}</select>`;
    } else if (f.type === 'sector') {
        const opts = (_diagCatalog.sectors || []).map(s => `<option value="${s.id}">${diagEsc(s.label)}</option>`).join('');
        input = `<select id="${f.dom_id}" required onchange="onDiagSectorChange(this.value)" style="${DIAG_INPUT_STYLE}"><option value="">Seleccione el rubro…</option>${opts}</select>`;
    } else if (f.type === 'checks') {
        input = `<div id="${f.dom_id}" style="display:flex; flex-wrap:wrap; gap:6px 14px; padding:4px 0;">${(f.options || []).map(o => `<label style="font-size:0.78rem; display:flex; gap:5px; align-items:center;"><input type="checkbox" name="${f.dom_id}-chk" value="${diagEsc(o)}" onchange="if(typeof syncAutoDiagNodes==='function')syncAutoDiagNodes()"> ${diagEsc(o)}</label>`).join('')}</div>`;
    }
    const wide = f.type === 'checks' ? 'grid-column:1 / -1;' : '';
    return `<div style="${wide}">
        <label style="display:flex; align-items:center; justify-content:space-between; gap:6px; font-size:0.79rem; font-weight:700; margin-bottom:4px;">
            <span>${diagEsc(f.label)}${req}</span>${diagHelpBtnHtml('field', f.key, f.label)}
        </label>${input}</div>`;
}

function renderDiagnosticFields() {
    const container = document.getElementById('diag-fields-container');
    if (!container || !_diagCatalog) return;
    container.innerHTML = (_diagCatalog.fields || []).map(diagFieldHtml).join('');
    container.dataset.ready = '1';
    renderDiagnosticQuestionsPlaceholder();
}

function renderDiagnosticQuestionsPlaceholder() {
    const qc = document.getElementById('diag-questions-container');
    if (qc) {
        qc.innerHTML = '<div style="padding:10px 12px; border:1px dashed var(--border-color); border-radius:8px; font-size:0.8rem; color:var(--text-muted);">Seleccione el rubro de la empresa para cargar únicamente las preguntas de su actividad.</div>';
    }
}

function renderDiagnosticQuestions() {
    const s = _diagCurrentSector;
    const qc = document.getElementById('diag-questions-container');
    if (!s || !qc) return;
    qc.innerHTML = `<div style="font-size:0.84rem; font-weight:700; color:#38bdf8; margin-bottom:8px;">Preguntas para: ${diagEsc(s.label)} (${s.questions.length})</div>` +
        s.questions.map((q, i) => `
        <div style="padding:9px 12px; border:1px solid var(--border-color); border-radius:8px; margin-bottom:8px; background:rgba(15,23,42,0.4);">
            <div style="display:flex; align-items:flex-start; justify-content:space-between; gap:8px; margin-bottom:6px;">
                <span style="font-size:0.83rem; font-weight:700;">${i + 1}. ${diagEsc(q.text)}</span>
                ${diagHelpBtnHtml('question', q.id, `Pregunta ${i + 1}`)}
            </div>
            <div style="display:flex; flex-direction:column; gap:4px;">
                ${q.options.map(o => `<label style="font-size:0.79rem; display:flex; gap:7px; align-items:flex-start; cursor:pointer;"><input type="radio" name="dq_${q.id}" value="${o.value}" onchange="if(typeof _renderRoiSummary==='function')_renderRoiSummary(); if(typeof syncAutoDiagNodes==='function')syncAutoDiagNodes();" style="margin-top:3px;"> <span>${diagEsc(o.label)}</span></label>`).join('')}
            </div>
        </div>`).join('');
}

async function onDiagSectorChange(sectorId) {
    _diagCurrentSector = null;
    if (!sectorId) {
        renderDiagnosticQuestionsPlaceholder();
        _diagNodes = [];
        renderDiagnosticFlowBuilder();
        return;
    }
    try {
        const res = await fetch(`${CMR_API}/diagnostics/catalog/${encodeURIComponent(sectorId)}`);
        if (!res.ok) throw new Error('No se pudo cargar el rubro');
        _diagCurrentSector = await res.json();
        renderDiagnosticQuestions();
        _diagNodes = (_diagCurrentSector.nodes || []).map(n => ({ ...n }));
        if (typeof syncAutoDiagNodes === 'function') syncAutoDiagNodes(); else renderDiagnosticFlowBuilder();
    } catch (err) {
        console.error(err);
        alert('No se pudieron cargar las preguntas del rubro seleccionado.');
    }
}

async function initDiagnosticForm() {
    if (!_diagCatalog) {
        try {
            const res = await fetch(`${CMR_API}/diagnostics/catalog`);
            if (!res.ok) throw new Error('catálogo');
            _diagCatalog = await res.json();
        } catch (err) {
            console.error(err);
            const c = document.getElementById('diag-fields-container');
            if (c) c.innerHTML = '<div style="color:#ef4444; font-size:0.8rem;">No se pudo cargar el catálogo del diagnóstico.</div>';
            return;
        }
    }
    const container = document.getElementById('diag-fields-container');
    if (container && !container.dataset.ready) renderDiagnosticFields();
    if (typeof initDiagRoiCalculator === 'function') initDiagRoiCalculator();
    renderDiagnosticFlowBuilder();
}

function resetDiagnosticForm() {
    _diagCurrentSector = null;
    _diagNodes = [];
    _diagActiveHelpKey = null;
    if (typeof hideFieldHelp === 'function') hideFieldHelp();
    const container = document.getElementById('diag-fields-container');
    if (container) delete container.dataset.ready;
    renderDiagnosticFields();
    if (typeof resetDiagRoiCalculator === 'function') resetDiagRoiCalculator();
    renderDiagnosticFlowBuilder();
    const notes = document.getElementById('diag-notes');
    if (notes) notes.value = '';
}

function collectDiagnosticForm() {
    if (!_diagCatalog) return null;
    const payload = {};
    for (const f of (_diagCatalog.fields || [])) {
        const el = document.getElementById(f.dom_id);
        if (f.type === 'checks') {
            payload[f.key] = Array.from(document.querySelectorAll(`input[name="${f.dom_id}-chk"]:checked`)).map(c => c.value).join(', ');
        } else if (f.type === 'number') {
            payload[f.key] = parseFloat(el?.value || '0') || 0;
        } else {
            payload[f.key] = (el?.value || '').trim();
        }
    }
    if (!payload.company_name) { alert('Escriba el nombre de la empresa.'); return null; }
    if (!payload.sector_id || !_diagCurrentSector) { alert('Seleccione el rubro de la empresa.'); return null; }
    if (typeof collectDiagRoiPayload === 'function') {
        const roi = collectDiagRoiPayload();
        if (!roi) return null;
        Object.assign(payload, roi);
    }
    const answers = {};
    const missing = [];
    _diagCurrentSector.questions.forEach((q, i) => {
        const checked = document.querySelector(`input[name="dq_${q.id}"]:checked`);
        if (checked) answers[q.id] = parseInt(checked.value, 10); else missing.push(i + 1);
    });
    if (missing.length) { alert(`Falta responder las preguntas: ${missing.join(', ')}.`); return null; }
    payload.answers = answers;
    return payload;
}
