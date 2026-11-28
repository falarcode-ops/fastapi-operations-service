// ─── Interactive Operational Diagnostic (15-Min Call Tool) ───────────────

async function loadDiagnostics() {
    const tbody = document.getElementById('diagnostics-tbody');
    if (!tbody) return;
    tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:24px; color:var(--text-muted);">Cargando diagnósticos...</td></tr>';
    try {
        const res = await fetch(`${CMR_API}/diagnostics`);
        if (!res.ok) throw new Error('Error consultando diagnósticos');
        const rows = await res.json();
        if (!Array.isArray(rows) || rows.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:24px; color:var(--text-muted);">Aún no hay diagnósticos operativos registrados.</td></tr>';
            return;
        }
        tbody.innerHTML = rows.map(d => {
            const score = Number(d.maturity_score || 0);
            const color = score < 45 ? '#ef4444' : (score < 75 ? '#f59e0b' : '#10b981');
            return `
            <tr style="border-bottom:1px solid var(--border-color);">
                <td style="padding:10px 12px; font-weight:700; color:var(--accent-primary);">DIAG-${String(d.id).padStart(3, '0')}</td>
                <td style="padding:10px 12px;">
                    <div style="font-weight:600;">${d.company_name || '—'}</div>
                    <div style="font-size:0.74rem; color:var(--text-muted);">${d.contact_name || ''} · ${d.sector || ''}</div>
                </td>
                <td style="padding:10px 12px; font-weight:700; color:${color};">${score}%</td>
                <td style="padding:10px 12px; font-size:0.78rem;">${d.primary_bottleneck || '—'}</td>
                <td style="padding:10px 12px; font-size:0.78rem; color:#10b981; font-weight:600;">${d.recommended_product || '—'}</td>
                <td style="padding:10px 12px; text-align:center;">
                    <button class="action-icon-btn" onclick="openDiagnosticPDF(${d.id})" title="Descargar Reporte PDF" style="color:#38bdf8;">
                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
                    </button>
                </td>
            </tr>`;
        }).join('');
    } catch (err) {
        console.error(err);
        tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:24px; color:#ef4444;">Error cargando diagnósticos.</td></tr>';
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
        current_tools: document.getElementById('diag-tools').value.trim(),
        notes: document.getElementById('diag-notes').value.trim(),
        scores: {
            procesos: parseInt(document.getElementById('diag-s-procesos').value, 10),
            integracion: parseInt(document.getElementById('diag-s-integracion').value, 10),
            comercial: parseInt(document.getElementById('diag-s-comercial').value, 10),
            operacion: parseInt(document.getElementById('diag-s-operacion').value, 10),
            inventario: parseInt(document.getElementById('diag-s-inventario').value, 10),
            gerencia: parseInt(document.getElementById('diag-s-gerencia').value, 10),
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
