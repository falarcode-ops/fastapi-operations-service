// ──────────────────────────────────────────────────────────
// Company (Customer) CRUD Operations
// ──────────────────────────────────────────────────────────

let compEmployeesList = [];

function openCompanyFormModal(nit = null) {
    const title = document.getElementById('company-modal-title');
    const nitField = document.getElementById('comp-nit-field');
    const nameField = document.getElementById('comp-name-field');
    const commercialNameField = document.getElementById('comp-commercial-name-field');
    const contactNameField = document.getElementById('comp-contact-name-field');
    const contactRoleField = document.getElementById('comp-contact-role-field');
    const phoneField = document.getElementById('comp-phone-field');
    const emailField = document.getElementById('comp-email-field');
    const statusField = document.getElementById('comp-status-field');
    const typeField = document.getElementById('comp-type-field');
    const sectorField = document.getElementById('comp-sector-field');
    const cityField = document.getElementById('comp-city-field');
    const addressField = document.getElementById('comp-address-field');
    const deptoField = document.getElementById('comp-depto-field');
    const userField = document.getElementById('comp-user-field');
    const obsField = document.getElementById('comp-obs-field');

    // Populate employees dropdown (only active employees)
    apiFetch(`${API_BASE}/employees?active_only=true`)
        .then(r => r.json())
        .then(employees => {
            compEmployeesList = employees;
            const activeList = (employees || []).filter(e => e.is_active !== false && e.is_active !== 0);
            userField.innerHTML = '<option value="">-- Sin asignar --</option>';
            activeList.forEach(emp => {
                const opt = document.createElement('option');
                opt.value = emp.username;
                opt.textContent = `${emp.full_name} (${emp.role})`;
                userField.appendChild(opt);
            });


            // If editing
            const modalEl = document.getElementById('company-form-modal');
            if (nit) {
                if (modalEl) modalEl.dataset.originalNit = nit;
                const fillFields = (cust) => {
                    title.innerText = 'Editar Empresa / Cliente';
                    nitField.value = cust.nit || nit;
                    nitField.readOnly = false;
                    nitField.classList.remove('readonly-input');
                    nameField.value = cust.company_name || '';
                    if (commercialNameField) commercialNameField.value = cust.commercial_name || '';
                    if (contactNameField) contactNameField.value = cust.contact_name || '';
                    if (contactRoleField) contactRoleField.value = cust.contact_role || '';
                    if (phoneField) phoneField.value = cust.phone || '';
                    if (emailField) emailField.value = cust.email || '';
                    statusField.value = cust.status || 'PROSPECTO';
                    typeField.value = cust.customer_type || 'JURIDICA';
                    sectorField.value = cust.sector || '';
                    cityField.value = cust.city || '';
                    addressField.value = cust.address || '';
                    deptoField.value = cust.department || '';
                    if (cust.assigned_user) {
                        userField.value = cust.assigned_user;
                        if (!userField.value && activeList) {
                            const found = activeList.find(e => e.username === cust.assigned_user || e.full_name === cust.assigned_user);
                            if (found) userField.value = found.username;
                        }
                    } else {
                        userField.value = '';
                    }
                    obsField.value = cust.observations || '';
                };

                const existingCust = (typeof customersList !== 'undefined' && Array.isArray(customersList))
                    ? customersList.find(c => c.nit === nit)
                    : null;

                if (existingCust) {
                    fillFields(existingCust);
                } else {
                    apiFetch(API_BASE + '/customers/' + encodeURIComponent(nit))
                        .then(r => r.ok ? r.json() : null)
                        .then(data => {
                            if (data) fillFields(data);
                            else fillFields({ nit: nit });
                        })
                        .catch(() => fillFields({ nit: nit }));
                }
            } else {
                if (modalEl) delete modalEl.dataset.originalNit;
                title.innerText = 'Nueva Empresa / Cliente';
                nitField.value = '';
                nitField.readOnly = false;
                nitField.classList.remove('readonly-input');
                nameField.value = '';
                if (commercialNameField) commercialNameField.value = '';
                if (contactNameField) contactNameField.value = '';
                if (contactRoleField) contactRoleField.value = '';
                if (phoneField) phoneField.value = '';
                if (emailField) emailField.value = '';
                statusField.value = 'PROSPECTO';
                typeField.value = 'JURIDICA';
                sectorField.value = '';
                cityField.value = '';
                addressField.value = '';
                deptoField.value = '';
                userField.value = '';
                obsField.value = '';
            }

            // Aplicar restricción de rol en el selector de asignación
            const role = localStorage.getItem('role');
            const currentUsername = localStorage.getItem('username');
            if (role === 'USER') {
                userField.value = currentUsername;
                userField.disabled = true;
            } else {
                userField.disabled = false;
            }
        });

    const modal = document.getElementById('company-form-modal');
    if (modal) {
        modal.style.zIndex = '10005';
        modal.classList.add('active');
    }
}

function closeCompanyFormModal() {
    const modal = document.getElementById('company-form-modal');
    if (modal) {
        modal.classList.remove('active');
    }
}

async function submitCompanyForm(event) {
    event.preventDefault();
    const modalEl = document.getElementById('company-form-modal');
    const originalNit = modalEl ? modalEl.dataset.originalNit : null;
    const isEdit = !!originalNit;
    const nit = document.getElementById('comp-nit-field').value.trim();

    const payload = {
        nit: nit,
        company_name: document.getElementById('comp-name-field').value,
        commercial_name: document.getElementById('comp-commercial-name-field')?.value || null,
        contact_name: document.getElementById('comp-contact-name-field')?.value || null,
        contact_role: document.getElementById('comp-contact-role-field')?.value || null,
        phone: document.getElementById('comp-phone-field')?.value || null,
        email: document.getElementById('comp-email-field')?.value || null,
        status: document.getElementById('comp-status-field').value,
        customer_type: document.getElementById('comp-type-field').value,
        sector: document.getElementById('comp-sector-field').value || null,
        address: document.getElementById('comp-address-field').value || null,
        city: document.getElementById('comp-city-field').value || null,
        department: document.getElementById('comp-depto-field').value || null,
        assigned_user: document.getElementById('comp-user-field').value || null,
        observations: document.getElementById('comp-obs-field').value || null
    };

    const url = isEdit ? `${API_BASE}/customers/${encodeURIComponent(originalNit)}` : `${API_BASE}/customers`;
    const method = isEdit ? 'PUT' : 'POST';

    try {
        const res = await apiFetch(url, {
            method: method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        if (!res.ok) {
            const data = await res.json();
            throw new Error(data.detail || 'Fallo al guardar cliente');
        }

        closeCompanyFormModal();
        if (typeof showToast === 'function') showToast('Ficha del cliente actualizada con éxito', 'success');
        // Refresh local cache and list
        if (typeof loadCustomers === 'function') await loadCustomers();
        
        // If opened from request modal, refresh the request view title and company name
        if (window.currentViewedReq && (window.currentViewedReq.customer_nit === originalNit || window.currentViewedReq.customer_nit === nit)) {
            window.currentViewedReq.customer_nit = nit;
            window.currentViewedReq.company_name = payload.company_name;
            const compTitleEl = document.getElementById('view-req-comp-name');
            if (compTitleEl) compTitleEl.innerText = payload.company_name;
            if (typeof renderRequestsFromCache === 'function') renderRequestsFromCache();
            if (typeof loadRequests === 'function') loadRequests();
        } else if (isEdit && typeof openCustomerModal === 'function') {
            openCustomerModal(nit);
        }
    } catch (e) {
        alert('Error: ' + e.message);
    }
}

async function deleteCustomer(nit) {
    if (!confirm('¿Está seguro de eliminar permanentemente esta empresa y todos sus contactos y gestiones asociadas? Esta acción no se puede deshacer. (Paso 1/2)')) return;
    const secondConfirm = prompt(`Para confirmar la eliminación, escriba el NIT exacto del cliente: "${nit}" (Paso 2/2):`);
    if (secondConfirm !== nit) {
        alert('Eliminación cancelada. El NIT no coincide.');
        return;
    }
    try {
        const res = await apiFetch(`${API_BASE}/customers/${nit}`, { method: 'DELETE' });
        if (!res.ok) throw new Error('Error al eliminar cliente');
        const modal = document.getElementById('customer-modal');
        if (modal && modal.classList.contains('active')) {
            closeCustomerModal();
        }
        await loadCustomers();
    } catch (e) {
        alert(e.message);
    }
}


// ──────────────────────────────────────────────────────────
// Commercial Log (Gestión) CRUD Operations
// ──────────────────────────────────────────────────────────

