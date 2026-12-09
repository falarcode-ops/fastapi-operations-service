// ─────────────────────────────────────────────────────────────────────────────
// COMMERCIAL OFFERS & CONTRACTS MODULE (Coralis CRM)
// ─────────────────────────────────────────────────────────────────────────────

function setOffersPage(page) {
    if (!_offersPagination) _offersPagination = createPaginationState({ pageSize: 30 });
    _offersPagination.currentPage = page;
    renderOffersFromCache();
}
window.setOffersPage = setOffersPage;

function setOffersPageSize(size) {
    if (!_offersPagination) _offersPagination = createPaginationState({ pageSize: 30 });
    _offersPagination.pageSize = size;
    _offersPagination.currentPage = 1;
    renderOffersFromCache();
}
window.setOffersPageSize = setOffersPageSize;

function renderOffersFromCache() {
    const tbody = document.getElementById('offers-tbody');
    if (!tbody) return;

    if (!_offersPagination) {
        _offersPagination = createPaginationState({ pageSize: 30 });
    }

    const filtered = _rawOffersCache || [];
    if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="11" style="text-align:center;padding:30px;color:var(--text-muted);">No hay ofertas. Usa "Crear Oferta Formal" para crear la primera.</td></tr>';
        renderPaginationBar('offers-pagination-bar', _offersPagination, 'setOffersPage', 'setOffersPageSize');
        return;
    }

    const pagedItems = getPagedSlice(filtered, _offersPagination);

    tbody.innerHTML = pagedItems.map(o => {
        const oDateRaw = o.created_at || '';
        const oDate = oDateRaw.substring(0,10);
        const oTime = oDateRaw.length >= 16 ? oDateRaw.substring(11,16) : '';
        return `<tr>
        <td><strong style="font-family:var(--font-heading); color:var(--accent-primary);">${o.offer_number}</strong></td>
        <td style="font-size:0.8rem;">${o.customer_nit}</td>
        <td><span style="font-size:0.78rem; color:var(--accent-primary); font-weight:600;">${o.package_code}</span></td>
        <td style="font-size:0.8rem;">${o.payment_mode}</td>
        <td>${fmtCOP(o.implementation_price)}</td>
        <td>${fmtCOP(o.monthly_price)}</td>
        <td style="font-weight:600; color:#4caf50;">${fmtCOP(o.total_annual_value)}</td>
        <td>${cmrBadge(o.status)}</td>
        <td style="font-size:0.78rem; white-space:nowrap;">
            <div>${oDate}</div>
            ${oTime ? `<div style="color:var(--text-muted); font-size:0.72rem;">${oTime}</div>` : ''}
        </td>
        <td style="font-size:0.78rem;">${o.salesperson||'—'}</td>
        <td>
            <div class="icon-btn-group" style="justify-content:center;">
                <button class="action-icon-btn" onclick="downloadOfferPDF(${o.id}, '${o.offer_number}')" data-tip="Descargar PDF" title="Descargar PDF">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                </button>
                <button class="action-icon-btn" onclick="openDealDocEditor(${o.id}, 'OFFER')" data-tip="Editar Oferta y Documentos" title="Editar Oferta y Documentos" style="color:#38bdf8;">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>
                </button>
                <button class="action-icon-btn" onclick="updateOfferStatus(${o.id})" data-tip="Cambiar estado" title="Cambiar estado">
                    <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
                </button>
            </div>
        </td>
    </tr>`;}).join('');

    renderPaginationBar('offers-pagination-bar', _offersPagination, 'setOffersPage', 'setOffersPageSize');
}

async function loadOffers(nit='') {
    const tbody = document.getElementById('offers-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="11" style="text-align:center;padding:20px;color:var(--text-muted);">Cargando ofertas...</td></tr>';
    try {
        const url = nit ? `${CMR_API}/offers?customer_nit=${encodeURIComponent(nit)}` : `${CMR_API}/offers`;
        const offers = await apiRequest(url);
        _rawOffersCache = offers || [];
        if (_offersPagination) _offersPagination.currentPage = 1;
        renderOffersFromCache();
    } catch(e) {
        tbody.innerHTML = `<tr><td colspan="11" style="color:#f44336;padding:20px;text-align:center;">${e.message}</td></tr>`;
    }
}

function downloadOfferPDF(id, offerNumber) {
    const url = `${CMR_API}/offers/${id}/pdf`;
    const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
    showToast('Consultando documento de Oferta...', 'info');
    fetch(url, { headers: { 'Authorization': `Bearer ${token}` } })
        .then(res => {
            if (!res.ok) throw new Error('Documento de oferta no disponible');
            const contentType = res.headers.get('content-type') || '';
            if (contentType.includes('application/json')) {
                return res.json().then(data => {
                    const alegraUrl = data.alegra_public_url;
                    if (alegraUrl) {
                        window.open(alegraUrl, '_blank');
                        showToast('Abriendo cotización oficial en Alegra...', 'success');
                    } else {
                        showToast('Enlace de Alegra no disponible', 'warning');
                    }
                });
            }
            return res.blob().then(blob => {
                const blobUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.style.display = 'none';
                a.href = blobUrl;
                a.download = `Oferta_Formal_${offerNumber || id}.pdf`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(blobUrl);
                showToast('PDF descargado exitosamente', 'success');
            });
        })
        .catch(e => showToast(e.message, 'error'));
}

async function updateOfferStatus(id) {
    const newStatus = prompt("Ingrese nuevo estado de la oferta (BORRADOR, EMITIDA, ENVIADA, ACEPTADA, RECHAZADA, VENCIDA):", "ACEPTADA");
    if (!newStatus) return;
    try {
        const res = await apiRequest(`${CMR_API}/offers/${id}/status`, 'PUT', { status: newStatus.toUpperCase().trim() });
        showToast(res.message || 'Estado de oferta actualizado.', 'success');
        loadOffers();
    } catch(e) {
        showToast(e.message, 'error');
    }
}

function setContractsPage(page) {
    if (!_contractsPagination) _contractsPagination = createPaginationState({ pageSize: 30 });
    _contractsPagination.currentPage = page;
    renderContractsFromCache();
}
window.setContractsPage = setContractsPage;

function setContractsPageSize(size) {
    if (!_contractsPagination) _contractsPagination = createPaginationState({ pageSize: 30 });
    _contractsPagination.pageSize = size;
    _contractsPagination.currentPage = 1;
    renderContractsFromCache();
}
window.setContractsPageSize = setContractsPageSize;

function renderContractsFromCache() {
    const tbody = document.getElementById('contracts-tbody');
    if (!tbody) return;

    if (!_contractsPagination) {
        _contractsPagination = createPaginationState({ pageSize: 30 });
    }

    const filtered = _rawContractsCache || [];
    if (filtered.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;padding:30px;color:var(--text-muted);">No hay contratos registrados aún.</td></tr>';
        renderPaginationBar('contracts-pagination-bar', _contractsPagination, 'setContractsPage', 'setContractsPageSize');
        return;
    }

    const pagedItems = getPagedSlice(filtered, _contractsPagination);

    tbody.innerHTML = pagedItems.map(c => {
        const startDate = (c.start_date || '').substring(0, 10) || '—';
        const endDate = (c.end_date || '').substring(0, 10) || '—';
        return `<tr>
            <td><strong style="font-family:var(--font-heading); color:var(--accent-primary);">${c.contract_number || '—'}</strong></td>
            <td style="font-size:0.8rem;">${c.customer_nit || '—'}</td>
            <td><span style="font-size:0.78rem; color:var(--accent-primary);">${c.package_code || 'SUITE-PYME-OPS'}</span></td>
            <td style="font-size:0.8rem;">${c.payment_mode || 'MENSUAL'}</td>
            <td style="font-weight:600; color:#4caf50;">${fmtCOP(c.total_contract_value || c.total_value)}</td>
            <td style="font-size:0.78rem;">${startDate}</td>
            <td style="font-size:0.78rem;">${endDate}</td>
            <td>${cmrBadge(c.status || 'BORRADOR')}</td>
            <td style="text-align:center;">
                <div class="icon-btn-group" style="justify-content:center;">
                    <button class="action-icon-btn" onclick="downloadContractPDF(${c.id}, '${c.contract_number}')" data-tip="Descargar Contrato PDF" title="Descargar Contrato PDF">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                    </button>
                    <button class="action-icon-btn" onclick="downloadKickoffPDF(${c.id})" data-tip="Descargar Acta de Inicio PDF" title="Descargar Acta de Inicio PDF" style="color:#a78bfa;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><path d="m9 15 2 2 4-4"/></svg>
                    </button>
                    <button class="action-icon-btn" onclick="downloadNdaPDF(${c.id}, '${c.contract_number}')" data-tip="Descargar Acuerdo NDA PDF" title="Descargar Acuerdo NDA PDF" style="color:#f59e0b;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    </button>
                    <button class="action-icon-btn" onclick="openDealDocEditor(${c.id}, 'CONTRACT')" data-tip="Editar Documentos (Oferta/Contrato/Acta/NDA)" title="Editar Documentos del Convenio" style="color:#38bdf8;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/></svg>
                    </button>
                    <button class="action-icon-btn" onclick="openInvoiceGeneratorModal(${c.id}, '${c.contract_number}', '${c.customer_nit}')" data-tip="Emitir Cuenta de Cobro (Bre-B)" title="Emitir Cuenta de Cobro (Bre-B)" style="color:#10b981;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><rect width="20" height="14" x="2" y="5" rx="2"/><line x1="2" x2="22" y1="10" y2="10"/></svg>
                    </button>
                    <button class="action-icon-btn" onclick="updateContractStatus(${c.id})" data-tip="Cambiar estado" title="Cambiar estado">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg>
                    </button>
                </div>
            </td>
        </tr>`;
    }).join('');

    renderPaginationBar('contracts-pagination-bar', _contractsPagination, 'setContractsPage', 'setContractsPageSize');
}

async function loadContracts(nit='') {
    const tbody = document.getElementById('contracts-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="9" style="text-align:center;padding:20px;color:var(--text-muted);">Cargando contratos...</td></tr>';
    try {
        const url = nit ? `${CMR_API}/contracts?customer_nit=${encodeURIComponent(nit)}` : `${CMR_API}/contracts`;
        const contracts = await apiRequest(url);
        _rawContractsCache = contracts || [];
        if (_contractsPagination) _contractsPagination.currentPage = 1;
        renderContractsFromCache();
    } catch(e) {
        tbody.innerHTML = `<tr><td colspan="9" style="color:#f44336;padding:20px;text-align:center;">${e.message}</td></tr>`;
    }
}


function downloadContractPDF(id, contractNumber) {
    const url = `${CMR_API}/contracts/${id}/pdf`;
    const token = localStorage.getItem('crm_token') || localStorage.getItem('token');
    showToast('Descargando Contrato PDF...', 'info');
    fetch(url, { headers: { 'Authorization': `Bearer ${token}` } })
        .then(res => {
            if (!res.ok) throw new Error('PDF de contrato no disponible');
            return res.blob();
        })
        .then(blob => {
            const blobUrl = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.style.display = 'none';
            a.href = blobUrl;
            a.download = `Contrato_${contractNumber || id}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(blobUrl);
            showToast('Contrato descargado exitosamente', 'success');
        })
        .catch(e => showToast(e.message, 'error'));
}

async function updateContractStatus(id) {
    const newStatus = prompt("Ingrese nuevo estado del contrato (BORRADOR, PENDIENTE_FIRMA, FIRMADO, VIGENTE, FINALIZADO, CANCELADO):", "FIRMADO");
    if (!newStatus) return;
    try {
        const res = await apiRequest(`${CMR_API}/contracts/${id}/status`, 'PUT', { status: newStatus.toUpperCase().trim() });
        showToast(res.message || 'Estado del contrato actualizado.', 'success');
        loadContracts();
    } catch(e) {
        showToast(e.message, 'error');
    }
}


async function openInvoiceGeneratorModal(proposalId, contractNumber, customerNit) {
    const invType = prompt(`Generar Cuenta de Cobro para Contrato ${contractNumber}:\n1. MENSUAL (Canon recurrente $490.000)\n2. SETUP_ANTICIPO (50% anticipo $1.400.000)\n3. SETUP_SALDO (50% contra entrega $1.400.000)\n\nEscriba 1, 2 o 3:`, "1");
    if (!invType) return;

    let typeCode = "MONTHLY";
    if (invType.trim() === "2") typeCode = "SETUP_INITIAL";
    else if (invType.trim() === "3") typeCode = "SETUP_FINAL";

    try {
        const payload = {
            proposal_id: proposalId,
            invoice_type: typeCode
        };
        const res = await fetch(`${CMR_API}/invoices`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const err = await res.json();
            return alert(err.detail || 'Error al emitir cuenta de cobro.');
        }
        const inv = await res.json();
        alert(`Cuenta de Cobro ${inv.invoice_number} generada exitosamente por valor de $${Number(inv.amount).toLocaleString('es-CO')} COP con instrucciones bancarias y Llave Bre-B.`);
        window.open(`${CMR_API}/invoices/${inv.id}/pdf`, '_blank');
    } catch(e) {
        alert('Error al conectar con el servidor: ' + e.message);
    }
}
window.openInvoiceGeneratorModal = openInvoiceGeneratorModal;


function downloadKickoffPDF(id) {
    window.open(`${CMR_API}/contracts/${id}/kickoff-pdf`, '_blank');
}

function downloadNdaPDF(id, contractNumber) {
    window.open(`${CMR_API}/contracts/${id}/nda-pdf`, '_blank');
}
window.downloadNdaPDF = downloadNdaPDF;
