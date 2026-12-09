// ─── Diagnóstico Operativo: listado, mapa de flujo de procesos y envío ───────

let _diagNodes = [];

function renderDiagnosticFlowBuilder() {
    const listEl = document.getElementById('diag-nodes-list');
    if (!listEl) return;

    if (!_diagNodes.length) {
        listEl.innerHTML = '<div style="font-size:0.76rem; color:var(--text-muted);">Seleccione el rubro de la empresa para cargar el mapa de procesos sugerido. Luego podrá ajustar cada paso.</div>';
    } else {
        listEl.innerHTML = _diagNodes.map((n, idx) => `
        <div style="display:grid; grid-template-columns:1.2fr 1fr 0.85fr 1.4fr 32px; gap:6px; align-items:center; margin-bottom:6px;">
            <input type="text" value="${diagEsc(n.name)}" oninput="updateDiagNode(${idx}, 'name', this.value)" placeholder="Paso del proceso" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.76rem;">
            <input type="text" value="${diagEsc(n.tool)}" oninput="updateDiagNode(${idx}, 'tool', this.value)" placeholder="Con qué lo hacen hoy" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.76rem;">
            <select onchange="updateDiagNode(${idx}, 'status', this.value)" style="padding:5px 6px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:var(--text-primary); font-size:0.75rem;">
                <option value="FLUIDO" ${n.status === 'FLUIDO' ? 'selected' : ''}>🟢 Fluido</option>
                <option value="FRICCION" ${n.status === 'FRICCION' ? 'selected' : ''}>🟡 Fricción</option>
                <option value="CRITICO" ${n.status === 'CRITICO' ? 'selected' : ''}>🔴 Crítico</option>
            </select>
            <input type="text" value="${diagEsc(n.solution)}" oninput="updateDiagNode(${idx}, 'solution', this.value)" placeholder="Solución ARQUEM" style="padding:5px 8px; border-radius:5px; border:1px solid var(--border-color); background:var(--bg-primary); color:#10b981; font-size:0.76rem; font-weight:600;">
            <button type="button" onclick="removeDiagNode(${idx})" title="Quitar paso" style="background:none; border:1px solid rgba(239,68,68,0.3); color:#f87171; border-radius:5px; height:28px; cursor:pointer;">×</button>
        </div>`).join('');
    }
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
                <div style="font-weight:700; color:#f1f5f9; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">${diagEsc(n.name) || 'Paso'}</div>
                <div style="color:#94a3b8; font-size:0.68rem;">Hoy: ${diagEsc(n.tool) || 'Manual'}</div>
                <div style="color:${st.text}; font-weight:700; font-size:0.66rem; margin-top:2px;">${st.label}</div>
                <div style="color:#10b981; font-weight:600; font-size:0.68rem; margin-top:2px;">→ ${diagEsc(n.solution) || 'Módulo ARQUEM'}</div>
            </div>${arrow}`;
    }).join('');
}

function updateDiagNode(idx, field, val) {
    if (_diagNodes[idx]) {
        _diagNodes[idx][field] = val;
        if (field === 'tool') _diagNodes[idx]._manualTool = true;
        if (field === 'status') _diagNodes[idx]._manualStatus = true;
        renderDiagnosticFlowPreview();
    }
}

function syncAutoDiagNodes() {
    if (!_diagNodes.length) return;
    const tools = Array.from(document.querySelectorAll('input[name="diag-tools-chk"]:checked')).map(c => c.value.toLowerCase()).join(', ');
    const hasPapel = tools.includes('papel'), hasChat = tools.includes('chat');
    const hasExcel = tools.includes('cálculo') || tools.includes('excel'), hasConta = tools.includes('contable');
    const areaVal = {};
    (_diagCurrentSector?.questions || []).forEach(q => {
        const ck = document.querySelector(`input[name="dq_${q.id}"]:checked`);
        if (ck) areaVal[(q.area || '').toLowerCase()] = parseInt(ck.value, 10);
    });
    const pickTool = nl => {
        if (/campo|operac|obra|registro|manten|ruta/.test(nl)) return (hasPapel || hasChat) ? 'Papel / Chat' : (hasExcel ? 'Excel / Manual' : 'Manual');
        if (/factur|recaud|cobro|concil|carter/.test(nl)) return (hasConta && hasExcel) ? 'Contable + Excel' : (hasConta ? 'Soft. Contable' : (hasExcel ? 'Excel / Chat' : 'Manual / Chat'));
        if (/material|invent|insum|repuest|bodega/.test(nl)) return (hasExcel && hasPapel) ? 'Excel / Papel' : (hasExcel ? 'Hoja de cálculo' : 'Papel / Manual');
        if (/direc|gerenc|junta/.test(nl)) return hasExcel ? 'Excel / Reportes' : (hasConta ? 'Contable / Manual' : 'Cierre manual');
        return (hasChat && hasExcel) ? 'Chat / Excel' : (hasChat ? 'WhatsApp / Chat' : (hasExcel ? 'Hoja de cálculo' : 'Manual'));
    };
    const areaMap = [[/campo|operac|registro/, 'operación'], [/material|invent|insum|repuest/, 'abastecimiento'], [/direc|gerenc|junta/, 'dirección'], [/recaud|concil/, 'recaudo'], [/factur|cobro/, 'cobro recurrente'], [/carter|padrón/, 'cartera'], [/cotiz|captac|comerc/, 'comercial']];
    let changed = false;
    _diagNodes.forEach(n => {
        const nl = (n.name || '').toLowerCase();
        if (!n._manualTool) { n.tool = pickTool(nl); changed = true; }
        if (!n._manualStatus) {
            const match = areaMap.find(([re, ar]) => re.test(nl) && ar in areaVal);
            if (match) { const v = areaVal[match[1]]; n.status = v === 0 ? 'CRITICO' : (v === 2 ? 'FLUIDO' : 'FRICCION'); changed = true; }
        }
    });
    if (changed) renderDiagnosticFlowBuilder();
}

function addDiagNode() {
    _diagNodes.push({ name: `${_diagNodes.length + 1}. Proceso`, tool: 'Por definir', status: 'FRICCION', solution: 'Módulo ARQUEM' });
    renderDiagnosticFlowBuilder();
}

function removeDiagNode(idx) {
    _diagNodes.splice(idx, 1);
    renderDiagnosticFlowBuilder();
}

async function loadDiagnostics() {
    if (typeof initDiagnosticForm === 'function') await initDiagnosticForm();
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
            const chaos = s._total_chaos_cost_month != null ? Number(s._total_chaos_cost_month) : ((hrs * 4 * hrCost) + leak);
            const chaosTxt = `$${Math.round(chaos).toLocaleString('es-CO')}/mes`;
            return `
            <tr style="border-bottom:1px solid var(--border-color);">
                <td style="padding:10px 12px; font-weight:700; color:var(--accent-primary);">DIAG-${String(d.id).padStart(3, '0')}</td>
                <td style="padding:10px 12px;">
                    <div style="font-weight:600;">${diagEsc(d.company_name) || '—'}</div>
                    <div style="font-size:0.74rem; color:var(--text-muted);">${diagEsc(d.contact_name)} · ${diagEsc(d.sector)}</div>
                </td>
                <td style="padding:10px 12px; font-weight:700; color:${color};">${score}%</td>
                <td style="padding:10px 12px; font-weight:700; color:#f87171; font-size:0.8rem;">${chaosTxt}</td>
                <td style="padding:10px 12px; font-size:0.76rem;">${diagEsc(d.primary_bottleneck) || '—'}</td>
                <td style="padding:10px 12px; font-size:0.76rem; color:#10b981; font-weight:600;">${diagEsc(d.recommended_product) || '—'}</td>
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
    const payload = collectDiagnosticForm();
    if (!payload) return;
    payload.process_nodes = _diagNodes.map(({ name, tool, status, solution }) => ({ name, tool, status, solution }));
    payload.notes = (document.getElementById('diag-notes')?.value || '').trim();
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
        resetDiagnosticForm();
        await loadDiagnostics();
        openDiagnosticPDF(created.id);
    } catch (err) {
        alert('Error de conexión al guardar diagnóstico.');
    }
}

function openDiagnosticPDF(id) {
    window.open(`${CMR_API}/diagnostics/${id}/pdf`, '_blank');
}
