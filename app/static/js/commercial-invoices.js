// ─── Commercial Invoices Tab (Cuentas de Cobro) ───────────────────────────

async function loadInvoices() {
    const tbody = document.getElementById('invoices-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:var(--text-muted);">Cargando cuentas de cobro...</td></tr>';

    try {
        const res = await fetch(`${CMR_API}/invoices`);
        if (!res.ok) throw new Error('Error consultando cuentas de cobro');
        const rows = await res.json();

        if (!Array.isArray(rows) || rows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:30px; color:var(--text-muted);">No hay cuentas de cobro emitidas aún.</td></tr>';
            return;
        }

        tbody.innerHTML = rows.map(inv => {
            const status = (inv.status || 'EMITIDA').toUpperCase();
            const isPaid = status === 'PAGADA';
            const badgeStyle = isPaid
                ? 'background:rgba(16,185,129,0.16); color:#10b981; border:1px solid rgba(16,185,129,0.35);'
                : 'background:rgba(245,158,11,0.16); color:#f59e0b; border:1px solid rgba(245,158,11,0.35);';
            const nextStatus = isPaid ? 'EMITIDA' : 'PAGADA';
            const toggleLabel = isPaid ? 'Marcar como Emitida' : 'Marcar como Pagada';
            const amountTxt = typeof fmtCOP === 'function' ? fmtCOP(inv.amount) : `$${Number(inv.amount || 0).toLocaleString('es-CO')}`;

            return `
            <tr style="border-bottom: 1px solid var(--border-color);">
                <td style="padding:10px 14px; font-weight:700; color:var(--accent-primary);">${inv.invoice_number || ('CC-' + inv.id)}</td>
                <td style="padding:10px 14px; font-size:0.8rem;">${inv.customer_nit || '—'}</td>
                <td style="padding:10px 14px; font-size:0.8rem; max-width:340px;">
                    <div style="font-weight:500;">${inv.concept || '—'}</div>
                    <div style="font-size:0.73rem; color:var(--text-muted);">${inv.period_label || ''}</div>
                </td>
                <td style="padding:10px 14px; font-weight:700; color:#10b981;">${amountTxt}</td>
                <td style="padding:10px 14px; font-size:0.78rem;">
                    <div>Exp: ${(inv.issue_date || '').slice(0, 10)}</div>
                    <div style="color:var(--text-muted);">Vence: ${(inv.due_date || '').slice(0, 10)}</div>
                </td>
                <td style="padding:10px 14px;">
                    <span style="padding:3px 9px; border-radius:999px; font-size:0.72rem; font-weight:700; ${badgeStyle}">${status}</span>
                </td>
                <td style="padding:10px 14px; text-align:center;">
                    <div class="icon-btn-group" style="justify-content:center;">
                        <button class="action-icon-btn" onclick="openInvoicePDF(${inv.id})" data-tip="Descargar Cuenta de Cobro PDF" title="Descargar Cuenta de Cobro PDF" style="color:#38bdf8;">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                        </button>
                        <button class="action-icon-btn" onclick="toggleInvoiceStatus(${inv.id}, '${nextStatus}')" data-tip="${toggleLabel}" title="${toggleLabel}" style="color:${isPaid ? '#f59e0b' : '#10b981'};">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>
                        </button>
                        ${!isPaid ? `<button class="action-icon-btn" onclick="deleteInvoiceRecord(${inv.id}, '${inv.invoice_number || ('CC-' + inv.id)}')" data-tip="Eliminar Cuenta de Cobro" title="Eliminar Cuenta de Cobro" style="color:#f87171;">
                            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>
                        </button>` : ''}
                    </div>
                </td>
            </tr>`;
        }).join('');
    } catch (err) {
        console.error('Error cargando cuentas de cobro:', err);
        tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:#ef4444;">Error cargando cuentas de cobro.</td></tr>';
    }
}

function openInvoicePDF(id) {
    window.open(`${CMR_API}/invoices/${id}/pdf`, '_blank');
}

async function toggleInvoiceStatus(id, newStatus) {
    if (!confirm(`¿Confirmar cambio de estado de la Cuenta de Cobro a ${newStatus}?`)) return;
    try {
        const res = await fetch(`${CMR_API}/invoices/${id}/status`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ status: newStatus })
        });
        if (!res.ok) throw new Error('No se pudo actualizar el estado');
        await loadInvoices();
    } catch (err) {
        alert(err.message || 'Error al actualizar estado.');
    }
}

async function deleteInvoiceRecord(id, invNum) {
    if (!confirm(`¿Eliminar definitivamente la Cuenta de Cobro ${invNum}?`)) return;
    try {
        const res = await fetch(`${CMR_API}/invoices/${id}`, { method: 'DELETE' });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || 'No se pudo eliminar la cuenta de cobro');
        if (typeof showToast === 'function') showToast(`Cuenta ${invNum} eliminada`, 'success');
        await loadInvoices();
    } catch (err) {
        alert(err.message || 'Error al eliminar cuenta de cobro.');
    }
}
