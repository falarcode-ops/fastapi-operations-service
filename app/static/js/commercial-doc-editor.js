// ─── Editor Unificado de Documentos Contractuales (Oferta, Contrato, Acta, NDA) ───

const DOC_TAB_LABELS = {
    OFFER: 'Oferta Formal',
    CONTRACT: 'Contrato',
    KICKOFF: 'Acta de Inicio',
    NDA: 'Acuerdo Confidencialidad (NDA)',
};

const DOC_META_LABELS = {
    doc_date: 'Fecha emisión', validity_days: 'Validez (días)', platform_name: 'Plataforma',
    setup_price: 'Valor Setup (COP)', monthly_price: 'Canon Mensual (COP)',
    commercial_setup: 'Tarifa Plena Setup', commercial_monthly: 'Tarifa Plena Mes',
    contract_date: 'Fecha contrato', city: 'Ciudad / Domicilio', address: 'Dirección',
    contact_name: 'Representante Legal', term_months: 'Permanencia (meses)',
    act_date: 'Fecha del Acta', advance_amount: 'Anticipo 50%', balance_amount: 'Saldo 50% UAT',
    nda_date: 'Fecha del NDA', post_term_years: 'Reserva post-término (años)',
};

let _docEdState = { proposalId: null, proposalNumber: '', tab: 'CONTRACT', docs: {} };

function _docEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function _ensureDocModal() {
    let m = document.getElementById('deal-doc-editor-modal');
    if (m) return m;
    m = document.createElement('div');
    m.id = 'deal-doc-editor-modal';
    m.className = 'modal-overlay';
    m.style.zIndex = '10080';
    m.innerHTML = `
        <div class="modal-card" style="max-width:960px; width:95vw; max-height:92vh; display:flex; flex-direction:column;">
            <div class="modal-header">
                <div class="modal-title-wrap">
                    <span class="modal-badge" style="background:rgba(56,189,248,0.15); color:#38bdf8; border:1px solid rgba(56,189,248,0.3);">Editor Documental</span>
                    <h2 id="doc-ed-title" style="font-size:1.05rem; margin:0;">Documentos del Convenio</h2>
                </div>
                <button type="button" class="modal-close" onclick="closeDealDocEditor()">&times;</button>
            </div>
            <div id="doc-ed-tabs" style="display:flex; gap:6px; padding:10px 18px; border-bottom:1px solid var(--border-color); flex-wrap:wrap; background:rgba(15,23,42,0.5);"></div>
            <div id="doc-ed-body" class="modal-body" style="padding:16px 18px; overflow-y:auto; flex:1; display:block;"></div>
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:12px 18px; border-top:1px solid var(--border-color); background:rgba(15,23,42,0.65); flex-wrap:wrap;">
                <button type="button" class="btn-secondary btn-compact" onclick="resetActiveDealDoc()" style="color:#f59e0b;">Restaurar plantilla oficial</button>
                <div style="display:flex; gap:8px; flex-wrap:wrap;">
                    <button type="button" class="btn-secondary" onclick="openDealInMailComposer(_docEdState.proposalId)" style="border-color:rgba(16,185,129,0.5); color:#34d399;">✉ Enviar por Correo</button>
                    <button type="button" class="btn-secondary" onclick="saveActiveDealDoc(false)">Guardar cambios</button>
                    <button type="button" class="btn-primary" onclick="saveActiveDealDoc(true)">Guardar y Descargar PDF</button>
                </div>
            </div>
        </div>`;
    document.body.appendChild(m);
    return m;
}

async function openDealDocEditor(proposalId, initialTab = 'CONTRACT') {
    const modal = _ensureDocModal();
    _docEdState = { proposalId, proposalNumber: '', tab: initialTab, docs: {} };
    modal.classList.add('active');
    modal.style.display = 'flex';
    document.getElementById('doc-ed-body').innerHTML = '<div style="padding:30px; text-align:center; color:var(--text-muted);">Cargando documentos...</div>';
    try {
        const res = await fetch(`${CMR_API}/deals/${proposalId}/documents`);
        if (!res.ok) throw new Error('No se pudieron cargar los documentos del convenio');
        const data = await res.json();
        _docEdState.proposalNumber = data.proposal_number || `PROP-${proposalId}`;
        _docEdState.docs = data.documents || {};
        document.getElementById('doc-ed-title').textContent = `Convenio ${_docEdState.proposalNumber} — Edición y PDF`;
        renderDealDocEditor();
    } catch (err) {
        document.getElementById('doc-ed-body').innerHTML = `<div style="color:#ef4444; padding:20px;">${_docEsc(err.message)}</div>`;
    }
}
window.openDealDocEditor = openDealDocEditor;

function closeDealDocEditor() {
    const m = document.getElementById('deal-doc-editor-modal');
    if (m) { m.classList.remove('active'); m.style.display = 'none'; }
}
window.closeDealDocEditor = closeDealDocEditor;

function switchDealDocTab(tab) {
    _collectCurrentDocIntoState();
    _docEdState.tab = tab;
    renderDealDocEditor();
}
window.switchDealDocTab = switchDealDocTab;

function renderDealDocEditor() {
    const tabsEl = document.getElementById('doc-ed-tabs');
    const bodyEl = document.getElementById('doc-ed-body');
    const tab = _docEdState.tab;
    const doc = _docEdState.docs[tab] || {};

    tabsEl.innerHTML = Object.entries(DOC_TAB_LABELS).map(([k, lbl]) => {
        const active = k === tab;
        const badge = _docEdState.docs[k]?._customized ? ' ●' : '';
        return `<button type="button" onclick="switchDealDocTab('${k}')" class="${active ? 'btn-primary' : 'btn-secondary'} btn-compact" style="font-size:0.78rem;">${lbl}${badge}</button>`;
    }).join('');

    const inp = 'width:100%; padding:6px 9px; border-radius:6px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.8rem;';
    const meta = doc.header_meta || {};
    const metaHtml = Object.keys(meta).length ? `
        <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(175px, 1fr)); gap:8px 10px; margin-bottom:12px; padding:10px; border-radius:8px; border:1px solid var(--border-color); background:rgba(15,23,42,0.4);">
            ${Object.entries(meta).map(([k, v]) => `
                <div><label style="display:block; font-size:0.71rem; color:var(--text-muted); margin-bottom:2px;">${_docEsc(DOC_META_LABELS[k] || k)}</label>
                <input data-meta-key="${_docEsc(k)}" type="${typeof v === 'number' ? 'number' : 'text'}" value="${_docEsc(v)}" style="${inp}"></div>`).join('')}
        </div>` : '';

    const mainKey = tab === 'OFFER' ? 'scope_text' : 'intro_text';
    const mainLbl = tab === 'OFFER' ? 'Alcance del Servicio' : 'Encabezado / Considerandos';
    const mainHtml = `
        <div style="margin-bottom:12px;">
            <label style="display:block; font-size:0.76rem; font-weight:700; color:#38bdf8; margin-bottom:4px;">${mainLbl}</label>
            <textarea id="doc-ed-main-text" rows="3" style="${inp} line-height:1.4;">${_docEsc(doc[mainKey] || '')}</textarea>
        </div>`;

    let extraHtml = '';
    if (tab === 'KICKOFF') {
        const chk = doc.checklist || [];
        const phs = doc.phases || [];
        extraHtml = `
            <div style="margin-bottom:12px;">
                <div style="font-size:0.76rem; font-weight:700; color:#38bdf8; margin-bottom:6px;">Checklist de Insumos Iniciales</div>
                ${chk.map((c, i) => `
                    <div style="display:grid; grid-template-columns:1.2fr 1.5fr 0.7fr; gap:6px; margin-bottom:5px;">
                        <input data-chk-item="${i}" value="${_docEsc(c.item)}" style="${inp}">
                        <input data-chk-desc="${i}" value="${_docEsc(c.desc)}" style="${inp}">
                        <select data-chk-status="${i}" style="${inp}">
                            <option value="[  ] Entregado" ${c.status !== '[X] Entregado' ? 'selected' : ''}>[ ] Pendiente</option>
                            <option value="[X] Entregado" ${c.status === '[X] Entregado' ? 'selected' : ''}>[X] Entregado</option>
                        </select>
                    </div>`).join('')}
            </div>
            <div style="margin-bottom:12px;">
                <div style="font-size:0.76rem; font-weight:700; color:#38bdf8; margin-bottom:6px;">Cronograma y Reglas Go-Live</div>
                ${phs.map((p, i) => `
                    <div style="display:grid; grid-template-columns:0.8fr 2fr; gap:6px; margin-bottom:5px;">
                        <input data-ph-title="${i}" value="${_docEsc(p.title)}" style="${inp} font-weight:700;">
                        <textarea data-ph-detail="${i}" rows="2" style="${inp}">${_docEsc(p.detail)}</textarea>
                    </div>`).join('')}
            </div>
            <div><label style="display:block; font-size:0.76rem; font-weight:700; color:#38bdf8; margin-bottom:4px;">Texto de Cierre / Constancia</label>
                <textarea id="doc-ed-closing" rows="2" style="${inp}">${_docEsc(doc.closing_text || '')}</textarea></div>`;
    } else {
        const clauses = doc.clauses || [];
        extraHtml = `
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <span style="font-size:0.78rem; font-weight:700; color:#38bdf8;">Cláusulas / Condiciones (${clauses.length})</span>
                <button type="button" class="btn-secondary btn-compact" onclick="addDealClause()" style="font-size:0.73rem;">+ Agregar cláusula</button>
            </div>
            ${clauses.map((c, i) => `
                <div style="padding:8px 10px; border:1px solid var(--border-color); border-radius:7px; margin-bottom:8px; background:rgba(15,23,42,0.35);">
                    <div style="display:flex; gap:6px; align-items:center; margin-bottom:5px;">
                        <input data-cl-title="${i}" value="${_docEsc(c.title)}" style="${inp} font-weight:700; color:#e2e8f0;">
                        <button type="button" onclick="removeDealClause(${i})" title="Eliminar cláusula" style="background:none; border:1px solid rgba(239,68,68,0.3); color:#f87171; border-radius:5px; height:28px; width:28px; cursor:pointer;">×</button>
                    </div>
                    <textarea data-cl-body="${i}" rows="3" style="${inp} line-height:1.42;">${_docEsc(c.body)}</textarea>
                </div>`).join('')}`;
    }
    bodyEl.innerHTML = metaHtml + mainHtml + extraHtml;
}

function _collectCurrentDocIntoState() {
    const tab = _docEdState.tab;
    const doc = _docEdState.docs[tab];
    if (!doc) return;
    const meta = doc.header_meta || {};
    document.querySelectorAll('#doc-ed-body [data-meta-key]').forEach(el => {
        const k = el.dataset.metaKey;
        meta[k] = el.type === 'number' ? (parseFloat(el.value) || 0) : el.value;
    });
    doc.header_meta = meta;
    const mainEl = document.getElementById('doc-ed-main-text');
    if (mainEl) doc[tab === 'OFFER' ? 'scope_text' : 'intro_text'] = mainEl.value;
    if (tab === 'KICKOFF') {
        (doc.checklist || []).forEach((c, i) => {
            c.item = document.querySelector(`[data-chk-item="${i}"]`)?.value ?? c.item;
            c.desc = document.querySelector(`[data-chk-desc="${i}"]`)?.value ?? c.desc;
            c.status = document.querySelector(`[data-chk-status="${i}"]`)?.value ?? c.status;
        });
        (doc.phases || []).forEach((p, i) => {
            p.title = document.querySelector(`[data-ph-title="${i}"]`)?.value ?? p.title;
            p.detail = document.querySelector(`[data-ph-detail="${i}"]`)?.value ?? p.detail;
        });
        const cl = document.getElementById('doc-ed-closing');
        if (cl) doc.closing_text = cl.value;
    } else {
        doc.clauses = (doc.clauses || []).map((c, i) => ({
            title: document.querySelector(`[data-cl-title="${i}"]`)?.value ?? c.title,
            body: document.querySelector(`[data-cl-body="${i}"]`)?.value ?? c.body,
        }));
    }
}

function addDealClause() {
    _collectCurrentDocIntoState();
    const doc = _docEdState.docs[_docEdState.tab];
    if (!doc) return;
    doc.clauses = doc.clauses || [];
    doc.clauses.push({ title: 'CLÁUSULA ADICIONAL', body: '' });
    renderDealDocEditor();
}
window.addDealClause = addDealClause;

function removeDealClause(idx) {
    _collectCurrentDocIntoState();
    const doc = _docEdState.docs[_docEdState.tab];
    if (doc?.clauses && doc.clauses.length > 1) {
        doc.clauses.splice(idx, 1);
        renderDealDocEditor();
    }
}
window.removeDealClause = removeDealClause;

async function saveActiveDealDoc(andDownload = false) {
    _collectCurrentDocIntoState();
    const { proposalId, proposalNumber, tab, docs } = _docEdState;
    try {
        const res = await fetch(`${CMR_API}/deals/${proposalId}/documents/${tab}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(docs[tab] || {}),
        });
        if (!res.ok) throw new Error('Error guardando cambios');
        docs[tab]._customized = true;
        renderDealDocEditor();
        showToast(`${DOC_TAB_LABELS[tab]} guardado correctamente.`, 'success');
        if (andDownload) {
            if (tab === 'OFFER') downloadOfferPDF(proposalId, proposalNumber);
            else if (tab === 'CONTRACT') downloadContractPDF(proposalId, `CTR-${proposalNumber}`);
            else if (tab === 'KICKOFF') downloadKickoffPDF(proposalId);
            else if (tab === 'NDA') downloadNdaPDF(proposalId, `CTR-${proposalNumber}`);
        }
    } catch (err) {
        showToast(err.message, 'error');
    }
}
window.saveActiveDealDoc = saveActiveDealDoc;

async function resetActiveDealDoc() {
    const { proposalId, tab } = _docEdState;
    if (!confirm(`¿Restaurar "${DOC_TAB_LABELS[tab]}" a la plantilla oficial v1.7.49? Se descartarán ediciones manuales de esta pestaña.`)) return;
    try {
        await fetch(`${CMR_API}/deals/${proposalId}/documents/${tab}`, { method: 'DELETE' });
        await openDealDocEditor(proposalId, tab);
        showToast('Plantilla oficial restaurada.', 'info');
    } catch (err) {
        showToast(err.message, 'error');
    }
}
window.resetActiveDealDoc = resetActiveDealDoc;
