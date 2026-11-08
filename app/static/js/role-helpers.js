function isSuperUser() {
    const u = (localStorage.getItem('username') || '').toLowerCase();
    const r = (localStorage.getItem('role') || '').toUpperCase();
    return u === 'fabian.alarcon' || u === 'falarcon' || u === 'admin' || 
           r === 'SUPERUSER' || r === 'SUPER_USER' || r === 'SUPERADMIN' || r === 'ADMIN';
}

// Director Comercial: define tarifas/paquetes, supervisa equipo, ve todo lo comercial
function isDirectorOrSuperUser() {
    if (isSuperUser()) return true;
    const r = (localStorage.getItem('role') || '').toUpperCase();
    return r === 'DIRECTOR' || r === 'DIRECTOR_COMERCIAL' || r === 'DIRECTOR COMERCIAL';
}

// Administrador Tecnico: acceso a Config del sistema y Usuarios, sin modulos comerciales
function isAdminTecnico() {
    if (isSuperUser()) return true;
    const r = (localStorage.getItem('role') || '').toUpperCase();
    return r === 'ADMINISTRATOR' || r === 'ADMIN';
}

// Cualquier privilegiado (Director, Admin Tecnico, Superuser)
function isAdminOrSuperUser() {
    return isSuperUser() || isDirectorOrSuperUser() || isAdminTecnico();
}

// Asesor Comercial (rol USER / asesor): solo sus propios datos
function isAdvisor() {
    return !isSuperUser() && !isDirectorOrSuperUser() && !isAdminTecnico();
}

async function loadCompanyHeaderConfig() {
    try {
        const res = await fetch(`${CMR_API}/config`);
        if (res.ok) {
            const data = await res.json();
            const setVal = (id, val) => {
                const el = document.getElementById(id);
                if (el && val !== undefined && val !== null) el.value = val;
            };
            setVal('cfg-company-name', data.company_name);
            setVal('cfg-company-nit', data.company_nit);
            setVal('cfg-company-phone', data.company_phone);
            setVal('cfg-company-website', data.company_website);
            setVal('cfg-company-email', data.company_email);
            setVal('cfg-company-address', data.company_address);

            // Consultor / Contratista
            setVal('cfg-consultant-name', data.consultant_full_name);
            setVal('cfg-consultant-doc', data.consultant_document);
            setVal('cfg-consultant-profession', data.consultant_profession);
            setVal('cfg-consultant-city', data.consultant_city);

            // Datos Bancarios
            setVal('cfg-bank-name', data.bank_name);
            setVal('cfg-bank-account-type', data.bank_account_type);
            setVal('cfg-bank-account-number', data.bank_account_number);
            setVal('cfg-bank-account-holder', data.bank_account_holder);
            setVal('cfg-bank-account-holder-nit', data.bank_account_holder_nit);

            // Pagos Bre-B
            setVal('cfg-bre-b-key', data.bre_b_key);
            setVal('cfg-bre-b-key-type', data.bre_b_key_type);

            // Firma
            setVal('cfg-signature-text', data.signature_text);
            const sigPrev = document.getElementById('cfg-signature-preview');
            if (sigPrev) {
                if (data.signature_image_b64) {
                    sigPrev.innerHTML = `<img src="${data.signature_image_b64}" style="max-height:42px; max-width:180px; object-fit:contain;" alt="Firma">`;
                } else {
                    sigPrev.innerHTML = '<span style="font-size:0.75rem; color:#64748b;">Sin firma cargada</span>';
                }
            }
        }
    } catch(e) {}
}

async function saveCompanyHeaderConfig() {
    if (!isSuperUser()) return showToast('Acceso denegado: Solo el Superusuario puede modificar datos corporativos.', 'error');
    
    const getVal = id => (document.getElementById(id) ? document.getElementById(id).value.trim() : '');
    
    const payload = {
        company_name: getVal('cfg-company-name'),
        company_nit: getVal('cfg-company-nit'),
        company_phone: getVal('cfg-company-phone'),
        company_website: getVal('cfg-company-website'),
        company_email: getVal('cfg-company-email'),
        company_address: getVal('cfg-company-address'),

        consultant_full_name: getVal('cfg-consultant-name'),
        consultant_document: getVal('cfg-consultant-doc'),
        consultant_profession: getVal('cfg-consultant-profession'),
        consultant_city: getVal('cfg-consultant-city'),

        bank_name: getVal('cfg-bank-name'),
        bank_account_type: getVal('cfg-bank-account-type'),
        bank_account_number: getVal('cfg-bank-account-number'),
        bank_account_holder: getVal('cfg-bank-account-holder'),
        bank_account_holder_nit: getVal('cfg-bank-account-holder-nit'),

        bre_b_key: getVal('cfg-bre-b-key'),
        bre_b_key_type: getVal('cfg-bre-b-key-type'),

        signature_text: getVal('cfg-signature-text')
    };

    try {
        const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
        const res = await fetch(`${CMR_API}/config`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(payload)
        });
        if (res.ok) {
            showToast('Datos de encabezado corporativo guardados exitosamente.', 'success');
            await loadCompanyHeaderConfig();
        } else {
            const err = await res.json();
            showToast(err.detail || err.message || 'Error al guardar datos corporativos.', 'error');
        }
    } catch(e) {
        showToast(e.message, 'error');
    }
}

async function loadAllConditions() {
    const grid = document.getElementById('conditions-grid');
    if (!grid) return;
    grid.innerHTML = '<div style="text-align:center; padding:20px; color:var(--text-muted);">Cargando condiciones comerciales...</div>';
    
    try {
        const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
        const res = await fetch(`${CMR_API}/conditions`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!res.ok) throw new Error('Error al consultar condiciones comerciales.');
        const list = await res.json();
        
        if (!list || list.length === 0) {
            grid.innerHTML = '<div style="text-align:center; padding:20px; color:var(--text-muted);">No se encontraron condiciones comerciales registradas.</div>';
            return;
        }

        grid.innerHTML = list.map(item => `
            <div style="background:var(--bg-secondary); border:1px solid var(--border-color); padding:12px; border-radius:8px;">
                <label style="font-size:0.82rem; font-weight:600; color:var(--text-primary); display:block; margin-bottom:4px;">
                    ${item.label || item.key}
                </label>
                <p style="font-size:0.75rem; color:var(--text-muted); margin:0 0 8px 0;">${item.description || ''}</p>
                <input type="text" data-condition-key="${item.key}" value="${(item.value || '').replace(/"/g, '&quot;')}" style="width:100%; font-size:0.82rem; padding:6px 10px; border:1px solid var(--border-color); border-radius:6px; background:var(--card-bg); color:var(--text-primary);">
            </div>
        `).join('');
    } catch(e) {
        grid.innerHTML = `<div style="text-align:center; padding:20px; color:#f44336;">Error: ${e.message}</div>`;
    }
}

async function saveAllConditions() {
    const inputs = document.querySelectorAll('[data-condition-key]');
    if (!inputs || inputs.length === 0) return showToast('No hay condiciones para guardar.', 'info');
    
    const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
    let successCount = 0;
    
    for (const input of inputs) {
        const key = input.getAttribute('data-condition-key');
        const val = input.value.trim();
        try {
            const res = await fetch(`${CMR_API}/conditions/${key}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ value: val })
            });
            if (res.ok) successCount++;
        } catch(e) {}
    }
    
    showToast(`Condiciones comerciales actualizadas correctamente (${successCount}/${inputs.length}).`, 'success');
}

// Window global exports
window.isSuperUser = isSuperUser;
window.isDirectorOrSuperUser = isDirectorOrSuperUser;
window.isAdminTecnico = isAdminTecnico;
window.isAdminOrSuperUser = isAdminOrSuperUser;
window.isAdvisor = isAdvisor;
window.loadCompanyHeaderConfig = loadCompanyHeaderConfig;
window.saveCompanyHeaderConfig = saveCompanyHeaderConfig;
window.loadAllConditions = loadAllConditions;
window.saveAllConditions = saveAllConditions;


async function uploadCorporateSignatureStamp() {
    const fileInput = document.getElementById('cfg-signature-file');
    if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        return showToast('Selecciona primero la imagen de tu firma (.png o .jpg).', 'error');
    }
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    try {
        const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
        const res = await fetch(`${CMR_API}/config/signature`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${token}` },
            body: formData
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || 'Error al subir la firma.');
        showToast('Estampa de firma guardada. Ahora aparecerá en tus Ofertas, Contratos y Cuentas de Cobro.', 'success');
        await loadCompanyHeaderConfig();
    } catch (e) {
        showToast(e.message, 'error');
    }
}

async function clearCorporateSignatureStamp() {
    try {
        const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
        const res = await fetch(`${CMR_API}/config/signature`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            showToast('Estampa de firma eliminada.', 'info');
            await loadCompanyHeaderConfig();
        }
    } catch (e) {
        showToast(e.message, 'error');
    }
}
