// ─── Executive Operational Diagnostic, ROI & Process Flow Mapper ───────────

const DEFAULT_DIAG_NODES = [
    { name: '1. Captación', tool: 'Chats / Ads', status: 'FRICCION', solution: 'Conector CRM + Captura Auto' },
    { name: '2. Cotización', tool: 'Hojas / PDF', status: 'FRICCION', solution: 'Generador Ofertas 1-Clic' },
    { name: '3. Operación', tool: 'Papel / Chat', status: 'CRITICO', solution: 'Módulo Campo / PWA Offline' },
    { name: '4. Inventario', tool: 'Hoja cálculo', status: 'CRITICO', solution: 'Control Stock y Compras' },
    { name: '5. Facturación', tool: 'Soft. Contable', status: 'FRICCION', solution: 'Integración API Contable' },
    { name: '6. Gerencia', tool: 'Manual / Mes', status: 'CRITICO', solution: 'Cabina Gerencial en Vivo' }
];

let _diagNodes = DEFAULT_DIAG_NODES.map(n => ({ ...n }));

function renderDiagnosticFlowBuilder() {
    const listEl = document.getElementById('diag-nodes-list');
    const previewEl = document.getElementById('diag-flow-preview');
    if (!listEl || !previewEl) return;

    listEl.innerHTML = _diagNodes.map((n, idx) => `
        <div style="display:grid; grid-template-columns:1.2fr 1fr 0.85fr 1.4fr 32px; gap:6px; align-items:center; margin-bottom:6px;">
            <input type="text" value="${n.name}" oninput="updateDiagNode(${idx}, 'name', this.value)" placeholder="Nodo (ej. 1. Captación)" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.76rem;">
            <input type="text" value="${n.tool}" oninput="updateDiagNode(${idx}, 'tool', this.value)" placeholder="Herramienta hoy" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.76rem;">
            <select onchange="updateDiagNode(${idx}, 'status', this.value)" style="padding:5px 6px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.75rem;">
                <option value="FLUIDO" ${n.status === 'FLUIDO' ? 'selected' : ''}>🟢 Fluido</option>
                <option value="FRICCION" ${n.status === 'FRICCION' ? 'selected' : ''}>🟡 Fricción</option>
                <option value="CRITICO" ${n.status === 'CRITICO' ? 'selected' : ''}>🔴 Crítico</option>
            </select>
            <input type="text" value="${n.solution}" oninput="updateDiagNode(${idx}, 'solution', this.value)" placeholder="Solución ARQUEM" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:#10b981; font-size:0.76rem; font-weight:600;">
            <button type="button" onclick="removeDiagNode(${idx})" title="Quitar nodo" style="background:none; border:1px solid rgba(239,68,68,0.3); color:#f87171; border-radius:5px; height:28px; cursor:pointer;">×</button>
        </div>
    `).join('');

    renderDiagnosticFlowPreview();
}

function renderDiagnosticFlowPreview() {
    const previewEl = document.getElementById('diag-flow-preview');
    if (!previewEl) return;
    const palette = {
        FLUIDO: { bg: 'rgba(16,185,129,0.12)', border: '#10b981', text: '#34d399', label: 'FLUIDO' },
        FRICCION: { bg: 'rgba(245,158,11,0.12)', border: '#f59e0b', text: '#fbbf24', label: 'FRICCIÓN' },
        CRITICO: { bg: 'rgba(239,68,68,0.14)', border: '#ef4444', text: '#f87171', label: 'CRÍTICO' }
    };
    previewEl.innerHTML = _diagNodes.map((n, idx) => {
        const st = palette[n.status] || palette.FRICCION;
        const arrow = idx < _diagNodes.length - 1 ? '<span style="color:#64748b; font-weight:700; font-size:1rem; padding:0 2px;">➔</span>' : '';
        return `
            <div style="min-width:138px; max-width:168px; padding:7px 9px; border-radius:8px; background:${st.bg}; border:1px solid ${st.border}; font-size:0.72rem;">
                <div style="font-weight:700; color:#f1f5f9; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${n.name || 'Nodo'}</div>
                <div style="color:#94a3b8; font-size:0.68rem;">Hoy: ${n.tool || 'Manual'}</div>
                <div style="color:${st.text}; font-weight:700; font-size:0.66rem; margin-top:2px;">${st.label}</div>
                <div style="color:#10b981; font-weight:600; font-size:0.68rem; margin-top:2px;">→ ${n.solution || 'Módulo ARQUEM'}</div>
            </div>${arrow}`;
    }).join('');
}

function updateDiagNode(idx, field, val) {
    if (_diagNodes[idx]) {
        _diagNodes[idx][field] = val;
        renderDiagnosticFlowPreview();
    }
}

function addDiagNode() {
    _diagNodes.push({ name: `${_diagNodes.length + 1}. Proceso`, tool: 'Manual', status: 'FRICCION', solution: 'Módulo ARQUEM' });
    renderDiagnosticFlowBuilder();
}

function removeDiagNode(idx) {
    if (_diagNodes.length <= 1) return;
    _diagNodes.splice(idx, 1);
    renderDiagnosticFlowBuilder();
}

async function loadDiagnostics() {
    renderDiagnosticFlowBuilder();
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
            const chaosTxt = `$${Math.round((hrs * 4 * hrCost) + leak).toLocaleString('es-CO')}/mes`;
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
        process_nodes: _diagNodes.map(n => ({ ...n })),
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
        _diagNodes = DEFAULT_DIAG_NODES.map(n => ({ ...n }));
        await loadDiagnostics();
        openDiagnosticPDF(created.id);
    } catch (err) {
        alert('Error de conexión al guardar diagnóstico.');
    }
}

function openDiagnosticPDF(id) {
    window.open(`${CMR_API}/diagnostics/${id}/pdf`, '_blank');
}
