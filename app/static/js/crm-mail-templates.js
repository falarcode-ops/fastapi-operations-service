// ─── Gestor y Selector de Plantillas Editables de Correo Comercial ───

let _mailTemplatesList = [];
let _mailTplEditKey = '';

function _tplEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

async function fetchCrmMailTemplates() {
    try {
        const res = await fetch('/api/v1/mail/templates');
        if (!res.ok) return _mailTemplatesList;
        const d = await res.json();
        _mailTemplatesList = d.templates || [];
        return _mailTemplatesList;
    } catch {
        return _mailTemplatesList;
    }
}
window.fetchCrmMailTemplates = fetchCrmMailTemplates;

function buildMailTemplateSelectHtml(selectedKey = '') {
    const opts = _mailTemplatesList.map(t =>
        `<option value="${_tplEsc(t.template_key)}" ${t.template_key === selectedKey ? 'selected' : ''}>${_tplEsc(t.name)}</option>`
    ).join('');
    return `<div style="display:flex; gap:6px; align-items:center; margin-bottom:8px;">
        <select id="cm-tpl-select" class="form-input" onchange="applyMailTemplateToComposer(this.value)" style="flex:1; font-size:0.8rem; border-color:rgba(56,189,248,0.4);">
            <option value="">⚡ Aplicar plantilla de correo preconfigurada...</option>
            ${opts}
        </select>
        <button type="button" class="btn-secondary btn-compact" onclick="openMailTemplatesManager()" title="Editar o crear plantillas">✎ Editar</button>
    </div>`;
}
window.buildMailTemplateSelectHtml = buildMailTemplateSelectHtml;

async function applyMailTemplateToComposer(templateKey, explicitPid) {
    if (!templateKey) return;
    const pid = explicitPid !== undefined ? explicitPid : (document.getElementById('cm-deal')?.value || _mailState.draft.proposalId || '');
    const toVal = _mailState.draft.to || document.getElementById('cm-to')?.value || '';
    try {
        const res = await fetch(`/api/v1/mail/templates/${encodeURIComponent(templateKey)}/render`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ proposal_id: pid ? Number(pid) : null, to_email: toVal }),
        });
        const d = await res.json();
        if (!res.ok) throw new Error(d.detail || 'Error aplicando plantilla');
        _mailState.draft.to = d.to_email || toVal;
        _mailState.draft.subject = d.subject || '';
        _mailState.draft.body = d.body || '';
        _mailState.draft.proposalId = pid;
        _mailState.draft.docs = Array.isArray(d.default_docs) ? d.default_docs : [];
        _mailState.draft.templateKey = templateKey;
        renderCrmMailUI();
        if (typeof showToast === 'function') showToast('Plantilla aplicada con datos del convenio', 'success');
    } catch (e) {
        if (typeof showToast === 'function') showToast(e.message, 'error');
    }
}
window.applyMailTemplateToComposer = applyMailTemplateToComposer;

async function openMailTemplatesManager() {
    await fetchCrmMailTemplates();
    _mailState.showSmtp = false;
    _mailState.showTemplates = true;
    if (!_mailTplEditKey && _mailTemplatesList.length) _mailTplEditKey = _mailTemplatesList[0].template_key;
    renderCrmMailUI();
}
window.openMailTemplatesManager = openMailTemplatesManager;

function closeMailTemplatesManager() {
    _mailState.showTemplates = false;
    renderCrmMailUI();
}
window.closeMailTemplatesManager = closeMailTemplatesManager;

function selectMailTemplateForEdit(key) {
    _mailTplEditKey = key;
    renderCrmMailUI();
}
window.selectMailTemplateForEdit = selectMailTemplateForEdit;

function renderMailTemplatesManager() {
    const cur = _mailTemplatesList.find(t => t.template_key === _mailTplEditKey) || { template_key: '', name: '', subject_tpl: '', body_tpl: '', default_docs: [], is_system: false };
    const listBtns = _mailTemplatesList.map(t => {
        const act = t.template_key === _mailTplEditKey;
        return `<button type="button" onclick="selectMailTemplateForEdit('${_tplEsc(t.template_key)}')" style="text-align:left; padding:7px 10px; border-radius:7px; border:1px solid ${act ? '#38bdf8' : 'var(--border-color)'}; background:${act ? 'rgba(56,189,248,0.14)' : 'transparent'}; color:var(--text-primary); font-size:0.78rem; cursor:pointer;">${_tplEsc(t.name)}</button>`;
    }).join('');
    const chk = (k, lbl) => `<label style="display:flex; align-items:center; gap:4px; font-size:0.76rem;"><input type="checkbox" class="mt-doc-chk" value="${k}" ${(cur.default_docs || []).includes(k) ? 'checked' : ''}> ${lbl}</label>`;
    return `<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
            <h3 style="margin:0; font-size:1rem; color:#38bdf8;">Plantillas de Correo Comercial</h3>
            <div style="display:flex; gap:6px;">
                <button type="button" class="btn-secondary btn-compact" onclick="selectMailTemplateForEdit('__new__')">+ Nueva Plantilla</button>
                <button type="button" class="btn-secondary btn-compact" onclick="closeMailTemplatesManager()">Volver</button>
            </div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px;">${listBtns}</div>
        <div style="font-size:0.72rem; color:var(--text-muted); margin-bottom:8px; padding:6px 8px; border-radius:6px; background:rgba(15,23,42,0.45);">
            Variables automáticas: <code>{contact}</code> <code>{role}</code> <code>{company}</code> <code>{city}</code> <code>{platform}</code> <code>{prop_num}</code> <code>{inv_num}</code> <code>{inv_amt}</code> <code>{bre_b}</code> <code>{nequi}</code>
        </div>
        <input id="mt-key" type="hidden" value="${_tplEsc(cur.template_key)}">
        <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:8px;">
            <div><label style="font-size:0.73rem; color:var(--text-muted);">Nombre de la plantilla *</label><input id="mt-name" class="form-input" value="${_tplEsc(cur.name)}" style="width:100%; font-size:0.82rem;"></div>
            <div><label style="font-size:0.73rem; color:var(--text-muted);">Asunto *</label><input id="mt-subj" class="form-input" value="${_tplEsc(cur.subject_tpl)}" style="width:100%; font-size:0.82rem;"></div>
        </div>
        <div style="display:flex; gap:12px; flex-wrap:wrap; margin-bottom:8px; padding:7px 10px; border-radius:7px; background:rgba(15,23,42,0.5);">
            <span style="font-size:0.73rem; color:#38bdf8;">Adjuntos por defecto:</span>
            ${chk('OFFER', 'Oferta')} ${chk('CONTRACT', 'Contrato')} ${chk('NDA', 'NDA')} ${chk('INVOICE', 'Cuenta de Cobro')} ${chk('KICKOFF', 'Acta Inicio')}
        </div>
        <textarea id="mt-body" rows="10" class="form-input" style="width:100%; font-size:0.8rem; line-height:1.45; resize:vertical;">${_tplEsc(cur.body_tpl)}</textarea>
        <div style="display:flex; justify-content:space-between; align-items:center; margin-top:10px;">
            ${cur.template_key && !cur.is_system ? `<button type="button" class="btn-secondary btn-compact" style="color:#f87171;" onclick="deleteCustomMailTemplate('${_tplEsc(cur.template_key)}')">Eliminar</button>` : '<span></span>'}
            <button type="button" class="btn-primary" onclick="saveCurrentMailTemplate()">Guardar Plantilla</button>
        </div>`;
}
window.renderMailTemplatesManager = renderMailTemplatesManager;

async function saveCurrentMailTemplate() {
    const payload = {
        template_key: document.getElementById('mt-key').value.trim(),
        name: document.getElementById('mt-name').value.trim(),
        subject_tpl: document.getElementById('mt-subj').value.trim(),
        body_tpl: document.getElementById('mt-body').value,
        default_docs: Array.from(document.querySelectorAll('.mt-doc-chk:checked')).map(c => c.value),
    };
    const res = await fetch('/api/v1/mail/templates', {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload),
    });
    const d = await res.json();
    if (!res.ok) return showToast && showToast(d.detail || 'Error guardando plantilla', 'error');
    await fetchCrmMailTemplates();
    _mailTplEditKey = d.template?.template_key || _mailTplEditKey;
    if (typeof showToast === 'function') showToast('Plantilla guardada correctamente', 'success');
    renderCrmMailUI();
}
window.saveCurrentMailTemplate = saveCurrentMailTemplate;

async function deleteCustomMailTemplate(key) {
    const res = await fetch(`/api/v1/mail/templates/${encodeURIComponent(key)}`, { method: 'DELETE' });
    if (res.ok) {
        await fetchCrmMailTemplates();
        _mailTplEditKey = _mailTemplatesList[0]?.template_key || '';
        if (typeof showToast === 'function') showToast('Plantilla eliminada', 'success');
        renderCrmMailUI();
    }
}
window.deleteCustomMailTemplate = deleteCustomMailTemplate;
