// ─── Cliente de Correo Comercial CRM (Estilo Gmail / Outlook sin Spam) ───

let _mailState = {
    folder: 'inbox',
    search: '',
    messages: [],
    counts: { inbox: 0, unread: 0, sent: 0 },
    smtp: {},
    contacts: [],
    deals: [],
    selectedId: null,
    mode: 'read', // 'read' | 'compose'
    draft: { to: '', cc: '', subject: '', body: '', proposalId: '', customerNit: '', docs: ['OFFER', 'CONTRACT', 'NDA', 'INVOICE'], templateKey: '' },
    showSmtp: false,
    showTemplates: false,
};

function _mEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function _normNit(n) {
    return String(n ?? '').replace(/[^0-9a-z]/gi, '').toUpperCase();
}

function _mFmtDate(iso) {
    if (!iso) return '';
    try {
        const d = new Date(iso);
        return d.toLocaleString('es-CO', { month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit' });
    } catch { return String(iso).slice(0, 16); }
}

async function loadCrmMailClient(keepMode = false) {
    const root = document.getElementById('tab-mail');
    if (!root) return;
    if (!keepMode && !_mailState.messages.length) {
        root.innerHTML = '<div style="padding:36px; text-align:center; color:var(--text-muted);">Cargando buzón comercial...</div>';
    }
    try {
        const qs = new URLSearchParams({ folder: _mailState.folder, search: _mailState.search }).toString();
        const res = await fetch(`/api/v1/mail/messages?${qs}`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error cargando correo comercial');
        _mailState.messages = data.messages || [];
        _mailState.counts = data.counts || { inbox: 0, unread: 0, sent: 0 };
        _mailState.smtp = data.smtp || {};
        _mailState.contacts = data.contacts || [];
        _mailState.deals = data.deals || [];
        if (typeof fetchCrmMailTemplates === 'function') await fetchCrmMailTemplates();
        if (_mailState.mode === 'read' && !_mailState.selectedId && _mailState.messages.length) {
            _mailState.selectedId = _mailState.messages[0].id;
        }
        renderCrmMailUI();
        _ensureMailAutoSync();
    } catch (e) {
        root.innerHTML = `<div style="padding:24px; color:#f87171;">${_mEsc(e.message)}</div>`;
    }
}
window.loadCrmMailClient = loadCrmMailClient;

function renderCrmMailUI() {
    const root = document.getElementById('tab-mail');
    if (!root) return;
    const c = _mailState.counts;
    const smtpOk = Boolean(_mailState.smtp && _mailState.smtp.configured);

    const navBtn = (id, label, count, badgeColor) => {
        const active = _mailState.folder === id && _mailState.mode !== 'compose';
        return `<button type="button" onclick="selectMailFolder('${id}')" style="display:flex; justify-content:space-between; align-items:center; width:100%; padding:9px 12px; border-radius:8px; border:none; cursor:pointer; font-size:0.84rem; text-align:left; background:${active ? 'rgba(56,189,248,0.16)' : 'transparent'}; color:${active ? '#38bdf8' : 'var(--text-primary)'}; font-weight:${active ? '700' : '500'};">
            <span>${label}</span>
            ${count > 0 ? `<span style="font-size:0.72rem; padding:1px 7px; border-radius:10px; background:${badgeColor || 'rgba(148,163,184,0.2)'}; color:#fff;">${count}</span>` : ''}
        </button>`;
    };

    const listHtml = _mailState.messages.length ? _mailState.messages.map(m => {
        const sel = _mailState.mode === 'read' && _mailState.selectedId === m.id;
        const unread = m.direction === 'INBOUND' && !m.is_read;
        const who = m.direction === 'OUTBOUND' ? `Para: ${m.customer_name || m.to_email}` : (m.customer_name || m.from_email);
        const atts = Array.isArray(m.attachments_json) ? m.attachments_json.length : 0;
        return `<div onclick="openMailMessage(${m.id})" style="padding:11px 12px; border-bottom:1px solid var(--border-color); cursor:pointer; background:${sel ? 'rgba(56,189,248,0.12)' : 'transparent'}; border-left:3px solid ${sel ? '#38bdf8' : (unread ? '#34d399' : 'transparent')};">
            <div style="display:flex; justify-content:space-between; gap:6px; align-items:center;">
                <span style="font-size:0.8rem; font-weight:${unread ? '700' : '600'}; color:var(--text-primary); white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${_mEsc(who)}</span>
                <span style="font-size:0.7rem; color:var(--text-muted); flex-shrink:0;">${_mFmtDate(m.occurred_at)}</span>
            </div>
            <div style="font-size:0.8rem; font-weight:${unread ? '700' : '500'}; color:#e2e8f0; margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${atts ? '📎 ' : ''}${_mEsc(m.subject)}</div>
            <div style="font-size:0.73rem; color:var(--text-muted); margin-top:2px; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${_mEsc((m.body_text || '').replace(/\s+/g, ' ').slice(0, 90))}</div>
        </div>`;
    }).join('') : `<div style="padding:28px 16px; text-align:center; color:var(--text-muted); font-size:0.82rem;">No hay correos en esta bandeja.<br><span style="font-size:0.74rem;">Solo se sincronizan mensajes de tus clientes registrados (0% spam).</span></div>`;

    root.innerHTML = `
    <div style="display:grid; grid-template-columns:210px 330px 1fr; gap:12px; min-height:76vh; align-items:stretch;">
        <!-- Panel 1: Carpetas estilo Gmail/Outlook -->
        <div style="background:var(--card-bg); border:1px solid var(--border-color); border-radius:12px; padding:12px; display:flex; flex-direction:column; gap:8px;">
            <button type="button" class="btn-primary" onclick="startNewCrmEmail()" style="width:100%; justify-content:center; padding:10px; font-weight:700;">+ Redactar Correo</button>
            <div style="display:flex; flex-direction:column; gap:3px; margin-top:4px;">
                ${navBtn('inbox', '📥 Recibidos (Clientes)', c.unread || c.inbox, c.unread ? '#10b981' : 'rgba(148,163,184,0.22)')}
                ${navBtn('sent', '📤 Enviados', c.sent)}
                ${navBtn('all', '🗂 Todos', c.inbox + c.sent)}
            </div>
            <hr style="border:none; border-top:1px solid var(--border-color); margin:6px 0;">
            <button type="button" id="mail-sync-btn" class="btn-secondary btn-compact" onclick="syncCrmInboxNow()" style="width:100%; justify-content:center; font-size:0.78rem;">↻ Sincronizar Clientes</button>
            <button type="button" class="btn-secondary btn-compact" onclick="openMailTemplatesManager()" style="width:100%; justify-content:center; font-size:0.78rem;">📝 Plantillas Correo</button>
            <button type="button" class="btn-secondary btn-compact" onclick="toggleMailSmtpPanel()" style="width:100%; justify-content:center; font-size:0.78rem; color:${smtpOk ? '#34d399' : '#f59e0b'};">⚙ ${smtpOk ? 'SMTP/IMAP Listo' : 'Configurar Gmail'}</button>
            <div style="margin-top:auto; font-size:0.7rem; color:var(--text-muted); padding:8px; border-radius:8px; background:rgba(15,23,42,0.45); line-height:1.4;">
                <strong style="color:#38bdf8;">Filtro Anti-Spam Activo</strong><br>
                Lista blanca: ${_mailState.contacts.length} cliente(s).<br>
                <span style="color:${smtpOk ? '#34d399' : '#94a3b8'};">${smtpOk ? '● Auto-sync: cada 3 min' : '○ Auto-sync en pausa'}</span>
            </div>
        </div>

        <!-- Panel 2: Lista de Hilos -->
        <div style="background:var(--card-bg); border:1px solid var(--border-color); border-radius:12px; display:flex; flex-direction:column; overflow:hidden;">
            <div style="padding:10px; border-bottom:1px solid var(--border-color);">
                <input id="mail-search-input" class="form-input" placeholder="Buscar cliente, asunto o texto..." value="${_mEsc(_mailState.search)}" oninput="onMailSearchInput(this.value)" style="width:100%; font-size:0.8rem; padding:7px 10px;">
            </div>
            <div style="overflow-y:auto; flex:1; max-height:70vh;">${listHtml}</div>
        </div>

        <!-- Panel 3: Lectura / Redacción -->
        <div id="mail-main-pane" style="background:var(--card-bg); border:1px solid var(--border-color); border-radius:12px; padding:16px 18px; display:flex; flex-direction:column; overflow-y:auto; max-height:78vh;">
            ${_renderRightMailPane()}
        </div>
    </div>`;
}

function _renderRightMailPane() {
    if (_mailState.showTemplates && typeof renderMailTemplatesManager === 'function') {
        return renderMailTemplatesManager();
    }
    if (_mailState.showSmtp) {
        const s = _mailState.smtp || {};
        return `<h3 style="margin:0 0 8px 0; font-size:1rem;">Configuración Correo Oficial (Gmail SMTP / IMAP)</h3>
            <p style="font-size:0.78rem; color:var(--text-muted); margin:0 0 12px 0;">Usa la misma Contraseña de Aplicación de Google (16 letras) para enviar correos y sincronizar únicamente respuestas de tus clientes.</p>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px;">
                <div><label style="font-size:0.74rem; color:var(--text-muted);">Servidor SMTP</label><input id="cm-smtp-host" class="form-input" value="${_mEsc(s.smtp_host || 'smtp.gmail.com')}" style="width:100%;"></div>
                <div><label style="font-size:0.74rem; color:var(--text-muted);">Puerto SMTP</label><input id="cm-smtp-port" class="form-input" value="${_mEsc(s.smtp_port || 587)}" style="width:100%;"></div>
                <div><label style="font-size:0.74rem; color:var(--text-muted);">Correo Remitente</label><input id="cm-smtp-user" class="form-input" value="${_mEsc(s.smtp_user || '')}" style="width:100%;"></div>
                <div><label style="font-size:0.74rem; color:var(--text-muted);">Nombre Visible</label><input id="cm-smtp-name" class="form-input" value="${_mEsc(s.smtp_from_name || '')}" style="width:100%;"></div>
                <div style="grid-column:1/-1;"><label style="font-size:0.74rem; color:var(--text-muted);">Contraseña de Aplicación Google (dejar vacío para conservar actual)</label><input id="cm-smtp-pass" type="password" class="form-input" placeholder="xxxx xxxx xxxx xxxx" style="width:100%;"></div>
            </div>
            <div style="display:flex; gap:8px; justify-content:flex-end; margin-top:14px;">
                <button type="button" class="btn-secondary" onclick="toggleMailSmtpPanel()">Volver</button>
                <button type="button" class="btn-primary" onclick="saveCrmMailSmtp()">Guardar Configuración</button>
            </div>`;
    }

    if (_mailState.mode === 'compose') {
        const d = _mailState.draft;
        const activeNit = _normNit(d.customerNit);
        const contactOpts = _mailState.contacts.map(c => {
            const sel = (d.to && c.email.toLowerCase() === d.to.toLowerCase()) || (activeNit && _normNit(c.nit) === activeNit);
            return `<option value="${_mEsc(c.email)}" ${sel ? 'selected' : ''}>${_mEsc(c.commercial_name || c.company_name)} — ${_mEsc(c.email)}</option>`;
        }).join('');
        const filteredDeals = activeNit ? _mailState.deals.filter(p => _normNit(p.customer_nit) === activeNit) : _mailState.deals;
        const dealOpts = filteredDeals.map(p => `<option value="${p.id}" ${String(d.proposalId) === String(p.id) ? 'selected' : ''}>${_mEsc(p.proposal_number)} — ${_mEsc(p.client_name)}</option>`).join('');
        const emptyDealLbl = activeNit && !filteredDeals.length ? '-- Sin convenios para este cliente --' : '-- Ninguno --';
        const chk = (k, lbl) => `<label style="display:flex; align-items:center; gap:4px; font-size:0.78rem;"><input type="checkbox" class="cm-doc-chk" value="${k}" ${(d.docs || []).includes(k) ? 'checked' : ''}> ${lbl}</label>`;
        return `<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px;">
                <h3 style="margin:0; font-size:1rem; color:#38bdf8;">Nuevo Correo Comercial</h3>
                <button type="button" class="btn-secondary btn-compact" onclick="cancelCrmCompose()">Cerrar</button>
            </div>
            ${typeof buildMailTemplateSelectHtml === 'function' ? buildMailTemplateSelectHtml(d.templateKey || '') : ''}
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-bottom:8px;">
                <div><label style="font-size:0.73rem; color:var(--text-muted);">Seleccionar Cliente</label><select class="form-input" onchange="onSelectMailContact(this.value)" style="width:100%; font-size:0.8rem;"><option value="">-- Elegir cliente --</option>${contactOpts}</select></div>
                <div><label style="font-size:0.73rem; color:var(--text-muted);">Vincular Convenio (${activeNit ? `${filteredDeals.length} del cliente` : 'Adjuntos PDF 1-Clic'})</label><div style="display:flex; gap:4px;"><select id="cm-deal" class="form-input" onchange="onSelectMailDeal(this.value)" style="flex:1; font-size:0.8rem;"><option value="">${emptyDealLbl}</option>${dealOpts}</select><button type="button" class="btn-secondary btn-compact" onclick="loadDealDraftIntoComposer()" title="Cargar borrador formal del convenio">Borrador</button></div></div>
                <div><label style="font-size:0.73rem; color:var(--text-muted);">Para *</label><input id="cm-to" type="email" class="form-input" value="${_mEsc(d.to)}" style="width:100%; font-size:0.84rem;"></div>
                <div><label style="font-size:0.73rem; color:var(--text-muted);">CC (Opcional)</label><input id="cm-cc" type="email" class="form-input" value="${_mEsc(d.cc)}" style="width:100%; font-size:0.84rem;"></div>
            </div>
            <input id="cm-subject" class="form-input" placeholder="Asunto del correo *" value="${_mEsc(d.subject)}" style="width:100%; font-size:0.86rem; font-weight:600; margin-bottom:8px;">
            <div style="padding:8px 10px; border-radius:8px; background:rgba(15,23,42,0.5); border:1px solid var(--border-color); margin-bottom:8px; display:flex; gap:12px; flex-wrap:wrap; align-items:center;">
                <span style="font-size:0.73rem; color:#38bdf8; font-weight:600;">PDFs del Convenio:</span>
                ${chk('OFFER', 'Oferta')} ${chk('CONTRACT', 'Contrato')} ${chk('NDA', 'NDA')} ${chk('INVOICE', 'Cuenta de Cobro')} ${chk('KICKOFF', 'Acta Inicio')}
            </div>
            <textarea id="cm-body" rows="11" class="form-input" placeholder="Escribe tu mensaje aquí..." style="width:100%; font-size:0.84rem; line-height:1.5; resize:vertical; flex:1;">${_mEsc(d.body)}</textarea>
            <div style="display:flex; justify-content:space-between; align-items:center; gap:10px; margin-top:10px; flex-wrap:wrap;">
                <input id="cm-files" type="file" multiple accept=".pdf,.png,.jpg,.jpeg,.xlsx,.docx" style="font-size:0.78rem; color:var(--text-muted);">
                <button type="button" id="cm-send-btn" class="btn-primary" onclick="submitCrmMailSend()" style="padding:9px 20px;">Enviar Correo</button>
            </div>
            <div id="cm-feedback" style="font-size:0.8rem; margin-top:6px;"></div>`;
    }

    const msg = _mailState.messages.find(x => x.id === _mailState.selectedId);
    if (!msg) {
        return `<div style="margin:auto; text-align:center; color:var(--text-muted); padding:40px 20px;">
            <div style="font-size:1.8rem; margin-bottom:8px;">✉</div>
            <p style="margin:0 0 12px 0; font-size:0.88rem;">Selecciona un correo de la lista o haz clic en <strong>+ Redactar Correo</strong>.</p>
            <button type="button" class="btn-primary btn-compact" onclick="startNewCrmEmail()">+ Redactar Correo</button>
        </div>`;
    }
    const atts = Array.isArray(msg.attachments_json) ? msg.attachments_json : [];
    const attPills = atts.length ? `<div style="display:flex; gap:6px; flex-wrap:wrap; margin:10px 0;">${atts.map(a => `<span style="font-size:0.74rem; padding:3px 9px; border-radius:12px; background:rgba(56,189,248,0.14); color:#38bdf8; border:1px solid rgba(56,189,248,0.3);">📎 ${_mEsc(a)}</span>`).join('')}</div>` : '';
    return `<div style="border-bottom:1px solid var(--border-color); padding-bottom:12px; margin-bottom:12px;">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px;">
                <h3 style="margin:0; font-size:1.05rem; color:var(--text-primary);">${_mEsc(msg.subject)}</h3>
                <button type="button" class="btn-primary btn-compact" onclick="replyCrmMail(${msg.id})">↩ Responder</button>
            </div>
            <div style="font-size:0.78rem; color:var(--text-muted); margin-top:6px; line-height:1.5;">
                <strong>De:</strong> ${_mEsc(msg.from_email)} &nbsp;·&nbsp; <strong>Para:</strong> ${_mEsc(msg.to_email)}${msg.cc_email ? ` &nbsp;·&nbsp; <strong>CC:</strong> ${_mEsc(msg.cc_email)}` : ''}<br>
                <strong>Fecha:</strong> ${_mFmtDate(msg.occurred_at)} ${msg.customer_name ? `· <span style="color:#34d399;">${_mEsc(msg.customer_name)}</span>` : ''}
            </div>
            ${attPills}
        </div>
        <div style="white-space:pre-wrap; font-size:0.86rem; line-height:1.55; color:#e2e8f0; flex:1;">${_mEsc(msg.body_text)}</div>`;
}

function selectMailFolder(folder) {
    _mailState.folder = folder;
    _mailState.mode = 'read';
    _mailState.showSmtp = false;
    _mailState.selectedId = null;
    loadCrmMailClient(true);
}
window.selectMailFolder = selectMailFolder;

let _mailSearchT = null;
function onMailSearchInput(val) {
    _mailState.search = val;
    clearTimeout(_mailSearchT);
    _mailSearchT = setTimeout(() => loadCrmMailClient(true), 280);
}
window.onMailSearchInput = onMailSearchInput;

async function openMailMessage(id) {
    _mailState.selectedId = id;
    _mailState.mode = 'read';
    _mailState.showSmtp = false;
    const m = _mailState.messages.find(x => x.id === id);
    if (m && m.direction === 'INBOUND' && !m.is_read) {
        m.is_read = true;
        _mailState.counts.unread = Math.max(0, (_mailState.counts.unread || 1) - 1);
        fetch(`/api/v1/mail/messages/${id}/read`, { method: 'POST' }).catch(() => {});
    }
    renderCrmMailUI();
}
window.openMailMessage = openMailMessage;

function startNewCrmEmail(prefill) {
    _mailState.showSmtp = false;
    _mailState.showTemplates = false;
    _mailState.mode = 'compose';
    _mailState.draft = Object.assign({ to: '', cc: '', subject: '', body: '', proposalId: '', customerNit: '', docs: ['OFFER', 'CONTRACT', 'NDA', 'INVOICE'], templateKey: '' }, prefill || {});
    renderCrmMailUI();
}
window.startNewCrmEmail = startNewCrmEmail;

function onSelectMailContact(emailVal) {
    const d = _mailState.draft;
    d.cc = document.getElementById('cm-cc')?.value || d.cc || '';
    d.subject = document.getElementById('cm-subject')?.value || d.subject || '';
    d.body = document.getElementById('cm-body')?.value || d.body || '';
    d.docs = Array.from(document.querySelectorAll('.cm-doc-chk:checked')).map(c => c.value);
    d.to = emailVal || '';
    const match = _mailState.contacts.find(c => (c.email || '').toLowerCase() === (emailVal || '').toLowerCase());
    d.customerNit = match ? (match.nit || '') : '';
    if (d.customerNit) {
        const nitKey = _normNit(d.customerNit);
        const deals = _mailState.deals.filter(p => _normNit(p.customer_nit) === nitKey);
        d.proposalId = deals.length === 1 ? String(deals[0].id) : '';
    } else {
        d.proposalId = '';
    }
    if (d.templateKey && typeof applyMailTemplateToComposer === 'function') {
        applyMailTemplateToComposer(d.templateKey, d.proposalId);
        return;
    }
    renderCrmMailUI();
}
window.onSelectMailContact = onSelectMailContact;

function onSelectMailDeal(dealId) {
    _mailState.draft.proposalId = dealId || '';
    if (_mailState.draft.templateKey && typeof applyMailTemplateToComposer === 'function') {
        applyMailTemplateToComposer(_mailState.draft.templateKey, dealId || '');
    }
}
window.onSelectMailDeal = onSelectMailDeal;

function cancelCrmCompose() { _mailState.mode = 'read'; renderCrmMailUI(); }
window.cancelCrmCompose = cancelCrmCompose;

function replyCrmMail(id) {
    const m = _mailState.messages.find(x => x.id === id);
    if (!m) return;
    const to = m.direction === 'INBOUND' ? m.from_email : m.to_email;
    const subj = m.subject.toLowerCase().startsWith('re:') ? m.subject : `Re: ${m.subject}`;
    startNewCrmEmail({ to, cc: m.cc_email || '', subject: subj, body: `\n\n--- Mensaje anterior (${_mFmtDate(m.occurred_at)}) ---\n${m.body_text}`, proposalId: m.proposal_id || '', docs: [] });
}
window.replyCrmMail = replyCrmMail;

function toggleMailSmtpPanel() { _mailState.showSmtp = !_mailState.showSmtp; renderCrmMailUI(); }
window.toggleMailSmtpPanel = toggleMailSmtpPanel;

async function saveCrmMailSmtp() {
    const res = await fetch('/api/v1/sgsst/commercial/smtp/config', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            smtp_host: document.getElementById('cm-smtp-host').value.trim(),
            smtp_port: document.getElementById('cm-smtp-port').value.trim(),
            smtp_user: document.getElementById('cm-smtp-user').value.trim(),
            smtp_from_name: document.getElementById('cm-smtp-name').value.trim(),
            smtp_app_password: document.getElementById('cm-smtp-pass').value.trim(),
        }),
    });
    const d = await res.json();
    if (!res.ok) return showToast && showToast(d.detail || 'Error SMTP', 'error');
    _mailState.smtp = d.smtp || {};
    _mailState.showSmtp = false;
    if (typeof showToast === 'function') showToast('Configuración Gmail SMTP/IMAP guardada', 'success');
    renderCrmMailUI();
}
window.saveCrmMailSmtp = saveCrmMailSmtp;

let _mailAutoSyncTimer = null;
let _mailSyncInFlight = false;

function _ensureMailAutoSync() {
    if (_mailAutoSyncTimer) return;
    _mailAutoSyncTimer = setInterval(() => {
        if (document.hidden || _mailSyncInFlight) return;
        if (!_mailState.smtp || !_mailState.smtp.configured) return;
        const pane = document.getElementById('tab-mail');
        if (!pane || !pane.classList.contains('active')) return;
        if (_mailState.mode === 'compose' || _mailState.showSmtp || _mailState.showTemplates) return;
        syncCrmInboxNow(true);
    }, 180000);
}

async function syncCrmInboxNow(silent = false) {
    if (_mailSyncInFlight) return;
    _mailSyncInFlight = true;
    const btn = document.getElementById('mail-sync-btn');
    if (btn && !silent) { btn.disabled = true; btn.textContent = 'Sincronizando...'; }
    try {
        const res = await fetch('/api/v1/mail/sync', { method: 'POST' });
        const d = await res.json();
        if (!res.ok) throw new Error(d.detail || 'Error IMAP');
        if (!silent && typeof showToast === 'function') {
            showToast(`Sincronizados ${d.synced} correo(s) nuevo(s) de ${d.contacts_checked} cliente(s)`, 'success');
        } else if (silent && d.synced > 0 && typeof showToast === 'function') {
            showToast(`📩 ${d.synced} correo(s) nuevo(s) de cliente(s)`, 'success');
        }
        if (!silent || d.synced > 0) await loadCrmMailClient(true);
    } catch (e) {
        if (!silent && typeof showToast === 'function') showToast(e.message, 'error');
    } finally {
        _mailSyncInFlight = false;
        if (btn && !silent) { btn.disabled = false; btn.textContent = '↻ Sincronizar Clientes'; }
    }
}
window.syncCrmInboxNow = syncCrmInboxNow;

async function loadDealDraftIntoComposer(explicitId) {
    const pid = explicitId || document.getElementById('cm-deal')?.value || _mailState.draft.proposalId;
    if (!pid) return;
    const res = await fetch(`/api/v1/sgsst/commercial/deals/${pid}/email-draft`);
    const d = await res.json();
    if (!res.ok) return;
    startNewCrmEmail({ to: d.to_email, cc: '', subject: d.subject, body: d.body, proposalId: pid, docs: d.has_invoice ? ['OFFER', 'CONTRACT', 'NDA', 'INVOICE'] : ['OFFER', 'CONTRACT', 'NDA'] });
}
window.loadDealDraftIntoComposer = loadDealDraftIntoComposer;

async function openDealInMailComposer(proposalId) {
    if (typeof closeDealDocEditor === 'function') closeDealDocEditor();
    if (typeof switchTab === 'function') switchTab('mail');
    await loadCrmMailClient(true);
    await loadDealDraftIntoComposer(proposalId);
}
window.openDealInMailComposer = openDealInMailComposer;

async function submitCrmMailSend() {
    const fb = document.getElementById('cm-feedback');
    const btn = document.getElementById('cm-send-btn');
    const to = document.getElementById('cm-to').value.trim();
    const subj = document.getElementById('cm-subject').value.trim();
    if (!to || !subj) { fb.innerHTML = '<span style="color:#f59e0b;">Completa destinatario y asunto.</span>'; return; }
    const fd = new FormData();
    fd.append('to_email', to);
    fd.append('cc_email', document.getElementById('cm-cc').value.trim());
    fd.append('subject', subj);
    fd.append('body', document.getElementById('cm-body').value);
    fd.append('proposal_id', document.getElementById('cm-deal')?.value || '');
    fd.append('attach_docs', JSON.stringify(Array.from(document.querySelectorAll('.cm-doc-chk:checked')).map(c => c.value)));
    const files = document.getElementById('cm-files')?.files || [];
    for (let i = 0; i < files.length; i++) fd.append('extra_files', files[i]);

    btn.disabled = true;
    fb.innerHTML = '<span style="color:#38bdf8;">Enviando correo...</span>';
    try {
        const res = await fetch('/api/v1/mail/send', { method: 'POST', body: fd });
        const d = await res.json();
        if (!res.ok) throw new Error(d.detail || 'Error enviando correo');
        if (typeof showToast === 'function') showToast(`Correo enviado a ${d.to}`, 'success');
        _mailState.folder = 'sent';
        _mailState.mode = 'read';
        _mailState.selectedId = d.id;
        await loadCrmMailClient(true);
    } catch (e) {
        fb.innerHTML = `<span style="color:#f87171;">${_mEsc(e.message)}</span>`;
    } finally { btn.disabled = false; }
}
window.submitCrmMailSend = submitCrmMailSend;
