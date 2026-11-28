// ─── Executive Operational Diagnostic & ROI Calculator (15-Min Call) ─────

async function loadDiagnostics() {
    const tbody = document.getElementById('diagnostics-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:var(--text-muted);">Cargando diagnósticos...</td></tr>';
    try {
        const res = await fetch(`${CMR_API}/diagnostics`);
        if (!res.ok) throw new Error('Error consultando diagnósticos');
        const rows = await res.json();
        if (!Array.isArray(rows) || rows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:var(--text-muted);">Aún no hay diagnósticos operativos registrados.</td></tr>';
            return;
        }
        tbody.innerHTML = rows.map(d => {
            const score = Number(d.maturity_score || 0);
            const color = score < 45 ? '#ef4444' : (score < 75 ? '#f59e0b' : '#10b981');
            const s = d.scores_json || {};
            const hrs = Number(d.manual_hours_week || 0);
            const hrCost = Number(s._hourly_cost_cop || 18000);
            const leak = Number(s._monthly_leak_cop || 0);
            const chaosMo = (hrs * 4 * hrCost) + leak;
            const chaosTxt = `$${Math.round(chaosMo).toLocaleString('es-CO')}/mes`;
            return `
            <tr style="border-bottom:1px solid var(--border-color);">
                <td style="padding:10px 12px; font-weight:700; color:var(--accent-primary);">DIAG-${String(d.id).padStart(3, '0')}</td>
                <td style="padding:10px 12px;">
                    <div style="font-weight:600;">${d.company_name || '—'}</div>
                    <div style="font-size:0.74rem; color:var(--text-muted);">${d.contact_name || ''} · ${d.sector || ''}</div>
                </td>
                <td style="padding:10px 12px; font-weight:700; color:${color};">${score}%</td>
                <td style="padding:10px 12px; font-weight:700; color:#f87171; font-size:0.8rem;">${chaosTxt}</td>
                <td style="padding:10px 12px; font-size:0.76rem;">${d.primary_bottleneck || '—'}</td>
                <td style="padding:10px 12px; font-size:0.76rem; color:#10b981; font-weight:600;">${d.recommended_product || '—'}</td>
                <td style="padding:10px 12px; text-align:center;">
                    <button class="action-icon-btn" onclick="openDiagnosticPDF(${d.id})" title="Descargar Reporte PDF Ejecutivo" style="color:#38bdf8;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                    </button>
                </td>
            </tr>`;
        }).join('');
    } catch (err) {
        console.error(err);
        tbody.innerHTML = '<tr><td colspan="7" style="text-align:center; padding:24px; color:#ef4444;">Error cargando diagnósticos.</td></tr>';
    }
}

async function submitOperationalDiagnostic(event) {
    event.preventDefault();
    const payload = {
        company_name: document.getElementById('diag-company').value.trim(),
        contact_name: document.getElementById('diag-contact').value.trim(),
        sector: document.getElementById('diag-sector').value,
        employees_range: document.getElementById('diag-employees').value,
        manual_hours_week: parseFloat(document.getElementById('diag-hours').value || '0'),
        hourly_cost_cop: parseFloat(document.getElementById('diag-hr-cost').value || '18000'),
        monthly_leak_cop: parseFloat(document.getElementById('diag-leak').value || '0'),
        current_tools: document.getElementById('diag-tools').value.trim(),
        notes: document.getElementById('diag-notes').value.trim(),
        scores: {
            q_doble_dig: parseInt(document.getElementById('diag-q-doble').value, 10),
            q_cotizaciones: parseInt(document.getElementById('diag-q-cotiz').value, 10),
            q_cartera: parseInt(document.getElementById('diag-q-cartera').value, 10),
            q_campo: parseInt(document.getElementById('diag-q-campo').value, 10),
            q_inventario: parseInt(document.getElementById('diag-q-inv').value, 10),
            q_gerencia: parseInt(document.getElementById('diag-q-gerencia').value, 10),
            q_procesos: parseInt(document.getElementById('diag-q-proc').value, 10),
            q_pagos: parseInt(document.getElementById('diag-q-pagos').value, 10),
        }
    };
    try {
        const res = await fetch(`${CMR_API}/diagnostics`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        if (!res.ok) {
            const err = await res.json();
            return alert(err.detail || 'Error al guardar diagnóstico.');
        }
        const created = await res.json();
        document.getElementById('diagnostic-form').reset();
        await loadDiagnostics();
        openDiagnosticPDF(created.id);
    } catch (err) {
        alert('Error de conexión al guardar diagnóstico.');
    }
}

function openDiagnosticPDF(id) {
    window.open(`${CMR_API}/diagnostics/${id}/pdf`, '_blank');
}
