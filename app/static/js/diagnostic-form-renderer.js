// ─── Diagnóstico guiado por rubro: renderizado de campos, preguntas y ayudas ───

let _diagCatalog = null;
let _diagCurrentSector = null;

function diagEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

const DIAG_INPUT_STYLE = 'width:100%; padding:7px 10px; border-radius:6px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.82rem;';

function diagHelpHtml(f, sectorId) {
    const example = (f.example_by_sector && sectorId && f.example_by_sector[sectorId]) || f.example || '';
    const line = (title, text) => text
        ? `<div><span style="color:#38bdf8; font-weight:700;">${title}:</span> ${diagEsc(text)}</div>` : '';
    return line('Qué necesitamos saber', f.what) + line('Cómo responder', f.how) + line('Ejemplo', example);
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
        input = `<div id="${f.dom_id}" style="display:flex; flex-wrap:wrap; gap:6px 16px;">${(f.options || []).map(o => `<label style="font-size:0.78rem; display:flex; gap:5px; align-items:center;"><input type="checkbox" name="${f.dom_id}-chk" value="${diagEsc(o)}"> ${diagEsc(o)}</label>`).join('')}</div>`;
    }
    const wide = f.type === 'checks' ? 'grid-column:1 / -1;' : '';
    return `<div style="${wide}">
        <label style="display:block; font-size:0.8rem; font-weight:700; margin-bottom:4px;">${diagEsc(f.label)}${req}</label>
        ${input}
        <div id="diag-help-${f.key}" style="font-size:0.7rem; color:var(--text-muted); margin-top:4px; line-height:1.45;">${diagHelpHtml(f, '')}</div>
    </div>`;
}

function renderDiagnosticFields() {
    const container = document.getElementById('diag-fields-container');
    if (!container || !_diagCatalog) return;
    container.innerHTML = (_diagCatalog.fields || []).map(diagFieldHtml).join('');
    container.dataset.ready = '1';
    renderDiagnosticQuestionsPlaceholder();
}

function refreshDiagHelp(sectorId) {
    (_diagCatalog?.fields || []).forEach(f => {
        const el = document.getElementById(`diag-help-${f.key}`);
        if (el) el.innerHTML = diagHelpHtml(f, sectorId);
    });
}

function renderDiagnosticQuestionsPlaceholder() {
    const qc = document.getElementById('diag-questions-container');
    if (qc) {
        qc.innerHTML = '<div style="padding:12px; border:1px dashed var(--border-color); border-radius:8px; font-size:0.8rem; color:var(--text-muted);">Seleccione el rubro de la empresa para ver las preguntas que le corresponden.</div>';
    }
}

function renderDiagnosticQuestions() {
    const s = _diagCurrentSector;
    const qc = document.getElementById('diag-questions-container');
    if (!s || !qc) return;
    qc.innerHTML = `<div style="font-size:0.86rem; font-weight:700; color:#38bdf8; margin-bottom:8px;">Preguntas para: ${diagEsc(s.label)} (${s.questions.length})</div>` +
        s.questions.map((q, i) => `
        <div style="padding:10px 12px; border:1px solid var(--border-color); border-radius:8px; margin-bottom:8px; background:rgba(15,23,42,0.4);">
            <div style="font-size:0.84rem; font-weight:700;">${i + 1}. ${diagEsc(q.text)}</div>
            <div style="font-size:0.72rem; color:var(--text-muted); margin:4px 0 7px; line-height:1.45;">
                <span style="color:#38bdf8; font-weight:700;">Qué necesitamos saber:</span> ${diagEsc(q.what)}
                <span style="color:#38bdf8; font-weight:700;"> · Cómo responder:</span> ${diagEsc(q.how)}
            </div>
            <div style="display:flex; flex-direction:column; gap:5px;">
                ${q.options.map(o => `<label style="font-size:0.8rem; display:flex; gap:7px; align-items:flex-start; cursor:pointer;"><input type="radio" name="dq_${q.id}" value="${o.value}" style="margin-top:3px;"> <span>${diagEsc(o.label)}</span></label>`).join('')}
            </div>
        </div>`).join('');
}

async function onDiagSectorChange(sectorId) {
    _diagCurrentSector = null;
    if (!sectorId) {
        renderDiagnosticQuestionsPlaceholder();
        _diagNodes = [];
        renderDiagnosticFlowBuilder();
        refreshDiagHelp('');
        return;
    }
    try {
        const res = await fetch(`${CMR_API}/diagnostics/catalog/${encodeURIComponent(sectorId)}`);
        if (!res.ok) throw new Error('No se pudo cargar el rubro');
        _diagCurrentSector = await res.json();
        renderDiagnosticQuestions();
        _diagNodes = (_diagCurrentSector.nodes || []).map(n => ({ ...n }));
        renderDiagnosticFlowBuilder();
        refreshDiagHelp(sectorId);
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
    renderDiagnosticFlowBuilder();
}

function resetDiagnosticForm() {
    _diagCurrentSector = null;
    _diagNodes = [];
    const container = document.getElementById('diag-fields-container');
    if (container) delete container.dataset.ready;
    renderDiagnosticFields();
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
