async function bootstrapApp() {
    const paSearchInput = document.getElementById('pa-search');
    const searchResults = document.getElementById('search-results');
    const paInfoCard = document.getElementById('pa-info-card');
    
    // PA Info Elements
    const paNameEl = document.getElementById('pa-name');
    const paAddressEl = document.getElementById('pa-address');
    const paPecEl = document.getElementById('pa-pec');
    const paWebsiteEl = document.getElementById('pa-website');
    const paTypeEl = document.getElementById('pa-type');

    // Sync UI
    const syncIndicator = document.getElementById('sync-indicator');
    const refreshSyncBtn = document.getElementById('refresh-sync-btn');

    const treeContainer = document.getElementById('tree-container');
    const loadingSpinner = document.getElementById('loading-spinner');
    const treeRefreshBtn = document.getElementById('tree-refresh-btn');
    const treeUpdatedBadge = document.getElementById('tree-updated-badge');
    const crawlConfirmModalEl = document.getElementById('crawlConfirmModal');
    const crawlConfirmBtn = document.getElementById('crawlConfirmBtn');
    const crawlConfirmContext = document.getElementById('crawlConfirmContext');
    const previewContainer = document.getElementById('preview-container');
    const fileListView = document.getElementById('file-list-view');
    const previewTitle = document.getElementById('preview-title');
    const openExternalBtn = document.getElementById('open-external');
    const metadataFooter = document.getElementById('metadata-footer');
    const bilanciMenu = document.getElementById('menu-analisi-bilanci');
    const allFilesBtn = document.getElementById('all-files-btn');
    const incongruenceBanner = document.getElementById('incongruence-banner');
    const incongruenceText = document.getElementById('incongruence-text');
    const incongruenceShowFiles = document.getElementById('incongruence-show-files');
    const incongruenceDismiss = document.getElementById('incongruence-dismiss');
    
    // Export UI
    const exportMenuBtn = document.getElementById('exportMenuBtn');
    const exportCsvBtn = document.getElementById('export-csv');
    const exportZipBtn = document.getElementById('export-zip');
    let currentPaCode = null;
    let currentBranchHint = '';
    // Bilanci UI
    let bilanciLocked = false;
    const bilanciPASelect = document.getElementById('bilanciPASelect');
    const bilanciDocsTbody = document.getElementById('bilanciDocsTbody');
    const bilanciSelectAll = document.getElementById('bilanciSelectAll');
    const bilanciRagBtn = document.getElementById('bilanciRagBtn');
    const bilanciSelectedCount = document.getElementById('bilanciSelectedCount');
    const exportRagCsvBtn = document.getElementById('exportRagCsvBtn');
    const exportRagPdfBtn = document.getElementById('exportRagPdfBtn');
    const bilanciLockedInfo = document.getElementById('bilanciLockedInfo');
    const expandedNodes = new Set();
    let selectedNodeKey = null;
    let currentRootURL = null;
    let allFilesCache = null;
    let structureFresh = true;
    let structureLoadAbort = null;
    let crawlInFlight = false;
    let crawlAbort = null;
    let treeUpdatedBadgeTimer = null;
    let treeUpdatedBadgeAfterLoad = false;
    let bilancioDatasetInFlight = false;
    let updateFileListSelectionState = null;
    const bilancioAnalysisBtn = null;

    const debugParams = new URLSearchParams(window.location.search || '');
    const treeDebugEnabled = debugParams.get('debug') === '1' || localStorage.getItem('TREE_DEBUG') === '1';
    const treeDebugEvents = [];
    window.__treeDebugEvents = treeDebugEvents;
    window.__lastRenderMetrics = null;

    function treeDebug(event, payload) {
        if (!treeDebugEnabled) return;
        const item = { ts: new Date().toISOString(), event: String(event || ''), payload: payload || null };
        treeDebugEvents.push(item);
        try { console.debug('[tree]', item); } catch (_) {}
    }

    function treeError(event, payload) {
        const item = { ts: new Date().toISOString(), event: String(event || ''), payload: payload || null };
        treeDebugEvents.push(item);
        try { console.error('[tree]', item); } catch (_) {}
    }

    function hideTreeUpdatedBadge() {
        if (treeUpdatedBadgeTimer) {
            clearTimeout(treeUpdatedBadgeTimer);
            treeUpdatedBadgeTimer = null;
        }
        if (treeUpdatedBadge) treeUpdatedBadge.classList.add('d-none');
    }

    function showTreeUpdatedBadge(durationMs = 6500) {
        hideTreeUpdatedBadge();
        if (!treeUpdatedBadge) return;
        treeUpdatedBadge.classList.remove('d-none');
        treeUpdatedBadgeTimer = setTimeout(() => {
            if (treeUpdatedBadge) treeUpdatedBadge.classList.add('d-none');
            treeUpdatedBadgeTimer = null;
        }, Math.max(500, Number(durationMs) || 6500));
    }

    async function fetchWithTimeout(url, options, timeoutMs) {
        const ms = Math.max(1000, Number(timeoutMs) || 0);
        const controller = new AbortController();
        const signal = controller.signal;
        const combined = { ...(options || {}), signal };
        const t = ms ? setTimeout(() => controller.abort(new Error('timeout')), ms) : null;
        try {
            return await fetch(url, combined);
        } finally {
            if (t) clearTimeout(t);
        }
    }

    function escapeHtml(v) {
        return String(v ?? '')
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;')
            .replace(/'/g, '&#39;');
    }

    function displayModelName(v) {
        const s = String(v ?? '').trim();
        if (!s) return '';
        return s.includes('/') ? s.split('/').pop() : s;
    }

    function setRagOffcanvasTitle(html) {
        const el = document.getElementById('ragOffcanvasTitle');
        if (el) el.innerHTML = html;
    }

    function showRagOffcanvasLoading(text) {
        const loading = document.getElementById('ragLoading');
        const content = document.getElementById('ragContent');
        const hint = document.getElementById('ragModelHint');
        if (loading) loading.classList.remove('d-none');
        if (content) content.classList.add('d-none');
        if (hint) hint.textContent = text ? String(text) : 'Caricamento...';
    }

    function showRagOffcanvasContent() {
        const loading = document.getElementById('ragLoading');
        const content = document.getElementById('ragContent');
        if (loading) loading.classList.add('d-none');
        if (content) content.classList.remove('d-none');
    }

    // ── Publishing: per-file schema evaluation ──
    async function evaluateSingleFileSchema(url, title, triggerBtn) {
        const branchHint = currentBranchHint || '';
        const origHtml = triggerBtn.innerHTML;
        triggerBtn.disabled = true;
        triggerBtn.innerHTML = '<span class="spinner-border spinner-border-sm"></span>';

        setRagOffcanvasTitle('<i class="bi bi-file-earmark-code me-2"></i>Valutazione Schema');
        const offcanvasEl = document.getElementById('ragOffcanvas');
        const offcanvas = offcanvasEl ? new bootstrap.Offcanvas(offcanvasEl) : null;
        if (offcanvas) offcanvas.show();
        showRagOffcanvasLoading('Valutazione dello schema in corso...');
        const accordion = document.getElementById('ragAccordion');

        try {
            const res = await fetch('/api/publishing/evaluate-batch', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ branch_hint: branchHint, files: [{ url, title: title || '' }] })
            });
            if (!res.ok) throw new Error('HTTP ' + res.status);
            const data = await res.json();
            const results = (data.results || []);
            const first = results[0] || {};

            let html = '';
            if (first.eligible) {
                const best = first.best || {};
                html += `<div class="alert alert-success border-0 shadow-sm"><i class="bi bi-check-circle-fill me-2"></i><strong>Documento compatibile</strong></div>`;
                html += `<div class="card shadow-sm mb-3"><div class="card-body">`;
                html += `<p class="mb-2"><strong>Schema:</strong> ${escapeHtml(best.schema_key || '?')}</p>`;
                html += `<p class="mb-2"><strong>Score:</strong> <span class="badge ${best.score >= 70 ? 'bg-success' : best.score >= 40 ? 'bg-warning text-dark' : 'bg-secondary'}">${best.score || 0}/100</span></p>`;
                html += `<button class="btn btn-warning" id="schemaExtractBtn" data-url="${escapeHtml(url)}" data-title="${escapeHtml(title)}" data-schema="${escapeHtml(best.schema_id || '')}"><i class="bi bi-stars me-1"></i>Estrai dati strutturati</button>`;
                html += `</div></div>`;
                triggerBtn.innerHTML = '<i class="bi bi-check-circle text-success"></i>';
                triggerBtn.title = `Compatibile: ${best.schema_key} (${best.score}/100)`;
            } else {
                const reason = first.error || 'non compatibile';
                html += `<div class="alert alert-secondary border-0 shadow-sm"><i class="bi bi-dash-circle me-2"></i><strong>Documento non compatibile</strong></div>`;
                html += `<p class="text-muted">${escapeHtml(reason)}</p>`;
                triggerBtn.innerHTML = origHtml;
            }

            if (accordion) accordion.innerHTML = html;
            showRagOffcanvasContent();

            const extractBtn = document.getElementById('schemaExtractBtn');
            if (extractBtn) {
                extractBtn.addEventListener('click', () => {
                    extractDocSchema(extractBtn.dataset.url, extractBtn.dataset.title, extractBtn.dataset.schema, extractBtn);
                });
            }
        } catch (err) {
            if (accordion) accordion.innerHTML = `<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>${escapeHtml(err.message)}</div>`;
            showRagOffcanvasContent();
            triggerBtn.innerHTML = origHtml;
        } finally {
            triggerBtn.disabled = false;
        }
    }

    async function extractDocSchema(url, title, schemaId, triggerBtn) {
        const origHtml = triggerBtn.innerHTML;
        triggerBtn.disabled = true;
        triggerBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Estrazione...';
        const accordion = document.getElementById('ragAccordion');

        try {
            const res = await fetch('/api/publishing/extract', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ url, title: title || '', schema_id: schemaId, branch_hint: currentBranchHint || '', pa_id: String(currentPaCode || '') })
            });
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                throw new Error(err.detail || err.error || 'HTTP ' + res.status);
            }
            const result = await res.json();
            const data = result.data || {};
            const report = result.report || '';
            const completeness = result.completeness || {};
            const pretty = (() => { try { return JSON.stringify(data, null, 2); } catch(_) { return String(data); } })();

            let html = '<div class="card shadow-sm border-start border-warning border-3 mb-3">';
            html += '<div class="card-header bg-warning bg-opacity-10 d-flex justify-content-between align-items-center">';
            html += `<span><i class="bi bi-stars me-2 text-warning"></i><strong>Dati Estratti: ${escapeHtml(title)}</strong></span><span>`;
            if (completeness.pct !== undefined) {
                html += `<span class="badge ${completeness.pct >= 70 ? 'bg-success' : completeness.pct >= 40 ? 'bg-warning text-dark' : 'bg-danger'}">Completezza: ${completeness.pct}%</span>`;
            }
            html += '</span></div><div class="card-body">';
            if (report) html += `<div class="mb-3">${parseMarkdown(report)}</div>`;
            html += `<details><summary class="small text-muted" style="cursor:pointer"><i class="bi bi-braces me-1"></i>JSON estratto</summary>`;
            html += `<pre class="mt-2 mb-0" style="white-space:pre-wrap;max-height:400px;overflow:auto;"><code>${escapeHtml(pretty)}</code></pre></details>`;
            html += '</div></div>';

            if (accordion) accordion.innerHTML = html;
            triggerBtn.innerHTML = '<i class="bi bi-check-circle me-1"></i>Estratto';
            triggerBtn.classList.remove('btn-warning');
            triggerBtn.classList.add('btn-success');
        } catch (err) {
            if (accordion) accordion.innerHTML += `<div class="alert alert-danger mt-3"><i class="bi bi-exclamation-triangle me-2"></i>${escapeHtml(err.message)}</div>`;
            triggerBtn.innerHTML = origHtml;
            triggerBtn.disabled = false;
        }
    }

    function isSchemaCandidate(url) {
        const ext = fileExtFromURL(url);
        return ['pdf', 'docx', 'xls', 'xlsx', 'csv', 'json', 'txt'].includes(ext);
    }

    function fileExtFromURL(raw) {
        const u = String(raw || '').trim();
        if (!u) return '';
        try {
            const parsed = new URL(u, window.location.origin);
            const segments = String(parsed.pathname || '').split('/').filter(Boolean);
            for (let i = segments.length - 1; i >= 0; i -= 1) {
                const seg = String(segments[i] || '').toLowerCase();
                const m = seg.match(/\.([a-z0-9]{1,8})$/);
                if (m) return m[1];
            }
            return '';
        } catch (_) {
            const path = u.split(/[?#]/)[0];
            const segments = path.split('/').filter(Boolean);
            for (let i = segments.length - 1; i >= 0; i -= 1) {
                const seg = String(segments[i] || '').toLowerCase();
                const m = seg.match(/\.([a-z0-9]{1,8})$/);
                if (m) return m[1];
            }
            return '';
        }
    }

    function normalizeHttpUrl(raw) {
        const v = String(raw || '').trim();
        if (!v) return '';
        if (v.startsWith('http://') || v.startsWith('https://')) return v;
        return `https://${v.replace(/^\/+/, '')}`;
    }

    function badge(status, text, icon) {
        const cls = status === 'ok' ? 'bg-success' : status === 'warn' ? 'bg-warning text-dark' : status === 'bad' ? 'bg-danger' : 'bg-secondary';
        const ic = icon ? `<i class="bi ${icon} me-1"></i>` : '';
        return `<span class="badge ${cls} me-1 mb-1">${ic}${escapeHtml(text)}</span>`;
    }

    function formatBytes(n) {
        const v = Number(n);
        if (!Number.isFinite(v) || v <= 0) return '';
        const units = ['B', 'KB', 'MB', 'GB'];
        let i = 0;
        let x = v;
        while (x >= 1024 && i < units.length - 1) {
            x /= 1024;
            i += 1;
        }
        const s = i === 0 ? String(Math.round(x)) : x.toFixed(1);
        return `${s} ${units[i]}`;
    }

    /**
     * Badge metadati obbligatori.
     * @param {Object} node - Nodo documento
     * @param {boolean} [instanziatiOnly=false] - Se true, solo badge per campi con valore (foglia); altrimenti tutti (dettaglio)
     */
    function renderRequiredMetaBadges(node, instanziatiOnly = false) {
        const meta = (node && node.meta) || {};
        const title = (meta.title || meta.page_title || node.title || node.text || '').toString().trim();
        const author = (meta.author || '').toString().trim();
        const creationDate = (meta.creation_date || meta.created_at || meta.creationDate || meta.createdAt || meta.last_modified || meta.http_last_modified || '').toString().trim();
        const contentType = (meta.http_content_type || meta.content_type || '').toString().trim();
        const contentLength = (meta.http_content_length || meta.content_length || '').toString().trim();
        const out = [];
        if (instanziatiOnly) {
            if (title) out.push(badge('ok', `title: ${title}`, 'bi-card-text'));
            if (author) out.push(badge('ok', `author: ${author}`, 'bi-person'));
            if (creationDate) out.push(badge('ok', `creation_date: ${creationDate}`, 'bi-calendar-event'));
            if (contentType) out.push(badge('info', `content_type: ${contentType}`, 'bi-tag'));
            const bytes = formatBytes(contentLength);
            if (bytes) out.push(badge('info', `size: ${bytes}`, 'bi-hdd'));
        } else {
            out.push(title ? badge('ok', `title: ${title}`, 'bi-card-text') : badge('bad', 'title mancante', 'bi-exclamation-triangle'));
            out.push(author ? badge('ok', `author: ${author}`, 'bi-person') : badge('warn', 'author mancante', 'bi-person-x'));
            out.push(creationDate ? badge('ok', `creation_date: ${creationDate}`, 'bi-calendar-event') : badge('warn', 'creation_date mancante', 'bi-calendar-x'));
            if (contentType) out.push(badge('info', `content_type: ${contentType}`, 'bi-tag'));
            const bytes = formatBytes(contentLength);
            if (bytes) out.push(badge('info', `size: ${bytes}`, 'bi-hdd'));
        }
        return out.join('');
    }

    /**
     * Badge metadati business.
     * @param {Object} node - Nodo documento
     * @param {boolean} [instanziatiOnly=false] - Se true, solo badge per campi con valore (foglia); altrimenti tutti (dettaglio)
     */
    function renderBusinessMetaBadges(node, instanziatiOnly = false) {
        const meta = (node && node.meta) || {};
        const fiscalYear = (meta.fiscal_year || meta.fiscalYear || '').toString().trim();
        const balanceStatus = (meta.balance_status || meta.balanceStatus || '').toString().trim().toLowerCase();
        const out = [];
        if (balanceStatus) {
            let st = 'info';
            let icon = 'bi-info-circle';
            if (['ok', 'approved', 'published', 'valid'].includes(balanceStatus)) { st = 'ok'; icon = 'bi-check-circle'; }
            else if (['pending', 'draft', 'review'].includes(balanceStatus)) { st = 'warn'; icon = 'bi-hourglass-split'; }
            else if (['rejected', 'invalid', 'error'].includes(balanceStatus)) { st = 'bad'; icon = 'bi-x-circle'; }
            out.push(badge(st, `balance_status: ${balanceStatus}`, icon));
        } else if (!instanziatiOnly) {
            out.push(badge('info', 'balance_status: n/d', 'bi-clipboard-data'));
        }
        if (fiscalYear) out.push(badge('info', `fiscal_year: ${fiscalYear}`, 'bi-calendar3'));
        else if (!instanziatiOnly) out.push(badge('info', 'fiscal_year: n/d', 'bi-calendar3'));
        return out.join('');
    }

    function renderDocTypeBadge(url) {
        const ext = fileExtFromURL(url);
        if (ext === 'pdf') return badge('bad', 'PDF', 'bi-filetype-pdf');
        if (ext === 'xls' || ext === 'xlsx') return badge('ok', ext.toUpperCase(), 'bi-file-earmark-spreadsheet');
        if (ext === 'doc' || ext === 'docx') return badge('info', ext.toUpperCase(), 'bi-file-earmark-word');
        if (ext) return badge('info', ext.toUpperCase(), 'bi-file-earmark');
        return badge('info', 'FILE', 'bi-file-earmark');
    }

    window.addEventListener('error', (e) => {
        treeError('window.error', { message: e.message, filename: e.filename, lineno: e.lineno, colno: e.colno });
    });
    window.addEventListener('unhandledrejection', (e) => {
        const r = e && e.reason;
        treeError('window.unhandledrejection', { reason: (r && (r.message || String(r))) || 'unknown' });
    });

    let ragEnabled = true;
    try {
        const fr = await fetch('/api/features');
        if (fr.ok) {
            const fd = await fr.json();
            ragEnabled = !!fd.rag_enabled;
        }
    } catch (_) {}

    let mapEngine = 'leaflet';
    let map;
    let currentMarker = null;
    function initLeaflet() {
        if (!window.L) {
            mapEngine = 'none';
            map = null;
            return;
        }
        const mapEl = document.getElementById('map');
        const container = document.getElementById('preview-container');
        if (container && container.clientHeight < 200) {
            container.style.minHeight = '400px';
        }
        if (mapEl) {
            mapEl.style.display = 'block';
        }
        const center = [41.8719, 12.5674];
        const zoom = 6;
        console.log('Leaflet init start', { center, zoom });
        map = L.map('map', { zoomControl: true }).setView(center, zoom);
        const providers = [
            {
                url: 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
                opts: { attribution: '&copy; OpenStreetMap contributors' }
            },
            {
                url: 'https://{s}.tile.openstreetmap.fr/osmfr/{z}/{x}/{y}.png',
                opts: { attribution: '&copy; OpenStreetMap France' }
            },
            {
                url: 'https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png',
                opts: { attribution: '&copy; OpenStreetMap &copy; CartoDB', subdomains: 'abcd' }
            }
        ];
        let providerIndex = 0;
        let currentTileLayer = null;
        function applyProvider(i) {
            if (currentTileLayer) {
                map.removeLayer(currentTileLayer);
            }
            const p = providers[i];
            console.log('Applying tile provider', p.url);
            currentTileLayer = L.tileLayer(p.url, p.opts);
            currentTileLayer.on('tileerror', () => {
                console.log('Tile error on provider', p.url);
                if (providerIndex < providers.length - 1) {
                    providerIndex += 1;
                    applyProvider(providerIndex);
                }
            });
            currentTileLayer.addTo(map);
        }
        applyProvider(providerIndex);
        map.whenReady(() => {
            console.log('Leaflet ready');
        });
        mapEngine = 'leaflet';
    }
    function initGoogle() {
        mapEngine = 'google';
        map = new google.maps.Map(document.getElementById('map'), {
            center: { lat: 41.8719, lng: 12.5674 },
            zoom: 6,
            gestureHandling: 'greedy'
        });
    }
    function loadGoogleMaps(key, cb) {
        const s = document.createElement('script');
        s.src = `https://maps.googleapis.com/maps/api/js?key=${encodeURIComponent(key)}`;
        s.async = true;
        s.onload = cb;
        document.head.appendChild(s);
    }
    if (window.__GMAPS_KEY__) {
        loadGoogleMaps(window.__GMAPS_KEY__, () => {
            initGoogle();
        });
    } else {
        try {
            initLeaflet();
        } catch (e) {
            mapEngine = 'none';
            map = null;
            treeError('map.init_failed', { message: e && (e.message || String(e)) });
        }
    }
    function refreshMap() {
        if (mapEngine === 'leaflet' && map) {
            map.invalidateSize();
        } else if (mapEngine === 'google' && window.google) {
            google.maps.event.trigger(map, 'resize');
        }
    }
    setTimeout(refreshMap, 200);
    setTimeout(refreshMap, 1000);
    setTimeout(refreshMap, 3000);
    window.addEventListener('resize', refreshMap);

    if (bilanciMenu) {
        bilanciMenu.addEventListener('click', (e) => {
            e.preventDefault();
            const offcanvasEl = document.getElementById('ragOffcanvas');
            const offcanvas = new bootstrap.Offcanvas(offcanvasEl);
            const loading = document.getElementById('ragLoading');
            const content = document.getElementById('ragContent');
            const accordion = document.getElementById('ragAccordion');
            loading.classList.add('d-none');
            content.classList.remove('d-none');
            accordion.innerHTML = `
                <div class="alert alert-info border-0 shadow-sm">
                    <div class="d-flex align-items-center">
                        <i class="bi bi-info-circle me-2"></i>
                        <div>
                            <strong>Analisi Bilanci</strong><br>
                            Seleziona una PA, scegli i documenti di bilancio dalla lista e premi "Avvia Analisi RAG".
                        </div>
                    </div>
                </div>
            `;
            if (currentPaCode) {
              bilanciLocked = true;
              const name = paNameEl.textContent || 'PA selezionata';
              bilanciPASelect.innerHTML = '';
              const opt = document.createElement('option');
              opt.value = currentPaCode;
              opt.textContent = name;
              bilanciPASelect.appendChild(opt);
              bilanciPASelect.value = currentPaCode;
              bilanciPASelect.disabled = true;
              if (bilanciLockedInfo) {
                bilanciLockedInfo.classList.remove('d-none');
                bilanciLockedInfo.textContent = `Amministrazione bloccata: ${name} (${currentPaCode})`;
              }
              if (paSearchInput) {
                paSearchInput.disabled = true;
                searchResults.classList.add('d-none');
              }
              const spinnerRow = document.createElement('tr');
              spinnerRow.innerHTML = `<td colspan="4"><div class="py-3 text-center"><div class="spinner-border text-primary"></div></div></td>`;
              bilanciDocsTbody.innerHTML = '';
              bilanciDocsTbody.appendChild(spinnerRow);
              fetch(`/api/pa/${currentPaCode}/analysis/strategic?theme=Bilanci`)
                .then(r => r.json())
                .then(data => {
                  if (data && Array.isArray(data.items) && data.items.length > 0) {
                    const mapped = data.items.map(it => ({ text: it.name, link: it.link, category: it.category, date: it.date || '', docType: it.doc_type || '', tags: it.tags || [] }));
                    renderBilanciDocs(mapped);
                    return;
                  }
                  return fetch(`/api/pa/${currentPaCode}/audit/bilanci`).then(r => r.json()).then(data2 => {
                    if (data2 && Array.isArray(data2.items) && data2.items.length > 0) {
                      const mapped2 = data2.items.map(it => ({ text: it.name, link: it.link, category: it.category, date: it.date || '', docType: it.doc_type || '', tags: it.tags || [] }));
                      renderBilanciDocs(mapped2);
                      return;
                    }
                    bilanciDocsTbody.innerHTML = `<tr><td colspan="4" class="text-muted">Nessun documento di bilancio trovato</td></tr>`;
                  });
                })
                .catch(() => {
                  bilanciDocsTbody.innerHTML = `<tr><td colspan="4" class="text-danger">Errore caricamento documenti</td></tr>`;
                });
            } else {
              fetch('/api/pas')
                .then(r => r.json())
                .then(list => {
                  bilanciPASelect.innerHTML = '<option value="">-- Seleziona PA --</option>';
                  list.forEach(item => {
                    const opt = document.createElement('option');
                    opt.value = item.id;
                    opt.textContent = item.name;
                    bilanciPASelect.appendChild(opt);
                  });
                });
            }
            offcanvas.show();
        });
    }
    function updateBilanciSelectionCount() {
      const count = bilanciDocsTbody.querySelectorAll('.bilanci-doc-check:checked').length;
      bilanciSelectedCount.textContent = count;
      document.getElementById('ragFileCount').textContent = `${count} file selezionati`;
    }
    function flattenDocs(node, accum, category) {
      let currentCat = category || 'Generale';
      if (node.type === 'page' && node.text) currentCat = node.text;
      if (node.type === 'file' && node.url) {
        accum.push({ text: node.text, link: node.url, category: currentCat });
      }
      if (node.children) node.children.forEach(ch => flattenDocs(ch, accum, currentCat));
    }
    function isBilancio(doc) {
      const t = (doc.text || '').toLowerCase();
      const c = (doc.category || '').toLowerCase();
      return t.includes('bilancio') || c.includes('bilancio') || t.includes('consuntivo') || t.includes('preventivo');
    }

    function isBilancioNode(node) {
      if (!node || String(node.type || '').toLowerCase() !== 'file') return false;
      const url = String(node.url || '').toLowerCase();
      const meta = node.meta || {};
      const contentType = String(meta.content_type || meta.http_content_type || meta.mime || '').toLowerCase();
      const docType = String(meta.doc_type || meta.docType || '').toLowerCase();
      const extOk =
        url.includes('.pdf') || url.includes('.xls') || url.includes('.xlsx') || url.includes('.csv') || url.includes('.zip') ||
        contentType.includes('pdf') || contentType.includes('excel') || contentType.includes('spreadsheet') || contentType.includes('csv') || contentType.includes('zip') ||
        docType.includes('pdf') || docType.includes('excel') || docType.includes('csv');
      const title = String(node.title || node.text || '').toLowerCase();
      const anchor = String(meta.anchor_text || '').toLowerCase();
      const pathText = String(meta.path_text || meta.path_labeled || meta.path || '').toLowerCase();
      const tagsRaw = meta.tags || meta.tag || '';
      const tags = Array.isArray(tagsRaw) ? tagsRaw.join(' ') : String(tagsRaw);
      const tagsL = tags.toLowerCase();
      const hay = [title, anchor, pathText, tagsL, url].join(' ');
      const kw = (hay.includes('bilancio') || hay.includes('consuntivo') || hay.includes('preventivo'));
      return extOk && kw;
    }

    function updateBilancioAnalysisButton(node) {
      if (!bilancioAnalysisBtn) return;
      const ok = Boolean(currentPaCode) && isBilancioNode(node) && String(node.url || '').trim();
      if (!ok) {
        bilancioAnalysisBtn.classList.add('d-none');
        bilancioAnalysisBtn.disabled = true;
        bilancioAnalysisBtn.removeAttribute('data-url');
        bilancioAnalysisBtn.removeAttribute('data-title');
        return;
      }
      bilancioAnalysisBtn.classList.remove('d-none');
      bilancioAnalysisBtn.disabled = bilancioDatasetInFlight;
      bilancioAnalysisBtn.dataset.url = String(node.url || '');
      bilancioAnalysisBtn.dataset.title = String(node.title || node.text || '');
    }

    let bilancioChartInstances = [];
    function destroyBilancioCharts() {
      try {
        (bilancioChartInstances || []).forEach(ch => { try { ch.destroy(); } catch (_) {} });
      } catch (_) {}
      bilancioChartInstances = [];
    }

    function renderBilancioCharts(dataset, container) {
      if (!container) return;
      destroyBilancioCharts();
      container.innerHTML = '';
      const ChartLib = window.Chart;
      const charts = (dataset || {}).charts || {};
      const hasChartJs = typeof ChartLib === 'function' || (ChartLib && typeof ChartLib.Chart === 'function');
      const ChartCtor = typeof ChartLib === 'function' ? ChartLib : (ChartLib && ChartLib.Chart ? ChartLib.Chart : null);

      const mkCard = (titleHtml) => {
        const card = document.createElement('div');
        card.className = 'card shadow-sm mb-3';
        const header = document.createElement('div');
        header.className = 'card-header bg-white d-flex align-items-center justify-content-between';
        header.innerHTML = `<div class="fw-semibold">${titleHtml}</div>`;
        const body = document.createElement('div');
        body.className = 'card-body';
        card.appendChild(header);
        card.appendChild(body);
        container.appendChild(card);
        return body;
      };

      const toPct = (v) => (typeof v === 'number' && isFinite(v) ? v : null);
      const toColors = (vals, okColor, nullColor) => (vals || []).map(v => (toPct(v) === null ? nullColor : okColor));

      const addBar = (title, labels, values) => {
        const body = mkCard(`<i class="bi bi-bar-chart-line me-2 text-primary"></i>${escapeHtml(title)}`);
        if (!ChartCtor) {
          body.innerHTML = `<div class="alert alert-warning mb-0">Libreria grafici non disponibile.</div>`;
          return;
        }
        const canvas = document.createElement('canvas');
        canvas.height = 260;
        body.appendChild(canvas);
        const vals = (values || []).map(toPct);
        const chart = new ChartCtor(canvas.getContext('2d'), {
          type: 'bar',
          data: {
            labels: labels || [],
            datasets: [{
              label: '%',
              data: vals.map(v => (v === null ? 0 : v)),
              backgroundColor: toColors(vals, 'rgba(13,110,253,0.65)', 'rgba(108,117,125,0.25)'),
              borderColor: toColors(vals, 'rgba(13,110,253,1)', 'rgba(108,117,125,0.35)'),
              borderWidth: 1
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false }, tooltip: { callbacks: { label: (ctx) => `${ctx.parsed.y}%` } } },
            scales: { y: { beginAtZero: true, max: 100, ticks: { callback: (v) => `${v}%` } } }
          }
        });
        bilancioChartInstances.push(chart);
      };

      const addPie = (title, labels, values) => {
        const body = mkCard(`<i class="bi bi-pie-chart me-2 text-primary"></i>${escapeHtml(title)}`);
        if (!ChartCtor) {
          body.innerHTML = `<div class="alert alert-warning mb-0">Libreria grafici non disponibile.</div>`;
          return;
        }
        const canvas = document.createElement('canvas');
        canvas.height = 240;
        body.appendChild(canvas);
        const vals = (values || []).map(toPct);
        const baseColors = ['#0d6efd','#198754','#ffc107','#dc3545','#6f42c1','#0dcaf0','#20c997','#adb5bd'];
        const bg = (labels || []).map((_, i) => (vals[i] === null ? 'rgba(108,117,125,0.25)' : baseColors[i % baseColors.length]));
        const chart = new ChartCtor(canvas.getContext('2d'), {
          type: 'pie',
          data: { labels: labels || [], datasets: [{ data: vals.map(v => (v === null ? 0 : v)), backgroundColor: bg, borderWidth: 1 }] },
          options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'bottom' } } }
        });
        bilancioChartInstances.push(chart);
      };

      const addLine = (title, xLabels, series) => {
        const body = mkCard(`<i class="bi bi-graph-up me-2 text-primary"></i>${escapeHtml(title)}`);
        if (!ChartCtor) {
          body.innerHTML = `<div class="alert alert-warning mb-0">Libreria grafici non disponibile.</div>`;
          return;
        }
        const canvas = document.createElement('canvas');
        canvas.height = 240;
        body.appendChild(canvas);
        const vals = (series || []).map(toPct);
        const chart = new ChartCtor(canvas.getContext('2d'), {
          type: 'line',
          data: {
            labels: xLabels || [],
            datasets: [{
              label: '%',
              data: vals,
              borderColor: 'rgba(25,135,84,1)',
              backgroundColor: 'rgba(25,135,84,0.15)',
              pointRadius: 3,
              spanGaps: false,
              tension: 0.25
            }]
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, max: 100, ticks: { callback: (v) => `${v}%` } } }
          }
        });
        bilancioChartInstances.push(chart);
      };

      const addHeatmap = (title, xLabels, yLabels, matrix) => {
        const body = mkCard(`<i class="bi bi-grid-3x3-gap me-2 text-primary"></i>${escapeHtml(title)}`);
        const x = Array.isArray(xLabels) ? xLabels : [];
        const y = Array.isArray(yLabels) ? yLabels : [];
        const m = Array.isArray(matrix) ? matrix : [];
        const flat = [];
        for (let i = 0; i < m.length; i++) {
          const row = Array.isArray(m[i]) ? m[i] : [];
          for (let j = 0; j < row.length; j++) {
            const v = toPct(row[j]);
            if (v !== null) flat.push(v);
          }
        }
        const min = flat.length ? Math.min(...flat) : 0;
        const max = flat.length ? Math.max(...flat) : 100;
        const color = (v) => {
          const vv = toPct(v);
          if (vv === null) return 'rgba(108,117,125,0.12)';
          const t = max === min ? 0.5 : (vv - min) / (max - min);
          const g = Math.round(210 * t);
          const r = Math.round(220 * (1 - t));
          return `rgba(${r},${g},120,0.55)`;
        };

        const table = document.createElement('table');
        table.className = 'table table-sm align-middle mb-0';
        const thead = document.createElement('thead');
        thead.className = 'table-light';
        const trh = document.createElement('tr');
        trh.innerHTML = `<th style="width:260px">KPI</th>${x.map(xx => `<th class="text-center">${escapeHtml(xx)}</th>`).join('')}`;
        thead.appendChild(trh);
        table.appendChild(thead);
        const tbody = document.createElement('tbody');
        y.forEach((yy, i) => {
          const tr = document.createElement('tr');
          tr.innerHTML = `<td class="small">${escapeHtml(yy)}</td>`;
          x.forEach((_, j) => {
            const v = (m[i] && Array.isArray(m[i])) ? m[i][j] : null;
            const vv = toPct(v);
            const td = document.createElement('td');
            td.className = 'text-center small';
            td.style.background = color(vv);
            td.style.borderRadius = '6px';
            td.textContent = vv === null ? '—' : `${vv}%`;
            tr.appendChild(td);
          });
          tbody.appendChild(tr);
        });
        table.appendChild(tbody);
        body.appendChild(table);
      };

      if (!hasChartJs) {
        container.innerHTML = `<div class="alert alert-warning">Grafici non disponibili: Chart.js non è caricato.</div>`;
        return;
      }

      if (charts.spesa_macro_common_size) {
        addBar('Spesa (common-size)', charts.spesa_macro_common_size.x_labels, charts.spesa_macro_common_size.values_pct);
      }
      if (charts.entrate_macro_common_size) {
        addBar('Entrate (common-size)', charts.entrate_macro_common_size.x_labels, charts.entrate_macro_common_size.values_pct);
      }
      if (charts.corrente_vs_capitale_common_size) {
        addPie('Spesa Corrente vs Capitale', charts.corrente_vs_capitale_common_size.labels, charts.corrente_vs_capitale_common_size.values_pct);
      }
      if (charts.personale_quote) {
        addLine('Quota Personale su Spesa Corrente', charts.personale_quote.x_labels, charts.personale_quote.series);
      }
      if (charts.rigidita_spesa) {
        addLine('Rigidità Spesa', charts.rigidita_spesa.x_labels, charts.rigidita_spesa.series);
      }
      if (charts.saldo_corrente) {
        addBar('Saldo Corrente (waterfall semplificato)', charts.saldo_corrente.x_labels, charts.saldo_corrente.values_pct);
      }
      if (charts.onere_finanziario) {
        addLine('Onere Finanziario', charts.onere_finanziario.x_labels, charts.onere_finanziario.series);
      }
      if (charts.kpi_heatmap) {
        addHeatmap('KPI Heatmap', charts.kpi_heatmap.x_labels, charts.kpi_heatmap.y_labels, charts.kpi_heatmap.values_pct);
      }
    }

    async function runBilancioDatasetAnalysis(url, title) {
      if (bilancioDatasetInFlight) return;
      const u = String(url || '').trim();
      if (!u) return;
      if (!currentPaCode) return;
      bilancioDatasetInFlight = true;
      if (bilancioAnalysisBtn) bilancioAnalysisBtn.disabled = true;
      if (typeof updateFileListSelectionState === 'function') updateFileListSelectionState();

      const offcanvasEl = document.getElementById('ragOffcanvas');
      const offcanvas = offcanvasEl ? new bootstrap.Offcanvas(offcanvasEl) : null;
      if (offcanvas) offcanvas.show();
      const loading = document.getElementById('ragLoading');
      const content = document.getElementById('ragContent');
      const accordion = document.getElementById('ragAccordion');
      const fileCountEl = document.getElementById('ragFileCount');
      if (loading) loading.classList.remove('d-none');
      if (content) content.classList.add('d-none');
      if (accordion) accordion.innerHTML = '';
      if (fileCountEl) fileCountEl.textContent = '1 file selezionato';

      try {
        const res = await fetch('/api/bilanci/analysis/dataset', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ url: u, title: String(title || ''), pa_id: String(currentPaCode || '') })
        });
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
          const msg = data && data.detail ? String(data.detail) : 'Errore analisi bilancio';
          if (accordion) accordion.innerHTML = `<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>${escapeHtml(msg)}</div>`;
          return;
        }
        const meta = data && typeof data === 'object' && data.meta && typeof data.meta === 'object' ? data.meta : {};
        const modelName = meta && meta.model ? displayModelName(meta.model) : '';
        const modeName = meta && meta.mode ? String(meta.mode) : '';
        const metaLine = modelName ? `Modello: ${modelName}` : (modeName ? `Modalità: ${modeName}` : '');

        if (data && typeof data === 'object' && data.status && String(data.status) !== 'success') {
          const status = String(data.status || '');
          const missing = Array.isArray(data.missing_charts) ? data.missing_charts : [];
          const rawResult = typeof data.raw_result === 'string' ? data.raw_result : '';
          const datasetMaybe = data.dataset;

          let technicalLabel = 'Output grezzo';
          let technicalText = rawResult ? rawResult : (() => { try { return JSON.stringify(data, null, 2); } catch (_) { return String(data || ''); } })();
          if (datasetMaybe) {
            technicalLabel = 'Dataset (JSON)';
            technicalText = (() => { try { return JSON.stringify(datasetMaybe, null, 2); } catch (_) { return String(datasetMaybe || ''); } })();
          } else if (rawResult) {
            try {
              const obj = JSON.parse(rawResult);
              technicalLabel = 'Output (JSON)';
              technicalText = JSON.stringify(obj, null, 2);
            } catch (_) {}
          }

          const summaryHtml = rawResult
            ? parseMarkdown(rawResult)
            : `<div class="text-muted small">Risposta AI non disponibile. Stato: ${escapeHtml(status)}${missing.length ? ` · Mancano grafici: ${escapeHtml(missing.join(', '))}` : ''}</div>`;

          if (accordion) {
            accordion.innerHTML = `
              <div class="row g-2">
                <div class="col-12 col-lg-6">
                  <div class="card shadow-sm h-100">
                    <div class="card-header bg-white d-flex align-items-center justify-content-between">
                      <div class="fw-semibold"><i class="bi bi-chat-square-text me-2 text-primary"></i>Risposta AI</div>
                      ${metaLine ? `<div class="small text-muted">${escapeHtml(metaLine)}</div>` : ``}
                    </div>
                    <div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">
                      ${summaryHtml}
                    </div>
                  </div>
                </div>
                <div class="col-12 col-lg-6">
                  <div class="card shadow-sm h-100">
                    <div class="card-header bg-white d-flex align-items-center justify-content-between">
                      <div class="fw-semibold"><i class="bi bi-braces me-2 text-primary"></i>${escapeHtml(technicalLabel)}</div>
                      <button class="btn btn-sm btn-outline-secondary" id="copyBilancioDatasetBtn"><i class="bi bi-clipboard me-1"></i>Copia</button>
                    </div>
                    <div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">
                      <pre class="mb-0" style="white-space: pre-wrap;"><code id="bilancioDatasetJson">${escapeHtml(technicalText)}</code></pre>
                    </div>
                  </div>
                </div>
              </div>
            `;
            const copyBtn = document.getElementById('copyBilancioDatasetBtn');
            if (copyBtn) {
              copyBtn.addEventListener('click', () => {
                const raw = (document.getElementById('bilancioDatasetJson') || {}).textContent || '';
                if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
                  navigator.clipboard.writeText(raw).catch(() => {});
                }
              });
            }
          }
          return;
        }

        const dataset = data.dataset;
        try { window.__bilancioDataset = dataset; } catch (_) {}
        try { window.dispatchEvent(new CustomEvent('bilancio-dataset-ready', { detail: dataset })); } catch (_) {}

        const pretty = (() => { try { return JSON.stringify(dataset, null, 2); } catch (_) { return String(dataset || ''); } })();
        if (accordion) {
          accordion.innerHTML = `
            <div class="row g-2">
              <div class="col-12 col-lg-6">
                <div class="card shadow-sm h-100">
                  <div class="card-header bg-white d-flex align-items-center justify-content-between">
                    <div class="fw-semibold"><i class="bi bi-graph-up-arrow me-2 text-primary"></i>Risultati</div>
                    ${metaLine ? `<div class="small text-muted">${escapeHtml(metaLine)}</div>` : ``}
                  </div>
                  <div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">
                    <div id="bilancioChartsContainer"></div>
                  </div>
                </div>
              </div>
              <div class="col-12 col-lg-6">
                <div class="card shadow-sm h-100">
                  <div class="card-header bg-white d-flex align-items-center justify-content-between">
                    <div class="fw-semibold"><i class="bi bi-braces me-2 text-primary"></i>Dettaglio tecnico</div>
                    <button class="btn btn-sm btn-outline-secondary" id="copyBilancioDatasetBtn"><i class="bi bi-clipboard me-1"></i>Copia JSON</button>
                  </div>
                  <div class="card-body custom-scrollbar" style="height: 56vh; overflow: auto;">
                    <pre class="mb-0" style="white-space: pre-wrap;"><code id="bilancioDatasetJson">${escapeHtml(pretty)}</code></pre>
                  </div>
                </div>
              </div>
            </div>
          `;
          renderBilancioCharts(dataset, document.getElementById('bilancioChartsContainer'));
          const copyBtn = document.getElementById('copyBilancioDatasetBtn');
          if (copyBtn) {
            copyBtn.addEventListener('click', () => {
              const raw = (document.getElementById('bilancioDatasetJson') || {}).textContent || '';
              if (navigator.clipboard && typeof navigator.clipboard.writeText === 'function') {
                navigator.clipboard.writeText(raw).catch(() => {});
              }
            });
          }
        }
      } catch (err) {
        if (accordion) accordion.innerHTML = `<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>Errore: ${escapeHtml(err.message || String(err))}</div>`;
      } finally {
        bilancioDatasetInFlight = false;
        if (loading) loading.classList.add('d-none');
        if (content) content.classList.remove('d-none');
        if (bilancioAnalysisBtn) bilancioAnalysisBtn.disabled = false;
        if (typeof updateFileListSelectionState === 'function') updateFileListSelectionState();
      }
    }

    if (bilancioAnalysisBtn) {
      bilancioAnalysisBtn.addEventListener('click', () => {
        const url = bilancioAnalysisBtn.dataset.url || '';
        const title = bilancioAnalysisBtn.dataset.title || '';
        runBilancioDatasetAnalysis(url, title);
      });
    }
    function renderBilanciDocs(docs) {
      bilanciDocsTbody.innerHTML = '';
      const toolbar = document.createElement('tr');
      toolbar.innerHTML = `<td colspan="4">
        <div class="d-flex align-items-center gap-2 mb-2">
          <input type="text" id="bilanciSearch" class="form-control form-control-sm" placeholder="Filtra per titolo/tag" style="max-width:280px">
          <select id="bilanciSort" class="form-select form-select-sm" style="max-width:200px">
            <option value="name_asc">Ordina: Nome ↑</option>
            <option value="name_desc">Ordina: Nome ↓</option>
            <option value="date_desc">Ordina: Data ↓</option>
            <option value="date_asc">Ordina: Data ↑</option>
          </select>
        </div>
      </td>`;
      bilanciDocsTbody.appendChild(toolbar);
      let current = docs.slice();
      const applyRender = () => {
        bilanciDocsTbody.querySelectorAll('tr.doc-row').forEach(el => el.remove());
        current.forEach(doc => {
          const tags = Array.isArray(doc.tags) ? doc.tags : [];
          const tagsHtml = tags.slice(0, 4).map(t => `<span class="badge bg-light text-dark border me-1">${t}</span>`).join('') || `<span class="text-muted">N/A</span>`;
          const tagsParam = encodeURIComponent(tags.join('|'));
          const metaLine = [
            doc.date ? `<span class="me-2"><i class="bi bi-calendar3 me-1"></i>${doc.date}</span>` : '',
            doc.docType ? `<span class="me-2"><i class="bi bi-file-earmark me-1"></i>${doc.docType}</span>` : ''
          ].filter(Boolean).join('');
          const tr = document.createElement('tr');
          tr.className = 'doc-row';
          tr.innerHTML = `
          <td class="text-center"><input type="checkbox" class="form-check-input bilanci-doc-check" data-url="${doc.link}" data-name="${doc.text}" data-date="${doc.date || ''}" data-type="${doc.docType || ''}" data-tags="${tagsParam}"></td>
          <td style="max-width:360px">
            <div class="text-truncate" title="${doc.text}"><i class="bi bi-file-earmark-text me-2 text-primary"></i>${doc.text}</div>
            <div class="small text-muted mt-1">${metaLine}</div>
          </td>
          <td>${tagsHtml}</td>
          <td class="text-end">
            <button class="btn btn-sm btn-outline-secondary me-1 bilanci-ai-btn" data-url="${doc.link}"><i class="bi bi-lightbulb"></i></button>
            <button class="btn btn-sm btn-primary bilanci-download-btn" data-url="${doc.link}"><i class="bi bi-download"></i></button>
          </td>
        `;
          bilanciDocsTbody.appendChild(tr);
        });
        bilanciDocsTbody.querySelectorAll('.bilanci-doc-check').forEach(cb => cb.addEventListener('change', updateBilanciSelectionCount));
        bilanciDocsTbody.querySelectorAll('.bilanci-ai-btn').forEach(btn => {
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const url = btn.dataset.url;
            analyzeDocument(url);
          });
        });
        bilanciDocsTbody.querySelectorAll('.bilanci-download-btn').forEach(btn => {
          btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const url = btn.dataset.url;
            window.open(`/api/download?url=${encodeURIComponent(url)}`, '_blank');
          });
        });
        updateBilanciSelectionCount();
      };
      applyRender();
      const searchEl = document.getElementById('bilanciSearch');
      const sortEl = document.getElementById('bilanciSort');
      searchEl.addEventListener('input', () => {
        const q = searchEl.value.toLowerCase();
        current = docs.filter(d => (d.text || '').toLowerCase().includes(q) || (Array.isArray(d.tags) ? d.tags.join(' ').toLowerCase().includes(q) : false));
        applyRender();
      });
      sortEl.addEventListener('change', () => {
        const v = sortEl.value;
        current.sort((a,b) => {
          if (v === 'name_asc') return (a.text||'').localeCompare(b.text||'');
          if (v === 'name_desc') return (b.text||'').localeCompare(a.text||'');
          if (v === 'date_desc') return (b.date||'').localeCompare(a.date||'');
          if (v === 'date_asc') return (a.date||'').localeCompare(b.date||'');
          return 0;
        });
        applyRender();
      });
      bilanciSelectAll.addEventListener('change', e => {
        const checked = e.target.checked;
        bilanciDocsTbody.querySelectorAll('.bilanci-doc-check').forEach(cb => cb.checked = checked);
        updateBilanciSelectionCount();
      });
    }
    if (bilanciPASelect) {
      bilanciPASelect.addEventListener('change', () => {
        if (bilanciLocked) {
          bilanciPASelect.value = currentPaCode || '';
          alert('La selezione dell\'amministrazione è bloccata');
          return;
        }
        const id = bilanciPASelect.value;
        bilanciDocsTbody.innerHTML = '';
        bilanciSelectedCount.textContent = '0';
        if (!id) return;
        const spinnerRow = document.createElement('tr');
        spinnerRow.innerHTML = `<td colspan="4"><div class="py-3 text-center"><div class="spinner-border text-primary"></div></div></td>`;
        bilanciDocsTbody.appendChild(spinnerRow);
        fetch(`/api/pa/${id}/analysis/strategic?theme=Bilanci`)
          .then(r => r.json())
          .then(data => {
            if (data && Array.isArray(data.items) && data.items.length > 0) {
              const mapped = data.items.map(it => ({ text: it.name, link: it.link, category: it.category, date: it.date || '', docType: it.doc_type || '', tags: it.tags || [] }));
              renderBilanciDocs(mapped);
            } else {
              return fetch(`/api/pa/${id}/audit/bilanci`).then(r => r.json()).then(data2 => {
                if (data2 && Array.isArray(data2.items) && data2.items.length > 0) {
                  const mapped2 = data2.items.map(it => ({ text: it.name, link: it.link, category: it.category, date: it.date || '', docType: it.doc_type || '', tags: it.tags || [] }));
                  renderBilanciDocs(mapped2);
                  return;
                }
                bilanciDocsTbody.innerHTML = `<tr><td colspan="4" class="text-muted">Nessun documento di bilancio trovato</td></tr>`;
              });
            }
          })
          .catch(() => {
            bilanciDocsTbody.innerHTML = `<tr><td colspan="4" class="text-danger">Errore caricamento documenti</td></tr>`;
          });
      });
    }
    if (bilanciRagBtn) {
      bilanciRagBtn.addEventListener('click', () => {
        if (!ragEnabled) {
          alert('Analisi RAG disabilitata dal server.');
          return;
        }
        const id = bilanciPASelect.value;
        const checks = Array.from(bilanciDocsTbody.querySelectorAll('.bilanci-doc-check:checked'));
        if (!id) {
          alert('Seleziona una PA');
          return;
        }
        if (checks.length === 0) {
          alert('Seleziona almeno un documento');
          return;
        }
        if (checks.length > 15) {
          alert('Seleziona al massimo 15 documenti');
          return;
        }
        const documents = checks.map(cb => {
          const tags = cb.dataset.tags ? decodeURIComponent(cb.dataset.tags).split('|').filter(Boolean) : [];
          return { url: cb.dataset.url, title: cb.dataset.name, doc_type: cb.dataset.type || '', tags, date: cb.dataset.date || '' };
        });
        const offcanvasEl = document.getElementById('ragOffcanvas');
        const loading = document.getElementById('ragLoading');
        const content = document.getElementById('ragContent');
        const accordion = document.getElementById('ragAccordion');
        loading.classList.remove('d-none');
        content.classList.add('d-none');
        accordion.innerHTML = '';
        bilanciRagBtn.disabled = true;
        fetch('/api/rag/sessions', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ pa_id: id, root_url: currentRootURL || '', documents: documents })
        }).then(async res => {
          const data = await res.json().catch(() => ({}));
          if (!res.ok) {
            accordion.innerHTML = `<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>${data.detail || 'Errore creazione sessione RAG'}</div>`;
            return;
          }
          const sessionId = data.session_id;
          const chatUrl = sessionId ? `/rag/chat.html?session=${encodeURIComponent(sessionId)}` : '';
          if (sessionId) {
            try {
              localStorage.setItem(`RAG_SELECTED_DOCS_${sessionId}`, JSON.stringify(documents));
            } catch (e) {}
          }
          accordion.innerHTML = `
            <div class="alert alert-success border-0 shadow-sm">
              <div class="fw-semibold mb-1">Sessione RAG creata</div>
              <div class="small">Fonti: ${data.sources} · Chunk: ${data.chunks}</div>
              <div class="mt-2"><a class="btn btn-sm btn-primary" href="${chatUrl}" target="_blank" rel="noopener">Apri Chat</a></div>
            </div>
          `;
          if (chatUrl) {
            window.open(chatUrl, '_blank', 'noopener');
          }
        }).catch(err => {
          accordion.innerHTML = `<div class="alert alert-danger"><i class="bi bi-exclamation-triangle me-2"></i>Errore: ${err.message}</div>`;
        }).finally(() => {
          bilanciRagBtn.disabled = false;
          loading.classList.add('d-none');
          content.classList.remove('d-none');
        });
      });
    }
    if (exportRagCsvBtn) {
      exportRagCsvBtn.addEventListener('click', () => {
        const accordion = document.getElementById('ragAccordion');
        const items = accordion.querySelectorAll('.accordion-item');
        const rows = [['Sezione','Contenuto']];
        items.forEach(it => {
          const title = it.querySelector('button').textContent.trim();
          const content = it.querySelector('.accordion-body').innerText.trim();
          rows.push([title, content]);
        });
        const csv = rows.map(r => r.map(v => `"${(v||'').replace(/"/g,'""')}"`).join(',')).join('\n');
        const blob = new Blob([csv], {type:'text/csv'});
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url; a.download = 'analisi_bilanci.csv'; a.click();
        setTimeout(()=>URL.revokeObjectURL(url), 1000);
      });
    }
    if (exportRagPdfBtn) {
      exportRagPdfBtn.addEventListener('click', () => {
        window.print();
      });
    }
    let debounceTimer;

    // --- Sync Logic ---
    function checkSyncStatus() {
        fetch('/api/sync/status')
            .then(res => res.json())
            .then(status => {
                updateSyncUI(status);
            })
            .catch(err => console.error('Sync check failed', err));
    }

    function updateSyncUI(status) {
        let color = 'bg-secondary';
        let text = 'Unknown';
        
        if (status.status === 'synced') {
            color = 'bg-success';
            text = `Aggiornato (${status.data_source})`;
        } else if (status.status === 'updating') {
            color = 'bg-warning text-dark';
            text = 'Aggiornamento in corso...';
        } else if (status.status === 'error') {
            color = 'bg-danger';
            text = 'Errore Sync';
        } else if (status.status === 'idle') {
            color = 'bg-info text-dark';
            text = 'Pronto';
        }
        
        syncIndicator.className = `badge ${color} me-2`;
        syncIndicator.textContent = text;
        syncIndicator.title = status.message || '';
    }

    refreshSyncBtn.addEventListener('click', () => {
        syncIndicator.className = 'badge bg-warning text-dark me-2';
        syncIndicator.textContent = 'Avvio Sync...';
        fetch('/api/sync', { method: 'POST' })
            .then(() => {
                // Poll status every second for a while
                let checks = 0;
                const interval = setInterval(() => {
                    checkSyncStatus();
                    checks++;
                    if (checks > 20) clearInterval(interval); // Stop polling after 20s
                }, 1000);
            });
    });

    // Initial check
    checkSyncStatus();
    setInterval(checkSyncStatus, 10000); // Poll every 10s

    // --- Search Logic ---
    let paSearchStatus = document.getElementById('pa-search-status');
    if (!paSearchStatus) {
        paSearchStatus = document.createElement('div');
        paSearchStatus.id = 'pa-search-status';
        paSearchStatus.className = 'small mt-2 d-none';
        if (searchResults && searchResults.parentElement) {
            searchResults.parentElement.appendChild(paSearchStatus);
        } else if (paSearchInput && paSearchInput.parentElement) {
            paSearchInput.parentElement.appendChild(paSearchStatus);
        }
    }
    function setSearchStatus(kind, message) {
        if (!paSearchStatus) return;
        const msg = String(message || '');
        if (!msg) {
            paSearchStatus.className = 'small mt-2 d-none';
            paSearchStatus.textContent = '';
            return;
        }
        const cls = kind === 'error' ? 'text-danger' : kind === 'loading' ? 'text-muted' : 'text-secondary';
        paSearchStatus.className = `small mt-2 ${cls}`;
        paSearchStatus.textContent = msg;
    }

    let adminSearchAbort = null;
    function loadAdministrations(query) {
        const q = String(query || '');
        if (q.length > 0 && q.length < 2) {
            setSearchStatus('idle', 'Digita almeno 2 caratteri per cercare.');
            renderSearchResults([]);
            return Promise.resolve();
        }
        if (adminSearchAbort) adminSearchAbort.abort();
        adminSearchAbort = new AbortController();
        setSearchStatus('loading', 'Caricamento amministrazioni...');
        return fetch(`/api/administrations?q=${encodeURIComponent(q)}&limit=10`, { signal: adminSearchAbort.signal })
            .then(async (res) => {
                const raw = await res.text();
                let data = null;
                try {
                    data = raw ? JSON.parse(raw) : null;
                } catch (_) {
                    console.warn('[IPA search] invalid JSON', { status: res.status, raw: raw && raw.slice ? raw.slice(0, 200) : raw });
                    throw new Error(`Risposta non valida dal server (${res.status})`);
                }
                if (!res.ok) {
                    const msg = data && (data.error || data.detail || data.message) ? (data.error || data.detail || data.message) : (raw || `HTTP ${res.status}`);
                    console.warn('[IPA search] request failed', { status: res.status, msg: String(msg) });
                    throw new Error(String(msg));
                }
                if (!data || !Array.isArray(data.data)) {
                    console.warn('[IPA search] unexpected payload shape', { status: res.status, keys: data ? Object.keys(data) : null });
                    throw new Error('Formato dati inatteso');
                }
                setSearchStatus('idle', '');
                renderSearchResults(data.data);
            })
            .catch((err) => {
                if (err && err.name === 'AbortError') return;
                console.error(err);
                setSearchStatus('error', 'Impossibile caricare le amministrazioni. Verifica backend/rete.');
                renderSearchResults([]);
            });
    }

    paSearchInput.addEventListener('focus', () => {
        if (bilanciLocked) return;
        clearTimeout(debounceTimer);
        loadAdministrations(paSearchInput.value || '');
    });

    paSearchInput.addEventListener('input', (e) => {
        if (bilanciLocked) return;
        const query = e.target.value || '';
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => loadAdministrations(query), 250);
    });

    document.addEventListener('click', (e) => {
        if (e.target === paSearchInput) return;
        if (searchResults.contains(e.target)) return;
        searchResults.classList.add('d-none');
    });

    function renderSearchResults(admins) {
        searchResults.innerHTML = '';
        if (!admins || admins.length === 0) {
            searchResults.classList.add('d-none');
            return;
        }

        admins.forEach(admin => {
            const item = document.createElement('a');
            item.href = '#';
            item.className = 'list-group-item list-group-item-action';
            item.innerHTML = `
                <div class="d-flex w-100 justify-content-between">
                    <h6 class="mb-1">${admin.name}</h6>
                    <small class="text-muted">${admin.region}</small>
                </div>
                <small class="text-muted">${admin.type} - ${admin.city}</small>
            `;
            item.onclick = (e) => {
                e.preventDefault();
                selectAdministration(admin);
            };
            searchResults.appendChild(item);
        });
        searchResults.classList.remove('d-none');
    }

    function selectAdministration(admin) {
        searchResults.classList.add('d-none');
        paSearchInput.value = admin.name;
        
        currentPaCode = admin.code;
        exportMenuBtn.disabled = false;
        if (allFilesBtn) allFilesBtn.disabled = true;
        if (treeRefreshBtn) treeRefreshBtn.disabled = true;
        currentRootURL = null;
        allFilesCache = null;
        hideTreeUpdatedBadge();
        hideIncongruence();

        const website = (() => {
            const w = String(admin.website || '').trim();
            if (!w) return '';
            if (w.startsWith('http://') || w.startsWith('https://')) return w;
            return `https://${w.replace(/^\/+/, '')}`;
        })();

        const addressParts = [];
        if (admin.address) addressParts.push(admin.address);
        const cityLine = [admin.cap, admin.city, admin.province].filter(Boolean).join(' ');
        if (cityLine) addressParts.push(cityLine);
        if (admin.region) addressParts.push(admin.region);

        paNameEl.textContent = admin.name;
        paAddressEl.textContent = addressParts.join(' — ') || 'N/A';
        paPecEl.textContent = admin.pec || admin.email || 'N/A';
        paWebsiteEl.href = website || '#';
        paWebsiteEl.textContent = website || (admin.website || 'N/A');
        paTypeEl.textContent = admin.type || 'N/A';
        paInfoCard.classList.remove('d-none');

        // --- Geocoding & Map Update ---
        const mapEl = document.getElementById('map');
        if (mapEl && mapEngine !== 'none') {
            mapEl.style.display = 'block';
        }
        const existingIframe = previewContainer.querySelector('iframe');
        if (existingIframe) existingIframe.style.display = 'none';
        setTimeout(refreshMap, 100);

        const query = `${admin.address || ''}, ${admin.city || ''}, ${admin.region || ''}, Italy`;
        if (mapEngine === 'google' && window.google) {
            const geocoder = new google.maps.Geocoder();
            geocoder.geocode({ address: query }, (results, status) => {
                if (status === 'OK' && results && results[0]) {
                    const loc = results[0].geometry.location;
                    if (currentMarker) currentMarker.setMap(null);
                    currentMarker = new google.maps.Marker({ position: loc, map });
                    map.setCenter(loc);
                    map.setZoom(13);
                }
            });
        } else if (mapEngine === 'leaflet' && window.L && map) {
            fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(query)}`)
                .then(res => res.json())
                .then(data => {
                    if (data && data.length > 0) {
                        const lat = parseFloat(data[0].lat);
                        const lon = parseFloat(data[0].lon);
                        if (currentMarker) map.removeLayer(currentMarker);
                        currentMarker = L.marker([lat, lon]).addTo(map);
                        currentMarker.bindPopup(`<b>${admin.name}</b><br>${admin.address}`).openPopup();
                        map.setView([lat, lon], 13);
                    }
                });
        } else if (mapEl) {
            mapEl.style.display = 'none';
        }

        // --- Fetch/Discover Transparency URL ---
        paSearchInput.disabled = true;
        syncIndicator.textContent = "Ricerca AT...";
        syncIndicator.className = "badge bg-info text-dark me-2";

        fetch(`/api/pa/${admin.code}/transparency-url`)
            .then(r => {
                if (!r.ok) throw new Error(`HTTP ${r.status}`);
                return r.json();
            })
            .then(data => {
                currentRootURL = normalizeHttpUrl(data.url);
                if (!currentRootURL) {
                    currentRootURL = normalizeHttpUrl(admin.website || '').replace(/\/$/, '') + '/amministrazione-trasparente';
                }
                paSearchInput.disabled = false;
                checkSyncStatus();
                if (currentRootURL) {
                    loadStructure(admin.code);
                } else {
                    treeContainer.innerHTML = '<p class="text-warning p-3"><i class="bi bi-exclamation-triangle me-2"></i>URL di trasparenza non disponibile per questa PA. Prova a cercare di nuovo.</p>';
                }
            })
            .catch(err => {
                console.error("Error discovering AT URL:", err);
                const fallbackUrl = normalizeHttpUrl(admin.website || '').replace(/\/$/, '');
                currentRootURL = fallbackUrl ? fallbackUrl + '/amministrazione-trasparente' : '';
                paSearchInput.disabled = false;
                checkSyncStatus();
                if (currentRootURL) {
                    loadStructure(admin.code);
                } else {
                    loadingSpinner.classList.add('d-none');
                    treeContainer.innerHTML = '<p class="text-danger p-3"><i class="bi bi-exclamation-triangle me-2"></i>Amministrazione non trovata. I dati IPA potrebbero essere in aggiornamento, riprova tra qualche secondo.</p>';
                }
            });
    }
    function isIgnoredTitle(s) {
        const t = String(s || '').trim();
        return t === '-' || t === '–' || t === '—';
    }

    function hideIncongruence() {
        if (incongruenceBanner) incongruenceBanner.classList.add('d-none');
    }

    function showIncongruence(message) {
        if (!incongruenceBanner || !incongruenceText) return;
        incongruenceText.textContent = message || 'Alcuni documenti possono risultare non visibili nella sezione selezionata.';
        incongruenceBanner.classList.remove('d-none');
    }

    async function ensureAllFilesLoaded(query) {
        if (!currentPaCode || !currentRootURL) throw new Error('missing_context');
        if (!query && allFilesCache) return allFilesCache;
        const q = query ? `&q=${encodeURIComponent(query)}` : '';
        const res = await fetch(`/api/pa/${currentPaCode}/files?url=${encodeURIComponent(currentRootURL)}&limit=20000${q}`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || `HTTP Error: ${res.status}`);
        if (!query) allFilesCache = data;
        return data;
    }

    async function showAllFiles(query) {
        hideIncongruence();
        previewTitle.textContent = query ? `Documenti (lista) — filtro: ${query}` : 'Documenti (lista)';
        metadataFooter.innerHTML = '';
        openExternalBtn.classList.add('d-none');
        const mapEl = document.getElementById('map');
        let iframe = previewContainer.querySelector('iframe');
        mapEl.style.display = 'none';
        if (iframe) iframe.style.display = 'none';
        fileListView.classList.remove('d-none');
        fileListView.innerHTML = '<div class="text-muted small">Caricamento documenti...</div>';
        const payload = await ensureAllFilesLoaded(query);
        const files = (payload.files || []).map(f => ({
            type: 'file',
            title: f.title,
            url: f.url,
            meta: { page_title: f.title, anchor_text: f.path }
        }));
        if (files.length === 0) {
            fileListView.innerHTML = '<div class="text-muted">Nessun documento disponibile.</div>';
            return;
        }
        renderFileList(files);
    }

    function handleStructureRoot(paId, rootNode) {
        loadingSpinner.classList.add('d-none');
        treeDebug('loadStructure.received', { paId, kind: Array.isArray(rootNode) ? 'array' : typeof rootNode });
        hideIncongruence();
        if (!rootNode) {
            treeContainer.innerHTML = '<div class="ps-3 text-danger">Struttura non valida: risposta vuota</div>';
            return;
        }
        if (!Array.isArray(rootNode) && rootNode && rootNode.url) {
            currentRootURL = normalizeHttpUrl(rootNode.url);
            if (allFilesBtn) allFilesBtn.disabled = false;
            if (treeRefreshBtn) treeRefreshBtn.disabled = false;
        }

        // ── Persist PA context for /trasparenza page & enable nav link ──
        try {
            sessionStorage.setItem('pa_context', JSON.stringify({
                code: currentPaCode,
                name: paNameEl ? paNameEl.textContent : '',
                rootURL: currentRootURL,
                ts: Date.now()
            }));
            const navLink = document.getElementById('nav-trasparenza');
            if (navLink) {
                navLink.removeAttribute('style');
                navLink.classList.remove('tw-pointer-events-none', 'tw-text-[#AAAAAA]');
                navLink.classList.add('tw-text-[#333333]');
                navLink.title = 'Visualizza la struttura AT per articoli';
                navLink.innerHTML = '<i class="bi bi-diagram-3 tw-mr-1"></i> Struttura Trasparenza';
            }
        } catch (_) {}

        if (Array.isArray(rootNode)) {
            if (rootNode.length === 0) {
                treeContainer.innerHTML = '<div class="ps-3 text-muted">Nessun elemento al primo livello</div>';
                return;
            }
            renderTree(rootNode, treeContainer, 0);
            if (treeUpdatedBadgeAfterLoad) {
                treeUpdatedBadgeAfterLoad = false;
                showTreeUpdatedBadge(6500);
            }
            return;
        }
        const rootKey = nodeKey(rootNode, 'root');
        expandedNodes.add(rootKey);
        renderTree([rootNode], treeContainer, 0);
        if (treeUpdatedBadgeAfterLoad) {
            treeUpdatedBadgeAfterLoad = false;
            showTreeUpdatedBadge(6500);
        }
    }

    function loadStructure(paId, opts = {}) {
        const forceFresh = Object.prototype.hasOwnProperty.call(opts || {}, 'forceFresh') ? !!opts.forceFresh : structureFresh;
        const preserveExpanded = !!(opts && opts.preserveExpanded);
        const preserveSelection = !!(opts && opts.preserveSelection);
        const expandedSnapshot = preserveExpanded ? new Set(Array.from(expandedNodes)) : null;
        const selectionSnapshot = preserveSelection ? selectedNodeKey : null;

        treeDebug('loadStructure.start', { paId, fresh: forceFresh, preserveExpanded, preserveSelection });
        if (treeDebugEnabled) {
            console.group('loadStructure');
            console.log('Loading structure for PA:', paId);
        }
        
        treeContainer.innerHTML = '';
        loadingSpinner.classList.remove('d-none');
        hideTreeUpdatedBadge();
        if (!preserveExpanded) expandedNodes.clear();
        if (!preserveSelection) selectedNodeKey = null;
        if (treeRefreshBtn) treeRefreshBtn.disabled = true;
        if (structureLoadAbort) structureLoadAbort.abort();
        structureLoadAbort = new AbortController();
        
        const freshParam = forceFresh ? 'fresh=1' : '';
        const schemaParam = 'schema=tabella1';
        const urlParam = currentRootURL ? `url=${encodeURIComponent(currentRootURL)}` : '';
        const params = [urlParam, freshParam, schemaParam].filter(Boolean).join('&');
        fetch(`/api/pa/${paId}/structure${params ? `?${params}` : ''}`, { signal: structureLoadAbort.signal })
            .then(async response => {
                if (!response.ok) {
                    let errorMessage = `HTTP Error: ${response.status}`;
                    try {
                        const errorData = await response.json();
                        if (errorData.detail) errorMessage = errorData.detail;
                    } catch (e) {}
                    throw new Error(errorMessage);
                }
                return response.json();
            })
            .then(rootNode => {
                if (expandedSnapshot) {
                    expandedNodes.clear();
                    expandedSnapshot.forEach(k => expandedNodes.add(k));
                }
                if (selectionSnapshot) selectedNodeKey = selectionSnapshot;
                handleStructureRoot(paId, rootNode);
            })
            .catch(err => {
                if (err && err.name === 'AbortError') return;
                treeUpdatedBadgeAfterLoad = false;
                treeError('loadStructure.error', { paId, message: err && err.message ? err.message : String(err) });
                if (treeDebugEnabled) console.error('Structure load failed:', err);
                loadingSpinner.classList.add('d-none');
                treeContainer.innerHTML = `<p class="text-danger p-3">Errore: ${err.message}</p>`;
            })
            .finally(() => {
                treeDebug('loadStructure.done', { paId });
                if (treeRefreshBtn) treeRefreshBtn.disabled = !(currentPaCode && currentRootURL) || crawlInFlight;
                if (treeDebugEnabled) console.groupEnd();
            });
    }

    let treeRefreshBtnOriginalHtml = null;
    function setTreeRefreshBusy(isBusy) {
        if (!treeRefreshBtn) return;
        if (isBusy) {
            if (treeRefreshBtnOriginalHtml == null) treeRefreshBtnOriginalHtml = treeRefreshBtn.innerHTML;
            treeRefreshBtn.disabled = true;
            treeRefreshBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
        } else {
            treeRefreshBtn.innerHTML = treeRefreshBtnOriginalHtml != null ? treeRefreshBtnOriginalHtml : treeRefreshBtn.innerHTML;
            treeRefreshBtnOriginalHtml = null;
            treeRefreshBtn.disabled = !(currentPaCode && currentRootURL) || crawlInFlight;
        }
    }

    function openCrawlConfirmModal() {
        if (!currentPaCode || !currentRootURL) {
            alert('Seleziona una PA e carica la struttura prima di aggiornare.');
            return;
        }
        if (crawlInFlight) return;

        if (crawlConfirmContext) {
            const urlSafe = escapeHtml(currentRootURL);
            crawlConfirmContext.innerHTML = `<div class="text-muted">PA: <strong>${escapeHtml(currentPaCode)}</strong><br>Root: <a href="${urlSafe}" target="_blank" rel="noopener noreferrer">${urlSafe}</a></div>`;
        }

        if (crawlConfirmModalEl && window.bootstrap && bootstrap.Modal) {
            const modal = bootstrap.Modal.getOrCreateInstance(crawlConfirmModalEl);
            modal.show();
            return;
        }

        const ok = confirm('Aggiornare la struttura con crawl on demand? (stimato 1–3 minuti)');
        if (ok) startCrawlOnDemand();
    }

    async function startCrawlOnDemand() {
        if (!currentPaCode || !currentRootURL) return;
        if (crawlInFlight) return;

        const paId = String(currentPaCode);
        const rootUrl = String(currentRootURL);
        const startedAt = Date.now();
        crawlInFlight = true;
        hideTreeUpdatedBadge();
        setTreeRefreshBusy(true);
        if (crawlConfirmBtn) crawlConfirmBtn.disabled = true;
        if (loadingSpinner) loadingSpinner.classList.remove('d-none');
        let reloadTriggered = false;

        try {
            const res = await fetchWithTimeout(
                `/api/pa/${encodeURIComponent(paId)}/crawl`,
                {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url: rootUrl }),
                },
                5 * 60 * 1000
            );
            const data = await res.json().catch(() => ({}));
            if (!res.ok) {
                const msg = (data && (data.detail || data.error || data.message)) ? (data.detail || data.error || data.message) : `HTTP Error: ${res.status}`;
                throw new Error(String(msg));
            }

            allFilesCache = null;

            if (currentPaCode === paId && normalizeHttpUrl(currentRootURL) === normalizeHttpUrl(rootUrl)) {
                treeUpdatedBadgeAfterLoad = true;
                loadStructure(paId, { forceFresh: true, preserveExpanded: true, preserveSelection: true });
                reloadTriggered = true;
            }

            treeDebug('crawl.on_demand.done', { paId, ms: Date.now() - startedAt });
        } catch (err) {
            const msg = err && err.name === 'AbortError' ? 'Timeout o annullato.' : (err && err.message ? err.message : String(err));
            treeError('crawl.on_demand.error', { paId, message: msg });
            alert(`Aggiornamento fallito: ${msg}`);
        } finally {
            crawlInFlight = false;
            if (crawlConfirmBtn) crawlConfirmBtn.disabled = false;
            setTreeRefreshBusy(false);
            if (!reloadTriggered && loadingSpinner) loadingSpinner.classList.add('d-none');
        }
    }

    if (treeRefreshBtn) {
        treeRefreshBtn.addEventListener('click', (e) => {
            e.preventDefault();
            openCrawlConfirmModal();
        });
    }
    if (crawlConfirmBtn) {
        crawlConfirmBtn.addEventListener('click', (e) => {
            e.preventDefault();
            if (crawlConfirmModalEl && window.bootstrap && bootstrap.Modal) {
                const modal = bootstrap.Modal.getOrCreateInstance(crawlConfirmModalEl);
                modal.hide();
            }
            startCrawlOnDemand();
        });
    }

    function normalizeTitle(s) {
      return String(s || '').trim();
    }

    function isGenericNavigationTitle(s) {
      const t = normalizeTitle(s).toLowerCase();
      if (!t) return true;
      if (t === 'navigazione') return true;
      if (t === 'menu') return true;
      if (t === 'home') return true;
      if (t.includes('vai al contenuto')) return true;
      return false;
    }

    function displayTitle(node) {
      if (!node) return '(senza titolo)';
      const current = normalizeTitle(node.title || node.text);
      if (!isGenericNavigationTitle(current)) return current || '(senza titolo)';

      const metaTitle = node.meta && normalizeTitle(node.meta.page_title || node.meta.title);
      if (metaTitle && !isGenericNavigationTitle(metaTitle)) return metaTitle;

      const urlStr = node.url ? String(node.url) : '';
      if (urlStr) {
        try {
          const u = new URL(urlStr);
          const parts = u.pathname.split('/').filter(Boolean);
          let last = parts.length ? parts[parts.length - 1] : '';
          try { last = decodeURIComponent(last); } catch(e) {}
          last = last.replace(/[-_]+/g, ' ').replace(/\s+/g, ' ').trim();
          if (last) return last.charAt(0).toUpperCase() + last.slice(1);
        } catch (e) {}
      }

      return current || '(senza titolo)';
    }

    function nodeKey(node, fallbackKey) {
      if (!node) return fallbackKey || 'undefined';
      return node.id || node.url || node.text || fallbackKey || 'undefined';
    }

    function renderTree(nodes, container, level = 0) {
        if (!container || !nodes) return;
        const startedAt = performance.now();
        
        try {
            if (!Array.isArray(nodes)) nodes = [nodes];
            
            // Initial clear for the level
            container.innerHTML = '';
            
            // Filter and Flatten ignored titles
            const visibleNodes = [];
            nodes.forEach(n => {
                if (!n) return;
                const t = (n.title || (n.meta && n.meta.page_title) || '').trim();
                if (isIgnoredTitle(t)) {
                    if (Array.isArray(n.children)) {
                        n.children.forEach(ch => visibleNodes.push(ch));
                    }
                } else {
                    visibleNodes.push(n);
                }
            });

            if (visibleNodes.length === 0) return;

            const ul = document.createElement('ul');
            ul.className = 'list-unstyled ps-3';
            
            visibleNodes.forEach((node, index) => {
                const li = document.createElement('li');
                li.className = 'mb-1';
                
                const content = document.createElement('div');
                content.className = 'd-flex align-items-center p-1 rounded tree-node-content';
                content.style.cursor = 'pointer';

                const isFolder = node.type === 'page';
                const key = nodeKey(node, `node_${level}_${index}`);
                
                // Active state
                if (selectedNodeKey === key) content.classList.add('bg-light', 'border-start', 'border-primary', 'border-3');

                const arrow = document.createElement('i');
                if (isFolder) {
                    const isExpanded = expandedNodes.has(key);
                    arrow.className = `bi bi-chevron-${isExpanded ? 'down' : 'right'} me-2 text-muted`;
                } else {
                    arrow.className = 'bi bi-dot me-2 text-muted';
                }
                
                const icon = document.createElement('i');
                if (isFolder) {
                    icon.className = 'bi bi-folder2-open me-2 text-warning';
                } else {
                    const ext = fileExtFromURL(node.url);
                    if (ext === 'pdf') icon.className = 'bi bi-file-earmark-pdf me-2 text-danger';
                    else if (['xls', 'xlsx', 'csv'].includes(ext)) icon.className = 'bi bi-file-earmark-excel me-2 text-success';
                    else if (['doc', 'docx'].includes(ext)) icon.className = 'bi bi-file-earmark-word me-2 text-primary';
                    else icon.className = 'bi bi-file-earmark-text me-2 text-secondary';
                }
                
                const text = document.createElement('span');
                text.className = 'text-truncate';
                text.textContent = displayTitle(node);
                
                content.appendChild(arrow);
                content.appendChild(icon);
                content.appendChild(text);
                
                if (!isFolder && node.url) {
                    const actions = document.createElement('span');
                    actions.className = 'ms-auto d-flex align-items-center d-none d-md-flex';
                    
                    const aiBtn = document.createElement('button');
                    aiBtn.className = 'btn btn-link btn-sm p-0 me-2 text-warning';
                    aiBtn.innerHTML = '<i class="bi bi-stars"></i>';
                    aiBtn.onclick = (e) => { e.stopPropagation(); analyzeDocument(node.url); };
                    
                    const dlLink = document.createElement('a');
                    dlLink.href = `/api/download?url=${encodeURIComponent(node.url)}`;
                    dlLink.className = 'text-muted';
                    dlLink.innerHTML = '<i class="bi bi-download"></i>';
                    dlLink.onclick = (e) => e.stopPropagation();
                    
                    actions.appendChild(aiBtn);
                    actions.appendChild(dlLink);
                    content.appendChild(actions);
                }
                
                const childrenContainer = document.createElement('div');
                const isExpanded = expandedNodes.has(key);
                childrenContainer.className = isExpanded ? '' : 'd-none';
                childrenContainer.dataset.level = String(level + 1);
                
                content.onclick = (e) => {
                    e.stopPropagation();
                    document.querySelectorAll('.tree-node-content').forEach(el => el.classList.remove('bg-light', 'border-start', 'border-primary', 'border-3'));
                    content.classList.add('bg-light', 'border-start', 'border-primary', 'border-3');
                    selectedNodeKey = key;
                    try {
                        const parts = [
                            key,
                            displayTitle(node),
                            node && node.meta ? (node.meta.anchor_text || node.meta.page_title || '') : '',
                            node && node.url ? String(node.url) : ''
                        ].filter(Boolean);
                        currentBranchHint = parts.join(' | ');
                    } catch (_) {
                        currentBranchHint = '';
                    }
                    showPreview(node);
                    if (isFolder) toggleNode(node, key, arrow, childrenContainer);
                };

                li.appendChild(content);
                li.appendChild(childrenContainer);
                ul.appendChild(li);

                if (isExpanded && node.children && node.children.length > 0) {
                    renderTree(node.children, childrenContainer, level + 1);
                }
            });

            container.appendChild(ul);
            
            const elapsed = performance.now() - startedAt;
            if (level === 0) treeDebug('renderTree.complete', { nodes: visibleNodes.length, time: elapsed });
        } catch (err) {
            treeError('renderTree.failed', { level, error: err.message });
            container.innerHTML = `<div class="text-danger small">Errore rendering: ${err.message}</div>`;
        }
    }

    function toggleNode(node, key, arrowIcon, container) {
        const isExpanded = arrowIcon.classList.contains('bi-chevron-down');

        if (isExpanded) {
            arrowIcon.className = 'bi bi-chevron-right me-2 text-muted';
            container.classList.add('d-none');
            expandedNodes.delete(key);
            return;
        }

        arrowIcon.className = 'bi bi-chevron-down me-2 text-muted';
        container.classList.remove('d-none');
        expandedNodes.add(key);

        const currentLevel = Number(container.dataset.level || '1');
        if (node.children && node.children.length > 0) {
            if (container.childElementCount === 0) {
                renderTree(node.children, container, currentLevel);
            }
            return;
        }

        if (node.type === 'page' && node.url && !node._loaded && currentPaCode) {
            node._loaded = true;
            container.innerHTML = '<div class="ps-4 text-muted fst-italic small">Caricamento...</div>';
            const qp = `url=${encodeURIComponent(node.url)}&schema=tabella1${structureFresh ? '&fresh=1' : ''}`;
            fetch(`/api/pa/${currentPaCode}/structure?${qp}`)
                .then(r => {
                    if (!r.ok) throw new Error(`HTTP Error: ${r.status}`);
                    return r.json();
                })
                .then(data => {
                    const children = Array.isArray(data) ? data : (data && Array.isArray(data.children) ? data.children : []);
                    node.children = children;
                    container.innerHTML = '';
                    if (children.length > 0) {
                        renderTree(children, container, currentLevel);
                    } else {
                        container.innerHTML = '<div class="ps-4 text-muted fst-italic small">Nessun elemento</div>';
                    }
                })
                .catch(err => {
                    container.innerHTML = `<div class="ps-4 text-danger fst-italic small">Errore: ${err.message}</div>`;
                });
            return;
        }

        if (container.innerHTML === '') {
            container.innerHTML = '<div class="ps-4 text-muted fst-italic small">Nessun elemento</div>';
        }
    }

    function showPreview(node) {
        previewTitle.textContent = displayTitle(node);
      updateBilancioAnalysisButton(node);
        
        let metaHtml = '';
        if (node.meta) {
            const fmtDate = (d) => {
                try { return new Date(d).toLocaleDateString('it-IT', { day: 'numeric', month: 'long', year: 'numeric' }); } 
                catch(e) { return d; }
            };

            metaHtml += `<div class="metadata-container p-2" style="font-size: 0.9rem;">`;

            metaHtml += `<h6 class="text-primary border-bottom pb-1 mb-2">Metadati Obbligatori</h6>`;
            metaHtml += `<div class="mb-3">${renderRequiredMetaBadges(node)}</div>`;

            metaHtml += `<h6 class="text-primary border-bottom pb-1 mb-2">Metadati Business</h6>`;
            metaHtml += `<div class="mb-3">${renderBusinessMetaBadges(node)}</div>`;

            metaHtml += `<h6 class="text-primary border-bottom pb-1 mb-2">Informazioni Generali</h6>`;
            metaHtml += `<p class="mb-1"><strong>Titolo:</strong> ${escapeHtml(node.meta.page_title || displayTitle(node))}</p>`;
            metaHtml += `<p class="mb-3"><strong>Descrizione:</strong> ${escapeHtml(node.meta.anchor_text || 'Nessuna descrizione disponibile.')}</p>`;

            // Section 2: Responsibility
            if (node.meta.author) {
                metaHtml += `<h6 class="text-primary border-bottom pb-1 mb-2">Responsabilità</h6>`;
                metaHtml += `<p class="mb-3"><strong>Autore/Ufficio:</strong> ${escapeHtml(node.meta.author)}</p>`;
            }

            // Section 3: Dates
            metaHtml += `<h6 class="text-primary border-bottom pb-1 mb-2">Cronologia</h6>`;
            metaHtml += `<div class="row">`;
            const lastModified = node.meta.last_modified || node.meta.http_last_modified;
            if (lastModified) 
                metaHtml += `<div class="col-6 mb-1"><small class="text-muted">Ultima Modifica:</small><br>${escapeHtml(fmtDate(lastModified))}</div>`;
            metaHtml += `</div>`;

            metaHtml += `</div>`;
        } else {
            metaHtml = '<span class="text-muted">Nessun metadato descrittivo disponibile</span>';
        }
        
        metadataFooter.innerHTML = metaHtml;

        // View Logic
        const files = collectFiles(node);
        const mapEl = document.getElementById('map');
        let iframe = previewContainer.querySelector('iframe');
        
        // Hide all initially
        mapEl.style.display = 'none';
        fileListView.classList.add('d-none');
        if (iframe) iframe.style.display = 'none';
        openExternalBtn.classList.add('d-none');
        hideIncongruence();

        if (files.length > 0) {
            renderFileList(files);
            fileListView.classList.remove('d-none');
        } else if (node.url) {
            openExternalBtn.href = node.url;
            openExternalBtn.classList.remove('d-none');
            
            if (!iframe) {
                iframe = document.createElement('iframe');
                iframe.className = "w-100 h-100 border-0";
                previewContainer.appendChild(iframe);
            }
            iframe.src = node.url;
            iframe.style.display = 'block';
            const t = displayTitle(node).toLowerCase();
            const u = String(node.url || '').toLowerCase();
            if (u.includes('anticorruzione.it') || t.includes('piano degli indicatori')) {
                const query = displayTitle(node);
                ensureAllFilesLoaded(query)
                    .then(payload => {
                        if ((payload.files || []).length > 0) {
                            showIncongruence('La sezione selezionata potrebbe non esporre link diretti ai documenti (o farlo in modo non strutturato). Apri la lista documenti per vedere i file trovati sotto “Amministrazione Trasparente”.');
                            if (incongruenceShowFiles) {
                                incongruenceShowFiles.dataset.query = query;
                            }
                        }
                    })
                    .catch(() => {});
            }
        } else {
            // Fallback to Map
            mapEl.style.display = 'block';
        }
    }

    function collectFiles(node) {
        let files = [];
        if (node.type === 'file' && node.url) {
            files.push(node);
        }
        if (node.children) {
            node.children.forEach(child => {
                // Recursive collection to ensure nested files are found
                files = files.concat(collectFiles(child));
            });
        }
        return files;
    }

    function renderFileList(files) {
        fileListView.innerHTML = '';
        const filesForRender = Array.isArray(files) ? files : [];
        const table = document.createElement('table');
        table.className = 'table table-hover mb-0 align-middle';
        
        table.innerHTML = `
            <thead class="table-light sticky-top">
                <tr>
                    <th style="width: 40px;" class="text-center">
                        <input type="checkbox" class="form-check-input" id="selectAllFiles">
                    </th>
                    <th>
                        <div class="d-flex justify-content-between align-items-center">
                            <span>Documento (File)</span>
                            <div class="d-flex align-items-center gap-2">
                              <button class="btn btn-sm btn-outline-secondary shadow-sm opacity-75" id="bilancioDatasetBtn" disabled title="Seleziona esattamente 1 documento di bilancio (PDF/XLS/XLSX/CSV)">
                                  <i class="bi bi-bar-chart-line"></i> Analisi Bilancio
                              </button>
                              <button class="btn btn-sm btn-warning d-none shadow-sm" id="globalRagBtn">
                                  <i class="bi bi-stars"></i> Analisi RAG <span id="selectedCount" class="badge bg-dark rounded-pill ms-1">0</span>
                              </button>
                            </div>
                        </div>
                    </th>
                    <th style="width: 260px;">Metadati</th>
                    <th>Tipo</th>
                    <th style="width: 140px;" class="text-end">Azioni</th>
                </tr>
            </thead>
            <tbody></tbody>
        `;
        
        const tbody = table.querySelector('tbody');
        const selectAll = table.querySelector('#selectAllFiles');
        const globalRagBtn = table.querySelector('#globalRagBtn');
        const bilancioDatasetBtn = table.querySelector('#bilancioDatasetBtn');
        const selectedCountEl = table.querySelector('#selectedCount');

        const updateSelection = () => {
            const checked = tbody.querySelectorAll('.file-check:checked');
            const count = checked.length;
            selectedCountEl.textContent = count;
            if (count > 0 && ragEnabled) {
                globalRagBtn.classList.remove('d-none');
            } else {
                globalRagBtn.classList.add('d-none');
            }
            if (bilancioDatasetBtn) {
              const ok = (() => {
                if (!currentPaCode) return false;
                if (count !== 1) return false;
                const cb = checked[0];
                const u = String(cb.dataset.url || '').trim();
                const file = filesForRender.find(f => String(f.url || '') === u) || null;
                if (!file) return false;
                const node = { type: 'file', url: file.url, title: file.title, text: file.text, meta: file.meta || {} };
                return isBilancioNode(node);
              })();

              bilancioDatasetBtn.disabled = (!ok) || bilancioDatasetInFlight;
              bilancioDatasetBtn.classList.toggle('btn-outline-success', ok);
              bilancioDatasetBtn.classList.toggle('btn-outline-secondary', !ok);
              bilancioDatasetBtn.classList.toggle('opacity-75', !ok);
              bilancioDatasetBtn.classList.toggle('fw-semibold', ok);
              bilancioDatasetBtn.title = ok
                ? 'Avvia Analisi Bilancio'
                : 'Seleziona esattamente 1 documento di bilancio (keyword bilancio/consuntivo/preventivo + PDF/XLS/XLSX/CSV/ZIP)';
            }
            if (filesForRender.length > 0) {
                selectAll.checked = count === filesForRender.length;
                selectAll.indeterminate = count > 0 && count < filesForRender.length;
            }
        };
        updateFileListSelectionState = updateSelection;

        selectAll.addEventListener('change', (e) => {
            const isChecked = e.target.checked;
            tbody.querySelectorAll('.file-check').forEach(cb => cb.checked = isChecked);
            updateSelection();
        });

        globalRagBtn.addEventListener('click', () => {
            if (!ragEnabled) {
                alert('Analisi RAG disabilitata dal server.');
                return;
            }
            const selectedFiles = [];
            tbody.querySelectorAll('.file-check:checked').forEach(cb => {
                selectedFiles.push({
                    link: cb.dataset.url,
                    text: cb.dataset.name
                });
            });
            startRAGAnalysis(selectedFiles);
        });

        if (bilancioDatasetBtn) {
          bilancioDatasetBtn.addEventListener('click', () => {
            if (bilancioDatasetBtn.disabled) return;
            const checked = tbody.querySelectorAll('.file-check:checked');
            if (checked.length !== 1) return;
            const cb = checked[0];
            const url = String(cb.dataset.url || '').trim();
            const title = String(cb.dataset.name || '').trim();
            runBilancioDatasetAnalysis(url, title);
          });
        }

        updateSelection();

        filesForRender.forEach(file => {
            const tr = document.createElement('tr');
            const requiredBadges = renderRequiredMetaBadges(file, true);
            const businessBadges = renderBusinessMetaBadges(file, true);
            tr.innerHTML = `
                <td class="text-center">
                    <input type="checkbox" class="form-check-input file-check" data-url="${escapeHtml(file.url)}" data-name="${escapeHtml(file.title)}">
                </td>
                <td class="text-truncate" style="max-width: 300px;" title="${escapeHtml(file.title)}">
                    <i class="bi bi-file-earmark-text me-2 text-primary"></i>
                    ${escapeHtml(file.title)}
                </td>
                <td><div class="d-flex flex-wrap">${requiredBadges}${businessBadges}</div></td>
                <td>${renderDocTypeBadge(file.url)}</td>
                <td class="text-end">
                    ${isSchemaCandidate(file.url) ? `<button class="btn btn-sm btn-outline-warning me-1 schema-eval-btn" data-url="${escapeHtml(file.url)}" data-title="${escapeHtml(file.title)}" title="Valuta Schema ANAC"><i class="bi bi-file-earmark-code"></i></button>` : ''}
                    <button class="btn btn-sm btn-outline-secondary me-1 ai-btn" data-url="${file.url}" title="Sintesi Veloce">
                        <i class="bi bi-lightbulb"></i>
                    </button>
                    <button class="btn btn-sm btn-primary download-btn" data-url="${file.url}" title="Scarica">
                        <i class="bi bi-download"></i>
                    </button>
                </td>
            `;
            tbody.appendChild(tr);

            // Click row to toggle check (excluding buttons)
            tr.addEventListener('click', (e) => {
                if (!['BUTTON', 'I', 'INPUT', 'A'].includes(e.target.tagName)) {
                    const cb = tr.querySelector('.file-check');
                    cb.checked = !cb.checked;
                    updateSelection();
                }
            });
            tr.querySelector('.file-check').addEventListener('change', updateSelection);
        });

        fileListView.appendChild(table);

        // Listeners for buttons
        fileListView.querySelectorAll('.schema-eval-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const btnEl = e.target.closest('button');
                evaluateSingleFileSchema(btnEl.dataset.url, btnEl.dataset.title, btnEl);
            });
        });

        fileListView.querySelectorAll('.ai-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const btnEl = e.target.closest('button');
                analyzeDocument(btnEl.dataset.url);
            });
        });

        fileListView.querySelectorAll('.download-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                e.stopPropagation();
                const btnEl = e.target.closest('button');
                const url = btnEl.dataset.url;
                
                const originalHtml = btnEl.innerHTML;
                btnEl.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
                btnEl.disabled = true;

                const downloadUrl = `/api/download?url=${encodeURIComponent(url)}`;
                const tempFrame = document.createElement('iframe');
                tempFrame.style.display = 'none';
                tempFrame.src = downloadUrl;
                document.body.appendChild(tempFrame);
                
                setTimeout(() => {
                    btnEl.innerHTML = originalHtml;
                    btnEl.disabled = false;
                    setTimeout(() => document.body.removeChild(tempFrame), 60000);
                }, 2000);
            });
        });
    }

    async function startRAGAnalysis(files) {
        const pdfs = files.filter(f => /\.pdf($|[/?])/i.test((f.link || '').toLowerCase()));
        if (pdfs.length === 0) {
            const offcanvasEl = document.getElementById('ragOffcanvas');
            const offcanvas = new bootstrap.Offcanvas(offcanvasEl);
            offcanvas.show();
            const accordion = document.getElementById('ragAccordion');
            document.getElementById('ragFileCount').textContent = `0 file selezionati`;
            document.getElementById('ragLoading').classList.add('d-none');
            document.getElementById('ragContent').classList.remove('d-none');
            accordion.innerHTML = `<div class="alert alert-warning border-0 shadow-sm">
                <i class="bi bi-exclamation-circle me-2"></i>
                Nessun PDF selezionato. Seleziona file PDF dalla lista.
            </div>`;
            return;
        }
        if (pdfs.length > 15) {
            alert('Seleziona al massimo 15 PDF');
            return;
        }
        const offcanvasEl = document.getElementById('ragOffcanvas');
        const offcanvas = new bootstrap.Offcanvas(offcanvasEl);
        offcanvas.show();

        const loading = document.getElementById('ragLoading');
        const content = document.getElementById('ragContent');
        const fileCountEl = document.getElementById('ragFileCount');
        const accordion = document.getElementById('ragAccordion');

        loading.classList.remove('d-none');
        content.classList.add('d-none');
        fileCountEl.textContent = `${pdfs.length} file selezionati`;
        accordion.innerHTML = '';

        try {
            const res = await fetch('/api/pipeline/rag/pdf', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({files: pdfs})
            });

            if (!res.ok) {
                let msg = '';
                try {
                    const text = await res.text();
                    let errData = {};
                    try { errData = text ? JSON.parse(text) : {}; } catch (_) {}
                    const d = errData.detail;
                    if (typeof d === 'string') msg = d;
                    else if (errData.error) msg = errData.error;
                    else if (d && typeof d === 'object' && d.error) msg = d.error + (d.detail ? ': ' + d.detail : '');
                    else if (d && Array.isArray(d)) msg = d.join('; ');
                    else if (text && text.length < 400 && !text.trimStart().startsWith('<')) msg = text.trim().slice(0, 300);
                } catch (_) {}
                if (!msg) msg = 'Errore HTTP ' + res.status;
                throw new Error(msg);
            }

            const data = await res.json();
            try {
              const modelUsedEl = document.getElementById('ragModelUsed');
              const modelHintEl = document.getElementById('ragModelHint');
              const model = data && data.meta && data.meta.model ? displayModelName(data.meta.model) : '';
              if (modelUsedEl) {
                modelUsedEl.textContent = model ? `Modello: ${model}` : '';
                modelUsedEl.classList.toggle('d-none', !model);
              }
              if (modelHintEl) {
                modelHintEl.textContent = model ? `Modello in uso: ${model}` : 'Analisi in corso...';
              }
            } catch (_) {}
            let sections = [];

            if (data.sections) {
                sections = data.sections;
            } else if (data.raw_result || data.report) {
                // Fallback for non-JSON response
                accordion.innerHTML = `<div class="p-3 bg-white rounded">${parseMarkdown(data.raw_result || data.report)}</div>`;
                return;
            }

            sections.forEach((sec, idx) => {
                const isFirst = idx === 0;
                const item = document.createElement('div');
                item.className = 'accordion-item border-0 mb-2 shadow-sm rounded overflow-hidden';
                item.innerHTML = `
                    <h2 class="accordion-header">
                        <button class="accordion-button ${isFirst ? '' : 'collapsed'} fw-bold" type="button" data-bs-toggle="collapse" data-bs-target="#collapse${sec.id}">
                            <i class="bi ${sec.icon || 'bi-info-circle'} me-2 text-primary"></i> ${sec.title}
                        </button>
                    </h2>
                    <div id="collapse${sec.id}" class="accordion-collapse collapse ${isFirst ? 'show' : ''}" data-bs-parent="#ragAccordion">
                        <div class="accordion-body bg-white text-secondary">
                            ${sec.content}
                        </div>
                    </div>
                `;
                accordion.appendChild(item);
            });
            // Show invalid list if present
            if (Array.isArray(data.invalid) && data.invalid.length > 0) {
                const warn = document.createElement('div');
                warn.className = 'alert alert-warning border-0 shadow-sm';
                warn.innerHTML = `<i class="bi bi-exclamation-triangle me-2"></i>
                    Alcuni elementi sono stati ignorati perché non erano documenti validi:
                    <ul class="mb-0">${data.invalid.map(i => `<li>${i.link} <small class="text-muted">(${i.reason}${i.detail ? `: ${i.detail}` : ''})</small></li>`).join('')}</ul>`;
                accordion.prepend(warn);
            }

        } catch (err) {
            console.error(err);
            accordion.innerHTML = `
                <div class="alert alert-danger border-0 shadow-sm">
                    <i class="bi bi-exclamation-triangle-fill me-2"></i>
                    <strong>Errore Analisi:</strong> ${err.message}
                </div>
            `;
        } finally {
            loading.classList.add('d-none');
            content.classList.remove('d-none');
        }
    }

    // AI Analysis Logic
    async function analyzeDocument(url) {
        const modalEl = document.getElementById('aiModal');
        const modal = new bootstrap.Modal(modalEl);
        modal.show();
        
        const loading = document.getElementById('aiLoading');
        const content = document.getElementById('aiContent');
        
        loading.classList.remove('d-none');
        content.innerHTML = '';
        
        try {
            const res = await fetch('/api/analyze', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({url: url})
            });
            const ct = (res.headers.get('content-type') || '').toLowerCase();
            const raw = await res.text();
            let data = null;
            if (ct.includes('application/json')) {
                try {
                    data = raw ? JSON.parse(raw) : null;
                } catch (e) {
                    throw new Error(`Risposta non valida dal server (${res.status})`);
                }
            }
            if (!res.ok) {
                const msg = data && (data.error || data.details) ? (data.error || data.details) : (raw || `HTTP Error: ${res.status}`);
                throw new Error(String(msg));
            }
            if (!data || !data.result) {
                throw new Error('Risposta vuota dal server');
            }
            const model = data && data.meta && data.meta.model ? displayModelName(data.meta.model) : '';
            const line = model ? `<div class="small text-muted mb-2">Modello: ${escapeHtml(model)}</div>` : '';
            content.innerHTML = line + parseMarkdown(data.result);
        } catch (err) {
            content.innerHTML = `
                <div class="alert alert-danger">
                    <i class="bi bi-exclamation-triangle-fill me-2"></i>
                    <strong>Errore durante l'analisi:</strong><br>
                    ${err.message}
                </div>
            `;
        } finally {
            loading.classList.add('d-none');
        }
    }

    function parseMarkdown(text) {
        if (!text) return '';
        // Simple MD parser
        let html = text
            .replace(/^### (.*$)/gim, '<h5 class="mt-3 text-secondary">$1</h5>')
            .replace(/^## (.*$)/gim, '<h4 class="mt-4 text-primary border-bottom pb-2">$1</h4>')
            .replace(/^# (.*$)/gim, '<h3 class="mt-3">$1</h3>')
            .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/gim, '<em>$1</em>')
            .replace(/^- (.*$)/gim, '<li class="mb-1">$1</li>')
            .replace(/\n/gim, '<br>');
            
        // Wrap lists (heuristic)
        // Not perfect but works for simple outputs
        return html;
    }

    // Export Listeners
    exportCsvBtn.addEventListener('click', (e) => {
        e.preventDefault();
        if (currentPaCode) {
            window.open(`/api/pa/${currentPaCode}/export?format=csv`, '_blank');
        }
    });

    exportZipBtn.addEventListener('click', (e) => {
        e.preventDefault();
        if (currentPaCode) {
            // ZIP might take time, maybe show a toast?
            // For now just open (browser handles download)
            window.open(`/api/pa/${currentPaCode}/export?format=zip`, '_blank');
        }
    });

    if (allFilesBtn) {
        allFilesBtn.addEventListener('click', (e) => {
            e.preventDefault();
            if (!currentPaCode) return;
            showAllFiles().catch(err => {
                fileListView.classList.remove('d-none');
                fileListView.innerHTML = `<div class="text-danger">Errore caricamento documenti: ${err.message}</div>`;
            });
        });
    }
    if (incongruenceShowFiles) {
        incongruenceShowFiles.addEventListener('click', (e) => {
            e.preventDefault();
            const q = incongruenceShowFiles.dataset.query || '';
            showAllFiles(q || undefined).catch(() => {});
        });
    }
    if (incongruenceDismiss) {
        incongruenceDismiss.addEventListener('click', (e) => {
            e.preventDefault();
            hideIncongruence();
        });
    }

    // ── On load: enable trasparenza nav link if PA context exists ──
    try {
        const ctx = JSON.parse(sessionStorage.getItem('pa_context') || 'null');
        if (ctx && ctx.code && ctx.rootURL) {
            const navLink = document.getElementById('nav-trasparenza');
            if (navLink) {
                navLink.removeAttribute('style');
                navLink.classList.remove('tw-pointer-events-none', 'tw-text-[#AAAAAA]');
                navLink.classList.add('tw-text-[#333333]');
                navLink.title = 'Visualizza la struttura AT per articoli';
                navLink.innerHTML = '<i class="bi bi-diagram-3 tw-mr-1"></i> Struttura Trasparenza';
            }
        }
    } catch (_) {}
}

if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', bootstrapApp);
} else {
    bootstrapApp();
}
