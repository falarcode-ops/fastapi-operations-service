// ─── Modal de Despacho Formal de Paquete Documental por Correo (SMTP) ───

let _emailDealState = { proposalId: null, proposalNumber: '', smtpConfigured: false };

function _emEsc(s) {
    return String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function _ensureDealEmailModal() {
    let m = document.getElementById('deal-email-modal');
    if (m) return m;
    m = document.createElement('div');
    m.id = 'deal-email-modal';
    m.className = 'modal-overlay';
    m.style.zIndex = '10095';
    m.innerHTML = `
        <div class="modal-card" style="max-width:780px; width:95vw; max-height:92vh; display:flex; flex-direction:column;">
            <div class="modal-header">
                <div class="modal-title-wrap">
                    <span class="modal-badge" style="background:rgba(16,185,129,0.15); color:#34d399; border:1px solid rgba(16,185,129,0.35);">Correo Oficial</span>
                    <h2 id="em-modal-title" style="font-size:1.02rem; margin:0;">Enviar Paquete Documental</h2>
                </div>
                <button type="button" class="modal-close" onclick="closeDealEmailModal()">&times;</button>
            </div>
            <div class="modal-body" style="padding:14px 18px; overflow-y:auto; flex:1; display:flex; flex-direction:column; gap:10px;">
                <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; padding:8px 12px; border-radius:8px; background:rgba(15,23,42,0.55); border:1px solid var(--border-color);">
                    <div id="em-smtp-badge" style="font-size:0.8rem; color:#94a3b8;">Verificando SMTP...</div>
                    <button type="button" class="btn-secondary btn-compact" onclick="toggleSmtpConfigBox()" style="font-size:0.75rem;">Configurar Gmail SMTP</button>
                </div>
                <div id="em-smtp-box" style="display:none; padding:12px; border-radius:8px; background:rgba(15,23,42,0.75); border:1px solid rgba(56,189,248,0.3);">
                    <div style="font-size:0.75rem; color:#94a3b8; margin-bottom:8px;">
                        Usa una <strong>Contraseña de Aplicación</strong> de 16 caracteres de Google (<code>myaccount.google.com/apppasswords</code> con verificación en 2 pasos). Se guarda cifrada en tu base local/VPS.
                    </div>
                    <div style="display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:8px;">
                        <div><label style="font-size:0.72rem; color:#94a3b8;">Servidor SMTP</label><input id="em-smtp-host" class="form-input" value="smtp.gmail.com" style="width:100%; font-size:0.8rem;"></div>
                        <div><label style="font-size:0.72rem; color:#94a3b8;">Puerto</label><input id="em-smtp-port" class="form-input" value="587" style="width:100%; font-size:0.8rem;"></div>
                        <div><label style="font-size:0.72rem; color:#94a3b8;">Correo Remitente</label><input id="em-smtp-user" class="form-input" style="width:100%; font-size:0.8rem;"></div>
                        <div><label style="font-size:0.72rem; color:#94a3b8;">Nombre Remitente</label><input id="em-smtp-name" class="form-input" style="width:100%; font-size:0.8rem;"></div>
                        <div style="grid-column:1 / -1;"><label style="font-size:0.72rem; color:#94a3b8;">Contraseña de Aplicación Gmail (dejar vacío para conservar actual)</label><input id="em-smtp-pass" type="password" class="form-input" placeholder="xxxx xxxx xxxx xxxx" style="width:100%; font-size:0.8rem;"></div>
                    </div>
                    <div style="margin-top:8px; text-align:right;">
                        <button type="button" class="btn-primary btn-compact" onclick="saveDealSmtpConfig()">Guardar Configuración SMTP</button>
                    </div>
                </div>
                <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
                    <div><label style="font-size:0.75rem; color:#94a3b8;">Para (Correo Cliente) *</label><input id="em-to" type="email" class="form-input" style="width:100%; font-size:0.84rem;"></div>
                    <div><label style="font-size:0.75rem; color:#94a3b8;">CC (Opcional)</label><input id="em-cc" type="email" class="form-input" placeholder="copia@entidad.com" style="width:100%; font-size:0.84rem;"></div>
                </div>
                <div>
                    <label style="font-size:0.75rem; color:#94a3b8;">Asunto *</label>
                    <input id="em-subject" class="form-input" style="width:100%; font-size:0.84rem;">
                </div>
                <div>
                    <label style="font-size:0.75rem; color:#94a3b8;">PDFs de CORALIS-PS a Adjuntar Automáticamente</label>
                    <div style="display:flex; gap:12px; flex-wrap:wrap; margin-top:4px; font-size:0.8rem; color:#e2e8f0;">
                        <label style="display:flex; align-items:center; gap:4px;"><input type="checkbox" class="em-doc-chk" value="OFFER" checked> Oferta Formal</label>
                        <label style="display:flex; align-items:center; gap:4px;"><input type="checkbox" class="em-doc-chk" value="CONTRACT" checked> Contrato</label>
                        <label style="display:flex; align-items:center; gap:4px;"><input type="checkbox" class="em-doc-chk" value="NDA" checked> Acuerdo NDA</label>
                        <label id="em-inv-wrap" style="display:flex; align-items:center; gap:4px;"><input type="checkbox" class="em-doc-chk" value="INVOICE" checked> <span id="em-inv-lbl">Cuenta de Cobro</span></label>
                        <label style="display:flex; align-items:center; gap:4px;"><input type="checkbox" class="em-doc-chk" value="KICKOFF"> Acta de Inicio</label>
                    </div>
                </div>
                <div>
                    <label style="font-size:0.75rem; color:#94a3b8;">Adjuntos Extra (ej. tu RUT.pdf o planilla PILA)</label>
                    <input id="em-extra-files" type="file" multiple accept=".pdf,.png,.jpg,.jpeg,.xlsx,.docx" class="form-input" style="width:100%; font-size:0.8rem; padding:6px;">
                </div>
                <div>
                    <label style="font-size:0.75rem; color:#94a3b8;">Cuerpo del Mensaje</label>
                    <textarea id="em-body" rows="10" class="form-input" style="width:100%; font-size:0.82rem; line-height:1.45; resize:vertical;"></textarea>
                </div>
                <div id="em-status-msg" style="font-size:0.8rem; min-height:18px;"></div>
            </div>
            <div style="display:flex; justify-content:flex-end; gap:8px; padding:12px 18px; border-top:1px solid var(--border-color); background:rgba(15,23,42,0.65);">
                <button type="button" class="btn-secondary" onclick="closeDealEmailModal()">Cancelar</button>
                <button type="button" id="em-send-btn" class="btn-primary" onclick="sendDealEmailPackage()">Enviar Paquete por Correo</button>
            </div>
        </div>`;
    document.body.appendChild(m);
    return m;
}

function _renderSmtpBadge(smtp) {
    const b = document.getElementById('em-smtp-badge');
    if (!b) return;
    _emailDealState.smtpConfigured = Boolean(smtp && smtp.configured);
    if (_emailDealState.smtpConfigured) {
        b.innerHTML = `<span style="color:#34d399; font-weight:600;">● SMTP Listo:</span> ${_emEsc(smtp.smtp_user)} (${_emEsc(smtp.smtp_host)}:${_emEsc(smtp.smtp_port)})`;
    } else {
        b.innerHTML = `<span style="color:#f59e0b; font-weight:600;">● Falta Contraseña de Aplicación Gmail</span> — haz clic en "Configurar Gmail SMTP"`;
    }
    if (smtp) {
        document.getElementById('em-smtp-host').value = smtp.smtp_host || 'smtp.gmail.com';
        document.getElementById('em-smtp-port').value = smtp.smtp_port || 587;
        document.getElementById('em-smtp-user').value = smtp.smtp_user || '';
        document.getElementById('em-smtp-name').value = smtp.smtp_from_name || '';
    }
}

function toggleSmtpConfigBox(forceOpen) {
    const box = document.getElementById('em-smtp-box');
    if (!box) return;
    box.style.display = forceOpen === true ? 'block' : (box.style.display === 'none' ? 'block' : 'none');
}
window.toggleSmtpConfigBox = toggleSmtpConfigBox;

async function saveDealSmtpConfig() {
    const msg = document.getElementById('em-status-msg');
    msg.innerHTML = '<span style="color:#38bdf8;">Guardando configuración SMTP...</span>';
    try {
        const res = await fetch(`${CMR_API}/smtp/config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                smtp_host: document.getElementById('em-smtp-host').value.trim(),
                smtp_port: document.getElementById('em-smtp-port').value.trim(),
                smtp_user: document.getElementById('em-smtp-user').value.trim(),
                smtp_from_name: document.getElementById('em-smtp-name').value.trim(),
                smtp_app_password: document.getElementById('em-smtp-pass').value.trim(),
            }),
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error guardando SMTP');
        document.getElementById('em-smtp-pass').value = '';
        _renderSmtpBadge(data.smtp);
        if (data.smtp && data.smtp.configured) document.getElementById('em-smtp-box').style.display = 'none';
        msg.innerHTML = '<span style="color:#34d399;">Configuración SMTP guardada correctamente.</span>';
    } catch (e) {
        msg.innerHTML = `<span style="color:#f87171;">${_emEsc(e.message)}</span>`;
    }
}
window.saveDealSmtpConfig = saveDealSmtpConfig;

async function openDealEmailModal(proposalId) {
    const m = _ensureDealEmailModal();
    _emailDealState.proposalId = proposalId;
    m.classList.add('active');
    m.style.display = 'flex';
    document.getElementById('em-status-msg').innerHTML = '';
    document.getElementById('em-extra-files').value = '';
    try {
        const res = await fetch(`${CMR_API}/deals/${proposalId}/email-draft`);
        const d = await res.json();
        if (!res.ok) throw new Error(d.detail || 'No se pudo cargar el borrador de correo');
        _emailDealState.proposalNumber = d.proposal_number || `PROP-${proposalId}`;
        document.getElementById('em-modal-title').textContent = `Enviar Paquete Oficial — ${_emailDealState.proposalNumber}`;
        document.getElementById('em-to').value = d.to_email || '';
        document.getElementById('em-subject').value = d.subject || '';
        document.getElementById('em-body').value = d.body || '';
        const invWrap = document.getElementById('em-inv-wrap');
        if (invWrap) {
            invWrap.style.display = d.has_invoice ? 'flex' : 'none';
            document.getElementById('em-inv-lbl').textContent = d.invoice_number ? `Cuenta de Cobro (${d.invoice_number})` : 'Cuenta de Cobro';
        }
        _renderSmtpBadge(d.smtp);
        if (!d.smtp || !d.smtp.configured) toggleSmtpConfigBox(true);
    } catch (e) {
        document.getElementById('em-status-msg').innerHTML = `<span style="color:#f87171;">${_emEsc(e.message)}</span>`;
    }
}
window.openDealEmailModal = openDealEmailModal;

function closeDealEmailModal() {
    const m = document.getElementById('deal-email-modal');
    if (m) { m.classList.remove('active'); m.style.display = 'none'; }
}
window.closeDealEmailModal = closeDealEmailModal;

async function sendDealEmailPackage() {
    const msg = document.getElementById('em-status-msg');
    const btn = document.getElementById('em-send-btn');
    const to = document.getElementById('em-to').value.trim();
    const subject = document.getElementById('em-subject').value.trim();
    const body = document.getElementById('em-body').value;
    if (!to || !subject) {
        msg.innerHTML = '<span style="color:#f59e0b;">Completa correo destinatario y asunto.</span>';
        return;
    }
    const docs = Array.from(document.querySelectorAll('.em-doc-chk:checked')).map(c => c.value);
    const fd = new FormData();
    fd.append('to_email', to);
    fd.append('cc_email', document.getElementById('em-cc').value.trim());
    fd.append('subject', subject);
    fd.append('body', body);
    fd.append('attach_docs', JSON.stringify(docs));
    const files = document.getElementById('em-extra-files').files;
    for (let i = 0; i < files.length; i++) fd.append('extra_files', files[i]);

    btn.disabled = true;
    msg.innerHTML = '<span style="color:#38bdf8;">Generando PDFs y enviando correo vía SMTP...</span>';
    try {
        const res = await fetch(`${CMR_API}/deals/${_emailDealState.proposalId}/send-email`, { method: 'POST', body: fd });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error al enviar correo');
        msg.innerHTML = `<span style="color:#34d399; font-weight:600;">Correo enviado a ${_emEsc(data.to)} (${data.attachments.length} adjuntos) y registrado en bitácora.</span>`;
        if (typeof showToast === 'function') showToast('Paquete enviado por correo y registrado en bitácora', 'success');
    } catch (e) {
        msg.innerHTML = `<span style="color:#f87171;">${_emEsc(e.message)}</span>`;
    } finally {
        btn.disabled = false;
    }
}
window.sendDealEmailPackage = sendDealEmailPackage;
