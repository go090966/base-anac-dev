/**
 * Wayback Machine API - Frontend JavaScript
 */

document.addEventListener('DOMContentLoaded', function() {
    // Check API health on load
    checkAPIHealth();

    // Show/hide date field for availability "near" method
    const methodSelect = document.getElementById('availability-method');
    if (methodSelect) {
        methodSelect.addEventListener('change', function() {
            const dateRow = document.getElementById('availability-date-row');
            if (dateRow) {
                dateRow.style.display = this.value === 'near' ? 'flex' : 'none';
            }
        });
    }

    // Form handlers
    setupForm('availability-form', handleAvailability);
    setupForm('save-form', handleSave);
    setupForm('cdx-form', handleCDX);
    setupForm('pdf-form', handlePDF);
});

function setupForm(formId, handler) {
    const form = document.getElementById(formId);
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            handler();
        });
    }
}

// ==================== API Health ====================

async function checkAPIHealth() {
    const statusDiv = document.getElementById('api-status');
    if (!statusDiv) return;

    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        if (data.status === 'healthy') {
            statusDiv.innerHTML = `
                <span class="status-badge status-healthy">
                    <i class="fas fa-check-circle"></i> API Online
                </span>
                <small class="text-muted ms-2">v${data.version} | 
                Operazioni: ${data.supported_operations.join(', ')}</small>`;
        } else {
            statusDiv.innerHTML = `
                <span class="status-badge status-unhealthy">
                    <i class="fas fa-times-circle"></i> API con problemi
                </span>`;
        }
    } catch (err) {
        statusDiv.innerHTML = `
            <span class="status-badge status-unhealthy">
                <i class="fas fa-times-circle"></i> API Non Raggiungibile
            </span>`;
    }
}

// ==================== API Calls ====================

async function callAPI(operation, url, parameters) {
    showLoading(`Esecuzione ${operation}...`);
    try {
        const response = await fetch('/api/wayback', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ operation, url, parameters })
        });
        const data = await response.json();
        hideLoading();
        return data;
    } catch (err) {
        hideLoading();
        return { success: false, error: { message: err.message } };
    }
}

// ==================== Availability ====================

async function handleAvailability() {
    const url = document.getElementById('availability-url').value;
    const method = document.getElementById('availability-method').value;
    const date = document.getElementById('availability-date').value;

    const params = { method };
    if (method === 'near' && date) {
        params.date = date;
    }

    const result = await callAPI('availability', url, params);
    const div = document.getElementById('availability-results');

    if (result.success && result.data && result.data.found) {
        const a = result.data.archive;
        div.innerHTML = `
            <div class="alert alert-success">
                <h6><i class="fas fa-check-circle"></i> Archivio Trovato</h6>
                <p><strong>URL Archivio:</strong> <a href="${a.url}" target="_blank" class="archive-link">${a.url}</a></p>
                <p><strong>Data:</strong> ${a.formatted_date || a.timestamp}</p>
                <p><strong>Tempo:</strong> ${result.execution_time}s</p>
            </div>`;
    } else if (result.success) {
        div.innerHTML = `
            <div class="alert alert-warning">
                <i class="fas fa-info-circle"></i> Nessun archivio trovato per questo URL.
            </div>`;
    } else {
        div.innerHTML = renderError(result);
    }
}

// ==================== Save ====================

async function handleSave() {
    const url = document.getElementById('save-url').value;
    const captureAll = document.getElementById('save-capture-all').checked;
    const captureOutlinks = document.getElementById('save-capture-outlinks').checked;

    const result = await callAPI('save', url, {
        capture_all: captureAll,
        capture_outlinks: captureOutlinks
    });
    const div = document.getElementById('save-results');

    if (result.success && result.data && result.data.saved) {
        const a = result.data.archive;
        div.innerHTML = `
            <div class="alert alert-success">
                <h6><i class="fas fa-check-circle"></i> Pagina Salvata</h6>
                <p><strong>URL Archivio:</strong> <a href="${a.url}" target="_blank" class="archive-link">${a.url}</a></p>
                <p><strong>Data:</strong> ${a.formatted_date || a.timestamp}</p>
                <p><strong>Cache:</strong> ${a.cached_save ? 'Sì' : 'No'}</p>
                <p><strong>Tempo:</strong> ${result.execution_time}s</p>
            </div>`;
    } else {
        div.innerHTML = renderError(result);
    }
}

// ==================== CDX ====================

async function handleCDX() {
    const url = document.getElementById('cdx-url').value;
    const limit = parseInt(document.getElementById('cdx-limit').value) || 100;
    const matchType = document.getElementById('cdx-match-type').value;
    const startDate = document.getElementById('cdx-start-date').value;
    const endDate = document.getElementById('cdx-end-date').value;
    const collapse = document.getElementById('cdx-collapse').value;

    // Collect status code filters
    const statusSelect = document.getElementById('cdx-status-filter');
    const filters = [];
    if (statusSelect) {
        for (const opt of statusSelect.selectedOptions) {
            filters.push(`statuscode:${opt.value}`);
        }
    }

    const params = { limit, match_type: matchType };
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;
    if (collapse) params.collapse = collapse;
    if (filters.length > 0) params.filters = filters;

    const result = await callAPI('cdx', url, params);
    const div = document.getElementById('cdx-results');

    if (result.success && result.data) {
        const count = result.data.count || 0;
        const snapshots = result.data.snapshots || [];

        let html = `
            <div class="alert alert-info">
                <strong>${count}</strong> snapshot trovati in ${result.execution_time}s
            </div>`;

        if (snapshots.length > 0) {
            html += `
            <div class="table-responsive">
                <table class="table table-sm table-striped">
                    <thead>
                        <tr>
                            <th>Data</th>
                            <th>URL</th>
                            <th>MIME</th>
                            <th>Status</th>
                            <th>Dimensione</th>
                            <th>Azioni</th>
                        </tr>
                    </thead>
                    <tbody>`;

            for (const s of snapshots) {
                html += `
                        <tr class="snapshot-row">
                            <td><small>${s.formatted_date || s.timestamp}</small></td>
                            <td><small class="text-truncate d-inline-block" style="max-width:200px">${s.url}</small></td>
                            <td><small>${s.mimetype || '-'}</small></td>
                            <td><span class="badge bg-${s.status_code == '200' ? 'success' : 'secondary'}">${s.status_code}</span></td>
                            <td><small>${s.size_human || '-'}</small></td>
                            <td><a href="${s.archive_url}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="fas fa-external-link-alt"></i></a></td>
                        </tr>`;
            }

            html += `</tbody></table></div>`;
        }

        div.innerHTML = html;
    } else {
        div.innerHTML = renderError(result);
    }
}

// ==================== PDF Scan ====================

async function handlePDF() {
    const url = document.getElementById('pdf-url').value;
    const limit = parseInt(document.getElementById('pdf-limit').value) || 50;
    const startDate = document.getElementById('pdf-start-date').value;
    const endDate = document.getElementById('pdf-end-date').value;
    const scanMode = document.getElementById('pdf-scan-mode').value;

    const params = { limit, scan_mode: scanMode };
    if (startDate) params.start_date = startDate;
    if (endDate) params.end_date = endDate;

    const result = await callAPI('pdf_scan', url, params);
    const div = document.getElementById('pdf-results');

    if (result.success && result.data) {
        const count = result.data.count || 0;
        const files = result.data.pdf_files || [];

        let html = `
            <div class="alert alert-info">
                <strong>${count}</strong> PDF trovati in ${result.execution_time}s
            </div>`;

        if (files.length > 0) {
            html += `<div class="list-group">`;
            for (const f of files) {
                html += `
                <a href="${f.archive_url}" target="_blank" class="list-group-item list-group-item-action">
                    <div class="d-flex justify-content-between align-items-center">
                        <div>
                            <i class="fas fa-file-pdf text-danger"></i>
                            <strong>${f.filename || 'PDF'}</strong>
                            <br><small class="text-muted">${f.url || ''}</small>
                        </div>
                        <div class="text-end">
                            <small>${f.date || f.timestamp || ''}</small><br>
                            <small class="text-muted">${f.size_human || ''}</small>
                        </div>
                    </div>
                </a>`;
            }
            html += `</div>`;
        }

        div.innerHTML = html;
    } else {
        div.innerHTML = renderError(result);
    }
}

// ==================== Helpers ====================

function renderError(result) {
    const msg = (result.error && result.error.message) || 'Errore sconosciuto';
    return `
        <div class="alert alert-danger">
            <i class="fas fa-exclamation-triangle"></i> <strong>Errore:</strong> ${msg}
        </div>`;
}

function showLoading(message) {
    const msgEl = document.getElementById('loading-message');
    if (msgEl) msgEl.textContent = message || 'Elaborazione in corso...';

    const modal = document.getElementById('loadingModal');
    if (modal) {
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    }
}

function hideLoading() {
    const modal = document.getElementById('loadingModal');
    if (modal) {
        const bsModal = bootstrap.Modal.getInstance(modal);
        if (bsModal) bsModal.hide();
    }
}
